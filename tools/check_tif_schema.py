"""Independent Draft 2020-12 conformance probe for TST-42 (REQ-054).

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
                lambda v: v["artifacts"][0]["marker"]["region"].update(startColumn=0),
            ),
            (
                "unpaired bytes",
                lambda v: v["artifacts"][0]["marker"]["region"].pop("byteLength"),
            ),
            (
                "missing end",
                lambda v: v["artifacts"][0]["marker"]["region"].pop("endLine"),
            ),
            (
                "empty exact scope",
                lambda v: v["artifacts"][0]["scope"].update(fragments=[]),
            ),
            (
                "content leak",
                lambda v: v["artifacts"][0]["scope"]["fragments"][0].update(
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
            ("title leak", lambda v: v["artifacts"][0].update(title="secret")),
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
    for artifact in content["artifacts"]:
        for fragment in artifact["scope"]["fragments"]:
            region = fragment["location"]["region"]
            start, length = region["byteOffset"], region["byteLength"]
            assert raw[start : start + length] == fragment["text"].encode("utf-8")
    print(
        "Draft 2020-12 schema; 3 valid profiles, 26 rejection cases, exact byte witnesses passed."
    )


if __name__ == "__main__":
    check()
