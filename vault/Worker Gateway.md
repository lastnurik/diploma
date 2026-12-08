---
type: module
summary: "WorkerGateway is the fixture/HTTP trust boundary; open for worker integration, protocol failures, hashing or post-MVP retry identity changes."
source:
  - "backend/gamegen_backend/worker.py: WorkerGateway, is_utf8_json, _MAX_RESPONSE_BYTES, _CONTRACT_VERSION"
  - "backend/gamegen_backend/api.py: create_app.lifespan"
  - "contracts/ai-worker/v1.request.schema.json: /properties"
  - "contracts/ai-worker/v1.result.schema.json: /oneOf"
  - "contracts/ai-worker/README.md: AI Worker HTTP Contract v1"
  - "backend/gamegen_backend/validation.py: MAX_SPEC_BYTES"
  - "contracts/game-spec/examples/lighthouse-v0.1.0.json: /actions, /endings"
  - "tests/test_game_spec.py: GameSpecTest.test_lighthouse_walkthrough"
  - "backend/tests/test_backend.py: test_http_worker_exposes_processing_and_publishes_exact_artifacts_per_version, test_negative_http_worker_results_never_publish"
status: verified
reviewed: 2026-12-08
revision: 7779c1daf7c06083bf2d374e251ea8e522eb6904
---

# Worker Gateway

The gateway converts one persisted job into candidate bytes or a stable failure. It checks envelope shape before echoed identity and byte hash. [[Job Runner]] still sends returned bytes through [[Game Validation]]; a successful HTTP call is not a published result (`worker.py: WorkerGateway.generate`, `JobRunner._generate`).

Protocol identity separates worker `contractVersion`, game `specVersion` and story `version`. The request/result schemas and backend constants must move together. [[Contract Loading]] explains how those contracts reach installed packages (`worker.py: _CONTRACT_VERSION, WorkerGateway.generate`; `v1.request.schema.json: /properties`; `v1.result.schema.json: /properties`).

## Gotchas

- The strict result variants forbid candidate data/hash fields on both failure outcomes; all outcomes carry correlated version identity (`v1.result.schema.json: /oneOf, /required`). Adding envelope fields requires producer and consumer alignment.
- Handled outcomes use HTTP 200 with `candidate`, `failed` or `unverified`. A worker can return `ENDING_UNVERIFIED` without candidate bytes; no platform search then runs (`worker.py: WorkerGateway.generate`; `v1.result.schema.json: /oneOf`).
- Schema rejection happens before identity mismatch checks. An unsupported spec version is invalid worker output, not necessarily `RESULT_MISMATCH` (`worker.py: WorkerGateway.generate`). [[Error Handling]] traces those distinctions.
- Hash the UTF-8 `specJson` bytes, including whitespace. The 400,000-byte envelope ceiling differs from the 65,536-byte artifact ceiling; schema string length is not a UTF-8 byte check (`worker.py: WorkerGateway._call`; `validation.py: MAX_SPEC_BYTES`). [[Artifact]] follows the bytes through publication.
- Non-200 responses, including redirects, fail. Redirect following and environment proxy configuration are disabled; compressed or non-JSON responses are rejected (`api.py: create_app.lifespan`, `worker.py: WorkerGateway._call`).
- The HTTP deadline does not prove remote generation stopped. Automatic retry would need an answer to worker deduplication by job ID and the absence of an attempt field (inferred; `worker.py: WorkerGateway._call`; `contracts/ai-worker/README.md: AI Worker HTTP Contract v1`). That is post-MVP retry design ([[Job Runner]]).
- Stub mode matches only the OpenAPI calibration story after stripping surrounding whitespace and returns exact fixture bytes; other stories fail with `DEMO_STORY_UNSUPPORTED`. HTTP sends the original saved story (`worker.py: WorkerGateway.__init__, WorkerGateway.generate`). [[Evaluation]] owns the fixture evidence limit.

[[Configuration]] owns mode, endpoint and deadline. [[AI Generation]] describes producer obligations that this adapter cannot establish.

## Calibration fixture

The [committed calibration JSON](../contracts/game-spec/examples/lighthouse-v0.1.0.json) encodes inspect boat → reveal key → collect key → open door → win. Its standalone test uses a test-local rule helper; [[Game Validation]] independently checks reachability (`lighthouse-v0.1.0.json: /actions, /endings`; `test_game_spec.py: GameSpecTest.test_lighthouse_walkthrough`).

## Status evidence

The adapter is implemented and covered by the local HTTP test worker, including exact per-version output and negative envelopes (`worker.py: WorkerGateway.generate`; `test_backend.py: test_http_worker_exposes_processing_and_publishes_exact_artifacts_per_version, test_negative_http_worker_results_never_publish`). [[Index#Status]] marks this boundary built, while [[AI Generation]] owns the separate real pipeline and provenance gap.
