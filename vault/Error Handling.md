---
type: module
summary: "Error handling separates rejected requests, worker failures and terminal validation outcomes; open for failure codes, public messages or post-MVP retry eligibility."
source:
  - "backend/gamegen_backend/problems.py: ApiProblem, GenerationFailure, FAILURE_MESSAGES, problem"
  - "backend/gamegen_backend/api.py: create_app.api_error, create_app.database_error"
  - "backend/gamegen_backend/worker.py: WorkerGateway.generate, WorkerGateway._call, JobRunner._generate"
  - "backend/gamegen_backend/store.py: JobStore.fail"
  - "contracts/ai-worker/v1.result.schema.json: /properties/errorCode"
  - "backend/gamegen_backend/validation.py: ArtifactValidator.verify"
status: verified
reviewed: 2026-12-08
revision: 7779c1daf7c06083bf2d374e251ea8e522eb6904
---

# Error Handling

Request rejection and job failure are different outcomes. API problems return an HTTP error before a job is accepted; generation/validation failures are persisted and later exposed through the job view. Provider messages do not become public messages; known codes map to the platform's vocabulary (`api.py: create_app.api_error, create_app.database_error`; `store.py: Job.view`; `problems.py: problem`). [[Story API]] owns admission; [[Generation Job]] owns terminal status.

## Gotchas

- `ENDING_UNVERIFIED` means incomplete verification, not unreachable gameplay. It can originate in [[Worker Gateway]] or [[Game Validation]]; both map to unverified (`worker.py: WorkerGateway.generate`; `store.py: JobStore.fail`).
- Transport, envelope, identity, schema and semantic failures are separate layers. Schema validation may reject a bad version before correlation runs (`worker.py: WorkerGateway.generate, WorkerGateway._call`).
- Unexpected processing exceptions, including publication errors, map to `INTERNAL_ERROR`. A later SQLite failure persisting that outcome is retried by [[Job Runner]] and can block the queue (`worker.py: JobRunner._generate, JobRunner._flush_failure`).
- The result schema, local failure vocabulary and public view must agree. An unknown code passed into `problem()` has no fallback message (`problems.py: FAILURE_MESSAGES, problem`; `v1.result.schema.json: /properties/errorCode`).
- Safe error codes do not establish content moderation. `UNSAFE_CONTENT` is a worker-reported outcome; platform validation has no narrative-safety checker (`worker.py: WorkerGateway.generate`; `validation.py: ArtifactValidator.verify`).

The MVP has no automatic retry, so a failure code is final for its job; retry eligibility and exhaustion codes are post-MVP design in [[Job Runner]] ([[Decisions#MVP decisions (2026-12-08)]]). Replay and regeneration retain the separate meanings documented in [[Idempotency]].
