"""Shared analysis report acceptance (TST-50)."""

from pathlib import Path

import pytest

from sphinx_tracey.analysis import Analysis, Query, Selection
from sphinx_tracey.tif import load

GRAPH = """# Graph

^SYS-001 System requirement.

^SYS-002 Uncovered requirement.

^SW-001 Satisfies SYS-001.

^TC-001 Verifies SW-001.
"""

REPORT = """
```{tracey-report}
:source: SYS
:target: TC
:relationship: satisfies, verifies
:direction: backward
:max-depth: 2
:min-coverage: 50
```
"""


def test_analysis_report_and_independent_query(site):
    """TST-50 (REQ-063): live shared report and matching independent query."""
    site.index(GRAPH)
    original = site.model(strict=True)
    site.index(GRAPH + REPORT)
    result = site.build(strict=True)
    assert result.statuscode == 0, result.warnings
    assert "Coverage: 1/2 (50.00%)" in result.body()
    assert 'href="#SYS-002"' in result.body()
    assert 'href="#TC-001"' in result.body()
    current = site.model(strict=True)
    assert current.edges == original.edges

    def authored(result):
        return [
            {
                **o,
                "sourceRange": {
                    k: v for k, v in o["sourceRange"].items() if k != "sha256"
                },
            }
            for o in result.model["occurrences"]
        ]

    assert authored(current) == authored(original)
    query = Query(
        Selection(families=("SYS",)),
        Selection(families=("TC",)),
        ("satisfies", "verifies"),
        "backward",
        2,
    )
    output = Analysis(load(current.out / "index.tracey.json")).query(query)
    assert (output["numerator"], output["denominator"]) == (1, 2)


def test_analysis_report_failed_gate(site):
    """TST-50 (REQ-063): false and indeterminate thresholds emit native warnings."""
    site.index(GRAPH + REPORT.replace("50", "100"))
    result = site.build(strict=True)
    assert result.statuscode != 0 and "tracey.report_coverage" in result.warnings
    site.index(GRAPH + REPORT.replace(":target: TC", ":target: MISSING"))
    result = site.build(strict=True)
    assert result.statuscode != 0 and "unknown" in result.warnings


def test_readable_unrecognized_phrase_fails_typed_coverage(site):
    """TST-50 (REQ-016, REQ-027, REQ-062, REQ-063): silent semantic omission."""
    chapter_dir = (
        Path(__file__).parents[2] / "docs" / "02-user-documentation/01-user-guide"
    )
    guide = "\n".join(
        chapter.read_text(encoding="utf-8")
        for chapter in sorted(chapter_dir.glob("[0-9][0-9]-*.md"))
    )
    section = guide.split("### AI-assisted authoring and independent checks", 1)[
        1
    ].split("## Definitions and references", 1)[0]
    clauses = section.split("~~~markdown\n", 1)[1].split("\n~~~", 1)[0].split("\n\n")
    recognized, unrecognized = clauses
    source = "# Demonstration\n\n^DEMO-REQ-001 Alarm requirement.\n\n"
    report = """
```{tracey-report}
:source: DEMO-REQ
:target: DEMO-TC
:relationship: verifies
:direction: backward
:min-coverage: 100
```
"""
    site.index(source + "^DEMO-TC-001 " + recognized + "\n" + report)
    positive = site.model(strict=True)
    assert positive.statuscode == 0, positive.warnings
    assert ("DEMO-TC-001", "verifies", "DEMO-REQ-001") in positive.edges

    plain = source + "^DEMO-TC-001 " + unrecognized + "\n"
    site.index(plain)
    ordinary = site.model(strict=True)
    assert ordinary.statuscode == 0, ordinary.warnings
    assert ("DEMO-TC-001", "references", "DEMO-REQ-001") in ordinary.edges
    assert ("DEMO-TC-001", "verifies", "DEMO-REQ-001") not in ordinary.edges

    site.index(plain + report)
    negative = site.model(strict=True)
    assert negative.statuscode != 0
    assert "tracey.report_coverage" in negative.warnings
    assert "0/1" in negative.warnings


@pytest.mark.pdf
def test_analysis_report_pdf(site, require_pdf):
    """TST-50: inspect actual compiled PDF labels and links for multi-hop report."""
    import re

    from pypdf import PdfReader
    from test_rendering import compile_pdf

    site.index(GRAPH + REPORT)
    result = site.build("latex", strict=True)
    assert result.statuscode == 0, result.warnings
    tex = next(result.out.glob("*.tex"))
    reader = PdfReader(compile_pdf(result.out, tex.stem))
    aux = tex.with_suffix(".aux").read_text(encoding="utf-8")
    labels = dict(
        re.findall(
            r"\\newlabel\{(\w+:[^}]*)\}\{\{.*?\}\{\d+\}\{.*?\}\{([^{}]+)\}\{\}\}", aux
        )
    )
    links = {
        a.get_object()["/A"].get("/D")
        for page in reader.pages
        for a in page.get("/Annots") or []
        if "/A" in a.get_object()
    }
    assert {
        labels[f"index:{id_}"] for id_ in ("SYS-001", "SYS-002", "SW-001", "TC-001")
    } <= links


def test_report_incremental_and_empty_sources(site):
    """TST-50 (REQ-063): remote-to-page graph changes rerender report."""
    report = REPORT.replace(":min-coverage: 50\n", "")
    site.index("# Report\n\n```{toctree}\ngraph\n```\n" + report)
    site.put("graph.md", GRAPH)
    initial = site.build(strict=True)
    assert initial.statuscode == 0 and "Coverage: 1/2" in initial.body()
    site.put("graph.md", GRAPH.replace("Verifies SW-001.", "No verification."))
    updated = site.build(strict=True)
    assert updated.statuscode == 0 and "Coverage: 0/2" in updated.body()
    site.equals_clean(updated, strict=True)
    site.index(
        "# Report\n\n```{toctree}\ngraph\n```\n"
        + report.replace(":source: SYS", ":source: ABSENT")
    )
    empty = site.build(strict=True)
    assert empty.statuscode == 0 and "Coverage: no source items" in empty.body()


def test_report_upgrade_discards_older_domain_cache(site, monkeypatch):
    """TST-50 (REQ-063): upgrade an old cache rather than reading new slots."""
    import pickle

    from sphinx_tracey.domain import TraceyDomain

    site.index(GRAPH)
    with monkeypatch.context() as old:
        old.setattr(TraceyDomain, "data_version", 10)
        assert site.build(strict=True).statuscode == 0
        path = site.base / "cache" / "html" / "environment.pickle"
        env = pickle.loads(path.read_bytes())
        for data in env.domaindata["tracey"]["documents"].values():
            del data.report_checks
        path.write_bytes(pickle.dumps(env))

    # Unchanged sources: the old cache must not expose missing fields at update.
    result = site.build(strict=True)
    assert result.statuscode == 0, result.warnings
