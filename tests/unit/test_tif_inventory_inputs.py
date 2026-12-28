"""Independent version-2 input-provenance controls for federation."""

from copy import deepcopy
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

from sphinx_tracey.tif import TIFError, load, schema, semantic_projection, validate
from sphinx_tracey.tif_export import inventory_projection

FIXTURE = Path(__file__).parents[1] / "fixtures/tif/reference.tracey.json"
INPUT = "inventory-" + "1" * 64
SECOND = "inventory-" + "2" * 64


@pytest.fixture
def model():
    value = load(FIXTURE)
    value.update(
        schemaVersion=2, **{"$schema": value["$schema"].replace("tif-1", "tif-2")}
    )
    value["selection"]["inventoryInputs"] = [
        {"id": INPUT, "status": "current", "revisionId": "b" * 40, "publish": True},
        {"id": SECOND, "status": "empty", "publish": False},
    ]
    return value


def test_local_version_2_export_and_version_1_publication(model):
    """TST-54 (REQ-068): versioned local evidence is not published to other inputs."""
    Draft202012Validator(schema(2)).validate(model)
    validate(model)
    result = inventory_projection(model)
    assert result["schemaVersion"] == 1
    assert "inventoryInputs" not in result["selection"]
    assert result["$schema"] == schema(1)["$id"]
    validate(result)
    assert model["schemaVersion"] == 2


@pytest.mark.parametrize(
    "change",
    [
        "duplicate",
        "two_writers",
        "bad_revision",
        "stale_complete",
        "unavailable_complete",
        "secret",
        "missing_witness",
        "v1_discriminator",
    ],
)
def test_reject_contradictory_input_evidence(model, change):
    """TST-54 (REQ-068): the independent reader rejects contradictory input evidence."""
    records = model["selection"]["inventoryInputs"]
    if change == "duplicate":
        records[1]["id"] = INPUT
    elif change == "two_writers":
        records[1]["publish"] = True
    elif change == "bad_revision":
        records[0]["revisionId"] = "HEAD"
    elif change == "stale_complete":
        records[0]["status"] = "stale"
    elif change == "unavailable_complete":
        records[1]["status"] = "unavailable"
    elif change == "secret":
        records[0]["locator"] = "https://user:secret@example.invalid"
    elif change == "missing_witness":
        model["selection"]["externalProjects"] = [
            {
                "id": "remote",
                "status": "invalid",
                "inventoryInputs": ["inventory-" + "3" * 64],
            }
        ]
    else:
        model["schemaVersion"] = 1
    with pytest.raises(TIFError):
        validate(model)


def test_partial_input_state_is_not_complete(model):
    """TST-54 (REQ-068): a stale input remains observable in offline analysis."""
    model["selection"]["inventoryInputs"][0]["status"] = "stale"
    model["selection"]["complete"] = False
    model["validity"] = "unknown"
    validate(model)
    with pytest.raises(TIFError):
        inventory_projection(model)


def test_projection_order_independent(model):
    """TST-54 (REQ-068): provenance record arrays are sets."""
    reordered = deepcopy(model)
    reordered["selection"]["inventoryInputs"].reverse()
    assert semantic_projection(model) == semantic_projection(reordered)


@pytest.mark.parametrize("field", ["id", "revisionId", "witness"])
def test_reject_newline_terminated_inventory_hashes(model, field):
    """TST-54: input identities and revision hashes must be exact."""
    inputs = model["selection"]["inventoryInputs"]
    if field == "witness":
        inputs[0]["id"] += "\n"
        model["selection"]["externalProjects"] = [
            {"id": "supplier", "status": "invalid", "inventoryInputs": [INPUT + "\n"]}
        ]
    else:
        inputs[0][field] += "\n"
    with pytest.raises(TIFError):
        validate(model)


def test_pinned_input_provenance(model):
    """TST-54: a pinned input witnesses its exact commit and is read-only."""
    input_record = model["selection"]["inventoryInputs"][0]
    input_record.update(ref="b" * 40, publish=False)
    validate(model)
    input_record["publish"] = True
    with pytest.raises(TIFError):
        validate(model)
    input_record["publish"] = False
    input_record["revisionId"] = "c" * 40
    with pytest.raises(TIFError):
        validate(model)
