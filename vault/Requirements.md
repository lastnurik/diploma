---
type: concept
summary: "Proposed acceptance map; open to trace product obligations and distinguish them from the smaller implemented backend."
source:
  - "docs/requirements.md: Functional requirements and acceptance, Non-functional requirements and acceptance, Alignment and open decisions"
  - "backend/gamegen_backend/api.py: create_app"
  - "backend/gamegen_backend/worker.py: JobRunner"
  - "docs/requirements/platform.md: Platform Requirements, Draft API contract for review"
  - "docs/requirements/generation.md: Functional requirements"
  - "docs/requirements/frontend.md: Functional requirements"
  - "docs/use-cases.md: Author Use Cases"
  - "backend/gamegen_backend/store.py: _SCHEMA"
status: proposed
reviewed: 2026-12-08
revision: 7779c1daf7c06083bf2d374e251ea8e522eb6904
---

# Requirements

The requirements define intended acceptance, not empirical user validation or an implementation checklist already completed. Must/Should priorities and source provenance are recorded in the requirements document; questionnaire records do not confirm them (`docs/requirements.md: Requirements Specification`). [[Project Scope]] explains the outcome; [[User Research]] explains the evidence gap.

- [[AI Generation]] — intent mapping, bounded repair and reproducible output evidence (`docs/requirements/generation.md: Functional requirements`).
- [[Authoring Interface]] — author goals, accessibility, truthful progress, selected-version play and recovery (`docs/use-cases.md: Author Use Cases`; `docs/requirements/frontend.md: Functional requirements`).
- [[Evaluation]] — distinct observations needed to establish acceptance.

The implemented contract is smaller than the proposed resource model: no account/project catalogue routes, separate form parameters, generating/validating states or automatic retries are supplied by current code (verified; `api.py: create_app`, `worker.py: JobRunner`). [[Architecture]] and [[Story API]] are authoritative for current behavior.

Changes to acceptance scope need corresponding source/diagram/test alignment; do not silently redefine old requirements as delivered (`docs/requirements.md: Alignment and open decisions`). [[Decisions#MVP decisions (2026-12-08)]] records how the MVP reads these requirements; [[Open Questions]] keeps the remaining choices.

## Platform scope

Intended platform scope includes authenticated projects, immutable versions, asynchronous handoff, bounded retries/timeouts, audit events and authorized delivery of approved artifacts. The draft endpoint table is for review (`docs/requirements/platform.md: Platform Requirements, Draft API contract for review`). The local code has guarded story/job/artifact persistence but no owner model, broker handoff, event history or retry budget (verified; `api.py: create_app`; `store.py: _SCHEMA`; `worker.py: JobRunner`). [[Architecture]] defines the implemented trust boundary; [[Artifact]] owns exact publication identity.

The proposed convenience retry creates a preserved new version; normal submission can implement deliberate regeneration. Transport replay, internal retry and model repair remain distinct (`docs/requirements/platform.md: Platform Requirements`, PLAT-F03/F06/F15). [[Idempotency]] defines implemented replay; the MVP uses regeneration as retry and defers access policy ([[Decisions#MVP decisions (2026-12-08)]]); [[Backend Tests]] covers the local subset rather than the full acceptance set.
