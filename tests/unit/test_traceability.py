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
OUTSTANDING_REQUIREMENTS = set()
OUTSTANDING_SCENARIOS = set()
# Explicitly specified future work, not allocated to the approved release baseline.
# Once scheduled for a release, remove the corresponding entries and require coverage.
PLANNED_REQUIREMENTS = {"REQ-068"}
PLANNED_SCENARIOS = {"TST-54"}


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
    assert PLANNED_REQUIREMENTS <= requirements
    assert PLANNED_SCENARIOS <= scenarios
    assert scenarios - cited_test_items() == OUTSTANDING_SCENARIOS | PLANNED_SCENARIOS
    assert (
        requirements - cited_test_items()
        == OUTSTANDING_REQUIREMENTS | PLANNED_REQUIREMENTS
    )
    assert (
        requirements - implemented_items()
        == OUTSTANDING_REQUIREMENTS | PLANNED_REQUIREMENTS
    )


def test_every_test_case_is_automated():
    """TST-29 (REQ-040)."""
    scenarios = {item for item in defined() if item.startswith("TST")}
    assert scenarios - PLANNED_SCENARIOS <= cited_test_items()


def test_every_requirement_is_implemented_and_tested():
    """TST-29 (REQ-040)."""
    requirements = {item for item in defined() if item.startswith("REQ")}
    assert requirements - PLANNED_REQUIREMENTS <= cited_test_items()
    assert requirements - PLANNED_REQUIREMENTS <= implemented_items()
