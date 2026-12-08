---
type: concept
summary: "Data-model map; open for identity, versioning, persistence or schema-boundary changes."
source:
  - "backend/gamegen_backend/store.py: _SCHEMA, Job"
  - "backend/gamegen_backend/validation.py: VerifiedGame"
  - "contracts/game-spec/v0.1.0.schema.json: /required"
  - "docs/architecture.md: How it works"
status: verified
reviewed: 2026-12-08
revision: 7779c1daf7c06083bf2d374e251ea8e522eb6904
---

# Data Models

The implemented persistence model is one jobs table, not the separate accounts/projects/versions tables in the proposed architecture (`store.py: _SCHEMA`). Use these notes for cross-file meaning:

- [[Generation Job]] — durable identity, lifecycle and interruption invariants.
- [[Story Version]] — why regeneration preserves earlier inputs and results.
- [[Artifact]] — exact validated bytes, provenance limits and publication/delivery identity.
- [[Game Spec]] — gameplay data kept separate from platform metadata.
- [[Job Store]] — physical persistence, upgrades and guarded transitions.
- [[Idempotency]] — replay identity and admission ordering.

`VerifiedGame` carries bytes and hash from validation to storage; it is not another persisted table (`validation.py: VerifiedGame`, `store.py: JobStore.publish`). [[Game Validation]] explains the evidence that creates it.

Accounts, projects and per-user ownership are intended wider-platform models (proposed; `docs/architecture.md: How it works`). [[Requirements]] records that scope; Accounts and per-user ownership are deferred until after the MVP ([[Decisions#MVP decisions (2026-12-08)]]).
