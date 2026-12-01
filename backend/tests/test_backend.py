import json
import socket
import sqlite3
import time
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from hashlib import sha256
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Event, Thread
from uuid import uuid4

import httpx
import pytest
import uvicorn
from jsonschema import Draft202012Validator
from openapi_spec_validator import validate

from gamegen_backend.api import create_app
from gamegen_backend.config import Settings
from gamegen_backend.contracts import (
    GAME_SPEC, LIGHTHOUSE, OPENAPI, WORKER_REQUEST, WORKER_RESULT,
    contract_bytes, contract_schema, story_examples, strict_json,
)
from gamegen_backend.problems import ApiProblem, GenerationFailure
from gamegen_backend.store import JobStore
from gamegen_backend.validation import ArtifactValidator

SPEC = contract_bytes(LIGHTHOUSE)
OPENAPI_DOC = strict_json(contract_bytes(OPENAPI))
STORIES = story_examples(OPENAPI_DOC)
JOB_SCHEMA = Draft202012Validator(
    {"$ref": "#/components/schemas/Job", "components": OPENAPI_DOC["components"]},
    format_checker=Draft202012Validator.FORMAT_CHECKER,
)


def wait_for(predicate, timeout=5):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        result = predicate()
        if result:
            return result
        time.sleep(0.02)
    raise AssertionError("Condition did not become true before the deadline")


@contextmanager
def serve(settings):
    server = uvicorn.Server(uvicorn.Config(create_app(settings), log_level="critical", access_log=False))
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        thread = Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
        thread.start()
        try:
            wait_for(lambda: server.started)
            with httpx.Client(base_url=f"http://127.0.0.1:{sock.getsockname()[1]}", trust_env=False) as client:
                yield client
        finally:
            server.should_exit = True
            thread.join(5)
            assert not thread.is_alive()


def submit(api, story, *, story_id=None, key=None, status=202):
    payload = {"story": story}
    if story_id:
        payload["storyId"] = story_id
    response = api.post("/api/v1/stories", json=payload, headers={"Idempotency-Key": key} if key else {})
    assert response.status_code == status, response.text
    job = response.json()
    if status in {200, 202}:
        JOB_SCHEMA.validate(job)
        assert response.headers["Location"] == f"/api/v1/jobs/{job['jobId']}"
        assert response.headers["Cache-Control"] == "no-store"
    return job


def status_of(api, job_id):
    response = api.get(f"/api/v1/jobs/{job_id}")
    assert response.status_code == 200, response.text
    job = response.json()
    JOB_SCHEMA.validate(job)
    return job


def terminal(api, job_id):
    def poll():
        job = status_of(api, job_id)
        return job if job["status"] in {"ready", "failed", "unverified"} else None
    return wait_for(poll)


def check_artifact(api, job, source):
    artifact = job["artifact"]
    assert artifact["source"] == source
    assert artifact["gameUrl"] == f"/api/v1/artifacts/{artifact['artifactId']}/game"
    response = api.get(artifact["gameUrl"])
    assert response.content == SPEC
    assert response.status_code == 200
    assert response.headers["Content-Type"] == "application/json"
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    etag = f'"{artifact["sha256"]}"'
    assert response.headers["ETag"] == etag
    assert artifact["sha256"] == sha256(SPEC).hexdigest()
    assert api.get(artifact["gameUrl"], headers={"If-None-Match": f'"old", W/{etag}'}).status_code == 304
    assert api.get(artifact["gameUrl"], headers={"If-None-Match": '"old"'}).status_code == 200


def check_failure(api, job, code, status="failed"):
    assert job["status"] == status
    assert job["error"]["code"] == code
    assert "artifact" not in job
    assert api.get(f"/api/v1/artifacts/{job['jobId']}/game").status_code == 404


