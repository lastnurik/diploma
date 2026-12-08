---
type: model
summary: "Story-version identity preserves inputs across regeneration; open for editing, version selection, retry lineage or history changes."
source:
  - "backend/gamegen_backend/store.py: _SCHEMA, JobStore.enqueue, JobStore._next_version"
  - "backend/tests/test_backend.py: test_http_worker_exposes_processing_and_publishes_exact_artifacts_per_version"
  - "backend/gamegen_backend/api.py: create_app.read_job"
  - "contracts/story-api/v1.openapi.json: /components/schemas/StoryInput"
status: verified
reviewed: 2026-12-08
revision: 7779c1daf7c06083bf2d374e251ea8e522eb6904
---

# Story Version

A story ID groups sequential inputs, while each new version gets its own job. Earlier rows and ready artifacts remain available; there is no separate story or version table (`store.py: _SCHEMA, JobStore.enqueue, JobStore._next_version`). [[Generation Job]] owns lifecycle, and [[Artifact]] owns exact-result identity.

## Gotchas

- Regeneration creates a new version even for unchanged text. Replay returns an existing job without allocating one; automatic retry and model repair are absent. [[Idempotency]] explains why these operations cannot be interchanged (`store.py: JobStore.enqueue`).
- Version counts accepted submissions, including deliberate edits; it is not a retry budget or a lineage reference to a failed parent (`store.py: JobStore._next_version, _SCHEMA`). Automatic retry is post-MVP; an author's retry is a new version ([[Decisions#MVP decisions (2026-12-08)]]).
- The store's API preserves earlier text by exposing no input-update operation, while the frozen `Job` only freezes the snapshot. It does not make arbitrary database edits impossible (`store.py: Job, JobStore`).
- Editing from an older selection still allocates `max(version)+1` for the story. The input carries neither base version nor parent job, so the stored grouping does not establish a branch or explicit predecessor link (`store.py: JobStore._next_version, _SCHEMA`; `v1.openapi.json: /components/schemas/StoryInput`). The MVP keeps no ancestry pointer, and simultaneous submissions become consecutive versions ([[Decisions#MVP decisions (2026-12-08)]]).
- An unknown story ID and an exhausted version sequence are rejected; new input must not silently invent or replace an existing story (`store.py: JobStore._next_version`).

[[Authoring Interface]] describes proposed explicit version selection; the current status route reads a job, not a story catalogue (`api.py: create_app.read_job`). The MVP keeps versions linear with no parent pointer, adds a version list and saved-input read, and treats simultaneous submissions as consecutive versions ([[Decisions#MVP decisions (2026-12-08)]]).
