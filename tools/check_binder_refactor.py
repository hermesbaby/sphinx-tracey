"""Compare semantic observations while permitting new document paths and coordinates."""

import json
import sys
from collections import Counter
from pathlib import Path


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True)


def projection(model):
    assert model["validity"] == "valid", model["validity"]
    assert model["selection"]["complete"]
    assert not model["pending"], model["pending"]
    items = Counter(
        canonical(
            {
                "identity": record["identity"],
                "parent": record.get("parent"),
                "scope_kind": record["scope"]["kind"],
                "scope_status": record["scope"]["status"],
            }
        )
        for record in model["items"]
    )
    edges = Counter(
        canonical(
            {
                "source": edge["source"],
                "type": edge["type"],
                "target": edge["target"],
            }
        )
        for edge in model["relationships"]
    )
    occurrences = Counter(
        canonical(
            {
                key: record.get(key)
                for key in (
                    "declaringProject",
                    "target",
                    "status",
                    "resolved",
                    "owner",
                    "relationship",
                )
            }
        )
        for record in model["occurrences"]
    )
    diagnostics = Counter(
        canonical({key: record.get(key) for key in ("code", "severity", "message")})
        for record in model["diagnostics"]
    )
    return {
        "items": items,
        "relationships": edges,
        "occurrences and owners": occurrences,
        "diagnostics": diagnostics,
    }


def compare(before, after):
    left, right = projection(before), projection(after)
    failed = False
    for name in left:
        removed, added = left[name] - right[name], right[name] - left[name]
        if removed or added:
            failed = True
            print(f"{name}: removed={dict(removed)}; added={dict(added)}")
        else:
            print(f"{name}: unchanged ({sum(left[name].values())})")
    if failed:
        raise SystemExit("Binder semantic comparison failed")


if __name__ == "__main__":
    compare(
        json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")),
        json.loads(Path(sys.argv[2]).read_text(encoding="utf-8")),
    )
