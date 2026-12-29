"""Precision and performance of the similarity rules (EXP-07)."""

from __future__ import annotations

import random
import time

import pytest

from sphinx_tracey.similarity import FamilyIndex, closest, similar_families
from sphinx_tracey.syntax import parse_identifier

# Families that are typing errors of each other.
TYPOS = [
    ("REQ", "req"),
    ("REQ", "Req"),
    ("REQ", "RQE"),
    ("REQ", "REQS"),
    ("RSK", "RKS"),
    ("REQ-CAMERA", "REQ-CAMRA"),
    ("REQ-CAMERA", "REQCAMERA"),
    ("SYSTEM", "SYTSEM"),
    ("SYSREQ", "SYSERQ"),
    ("DECISION", "DECISON"),
    ("DECISION", "DECISSION"),
    ("INTERFACE", "INTERFASE"),
    ("TEST-CASE", "TESTCASE"),
    ("TEST", "TESTS"),
    ("SWRS-LOGIN", "SWRS-LOIGN"),
    ("HAZARD", "HAZRAD"),
]
# Families that real projects use side by side.
DISTINCT = [
    ("REQ", "RSK"),
    ("REQ", "SEQ"),
    ("DD", "OD"),
    ("TC", "TS"),
    ("TST", "TS"),
    ("HWREQ", "SWREQ"),
    ("HW-REQ", "SW-REQ"),
    ("SYS", "SW"),
    ("SRS", "SDS"),
    ("SRS", "SWRS"),
    ("FR", "NFR"),
    ("FREQ", "NFREQ"),
    ("UC", "US"),
    ("ADR", "DDR"),
    ("UTF", "UT"),
    ("CAM1", "CAM2"),
    ("TYPEA", "TYPEB"),
    ("LOG-IN", "LOG-OUT"),
    ("SYS-REQ", "SYS-RSK"),
    ("ISO", "IEC"),
    ("IEC", "IEEE"),
    ("REQ-A", "REQ-B"),
    ("HAZ", "HAR"),
    ("STK", "STKR"),
    ("CR", "PR"),
    ("EPIC", "EPIB"),
    ("INPUT", "OUTPUT"),
    ("RISK", "DISK"),
    ("DOC", "DOD"),
    ("SW", "SWE"),
]


def family(text):
    return parse_identifier(f"{text}-1").family


@pytest.mark.parametrize(("a", "b"), TYPOS)
def test_typing_errors_are_similar(a, b):
    """TST-18 (REQ-020): case, transposition, omission and delimiters."""
    assert similar_families(family(a), family(b)) and similar_families(
        family(b), family(a)
    )


@pytest.mark.parametrize(("a", "b"), DISTINCT)
def test_deliberate_differences_are_not(a, b):
    """TST-18 (REQ-020, REQ-042): no noise for realistic neighbors."""
    assert not similar_families(family(a), family(b))


def test_index_is_equivalent_to_all_pairs():
    """TST-31 (REQ-020): the index only accelerates the comparison."""
    names = sorted({n for pair in (*TYPOS, *DISTINCT) for n in pair})
    families = [family(n) for n in names]
    index = FamilyIndex(families)
    for candidate in families:
        assert index.similar(candidate) == sorted(
            f for f in families if similar_families(candidate, f)
        )


def test_suggestions_are_bounded_and_deterministic():
    """TST-18, TST-31 (REQ-020)."""
    members = [f"REQ-{n:03d}" for n in range(1, 500)]
    expected = closest("REQ-0100", members)
    assert expected == ["REQ-010", "REQ-100"]
    assert closest("REQ-150", members) == ["REQ-150", "REQ-050", "REQ-100"]
    random.Random(1).shuffle(members)
    assert closest("REQ-0100", members) == expected


def test_large_corpus():
    """TST-31 (REQ-042): 5000 families are compared in a moment."""
    source = random.Random(7)
    names = {
        "".join(source.choices("ABCDEFGHIJKLMNOPQRSTUVWXYZ", k=6)) for _ in range(5000)
    }
    start = time.perf_counter()
    index = FamilyIndex(family(n) for n in names)
    pairs = sum(len(index.similar(family(n))) for n in names)
    assert pairs < 20
    assert time.perf_counter() - start < 10


def test_identifier_index_matches_exhaustive_search():
    """TST-31: deletion keys preserve all edit-distance-one corrections."""
    from sphinx_tracey.similarity import IdentifierIndex

    members = [f"REQ-{n:04d}" for n in range(1, 2001)]
    members += ["REQ-01", "REQ-2", "REQ_003", "REQ:04"]
    index = IdentifierIndex(members)
    queries = [
        "REQ-0010",
        "REQ-010",
        "REQ-1000",
        "REQ-0201",
        "REQ-2100",
        "REQ-040",
        "REQ-00001",
        "REQ_001",
        "REQ:04",
        "req-0001",
        "REQ-9999",
    ]
    random.Random(71).shuffle(members)
    for query in queries:
        assert index.closest(query) == closest(query, members)


def test_held_out_calibration():
    """TST-31 (REQ-020, REQ-042): precision-first held-out family-pair labels."""
    import importlib.util
    import json
    from pathlib import Path

    root = Path(__file__).resolve().parents[2]
    spec = importlib.util.spec_from_file_location(
        "check_similarity_quality", root / "tools/check_similarity_quality.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    report = module.evaluate(json.loads(module.FIXTURE.read_text(encoding="utf-8")))
    assert report["precision"] >= 0.9
    assert report["recall"] >= 0.8
    assert report["tp"] + report["fn"] == 16
    assert report["tn"] + report["fp"] == 24


def test_family_index_bounds_long_names_without_losing_suggestions(monkeypatch):
    """TST-31: long names do not allocate quadratic deletion keys."""
    import sphinx_tracey.similarity as similarity

    original = similarity._keys

    def bounded_keys(candidate):
        assert sum(map(len, candidate.segments)) <= 1024
        return original(candidate)

    monkeypatch.setattr(similarity, "_keys", bounded_keys)
    names = [family("A" * 2048), family("A" * 2047 + "S"), family("REQ")]
    index = FamilyIndex(names)
    for candidate in [*names, family("A" * 2049), family("REQS")]:
        assert index.similar(candidate) == sorted(
            f for f in names if similar_families(candidate, f)
        )
