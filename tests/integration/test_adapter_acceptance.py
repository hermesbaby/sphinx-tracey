"""Additional executable cases for the expanded native-source scenarios."""

from __future__ import annotations

import html

import pytest


@pytest.mark.parametrize("fence", ["```", ":::"])
def test_table_directive_parity(site, fence):
    """TST-32 (REQ-043, REQ-044): table directive caption, rows and typed columns."""
    site.index(f"""
        # Title

        ^REQ-001 Requirement.

        {fence}{{table}} ^TAB-001 Caption

        | ID           | Verifies |
        |--------------|----------|
        | ^TC-001 Task | REQ-001  |
        {fence}
        """)
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    assert result.ids == {"REQ-001": "paragraph", "TAB-001": "table", "TC-001": "row"}
    assert result.edges == {("TC-001", "verifies", "REQ-001")}
    assert result.parents["TC-001"] == "TAB-001"
    rendered = site.build("html", strict=True)
    assert rendered.statuscode == 0, rendered.warnings
    assert 'id="TAB-001"' in rendered.body()
    assert 'href="#REQ-001"' in rendered.body()


def test_glossary_alternatives_and_hlist(site):
    """All alternatives share a glossary entry; horizontal lists keep item scope."""
    site.index("""
        # Title

        ^REQ-001 Requirement.

        ```{glossary}
        ^GLO-001 Primary
        Alternative REQ-001
            Definition mentioning REQ-001.
        ```

        ```{hlist}
        :columns: 2

        - ^LI-001 First, mentions REQ-001.
        - Second item.
        ```
        """)
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    assert result.ids["GLO-001"] == "definition"
    assert result.ids["LI-001"] == "list-item"
    assert result.owners.count(("REQ-001", "GLO-001")) == 2
    assert ("REQ-001", "LI-001") in result.owners


def test_native_design_grid_and_tabs(site):
    """A card in a grid and a tab have independent identified ancestors."""
    site.conf('extensions += ["sphinx_design"]')
    site.index("""
        # Title

        ^REQ-001 Requirement.

        :::::{grid} 2
        ::::{grid-item-card} ^CARD-001 Card
        Description REQ-001.
        ::::

        ::::{grid-item}
        Description.
        ::::

        :::::

        ^GRID-001

        :::::{tab-set}
        ::::{tab-item} ^TAB-001 Tab
        Description REQ-001.
        ::::
        :::::

        ^SET-001
        """)
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    assert result.ids["GRID-001"] == "grid"
    assert result.parents["CARD-001"] == "GRID-001"
    assert result.ids["CARD-001"] == "card"
    assert result.ids["TAB-001"] == "tab-item"
    assert result.ids["SET-001"] == "tab-set"
    assert result.parents["TAB-001"] == "SET-001"
    assert ("REQ-001", "CARD-001") in result.owners
    assert ("REQ-001", "TAB-001") in result.owners


def test_rst_grid_and_include_allocation(site):
    """TST-33 (REQ-043): rST table and include anchors edit their actual bytes."""
    from sphinx_tracey.cli import main

    site.put("part.inc", "^REQ-000 Included.\r\n")
    site.index("""
        # Title

        ```{eval-rst}
        .. include:: part.inc

        +------------------+----------------+
        | ID               | Description    |
        +==================+================+
        | ^TC-000          | First          |
        +------------------+----------------+

        * ^REQ-000 List item.
        ```
        """)
    before = site.snapshot()
    assert main(["allocate", str(site.src), "--dry-run"]) == 0
    assert site.snapshot() == before
    assert main(["allocate", str(site.src)]) == 0
    assert b"^REQ-001 List item." in site.read()
    assert b"^TC-001" in site.read()
    assert site.read("part.inc") == b"^REQ-002 Included.\r\n"


