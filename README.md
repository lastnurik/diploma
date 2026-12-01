# AI-Assisted Browser Game Generation

**Diploma project · Astana IT University · Software Engineering (SE-2417)**
**Students:** Almadi Madiuly (frontend and UX/UI), Zhaksylyk Aldiyar (platform), Yessengeldi Nurgeldi (AI generation). **Supervisor:** Shyngys Alshynov.

The proposed platform turns a user-provided storyline into a short, playable 2D browser game with meaningful actions and a reachable ending. This repository contains the proposal, research, initial game-data contract and a local platform API. The real generator and browser runtime are separate increment tasks.

Development follows **Agile iterative and incremental development**; the current plan defines one proposed increment.

The first local platform API uses Python, FastAPI, SQLite and a versioned HTTP contract for the generation worker. The [technology comparison](docs/technology-comparison.md) records alternatives for the wider platform and browser runtime.

## Start here

1. [Proposal and initial analysis](submission/diploma-final-proposal-and-analysis.docx) — the eleven required sections and references.
2. [Presentation](submission/diploma-final-presentation.pptx) — the concise committee overview.
3. [Architecture](docs/architecture.md) and [static UX prototype](prototype/README.md) — see the proposed system and author journey.
4. [Game specification v0.1.0](contracts/game-spec/README.md) — read the shared contract, inspect the Lighthouse Key example and run the contract tests.
5. [Platform API and Swagger UI](backend/README.md) — run the local story-to-artifact demo or connect the AI worker.

## Supporting sections

- **Why and for whom:** [proposal](docs/proposal.md), [relevance and evidence limits](docs/evidence/relevance.md), [literature](docs/literature.md), [existing systems](docs/existing-systems.md).
- **What and how:** [technology comparison](docs/technology-comparison.md), [requirements](docs/requirements.md), [architecture](docs/architecture.md), [prototype](prototype/README.md).
- **How it will be checked and managed:** [project plan and tasks](docs/project-plan.md), [supervisor record](docs/supervisor-feedback.md).

The questionnaire export contains 142 response records, but recruitment and distinct participation are unverified. It does not replace the required 3–5 user discussions or substantive client agreement. The [questionnaire note](docs/evidence/questionnaire.md) records its limits. The [evaluation prompts](tests/evaluation-prompts.md) are plans for future experiments. The prototype is a static storyboard.

[Repository on GitHub](https://github.com/lastnurik/diploma) · [YouTrack project workspace](https://aitu-gamegen.youtrack.cloud/) · [Editable diagram sources](diagrams/)
