"""Independent contract tests for YAML vocabulary resources."""

import pytest

from sphinx_tracey.relationships import ConfigurationError, Vocabulary


def test_resource_vocabulary(tmp_path):
    """TST-51 (REQ-064): files, inline YAML, optional built-ins and direction."""
    (tmp_path / "custom.yaml").write_text(
        """relationships:
  supports:
    forward: {en: [supports, provides support for], de: unterstützt}
    inverse: {en: is supported by}
    families: {source: [SYS, SWR], target: STK}
""",
        encoding="utf-8",
    )
    vocabulary = Vocabulary.from_resources(
        {
            "builtin": False,
            "files": ["custom.yaml"],
            "inline": "relationships: enables",
        },
        tmp_path,
    )
    assert vocabulary.find("verifies") is None
    assert vocabulary.find("supports").type == "supports"
    assert vocabulary.find("unterstützt").direction == "forward"
    assert vocabulary.find("is supported by").direction == "inverse"
    assert vocabulary.find("enables").direction == "forward"
    from sphinx_tracey.relationships import parse_family

    assert vocabulary.allows("supports", parse_family("SYS"), parse_family("STK"))
    assert not vocabulary.allows("supports", parse_family("STK"), parse_family("SYS"))
    assert (
        Vocabulary.from_resources({}, tmp_path).phrases == Vocabulary.create().phrases
    )


@pytest.mark.parametrize(
    "inline",
    [
        "relationships: {x: {forward: []}}",
        "relationships: {references: null}",
        "relationships: {x: {forward: x, forward: y}}",
        "relationships: {x: {neutral: x, families: {source: A}}}",
        "relationships: {x: {forward: verifies}}",
        "relationships: {x: {unknown: x}}",
        "relationships: !!python/object:builtins.object {}",
    ],
)
def test_invalid_resources(tmp_path, inline):
    """TST-51 (REQ-064): reject invalid structure, collisions and unsafe YAML."""
    with pytest.raises(ConfigurationError):
        Vocabulary.from_resources({"inline": inline}, tmp_path)


def test_empty_resources(tmp_path):
    """TST-51 (REQ-064): empty typed vocabulary retains ordinary target lists."""
    vocabulary = Vocabulary.from_resources({"builtin": False}, tmp_path)
    assert not vocabulary.phrases
    assert vocabulary.parse("REQ-1 and REQ-2").predicate is None
    assert vocabulary.parse("verifies REQ-1") is None


def test_resource_order_and_family_conflicts(tmp_path):
    """TST-51 (REQ-064): resource order cannot decide semantics."""
    (tmp_path / "a.yaml").write_text(
        "relationships: {x: {forward: does x, families: {source: A, target: B}}}"
    )
    (tmp_path / "b.yaml").write_text(
        "relationships: {x: {inverse: is done by, families: {source: A, target: B}}}"
    )
    a = Vocabulary.from_resources({"files": ["a.yaml", "b.yaml"]}, tmp_path)
    b = Vocabulary.from_resources({"files": ["b.yaml", "a.yaml"]}, tmp_path)
    assert a == b
    (tmp_path / "b.yaml").write_text(
        "relationships: {x: {families: {source: B, target: A}}}"
    )
    with pytest.raises(ConfigurationError, match="conflicting families"):
        Vocabulary.from_resources({"files": ["a.yaml", "b.yaml"]}, tmp_path)
    with pytest.raises(ConfigurationError, match="missing.yaml"):
        Vocabulary.from_resources({"files": ["missing.yaml"]}, tmp_path)


def test_equivalent_family_restrictions_compose(tmp_path):
    """TST-51 (REQ-064): equivalent delimiter spellings are not conflicting pairs."""
    (tmp_path / "a.yaml").write_text(
        "relationships: {x: {families: {source: SYS-REQ, target: STK}}}"
    )
    (tmp_path / "b.yaml").write_text(
        "relationships: {x: {families: {source: SYS.REQ, target: STK}}}"
    )
    from sphinx_tracey.relationships import parse_family

    for settings, legacy in (
        ({"files": ["a.yaml", "b.yaml"]}, None),
        ({"files": ["a.yaml"]}, {"x": {"families": [("SYS.REQ", "STK")]}}),
    ):
        vocabulary = Vocabulary.from_resources(settings, tmp_path, legacy)
        assert vocabulary.allows("x", parse_family("SYS_REQ"), parse_family("STK"))
        assert not vocabulary.allows("x", parse_family("STK"), parse_family("SYS_REQ"))