@pytest.mark.parametrize("extension", [".drawio", ".svg", ".drawio.svg"])
def test_multipage_graphical_text(site, extension):
    """Logical Draw.io labels and formatted markup are observed exactly once."""
    model = (
        '<mxfile><diagram id="p1"><mxGraphModel><root>'
        '<mxCell id="a" value="REQ-001 REQ-001" />'
        '<object id="b" label="&lt;b&gt;REQ-002&lt;/b&gt;"><mxCell value="REQ-098" /></object>'
        '</root></mxGraphModel></diagram><diagram id="p2"><mxGraphModel><root>'
        '<mxCell id="c" value="REQ-002" />'
        "</root></mxGraphModel></diagram></mxfile>"
    )
    data = (
        model
        if extension == ".drawio"
        else f'<svg xmlns="http://www.w3.org/2000/svg" content="{html.escape(model, quote=True)}"><text>REQ-099</text></svg>'
    )
    site.put("model" + extension, data)
    site.index(f"""
        # Title

        ^REQ-001 First.

        ^REQ-002 Second.

        ```{{figure}} model{extension}
        ^FIG-001 Model.
        ```
        """)
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    occurrences = result.model["occurrences"]
    assert len(occurrences) == 4
    assert {o["resource"]["locator"] for o in occurrences} == {
        "drawio/p1/a",
        "drawio/p1/b",
        "drawio/p2/c",
    }
    assert result.edges == {
        ("FIG-001", "references", "REQ-001"),
        ("FIG-001", "references", "REQ-002"),
    }


def test_svg_foreign_object_and_placement_removal(site):
    """Prefer formatted switch text; removing the placement removes its evidence."""
    site.put(
        "asset.svg",
        """<svg xmlns="http://www.w3.org/2000/svg" xmlns:xhtml="http://www.w3.org/1999/xhtml">
    <metadata>REQ-098</metadata><path id="REQ-099" d="M 0 0"/>
    <switch><foreignObject id="f"><xhtml:div>REQ-<xhtml:b>001</xhtml:b></xhtml:div></foreignObject><text>REQ-001</text></switch>
    <text visibility="hidden">REQ-099</text></svg>""",
    )
    site.index("""
        # Title

        ^REQ-001 Requirement.

        ## Section ^SEC-001

        ![](asset.svg)
        """)
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    assert result.owners == [("REQ-001", "SEC-001")]
    site.index("# Title\n\n^REQ-001 Requirement.\n")
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    assert not result.model["occurrences"]
    site.equals_clean(result, "tracey", strict=True)


@pytest.mark.parametrize("bad", ["cycle", "missing", "malformed"])
def test_graphical_failures(site, bad):
    """Invalid included or editable graphics diagnose instead of inventing edges."""
    site.conf('extensions += ["sphinxcontrib.plantuml"]')
    if bad == "malformed":
        site.put(
            "asset.svg",
            '<svg xmlns="http://www.w3.org/2000/svg" content="bad"><text>REQ-001</text></svg>',
        )
        source = "```{figure} asset.svg\n^FIG-001 Caption.\n```"
    else:
        site.put(
            "asset.puml",
            "!include " + ("asset.puml" if bad == "cycle" else "absent.puml"),
        )
        source = "```{uml} asset.puml\n:caption: ^FIG-001 Caption.\n```"
    site.index("# Title\n\n^REQ-001 Requirement.\n\n" + source + "\n")
    result = site.build("tracey", strict=True)
    assert result.statuscode != 0
    assert "unsupported_context" in result.warnings
    assert not result.model["occurrences"]


def test_generated_heading_table_and_hidden_data(site):
    """Only rendered generated structural content enters normal scope semantics."""
    site.conf('extensions += ["sphinxcontrib.datatemplates"]')
    site.put("data.json", '{"target":"REQ-001","hidden":"REQ-099"}')
    site.index("""
        # Title

        ^REQ-001 Requirement.

        ```{datatemplate:json} data.json

        ## Generated ^SEC-001

        | ID           | Verifies          |
        |--------------|-------------------|
        | ^TC-001 Task | {{ data.target }} |

        {% if false %}{{ data.hidden }}{% endif %}
        ```
        """)
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    assert result.ids["TC-001"] == "row"
    assert result.ids["SEC-001"] == "section"
    assert result.parents["TC-001"] == "SEC-001"
    assert result.edges == {("TC-001", "verifies", "REQ-001")}
    assert all(o["location"]["column"] is None for o in result.model["occurrences"])


