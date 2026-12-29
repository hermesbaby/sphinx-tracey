"""Evaluate conservative family diagnostics on fixed authored labels (TST-31)."""

from __future__ import annotations

import json
from pathlib import Path

from sphinx_tracey.similarity import FamilyIndex, similar_families
from sphinx_tracey.syntax import parse_identifier

FIXTURE = (
    Path(__file__).resolve().parents[1] / "tests/fixtures/similarity/calibration.json"
)


def evaluate(labels: dict) -> dict:
    """Compare authored expectations, scorer and indexed lookup independently."""
    pairs = [(label, a, b) for label in ("typo", "distinct") for a, b in labels[label]]
    assert len({(min(a, b), max(a, b)) for _, a, b in pairs}) == len(pairs)
    families = {
        name: parse_identifier(name + "-1").family
        for _, a, b in pairs
        for name in (a, b)
    }
    index = FamilyIndex(families.values())
    counts = dict.fromkeys(("tp", "fp", "tn", "fn"), 0)
    discrepancies = []
    for label, a, b in pairs:
        left, right = families[a], families[b]
        predicted = similar_families(left, right)
        assert predicted == similar_families(right, left)
        assert predicted == (right in index.similar(left))
        assert predicted == (left in index.similar(right))
        expected = label == "typo"
        counts[
            ("t" if predicted == expected else "f") + ("p" if predicted else "n")
        ] += 1
        if predicted != expected:
            discrepancies.append(
                {"pair": [a, b], "expected": label, "suggested": predicted}
            )
    tp, fp, tn, fn = (counts[key] for key in ("tp", "fp", "tn", "fn"))
    return {
        **counts,
        "precision": tp / (tp + fp),
        "recall": tp / (tp + fn),
        "specificity": tn / (tn + fp),
        "discrepancies": discrepancies,
    }


def main():
    report = evaluate(json.loads(FIXTURE.read_text(encoding="utf-8")))
    print(json.dumps(report, indent=2))
    if report["precision"] < 0.9 or report["recall"] < 0.8:
        raise SystemExit("similarity calibration below acceptance limits")


if __name__ == "__main__":
    main()
