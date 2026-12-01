import asyncio
import re
import sqlite3
from contextlib import asynccontextmanager, suppress
from importlib.resources import files
from logging import getLogger
from uuid import UUID

import httpx
from fastapi import FastAPI, Request
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.responses import JSONResponse, Response

from .config import Settings
from .contracts import GAME_SPEC, OPENAPI, SchemaValidator, contract_bytes, strict_json
from .problems import ApiProblem, problem
from .store import JobStore
from .validation import ArtifactValidator
from .worker import JobRunner, WorkerGateway, is_utf8_json

LOG = getLogger(__name__)
_MAX_REQUEST_BYTES = 65_536
_REQUEST_KEY = re.compile(r"[A-Za-z0-9._~-]{1,128}")
_UUID = re.compile(r"[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}")
_NO_STORE = {"Cache-Control": "no-store"}
_SWAGGER = {
    "swagger-ui-bundle.js": "text/javascript",
    "swagger-ui.css": "text/css",
    "favicon-32x32.png": "image/png",
}


def create_app(settings: Settings | None = None) -> FastAPI:
    openapi_bytes = contract_bytes(OPENAPI)
    openapi = strict_json(openapi_bytes)
    story_schema = SchemaValidator(openapi["components"]["schemas"]["StoryInput"])
    game_schema_bytes = contract_bytes(GAME_SPEC)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        config = settings if settings is not None else Settings.from_environment()
        store = JobStore(config.database)
        try:
            async with httpx.AsyncClient(follow_redirects=False, trust_env=False, timeout=None) as client:
                worker = WorkerGateway(config, client)
                app.state.store, app.state.worker = store, worker
                runner = None
                if worker.enabled:
                    runner = asyncio.create_task(JobRunner(store, worker, ArtifactValidator(config.search_limit)).run())
                try:
                    yield
                finally:
                    if runner:
                        runner.cancel()
                        with suppress(asyncio.CancelledError):
                            await runner
        finally:
            store.close()

    app = FastAPI(title=openapi["info"]["title"], docs_url=None, redoc_url=None, openapi_url=None, lifespan=lifespan)
    # This is the same contract used by local mocks, request validation and Swagger UI.
    app.openapi = lambda: openapi

    @app.exception_handler(ApiProblem)
    async def api_error(_request: Request, error: ApiProblem):
        return JSONResponse(problem(error.code, error.message), status_code=error.status, headers=_NO_STORE)

    @app.exception_handler(sqlite3.Error)
    async def database_error(_request: Request, error: sqlite3.Error):
        LOG.error("Workspace database operation failed (database error %s).", getattr(error, "sqlite_errorname", "unknown"))
        return JSONResponse(problem("WORKSPACE_UNAVAILABLE", "The workspace is temporarily unavailable."),
                            status_code=503, headers=_NO_STORE)

    @app.post("/api/v1/stories")
    async def submit_story(request: Request):
        keys = request.headers.getlist("Idempotency-Key")
        if keys and (len(keys) != 1 or not _REQUEST_KEY.fullmatch(keys[0])):
            raise _invalid("Idempotency-Key must have 1–128 URL-safe characters.")
        if not is_utf8_json(request.headers.get("Content-Type", "")):
            raise ApiProblem(415, "UNSUPPORTED_MEDIA_TYPE", "Use UTF-8 application/json.")
        raw = await _read_bounded(request)
        try:
            body = strict_json(raw)
        except (ValueError, ArithmeticError):
            raise _invalid("The body must be valid UTF-8 JSON with unique object keys.") from None
        if not story_schema.is_valid(body):
            raise _invalid("Provide a non-empty story of up to 4000 characters and an optional storyId.")

        story_id = _normal_id(body["storyId"]) if "storyId" in body else None
        store, worker = request.app.state.store, request.app.state.worker
        job, replay = await asyncio.to_thread(store.enqueue, body["story"], story_id, keys[0] if keys else None,
                                              enabled=worker.enabled)
        return JSONResponse(job.view(), status_code=200 if replay else 202,
                            headers={**_NO_STORE, "Location": f"/api/v1/jobs/{job.job_id}"})

    @app.get("/api/v1/jobs/{jobId}")
    def read_job(request: Request, jobId: str):
        job = request.app.state.store.find(_normal_id(jobId))
        if job is None:
            raise ApiProblem(404, "NOT_FOUND", "Job not found.")
        return JSONResponse(job.view(), headers=_NO_STORE)

    @app.get("/api/v1/artifacts/{artifactId}/game")
    def read_artifact(request: Request, artifactId: str):
        artifact = request.app.state.store.artifact(_normal_id(artifactId))
        if artifact is None:
            raise ApiProblem(404, "NOT_FOUND", "Published game not found.")
        digest, content = artifact
        etag = f'"{digest}"'
        headers = {"ETag": etag, "Cache-Control": "private, no-cache", "X-Content-Type-Options": "nosniff"}
        supplied = (value.strip().removeprefix("W/") for line in request.headers.getlist("if-none-match")
                    for value in line.split(","))
        if any(value in {etag, "*"} for value in supplied):
            return Response(status_code=304, headers=headers)
        return Response(content, media_type="application/json", headers=headers)

    @app.get("/openapi/v1.json", include_in_schema=False)
    def read_openapi():
        return Response(openapi_bytes, media_type="application/json")

    @app.get("/game-spec/v0.1.0.schema.json", include_in_schema=False)
    def read_game_schema():
        return Response(game_schema_bytes, media_type="application/json")

    @app.get("/swagger-ui.html", include_in_schema=False)
    def swagger():
        return get_swagger_ui_html(openapi_url="openapi/v1.json", title="AI GameGen API",
                                   swagger_js_url="swagger-assets/swagger-ui-bundle.js",
                                   swagger_css_url="swagger-assets/swagger-ui.css",
                                   swagger_favicon_url="swagger-assets/favicon-32x32.png",
                                   swagger_ui_parameters={"validatorUrl": None})

    @app.get("/swagger-assets/{name}", include_in_schema=False)
    def swagger_asset(name: str):
        if name not in _SWAGGER:
            raise ApiProblem(404, "NOT_FOUND", "Swagger asset not found.")
        payload = files("fastapi_swagger.resources").joinpath(name).read_bytes()
        return Response(payload, media_type=_SWAGGER[name], headers={"X-Content-Type-Options": "nosniff"})

    return app


async def _read_bounded(request: Request) -> bytes:
    limit = request.headers.get("Content-Length")
    if limit and limit.isascii() and limit.isdigit() and (len(limit) > 10 or int(limit) > _MAX_REQUEST_BYTES):
        raise _too_large()
    body = bytearray()
    async for chunk in request.stream():
        if len(body) + len(chunk) > _MAX_REQUEST_BYTES:
            raise _too_large()
        body.extend(chunk)
    return bytes(body)


def _normal_id(value: str) -> str:
    if not _UUID.fullmatch(value):
        raise _invalid("Identifier must be a UUID.")
    return str(UUID(value))


def _invalid(message: str) -> ApiProblem:
    return ApiProblem(400, "INVALID_REQUEST", message)


def _too_large() -> ApiProblem:
    return ApiProblem(413, "REQUEST_TOO_LARGE", "The body exceeds 65536 bytes.")