def test_generated_rst(site):
    """Datatemplates invoked from eval-rst observes native generated semantics."""
    site.conf('extensions += ["sphinxcontrib.datatemplates"]')
    site.put("data.json", '{"target":"REQ-001"}')
    site.index("""
        # Title

        ^REQ-001 Requirement.

        ```{eval-rst}
        .. datatemplate:json:: data.json

           ^TC-001 Generated.
           Verifies {{ data.target }}.
        ```
        """)
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    assert result.ids["TC-001"] == "paragraph"
    assert ("TC-001", "verifies", "REQ-001") in result.edges
    occurrence = result.model["occurrences"][0]
    assert occurrence["location"] == {"path": "index.md", "line": 7, "column": None}
    assert occurrence["generated"]["data"] == "data.json"
    assert occurrence["generated"]["directive"] == "datatemplate:json"
    assert occurrence["generated"]["invocation"]["path"] == "index.md"

    from sphinx_tracey.cli import main

    site.put("data.json", '{"target":"REQ-001","pending":"^TC-000"}')
    site.index(site.read().decode().replace("^TC-001", "{{ data.pending }}"))
    before = site.snapshot()
    assert main(["allocate", str(site.src)]) != 0
    assert site.snapshot() == before


@pytest.mark.parametrize(
    ("kind", "code", "count"),
    [
        (
            "plantuml",
            'component "REQ-001" as REQ-099\nREQ-099 --> Other : REQ-001\nnote right of REQ-099\nREQ-001\nend note\n\' REQ-099',
            3,
        ),
        (
            "mermaid",
            "flowchart LR\nREQ-099(REQ-001) -->|REQ-001| B{REQ-001}\n%% REQ-099",
            3,
        ),
        (
            "mermaid",
            "sequenceDiagram\nparticipant A as REQ-001\nA->>B: REQ-001\nNote over A,B: REQ-001",
            3,
        ),
        (
            "plantuml",
            'title REQ-001\n[REQ-001] as A\nA->B: REQ-001\nnote "REQ-001" as N',
            4,
        ),
        (
            "mermaid",
            "flowchart LR\nA -- REQ-001 --> B\nsubgraph S [REQ-001]\nB[REQ-001]\nend",
            3,
        ),
    ],
)
def test_diagram_visible_label_forms(site, kind, code, count):
    """Native labels, notes and edge captions are not internal aliases."""
    directive = "uml" if kind == "plantuml" else "mermaid"
    site.conf('extensions += ["sphinxcontrib.plantuml", "sphinxcontrib.mermaid"]')
    site.index(
        "# Title\n\n^REQ-001 Requirement.\n\n"
        f"```{{{directive}}}\n:caption: ^FIG-001 Diagram.\n\n{code}\n```\n"
    )
    before = site.snapshot()
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    assert result.edges == {("FIG-001", "references", "REQ-001")}
    assert len(result.model["occurrences"]) == count
    assert site.snapshot() == before


@pytest.mark.parametrize(
    ("kind", "file", "content", "expression"),
    [
        ("csv", "data.csv", "REQ-001\n", "data[0][0]"),
        ("json", "data.json", '{"id":"REQ-001"}', "data.id"),
        ("yaml", "data.yaml", "id: REQ-001\n", "data.id"),
        ("xml", "data.xml", "<root>REQ-001</root>", "data.text"),
        ("dbm", "data.dbm", None, "data['target'].decode()"),
        ("import-module", "data_fixture_module", "target = 'REQ-001'\n", "data.target"),
        ("nodata", "", None, "'REQ-001'"),
    ],
)
def test_native_template_loaders(site, monkeypatch, kind, file, content, expression):
    """TST-38 (REQ-050): native loaders produce eligible read-only output."""
    import dbm
    import sys

    site.conf('extensions += ["sphinxcontrib.datatemplates"]')
    if kind == "dbm":
        with dbm.open(str(site.src / file), "c") as data:
            data["target"] = "REQ-001"
        # Python 3.13 may create SQLite DBM files in WAL mode by default.
        # Prepare a stable immutable fixture before taking source snapshots.
        if dbm.whichdb(str(site.src / file)) == "dbm.sqlite3":
            import sqlite3

            connection = sqlite3.connect(site.src / file)
            try:
                assert connection.execute("PRAGMA journal_mode=delete").fetchone() == (
                    "delete",
                )
            finally:
                connection.close()
    elif kind == "import-module":
        site.put(file + ".py", content)
        monkeypatch.syspath_prepend(str(site.src))
        monkeypatch.delitem(sys.modules, file, raising=False)
    elif content is not None:
        site.put(file, content)
    site.index(
        "# Title\n\n^REQ-001 Requirement.\n\n"
        f"```{{datatemplate:{kind}}} {file}\n\n"
        "^TC-001 Verification.\n"
        f"Verifies {{{{ {expression} }}}}.\n```\n"
    )
    before = site.snapshot()
    try:
        result = site.build("html", strict=True)
        assert result.statuscode == 0, result.warnings
        assert 'id="TC-001"' in result.body()
        assert 'href="#REQ-001"' in result.body()
        result = site.build("tracey", strict=True)
        assert result.statuscode == 0, result.warnings
        assert result.edges == {("TC-001", "verifies", "REQ-001")}
        assert (
            result.model["occurrences"][0]["generated"]["directive"]
            == "datatemplate:" + kind
        )
        if kind == "import-module":
            assert result.model["occurrences"][0]["generated"]["data"] == file + ".py"
        assert site.snapshot() == before
    finally:
        if kind == "import-module":
            sys.modules.pop(file, None)


