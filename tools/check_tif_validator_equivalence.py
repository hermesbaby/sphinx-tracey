"""TST-48/54: compare both structural validators on deterministic mutated fixtures."""

import copy
import json
from pathlib import Path

from jsonschema import Draft202012Validator
from jsonschema_rs import Draft202012Validator as CompiledValidator

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests/fixtures/tif"


def fields(value, path=()):
    if isinstance(value, dict):
        for key, child in value.items():
            yield (*path, key), child
            yield from fields(child, (*path, key))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield (*path, index), child
            yield from fields(child, (*path, index))


def check():
    checked = 0
    inputs = []
    for path in sorted(FIXTURES.glob("*.json")):
        inputs.append((path.name, json.loads(path.read_text(encoding="utf-8"))))
    reference = json.loads(
        (FIXTURES / "reference.tracey.json").read_text(encoding="utf-8")
    )
    reference.update(
        schemaVersion=2, **{"$schema": reference["$schema"].replace("tif-1", "tif-2")}
    )
    reference["selection"]["inventoryInputs"] = [
        {"id": "inventory-" + "1" * 64, "status": "empty", "publish": False}
    ]
    inputs.append(("reference version 2", reference))
    for name, value in inputs:
        version = value["schemaVersion"]
        schema = json.loads(
            (ROOT / f"src/sphinx_tracey/schemas/tif-{version}.schema.json").read_text(
                encoding="utf-8"
            )
        )
        python = Draft202012Validator(schema)
        compiled = CompiledValidator(schema, offline=True)
        assert python.is_valid(value) and compiled.is_valid(value), name
        for path, child in fields(value):
            mutations = [None, True, False, 0, 1.0, -1, 2**80, "", "\n", {}, []]
            if isinstance(child, str):
                mutations.extend((child + "\n", child + "\0"))
            for mutation in mutations:
                candidate = copy.deepcopy(value)
                target = candidate
                for key in path[:-1]:
                    target = target[key]
                target[path[-1]] = mutation
                assert python.is_valid(candidate) == compiled.is_valid(candidate), (
                    name,
                    path,
                    mutation,
                )
                checked += 1
    print(f"{checked} deterministic schema mutations; no validator differences")


if __name__ == "__main__":
    check()