def test_canonical_openapi_and_worker_examples_and_local_swagger(tmp_path):
    with serve(Settings(database=tmp_path / "api.sqlite")) as api:
        raw = api.get("/openapi/v1.json")
        assert raw.content == contract_bytes(OPENAPI)
        assert raw.headers["Content-Type"] == "application/json"
        assert api.get("/game-spec/v0.1.0.schema.json").content == contract_bytes(GAME_SPEC)
        swagger = api.get("/swagger-ui.html")
        assert swagger.status_code == 200
        assert "openapi/v1.json" in swagger.text
        for asset in ("swagger-ui-bundle.js", "swagger-ui.css", "favicon-32x32.png"):
            assert f"swagger-assets/{asset}" in swagger.text
            assert api.get(f"/swagger-assets/{asset}").status_code == 200
        assert api.get("/swagger-assets/unknown").status_code == 404

        root = Path(__file__).resolve().parents[2]
        validate(raw.json(), base_uri=(root / "contracts" / OPENAPI).as_uri())

    story_schema = OPENAPI_DOC["components"]["schemas"]["StoryInput"]
    assert story_schema["properties"]["story"] == contract_schema(WORKER_REQUEST).schema["properties"]["story"]
    for example in STORIES.values():
        Draft202012Validator(story_schema).validate(example["value"])
    for example in OPENAPI_DOC["components"]["examples"].values():
        JOB_SCHEMA.validate(example["value"])
    request = strict_json(contract_bytes("ai-worker/examples/c02.request.json"))
    contract_schema(WORKER_REQUEST).validate(request)
    assert request["story"] == STORIES["MuseumClue"]["value"]["story"]
    for name in ("c01.candidate", "c02.failed", "c02.unverified"):
        result = strict_json(contract_bytes(f"ai-worker/examples/{name}.json"))
        contract_schema(WORKER_RESULT).validate(result)
        if result["outcome"] == "candidate":
            assert result["specJson"].encode() == SPEC
            assert result["sha256"] == sha256(SPEC).hexdigest()


def test_explicit_stub_mode_preserves_the_exact_fixture_across_restart(tmp_path):
    database = tmp_path / "workspace.sqlite"
    story = STORIES["LighthouseKey"]["value"]["story"]
    with serve(Settings(database=database)) as api:
        assert submit(api, story, status=503)["code"] == "GENERATION_DISABLED"
    with serve(Settings(database=database, worker_mode="stub", poll_seconds=0.01)) as api:
        queued = submit(api, story, key="local-demo")
        assert queued["status"] == "queued" and "artifact" not in queued
        first = terminal(api, queued["jobId"])
        check_artifact(api, first, "demo-fixture")
        unsupported = submit(api, STORIES["MuseumClue"]["value"]["story"])
        check_failure(api, terminal(api, unsupported["jobId"]), "DEMO_STORY_UNSUPPORTED")
    with serve(Settings(database=database)) as api:
        assert status_of(api, first["jobId"]) == first
        assert submit(api, story, key="local-demo", status=200) == first
        check_artifact(api, first, "demo-fixture")


def test_invalid_input_creates_no_job_and_does_not_claim_idempotency(tmp_path):
    settings = Settings(database=tmp_path / "validation.sqlite")
    with serve(settings) as api:
        for body in (b"", b"{", b"{}", b'{"story":null}', b'{"story":123}', b'{"story":"a","story":"b"}',
                     b'{"story":"a"} {}', b'{"story":"a","extra":true}', b'{"story":"\\ud800"}',
                     b'{"story":"\xff"}', b'{"story":"\\u00a0\\u2003\\ufeff"}', b'{"story":NaN}',
                     b'{"story":"' + b"a" * 4001 + b'"}', b'{"story":"a","storyId":"1-2-3-4-5"}'):
            response = api.post("/api/v1/stories", content=body, headers={"Content-Type": "application/json", "Idempotency-Key": "valid-key"})
            assert response.status_code == 400 and response.json()["code"] == "INVALID_REQUEST"
        for media in ("text/plain", "application/json;charset=utf-16", "application/problem+json"):
            response = api.post("/api/v1/stories", content=b"{}", headers={"Content-Type": media})
            assert response.status_code == 415 and response.json()["code"] == "UNSUPPORTED_MEDIA_TYPE"
        response = api.post("/api/v1/stories", content=b" " * 65_537, headers={"Content-Type": "application/json"})
        assert response.status_code == 413 and response.json()["code"] == "REQUEST_TOO_LARGE"
        stream = (b" " * 10_000 for _ in range(7))
        response = api.post("/api/v1/stories", content=stream, headers={"Content-Type": "application/json"})
        assert response.status_code == 413 and response.json()["code"] == "REQUEST_TOO_LARGE"
        request = api.post("/api/v1/stories", json={"story": "a"}, headers=[("Idempotency-Key", "one"), ("Idempotency-Key", "two")])
        assert request.status_code == 400 and request.json()["code"] == "INVALID_REQUEST"

    with sqlite3.connect(settings.database) as database:
        assert database.execute("SELECT count(*) FROM jobs").fetchone() == (0,)
    with serve(Settings(database=settings.database, worker_mode="stub", poll_seconds=0.01)) as api:
        job = submit(api, STORIES["LighthouseKey"]["value"]["story"], key="valid-key")
        assert terminal(api, job["jobId"])["status"] == "ready"


