---
type: model
summary: "Artifact ties ready jobs to exact validated bytes; open for publication, download caching, provenance or storage changes."
source:
  - "backend/gamegen_backend/worker.py: WorkerGateway.generate"
  - "backend/gamegen_backend/validation.py: ArtifactValidator.verify, VerifiedGame"
  - "backend/gamegen_backend/store.py: JobStore.publish, JobStore.artifact, _SCHEMA"
  - "backend/gamegen_backend/api.py: create_app.read_artifact"
status: verified
reviewed: 2026-12-08
revision: aaf45e40f1e2ef63e9d251637e5bd9883d000ba1
---

# Artifact

Artifact identity spans four boundaries: gateway checks the worker's candidate digest, validation retains the exact bytes, publication stores those bytes with metadata, and delivery rechecks the stored digest. Reserializing equivalent JSON breaks this agreement (`worker.py: WorkerGateway.generate`; `validation.py: ArtifactValidator.verify`; `store.py: JobStore.publish, JobStore.artifact`). [[Game Spec]] owns gameplay meaning; [[Generation Job]] owns publication state.

## Gotchas

- Only ready records carry artifacts. New versions preserve earlier ready records; neither latest-story selection nor a worker message substitutes for the published artifact ID (`store.py: _SCHEMA, JobStore.enqueue, JobStore.publish`).
- `source: worker` establishes the gateway path, not a model/provider identity or proof that AI ran. [[AI Generation]] and [[Evaluation]] describe the missing provenance evidence (`worker.py: WorkerGateway.generate`).
- Hash corruption raises a database error before caching is considered; it produces a workspace-unavailable response rather than serving suspect data (`store.py: JobStore.artifact`; `api.py: create_app.database_error, create_app.read_artifact`).
- Download verifies integrity, not a fresh run of today's validator. Updating validation rules does not retroactively establish that old ready artifacts satisfy them (`store.py: JobStore.artifact`). [[Contract Loading]] records the historical-version migration hazard.
- The ETag represents byte identity; the route supports conditional reads and uses private revalidation. Keep response caching and integrity checks aligned when moving storage (`api.py: create_app.read_artifact`).
- Platform metadata and raw bytes share the jobs table today. Storage migration must preserve both exact bytes and their terminal-state relationship (`store.py: _SCHEMA`). [[Job Store]] owns upgrade hazards.

[[Browser Runtime]] describes the proposed consumer that must fetch the exact selected artifact. [[Backend Tests]] locates byte-preservation and duplicate-publication checks.
