"""TST-48 and TST-31: compiled validation agrees with independent schema checks."""

import copy
import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

from sphinx_tracey import tif

FIXTURES = Path(__file__).parents[1] / "fixtures/tif"


@pytest.mark.parametrize("name", ["reference", "content", "inventory"])
def test_compiled_schema_matches_independent_validator(name):
    value = json.loads((FIXTURES / f"{name}.tracey.json").read_text())
    reference = Draft202012Validator(tif.schema(1))
    validator = tif._schema_validator(1)
    assert validator is tif._schema_validator(1)
    cases = [value]
    for key in value:
        invalid = copy.deepcopy(value)
        invalid.pop(key)
        cases.append(invalid)
        invalid = copy.deepcopy(value)
        invalid[key] = None
        cases.append(invalid)
    for case in cases:
        assert validator.is_valid(case) == reference.is_valid(case)
    assert validator.is_valid(value)


def test_version_two_compiled_schema():
    value = json.loads((FIXTURES / "reference.tracey.json").read_text())
    value.update(schemaVersion=2, **{"$schema": tif.schema(2)["$id"]})
    value["selection"]["inventoryInputs"] = []
    reference = Draft202012Validator(tif.schema(2))
    validator = tif._schema_validator(2)
    assert validator.is_valid(value) == reference.is_valid(value)
    value["selection"]["inventoryInputs"] = [{"id": "\n"}]
    assert not validator.is_valid(value)
    assert not reference.is_valid(value)


def test_machine_index_compact_deterministic_serialization():
    """TST-31: compact output uses the same JSON values and deterministic order."""
    value = {"z": [{"text": "é"}], "a": 123}
    text = tif.dumps(value)
    assert json.loads(text) == value
    assert text == '{"a":123,"z":[{"text":"é"}]}\n'
    with pytest.raises(ValueError):
        tif.dumps({"bad": float("nan")})


def test_snapshot_from_validated_projection_matches_independent_reader():
    """TST-47: reuse validated internal records without a JSON round trip."""
    from sphinx_tracey.inventory import Snapshot

    raw = (FIXTURES / "inventory.tracey.json").read_bytes()
    value = tif.loads(raw.decode("utf-8"))
    assert Snapshot._from_validated_tif(value, None) == Snapshot.parse_tif(raw, None)
