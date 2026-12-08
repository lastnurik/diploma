---
type: concept
summary: "Entry point to the implemented local backend, provisional game contract, missing generator/runtime integrations, and project evidence."
source:
  - "backend/gamegen_backend/api.py: create_app"
  - "backend/gamegen_backend/worker.py: WorkerGateway.generate"
  - "docs/proposal.md: Identification"
  - "README.md: AI-Assisted Browser Game Generation"
  - "backend/gamegen_backend/store.py: JobStore, _SCHEMA"
  - "backend/gamegen_backend/validation.py: ArtifactValidator.verify"
  - "backend/tests/test_backend.py: test_http_worker_exposes_processing_and_publishes_exact_artifacts_per_version, test_negative_http_worker_results_never_publish, test_validation_of_schema_references_rules_and_lose_precedence"
  - "contracts/game-spec/v0.1.0.schema.json: /required"
  - "tests/test_game_spec.py: GameSpecTest"
  - "docs/requirements/generation.md: Functional requirements"
  - "docs/requirements/frontend.md: Functional requirements"
  - "docs/technology/browser-runtime.md: Recommendation and implementation boundary"
  - "prototype/README.md: Design status"
  - "tests/evaluation-prompts.md: Fixed inputs"
  - "docs/evidence/questionnaire.md: Collection and analysis"
  - "tools/create-google-survey.gs: createCreatorSurvey"
status: verified
reviewed: 2026-12-08
revision: 7779c1daf7c06083bf2d374e251ea8e522eb6904
---

# Index

The local backend accepts stories, persists jobs and publishes independently validated game bytes (verified; `api.py: create_app`, `worker.py: JobRunner._generate`). A storyline-to-playable-browser-game product is still the intended outcome (proposed; `docs/proposal.md: Aim and preliminary objectives`).

## Status

| Component | State | Owner | Main gap | Note |
| --- | --- | --- | --- | --- |
| Story API | built | platform/backend | Version list, saved-input read and author hint fields decided, not built | [[Story API]] — implemented submission/status contract and checks |
| Job persistence/runner | partial | platform/backend | No story/version listing or stored-input read for R-10/R-11 | [[Job Store]] and [[Job Runner]] — durable transitions and orchestration |
| Worker gateway | built | platform/backend | Real-worker run evidence remains separate from adapter tests | [[Worker Gateway]] — fixture/HTTP protocol boundary |
| Game validation | built | generation/validation | Winning-path return decided, not built; no browser-rule equivalence evidence | [[Game Validation]] — finite-model publication gate |
| Game-spec contract | built | generation/validation + team | Producer/runtime integration and owner review remain | [[Game Spec]] — executable schema, rules and fixture checks |
| AI generation service | proposed | generation/validation | Real model pipeline, repair and run provenance | [[AI Generation]] — intended producer obligations |
| Authoring interface | proposed | frontend/UX | Static storyboard only; live form/progress/Play integration | [[Authoring Interface]] — intended client and API gaps |
| Browser runtime | proposed | frontend/UX | Interpreter, controls and browser completion proof | [[Browser Runtime]] — rule agreement and engine proof gate |
| Evaluation evidence | partial | team | Real generation, observed browser ending and fidelity results | [[Evaluation]] — local checks versus integrated evidence |
| User research evidence | partial | team | Export provenance and qualifying direct discussions | [[User Research]] — instrument and evidence boundaries |

States: **built** = implemented and covered by backend tests; **partial** = some implementation with the named gap; **proposed** = documented intent only; **missing** = required outcome with neither design nor code. States describe the named boundary, not approval or complete product delivery. [[Project Scope#Ownership]] maps owner areas to people and shared responsibilities.

## Decided, not built

Work that [[Decisions#MVP decisions (2026-12-08)]] settled but the code does not yet contain. Remove an item in the change that lands it, and update its Status row.

- **Shutdown drain fix** (backend): wait for the in-flight thread call before closing the store. [[Job Runner]]
- **Version list and saved-input read routes** (backend, frontend review): R-10/R-11 reads in the Story API contract. [[Story API]]
- **Optional author hint fields** (team): genre intent, goal and main action in the Story API input and worker request. [[Authoring Interface]]
- **Winning-path return** (generation): the validator returns its winning action sequence for browser replay. [[Game Validation]]
- **Phaser fixture proof of concept** (frontend): the engine confirmation gate, with PixiJS 8 as fallback. [[Browser Runtime]]
- **Runtime safety policy** (frontend): text-only rendering and a same-origin CSP without inline script or `eval`. [[Browser Runtime]]
- **Per-branch corpus annotations** (team): list each required route so evaluation can play every one. [[Story Fidelity]]
- **Provider vendor and model** (generation): choose within the decided policy; still an [[Open Questions]] entry. [[AI Generation]]

## Start by role

- **frontend/UX** → [[Authoring Interface]] for result/selection flow, [[Browser Runtime]] for game rules and controls, [[Prototype]] for illustrative screens, [[Story API]] for the consumer contract.
- **platform/backend** → [[Story API]] for admission and responses, [[Job Store]] for persistence/migrations, [[Job Runner]] for processing, [[Generation Job]] for identity/state, [[Error Handling]] for safe outcomes.
- **generation/validation** → [[AI Generation]] for producer obligations, [[Worker Gateway]] for exchange identity, [[Game Spec]] for shared rules, [[Game Validation]] for proof, [[Story Fidelity]] for narrative acceptance.

## Choose a task

- [[Architecture]] — locate implemented boundaries and distinguish them from the intended system.
- [[Data Models]] — find the identity and persistence invariants affected by a data change.
- [[Tech Stack]] — distinguish installed dependencies from provisional technology choices.
- [[Decisions]] — find rationale and alternatives before changing a boundary.
- [[Open Questions]] — find unresolved choices and evidence gaps before assuming an answer.
- [[Project Scope]] — understand the audience, delivery boundaries, ownership, sequencing and relayed supervisor guidance.
- [[Requirements]] — trace intended acceptance behavior without treating it as delivered functionality.
- [[Evaluation]] — distinguish backend checks from generation, browser and fidelity evidence.
- [[Project Tooling]] — find backlog and survey workflows outside the product architecture.

The first contract's implemented schema and validator constrain the game family; [[Constrained Game Data]] records the provisional reason for that boundary. [[Prototype]] explains what the static interface demonstrates and what still needs implementation.

Maintenance: [[Vault Walkthroughs]] records source-comparison tasks and validation evidence.
