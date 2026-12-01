from collections import defaultdict, deque
from dataclasses import dataclass
from hashlib import sha256

from .contracts import GAME_SPEC, contract_schema, strict_json
from .problems import GenerationFailure

MAX_SPEC_BYTES = 65_536
_MOVES = ((0, -1), (1, 0), (0, 1), (-1, 0))


@dataclass(frozen=True)
class VerifiedGame:
    content: bytes
    sha256: str


@dataclass(frozen=True)
class FlagMask:
    on: int
    off: int

    def matches(self, flags: int) -> bool:
        return flags & self.on == self.on and not flags & self.off


@dataclass(frozen=True)
class Action:
    hidden_flag: int
    requires: FlagMask
    effect: FlagMask


def _require(condition: bool) -> None:
    if not condition:
        raise GenerationFailure("SPEC_SEMANTICS_INVALID")


class ArtifactValidator:
    def __init__(self, limit: int):
        self._schema = contract_schema(GAME_SPEC)
        self._limit = limit

    def verify(self, content: bytes) -> VerifiedGame:
        if len(content) > MAX_SPEC_BYTES:
            raise GenerationFailure("SPEC_INVALID")
        try:
            spec = strict_json(content)
        except (ValueError, ArithmeticError):
            raise GenerationFailure("SPEC_INVALID") from None
        if not self._schema.is_valid(spec):
            raise GenerationFailure("SPEC_INVALID")
        self._check_reachability(spec)
        return VerifiedGame(content, sha256(content).hexdigest())

    def _check_reachability(self, spec: dict) -> None:
        flags = {name: 1 << index for index, name in enumerate(spec["initialFlags"])}
        rows = spec["scene"]["tiles"]
        width = len(rows[0])
        _require(all(len(row) == width for row in rows))

        def walkable(x: int, y: int) -> bool:
            return 0 <= y < len(rows) and 0 <= x < width and rows[y][x] == "."

        def cell(coordinates: list) -> int:
            x, y = map(int, coordinates)
            _require(walkable(x, y))
            return y * width + x

        def mask(mapping: dict) -> FlagMask:
            _require(mapping.keys() <= flags.keys())
            return FlagMask(sum(flags[key] for key in mapping if mapping[key]),
                            sum(flags[key] for key in mapping if not mapping[key]))

        start = cell(spec["scene"]["startCell"])
        initial = mask(spec["initialFlags"]).on
        entities = {}
        item_flags = 0
        for entity in spec["entities"]:
            _require(entity["id"] not in entities)
            collected = 0
            if entity["kind"] == "item":
                collected = flags.get(entity["collectedFlag"], 0)
                _require(bool(collected) and not collected & (item_flags | initial))
                item_flags |= collected
            entities[entity["id"]] = (cell(entity["cell"]), collected)

        action_ids = set()
        actions: dict[int, list[Action]] = defaultdict(list)
        for action in spec["actions"]:
            _require(action["id"] not in action_ids and action["target"] in entities)
            action_ids.add(action["id"])
            position, hidden_flag = entities[action["target"]]
            collect = action["kind"] == "collect"
            _require(not collect or bool(hidden_flag))
            collected = hidden_flag if collect else 0
            requirements = mask(action["requires"])
            effect = mask(action["sets"])
            _require(not (effect.off & item_flags or effect.on & item_flags & ~collected))
            actions[position].append(Action(hidden_flag, requirements, FlagMask(effect.on | collected, effect.off)))

        endings = spec["endings"]
        win = mask(endings["win"]["when"])
        lose = mask(endings["lose"]["when"]) if "lose" in endings else None
        _require(not win.matches(initial) and (lose is None or not lose.matches(initial)))

        first = (start, initial, False)
        queue = deque([first])
        visited = {first}

        def visit(state: tuple[int, int, bool]) -> None:
            if state not in visited:
                visited.add(state)
                queue.append(state)

        examined = 0
        while queue:
            if examined >= self._limit:
                raise GenerationFailure("ENDING_UNVERIFIED")
            examined += 1
            position, state_flags, has_action = queue.popleft()
            if lose is not None and lose.matches(state_flags):
                continue
            if win.matches(state_flags):
                if has_action:
                    return
                continue

            x, y = position % width, position // width
            for dx, dy in _MOVES:
                nx, ny = x + dx, y + dy
                if walkable(nx, ny):
                    visit((ny * width + nx, state_flags, has_action))
            for action in actions.get(position, ()):
                if state_flags & action.hidden_flag or not action.requires.matches(state_flags):
                    continue
                updated = (state_flags | action.effect.on) & ~action.effect.off
                if updated != state_flags:
                    visit((position, updated, True))
        raise GenerationFailure("ENDING_UNREACHABLE")
