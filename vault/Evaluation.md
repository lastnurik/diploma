---
type: concept
summary: "Proposed evaluation and evidence chain; open before reporting generation success, browser completion, fidelity or reproducibility."
source:
  - "tests/evaluation-prompts.md: Fixed inputs, Evaluation cases, Annotation and scoring procedure for later runs"
  - "backend/README.md: Record the browser demonstration"
  - "scripts/demo_backend.py: run"
  - "docs/project-plan.md: Part 4 \u2014 Integration"
  - "backend/gamegen_backend/worker.py: WorkerGateway.generate"
  - "contracts/game-spec/examples/lighthouse-v0.1.0.json: /actions, /endings"
  - "backend/tests/test_backend.py: check_artifact, check_failure"
  - "docs/technology/ai-generation.md: Evidence and decision limits"
  - "docs/evidence/questionnaire.md: Collection and analysis"
  - "docs/existing-systems.md: Existing Systems Comparison"
  - "docs/literature.md: Evidence limits"
  - "docs/literature/ux-and-evaluation.md: Synthesis and proposed checks"
status: proposed
reviewed: 2026-12-08
revision: 7779c1daf7c06083bf2d374e251ea8e522eb6904
---

# Evaluation

Evaluation separates schema/rule acceptance, browser launch, indispensable actions, ending, disclosed simplification and human fidelity. A passing result in one column cannot supply the others (`tests/evaluation-prompts.md: Annotation and scoring procedure for later runs`). [[Game Validation]] defines current backend proof; [[Story Fidelity]] defines narrative judgment.

## Preserve the comparison

Calibration cases are for development; held-out evaluation cases must not become tuning examples. Freeze corpus version, exact prompt hash, generator/runtime revisions and conditions. Retain failures and separate in-scope, conditional-simplification and unsupported cases in reported denominators (`tests/evaluation-prompts.md: Fixed inputs, Annotation and scoring procedure for later runs`). [[Literature]] explains why published percentages do not forecast this project.

The plan proposes repeated runs and comparison with the first integrated generator. A fixture demonstrates deterministic rule behavior; it is not a generated-game success (`docs/project-plan.md: Part 4 — Integration`). The [handwritten calibration JSON](../contracts/game-spec/examples/lighthouse-v0.1.0.json) is read by stub mode without invoking a model (verified; `worker.py: WorkerGateway.generate`). [[Worker Gateway]] owns calibration matching; [[Project Scope]] locates the proposed schedule. A fixture can establish adapter behavior, while the integrated demonstration requires a different story and real generation (`backend/README.md: Record the browser demonstration`).

## Trace exact output

The intended browser demonstration ties the selected job to its requested artifact path and digest, then records actual actions and ending (`backend/README.md: Record the browser demonstration`). The demo script checks an externally supplied browser path and downloaded bytes but does not observe the browser itself (verified; `demo_backend.py: run`). [[Artifact]] owns byte identity; [[Browser Runtime]] owns gameplay.

Model provenance, safe failure and a second member's clean reproduction need their own records. Backend tests or a storyboard do not provide them (`backend/README.md: Record the browser demonstration`). [[Backend Tests]] and [[Prototype]] define those narrower artifacts. Witness replay and per-branch checks are decided ([[Decisions#MVP decisions (2026-12-08)]]); measurement work is listed under evidence to collect below.

## Current evidence boundary

The implemented local checks and trace helper supply part of the evidence chain (`test_backend.py: check_artifact, check_failure`; `demo_backend.py: run`). The corpus remains a plan with reference annotations, and the browser runbook requires real generation plus observed actions/ending (`tests/evaluation-prompts.md: Fixed inputs`; `backend/README.md: Record the browser demonstration`). [[Index#Status]] therefore marks evidence partial; local checks are not a completed corpus or browser study.

## Evidence to collect

These are not decisions; they close only when the evidence exists. Each names its owner area and what it supports.

- **Constrained-data results** (generation). Report validity, launch, main-action, ending and fidelity rates for the corpus with distinct denominators (Q-08). Whether constrained data beats generating code is a hypothesis; the MVP does not need that comparison, and no advantage may be claimed without it (`docs/technology/ai-generation.md: Evidence and decision limits`). [[Constrained Game Data]] owns the hypothesis.
- **Questionnaire provenance** (team). Record the deployed form revision, its actual settings, recruitment and consent, and how the export links to that form. Until then only file-level description is allowed (`docs/evidence/questionnaire.md: Collection and analysis`). [[Questionnaire Evidence]] owns the limits.
- **Direct user and client input** (team). Hold and record discussions or artifact reviews (date, participant type, consent, what was shown, notes) before claiming audience or requirement confirmation. [[User Research]] owns this.
- **Competitor recheck** (team). Refresh the dated desk review before submission, try each comparator hands-on where access allows, and resolve the GDevelop testing-summary conflict (`docs/existing-systems.md: Existing Systems Comparison`). [[Existing Systems]] owns the comparison.
- **Literature recheck** (team). Recheck preprints and limited-access sources against their primary versions before final submission, and keep transfer limits explicit (`docs/literature.md: Evidence limits`). [[Literature]] owns the review.
- **Guided-input usefulness** (frontend). Playtest whether guidance and recovery explanations improve task completion and comprehension (`docs/literature/ux-and-evaluation.md: Synthesis and proposed checks`). Uses the decided optional hint fields ([[Decisions#MVP decisions (2026-12-08)]]).
