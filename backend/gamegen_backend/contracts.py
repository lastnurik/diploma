import json
from decimal import Decimal
from importlib.resources import files
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, validators

OPENAPI = "story-api/v1.openapi.json"
GAME_SPEC = "game-spec/v0.1.0.schema.json"
LIGHTHOUSE = "game-spec/examples/lighthouse-v0.1.0.json"
WORKER_REQUEST = "ai-worker/v1.request.schema.json"
WORKER_RESULT = "ai-worker/v1.result.schema.json"
SPEC_VERSION = "0.1.0"


def contract_bytes(path: str) -> bytes:
    packaged = files(__package__).joinpath("contracts", *path.split("/"))
    if packaged.is_file():
        return packaged.read_bytes()
    # Editable installs read the canonical repository files.
    root = Path(__file__).resolve().parents[2]
    return (root / "contracts" / path).read_bytes()


def strict_json(data: bytes) -> Any:
    def unique_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("Duplicate JSON key")
            result[key] = value
        return result

    def number(text: str) -> int | Decimal:
        if len(text) > 16:
            raise ValueError("JSON number exceeded the supported length")
        return int(text) if text.lstrip("-").isdigit() else Decimal(text)

    def reject_nonfinite(_value: str) -> None:
        raise ValueError("Non-finite JSON number")

    try:
        result = json.loads(data.decode("utf-8"), object_pairs_hook=unique_pairs,
                            parse_int=number, parse_float=number, parse_constant=reject_nonfinite)
    except RecursionError:
        raise ValueError("JSON nesting exceeded the supported depth") from None

    pending = [(result, 0)]
    while pending:
        value, depth = pending.pop()
        if depth > 32:
            raise ValueError("JSON nesting exceeded the supported depth")
        if isinstance(value, dict):
            for key, child in value.items():
                key.encode("utf-8")
                pending.append((child, depth + 1))
        elif isinstance(value, list):
            pending.extend((child, depth + 1) for child in value)
        elif isinstance(value, str):
            value.encode("utf-8")
    return result


def _integer(checker, value: object) -> bool:
    if isinstance(value, Decimal):
        return value == value.to_integral_value()
    return Draft202012Validator.TYPE_CHECKER.is_type(value, "integer")


SchemaValidator = validators.extend(Draft202012Validator, type_checker=Draft202012Validator.TYPE_CHECKER.redefine("integer", _integer))


def contract_schema(path: str):
    return SchemaValidator(strict_json(contract_bytes(path)))


def story_examples(openapi: dict) -> dict:
    return openapi["paths"]["/api/v1/stories"]["post"]["requestBody"]["content"]["application/json"]["examples"]
