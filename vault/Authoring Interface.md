---
type: module
summary: "Proposed author workflow; open for story forms, truthful job progress, result selection or failure recovery."
source:
  - "docs/requirements/frontend.md: Functional requirements, Key user flows and planned screen links"
  - "prototype/README.md: Screen and requirement mapping"
  - "backend/gamegen_backend/api.py: create_app.submit_story, create_app.read_job"
  - "contracts/story-api/v1.openapi.json: /components/schemas/StoryInput"
  - "backend/gamegen_backend/store.py: Job.view, JobStore.fail"
  - "contracts/game-spec/v0.1.0.schema.json: /properties/simplifications"
  - "docs/use-cases.md: Author Use Cases"
  - "diagrams/use-case.mmd: flowchart LR"
  - "docs/requirements/frontend.md: Non-functional requirements for the client"
status: proposed
reviewed: 2026-12-08
revision: 7779c1daf7c06083bf2d374e251ea8e522eb6904
---

# Authoring Interface

The intended interface lets an author review input, follow persisted progress, inspect simplifications, choose a ready version and play or deliberately regenerate it. `docs/use-cases.md: Author Use Cases` traces the goals; `docs/requirements/frontend.md: Functional requirements` defines acceptance intent. [[Prototype]] represents the flow without implementing it (`docs/requirements/frontend.md: Key user flows and planned screen links`).

## Gotchas

- Current HTTP input accepts story text and optional story ID, not separate genre/goal/action fields (verified; `v1.openapi.json: /components/schemas/StoryInput`). [[Story API]] is authoritative until the decided optional hint fields are added to the contract ([[Decisions#MVP decisions (2026-12-08)]]).
- Current public processing is one state and includes a separate unverified terminal outcome. Do not fabricate generating/validating progress from static screens (verified; `store.py: Job.view, JobStore.fail`). [[Generation Job]] owns actual lifecycle.
- Job status omits saved story text and simplifications. The ready artifact contains simplifications, but the current API has no saved-input read route for restoring an edit/regeneration form after reload (verified; `store.py: Job.view`; `api.py: create_app`; `v0.1.0.schema.json: /properties/simplifications`). [[Story API]] identifies this retrieval gap; the MVP adds a saved-input read route ([[Decisions#MVP decisions (2026-12-08)]]).
- Connection uncertainty is not a server failure. Rechecking status is transport recovery; deliberate regeneration makes a new version. Neither is automatic generation retry or model repair (`docs/requirements/frontend.md: Functional requirements`, FE-09/11). [[Idempotency]] explains actual replay.
- There is no list/history endpoint or lookup by `(storyId, version)`; an older result can currently be fetched only with a known job/artifact ID. Story ID alone cannot populate a version selector (`api.py: create_app`; `v1.openapi.json: /paths`). [[Story Version]] explains max-plus-one regeneration without base-version/parent lineage; the MVP adds a per-story version list ([[Decisions#MVP decisions (2026-12-08)]]).
- Selecting an older ready result must retain its artifact identity even after another version begins (`docs/requirements/frontend.md: Functional requirements`, FE-08). [[Artifact]] owns the implemented invariant.

[[Story Fidelity]] explains what the author must learn about substitutions; [[Browser Runtime]] owns gameplay after selection. Genre, goal and main action become optional structured hints in the Story API and worker request ([[Decisions#MVP decisions (2026-12-08)]]); not yet in either contract.

## Author goals and accessibility

The proposed goals are enter/review input → submit once → follow persisted progress → inspect substitutions → play to an ending; authors can reopen a selected version or revise a retained request into a new version. System generation, validation and publication are responsibilities rather than extra author actions (`docs/use-cases.md: Author Use Cases`). The use-case diagram associates actors with goals, not execution order (`diagrams/use-case.mmd: flowchart LR`). [[Prototype]] maps goals to illustrative screens; [[Requirements]] routes acceptance.

The intended editable form includes genre intent, goal and main action, and explains scope before submission. Keyboard operation, persistent labels, understandable errors and distinct uncertain/loading/terminal states are obligations. Viewport and assistive-technology checks are proposed fixtures, not certification (`docs/requirements/frontend.md: Functional requirements, Non-functional requirements for the client`). [[Literature]] owns the design hypotheses and [[Evaluation]] the future observations. Catalogue/history and reload restoration still need implementation; the Gotchas above identify the current API mismatch.
