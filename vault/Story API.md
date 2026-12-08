---
type: module
summary: "Story API is the submission/polling boundary; open for request replay, frontend integration, response changes or API errors."
source:
  - "backend/gamegen_backend/api.py: create_app.submit_story, create_app.read_job, create_app.database_error, _normal_id"
  - "backend/gamegen_backend/store.py: JobStore.enqueue, Job.view"
  - "contracts/story-api/v1.openapi.json: /paths, /components/schemas/StoryInput"
  - "backend/tests/test_backend.py: test_canonical_openapi_and_worker_examples_and_local_swagger"
  - "backend/gamegen_backend/worker.py: WorkerGateway.generate"
  - "contracts/game-spec/v0.1.0.schema.json: /properties/simplifications"
  - "backend/gamegen_backend/api.py: create_app.read_openapi, create_app.swagger, create_app.swagger_asset, _SWAGGER"
  - "backend/tests/test_backend.py: test_invalid_input_creates_no_job_and_does_not_claim_idempotency, test_http_worker_exposes_processing_and_publishes_exact_artifacts_per_version"
  - "backend/README.md: Run the local demo"
status: verified
reviewed: 2026-12-08
revision: 7779c1daf7c06083bf2d374e251ea8e522eb6904
---

# Story API

Submission persists work and returns its location; it does not wait for generation. New work returns 202, while an accepted replay returns 200 with the latest state of the existing job. [[Generation Job]] owns lifecycle meaning; [[Idempotency]] owns replay matching. Sources: `api.py: create_app.submit_story`, `store.py: JobStore.enqueue`.

The canonical OpenAPI file is used for input validation, documentation and examples, rather than derived from route signatures. Response changes must also update that file and its contract checks (`api.py: create_app`, `create_app.read_openapi`; `test_backend.py: test_canonical_openapi_and_worker_examples_and_local_swagger`). [[Contract Loading]] explains packaged copies; [[Backend Tests]] locates checks.

## Gotchas

- The local UI integration runbook calls for a same-origin dev-server proxy for `/api/v1`; the app factory configures no cross-origin middleware. A separate frontend origin cannot assume permissive browser access (`backend/README.md: Run the local demo`; `api.py: create_app`).
- Request/media/body/key validation happens before store replay. Within the store, replay precedes disabled-generation and queue-capacity checks. A valid replay therefore still works when new generation is disabled or full (`api.py: create_app.submit_story`, `store.py: JobStore.enqueue`).
- Transport replay never calls the generator again. Regeneration uses an existing story ID and a fresh key or no key to create a new version; no automatic retry/repair endpoint exists (`api.py: create_app`, `store.py: JobStore.enqueue`).
- UUID normalization is part of the boundary, while story whitespace is preserved. Moving validation into a new request model must preserve these semantics (`api.py: _normal_id, create_app.submit_story`; `worker.py: WorkerGateway.generate`).
- Status serialization omits saved input and simplifications. Ready simplifications come from the artifact; restoring an editable saved request has no current read route (`store.py: Job.view`; `api.py: create_app`; `v0.1.0.schema.json: /properties/simplifications`). The MVP adds a saved-input read and a per-story version list ([[Decisions#MVP decisions (2026-12-08)]]); [[Authoring Interface]] records the client side.
- Unknown stories and version exhaustion are rejected by the store after admission checks. Queue saturation counts queued plus processing, so changing rejection order changes observable errors (`store.py: JobStore.enqueue, JobStore._next_version`).
- Database errors become `503 WORKSPACE_UNAVAILABLE`, including corrupt artifact reads; they are different from persisted generation failure (`api.py: create_app.database_error`). [[Error Handling]] owns that separation.

[[Artifact]] owns immutable download and caching behavior. [[Authoring Interface]] describes the proposed UI that must use these actual routes and states.

## Documentation assets

The factory serves canonical OpenAPI bytes and locally packaged Swagger JS/CSS/favicon through an explicit allowlist; unknown asset names return 404. Route signatures do not generate this contract (`api.py: create_app.read_openapi, create_app.swagger, create_app.swagger_asset, _SWAGGER`). Changing server process count also changes workspace ownership; [[Architecture]] owns that deployment constraint.

## Status evidence

The local submission/status boundary is implemented in `api.py: create_app.submit_story, create_app.read_job` and covered by `test_backend.py: test_invalid_input_creates_no_job_and_does_not_claim_idempotency, test_http_worker_exposes_processing_and_publishes_exact_artifacts_per_version`. This is the built boundary in [[Index#Status]]; accounts are post-MVP, while a per-story version list and saved-input read are MVP additions not yet built ([[Decisions#MVP decisions (2026-12-08)]]); optional genre/goal/main-action hint fields are also decided but not yet in the contract ([[Decisions#MVP decisions (2026-12-08)]]).
