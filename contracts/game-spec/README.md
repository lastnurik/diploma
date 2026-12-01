# Game specification v0.1.0

The [JSON Schema](v0.1.0.schema.json) and the rules below define the first executable slice: a single top-down grid scene with an explicit, reachable win. The [Lighthouse Key example](examples/lighthouse-v0.1.0.json) is handwritten from calibration story [C01](../../tests/evaluation-prompts.md#development-and-calibration).

## How each part uses the specification

- The generation worker maps the author's story to the scene, actions and endings and emits a candidate JSON object. It describes any acceptable change to the requested mechanics in `simplifications` and fails generation if the request cannot be represented faithfully.
- The validator checks structure, relationships and gameplay using the schema and rules below. The platform API publishes the exact validated artifact only after all required checks pass. The story request and platform IDs live in the platform's own records.
- The browser runtime interprets the same artifact, using built-in visuals and controls. It displays the goal and instructions to the player and gives the author access to any disclosed simplifications.

Consumers select the schema by the exact `schemaVersion` value. Reject unsupported versions and preserve old artifacts under the version they were originally validated against. Parse as UTF-8 JSON with unique object keys. The JSON Schema rejects extra fields on fixed objects and supplies no defaults. `endings.lose` may be omitted. Use `{}` for empty requirements or effects, and `[]` when no simplifications apply. All player-facing strings are plain text, including titles, action feedback and endings. Render them as text in the browser. The runtime provides visuals based on entity `kind` and tile type.

## Coordinates, state and rules

1. **Scene.** `scene.tiles` is a rectangle of one to 16 columns and one to 16 rows. `.` is walkable and `#` is blocked. A cell is zero-based `[x, y]` with `x` increasing rightward and `y` increasing downward. `scene.startCell` and entity cells must land on walkable tiles. Entities do not block movement and may share a cell. Display their labels so that a player can distinguish actions on the same cell.
2. **State.** A play session starts at `startCell` with a fresh copy of `initialFlags`. Flags are boolean. Every key in an action requirement, effect, item's `collectedFlag` or ending predicate must exactly match a declared initial flag. Treat flag names as map keys and compare boolean values literally. An item's collection flag must be distinct from other items' collection flags and initially `false`. Only collecting that item can change that flag. A restart returns to the initial cell and flags.
3. **Move.** The runtime supports the four cardinal directions as built-in inputs, one cell per move. A move outside the scene or onto a blocked tile leaves the state unchanged. Movement does not change flags. The browser provides arrow keys for movement and labeled buttons for available object actions.
4. **Object actions.** Entity IDs must be unique and action IDs must be unique. Each action `target` must resolve to an entity. An action is available only on its target's cell, while its target is present, and when all `requires` flags equal their supplied values. `inspect`, `interact` and `choose` set the flags listed in `sets` and display the action's `text`. Multiple `choose` actions can share a target and are offered separately by `label`. A `collect` action targets an `item` and also sets that item's collection flag to `true`, making the item and its actions unavailable for the rest of the session. Evaluate requirements before applying all effects together. An unavailable action changes nothing.
5. **Endings.** After each accepted move or object action, evaluate `endings.lose.when` first if present and then `endings.win.when`. An ending matches when every supplied flag has the specified value. The first matching ending terminates the session and displays its `text`. A terminal session accepts no further game inputs until restart. The initial state must match neither ending. A winning path must reach the win from that initial state with at least one state-changing object action. A search that hits a configured limit yields an unverified outcome.

The schema enforces field types, bounds and allowed kinds. The relationship and gameplay checks in these rules belong to the semantic validator (GAMEGEN-17) and the runtime (GAMEGEN-20). With at most 256 cells and eight flags, the search state is at most 65,536 cell/flag combinations. Item presence and ending status are derived from the rules. The first contract covers one scene, fixed controls and no external assets. Multi-scene transitions and other mechanic families require a separate contract decision.

## Try the example and verify the contract

At the boat `[0, 0]`, run `inspect-boat` to set `found-key`. Move down and run `take-key` to set `has-key`. Return up and move right three times to the door `[3, 0]`. Run `open-door` to set `door-open` and trigger the winning ending. The collect action is unavailable before inspecting the boat and the door action is unavailable without the key.

From the repository root, use Python 3.9 or later in a virtual environment:

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -p 'test_game_spec.py'
```

The tests check the schema, verify the example's scripted route and exercise invalid payload shapes. Integration with the generator, platform and browser runtime is tracked in the subsequent increment tasks.
