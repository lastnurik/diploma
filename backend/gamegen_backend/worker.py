import asyncio
import sqlite3
from hashlib import sha256
from logging import getLogger

import httpx

from .config import Settings
from .contracts import (
    LIGHTHOUSE, OPENAPI, SPEC_VERSION, WORKER_REQUEST, WORKER_RESULT,
    contract_bytes, contract_schema, story_examples, strict_json,
)
from .problems import GenerationFailure
from .store import Job, JobStore
from .validation import ArtifactValidator

_MAX_RESPONSE_BYTES = 400_000
_CONTRACT_VERSION = "1.0.0"
LOG = getLogger(__name__)


def is_utf8_json(content_type: str) -> bool:
    parts = content_type.split(";")
    if parts[0].strip().lower() != "application/json":
        return False
    for parameter in parts[1:]:
        name, _, value = parameter.strip().partition("=")
        if name.strip().lower() == "charset" and value.strip().strip('"').lower() != "utf-8":
            return False
    return True


class WorkerGateway:
    def __init__(self, settings: Settings, client: httpx.AsyncClient):
        self.settings = settings
        self.client = client
        self.request_schema = contract_schema(WORKER_REQUEST)
        self.result_schema = contract_schema(WORKER_RESULT)
        self.demo_story = story_examples(strict_json(contract_bytes(OPENAPI)))["LighthouseKey"]["value"]["story"]

    @property
    def enabled(self) -> bool:
        return self.settings.worker_mode != "disabled"

    async def generate(self, job: Job) -> tuple[bytes, str]:
        if self.settings.worker_mode == "stub":
            if job.story.strip() != self.demo_story:
                raise GenerationFailure("DEMO_STORY_UNSUPPORTED")
            return contract_bytes(LIGHTHOUSE), "demo-fixture"
        if not self.enabled:
            raise GenerationFailure("WORKER_UNAVAILABLE")

        identity = {
            "contractVersion": _CONTRACT_VERSION, "jobId": job.job_id,
            "storyId": job.story_id, "version": job.version, "specVersion": job.spec_version,
        }
        request = {**identity, "story": job.story}
        if not self.request_schema.is_valid(request):
            raise GenerationFailure("INTERNAL_ERROR")
        raw = await self._call(request)
        try:
            result = strict_json(raw)
        except (ValueError, ArithmeticError):
            raise GenerationFailure("WORKER_OUTPUT_INVALID") from None
        if not self.result_schema.is_valid(result):
            raise GenerationFailure("WORKER_OUTPUT_INVALID")
        if any(result[key] != value for key, value in identity.items()):
            raise GenerationFailure("RESULT_MISMATCH")
        if result["outcome"] != "candidate":
            raise GenerationFailure(result["errorCode"])

        candidate = result["specJson"].encode("utf-8")
        if sha256(candidate).hexdigest() != result["sha256"]:
            raise GenerationFailure("RESULT_MISMATCH")
        return candidate, "worker"

    async def _call(self, request: dict) -> bytes:
        headers = {"Accept": "application/json", "Accept-Encoding": "identity"}
        if self.settings.worker_token:
            headers["Authorization"] = f"Bearer {self.settings.worker_token}"
        try:
            async with asyncio.timeout(self.settings.worker_timeout_seconds):
                async with self.client.stream("POST", self.settings.worker_url, json=request, headers=headers) as response:
                    if response.status_code != 200:
                        raise GenerationFailure("WORKER_UNAVAILABLE")
                    if not is_utf8_json(response.headers.get("content-type", "")):
                        raise GenerationFailure("WORKER_OUTPUT_INVALID")
                    if response.headers.get("content-encoding", "identity").lower() != "identity":
                        raise GenerationFailure("WORKER_OUTPUT_INVALID")
                    body = bytearray()
                    async for chunk in response.aiter_raw():
                        if len(body) + len(chunk) > _MAX_RESPONSE_BYTES:
                            raise GenerationFailure("WORKER_OUTPUT_INVALID")
                        body.extend(chunk)
                    return bytes(body)
        except (TimeoutError, httpx.TimeoutException):
            raise GenerationFailure("WORKER_TIMEOUT") from None
        except (httpx.HTTPError, httpx.InvalidURL):
            raise GenerationFailure("WORKER_UNAVAILABLE") from None


class JobRunner:
    def __init__(self, store: JobStore, worker: WorkerGateway, validator: ArtifactValidator):
        self.store = store
        self.worker = worker
        self.validator = validator
        self.pending_failure: tuple[str, str] | None = None

    async def run(self) -> None:
        while True:
            try:
                await self._flush_failure()
                job = await asyncio.to_thread(self.store.claim_next)
                if job:
                    await self._generate(job)
                    continue
            except sqlite3.Error as error:
                LOG.error("Could not access the local queue (database error %s).", getattr(error, "sqlite_errorname", "unknown"))
            await asyncio.sleep(self.worker.settings.poll_seconds)

    async def _generate(self, job: Job) -> None:
        try:
            if job.spec_version != SPEC_VERSION:
                raise GenerationFailure("RESULT_MISMATCH")
            candidate, source = await self.worker.generate(job)
            verified = await asyncio.to_thread(self.validator.verify, candidate)
            if await asyncio.to_thread(self.store.publish, job.job_id, verified, source):
                LOG.info("Published job %s story %s version %s sha256 %s source %s.",
                         job.job_id, job.story_id, job.version, verified.sha256, source)
        except GenerationFailure as error:
            self.pending_failure = (job.job_id, error.code)
        except Exception as error:
            LOG.error("Generation job %s encountered a %s.", job.job_id, type(error).__name__)
            self.pending_failure = (job.job_id, "INTERNAL_ERROR")
        await self._flush_failure()

    async def _flush_failure(self) -> None:
        if self.pending_failure:
            job_id, code = self.pending_failure
            if await asyncio.to_thread(self.store.fail, job_id, code):
                LOG.info("Generation job %s stopped with %s.", job_id, code)
            self.pending_failure = None