def test_remote_csv_keeps_caption_but_excludes_cells(site, monkeypatch):
    """The native renderer may load remote data; Tracey never adopts its cells."""
    import io

    from docutils.parsers.rst.directives import tables

    monkeypatch.setattr(
        tables, "urlopen", lambda url: io.BytesIO(b"ID,Description\n^TC-001,REQ-001\n")
    )
    site.index("""
        # Title

        ^REQ-001 Requirement.

        ```{csv-table} ^TAB-001 Caption
        :url: https://example.invalid/data.csv
        :header-rows: 1
        ```
        """)
    result = site.build("html", strict=True)
    assert result.statuscode == 0, result.warnings
    assert "TC-001" in result.body()
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    assert result.ids == {"REQ-001": "paragraph", "TAB-001": "table"}
    assert not result.model["occurrences"]


def test_resource_limits_and_escape(tmp_path, monkeypatch):
    """The graphical reader refuses unsafe XML, decompression and outside paths."""
    import base64
    import zlib

    from sphinx_tracey import resources

    root = tmp_path / "source"
    root.mkdir()
    reader = resources.ResourceReader(root)
    (root / "evil.svg").write_text(
        '<!DOCTYPE svg [<!ENTITY x "REQ-001">]><svg>&x;</svg>'
    )
    with pytest.raises(ValueError, match="DTD"):
        reader.labels("evil.svg")
    (tmp_path / "outside.svg").write_text("<svg/>")
    with pytest.raises(ValueError, match="escapes"):
        reader.labels("../outside.svg")
    packed = zlib.compressobj(wbits=-15)
    payload = packed.compress(b"x" * 4096) + packed.flush()
    (root / "bomb.drawio").write_text(
        f"<mxfile><diagram>{base64.b64encode(payload).decode()}</diagram></mxfile>"
    )
    monkeypatch.setattr(resources, "MAX_XML", 256)
    with pytest.raises(ValueError, match="oversized"):
        reader.labels("bomb.drawio")


def test_resource_symlink_escape(tmp_path):
    """A linked file outside the source root is not read."""
    from sphinx_tracey.resources import ResourceReader

    root = tmp_path / "source"
    root.mkdir()
    external = tmp_path / "outside.svg"
    external.write_text("<svg/>")
    try:
        (root / "link.svg").symlink_to(external)
    except OSError:
        pytest.skip("platform does not permit symlink creation")
    with pytest.raises(ValueError, match="escapes"):
        ResourceReader(root).labels("link.svg")


def test_unowned_and_detached_figure(site):
    """Graphical placements use the closest authored owner, never an invented one."""
    site.put(
        "asset.svg",
        '<svg xmlns="http://www.w3.org/2000/svg"><text>REQ-001</text></svg>',
    )
    site.index("""
        # Title

        ^REQ-001 Requirement.

        ![](asset.svg)

        ```{figure} asset.svg
        Caption.
        ```

        ^FIG-001
        """)
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    assert result.owners == [("REQ-001", None), ("REQ-001", "FIG-001")]
    assert result.edges == {("FIG-001", "references", "REQ-001")}


