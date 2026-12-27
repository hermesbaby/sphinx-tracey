"""Run the actual copyable authoring example from the user guide."""

import re
from pathlib import Path


def test_verification_and_review_example(site):
    """TST-14–TST-20 (REQ-014–REQ-019, REQ-026, REQ-027): documented workflow."""
    guide = (Path(__file__).parents[2] / "docs" / "01-user-guide.md").read_text(
        encoding="utf-8"
    )
    section = guide.split("### A complete verification and review example", 1)[1].split(
        "### Using generated relationship views", 1
    )[0]
    conf = re.search(r"^~~~python\n(.*?)\n~~~", section, re.M | re.S)[1]
    source = "\n\n".join(re.findall(r"^~~~markdown\n(.*?)\n~~~$", section, re.M | re.S))
    site.put("conf.py", conf)
    site.index(source)
    model = site.model(strict=True)
    assert model.statuscode == 0, model.warnings
    expected = {
        ("REQ-001", "references", "AUDIT-001"),
        ("AUDIT-001", "reviews", "REQ-001"),
        ("TC-001", "verifies", "REQ-001"),
        ("TC-001", "verifies", "REQ-002"),
        ("TC-002", "verifies", "REQ-002"),
    }
    assert model.edges == expected
    assert model.parents["REQ-001"] == model.parents["REQ-002"] == "DOC-001"
    evidence = next(
        e["evidence"]
        for e in model.model["relationships"]
        if e["source"] == "TC-001" and e["target"] == "REQ-001"
    )
    assert [e["direction"] for e in evidence] == ["forward", "inverse"]
    html = site.build(strict=True)
    assert html.statuscode == 0, html.warnings
    # The guide uses the default theme; inspect only the actual generated views.
    raw = html.html()
    matrix = re.search(r"<table[^>]*tracey-matrix[^>]*>.*?</table>", raw, re.S)[0]
    index = re.search(r"<table[^>]*tracey-index[^>]*>.*?</table>", raw, re.S)[0]
    assert matrix.count("×") == 3
    assert "TC-001" in index and "TC-002" in index and "AUDIT-001" not in index
    # A generic mention and duplicate declaration cannot satisfy missing type coverage.
    site.index(
        source.replace(
            "Verifies REQ-001 and REQ-002.",
            "Verifies REQ-001. The setup mentions REQ-002.",
        ).replace("Stop test   | REQ-002", "Stop test   | REQ-001")
    )
    negative = site.model(strict=True)
    assert negative.statuscode != 0
    assert "REQ-002 has 0 incoming 'verifies' relationships" in negative.warnings
    assert ("TC-001", "references", "REQ-002") in negative.edges


def test_getting_started_tutorial(site):
    """TST-19, TST-20 (REQ-024, REQ-026): run the documented first project."""
    guide = (Path(__file__).parents[2] / "docs" / "01-user-guide.md").read_text(
        encoding="utf-8"
    )
    section = guide.split("## Getting started", 1)[1].split(
        "## Purpose and workflow", 1
    )[0]
    conf = re.search(r"^~~~python\n(.*?)\n~~~", section, re.M | re.S)[1]
    source = re.search(r"^~~~markdown\n(.*?)\n~~~", section, re.M | re.S)[1]
    site.put("conf.py", conf)
    site.index(source)
    model = site.model(strict=True)
    assert model.statuscode == 0, model.warnings
    assert model.ids == {"REQ-001": "section", "TC-001": "section"}
    assert model.edges == {("TC-001", "verifies", "REQ-001")}
    html = site.build(strict=True)
    assert html.statuscode == 0, html.warnings
    assert 'href="#REQ-001"' in html.html()
    matrix = re.search(r"<table[^>]*tracey-matrix[^>]*>.*?</table>", html.html(), re.S)[
        0
    ]
    assert matrix.count("×") == 1


def test_engineering_workflow_example(site):
    """TST-14–TST-16 (REQ-014–REQ-019): exercise the example engineering claims."""
    guide = (Path(__file__).parents[2] / "docs" / "01-user-guide.md").read_text(
        encoding="utf-8"
    )
    section = guide.split("## Engineering workflows", 1)[1].split(
        "### A complete verification and review example", 1
    )[0]
    source = re.search(r"^~~~markdown\n(.*?)\n~~~", section, re.M | re.S)[1]
    model = site.model(source, strict=True)
    assert model.statuscode == 0, model.warnings
    assert model.edges == {
        ("SYS-001", "satisfies", "NEED-001"),
        ("SW-001", "derives-from", "SYS-001"),
        ("DES-001", "satisfies", "SW-001"),
        ("IMPL-001", "implements", "DES-001"),
        ("TEST-001", "verifies", "SW-001"),
        ("CTRL-001", "mitigates", "RISK-001"),
        ("CHG-001", "fixes", "BUG-001"),
    }
