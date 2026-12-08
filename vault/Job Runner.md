---
type: module
summary: "JobRunner claims one SQLite job at a time, validates and publishes candidates, and retries failure persistence but never generation."
source:
  - "backend/gamegen_backend/worker.py: JobRunner"
  - "backend/gamegen_backend/api.py: create_app.lifespan"
  - "backend/gamegen_backend/store.py: JobStore.publish, JobStore.fail, JobStore.__init__"
status: verified
reviewed: 2026-12-08
revision: 7779c1daf7c06083bf2d374e251ea8e522eb6904
---

# Job Runner

The runner separates request lifetime from durable processing. The application starts one runner for an enabled worker; it claims one job at a time, obtains bytes through [[Worker Gateway]], calls [[Game Validation]], then requests publication through [[Job Store]]. A worker success cannot skip this gate. Sources: `api.py: create_app.lifespan`, `worker.py: JobRunner.run, JobRunner._generate`.

Replay returns existing work through [[Idempotency]]; regeneration creates another story version through [[Story API]]. The runner implements neither automatic generation retry nor model repair. Its only retry is persisting a pending failure (`worker.py: JobRunner._flush_failure`). The MVP has no automatic platform retry; authors retry by regenerating ([[Decisions#MVP decisions (2026-12-08)]]).

## Gotchas

- Failure persistence runs before the next claim. A SQLite error retains one in-memory pending pair and blocks later jobs until a write returns normally. A restart loses that pair and instead applies [[Generation Job]] interruption recovery (`worker.py: JobRunner.run, JobRunner._flush_failure`; `store.py: JobStore.__init__`).
- A normally returning failure write clears the pair even if its guarded update changed no row. A rejected publication is also abandoned without a second publication attempt (`worker.py: JobRunner._flush_failure, JobRunner._generate`).
- A database exception during publication is caught as an unexpected processing error and mapped to `INTERNAL_ERROR`; it does not retry generation or publication (`worker.py: JobRunner._generate`).
- Cancelling and awaiting the runner is not a guarantee that already dispatched database or validation thread work has finished. Shutdown closes the shared store after task cancellation; so a thread can still write to a store being closed (inferred; `api.py: create_app.lifespan`, `worker.py: JobRunner._generate`). This is a known defect to fix in the MVP: on shutdown the runner stops claiming, waits with a bound for its in-flight thread call, then the store closes; startup interruption recovery covers work that misses the bound.
- There is no persisted attempt count, backoff or repair history. Adding retries changes cross-file identity/recovery assumptions, not just this loop (`worker.py: JobRunner`, `store.py: _SCHEMA`).

## Post-MVP retry design

Automatic retry is deferred, not rejected. A future design must settle: what the limit counts (total attempts or retries); retry inside one job versus linked replacement jobs, kept distinct from [[Story Version]]; which failure codes are eligible, including unverified outcomes; when an attempt is counted durably and how its reservation is atomic with claiming ([[Job Store]] autocommit hazard); crash behavior; worker deduplication and whether the worker protocol needs an attempt identity ([[Worker Gateway]]); scheduling delayed retries without blocking later jobs; the code exposed on exhaustion ([[Error Handling]]); public API fields; and requeue that clears failure while preserving history and capacity.

[[Configuration]] explains the polling delay versus HTTP deadline. [[Backend Tests]] locates evidence for processing, publication, failure and restart behavior without implying those tests were executed when this note was written.