@pytest.mark.parametrize("kind", [".svg", ".drawio", ".drawio.svg"])
def test_graphical_readonly_allocate(site, kind):
    """TST-35 (REQ-046): graphical formats are untouched by allocation."""
    from sphinx_tracey.cli import main

    model = '<mxfile><diagram id="p"><mxGraphModel><root><mxCell value="REQ-001 ^REQ-000"/></root></mxGraphModel></diagram></mxfile>'
    data = (
        model
        if kind == ".drawio"
        else (
            '<svg xmlns="http://www.w3.org/2000/svg"><text>REQ-001 ^REQ-000</text></svg>'
            if kind == ".svg"
            else f'<svg xmlns="http://www.w3.org/2000/svg" content="{html.escape(model, quote=True)}"><text>REQ-001</text></svg>'
        )
    )
    name = "asset" + kind
    site.put(name, data)
    site.index(f"""
        # Title

        ^REQ-001 Requirement.

        ^TC-000 Pending.

        ```{{figure}} {name}
        ^FIG-001 Figure.
        ```
        """)
    before = site.snapshot()
    assert main(["allocate", str(site.src), "--dry-run"]) == 0
    assert site.snapshot() == before
    assert main(["allocate", str(site.src)]) == 0
    assert site.read(name) == data.encode()
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    assert result.edges == {("FIG-001", "references", "REQ-001")}
    assert result.ids["TC-001"] == "paragraph"


def test_resource_disappearance_and_recovery(site):
    """TST-37: removing an effective resource cannot leave a stale edge."""
    path = site.put(
        "asset.svg",
        '<svg xmlns="http://www.w3.org/2000/svg"><text>REQ-001</text></svg>',
    )
    site.index("""
        # Title

        ^REQ-001 One.

        ^REQ-002 Two.

        ```{figure} asset.svg
        ^FIG-001 Figure.
        ```
        """)
    result = site.build("tracey", strict=True)
    assert result.edges == {("FIG-001", "references", "REQ-001")}
    path.rename(path.with_name("moved.svg"))
    result = site.build("tracey", strict=True)
    assert result.statuscode != 0
    assert "unsupported_context" in result.warnings
    assert not result.model["occurrences"]
    site.put(
        "asset.svg",
        '<svg xmlns="http://www.w3.org/2000/svg"><text>REQ-002</text></svg>',
    )
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    assert result.edges == {("FIG-001", "references", "REQ-002")}
    site.equals_clean(result, "tracey", strict=True)


def test_diagram_protected_candidates(site):
    """TST-34: labels diagnose unresolved/typo candidates, ignore caret and URLs."""
    site.conf('extensions += ["sphinxcontrib.mermaid"]')
    site.index("""
        # Title

        ^REQ-001 Requirement.

        ```{mermaid}
        :caption: ^FIG-001 Diagram.

        flowchart LR
        REQ-099["REQ-001 REQ-002 RQE-001 ^REQ-003 ^REQ-000 https://example.invalid/REQ-004"]
        %% REQ-005
        ```

        ```text
        REQ-009 ^REQ-010
        ```
        """)
    result = site.build("tracey", strict=True)
    assert result.statuscode != 0
    assert result.ids == {"REQ-001": "paragraph", "FIG-001": "figure"}
    assert result.edges == {("FIG-001", "references", "REQ-001")}
    assert {o["target"] for o in result.model["occurrences"]} == {"REQ-001", "REQ-002"}
    assert "REQ-002" in result.warnings
    assert "RQE-001" in result.warnings and "did you mean REQ-001" in result.warnings


@pytest.mark.pdf
def test_graphical_pdf_destination(site):
    """TST-36 (REQ-047, REQ-049): PDF views link to the authored figure."""
    import os
    import re
    import shutil

    from pypdf import PdfReader
    from test_rendering import compile_pdf

    if not all(shutil.which(exe) for exe in ("inkscape", "latexmk", "pdflatex")):
        if os.environ.get("TRACEY_REQUIRE_PDF"):
            pytest.fail("TinyTeX and Inkscape are required")
        pytest.skip("needs TinyTeX and Inkscape")
    site.conf("""
        import subprocess
        from sphinx.transforms.post_transforms.images import ImageConverter

        class Converter(ImageConverter):
            conversion_rules = [("image/svg+xml", "application/pdf")]
            def is_available(self):
                return True
            def convert(self, source, destination):
                subprocess.run(["inkscape", str(source), "--export-type=pdf",
                                f"--export-filename={destination}"], check=True, capture_output=True)
                return True

        def setup(app):
            app.add_post_transform(Converter)
        """)
    site.put(
        "asset.svg",
        '<svg xmlns="http://www.w3.org/2000/svg" width="100" height="30"><text x="1" y="20">REQ-001</text></svg>',
    )
    site.index("""
        # Title

        ^REQ-001 Requirement.

        ```{figure} asset.svg
        ^FIG-001 Figure.
        ```

        The figure is FIG-001.

        ```{table} ^TAB-001 Native table

        | ID           | Verifies |
        |--------------|----------|
        | ^TC-001 Task | REQ-001  |
        ```

        The table is TAB-001. The task is TC-001.

        ```{tracey-index}
        :family: REQ
        :columns: id,incoming,provenance
        ```
        """)
    result = site.build("latex", strict=True)
    assert result.statuscode == 0, result.warnings
    reader = PdfReader(compile_pdf(result.out, "fixture"))
    aux = (result.out / "fixture.aux").read_text(encoding="utf-8")
    label = re.search(
        r"\\newlabel\{index:FIG-001\}\{\{.*?\}\{\d+\}\{.*?\}\{([^{}]+)\}\{\}\}", aux
    )
    assert label and label[1] in reader.named_destinations
    used = [
        a.get_object()["/A"].get("/D")
        for page in reader.pages
        for a in page.get("/Annots") or []
        if "/A" in a.get_object()
    ]
    assert used.count(label[1]) >= 2
    for identifier in ("TAB-001", "TC-001"):
        match = re.search(
            rf"\\newlabel\{{index:{identifier}\}}\{{\{{.*?\}}\{{\d+\}}\{{.*?\}}\{{([^{{}}]+)\}}\{{\}}\}}",
            aux,
        )
        assert match and match[1] in reader.named_destinations
        assert match[1] in used


