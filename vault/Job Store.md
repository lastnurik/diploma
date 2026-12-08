---
type: module
summary: "JobStore owns local locking, durable transitions and upgrades; open for persisted fields, queue admission, recovery or publication changes."
source:
  - "backend/gamegen_backend/store.py: JobStore, _SCHEMA, _JOB_COLUMNS"
  - "backend/tests/test_backend.py: test_store_recovers_processing_and_rejects_duplicate_publication_and_competing_backend, test_store_reopens_a_workspace_from_before_the_stack_change"
  - "backend/gamegen_backend/worker.py: JobRunner.run, JobRunner._flush_failure"
status: verified
reviewed: 2026-12-08
revision: 7779c1daf7c06083bf2d374e251ea8e522eb6904
---

# Job Store

One SQLite jobs table is the durable source for stories, versions, statuses, replay keys and artifact bytes. A process-local lock serializes store operations; an exclusive SQLite owner prevents a second backend from interpreting live processing as interrupted (`store.py: JobStore.__init__, _SCHEMA`). [[Architecture]] owns the deployment trust boundary; [[Generation Job]] owns model meaning.

Publication and failure updates only match processing rows. The schema couples status to artifact/failure presence. Changing lifecycle rules requires keeping these constraints, conditional writes and the API view consistent (`store.py: _SCHEMA, JobStore.publish, JobStore.fail, Job.view`).

## Gotchas

- `CREATE TABLE IF NOT EXISTS` does not upgrade existing tables. Startup explicitly migrates missing `spec_version`; new columns and constraints need their own migration and old-workspace evidence (`store.py: JobStore.__init__`).
- Field additions touch creation SQL, inserts, `_JOB_COLUMNS`, `Job` construction and possibly `Job.view`. Existing source labels are normalized while loading; do not remove compatibility accidentally (`store.py: JobStore.enqueue, JobStore._job`).
- Recovery and initialization share the exclusive startup transaction. Multiple processes per database would require a different ownership/recovery design (`store.py: JobStore.__init__`).
- The process lock serializes callers but does not make several SQL statements atomic: the connection uses autocommit outside explicit transactions. Claim updates the row before reading it back; a read error after that update can leave work processing without returning it to the runner (inferred; `store.py: JobStore.__init__, JobStore.claim_next`). Post-MVP retry design must make attempt reservation atomic with claiming ([[Job Runner]]).
- [[Idempotency]] lookup precedes worker-enabled and active-capacity checks. These are admission semantics, not just implementation order (`store.py: JobStore.enqueue`).
- A failed failure-write stalls [[Job Runner]] before later claims. Returning false from a guarded write differs from throwing a database error (`worker.py: JobRunner.run, JobRunner._flush_failure`).
- Requeueing a failed/unverified row would have to clear its `failure` in the same transition: `_SCHEMA` forbids failure data on queued/processing rows, and `fail`/`publish` only accept processing rows. Active capacity currently counts queued plus processing, not failed rows (`store.py: _SCHEMA, JobStore.enqueue, JobStore.fail, JobStore.publish`). Requeue is post-MVP retry design ([[Job Runner]]).
- No attempt count, retry lineage or event history is persisted. Replay reuses a record; regeneration creates a version; automatic retry is deferred past the MVP ([[Decisions#MVP decisions (2026-12-08)]]) (`store.py: _SCHEMA`).

[[Artifact]] covers digest verification on reads. [[Backend Tests]] locates concurrent replay, competing-owner and legacy-schema checks.
