"""Item identifiers in code and tests refer to defined items (TST-29)."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
ITEM = r"(?:REQ|TST|DD|ADR|RSK|EXP|OD)-\d+"
#: Test files use identifiers of the same families as example data. Only the
#: docstrings of the test functions trace to the specification.
DOCSTRING = re.compile(r'def test_\w+\(.*?\).*?:\n    """(TST-.*?)"""', re.DOTALL)

pytestmark = pytest.mark.skipif(not (ROOT / "docs").is_dir(), reason="no documentation")


def text(directory: str, pattern: str) -> str:
    files = sorted((ROOT / directory).rglob(pattern))
    return "\n".join(path.read_text(encoding="utf-8") for path in files)


def defined() -> set[str]:
    files = [
        *sorted((ROOT / "docs").glob("[0-9][0-9]-*.md")),
        ROOT / "docs/05-feasibility/index.md",
    ]
    content = "\n".join(path.read_text(encoding="utf-8") for path in files)
    content = re.sub(r"^(~~~|```).*?^\1", "", content, flags=re.DOTALL | re.MULTILINE)
    content = re.sub(r"`[^`\n]*`", "", content)
    items = re.findall(rf"\^({ITEM})\b", content)
    assert len(items) == len(set(items)), "an item is defined more than once"
    return set(items)


def test_numbered_binder_documents_are_discovered(tmp_path, monkeypatch):
    """TST-29 (REQ-040): later numbered binder documents are not omitted."""
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "01-base.md").write_text("^REQ-001\n", encoding="utf-8")
    (docs / "11-interchange.md").write_text("^ADR-001\n", encoding="utf-8")
    (docs / "12-more.md").write_text("^REQ-002\n", encoding="utf-8")
    feasibility = docs / "05-feasibility"
    feasibility.mkdir()
    (feasibility / "index.md").write_text("^EXP-01\n", encoding="utf-8")
    (feasibility / "historical.md").write_text("^REQ-001\n", encoding="utf-8")
    monkeypatch.setitem(globals(), "ROOT", tmp_path)
    assert defined() == {"REQ-001", "REQ-002", "ADR-001", "EXP-01"}


def cited_test_items() -> set[str]:
    docstrings = "\n".join(DOCSTRING.findall(text("tests", "test_*.py")))
    header = re.findall(
        r'\A"""(.*?)"""', text("tests/unit", "test_chronver.py"), re.DOTALL
    )
    return set(re.findall(rf"\b{ITEM}\b", "\n".join([docstrings, *header])))


def test_references_are_defined():
    """TST-29 (REQ-040): code, tests and tools cite existing items."""
    source = text("src", "*.py") + text("tools", "*.py")
    cited = set(re.findall(rf"\b{ITEM}\b", source))
    examples = {"REQ-000", "REQ-2", "REQ-10"}
    assert cited - examples <= defined()
    assert cited_test_items() <= defined()


# Preserve the original full-coverage assertions as mandatory release gates.
# The separate exact-gap regression prevents any other loss of coverage.
OUTSTANDING_REQUIREMENTS = {
    "REQ-051",
    "REQ-055",
    "REQ-056",
    "REQ-057",
    "REQ-058",
    "REQ-059",
    "REQ-060",
}
OUTSTANDING_SCENARIOS = {
    "TST-39",
    "TST-43",
    "TST-44",
    "TST-45",
    "TST-46",
    "TST-47",
    "TST-48",
}


def implemented_items() -> set[str]:
    infrastructure = (
        (ROOT / "pyproject.toml").read_text(encoding="utf-8")
        + text(".github", "*.yml")
        + text("tools", "*.py")
    )
    return set(re.findall(rf"\b{ITEM}\b", text("src", "*.py") + infrastructure))


def test_integration_gap_is_exact():
    requirements = {item for item in defined() if item.startswith("REQ")}
    scenarios = {item for item in defined() if item.startswith("TST")}
    assert scenarios - cited_test_items() == OUTSTANDING_SCENARIOS
    assert requirements - cited_test_items() == OUTSTANDING_REQUIREMENTS
    assert requirements - implemented_items() == OUTSTANDING_REQUIREMENTS


@pytest.mark.xfail(
    strict=True,
    reason="i18n and TIF runtime scenarios remain open",
)
def test_every_test_case_is_automated():
    """TST-29 (REQ-040)."""
    assert {item for item in defined() if item.startswith("TST")} <= cited_test_items()


@pytest.mark.xfail(
    strict=True,
    reason="i18n and TIF runtime requirements remain open; release runs with --runxfail",
)
def test_every_requirement_is_implemented_and_tested():
    """TST-29 (REQ-040)."""
    requirements = {item for item in defined() if item.startswith("REQ")}
    assert requirements <= cited_test_items()
    assert requirements <= implemented_items()