def test_dbm_dependency_change(site):
    """Native multi-file DBM data changes invalidate the invocation."""
    import dbm.dumb

    path = str(site.src / "data.dbm")
    with dbm.dumb.open(path, "c") as data:
        data[b"target"] = b"REQ-001"
    site.conf('extensions += ["sphinxcontrib.datatemplates"]')
    site.index("""
        # Title

        ^REQ-001 First.

        ^REQ-002 Second.

        ```{datatemplate:dbm} data.dbm

        ^TC-001 Verification.
        Verifies {{ data['target'].decode() }}.
        ```
        """)
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    assert result.edges == {("TC-001", "verifies", "REQ-001")}
    with dbm.dumb.open(path, "w") as data:
        data[b"target"] = b"REQ-002"
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    assert result.edges == {("TC-001", "verifies", "REQ-002")}
    site.equals_clean(result, "tracey", strict=True)


def test_spreadsheet_import_boundary(site, monkeypatch):
    """The excluded importer contract preserves native cells and authored caption.

    Use a native Docutils table directive stand-in instead of adding an Excel
    reader dependency to Tracey, which intentionally does not support Excel.
    """
    import sys

    site.put(
        "spreadsheet_fixture.py",
        """
        from docutils.parsers.rst.directives.tables import CSVTable
        def setup(app):
            app.add_directive("xlsx-table", CSVTable)
        """,
    )
    monkeypatch.syspath_prepend(str(site.src))
    site.conf('extensions += ["spreadsheet_fixture"]')
    site.index("""
        # Title

        ^REQ-001 Requirement.

        ```{xlsx-table} ^TAB-001 Caption
        :header-rows: 1

        ID,Description
        ^TC-001,REQ-001
        ```
        """)
    try:
        result = site.build("html", strict=True)
        assert result.statuscode == 0, result.warnings
        assert "TC-001" in result.body()
        result = site.build("tracey", strict=True)
        assert result.statuscode == 0, result.warnings
        assert result.ids == {"REQ-001": "paragraph", "TAB-001": "table"}
        assert not result.model["occurrences"]
    finally:
        sys.modules.pop("spreadsheet_fixture", None)


def test_import_module_incremental_cli(site, monkeypatch):
    """Native CLI builds observe a changed module without editing the document."""
    import json
    import os
    import subprocess
    import sys

    site.conf('extensions += ["sphinxcontrib.datatemplates"]')
    site.put("tracey_acceptance_data.py", 'target = "REQ-001"\n')
    site.index("""
        # Title

        ^REQ-001 First.

        ^REQ-002 Second.

        ```{datatemplate:import-module} tracey_acceptance_data

        ^TC-001 Verification.
        Verifies {{ data.target }}.
        ```
        """)
    monkeypatch.setenv(
        "PYTHONPATH", str(site.src) + os.pathsep + os.environ.get("PYTHONPATH", "")
    )
    monkeypatch.setenv("PYTHONDONTWRITEBYTECODE", "1")
    out = site.base / "native"
    cmd = [
        sys.executable,
        "-m",
        "sphinx",
        "-b",
        "tracey",
        "-W",
        str(site.src),
        str(out),
    ]

    def build(*, clean=False):
        before = site.snapshot()
        args = [*cmd[:3], "-E", *cmd[3:]] if clean else cmd
        proc = subprocess.run(args, capture_output=True, text=True)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        assert site.snapshot() == before
        return json.loads((out / "tracey.json").read_text(encoding="utf-8"))

    first = build()
    assert first["occurrences"][0]["target"] == "REQ-001"
    assert first["occurrences"][0]["generated"]["data"] == "tracey_acceptance_data.py"
    site.put("tracey_acceptance_data.py", 'target = "REQ-002" # changed\n')
    second = build()
    assert second["occurrences"][0]["target"] == "REQ-002"
    assert second == build(clean=True)


