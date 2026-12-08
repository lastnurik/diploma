---
type: concept
summary: "Unresolved design and evidence questions; open before choosing retry semantics, broadening scope or claiming integrated completion."
source:
  - "backend/gamegen_backend/worker.py: JobRunner, WorkerGateway.generate, WorkerGateway._call"
  - "backend/gamegen_backend/store.py: _SCHEMA, JobStore.__init__"
  - "docs/technology/ai-generation.md: Evidence and decision limits"
  - "docs/technology-comparison.md: Decision gate"
  - "docs/proposal.md: Problem and proposed audience"
  - "contracts/ai-worker/README.md: AI Worker HTTP Contract v1"
  - "backend/gamegen_backend/api.py: create_app.lifespan"
  - "backend/gamegen_backend/validation.py: ArtifactValidator._check_reachability"
  - "backend/gamegen_backend/contracts.py: SPEC_VERSION"
  - "contracts/story-api/v1.openapi.json: /components/schemas/StoryInput"
  - "docs/decisions/scope-and-contract.md: Actors and boundaries"
  - "tools/create-google-survey.gs: createCreatorSurvey"
  - "docs/evidence/questionnaire.md: Collection and analysis"
  - "docs/supervisor-feedback.md: Supervisor Scope Guidance"
  - "scripts/generate_project_backlog.py: TASKS, MIGRATION, build"
  - "docs/existing-systems.md: Existing Systems Comparison"
  - "docs/existing-systems/gdevelop.md: Existing System 2: GDevelop AI Agent"
  - "docs/literature.md: Evidence limits"
  - "docs/literature/ux-and-evaluation.md: Synthesis and proposed checks"
  - "docs/literature/runtime-and-safety.md: Synthesis for the architecture and evaluation plan"
  - "tests/evaluation-prompts.md: Evaluation cases"
  - "docs/requirements/generation.md: Non-functional requirements"
  - "docs/decisions/scope-and-contract.md: First executable slice"
  - "prototype/index.html: #play"
  - "contracts/game-spec/README.md: Coordinates, state and rules"
  - "docs/requirements.md: Functional requirements and acceptance"
  - "backend/gamegen_backend/problems.py: FAILURE_MESSAGES"
  - "contracts/story-api/v1.openapi.json: /components/schemas/Job"
status: inferred
reviewed: 2026-12-08
revision: aaf45e40f1e2ef63e9d251637e5bd9883d000ba1
---

# Open Questions

Open decisions and evidence questions only. [[Decisions]] holds choices; owning notes hold established facts. Owner areas route review, not approval.

## Retry design

- Does the limit count retries after the first call or total attempts? Basis: `store.py: _SCHEMA`. Owner: backend
- Are retries internal to one job, linked replacement jobs, or both? Basis: `store.py: _SCHEMA`; [[Story Version]] owns existing version identity. Owner: team
- Which failures are eligible, including worker- and platform-origin unverified outcomes? Basis: `worker.py: WorkerGateway.generate`; `store.py: JobStore.fail`; [[Error Handling]] owns the vocabulary. Owner: backend
- When is an attempt counted durably? Basis: `store.py: _SCHEMA`; `worker.py: JobRunner`. Owner: backend
- How is attempt reservation atomic with claiming, including read failure after the claim update? Basis: `store.py: JobStore.claim_next`; [[Job Store]] owns autocommit hazards. Owner: backend
- What happens to attempts and pending work after a crash? Basis: `store.py: JobStore.__init__`; `worker.py: JobRunner._flush_failure`. Owner: backend
- How does same-job retry interact with worker deduplication? Basis: `contracts/ai-worker/README.md: AI Worker HTTP Contract v1`. Owner: generation
- Does the worker protocol need attempt identity? Basis: `worker.py: WorkerGateway.generate`; [[Worker Gateway]] owns correlation. Owner: team
- How are delayed retries scheduled without blocking later jobs? Basis: `worker.py: JobRunner.run`. Owner: backend
- Does exhaustion preserve the last error or expose another code? Basis: `problems.py: FAILURE_MESSAGES`. Owner: backend
- Which retry information belongs in the public API? Basis: `store.py: Job.view`; `v1.openapi.json: /components/schemas/Job`. Owner: backend
- How will requeue atomically clear failure, reserve attempts, enforce capacity and preserve failure history? Basis: `store.py: _SCHEMA, JobStore.enqueue`; [[Job Store]] owns these guards. Owner: backend

