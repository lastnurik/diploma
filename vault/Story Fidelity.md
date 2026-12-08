---
type: concept
summary: "Proposed narrative-fidelity check; open for simplification, indispensable actions or claims that generated games preserve intent."
source:
  - "docs/decisions/scope-and-contract.md: First executable slice, Completion and acceptance for the eventual product"
  - "tests/evaluation-prompts.md: Annotation and scoring procedure for later runs"
  - "backend/gamegen_backend/validation.py: ArtifactValidator.verify"
  - "contracts/game-spec/v0.1.0.schema.json: /properties/genreIntent, /$defs/simplification"
status: proposed
reviewed: 2026-12-08
revision: 7779c1daf7c06083bf2d374e251ea8e522eb6904
---

# Story Fidelity

The intended product preserves the central premise, indispensable actions and goal, while disclosing acceptable mechanic replacements. If a replacement misrepresents the central request, the intended outcome is a clear failure (`docs/decisions/scope-and-contract.md: First executable slice`). [[Constrained Game Data]] explains why scope is bounded; [[AI Generation]] owns the producer obligation.

The schema only checks the structure of `genreIntent` and simplification records. The backend validator receives no original story to compare, so accepted data does not establish completeness of disclosures or narrative fidelity (verified; `validation.py: ArtifactValidator.verify`; `v0.1.0.schema.json: /properties/genreIntent, /$defs/simplification`). [[Game Validation]] defines the narrower proof.

The proposed evaluation uses independent human annotations before scoring and retains disagreements/adjudication (`tests/evaluation-prompts.md: Annotation and scoring procedure for later runs`). [[Evaluation]] owns the process; [[User Research]] investigates whether the simplification policy fits actual users.

A branching prompt can require both routes to remain coherent, while the validator proves only existence of one win (verified proof limit: `validation.py: ArtifactValidator._check_reachability`; proposed expectation: `tests/evaluation-prompts.md: Evaluation cases`, E03). Evaluation closes the gap by playing every annotated required route to its ending; a missing route is a fidelity failure, not a ready-result success ([[Decisions#MVP decisions (2026-12-08)]]).
