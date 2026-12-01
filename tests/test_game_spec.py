import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator


CONTRACT = Path(__file__).resolve().parents[1] / "contracts" / "game-spec"


class GameSpecTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        schema = json.loads((CONTRACT / "v0.1.0.schema.json").read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        cls.validator = Draft202012Validator(schema)
        cls.fixture_json = (CONTRACT / "examples" / "lighthouse-v0.1.0.json").read_text(
            encoding="utf-8"
        )

    def test_lighthouse_matches_schema(self):
        self.validator.validate(json.loads(self.fixture_json))

    def test_rejects_invalid_candidate_shapes(self):
        sample_action = json.loads(self.fixture_json)["actions"][0]
        cases = [
            (("schemaVersion",), "0.2.0", "const"),
            (("projectId",), "project-id", "additionalProperties"),
            (("title",), " \t", "pattern"),
            (("title",), "x" * 81, "maxLength"),
            (("scene", "startCell"), [16, 0], "maximum"),
            (("scene", "tiles", 0), "....\n", "not"),
            (("entities", 1, "assetUrl"), "https://example.invalid/key", "additionalProperties"),
            (("entities", 0, "collectedFlag"), "has-key", None),
            (("initialFlags",), {}, "minProperties"),
            (("initialFlags", "door-open"), 0, "type"),
            (("initialFlags", "invalid\n"), False, "not"),
            (("actions", 0, "kind"), "jump", "enum"),
            (("actions", 0, "script"), "unsupported", "additionalProperties"),
            (("actions",), [sample_action] * 33, "maxItems"),
            (("endings", "win", "when"), {}, "minProperties"),
            (("endings", "lose"), None, "type"),
        ]
        for path, value, failed_keyword in cases:
            with self.subTest(path=path, keyword=failed_keyword):
                candidate = json.loads(self.fixture_json)
                owner = candidate
                for key in path[:-1]:
                    owner = owner[key]
                owner[path[-1]] = value
                errors = self.validator.iter_errors(candidate)
                self.assertIn(failed_keyword, {error.validator for error in errors})

    def test_required_fields_cannot_be_omitted(self):
        candidate = json.loads(self.fixture_json)
        del candidate["entities"][1]["collectedFlag"]
        del candidate["endings"]["win"]
        missing_at = {
            tuple(error.absolute_path)
            for error in self.validator.iter_errors(candidate)
            if error.validator == "required"
        }
        self.assertEqual(missing_at, {("entities", 1), ("endings",)})

    def test_lighthouse_walkthrough(self):
        spec = json.loads(self.fixture_json)
        scene = spec["scene"]
        flags = spec["initialFlags"].copy()
        cell = scene["startCell"]
        entities = {entity["id"]: entity for entity in spec["entities"]}
        actions = {action["id"]: action for action in spec["actions"]}

        def matches(requirements):
            return all(flags[key] == value for key, value in requirements.items())

        def move_to(x, y):
            nonlocal cell
            self.assertEqual(abs(x - cell[0]) + abs(y - cell[1]), 1)
            self.assertEqual(scene["tiles"][y][x], ".")
            cell = [x, y]

        def perform_action(action_id):
            action = actions[action_id]
            entity = entities[action["target"]]
            self.assertEqual(cell, entity["cell"])
            if not matches(action["requires"]):
                return False
            if action["kind"] == "collect":
                self.assertEqual(entity["kind"], "item")
                if flags[entity["collectedFlag"]]:
                    return False
                flags[entity["collectedFlag"]] = True
            self.assertGreaterEqual(flags.keys(), action["sets"].keys())
            flags.update(action["sets"])
            return True

        win = spec["endings"]["win"]["when"]
        self.assertFalse(matches(win))
        for x in (1, 2, 3):
            move_to(x, 0)
        self.assertFalse(perform_action("open-door"))
        self.assertFalse(matches(win))
        for x in (2, 1, 0):
            move_to(x, 0)
        move_to(0, 1)
        self.assertFalse(perform_action("take-key"))
        move_to(0, 0)

        self.assertTrue(perform_action("inspect-boat"))
        move_to(0, 1)
        self.assertTrue(perform_action("take-key"))
        self.assertFalse(perform_action("take-key"))
        move_to(0, 0)
        for x in (1, 2, 3):
            move_to(x, 0)
        self.assertFalse(matches(win))
        self.assertTrue(perform_action("open-door"))
        self.assertTrue(matches(win))
