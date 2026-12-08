---
type: concept
summary: "Proposed diploma outcome and audience; open for scope changes, claims of delivery or first-slice boundaries."
source:
  - "docs/proposal.md: Identification, Problem and proposed audience, Intended outcome and boundaries to decide"
  - "docs/decisions/scope-and-contract.md: First executable slice"
  - "README.md: Start here"
  - "backend/gamegen_backend/api.py: create_app"
  - "backend/gamegen_backend/worker.py: WorkerGateway"
  - "prototype/index.html: #story, #play"
  - "docs/proposal.md: Team contribution"
  - "docs/decisions/scope-and-contract.md: Versioned specification"
  - "docs/project-plan.md: Project Plan, Part 4 — Integration"
  - "scripts/generate_project_backlog.py: TASKS"
  - "docs/supervisor-feedback.md: Supervisor Scope Guidance"
  - "docs/evidence/relevance.md: Why the project matters"
  - "backend/gamegen_backend/contracts.py: SPEC_VERSION"
status: proposed
reviewed: 2026-12-08
revision: 7779c1daf7c06083bf2d374e251ea8e522eb6904
---

# Project Scope

The proposal frames an Astana IT University Software Engineering diploma project for October 2026–May 2027: transform a storyline into a short playable 2D browser game with meaningful actions and a reachable ending (`docs/proposal.md: Identification, Aim and preliminary objectives`). Candidate users include nonprogramming creators, writers, educators and small teams; their needs remain research hypotheses.

The provisional first slice narrows mechanics to a bounded top-down scene rather than promising platformer, racing or card-game support (`docs/decisions/scope-and-contract.md: First executable slice`). [[Constrained Game Data]] records that decision; [[User Research]] identifies missing direct input; the supervision section below records the relayed guidance.

The local backend and static storyboard exist, while a real generator and browser interpreter remain separate integration work (verified backend: `api.py: create_app`, `worker.py: WorkerGateway`; verified static artifact: `prototype/index.html: #story, #play`). [[Architecture]] identifies built boundaries; [[Prototype]] identifies represented behavior.

The root README routes the academic manuscript and presentation as submission artifacts; their existence is not evidence that their proposals were implemented (`README.md: Start here`). [[Requirements]] locates acceptance intent and [[Evaluation]] the evidence needed for delivery claims; sequencing is recorded below. The MVP boundary is decided: one trusted local workspace, every Must requirement except accounts/authentication/per-user ownership, finished when each has evidence ([[Decisions#MVP decisions (2026-12-08)]]).

## Ownership

The proposal assigns Almadi Madiuly frontend/UX, Zhaksylyk Aldiyar platform/backend, and Yessengeldi Nurgeldi generation/validation; Shyngys Alshynov is supervisor. All three share research synthesis and interface decisions. These are contribution areas rather than delivery or sign-off evidence (`docs/proposal.md: Identification, Team contribution`).

Use [[Index#Start by role]] for each area’s source/consumer routes; shared research and integration work spans all three areas. Shared-contract semantic changes affect every owner: producer, platform validation and runtime must agree even if one person edits the schema (`docs/decisions/scope-and-contract.md: Versioned specification`). [[Game Spec]] owns that agreement.

## Sequencing and supervision

One Agile increment proposes a real story → generated data → browser ending. Relative weeks are sequencing, not elapsed milestones: contract before producer/consumer work; durable API before live screens; validation before publication/play; all components before integration (`docs/project-plan.md: Project Plan, Part 4 — Integration`). [[Backlog Generation]] records the later, more explicit split between semantic validation, reachability and integrated evidence, along with workbook overwrite/formula hazards (`generate_project_backlog.py: TASKS`). [[Evaluation]] owns repeated runs against the first integrated generator, retained failures and fidelity judgments.

The supervisor source records team-relayed October guidance: emphasize proposal/relevance, keep other initial sections concise and gather stronger input before settling requirements. Original message date/channel are missing; it records no approval of comparisons, requirements, architecture, evaluation or submission revision (`docs/supervisor-feedback.md: Supervisor Scope Guidance`). [[User Research]] owns stronger direct input, and [[Evaluation#Evidence to collect]] lists the direct discussions and artifact reviews still needed. New feedback needs a traceable record before attributing agreement.

## Relevance hypothesis

Helping creators translate narratives into coherent playable rules is a hypothesis about need, not observed demand. The proposed distinction is a bounded rule contract, visible simplifications and separate completion/fidelity checks, rather than absence of competitors (`docs/evidence/relevance.md: Why the project matters`). [[Questionnaire Evidence]] owns unresolved export provenance and its limits on market-size, participant, requirement and adoption claims; [[Existing Systems]] owns the dated comparison; [[Evaluation]] owns future benefit measurements.

## After the first slice

[[Post-MVP Game Templates]] records the decided sequence: finish the single-family MVP before any template work ([[Decisions#MVP decisions (2026-12-08)]]). Current contracts implement only the grid family (`docs/decisions/scope-and-contract.md: First executable slice`; `contracts.py: SPEC_VERSION`).
