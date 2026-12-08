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
status: proposed
reviewed: 2026-12-08
revision: aaf45e40f1e2ef63e9d251637e5bd9883d000ba1
---

# Evaluation

Evaluation separates schema/rule acceptance, browser launch, indispensable actions, ending, disclosed simplification and human fidelity. A passing result in one column cannot supply the others (`tests/evaluation-prompts.md: Annotation and scoring procedure for later runs`). [[Game Validation]] defines current backend proof; [[Story Fidelity]] defines narrative judgment.

## Preserve the comparison

Calibration cases are for development; held-out evaluation cases must not become tuning examples. Freeze corpus version, exact prompt hash, generator/runtime revisions and conditions. Retain failures and separate in-scope, conditional-simplification and unsupported cases in reported denominators (`tests/evaluation-prompts.md: Fixed inputs, Annotation and scoring procedure for later runs`). [[Literature]] explains why published percentages do not forecast this project.

The plan proposes repeated runs and comparison with the first integrated generator. A fixture demonstrates deterministic rule behavior; it is not a generated-game success (`docs/project-plan.md: Part 4 — Integration`). The [handwritten calibration JSON](../contracts/game-spec/examples/lighthouse-v0.1.0.json) is read by stub mode without invoking a model (verified; `worker.py: WorkerGateway.generate`). [[Worker Gateway]] owns calibration matching; [[Project Scope]] locates the proposed schedule. A fixture can establish adapter behavior, while the integrated demonstration requires a different story and real generation (`backend/README.md: Record the browser demonstration`).

## Trace exact output

The intended browser demonstration ties the selected job to its requested artifact path and digest, then records actual actions and ending (`backend/README.md: Record the browser demonstration`). The demo script checks an externally supplied browser path and downloaded bytes but does not observe the browser itself (verified; `demo_backend.py: run`). [[Artifact]] owns byte identity; [[Browser Runtime]] owns gameplay.

Model provenance, safe failure and a second member's clean reproduction need their own records. Backend tests or a storyboard do not provide them (`backend/README.md: Record the browser demonstration`). [[Backend Tests]] and [[Prototype]] define those narrower artifacts. [[Open Questions]] retains missing witnesses, version support and measurement decisions.

## Current evidence boundary

The implemented local checks and trace helper supply part of the evidence chain (`test_backend.py: check_artifact, check_failure`; `demo_backend.py: run`). The corpus remains a plan with reference annotations, and the browser runbook requires real generation plus observed actions/ending (`tests/evaluation-prompts.md: Fixed inputs`; `backend/README.md: Record the browser demonstration`). [[Index#Status]] therefore marks evidence partial; local checks are not a completed corpus or browser study.
