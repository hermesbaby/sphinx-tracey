"""Vocabulary and grammar of controlled declarations."""

from __future__ import annotations

import pytest

from sphinx_tracey.relationships import (
    BUILTIN,
    ConfigurationError,
    Vocabulary,
    parse_family,
)

VOCABULARY = Vocabulary.create()


def parse(text, vocabulary=VOCABULARY):
    result = vocabulary.parse(text)
    if result is None or result.predicate is None:
        return None
    subject = result.subject and result.subject[1]
    return (subject, *result.predicate[:2], [t for _, t in result.targets])


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        (
            "Verifies REQ-001 and REQ-002.",
            (None, "verifies", "forward", ["REQ-001", "REQ-002"]),
        ),
        (
            "REQ-003 is verified by TC-001",
            ("REQ-003", "verifies", "inverse", ["TC-001"]),
        ),
        ("is  verified   by TC-001;", (None, "verifies", "inverse", ["TC-001"])),
        ("SEE ALSO A-1, B-1, and C-1", (None, "see", "forward", ["A-1", "B-1", "C-1"])),
        (
            "Siehe auch A-1 & B-1 + C-1 und D-1",
            (None, "see", "forward", ["A-1", "B-1", "C-1", "D-1"]),
        ),
        ("Wird erfüllt durch A-1", (None, "satisfies", "inverse", ["A-1"])),
        (
            "depends on AUTHENTICATION",
            (None, "depends-on", "forward", ["AUTHENTICATION"]),
        ),
        ("REQ-1 Supersedes REQ:1", ("REQ-1", "supersedes", "forward", ["REQ:1"])),
    ],
)
def test_declarations(text, expected):
    """TST-15 (REQ-016, REQ-019): both languages, directions and all separators."""
    assert parse(text) == expected


@pytest.mark.parametrize(
    "text",
    [
        "This verifies REQ-001 completely.",
        "If possible, verifies REQ-001",
        "Does not verify REQ-001",
        "REQ-001 is not verified by TC-001",
        "Verifies REQ-001 or REQ-002",
        "Verifies REQ-001 REQ-002",
        "Verifies REQ-001,",
        "Verifies REQ-001-",
        "Verifies",
        "Verifies the login",
        "The user sees REQ-001",
    ],
)
def test_prose_is_not_interpreted(text):
    """TST-16 (REQ-016, REQ-019): no conditions, negation or language analysis."""
    assert parse(text) is None


def test_additive_configuration():
    """TST-15 (REQ-019): project vocabulary extends the reusable one."""
    vocabulary = Vocabulary.create(
        {
            "mitigates": {
                "forward": ["mitigates"],
                "neutral": ["Mitigation"],
                "families": [("DD", "RSK")],
            },
            "verifies": {"forward": ["checks"]},
        },
        ["as well as"],
    )
    assert parse("checks A-1 as well as B-1", vocabulary) == (
        None,
        "verifies",
        "forward",
        ["A-1", "B-1"],
    )
    neutral = vocabulary.find("mitigation")
    dd, rsk = parse_family("DD"), parse_family("RSK")
    assert vocabulary.orient(neutral, dd, rsk) == "forward"
    assert vocabulary.orient(neutral, rsk, dd) == "inverse"
    assert vocabulary.orient(neutral, dd, dd) is None
    assert not vocabulary.allows("mitigates", rsk, dd)
    assert vocabulary.allows("verifies", rsk, dd)


@pytest.mark.parametrize(
    ("relationships", "conjunctions"),
    [
        ({"references": {"forward": ["mentions"]}}, []),
        ({"x": {"forward": "x"}}, []),
        ({"x": {"forward": [" "]}}, []),
        ({"x": {"sideways": ["x"]}}, []),
        ({"x": {"forward": ["verifies"]}}, []),
        ({"x": {"families": ["A"]}}, []),
        ({"x": ["x"]}, []),
        ({}, "and"),
        ({}, [""]),
    ],
)
def test_invalid_configuration(relationships, conjunctions):
    """TST-15 (REQ-019): contradictions are errors instead of guesses."""
    with pytest.raises(ConfigurationError):
        Vocabulary.create(relationships, conjunctions)


def test_phrases_are_unambiguous():
    """TST-15 (REQ-016)."""
    assert len(VOCABULARY.phrases) == sum(
        len(phrases) for spec in BUILTIN.values() for phrases in spec.values()
    )
