# GameGen Platform API

This Python service uses FastAPI, a SQLite database and a single polling worker for the first playable increment. The shared story API is specified in [OpenAPI](../contracts/story-api/v1.openapi.json) and served through Swagger UI. The [worker contract](../contracts/ai-worker/README.md) lets Nurgeldi connect a separate generation service. Almadi can use the request and response examples in OpenAPI for frontend mocks.

## Run the local demo

From the repository root, with Python 3.11 or later and [uv](https://docs.astral.sh/uv/):

```sh
uv sync --locked
uv run --locked pytest -q
GAMEGEN_WORKER_MODE=stub uv run --locked uvicorn gamegen_backend.api:create_app \
  --factory --host 127.0.0.1 --timeout-graceful-shutdown 5
```

Open [Swagger UI](http://127.0.0.1:8080/swagger-ui.html). Use the `LighthouseKey` example under `POST /api/v1/stories`, then query the job's `Location` until it is `ready`. Follow `artifact.gameUrl` for the exact Game Spec bytes. The raw OpenAPI document is at [openapi/v1.json](http://127.0.0.1:8080/openapi/v1.json). Swagger's JavaScript and CSS are packaged with the application.

In a second terminal, exercise both a ready result and an unpublishable result:

```sh
uv run --locked python scripts/demo_backend.py --case C01 --expect-source demo-fixture
uv run --locked python scripts/demo_backend.py --case C02 --expect-error DEMO_STORY_UNSUPPORTED
```

The first command checks the SHA-256 against both the job metadata and the artifact response ETag. The second checks that failure returns no artifact link and that a direct lookup by job ID gets HTTP 404. Local mode uses the handwritten Lighthouse Key fixture and accepts the C01 calibration story only.

Use a dedicated database with `GAMEGEN_DATABASE=/absolute/path/workspace.sqlite` when running another backend or preserving separate evidence. The default location from the project root is `backend/.gamegen/workspace.sqlite`. A restart preserves stored jobs, ready artifacts, and queued work. A job interrupted during processing transitions to `failed` with `JOB_INTERRUPTED` on startup. Regenerate with the same `storyId` and a fresh `Idempotency-Key` to create a new version. Run one Uvicorn process per database.

If you have an earlier backend workspace, point `GAMEGEN_DATABASE` at its database file to reuse its data.

The local command binds to loopback and generation starts disabled unless a mode is selected. This first increment is a single trusted workspace. Use the frontend dev server's same-origin proxy for `/api/v1` during UI integration.

## Run with the real worker

Start the team's generation service with the v1 worker contract. Keep provider credentials in that service's environment. Point the backend at the worker's full endpoint. For a worker hosted on the same computer:

```sh
GAMEGEN_WORKER_MODE=http \
  GAMEGEN_WORKER_URL=http://127.0.0.1:8090/generate \
  GAMEGEN_DATABASE=backend/.gamegen/real-worker.sqlite \
  uv run --locked uvicorn gamegen_backend.api:create_app \
    --factory --host 127.0.0.1 --timeout-graceful-shutdown 5
```

Use HTTPS for a worker hosted elsewhere. If the worker requires a bearer token, set `GAMEGEN_WORKER_TOKEN` in the local environment. `GAMEGEN_WORKER_TIMEOUT_SECONDS` controls the full call (60 seconds by default). `GAMEGEN_SEARCH_LIMIT` controls the number of states examined by the backend (131,072 by default). A candidate passes through the same checks in both modes. `source: worker` records HTTP origin. Confirm model provenance with the generation service's run record.

For GAMEGEN-25, submit the C02 case once the real worker is available and save the downloaded candidate as evidence:

```sh
uv run --locked python scripts/demo_backend.py --case C02 --expect-source worker \
  --artifact backend/.gamegen/c02.game.json
```

Record the Git revision, `C02` prompt hash, worker/provider/model configuration, job/story/version/artifact IDs, artifact SHA-256, validation result and winning witness. Keep secrets out of the trace.

## Record the browser demonstration

For GAMEGEN-22, have a second team member build the backend, generation worker and frontend from the recorded revision. Record `git rev-parse HEAD` and verify `git status --short` is empty for the source used in the demo. Record separate revisions if components live in separate repositories.

1. Submit the `MuseumClue` example through the frontend story form. Record the resulting `jobId` from the browser Network panel.
2. Select Play after the job reaches `ready`. In the Network panel, capture the requested artifact path and its response `ETag`.
3. Verify the browser requested the artifact published for that job. Quote the path, job ID and response digest in the walkthrough evidence.

```sh
uv run --locked python scripts/demo_backend.py --job-id "$GAMEGEN_BROWSER_JOB_ID" --expect-source worker \
  --browser-game-path "$GAMEGEN_BROWSER_GAME_PATH"
```

Set `GAMEGEN_BROWSER_GAME_PATH` to the request path, such as `/api/v1/artifacts/{artifactId}/game`. The script downloads the exact bytes and verifies their digest against the stored hash and ETag. Compare the digest with the browser's response ETag.

4. Play through the required C02 actions and record the winning ending.
5. To exercise a deterministic failure in the same setup, temporarily stop the local generation worker and submit a fresh C02 generation from the form. With a closed worker port the backend reports `WORKER_UNAVAILABLE`. Confirm the UI shows the error without Play, capture the failed `jobId`, and restart the worker.

```sh
uv run --locked python scripts/demo_backend.py --job-id "$GAMEGEN_FAILURE_JOB_ID" --expect-error WORKER_UNAVAILABLE
```

Keep the browser walkthrough, successful job trace and failed job trace together. The real C02 evidence depends on the generation worker and browser work tracked in GAMEGEN-18 and GAMEGEN-21.
