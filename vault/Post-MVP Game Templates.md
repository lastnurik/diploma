---
type: decision
summary: "Sequencing rule and planned next version: finish the single-game-type MVP first, then add multiple game types built from templates. Open before adding a genre, mechanic family, spec version or game-type field."
source:
  - "docs/decisions/scope-and-contract.md: First executable slice, Versioned specification"
  - "docs/requirements.md: Functional requirements and acceptance, Non-functional requirements and acceptance"
  - "docs/requirements/generation.md: Non-functional requirements"
  - "contracts/game-spec/README.md: Coordinates, state and rules"
  - "contracts/ai-worker/v1.request.schema.json: /properties/specVersion"
  - "backend/gamegen_backend/contracts.py: SPEC_VERSION, GAME_SPEC"
  - "backend/gamegen_backend/store.py: _SCHEMA, JobStore.enqueue"
  - "backend/gamegen_backend/worker.py: JobRunner._generate"
  - "backend/gamegen_backend/validation.py: ArtifactValidator.verify, ArtifactValidator._check_reachability"
status: proposed
reviewed: 2026-12-08
revision: 7779c1daf7c06083bf2d374e251ea8e522eb6904
---

# Post-MVP Game Templates

**Sequencing rule:** the MVP ships as a complete, finished project with **one** game type before any work on multiple game types begins. Game templates are the next version, not a parallel track. The earlier vault attributed this working proposal to Yessengeldi Nurgeldi on 2026-12-08, without a durable decision record. The cited requirements establish extension compatibility, not this exact sequencing decision; [[Open Questions]] records the missing decision provenance (proposed).

## What counts as the MVP

The MVP is the first playable slice that the rest of this vault describes: one top-down grid adventure defined by Game Spec 0.1.0 ([[Game Spec]], [[Constrained Game Data]]), with a working path from story to a played ending. It is finished when the Must requirements in [[Requirements]] have evidence that satisfies [[Evaluation]]. That means a real generator ([[AI Generation]]), a browser runtime ([[Browser Runtime]]), an authoring interface ([[Authoring Interface]]), and a platform with validated publication ([[Architecture]]). Sources: `docs/decisions/scope-and-contract.md: First executable slice`, `docs/requirements.md: Functional requirements and acceptance`.

Other genres stay inside the MVP's existing policy until then: map the request onto the grid adventure with a disclosed simplification, or fail openly ([[Story Fidelity]]).

## Next version: game types from templates

The retained proposal for the version after the MVP is:

1. The platform offers several predefined game types, each with its own template (for example adventure, platformer, racing, card game).
2. From the author's prompt, the system identifies the best-fitting game type. An optional author hint is possible; the decision is open.
3. The generator builds the author's story on top of that template.
4. **Every** template must produce a game that is complete from start to finish, with a playable core loop and a reachable ending, even if minimal or simplified. This rule carries over unchanged from the MVP.

None of this is in the repository's requirements or contracts today. The existing documents treat other genres only as simplification cases or future contract versions (`docs/decisions/scope-and-contract.md: First executable slice`, `docs/requirements/generation.md: Non-functional requirements`, GEN-N05).

## Where the code would change (verified extension points)

- **Existing foundations:** queue, idempotent submission and artifact delivery preserve identity and exact bytes plus a SHA-256 hash; each job stores a `spec_version`. Reuse across templates still requires the version/protocol decisions below (`store.py: _SCHEMA, JobStore.enqueue`).
- **Single-type today:** `contracts.py: SPEC_VERSION` and `GAME_SPEC` name one version and one schema. `worker.py: JobRunner._generate` rejects any other version. The worker request pins `specVersion` to `"0.1.0"` (`v1.request.schema.json: /properties/specVersion`). `validation.py: ArtifactValidator._check_reachability` understands only grid tiles and flags. The story API accepts no game-type field ([[Story API]]).
- **Per template you need:** a schema version, a validator with its own proof of a reachable ending, generator prompts, and a runtime renderer. Whether selection uses a new game-type field, version mapping or another representation is open in [[Open Questions]].

## Guardrails for agents

- Do not add game types, genres, templates or new spec versions while MVP Must requirements remain open. If a task asks for one, point to this note and confirm with the user first.
- The MVP must not depend on template infrastructure. Keep the code and contract shaped for one type; extensibility goes no further than GEN-N05 asks (`docs/requirements/generation.md: Non-functional requirements`, GEN-N05).
- Old artifacts must remain playable under the version they were validated against ([[Contract Loading]]). Template work must not reinterpret stored 0.1.0 games.
- The completion proof is the hard part, not the backend wiring. The grid search proves a win for a finite flag/cell model. Physics or timing mechanics (jumps, racing) need a different argument, and the project has no method for that yet ([[Game Validation]]).

[[Open Questions]] holds the unresolved template choices. [[Project Scope]] records the MVP boundary this note sequences after.