def test_legacy_template_dependency(site):
    """Legacy external templates also depend on the effective native data."""
    site.conf(
        'extensions += ["sphinxcontrib.datatemplates"]\ntemplates_path = ["_templates"]'
    )
    site.put("data.json", '{"target":"REQ-001"}')
    site.put(
        "_templates/legacy.j2", "^TC-001 Verification.\nVerifies {{ data.target }}.\n"
    )
    site.index("""
        # Title

        ^REQ-001 One.

        ^REQ-002 Two.

        ```{datatemplate}
        :source: data.json
        :template: legacy.j2
        ```

        ```{tracey-index}
        :family: TC
        ```
        """)
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    assert result.edges == {("TC-001", "verifies", "REQ-001")}
    assert len(result.model["occurrences"]) == 1
    site.put("data.json", '{"target":"REQ-002"}')
    result = site.build("tracey", strict=True)
    assert result.edges == {("TC-001", "verifies", "REQ-002")}
    site.equals_clean(result, "tracey", strict=True)


@pytest.mark.parametrize("removed", ["data.json", "_templates/fixture.j2"])
def test_template_dependency_removal(site, removed):
    """Missing native data or templates invalidate the previous model."""
    site.conf(
        'extensions = ["sphinxcontrib.datatemplates", "sphinx_tracey"]\ntemplates_path = ["_templates"]'
    )
    site.put("data.json", '{"target":"REQ-001"}')
    site.put(
        "_templates/fixture.j2", "^TC-001 Verification.\nVerifies {{ data.target }}.\n"
    )
    site.index("""
        # Title

        ^REQ-001 Requirement.

        ```{datatemplate:json} data.json
        :template: fixture.j2
        ```
        """)
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    assert result.edges == {("TC-001", "verifies", "REQ-001")}
    (site.src / removed).unlink()
    result = site.build("tracey", strict=True)
    assert result.statuscode != 0
    assert not result.model["occurrences"]
    assert "unsupported_context" in result.warnings


def test_import_module_stale_process_is_diagnosed(site, monkeypatch):
    """Native Python import caching must not silently certify stale references."""
    import sys

    name = "tracey_stale_data"
    site.put(name + ".py", 'target = "REQ-001"\n')
    monkeypatch.syspath_prepend(str(site.src))
    monkeypatch.setattr(sys, "dont_write_bytecode", True)
    site.conf('extensions += ["sphinxcontrib.datatemplates"]')
    site.index(f"""
        # Title

        ^REQ-001 One.

        ^REQ-002 Two.

        ```{{datatemplate:import-module}} {name}

        ^TC-001 Verification.
        Verifies {{{{ data.target }}}}.
        ```
        """)
    try:
        result = site.build("tracey", strict=True)
        assert result.statuscode == 0, result.warnings
        assert result.edges == {("TC-001", "verifies", "REQ-001")}
        site.put(name + ".py", 'target = "REQ-002" # changed\n')
        result = site.build("tracey", strict=True)
        assert result.statuscode != 0
        assert "restart" in result.warnings
        assert not result.model["occurrences"]
    finally:
        sys.modules.pop(name, None)


