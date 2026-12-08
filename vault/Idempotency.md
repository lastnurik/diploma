---
type: concept
summary: "Submission replay prevents duplicate work; open for transport retries, regenerated versions or changes to admission ordering."
source:
  - "backend/gamegen_backend/store.py: JobStore.enqueue"
  - "backend/gamegen_backend/api.py: create_app.submit_story"
  - "contracts/story-api/v1.openapi.json: /paths/~1api~1v1~1stories/post"
  - "backend/gamegen_backend/worker.py: WorkerGateway.generate"
status: verified
reviewed: 2026-12-08
revision: 7779c1daf7c06083bf2d374e251ea8e522eb6904
---

# Idempotency

An idempotency key identifies an accepted submission, not a fresh execution request. Matching replay returns the existing job's latest state without generation. Deliberate regeneration creates another [[Story Version]] using the existing story ID and a fresh key or no key. Automatic retry and model repair are not implemented by either operation (`store.py: JobStore.enqueue`; `api.py: create_app.submit_story`).

## Ordering hazards

Request validation still runs before replay. Store replay then precedes generation-disabled and active-capacity checks, so accepted work remains replayable while fresh work is refused (`api.py: create_app.submit_story`, `store.py: JobStore.enqueue`). [[Story API]] owns that public boundary.

Replay compares saved story text exactly. A version-one replay must omit `storyId`, matching its original creation request; adding the returned ID changes the submission identity. Later-version replays require the saved story ID. HTTP passes saved whitespace unchanged, while fixture matching strips it (`store.py: JobStore.enqueue`, `worker.py: WorkerGateway.generate`).

Keys are unique in the workspace with no expiry or per-user namespace in the store. Introducing retention, ownership or terminal-job retry must revisit that scope (`store.py: _SCHEMA, JobStore.enqueue`). [[Architecture]] explains the current trust boundary; Retention, ownership and automatic retry are post-MVP ([[Decisions#MVP decisions (2026-12-08)]]).
