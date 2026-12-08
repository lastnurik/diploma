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
revision: 7779c1daf7c06083bf2d374e251ea8e522eb6904
---

# Open Questions

Open decisions only. [[Decisions]] holds settled choices, [[Evaluation#Evidence to collect]] holds evidence work, and owning notes hold established facts. Owner areas route review, not approval.

## Scope and generation

- Which hosted vendor and model satisfy the decided provider policy (structured JSON output, no training on inputs, acceptable cost for the evaluation corpus)? Basis: `docs/decisions/scope-and-contract.md: Actors and boundaries`; [[Decisions#MVP decisions (2026-12-08)]] holds the policy; [[AI Generation]] owns the boundary. Owner: generation