def test_external_mermaid_rendering(site):
    """External Mermaid source and its native HTML output remain intact."""
    from sphinx_tracey.cli import main

    site.conf('extensions += ["sphinxcontrib.mermaid"]')
    site.put("model.mmd", 'flowchart LR\nREQ099["REQ-001"] -->|REQ-001| B\n')
    site.index("""
        # Title

        ^REQ-001 Requirement.

        ^TC-000 Pending.

        ```{mermaid} model.mmd
        :caption: ^FIG-001 Diagram.
        ```
        """)
    before = site.snapshot()
    index_bytes = site.read()
    assert main(["allocate", str(site.src), "--dry-run"]) == 0
    assert site.snapshot() == before
    assert main(["allocate", str(site.src)]) == 0
    assert site.read() == index_bytes.replace(b"^TC-000", b"^TC-001", 1)
    assert site.snapshot()["model.mmd"] == before["model.mmd"]
    result = site.build("html", strict=True)
    assert result.statuscode == 0, result.warnings
    assert "mermaid" in result.body()
    assert "REQ099" in result.body()
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    assert result.edges == {("FIG-001", "references", "REQ-001")}
    assert [o["resource"]["locator"] for o in result.model["occurrences"]] == [
        "mermaid/line-2:9",
        "mermaid/line-2:23",
    ]
    assert {o["resource"]["path"] for o in result.model["occurrences"]} == {"model.mmd"}


def test_plantuml_native_html(site):
    """Native PlantUML renders the original embedded and external diagram labels."""
    import os
    import shutil

    from sphinx_tracey.cli import main

    if not shutil.which("plantuml"):
        if os.environ.get("TRACEY_REQUIRE_DIAGRAMS"):
            pytest.fail("native PlantUML is required")
        pytest.skip("needs native PlantUML")
    site.conf(
        'extensions += ["sphinxcontrib.plantuml"]\nplantuml_output_format = "svg"'
    )
    site.put("model.puml", '@startuml\ncomponent "REQ-001" as A\n@enduml\n')
    site.index("""
        # Title

        ^REQ-001 Requirement.

        ^TC-000 Pending.

        ```{uml} model.puml
        :caption: ^FIG-001 External.
        ```

        ```{uml}
        :caption: ^FIG-002 Embedded.

        component "REQ-001" as B
        ```
        """)
    before = site.snapshot()
    index_bytes = site.read()
    assert main(["allocate", str(site.src), "--dry-run"]) == 0
    assert site.snapshot() == before
    assert main(["allocate", str(site.src)]) == 0
    assert site.read() == index_bytes.replace(b"^TC-000", b"^TC-001", 1)
    assert site.snapshot()["model.puml"] == before["model.puml"]
    result = site.build("html", strict=True)
    assert result.statuscode == 0, result.warnings
    assert "plantuml" in result.body()
    assert 'id="FIG-001"' in result.body()
    assert 'id="FIG-002"' in result.body()
    svgs = list(result.out.rglob("plantuml-*.svg"))
    assert len(svgs) == 2
    assert all("REQ-001" in path.read_text(encoding="utf-8") for path in svgs)
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    assert result.edges == {
        ("FIG-001", "references", "REQ-001"),
        ("FIG-002", "references", "REQ-001"),
    }


@pytest.mark.parametrize("syntax", ["myst", "rst", "myst-option"])
def test_wal_dbm_input_rejected_before_native_read(site, syntax):
    """TST-38: a DBM SQLite WAL must not create companion files or certify a stale snapshot."""
    import sqlite3

    path = site.src / "data.dbm"
    with sqlite3.connect(path) as connection:
        connection.execute("PRAGMA journal_mode=wal")
        connection.execute("CREATE TABLE witness (k TEXT)")
        connection.execute("INSERT INTO witness VALUES ('REQ-001')")
    connection.close()
    assert not (site.src / "data.dbm-wal").exists()
    site.conf('extensions += ["sphinxcontrib.datatemplates"]')
    invocation = {
        "myst": "```{datatemplate:dbm} data.dbm\n\n^TC-001 Verification.\n\n```",
        "myst-option": "```{datatemplate:dbm}\n:source: data.dbm\n\n^TC-001 Verification.\n\n```",
        "rst": "```{eval-rst}\n.. datatemplate:dbm:: data.dbm\n\n   ^TC-001 Verification.\n```",
    }[syntax]
    before = site.snapshot()
    result = site.model("# Project\n\n^REQ-001 Requirement.\n\n" + invocation + "\n")
    assert "SQLite WAL" in result.warnings
    assert "unsupported_context" in result.warnings
    assert set(result.ids) == {"REQ-001"}
    assert not result.edges
    # Site.build independently checks all source files and their timestamps.
    assert not (site.src / "data.dbm-wal").exists()
    assert not (site.src / "data.dbm-shm").exists()
    assert set(site.snapshot()) == {*before, "index.md"}
