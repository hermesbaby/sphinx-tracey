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
    value["selection"]["inventoryInputs"] = [
        {"id": "inventory-" + "1" * 64, "status": "empty", "publish": False}
    ]
    reference = Draft202012Validator(tif.schema(2))
    validator = tif._schema_validator(2)
    assert validator.is_valid(value) and reference.is_valid(value)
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


@pytest.mark.parametrize("version", [1, 2])
@pytest.mark.parametrize("field", ["revision", "digest"])
def test_exact_provenance_fields_reject_trailing_newline(version, field):
    """TST-48/54: exact source hashes and revisions must not admit a newline."""
    value = json.loads((FIXTURES / "reference.tracey.json").read_text())
    if version == 2:
        value.update(schemaVersion=2, **{"$schema": tif.schema(2)["$id"]})
        value["selection"]["inventoryInputs"] = [
            {"id": "inventory-" + "1" * 64, "status": "empty", "publish": False}
        ]
    tif.validate(value)
    if field == "revision":
        value["versionControlProvenance"][0]["revisionId"] += "\n"
    else:
        value["sources"][0]["sha256"] += "\n"
    assert not Draft202012Validator(tif.schema(version)).is_valid(value)
    assert not tif._schema_validator(version).is_valid(value)
    with pytest.raises(tif.TIFError):
        tif.validate(value)


def test_external_success_path_uses_compiled_validator(monkeypatch):
    """TST-48/31: untrusted records still undergo full schema and semantic checks."""
    raw = (FIXTURES / "inventory.tracey.json").read_text()
    tif._schema_validator(1)

    class SlowValidator:
        def __init__(self, *args, **kwargs):
            raise AssertionError("unnecessary second structural traversal")

    monkeypatch.setattr(tif, "Draft202012Validator", SlowValidator)
    value = tif.loads(raw)
    value["occurrences"][0]["resolved"]["project"] = "not-selected"
    with pytest.raises(tif.TIFError):
        tif.validate(value)
