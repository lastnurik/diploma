---
type: concept
summary: "Maps story submission, SQLite jobs, the in-process runner, worker HTTP boundary, validation and artifact delivery in the trusted local deployment."
source:
  - "backend/gamegen_backend/api.py: create_app"
  - "backend/gamegen_backend/store.py: JobStore"
  - "backend/gamegen_backend/worker.py: WorkerGateway, JobRunner"
  - "backend/gamegen_backend/validation.py: ArtifactValidator"
  - "docs/architecture.md: How it works"
  - "backend/gamegen_backend/config.py: Settings.database"
  - "backend/gamegen_backend/store.py: _SCHEMA"
  - "diagrams/component.mmd: flowchart LR"
  - "diagrams/system-context.mmd: flowchart LR"
  - "diagrams/use-case.mmd: flowchart LR"
  - "docs/architecture.md: Essential boundaries"
  - "backend/gamegen_backend/api.py: create_app.read_artifact"
  - "backend/gamegen_backend/store.py: JobStore.artifact"
  - "docs/architecture-and-prd.html: Source revision"
  - "docs/architecture-and-prd.html: id=\"gamespec\", id=\"components\", id=\"flow\", id=\"functional\""
status: verified
reviewed: 2026-12-08
revision: 7779c1daf7c06083bf2d374e251ea8e522eb6904
---

# Architecture

The implemented system is one trusted local backend. [[Story API]] accepts an input, [[Job Store]] persists its identity, [[Job Runner]] obtains candidate bytes through [[Worker Gateway]], and [[Game Validation]] gates publication. [[Artifact]] connects the validated bytes to their later download. Sources: `api.py: create_app`, `worker.py: JobRunner._generate`, `store.py: JobStore.publish`.

The intended product also has an authoring/play client and a separate generation service (proposed; `docs/architecture.md: How it works`). [[Authoring Interface]] and [[Browser Runtime]] describe those missing consumers; [[AI Generation]] describes the missing producer. The repository's static storyboard and HTTP adapter do not establish a completed request-to-play flow.

## Boundaries to preserve

- A worker success is a candidate, not permission to publish. Independent validation happens in the platform (`worker.py: JobRunner._generate`). [[Constrained Game Data]] records the provisional rationale for making that boundary inspectable.
- One database is owned by one process. A broker, authentication and per-user ownership are outside the implemented routes and store (`api.py: create_app`, `store.py: JobStore.__init__`). The deployment section below explains why multiple workers change recovery assumptions.
- The API's current lifecycle is authoritative over older design diagrams. Generation and validation share `processing`; [[Generation Job]] describes terminal states and startup interruption behavior (`store.py: Job.view`, `JobStore.fail`).
- Byte identity crosses gateway hashing, validation, storage and delivery. [[Artifact]] explains why reserializing approved JSON breaks that invariant (`worker.py: WorkerGateway.generate`, `validation.py: ArtifactValidator.verify`, `store.py: JobStore.artifact`).

[[Configuration]] connects execution mode, HTTP deadlines and search budget. [[Error Handling]] distinguishes boundary failures from terminal generation outcomes. [[Tech Stack]] locates installed tools; [[Decisions]] keeps wider deployment and runtime choices provisional.

The diagram section below distinguishes intended views from deployed ownership and topology.

## Trusted workspace and deployment

The routes have no account authentication or per-user authorization, and opaque UUIDs confer no ownership guarantee (`api.py: create_app`; `store.py: _SCHEMA`). One process owns the SQLite queue, artifacts and startup interruption recovery. Adding workers, an external queue or shared ownership invalidates the assumption that every processing row at startup belongs to an interrupted former owner (`store.py: JobStore.__init__`). [[Job Store]] owns transaction and migration hazards.

The default database path is relative to the launch directory; select a deliberate workspace through [[Configuration]] (`config.py: Settings.database`). [[Idempotency]] keys are scoped to that workspace, without a user/project namespace (`store.py: _SCHEMA`). Authentication, owned projects and wider deployment remain proposed in `docs/architecture.md: How it works`; [[Decisions]] records alternatives and defers accounts, ownership and retention until after the MVP ([[Decisions#MVP decisions (2026-12-08)]]).

## Diagram views and maintenance

The Mermaid [component source](../diagrams/component.mmd) is a proposed responsibility view; [context](../diagrams/system-context.mmd) places the product against author/model boundaries; [use cases](../diagrams/use-case.mmd) associate authors with goals, not execution order (`component.mmd: flowchart LR`; `system-context.mmd: flowchart LR`; `use-case.mmd: flowchart LR`). [[Authoring Interface]] owns author goals and [[Prototype]] the screen flow. These views do not establish service deployment.

Authorized-ready delivery is intended; current reads gate on ready and digest without an authenticated owner (verified; `api.py: create_app.read_artifact`; `store.py: JobStore.artifact`). Preserve candidate versus publication approval when reconciling diagrams with [[Requirements]] and contracts (`docs/architecture.md: Essential boundaries`). Review rendered SVG/PNG alongside source edits; source inspection alone is not rendering verification.

## Architecture and PRD summary

The `docs/architecture-and-prd.html` summary is a secondary presentation of the proposal and source at aaf45e4, not a new contract or execution record (`docs/architecture-and-prd.html: Source revision`). Use canonical code/contracts and the owning notes for behavior. The summary says five action kinds although movement is built-in and only four object-action kinds exist; its search-state account omits `has_action`. It labels sequence steps as running today without execution evidence, and R-11/R-12 built labels overstate predecessor linkage/history/recovery (`docs/architecture-and-prd.html: id="gamespec", id="components", id="flow", id="functional"`; `validation.py: ArtifactValidator._check_reachability`; `store.py: _SCHEMA, JobStore._next_version`). Reconcile this secondary summary in architecture-document work; its labels do not override source. This vault cites the HTML only for that alignment issue; the HTML was left unchanged.