@contextmanager
def worker_server():
    accepted = []
    claimed = Event()
    release = Event()

    class Worker(BaseHTTPRequestHandler):
        def log_message(self, *_args):
            pass

        def do_POST(self):
            try:
                self.respond()
            except (BrokenPipeError, ConnectionResetError):
                pass

        def respond(self):
            assert self.path == "/generate"
            request = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            accepted.append((request.copy(), self.headers.get("Authorization")))
            story = request.pop("story")
            if story == "hold":
                claimed.set()
                assert release.wait(3)
            if story in {"redirect", "unavailable"}:
                self.send_response(302 if story == "redirect" else 503)
                if story == "redirect":
                    self.send_header("Location", "/must-not-follow")
                self.end_headers()
                return

            spec = SPEC
            if story == "schema":
                spec = b"{}"
            elif story == "semantic":
                spec = SPEC.replace(b'"target": "lighthouse-door"', b'"target": "missing-door"')
            elif story == "unreachable":
                spec = SPEC.replace(b'"sets": {"door-open": true}', b'"sets": {"door-open": false}')
            envelope = {**request, "outcome": "candidate", "specJson": spec.decode(), "sha256": sha256(spec).hexdigest()}
            if story in {"jobId", "storyId"}:
                envelope[story] = str(uuid4())
            elif story == "version":
                envelope["version"] += 1
            elif story == "specVersion":
                envelope["specVersion"] = "1.2.3"
            elif story == "hash":
                envelope["sha256"] = "a" * 64
            elif story in {"unverified", "failed", "failed-with-data"}:
                envelope = {**request, "outcome": "unverified" if story == "unverified" else "failed",
                            "errorCode": "ENDING_UNVERIFIED" if story == "unverified" else "UNSAFE_CONTENT"}
                if story == "failed-with-data":
                    envelope["specJson"] = SPEC.decode()

            body = json.dumps(envelope).encode()
            if story == "malformed":
                body = b'{"contractVersion":"1.0.0","contractVersion":"1.0.0"}'
            elif story == "oversized":
                body = b" " * 400_001

            self.send_response(200)
            self.send_header("Content-Type", "text/plain" if story == "media" else "application/json")
            if story == "compressed":
                self.send_header("Content-Encoding", "gzip")
            self.end_headers()
            if story == "timeout":
                time.sleep(0.9)
            self.wfile.write(body)

    with ThreadingHTTPServer(("127.0.0.1", 0), Worker) as server:
        thread = Thread(target=server.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True)
        thread.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}/generate", accepted, claimed, release
        finally:
            release.set()
            server.shutdown()
            thread.join(5)


def test_http_worker_exposes_processing_and_publishes_exact_artifacts_per_version(tmp_path):
    with worker_server() as (url, requests, claimed, release):
        with serve(Settings(database=tmp_path / "job.sqlite", worker_mode="http", worker_url=url,
                            worker_token="local-secret", poll_seconds=0.01, worker_timeout_seconds=4)) as api:
            queued = submit(api, "hold", key="one")
            assert queued["status"] == "queued"
            assert claimed.wait(2)
            processing = status_of(api, queued["jobId"])
            assert processing["status"] == "processing" and "artifact" not in processing
            release.set()
            first = terminal(api, queued["jobId"])
            assert first["status"] == "ready", first
            check_artifact(api, first, "worker")
            request, auth = requests[0]
            contract_schema(WORKER_REQUEST).validate(request)
            assert auth == "Bearer local-secret"
            assert request == {"contractVersion": "1.0.0", "story": "hold", **{
                name: first[name] for name in ("jobId", "storyId", "version", "specVersion")}}

            assert submit(api, "hold", key="one", status=200) == first
            assert submit(api, "changed", key="one", status=409)["code"] == "IDEMPOTENCY_CONFLICT"
            other = submit(api, "  exact story passed over HTTP  ", story_id=first["storyId"], key="two")
            second = terminal(api, other["jobId"])
            assert second["jobId"] != first["jobId"]
            assert (second["storyId"], second["version"]) == (first["storyId"], 2)
            check_artifact(api, second, "worker")
            assert second["artifact"]["artifactId"] != first["artifact"]["artifactId"]
            assert requests[-1][0]["story"] == "  exact story passed over HTTP  "
            assert len(requests) == 2
            assert submit(api, "new", story_id=str(uuid4()), status=404)["code"] == "NOT_FOUND"
            check_artifact(api, first, "worker")


