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
    files = [*sorted((ROOT / "docs").glob("0*.md")), ROOT / "docs/05-feasibility/index.md"]
    content = "\n".join(path.read_text(encoding="utf-8") for path in files)
    content = re.sub(r"^(~~~|```).*?^\1", "", content, flags=re.DOTALL | re.MULTILINE)
    content = re.sub(r"`[^`\n]*`", "", content)
    items = re.findall(rf"\^({ITEM})\b", content)
    assert len(items) == len(set(items)), "an item is defined more than once"
    return set(items)


def tested() -> set[str]:
    docstrings = "\n".join(DOCSTRING.findall(text("tests", "test_*.py")))
    header = re.findall(r'\A"""(.*?)"""', text("tests/unit", "test_chronver.py"), re.DOTALL)
    return set(re.findall(rf"\b{ITEM}\b", "\n".join([docstrings, *header])))


def test_references_are_defined():
    """TST-29 (REQ-040): code, tests and tools cite existing items."""
    source = text("src", "*.py") + text("tools", "*.py")
    cited = set(re.findall(rf"\b{ITEM}\b", source))
    examples = {"REQ-000", "REQ-2", "REQ-10"}
    assert cited - examples <= defined()
    assert tested() <= defined()


def test_every_test_case_is_automated():
    """TST-29 (REQ-040)."""
    assert {item for item in defined() if item.startswith("TST")} <= tested()


def test_every_requirement_is_implemented_and_tested():
    """TST-29 (REQ-040)."""
    requirements = {item for item in defined() if item.startswith("REQ")}
    assert requirements <= tested()
    infrastructure = text(".", "pyproject.toml") + text(".github", "*.yml") + text("tools", "*.py")
    assert requirements <= set(
        re.findall(rf"\b{ITEM}\b", text("src", "*.py") + infrastructure))
