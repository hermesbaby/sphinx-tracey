"""Independently verify REQ-055/REQ-056 on the actual dogfood export (TST-43/44)."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path


def ranges(value):
    """Traverse the legacy model's physical range records, including placements."""
    if isinstance(value, dict):
        if {"path", "sha256", "encoding", "region"} <= value.keys():
            yield value
        for child in value.values():
            yield from ranges(child)
    elif isinstance(value, list):
        for child in value:
            yield from ranges(child)


def verify(root: Path, model: dict) -> int:
    count = 0
    for item in ranges(model):
        path = (root / item["path"]).resolve()
        assert path.is_relative_to(root.resolve()), item["path"]
        raw = path.read_bytes()
        assert hashlib.sha256(raw).hexdigest() == item["sha256"], item["path"]
        region = item["region"]
        start = region["byteOffset"]
        end = start + region["byteLength"]
        assert 0 <= start < end <= len(raw), item
        encoding = "utf-8-sig" if item["encoding"] == "utf-8" else item["encoding"]
        for offset, prefix in ((start, "start"), (end, "end")):
            text = (
                raw[:offset].decode(encoding).replace("\r\n", "\n").replace("\r", "\n")
            )
            assert region[prefix + "Line"] == text.count("\n") + 1, item
            assert region[prefix + "Column"] == len(text.rsplit("\n", 1)[-1]) + 1, item
        count += 1
    guide = next(a for a in model["items"] if a["id"] == "GUIDE-001")
    assert guide["scope"]["status"] == "exact", guide
    guide_path = "02-user-documentation/01-user-guide/05-exports-and-analysis.md"
    fragments = guide["scope"]["fragments"]
    assert [f["path"] for f in fragments] == [
        guide_path,
        "_includes/provenance.inc",
        guide_path,
    ], fragments
    included = fragments[1]
    assert included["placements"][0]["path"] == guide_path, included
    assert count > 0
    return count


if __name__ == "__main__":
    root = Path(sys.argv[1])
    model = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
    print(f"Verified {verify(root, model)} physical ranges in the dogfood model.")
