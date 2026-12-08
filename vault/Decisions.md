---
type: concept
summary: "Decision map; open before changing game representation, deployment topology or the provisional browser runtime."
source:
  - "docs/technology-comparison.md: 1. Server and asynchronous work, 2. Game generation and validation, 3. Browser game runtime, Decision gate"
  - "docs/technology/server-and-jobs.md: Recommendation and implementation conditions"
  - "backend/gamegen_backend/store.py: JobStore.__init__"
  - "docs/technology/browser-runtime.md: Recommendation and implementation boundary"
  - "docs/technology/ai-generation.md: Evidence and decision limits"
status: proposed
reviewed: 2026-12-08
revision: aaf45e40f1e2ef63e9d251637e5bd9883d000ba1
---

# Decisions

Three decisions share one integration boundary (`docs/technology-comparison.md: Decision gate`):

- [[Constrained Game Data]] — provisional representation choice; schema/validator exist, while a complete generator/runtime flow does not.
- [[Architecture]] — implemented single-process SQLite topology (verified; `store.py: JobStore.__init__`). PostgreSQL with RabbitMQ, Celery/Redis or Asynq/Redis appears as wider-deployment alternatives, not installed infrastructure (`docs/technology/server-and-jobs.md: Alternatives`).
- [[Browser Runtime]] — provisional runtime choice; the comparison also considers PixiJS and Godot, with implementation and proof of concept outstanding (`docs/technology/browser-runtime.md: Recommendation and implementation boundary`).

PostgreSQL is held constant across the wider server alternatives; this is not an empirical SQLite-versus-PostgreSQL database comparison (`docs/technology-comparison.md: 1. Server and asynchronous work`).

The shared goal is independently validated immutable game data reaching the matching runtime. [[Architecture]] identifies implemented responsibility; [[Evaluation]] identifies the missing proof. Do not treat the comparison's language about an agreed stack as a separate approval record.

Lower delivery cost, simpler integration and runtime effort ratings are project reasoning, not measured advantages (inferred; `docs/technology/ai-generation.md: Evidence and decision limits`, `docs/technology/browser-runtime.md: Criteria and alternatives`). [[Open Questions]] retains those hypotheses and the decision gate.