def test_negative_http_worker_results_never_publish(tmp_path):
    failures = {
        "hash": "RESULT_MISMATCH", "jobId": "RESULT_MISMATCH", "storyId": "RESULT_MISMATCH",
        "version": "RESULT_MISMATCH", "specVersion": "WORKER_OUTPUT_INVALID", "schema": "SPEC_INVALID",
        "semantic": "SPEC_SEMANTICS_INVALID", "unreachable": "ENDING_UNREACHABLE", "failed": "UNSAFE_CONTENT",
        "unverified": "ENDING_UNVERIFIED", "failed-with-data": "WORKER_OUTPUT_INVALID", "media": "WORKER_OUTPUT_INVALID",
        "compressed": "WORKER_OUTPUT_INVALID", "malformed": "WORKER_OUTPUT_INVALID", "oversized": "WORKER_OUTPUT_INVALID",
        "unavailable": "WORKER_UNAVAILABLE", "redirect": "WORKER_UNAVAILABLE", "timeout": "WORKER_TIMEOUT",
    }
    with worker_server() as (url, _requests, _claimed, _release):
        with serve(Settings(database=tmp_path / "job.sqlite", worker_mode="http", worker_url=url,
                            poll_seconds=0.01, worker_timeout_seconds=0.5)) as api:
            for story, code in failures.items():
                job = terminal(api, submit(api, story)["jobId"])
                check_failure(api, job, code, "unverified" if code == "ENDING_UNVERIFIED" else "failed")
            assert api.get("/api/v1/jobs/1-2-3-4-5").json()["code"] == "INVALID_REQUEST"


def test_platform_search_exhaustion_and_disconnected_worker_are_fail_closed(tmp_path):
    story = STORIES["LighthouseKey"]["value"]["story"]
    with serve(Settings(database=tmp_path / "unverified.sqlite", worker_mode="stub", search_limit=1, poll_seconds=0.01)) as api:
        check_failure(api, terminal(api, submit(api, story)["jobId"]), "ENDING_UNVERIFIED", "unverified")

    with socket.socket() as unavailable:
        unavailable.bind(("127.0.0.1", 0))
        url = f"http://127.0.0.1:{unavailable.getsockname()[1]}/generate"
    with serve(Settings(database=tmp_path / "unavailable.sqlite", worker_mode="http", worker_url=url, poll_seconds=0.01)) as api:
        check_failure(api, terminal(api, submit(api, story)["jobId"]), "WORKER_UNAVAILABLE")


def test_store_recovers_processing_and_rejects_duplicate_publication_and_competing_backend(tmp_path):
    database = tmp_path / "worker.sqlite"
    store = JobStore(database)
    try:
        finished, _ = store.enqueue("ready", None, "ready", enabled=True)
        interrupted, _ = store.enqueue("processing", None, None, enabled=True)
        queued, _ = store.enqueue("queued", None, None, enabled=True)
        spec = ArtifactValidator(131_072).verify(SPEC)
        assert not store.publish(finished.job_id, spec, "demo-fixture")
        assert store.claim_next().job_id == finished.job_id
        assert store.publish(finished.job_id, spec, "demo-fixture")
        assert not store.publish(finished.job_id, spec, "worker")
        assert not store.fail(finished.job_id, "INTERNAL_ERROR")
        persisted = store.find(finished.job_id)
        assert store.claim_next().job_id == interrupted.job_id
        with pytest.raises(sqlite3.OperationalError, match="locked"):
            JobStore(database)
        assert store.find(interrupted.job_id).status == "PROCESSING"
    finally:
        store.close()

    reopened = JobStore(database)
    try:
        assert reopened.find(finished.job_id) == persisted
        assert reopened.artifact(persisted.artifact_id) == (spec.sha256, SPEC)
        assert reopened.find(interrupted.job_id).failure == "JOB_INTERRUPTED"
        assert reopened.find(queued.job_id).status == "QUEUED"
    finally:
        reopened.close()


