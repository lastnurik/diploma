---
type: module
summary: "Proposed story-to-game producer; open for real worker implementation, repair, provenance or unsupported-mechanic handling."
source:
  - "docs/requirements/generation.md: Functional requirements, Non-functional requirements"
  - "docs/technology/ai-generation.md: Recommendation"
  - "contracts/ai-worker/README.md: AI Worker HTTP Contract v1"
  - "backend/gamegen_backend/worker.py: WorkerGateway.generate"
  - "backend/gamegen_backend/store.py: JobStore.enqueue"
  - "docs/decisions/scope-and-contract.md: Actors and boundaries"
  - "backend/gamegen_backend/validation.py: ArtifactValidator._check_reachability"
  - "contracts/ai-worker/v1.result.schema.json: /oneOf"
  - "backend/gamegen_backend/worker.py: WorkerGateway._call, JobRunner._generate"
status: proposed
reviewed: 2026-12-08
revision: 7779c1daf7c06083bf2d374e251ea8e522eb6904
---

# AI Generation

The intended service preserves the original request alongside interpreted intent, maps indispensable actions to supported mechanics, generates a candidate, validates/repairs bounded errors and reports candidate or safe failure. A real model pipeline is not supplied by the backend adapter (verified boundary: `worker.py: WorkerGateway.generate`; intended pipeline: `docs/requirements/generation.md: Functional requirements`). [[Worker Gateway]] owns integration; [[Constrained Game Data]] records the provisional representation choice.

## Gotchas

- A schema-valid output can omit the story's central action or claim an equivalent genre incorrectly. [[Story Fidelity]] owns the human evidence and simplification obligation (`docs/requirements/generation.md: Functional requirements`, GEN-F01/02).
- Producer checks do not replace the platform publication gate. [[Game Validation]] independently checks every returned candidate (verified; `worker.py: JobRunner._generate`).
- Model repair revises a candidate using failing checks; automatic retry repeats processing; transport replay returns existing work; deliberate regeneration makes another version. Only the latter two have implemented platform semantics (verified; `store.py: JobStore.enqueue`, `worker.py: JobRunner`). The MVP has no automatic platform retry; the generation service owns and documents its repair bound ([[Decisions#MVP decisions (2026-12-08)]]).
- Model identity/configuration, attempts and validation findings need a separate run record. `source: worker` cannot establish them (verified; `worker.py: WorkerGateway.generate`). The provider section below owns provenance and credential boundaries.

`docs/requirements/generation.md: Functional requirements` defines intended acceptance; [[Evaluation]] separates calibration from held-out measurement and browser completion.

## Provider, acceptance and provenance

An external model provider is optional in the architecture; the MVP policy chooses a hosted API, with the vendor still unselected (`docs/decisions/scope-and-contract.md: Actors and boundaries`). Provider credentials belong in the generation service. The optional platform-to-worker bearer token is a different secret (verified token handling: `worker.py: WorkerGateway._call`; proposed placement: `contracts/ai-worker/README.md: AI Worker HTTP Contract v1`). The worker should forward only story and generation instructions to its provider, excluding platform IDs; the gateway cannot inspect that remote behavior.

GEN-N02 calls for schema version, prompt/corpus identity, model/configuration, timestamps, attempt count, validation outcome and artifact hash (`docs/requirements/generation.md: Non-functional requirements`). The platform stores no interpreted intent, repair history, model configuration or winning witness (verified; `store.py: _SCHEMA`; `validation.py: ArtifactValidator._check_reachability`). [[Evaluation]] owns reproducibility evidence; Provider policy is decided (hosted API with structured output and no training on inputs; only story, hints and instructions sent; run model/config recorded); the vendor remains in [[Open Questions]] ([[Decisions#MVP decisions (2026-12-08)]]). The repair bound belongs to the generation service.

Older GEN-F03/F09 acceptance says worker results are ready. The implemented worker protocol returns `candidate`, `failed` or `unverified`; only platform validation and publication establish ready (verified; `v1.result.schema.json: /oneOf`; `worker.py: JobRunner._generate`). [[Worker Gateway]] owns protocol alignment. Intended repair must rerun full validation and retain safe findings, without exposing private model traces (`docs/requirements/generation.md: Functional requirements`, GEN-F07/10).
