"""Lexical rules of identifiers and references."""

from __future__ import annotations

import pytest

from sphinx_tracey.relationships import ConfigurationError, parse_family
from sphinx_tracey.syntax import (
    CANDIDATE,
    explain_malformed,
    natural_key,
    parse_identifier,
    scan_references,
)


def words(text):
    return [word for _, word in scan_references(text)]


@pytest.mark.parametrize("text", ["REQ-001", "REQ_001", "REQ.001", "REQ:001", "REQ001"])
def test_delimiter_kind_is_irrelevant_for_the_family(text):
    """TST-09 (REQ-005, REQ-006): same family and slot, but distinct spellings."""
    identifier = parse_identifier(text)
    assert identifier.family == parse_identifier("REQ-7").family
    assert (identifier.number, identifier.width, identifier.text) == (1, 3, text)
    assert identifier.with_number(12, 3) == text[:-3] + "012"


def test_families():
    """TST-09 (REQ-006): segments and case are significant, singletons are separate."""

    def family(text):
        return parse_identifier(text).family

    assert family("REQ-CAMERA-001") == family("REQ_CAMERA.002")
    assert (
        len(
            {
                family(t)
                for t in (
                    "REQ-CAMERA-1",
                    "REQCAMERA-1",
                    "REQ-1",
                    "req-1",
                    "REQ",
                    "AUTHENTICATION",
                )
            }
        )
        == 6
    )
    assert parse_identifier("REQ").number is None
    assert parse_identifier("REQ-CAMERA2-010").family.segments == ("REQ", "CAMERA2")


@pytest.mark.parametrize(
    ("text", "family"),
    [
        ("REQ-001", "REQ"),
        ("REQ_002", "REQ"),
        ("REQ-CAMERA-001", "REQ-CAMERA"),
        ("REQCAMERA-003", "REQCAMERA"),
        ("STK:Author", "STK:*"),
        ("STK-Engineer", "STK:*"),
        ("STK:Medical:Nurse", "STK:Medical:*"),
        ("stk:Author", "stk:*"),
        ("STK:Tier1", "STK-Tier"),
        ("AUTHENTICATION", ""),
    ],
)
def test_family_follows_from_the_identifier_alone(text, family):
    """TST-09 (REQ-006): the examples of the requirement."""
    assert parse_identifier(text).family.selector == family


def test_kinds_of_families_are_distinct():
    """TST-09 (REQ-006): equal segments do not join numbered, named and single IDs."""
    families = [parse_identifier(t).family for t in ("STK-001", "STK:Author", "STK")]
    assert len(set(families)) == 3
    assert [f.numbered for f in families] == [True, False, False]


@pytest.mark.parametrize("text", ["STK:*", "STK-*", "STK_*", "STK.*"])
def test_named_family_selector(text):
    """TST-59 (REQ-074): the kind of the delimiter is irrelevant."""
    assert parse_family(text) == parse_identifier("STK:Author").family
    assert str(parse_family(text)) == "STK:*"


def test_family_selectors_are_separate():
    """TST-59 (REQ-074): a plain name selects numbered identifiers only."""
    assert parse_family("STK") == parse_identifier("STK-001").family
    assert parse_family("STK") != parse_family("STK:*")
    assert parse_family("STK:*") != parse_family("STK:Medical:*")
    nurse = parse_identifier("STK-Medical.Nurse").family
    assert parse_family("STK:Medical:*") == nurse


@pytest.mark.parametrize(
    "text", ["*", ":*", "STK*", "STK::*", "STK:**", "STK:A*", "2D:*", "", None]
)
def test_invalid_family_selectors(text):
    """TST-59 (REQ-074): a selector is no general pattern."""
    with pytest.raises(ConfigurationError):
        parse_family(text)


@pytest.mark.parametrize(
    ("text", "pending"),
    [
        ("REQ-000", True),
        ("REQ:0", True),
        ("REQ-010", False),
        ("REQ-100", False),
        ("REQ", False),
    ],
)
def test_only_zero_requests_an_allocation(text, pending):
    """TST-09 (REQ-008)."""
    assert parse_identifier(text).pending is pending


@pytest.mark.parametrize(
    "text",
    [
        "",
        "REQ-",
        "REQ.",
        "REQ:",
        "REQ_",
        "REQ--001",
        "REQ/001",
        "-REQ",
        "REQ 1",
        "RÄQ-1",
        "123",
        "2D",
        "2D-REQ-001",
        "REQ-" + "0" * 19,
        "1.2.3",
        "2026-12",
        "REQ-" + "1" * 19,
    ],
)
def test_invalid_identifiers(text):
    """TST-02 (REQ-002, REQ-008): malformed candidates and plain numbers."""
    assert parse_identifier(text) is None


@pytest.mark.parametrize(
    ("candidate", "hint"),
    [
        ("^REQ-", "end with '-'"),
        ("^REQ--001", "repeated"),
        ("^REQ/001", "slash"),
        ("^^REQ-001", "one caret"),
        ("^123", "letter"),
        ("^2D-REQ-001", "start with an ASCII letter"),
        ("^RÄQ-1", "ASCII"),
        ("^REQ-" + "1" * 19, "18 digits"),
    ],
)
def test_guidance(candidate, hint):
    """TST-02 (REQ-002, REQ-021): the complete run is one candidate with a hint."""
    assert CANDIDATE.match(candidate + " text").group() == candidate
    assert hint in explain_malformed(candidate)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("REQ-001.", ["REQ-001"]),
        ("REQ-001:", ["REQ-001"]),
        ("(REQ-001), 'REQ-002'; REQ-003…", ["REQ-001", "REQ-002", "REQ-003"]),
        ("REQ-001–REQ-005 REQ-001--REQ-005", ["REQ-001", "REQ-005"] * 2),
        ("REQ-001/REQ-002", ["REQ-001", "REQ-002"]),
        ("REQ-001abc", ["REQ-001abc"]),
        ("2D-REQ-001 2D 123", []),
        ("REQ-001-a", ["REQ-001-a"]),
        ("REQ-001- REQ-001_ -REQ-001 REQ-001/ /REQ-001 REQ-001..002", []),
        ("REQ-001ä äREQ-001 #REQ-001 @REQ-001 REQ-001@x ^REQ-001 REQ-001^2", []),
        ("docs/REQ-001.md ../REQ-001 C:\\REQ-001 a/REQ-001", []),
        ("https://x.org/?id=REQ-001 www.x.org?REQ-001", []),
        ("[[a#^REQ-001|REQ-001]] ![[REQ-001]]", []),
    ],
)
def test_reference_boundaries(text, expected):
    """TST-01, TST-07 (REQ-002): never recognize a part of a longer token."""
    assert words(text) == expected


def test_scan_reports_positions():
    """TST-01 (REQ-021)."""
    text = "A REQ-001/REQ-002, B"
    assert [(p, w) for p, w in scan_references(text) if "-" in w] == [
        (2, "REQ-001"),
        (10, "REQ-002"),
    ]
    assert all(
        text.startswith(word, position) for position, word in scan_references(text)
    )


def test_natural_order():
    """TST-20 (REQ-026)."""
    ids = ["REQ-10", "REQ-2", "req-2", "ADR-1", "REQ"]
    assert sorted(ids, key=natural_key) == ["ADR-1", "REQ", "REQ-2", "req-2", "REQ-10"]


def test_identifier_boundary():
    """TST-02 (REQ-002): initial letter and exactly eighteen suffix digits."""
    identifier = parse_identifier("REQ-2D-" + "9" * 18)
    assert identifier is not None
    assert identifier.number == 10**18 - 1
    assert identifier.width == 18