def test_store_deduplicates_concurrent_submissions_and_limits_active_jobs(tmp_path):
    store = JobStore(tmp_path / "queue.sqlite")
    try:
        def same(_):
            return store.enqueue("story", None, "same-key", enabled=True)
        with ThreadPoolExecutor(8) as pool:
            results = list(pool.map(same, range(8)))
        assert len({job.job_id for job, _replay in results}) == 1
        assert sum(replay for _job, replay in results) == 7
        for index in range(31):
            store.enqueue(f"queued {index}", None, None, enabled=True)
        with pytest.raises(ApiProblem, match="QUEUE_FULL"):
            store.enqueue("overflow", None, None, enabled=True)
        claimed = store.claim_next()
        with pytest.raises(ApiProblem, match="QUEUE_FULL"):
            store.enqueue("overflow", None, None, enabled=True)
        assert store.fail(claimed.job_id, "GENERATION_FAILED")
        assert store.enqueue("now accepted", None, None, enabled=True)[0].status == "QUEUED"
    finally:
        store.close()


def test_store_reopens_a_workspace_from_before_the_stack_change(tmp_path):
    path = tmp_path / "existing.sqlite"
    store = JobStore(path)
    try:
        job, _ = store.enqueue("original story", None, "legacy-key", enabled=True)
        assert store.claim_next().job_id == job.job_id
        assert store.publish(job.job_id, ArtifactValidator(131_072).verify(SPEC), "DEMO_FIXTURE")
        artifact_id = store.find(job.job_id).artifact_id
    finally:
        store.close()

    # An early workspace predates the explicit spec-version column.
    with sqlite3.connect(path) as database:
        database.execute("ALTER TABLE jobs DROP COLUMN spec_version")

    with serve(Settings(database=path)) as api:
        original = status_of(api, job.job_id)
        assert original["specVersion"] == "0.1.0"
        assert original["artifact"]["artifactId"] == artifact_id
        assert submit(api, "original story", key="legacy-key", status=200) == original
        check_artifact(api, original, "demo-fixture")


@pytest.mark.parametrize(("mutate", "code"), [
    (lambda spec: spec.update(schemaVersion="7.0.0"), "SPEC_INVALID"),
    (lambda spec: spec["actions"][0].update(script="unsafe"), "SPEC_INVALID"),
    (lambda spec: spec["actions"][0]["sets"].update(undeclared=True), "SPEC_SEMANTICS_INVALID"),
    (lambda spec: spec["actions"][0].update(target="missing"), "SPEC_SEMANTICS_INVALID"),
    (lambda spec: spec["entities"][1].update(id="boat"), "SPEC_SEMANTICS_INVALID"),
    (lambda spec: spec["actions"][1].update(id="inspect-boat"), "SPEC_SEMANTICS_INVALID"),
    (lambda spec: spec["scene"].update(startCell=[1, 1]), "SPEC_SEMANTICS_INVALID"),
    (lambda spec: spec["scene"].update(tiles=["....", ".#"]), "SPEC_SEMANTICS_INVALID"),
    (lambda spec: spec["actions"][0]["sets"].update({"has-key": True}), "SPEC_SEMANTICS_INVALID"),
    (lambda spec: spec["initialFlags"].update({"door-open": True}), "SPEC_SEMANTICS_INVALID"),
    (lambda spec: spec["actions"][2]["sets"].update({"door-open": False}), "ENDING_UNREACHABLE"),
    (lambda spec: spec["endings"].update(lose=spec["endings"]["win"]), "ENDING_UNREACHABLE"),
])
def test_validation_of_schema_references_rules_and_lose_precedence(mutate, code):
    spec = json.loads(SPEC)
    mutate(spec)
    with pytest.raises(GenerationFailure, match=code):
        ArtifactValidator(131_072).verify(json.dumps(spec).encode())


def test_validation_keeps_exact_bytes_and_strict_json_without_rounding_coordinates():
    validator = ArtifactValidator(131_072)
    assert validator.verify(SPEC).content == SPEC
    assert validator.verify(SPEC.replace(b"[0, 0]", b"[0.0, 0.0]", 1)).content != SPEC
    for invalid in (SPEC.replace(b"[0, 0]", b"[1e-4000, 0]", 1), SPEC + b" {}",
                    b'{"schemaVersion":"0.1.0","schemaVersion":"0.1.0"}', b"[" * 33 + b"]" * 33):
        with pytest.raises(GenerationFailure, match="SPEC_INVALID"):
            validator.verify(invalid)
