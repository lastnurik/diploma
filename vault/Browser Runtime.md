---
type: module
summary: "Proposed game-spec interpreter; open for browser gameplay, rule equivalence, safe rendering or completion evidence."
source:
  - "contracts/game-spec/README.md: Coordinates, state and rules"
  - "docs/technology/browser-runtime.md: Recommendation and implementation boundary"
  - "docs/requirements/frontend.md: Functional requirements"
  - "backend/gamegen_backend/validation.py: ArtifactValidator._check_reachability"
  - "docs/technology/browser-runtime.md: Criteria and alternatives"
  - "docs/technology-comparison.md: Decision gate"
status: proposed
reviewed: 2026-12-08
revision: 7779c1daf7c06083bf2d374e251ea8e522eb6904
---

# Browser Runtime

The intended runtime interprets the exact approved artifact using maintained controls and visuals; it does not execute model-generated programs. Engine choice and browser proof are still provisional (`docs/technology/browser-runtime.md: Recommendation and implementation boundary`). The engine section below records the proposal; [[Artifact]] owns selected-version byte identity.

Runtime rules must agree with the platform's finite model, including target-cell actions, collection presence, simultaneous effects, loss precedence and terminal input rejection (`contracts/game-spec/README.md: Coordinates, state and rules`). [[Game Spec]] owns that agreement; [[Game Validation]] explains the implemented proof and its limits.

## Gotchas

- A completed backend search does not establish browser equivalence or correct controls. Browser evidence must execute consequential actions and observe the ending (`docs/requirements/frontend.md: Functional requirements`, FE-06/07).
- Controls are the contract's four-direction movement and labeled action buttons; any keyboard alias must map to exactly one of those actions ([[Decisions#MVP decisions (2026-12-08)]]).
- Entities are not movement blockers in the contract; visual doors and obstacles cannot silently introduce another rule model (`contracts/game-spec/README.md: Coordinates, state and rules`).
- No-op actions can display feedback even though the validator prunes their state transitions (verified validator behavior: `validation.py: ArtifactValidator._check_reachability`). Keep that difference from becoming a new hidden game rule.
- Generated titles, feedback and endings must render as text; data-only schemas do not implement safe DOM handling (`docs/requirements/frontend.md: Non-functional requirements for the client`).

[[Evaluation]] defines fixture versus real-generation demonstrations; Witness replay, unsupported-version handling and the MVP safety policy (fixed code, text-only rendering, same-origin CSP without inline script or `eval`) are decided in [[Decisions#MVP decisions (2026-12-08)]]; none is implemented.

## Engine choice and proof gate

Phaser 3 (3.90.0 line) is the MVP runtime choice for the bounded top-down family, confirmed by passing the fixture gate below; PixiJS 8 is the fallback if it fails, and Godot 4 web export remains an alternative ([[Decisions#MVP decisions (2026-12-08)]]). Delivery-effort ratings are estimates, not benchmarks. There is no installed browser interpreter; the project still needs its schema adapter, state rules, ending/restart handling and safe text rendering (`docs/technology/browser-runtime.md: Criteria and alternatives, Recommendation and implementation boundary`). Consult current official documentation for the selected engine/version before using its APIs.

First test the [calibration fixture](../contracts/game-spec/examples/lighthouse-v0.1.0.json): render, move, inspect, collect, open door, win and restart; invalid data must fail safely in intended browsers. Record load time and artifact size. The integrated gate additionally requires validated AI-generated data, a consequential action and observed ending; fixture completion alone is not generation evidence (`docs/technology/browser-runtime.md: Recommendation and implementation boundary`; `docs/technology-comparison.md: Decision gate`). [[Evaluation]] owns these separate records; [[Decisions]] connects the provisional choices.