## Runtime and platform

- What drain behavior ensures dispatched threads finish before store closure? Basis: `api.py: create_app.lifespan`; `worker.py: JobRunner._generate`. Owner: backend
- How will validation retain a winning witness and demonstrate matching browser rules? Basis: `validation.py: ArtifactValidator._check_reachability`; [[Game Validation]] owns the proof limit. Owner: team
- What ownership, retention and migration rules are needed beyond the trusted workspace? Basis: `store.py: _SCHEMA, JobStore.__init__`; [[Architecture]] owns the deployment boundary. Owner: backend
- Which historical game versions remain readable and valid after schema/runtime changes? Basis: `store.py: JobStore.artifact`; `contracts.py: SPEC_VERSION`; [[Contract Loading]] owns version hazards. Owner: team
- Which deployed origin, capability and text-rendering checks will establish runtime safety? Basis: `docs/literature/runtime-and-safety.md: Synthesis for the architecture and evaluation plan`; [[Browser Runtime]] owns implementation. Owner: team

## Authoring

- How will the genre/goal/action form align with story-only input? Basis: `v1.openapi.json: /components/schemas/StoryInput`; [[Authoring Interface]] owns alignment. Owner: frontend
- How will version discovery/input restoration, parent/base identity and concurrent edits work for an older selected request? Basis: `api.py: create_app`; `store.py: JobStore._next_version, _SCHEMA`; [[Story Version]] owns existing identity. Owner: team
- Which optional controls can extend the contract while preserving arrows and labeled action buttons? Basis: `prototype/index.html: #play`; `contracts/game-spec/README.md: Coordinates, state and rules`; [[Prototype]] owns the mismatch. Owner: frontend

## Scope and generation

- Which first-slice mechanics and runtime choice will the team confirm through integrated evidence? Basis: `docs/technology-comparison.md: Decision gate`; [[Decisions]] owns the proposals. Owner: team
- Which provider and remote-data handling policy will generation use? Basis: `docs/decisions/scope-and-contract.md: Actors and boundaries`; [[AI Generation]] owns that boundary. Owner: generation
- Who will record and confirm the proposed MVP-before-templates sequence and its template-selection field/version mapping? Basis: `docs/decisions/scope-and-contract.md: First executable slice`; `docs/requirements/generation.md: Non-functional requirements`; [[Post-MVP Game Templates]] retains the unconfirmed direction. Owner: team
- Does finished MVP mean all wider Must requirements or the workbook’s local slice deferring accounts/catalogue? Basis: `docs/requirements.md: Functional requirements and acceptance`; `generate_project_backlog.py: build`; [[Project Scope]] owns scope. Owner: team

## Research and evaluation

- Does constrained data improve delivery cost, quality or reliability on these stories? Basis: `docs/technology/ai-generation.md: Evidence and decision limits`; [[Constrained Game Data]] owns the hypothesis. Owner: generation
- Which form revision, deployed settings, recruitment/consent and export establish distinct participants? Basis: `create-google-survey.gs: createCreatorSurvey`; `docs/evidence/questionnaire.md: Collection and analysis`; [[Questionnaire Evidence]] owns provenance. Owner: team
- Which direct discussions/client input and artifact reviews will substantiate audience and scope? Basis: `docs/proposal.md: Problem and proposed audience`; `docs/supervisor-feedback.md: Supervisor Scope Guidance`; [[User Research]] owns direct evidence. Owner: team
- How will live tracker state be reconciled with workbook labels? Basis: `generate_project_backlog.py: TASKS, MIGRATION, build`; [[Backlog Generation]] owns local planning intent. Owner: team
- Which competitor capabilities remain current, and what does hands-on comparison establish? Basis: `docs/existing-systems.md: Existing Systems Comparison`; [[Existing Systems]] owns the documented testing-summary conflict. Owner: team
- Which publication claims need primary-source rechecking, and do their implications transfer here? Basis: `docs/literature.md: Evidence limits`; [[Literature]] owns source-access limits. Owner: team
- Does guided genre/goal/action input improve task completion and comprehension for intended users? Basis: `docs/literature/ux-and-evaluation.md: Synthesis and proposed checks`; [[Literature]] owns the hypothesis. Owner: frontend
- How will evaluation check every required branch when validation proves only one win? Basis: `validation.py: ArtifactValidator._check_reachability`; `tests/evaluation-prompts.md: Evaluation cases`, E03; [[Story Fidelity]] owns this gap. Owner: team
