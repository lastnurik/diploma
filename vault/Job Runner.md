---
type: module
summary: "JobRunner claims one SQLite job at a time, validates and publishes candidates, and retries failure persistence but never generation."
source:
  - "backend/gamegen_backend/worker.py: JobRunner"
  - "backend/gamegen_backend/api.py: create_app.lifespan"
  - "backend/gamegen_backend/store.py: JobStore.publish, JobStore.fail, JobStore.__init__"
status: verified
reviewed: 2026-12-08
revision: aaf45e40f1e2ef63e9d251637e5bd9883d000ba1
---

# Job Runner

The runner separates request lifetime from durable processing. The application starts one runner for an enabled worker; it claims one job at a time, obtains bytes through [[Worker Gateway]], calls [[Game Validation]], then requests publication through [[Job Store]]. A worker success cannot skip this gate. Sources: `api.py: create_app.lifespan`, `worker.py: JobRunner.run, JobRunner._generate`.

Replay returns existing work through [[Idempotency]]; regeneration creates another story version through [[Story API]]. The runner implements neither automatic generation retry nor model repair. Its only retry is persisting a pending failure (`worker.py: JobRunner._flush_failure`). [[Open Questions]] holds the undecided retry design.

## Gotchas

- Failure persistence runs before the next claim. A SQLite error retains one in-memory pending pair and blocks later jobs until a write returns normally. A restart loses that pair and instead applies [[Generation Job]] interruption recovery (`worker.py: JobRunner.run, JobRunner._flush_failure`; `store.py: JobStore.__init__`).
- A normally returning failure write clears the pair even if its guarded update changed no row. A rejected publication is also abandoned without a second publication attempt (`worker.py: JobRunner._flush_failure, JobRunner._generate`).
- A database exception during publication is caught as an unexpected processing error and mapped to `INTERNAL_ERROR`; it does not retry generation or publication (`worker.py: JobRunner._generate`).
- Cancelling and awaiting the runner is not a guarantee that already dispatched database or validation thread work has finished. Shutdown closes the shared store after task cancellation; changing this lifecycle needs a thread-completion check (inferred; `api.py: create_app.lifespan`, `worker.py: JobRunner._generate`). This uncertainty is tracked in [[Open Questions]].
- There is no persisted attempt count, backoff or repair history. Adding retries changes cross-file identity/recovery assumptions, not just this loop (`worker.py: JobRunner`, `store.py: _SCHEMA`).

[[Configuration]] explains the polling delay versus HTTP deadline. [[Backend Tests]] locates evidence for processing, publication, failure and restart behavior without implying those tests were executed when this note was written.
