"""Independent Draft 2020-12 conformance probe for TST-42/TST-54 (REQ-054/REQ-068).

Run in the separate environment pinned by tif-schema-requirements.txt.
This checks the schema and fixtures, not a production TIF reader or writer.
"""

from __future__ import annotations

import hashlib
import json
from copy import deepcopy
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "src/sphinx_tracey/schemas/tif-1.schema.json"
FIXTURES = ROOT / "tests/fixtures/tif"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check():
    schema = read(SCHEMA)
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema)
    reference = read(FIXTURES / "reference.tracey.json")
    content = read(FIXTURES / "content.tracey.json")
    inventory = read(FIXTURES / "inventory.tracey.json")
    for example in (reference, content, inventory):
        validator.validate(example)

    def rejected(example, cases):
        for name, mutate in cases:
            candidate = deepcopy(example)
            mutate(candidate)
            assert not validator.is_valid(candidate), name

    rejected(
        reference,
        [
            (
                "newline source revision",
                lambda v: v["versionControlProvenance"][0].update(
                    revisionId=v["versionControlProvenance"][0]["revisionId"] + "\n"
                ),
            ),
            (
                "newline source digest",
                lambda v: v["sources"][0].update(
                    sha256=v["sources"][0]["sha256"] + "\n"
                ),
            ),
            ("legacy format", lambda v: v.pop("format")),
            ("unknown version", lambda v: v.update(schemaVersion=2)),
            (
                "unknown schema",
                lambda v: v.update({"$schema": "https://example.invalid"}),
            ),
            ("unknown property", lambda v: v.update(unexpected=True)),
            ("absolute source", lambda v: v["sources"][0].update(uri="/etc/passwd")),
            ("traversal", lambda v: v["sources"][0].update(uri="docs/../secret")),
            ("Windows path", lambda v: v["sources"][0].update(uri="C:/secret")),
            ("missing digest", lambda v: v["sources"][0].pop("sha256")),
            (
                "bad commit",
                lambda v: v["versionControlProvenance"][0].update(revisionId="HEAD"),
            ),
            (
                "zero column",
                lambda v: v["items"][0]["marker"]["region"].update(startColumn=0),
            ),
            (
                "unpaired bytes",
                lambda v: v["items"][0]["marker"]["region"].pop("byteLength"),
            ),
            (
                "missing end",
                lambda v: v["items"][0]["marker"]["region"].pop("endLine"),
            ),
            (
                "empty exact scope",
                lambda v: v["items"][0]["scope"].update(fragments=[]),
            ),
            (
                "content leak",
                lambda v: v["items"][0]["scope"]["fragments"][0].update(
                    text="secret", textKind="authored"
                ),
            ),
            (
                "partial selection marked complete",
                lambda v: v["selection"].update(kind="documents", documents=["index"]),
            ),
            ("missing resolved target", lambda v: v["occurrences"][0].pop("resolved")),
            (
                "edge without evidence",
                lambda v: v["relationships"][0].update(evidence=[]),
            ),
        ],
    )
    rejected(
        inventory,
        [
            ("content profile", lambda v: v.update(contentProfile="content-inclusive")),
            ("dirty source", lambda v: v["sources"][0].update(state="modified")),
            ("invalid model", lambda v: v.update(validity="invalid")),
            ("pending allocation", lambda v: v["pending"].append({})),
            ("title leak", lambda v: v["items"][0].update(title="secret")),
            (
                "evidence leak",
                lambda v: v["relationships"][0]["evidence"][0].update(phrase="secret"),
            ),
            (
                "diagnostic leak",
                lambda v: v["diagnostics"].append(
                    {
                        "code": "tracey.example",
                        "severity": "warning",
                        "message": "secret",
                    }
                ),
            ),
            (
                "vocabulary leak",
                lambda v: v["relationshipTypes"][0].update(forward=["secret"]),
            ),
            ("build metadata", lambda v: v.update(build=reference["build"])),
        ],
    )
    # Cross-field checks deliberately outside JSON Schema: these are independent
    # fixture witnesses, not the production semantic validator planned in WP-10.
    raw = (FIXTURES / "example-source.txt").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == reference["sources"][0]["sha256"]
    assert len(raw) == reference["sources"][0]["byteLength"]
    assert b"\r\n" in raw
    for trace_item in content["items"]:
        for fragment in trace_item["scope"]["fragments"]:
            region = fragment["location"]["region"]
            start, length = region["byteOffset"], region["byteLength"]
            assert raw[start : start + length] == fragment["text"].encode("utf-8")
    print(
        "Draft 2020-12 schema; 3 valid profiles, 28 rejection cases, exact byte witnesses passed."
    )

    # Build witnesses from the hand-authored raw fixture, not the production
    # exporter or loader. Validate both versions in this separate environment.
    v2_schema = read(SCHEMA.with_name("tif-2.schema.json"))
    Draft202012Validator.check_schema(v2_schema)
    v2 = Draft202012Validator(v2_schema)
    federation = deepcopy(reference)
    federation.update(schemaVersion=2, **{"$schema": v2_schema["$id"]})
    first, second = "inventory-" + "1" * 64, "inventory-" + "2" * 64
    selection = federation["selection"]
    selection["inventoryInputs"] = [
        {"id": first, "status": "current", "revisionId": "b" * 40, "publish": True},
        {"id": second, "status": "empty", "publish": False},
    ]
    selection["externalProjects"] = [
        {
            "id": "supplier",
            "status": "selected",
            "branch": "main",
            "format": "legacy",
            "inventoryInputs": [first],
        }
    ]
    v2.validate(federation)
    assert not validator.is_valid(federation)
    assert not v2.is_valid(reference)
    incomplete = deepcopy(federation)
    incomplete["selection"]["complete"] = False
    incomplete["selection"]["inventoryInputs"][0]["status"] = "stale"
    incomplete["selection"]["externalProjects"][0]["status"] = "stale"
    incomplete["validity"] = "unknown"
    v2.validate(incomplete)

    pinned = deepcopy(federation)
    pinned["selection"]["inventoryInputs"][0].update(ref="b" * 40, publish=False)
    v2.validate(pinned)
    branch = deepcopy(federation)
    branch["selection"]["inventoryInputs"][0].update(ref="refs/heads/inventory")
    v2.validate(branch)

    direct = deepcopy(federation)
    witness = direct["selection"]["inventoryInputs"][0]
    witness.pop("revisionId")
    witness.update(contentSha256="a" * 64, publish=False)
    v2.validate(direct)
    for invalid in (
        {"publish": True},
        {"revisionId": "c" * 40},
        {"ref": "refs/heads/main"},
        {"branch": "main"},
        {"contentSha256": "a" * 63},
    ):
        candidate = deepcopy(direct)
        candidate["selection"]["inventoryInputs"][0].update(invalid)
        assert not v2.is_valid(candidate), invalid

    validator = v2
    rejected(
        federation,
        [
            ("missing inputs", lambda v: v["selection"].pop("inventoryInputs")),
            ("empty input list", lambda v: v["selection"].update(inventoryInputs=[])),
            (
                "bad input identity",
                lambda v: v["selection"]["inventoryInputs"][0].update(
                    id="https://example.invalid"
                ),
            ),
            (
                "missing revision",
                lambda v: v["selection"]["inventoryInputs"][0].pop("revisionId"),
            ),
            (
                "nonimmutable revision",
                lambda v: v["selection"]["inventoryInputs"][0].update(
                    revisionId="HEAD"
                ),
            ),
            (
                "empty with revision",
                lambda v: v["selection"]["inventoryInputs"][1].update(
                    revisionId="c" * 40
                ),
            ),
            (
                "invalid state",
                lambda v: v["selection"]["inventoryInputs"][0].update(status="valid"),
            ),
            (
                "missing authority flag",
                lambda v: v["selection"]["inventoryInputs"][0].pop("publish"),
            ),
            (
                "locator leak",
                lambda v: v["selection"]["inventoryInputs"][0].update(
                    locator="https://user:secret@example.invalid"
                ),
            ),
            (
                "missing project witnesses",
                lambda v: v["selection"]["externalProjects"][0].pop("inventoryInputs"),
            ),
            (
                "duplicate project witnesses",
                lambda v: v["selection"]["externalProjects"][0].update(
                    inventoryInputs=[first, first]
                ),
            ),
            (
                "invalid project witness",
                lambda v: v["selection"]["externalProjects"][0].update(
                    inventoryInputs=["HEAD"]
                ),
            ),
            (
                "newline source revision",
                lambda v: v["versionControlProvenance"][0].update(
                    revisionId=v["versionControlProvenance"][0]["revisionId"] + "\n"
                ),
            ),
            (
                "newline source digest",
                lambda v: v["sources"][0].update(
                    sha256=v["sources"][0]["sha256"] + "\n"
                ),
            ),
            ("v1 discriminator", lambda v: v.update(schemaVersion=1)),
            (
                "bad ref provenance",
                lambda v: v["selection"]["inventoryInputs"][0].update(ref="HEAD"),
            ),
            (
                "newline ref provenance",
                lambda v: v["selection"]["inventoryInputs"][0].update(
                    ref="b" * 40 + "\n"
                ),
            ),
            (
                "newline input identity",
                lambda v: v["selection"]["inventoryInputs"][0].update(id=first + "\n"),
            ),
            (
                "newline input revision",
                lambda v: v["selection"]["inventoryInputs"][0].update(
                    revisionId="b" * 40 + "\n"
                ),
            ),
            (
                "newline project witness",
                lambda v: v["selection"]["externalProjects"][0].update(
                    inventoryInputs=[first + "\n"]
                ),
            ),
        ],
    )
    print(
        "TIF-2: 5 valid states, 25 structural rejection cases, cross-version rejection passed."
    )


if __name__ == "__main__":
    check()
