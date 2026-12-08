---
type: model
summary: "Defines persisted job/story-version identity, terminal states, idempotent replay, artifact invariants and startup interruption recovery."
source:
  - "backend/gamegen_backend/store.py: Job, _SCHEMA, JobStore.enqueue, JobStore.fail, JobStore.__init__"
  - "backend/gamegen_backend/worker.py: WorkerGateway.generate"
  - "contracts/ai-worker/v1.result.schema.json: /oneOf"
  - "contracts/story-api/v1.openapi.json: /components/schemas/Job"
  - "backend/gamegen_backend/validation.py: ArtifactValidator._check_reachability"
status: verified
reviewed: 2026-12-08
revision: 7779c1daf7c06083bf2d374e251ea8e522eb6904
---

# Generation Job

A job binds a saved [[Story Version]] to one processing outcome. The frozen `Job` is a snapshot of a mutable database row, not an event stream. Story input is preserved by the store's exposed operations; platform identity stays outside [[Game Spec]]. Sources: `store.py: Job, JobStore.enqueue, _SCHEMA`.

The public lifecycle is `queued → processing → ready | failed | unverified`. Generation and validation share `processing`. Terminal publication/failure writes only match processing rows. Ready requires artifact metadata and exact bytes; failed/unverified require a failure code and prohibit artifact fields (`store.py: _SCHEMA, JobStore.claim_next, JobStore.publish, JobStore.fail`). [[Artifact]] explains the cross-file byte invariant.

## Gotchas

- `ENDING_UNVERIFIED` has two origins: worker-reported exhaustion without a candidate, and the platform's own search exhaustion. The same stored terminal state does not identify which checker stopped (`worker.py: WorkerGateway.generate`, `validation.py: ArtifactValidator._check_reachability`). [[Game Validation]] explains what each outcome proves.
- Startup changes processing rows to failed with `JOB_INTERRUPTED`, preserving queued and terminal rows. There is no persisted attempt count or retry lineage (`store.py: JobStore.__init__, _SCHEMA`). Automatic retry is deferred past the MVP and repair belongs to the generation service ([[Decisions#MVP decisions (2026-12-08)]]).
- [[Idempotency]] replay returns the latest existing state, even terminal failure. Regeneration creates a new job/version, using a fresh key or no key. Neither operation is an automatic retry (`store.py: JobStore.enqueue`).
- Changes to stored fields also affect explicit row projection, dataclass construction and API serialization. Storage `failure` becomes public `error`; artifact bytes are in `spec` and are excluded from the snapshot (`store.py: _JOB_COLUMNS, Job, Job.view`).
- New creation SQL does not migrate existing workspaces. [[Job Store]] owns the explicit upgrade path and legacy compatibility (`store.py: JobStore.__init__`).

[[Story API]] defines submission/polling; [[Job Runner]] owns orchestration; [[Error Handling]] owns safe terminal messages.
