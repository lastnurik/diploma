---
type: concept
summary: "Technology map; open to distinguish implemented dependencies, tooling and provisional deployment/runtime choices."
source:
  - "pyproject.toml: project.dependencies, dependency-groups.dev, build-system, tool.hatch.build.targets"
  - "scripts/generate_project_backlog.py: build"
  - "tools/create-google-survey.gs: createCreatorSurvey"
  - "docs/technology-comparison.md: Decision gate"
  - "backend/gamegen_backend/api.py: create_app"
  - "backend/gamegen_backend/store.py: JobStore"
  - "backend/README.md: Run the local demo"
  - "backend/gamegen_backend/worker.py: WorkerGateway._call"
  - "prototype/index.html: html"
  - "prototype/styles.css: :root"
  - "diagrams/component.mmd: flowchart LR"
  - "pyproject.toml: project.requires-python"
  - "contracts/game-spec/README.md: Try the example and verify the contract"
  - "backend/gamegen_backend/contracts.py: strict_json, SchemaValidator"
  - "backend/gamegen_backend/validation.py: ArtifactValidator.verify"
status: verified
reviewed: 2026-12-08
revision: 7779c1daf7c06083bf2d374e251ea8e522eb6904
---

# Tech Stack

- **Python:** the backend requires Python ≥3.11; the standalone contract-test instructions describe a narrower Python ≥3.9 setup (`pyproject.toml: project.requires-python`; `contracts/game-spec/README.md: Try the example and verify the contract`). [[Job Runner]] owns async/thread completion hazards; [[Backend Tests]] owns environment differences.
- **FastAPI:** the factory binds settings, the exclusive store, HTTP client and optional runner to one lifespan (`api.py: create_app.lifespan`). [[Story API]] owns canonical OpenAPI and local Swagger assets.
- **SQLite:** queue and artifacts share one exclusive workspace, with no broker handoff (`store.py: JobStore.enqueue, JobStore.claim_next`). [[Job Store]] owns recovery and migrations; [[Architecture]] owns deployment trust.
- **JSON Schema:** strict parsing, shape checks and semantic gameplay checks are separate layers (`contracts.py: strict_json, SchemaValidator`; `validation.py: ArtifactValidator.verify`). [[Contract Loading]] and [[Game Validation]] own those boundaries.

[[Browser Runtime]] records the engine choice (Phaser 3, gated by the fixture proof of concept, PixiJS 8 fallback) and alternatives; not installed (proposed; `docs/technology-comparison.md: 3. Browser game runtime`).

## Supporting tools

- Uvicorn is the packaged application server (`pyproject.toml: project.dependencies`); uv is the documented local-environment workflow (proposed; `backend/README.md: Run the local demo`). [[Job Runner]] explains application shutdown ordering.
- Hatchling packages canonical contracts into the wheel (`pyproject.toml: tool.hatch.build.targets.wheel.force-include`); [[Contract Loading]] explains why installed and editable behavior must agree.
- HTTPX supplies asynchronous worker transport (`worker.py: WorkerGateway._call`); [[Worker Gateway]] owns its trust boundary.
- pytest and OpenAPI validation support backend checks (`pyproject.toml: dependency-groups.dev`); [[Backend Tests]] explains coverage limits.
- OpenAPI is the canonical HTTP contract and Swagger UI exposes it locally (`api.py: create_app`); [[Story API]] owns response alignment.
- openpyxl writes the planning workbook (`generate_project_backlog.py: build`); [[Backlog Generation]] owns its overwrite hazards.
- HTML/CSS form the static storyboard (`prototype/index.html: html`, `prototype/styles.css: :root`); [[Prototype]] distinguishes represented from executed behavior.
- Mermaid source represents proposed architecture (`diagrams/component.mmd: flowchart LR`); [[Architecture]] remains the current implementation map.
- Google Apps Script builds a survey using Forms services (`create-google-survey.gs: createCreatorSurvey`); [[Survey Creation]] owns that separate research workflow.

Wider PostgreSQL/broker alternatives remain proposals in [[Decisions]]. Inspect packaging files for exact dependency versions rather than treating this note as a second lockfile. Consult current library documentation before changing framework APIs; these entries record project integration, not library tutorials.
