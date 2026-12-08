---
type: model
summary: "Game Spec is the generator/validator/runtime agreement; open before changing mechanics, assets, state or schema versions."
source:
  - "contracts/game-spec/v0.1.0.schema.json: /required, /$defs"
  - "contracts/game-spec/README.md: How each part uses the specification, Coordinates, state and rules"
  - "backend/gamegen_backend/validation.py: ArtifactValidator._check_reachability"
  - "tests/test_game_spec.py: GameSpecTest"
  - "backend/tests/test_backend.py: test_canonical_openapi_and_worker_examples_and_local_swagger, test_validation_of_schema_references_rules_and_lose_precedence"
status: verified
reviewed: 2026-12-08
revision: 7779c1daf7c06083bf2d374e251ea8e522eb6904
---

# Game Spec

The artifact describes gameplay, not platform ownership. `schemaVersion` selects the game contract; it is distinct from story version and worker protocol version. The current schema excludes platform IDs and executable/asset extension fields (`v0.1.0.schema.json: /required, /additionalProperties, /$defs`). [[Generation Job]] owns platform identity; [[Constrained Game Data]] records the provisional reason for this separation.

The implemented rule family is one bounded grid with boolean state and declarative object actions. [[Game Validation]] checks whether those rules admit a qualifying win. Matching browser controls and rendering remain proposed in [[Browser Runtime]] (`validation.py: ArtifactValidator._check_reachability`; `contracts/game-spec/README.md: Coordinates, state and rules`).

## Gotchas

- Schema shape is not semantic validity. Rectangular rows, walkable coordinates, unique IDs and resolved flags/targets also require the validator (`validation.py: ArtifactValidator._check_reachability`).
- Entities do not block movement and may share a cell; a door's appearance alone does not enforce a movement rule. Runtime behavior must preserve this contract (proposed; `contracts/game-spec/README.md: Coordinates, state and rules`).
- Collection flags are distinct, initially false and protected from unrelated effects. Collecting hides the item and all of its actions; resetting its flag would change both presence and reachability (`validation.py: ArtifactValidator._check_reachability`).
- The initial state cannot be terminal. Loss wins ties; one winning path must include a state-changing object action (`validation.py: ArtifactValidator._check_reachability`).
- A field/mechanic addition changes the producer, platform validator and runtime agreement; emitting new JSON alone is insufficient because fixed objects reject unknown fields (`v0.1.0.schema.json: /additionalProperties, /$defs`; `contracts/game-spec/README.md: How each part uses the specification`).
- Fixed objects reject extra fields and provide no defaults. An omitted optional losing ending differs from a null one (`v0.1.0.schema.json: /$defs, /properties/endings`). [[Contract Loading]] owns strict parsing before schema and semantic checks.
- Genre and simplification records do not prove correspondence to the story. [[Story Fidelity]] identifies the missing evidence (`validation.py: ArtifactValidator.verify`).

[[Worker Gateway]] explains calibration matching; [[Evaluation]] records the fixture evidence limit. [[Artifact]] explains why the validated encoding must survive storage and delivery unchanged.

## Status evidence

Schema and committed fixture have executable shape/route checks in `test_game_spec.py: GameSpecTest`, and backend tests validate canonical examples and semantic mutations (`test_backend.py: test_canonical_openapi_and_worker_examples_and_local_swagger, test_validation_of_schema_references_rules_and_lose_precedence`). This establishes the built contract boundary in [[Index#Status]]; it does not establish shared-owner approval or generated browser completion.
