"""Run the actual copyable authoring example from the user guide."""

import re
from pathlib import Path


def test_verification_and_review_example(site):
    """TST-14–TST-20 (REQ-014–REQ-019, REQ-026, REQ-027): documented workflow."""
    chapter_dir = (
        Path(__file__).parents[2] / "docs" / "02-user-documentation/01-user-guide"
    )
    guide = "\n".join(
        chapter.read_text(encoding="utf-8")
        for chapter in sorted(chapter_dir.glob("[0-9][0-9]-*.md"))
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
    chapter_dir = (
        Path(__file__).parents[2] / "docs" / "02-user-documentation/01-user-guide"
    )
    guide = "\n".join(
        chapter.read_text(encoding="utf-8")
        for chapter in sorted(chapter_dir.glob("[0-9][0-9]-*.md"))
    )
    section = guide.split("## Getting started", 1)[1].split(
        "## Purpose and workflow", 1
    )[0]
    conf = re.search(r"^~~~python\n(.*?)\n~~~", section, re.M | re.S)[1]
    # The reader creates the document and then adds the matrix at its end.
    steps = re.findall(r"^~~~markdown\n(.*?)\n~~~", section, re.M | re.S)
    assert len(steps) == 2
    site.put("conf.py", conf)
    site.index("\n\n".join(steps))
    model = site.model(strict=True)
    assert model.statuscode == 0, model.warnings
    assert model.ids == {"DEMO-REQ-001": "section", "DEMO-TC-001": "section"}
    assert model.edges == {("DEMO-TC-001", "verifies", "DEMO-REQ-001")}
    html = site.build(strict=True)
    assert html.statuscode == 0, html.warnings
    assert 'href="#DEMO-REQ-001"' in html.html()
    matrix = re.search(r"<table[^>]*tracey-matrix[^>]*>.*?</table>", html.html(), re.S)[
        0
    ]
    assert matrix.count("×") == 1


def test_product_overview_example(site):
    """TST-18, TST-20, TST-49 (REQ-020, REQ-027, REQ-062): run the overview."""
    from sphinx_tracey.cli import main

    overview = Path(__file__).parents[2] / "docs" / "01-overview/index.md"
    text = overview.read_text(encoding="utf-8")
    source = re.search(r"^~~~markdown\n(.*?)\n~~~", text, re.M | re.S)[1]
    documented = re.search(r"^~~~text\n(.*?)\n~~~", text, re.M | re.S)[1]
    result = site.model(source, strict=True)
    assert result.statuscode == 0, result.warnings
    assert result.ids == {
        "HAZ-001": "paragraph",
        "ALM-001": "section",
        "CHK-001": "section",
    }
    assert result.edges == {
        ("ALM-001", "mitigates", "HAZ-001"),
        ("CHK-001", "verifies", "ALM-001"),
    }
    # The hazard is covered by the test in two steps, without a direct edge.
    check = ["check", str(result.out / "index.tracey.json"), "--source", "HAZ"]
    check += ["--target", "CHK", "--direction", "backward", "--min-coverage", "100"]
    assert main([*check, "--max-depth", "2"]) == 0
    assert main([*check, "--max-depth", "1"]) == 1
    # The documented typing error produces exactly the two documented warnings.
    site.conf('tracey_constraints = [{"family": "ALM", "type": "verifies"}]')
    broken = site.model(source.replace("Verifies ALM-001.", "Verifies ALM-01."))
    actual = re.findall(
        r"index\.md:(\d+):\d+: (WARNING: .*?) \[tracey\.", broken.warnings
    )
    expected = re.findall(r"^index\.md:(\d+): (WARNING: .*)$", documented, re.M)
    assert len(expected) == 2 and sorted(actual) == sorted(expected)


def test_later_traceability_example(site):
    """TST-14–TST-16 (REQ-014–REQ-019): add traceability to finished text."""
    chapter_dir = (
        Path(__file__).parents[2] / "docs" / "02-user-documentation/01-user-guide"
    )
    guide = "\n".join(
        chapter.read_text(encoding="utf-8")
        for chapter in sorted(chapter_dir.glob("[0-9][0-9]-*.md"))
    )
    section = guide.split("### Traceable from the start or later", 1)[1].split(
        "### Trust boundaries", 1
    )[0]
    before, after = re.findall(r"^~~~markdown\n(.*?)\n~~~$", section, re.M | re.S)
    plain = site.model(before, strict=True)
    assert plain.statuscode == 0, plain.warnings
    assert plain.ids == {}
    assert plain.edges == set()
    traced = site.model(after, strict=True)
    assert traced.statuscode == 0, traced.warnings
    assert traced.ids == {"ALM-001": "section", "CHK-001": "section"}
    assert traced.edges == {("CHK-001", "verifies", "ALM-001")}
    # The documented promise: only identifiers and one sentence are added.
    stripped = after.replace("Verifies ALM-001.\n\n", "")
    assert re.sub(r" \^[A-Z]+-\d+", "", stripped) == before


def test_engineering_workflow_example(site):
    """TST-14–TST-16 (REQ-014–REQ-019): exercise the example engineering claims."""
    chapter_dir = (
        Path(__file__).parents[2] / "docs" / "02-user-documentation/01-user-guide"
    )
    guide = "\n".join(
        chapter.read_text(encoding="utf-8")
        for chapter in sorted(chapter_dir.glob("[0-9][0-9]-*.md"))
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


def test_stakeholder_approval_example(site):
    """TST-14–TST-16 (REQ-014–REQ-019, REQ-027): documented approval outcomes."""
    chapter_path = (
        Path(__file__).parents[2]
        / "docs"
        / "02-user-documentation/03-engineering-practices/01-ideas-and-impulses.md"
    )
    chapter = chapter_path.read_text(encoding="utf-8")
    conf = re.search(r"^~~~python\n(.*?)\n~~~", chapter, re.M | re.S)[1]
    source = re.search(r"^~~~markdown\n(.*?)\n~~~", chapter, re.M | re.S)[1]
    site.put("conf.py", conf)
    model = site.model(source, strict=True)
    assert model.statuscode == 0, model.warnings
    approved = {("APR-001", "approves", "STR-001"), ("APR-001", "given-by", "STK-001")}
    assert model.edges == approved
    # Documented limit: a changed requirement text does not invalidate the approval.
    changed = site.model(source.replace("the corridor", "the building"), strict=True)
    assert changed.statuscode == 0, changed.warnings
    assert changed.edges == approved
    missing = site.model(source.replace("Approves STR-001.", "Pending."), strict=True)
    assert missing.statuscode != 0
    assert "STR-001 has 0 incoming 'approves' relationships" in missing.warnings
    direct = site.model(
        source.replace("in the corridor.", "in the corridor.\n\nApproved by STK-001."),
        strict=True,
    )
    assert direct.statuscode != 0
    assert "STK-001 approves STR-001 violates the configured families" in (
        direct.warnings
    )


def test_reference_covers_vocabulary_and_diagnostics():
    """TST-15, TST-16, TST-18 (REQ-019, REQ-021): keep public reference exhaustive."""
    from sphinx_tracey.diagnostics import SEVERITY
    from sphinx_tracey.relationship_vocabulary import CONJUNCTIONS, LANGUAGE_PACKS

    chapter_dir = (
        Path(__file__).parents[2] / "docs" / "02-user-documentation/04-reference"
    )
    reference = "\n".join(
        chapter.read_text(encoding="utf-8")
        for chapter in sorted(chapter_dir.glob("[0-9][0-9]-*.md"))
    )
    for language, types in LANGUAGE_PACKS.items():
        section = reference.split(f"({language})\n", 1)[1].split("\n### ", 1)[0]
        for key, (forward, inverse) in types.items():
            row = re.search(rf"^\| `{key}`\s*\|([^\n]+)$", section, re.M)[1]
            cells = [part.strip() for part in row.split("|")]
            assert set(cells[0].split(", ")) == set(forward)
            assert (set(cells[1].split(", ")) if inverse else set()) == set(inverse)
    vocabulary = reference.split("## Built-in relationship vocabulary", 1)[1].split(
        "## Identifier allocation examples", 1
    )[0]
    conjunctions = set()
    for line in vocabulary.splitlines():
        if line.startswith("Additive conjunctions:"):
            conjunctions.update(re.findall(r"`([^`]+)`", line))
    assert conjunctions == set(CONJUNCTIONS)
    diagnostics = reference.split("## Diagnostics and troubleshooting", 1)[1]
    for code, severity in SEVERITY.items():
        assert re.search(
            rf"^\| `{code}`\s*\| {severity.title()}\s*\|", diagnostics, re.M
        )


def test_distributed_tutorial(make_site, git, tmp_path):
    """TST-22, TST-23, TST-25 (REQ-029–REQ-035): build the documented two-project example."""
    chapter_dir = (
        Path(__file__).parents[2] / "docs" / "02-user-documentation/01-user-guide"
    )
    guide = "\n".join(
        chapter.read_text(encoding="utf-8")
        for chapter in sorted(chapter_dir.glob("[0-9][0-9]-*.md"))
    )
    section = guide.split("## Distributed traceability", 1)[1].split(
        "### Synchronization and publication", 1
    )[0]
    conf = re.search(r"^~~~python\n(.*?)\n~~~", section, re.M | re.S)[1]
    system, software = re.findall(r"^~~~markdown\n(.*?)\n~~~", section, re.M | re.S)
    inventory = tmp_path / "inventory.git"
    git(tmp_path, "init", "--bare", "-b", "main", str(inventory))
    conf = conf.replace('"/absolute/path/to/inventory.git"', repr(str(inventory)))

    def project(name, source, config):
        site = make_site(name)
        origin = site.base / "origin.git"
        git(site.base, "init", "--bare", "-b", "main", str(origin))
        git(site.src, "init", "-b", "main")
        git(site.src, "remote", "add", "origin", str(origin))
        site.put("conf.py", config)
        site.index(source)
        git(site.src, "add", ".")
        git(site.src, "commit", "-m", "Documented example")
        git(site.src, "push", "origin", "main")
        git(site.src, "remote", "set-head", "origin", "main")
        git(
            site.src,
            "remote",
            "set-url",
            "origin",
            f"https://example.invalid/{name}.git",
        )
        result = site.build(strict=True)
        assert result.statuscode == 0, result.warnings
        assert "published 1 items" in result.status
        return site, result

    project("system", system, conf)
    site, result = project(
        "software",
        software,
        conf.replace('"System"', '"Software"').replace("/system/", "/software/"),
    )
    assert 'href="https://docs.example.org/system/index.html#SYS-001"' in result.html()
    model = site.model(strict=True)
    assert model.edges == {("SW-001", "satisfies", "SYS-001")}


def test_reference_extra_scopes(site):
    """TST-06, TST-32 (REQ-003, REQ-044): verify additional reference catalog examples."""
    chapter_dir = (
        Path(__file__).parents[2] / "docs" / "02-user-documentation/04-reference"
    )
    ref = "\n".join(
        chapter.read_text(encoding="utf-8")
        for chapter in sorted(chapter_dir.glob("[0-9][0-9]-*.md"))
    )
    site.conf('extensions += ["sphinx_design"]')
    site.put(
        "targets.md",
        "---\norphan: true\n---\n\n# Targets\n\n^REF-102 Target.\n\n^REF-103 Target.",
    )
    section = ref.split("### Grid item and grid-item card", 1)[1].split(
        "### Other native", 1
    )[0]
    first, second = re.findall(r"^~~~markdown\n(.*?)\n~~~", section, re.M | re.S)
    result = site.model("# Example\n\n" + first, strict=True)
    assert result.statuscode == 0, result.warnings
    assert result.ids["GRID-001"] == "grid"
    assert result.ids["CARD-001"] == "card"
    assert result.parents["CARD-001"] == "GRID-001"
    result = site.model("# Example\n\n" + second, strict=True)
    assert result.statuscode == 0, result.warnings
    assert result.ids["ITEM-001"] == "grid-item"
    section = ref.split("### Other native containers and admonitions", 1)[1].split(
        "### External CSV", 1
    )[0]
    source, variants = re.findall(r"^~~~markdown\n(.*?)\n~~~", section, re.M | re.S)
    result = site.model("# Example\n\n" + source, strict=True)
    assert result.statuscode == 0, result.warnings
    assert result.ids["SC-001"] == "admonition"
    assert result.ids["SC-002"] == result.ids["SC-003"] == "paragraph"
    result = site.model("# Example\n\n" + variants, strict=True)
    assert result.statuscode == 0, result.warnings
    expected = [
        "paragraph",
        "admonition",
        "paragraph",
        "blockquote",
        "blockquote",
        "blockquote",
        "paragraph",
        "paragraph",
        "paragraph",
    ]
    assert [result.ids[f"VAR-{i:03d}"] for i in range(1, 10)] == expected


def test_reference_allocation_example(site, capsys):
    """TST-11, TST-12 (REQ-008–REQ-013): run the documented multi-file allocation."""
    from sphinx_tracey.cli import main

    chapter_dir = (
        Path(__file__).parents[2] / "docs" / "02-user-documentation/04-reference"
    )
    ref = "\n".join(
        chapter.read_text(encoding="utf-8")
        for chapter in sorted(chapter_dir.glob("[0-9][0-9]-*.md"))
    )
    section = ref.split("## Identifier allocation examples", 1)[1].split(
        "## Generated views", 1
    )[0]
    a, b = re.findall(r"^~~~markdown\n(.*?)\n~~~", section, re.M | re.S)
    site.index("# Example\n\n```{toctree}\na\nb\n```\n")
    site.put("a.md", a)
    site.put("b.md", b)
    arguments = ["allocate", str(site.src)]
    before = site.snapshot()
    assert main([*arguments, "--dry-run"]) == 0
    assert site.snapshot() == before
    output = capsys.readouterr().out
    assert "REQ-000 -> REQ-008" in output and "REQ:0000 -> REQ:0009" in output
    assert main(arguments) == 0
    assert site.read("a.md") == a.replace("^REQ-000", "^REQ-008").encode()
    assert site.read("b.md") == b.replace("^REQ:0000", "^REQ:0009").encode()
    after = site.snapshot()
    assert main(arguments) == 0 and site.snapshot() == after


def test_reference_generated_example(site):
    """TST-38 (REQ-050): run the documented read-only datatemplate example."""
    chapter_dir = (
        Path(__file__).parents[2] / "docs" / "02-user-documentation/04-reference"
    )
    ref = "\n".join(
        chapter.read_text(encoding="utf-8")
        for chapter in sorted(chapter_dir.glob("[0-9][0-9]-*.md"))
    )
    section = ref.split("### Template-generated and unknown directive content", 1)[
        1
    ].split("### Invalid placements", 1)[0]
    data = re.search(r"^~~~json\n(.*?)\n~~~", section, re.M | re.S)[1]
    source = re.search(r"^~~~markdown\n(.*?)\n~~~", section, re.M | re.S)[1]
    site.conf('extensions += ["sphinxcontrib.datatemplates"]')
    site.put("data.json", data)
    model = site.model(source, strict=True)
    assert model.statuscode == 0, model.warnings
    assert model.ids == {"REQ-001": "paragraph", "TC-001": "paragraph"}
    assert model.edges == {("TC-001", "verifies", "REQ-001")}
    assert [o["target"] for o in model.model["occurrences"]] == ["REQ-001"]


def test_footnote_example(site):
    """TST-07 (REQ-023): run the documented footnotes beside definitions."""
    chapter_dir = (
        Path(__file__).parents[2] / "docs" / "02-user-documentation/01-user-guide"
    )
    guide = "\n".join(
        chapter.read_text(encoding="utf-8")
        for chapter in sorted(chapter_dir.glob("[0-9][0-9]-*.md"))
    )
    section = guide.split("### Footnotes", 1)[1].split("\n## ", 1)[0]
    source = re.search(r"^~~~markdown\n(.*?)\n~~~", section, re.M | re.S)[1]
    result = site.model("# Example\n\n" + source, strict=True)
    assert result.statuscode == 0, result.warnings
    assert result.ids == {"REQ-001": "paragraph", "REQ-002": "paragraph"}
    assert result.model["occurrences"] == []
    body = site.build(strict=True).body()
    assert body.count('role="doc-noteref"') == body.count('role="doc-footnote"') == 2
