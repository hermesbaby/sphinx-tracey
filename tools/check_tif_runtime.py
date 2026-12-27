"""Verify the actual binder TIF export and local byte witnesses (TST-45/46/48)."""

import sys
from pathlib import Path

from sphinx_tracey.tif import load, verify_source_bytes


def check(root: Path, path: Path):
    model = load(path)
    assert model["contentProfile"] == "reference-only"
    assert model["validity"] == "valid"
    assert model["selection"]["complete"]
    states = verify_source_bytes(model, root)
    assert states and set(states.values()) == {"verified"}, states
    guide = next(a for a in model["artifacts"] if a["identity"]["id"] == "GUIDE-001")
    fragments = guide["scope"]["fragments"]
    assert guide["scope"]["status"] == "exact"
    assert len(fragments) == 3
    assert fragments[1]["location"]["placements"]
    assert all(
        "text" not in f for a in model["artifacts"] for f in a["scope"]["fragments"]
    )
    print(
        f"Validated TIF: {len(model['artifacts'])} artifacts, {len(states)} verified sources."
    )


if __name__ == "__main__":
    check(Path(sys.argv[1]), Path(sys.argv[2]))
