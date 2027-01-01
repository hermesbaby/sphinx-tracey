"""Named families in every interface that accepts a family (TST-59)."""

from __future__ import annotations

import json
import subprocess

import pytest
from test_explorer import payload

BOOK = """\
# Book

^NEED-001 Need.

^STK:Author Author

^STK:Engineer Engineer

^STK-001 Numbered

^AUTHENTICATION Single

Depends on NEED-001. ^STK:Medical:Nurse
"""


@pytest.mark.parametrize("selector", ["STK:*", "STK-*"])
def test_views(site, selector):
    """TST-59 (REQ-026, REQ-074): filters, family column and next numbers."""
    site.index(BOOK)
    site.put("view.md", f"# View\n\n```{{tracey-list}}\n:family: {selector}\n```\n")
    site.put("next.md", "# Next\n\n```{tracey-next-id}\n```\n")
    site.put("table.md", "# Table\n\n```{tracey-index}\n:columns: id, family\n```\n")
    site.index(BOOK + "\n```{toctree}\nview\nnext\ntable\n```\n")
    result = site.build(strict=True)
    assert result.statuscode == 0, result.warnings
    view = result.body("view")
    assert "#STK:Author" in view and "#STK:Engineer" in view
    assert "STK-001" not in view and "Nurse" not in view
    numbers = result.body("next")
    assert "STK-002" in numbers and "STK:*" not in numbers
    table = result.body("table")
    assert table.count("STK:*") == 2
    assert table.count("STK:Medical:*") == 1


def test_explorer(site):
    """TST-59 (REQ-066, REQ-074): filter values are canonical selectors."""
    site.index(BOOK + "\n```{tracey-explorer}\n:family: STK-*, NEED\n```\n")
    result = site.build(strict=True)
    assert result.statuscode == 0, result.warnings
    families = {
        a["identity"]["id"]: a["family"] for a in payload(result.body())["presentation"]
    }
    assert families == {
        "NEED-001": "NEED",
        "STK:Author": "STK:*",
        "STK:Engineer": "STK:*",
        "STK-001": "STK",
        "AUTHENTICATION": "",
        "STK:Medical:Nurse": "STK:Medical:*",
    }
    assert "&quot;family&quot;:[&quot;STK:*&quot;,&quot;NEED&quot;]" in result.body()


def test_equivalent_selectors_of_the_explorer(site):
    """TST-59 (REQ-066, REQ-074): two spellings of one family are one filter value."""
    site.index(BOOK + "\n```{tracey-explorer}\n:family: STK:*, STK-*\n```\n")
    result = site.build(strict=True)
    assert result.statuscode == 0, result.warnings
    assert "&quot;family&quot;:[&quot;STK:*&quot;]" in result.body()


def test_model_export(site):
    """TST-59 (REQ-006, REQ-025): the segments of the family, in schema version 2."""
    site.index(BOOK)
    model = site.model(strict=True).model
    assert model["schema_version"] == 2
    families = {a["id"]: (a["family"], a["number"]) for a in model["items"]}
    assert families["STK:Author"] == (["STK"], None)
    assert families["STK-001"] == (["STK"], 1)
    assert families["STK:Medical:Nurse"] == (["STK", "Medical"], None)
    assert families["AUTHENTICATION"] == (["AUTHENTICATION"], None)


def test_vocabulary_pairs(site):
    """TST-59 (REQ-019, REQ-064, REQ-074): YAML and Python family pairs."""
    text = """\
        # Book

        ^NEED-001 Need.

        Has NEED-001. ^STK:Author

        Has NEED-001. ^STK-001
        """
    for setting in (
        '''tracey_vocabulary = {"inline": """
relationships:
  has: {forward: has, families: {source: STK:*, target: NEED}}
"""}''',
        'tracey_relationships = {"has": {"forward": ["has"], "families": [("STK:*", "NEED")]}}',
    ):
        site.conf(setting)
        result = site.model(text)
        assert ("STK:Author", "has", "NEED-001") in result.edges
        assert ("STK-001", "has", "NEED-001") not in result.edges
        assert result.codes == ["7:relationship_conflict"]


def test_command_line(site):
    """TST-59 (REQ-061, REQ-062, REQ-074): independent query by named family."""
    site.index(BOOK)
    model = site.model(strict=True).out / "index.tracey.json"
    for family, items in (
        ("STK:*", ["STK:Author", "STK:Engineer"]),
        ("STK:Medical:*", ["STK:Medical:Nurse"]),
        ("STK", ["STK-001"]),
    ):
        result = subprocess.run(
            ["sphinx-tracey", "query", model, "--source", family]
            + ["--target", "NEED", "--format", "json"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=True,
        )
        assert [s["id"] for s in json.loads(result.stdout)["source"]] == items
