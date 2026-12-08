---
type: decision
summary: "Records the provisional choice of declarative Game Spec 0.1.0, its supported mechanic boundary and what backend validation cannot prove."
source:
  - "docs/decisions/scope-and-contract.md: First executable slice"
  - "docs/technology/ai-generation.md: Recommendation, Evidence and decision limits"
  - "backend/gamegen_backend/validation.py: ArtifactValidator.verify"
  - "backend/gamegen_backend/worker.py: JobRunner._generate"
  - "contracts/game-spec/README.md: Coordinates, state and rules"
status: proposed
reviewed: 2026-12-08
revision: 7779c1daf7c06083bf2d374e251ea8e522eb6904
---

# Constrained Game Data

The documented first-slice recommendation is versioned declarative game data interpreted by a maintained runtime. It narrows the mechanic family so the generator, validator and browser have a shared rule boundary (proposed; `docs/decisions/scope-and-contract.md: First executable slice`, `docs/technology/ai-generation.md: Recommendation`). This is not a recorded final team or supervisor approval.

[[Game Spec]] is the implemented data contract and the intended runtime agreement. [[Game Validation]] implements the platform gate today (verified; `validation.py: ArtifactValidator.verify`, `worker.py: JobRunner._generate`). [[Browser Runtime]] and [[AI Generation]] describe the integrations still needed.

## Rationale and limits

A shared finite rule model makes independent reference and reachability checks possible before publication (verified; `validation.py: ArtifactValidator._check_reachability`). Its delivery advantage over generating executable game code remains a reasoned design hypothesis, not a measured result (inferred; `docs/technology/ai-generation.md: Evidence and decision limits`). [[Evaluation#Evidence to collect]] records what to measure and what may not be claimed.

The proposed tradeoff gives up unrestricted mechanics in exchange for a stable rules boundary. Broader genres need supported mechanics or an explicitly disclosed, acceptable simplification; a misleading adaptation should fail (proposed; `docs/decisions/scope-and-contract.md: First executable slice`). [[Story Fidelity]] separates that producer obligation from what the schema checks.

Adding a mechanic family requires a contract decision and matching generator, validator and runtime behavior (proposed; `contracts/game-spec/README.md: Coordinates, state and rules`). [[Decisions]] connects this choice to the wider deployment and runtime choices; [[Evaluation]] defines the separate evidence needed for browser completion and narrative fidelity.
