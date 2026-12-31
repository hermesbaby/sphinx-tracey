"""Verification of repository-specific PDF provenance, independent of Sphinx."""

import subprocess
from datetime import UTC, datetime

import pytest

from docs._pdf.layout import collect_metadata, latex_value


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args], text=True).strip()


def test_git_provenance(tmp_path):
    git(tmp_path, "init", "-b", "main")
    git(tmp_path, "config", "user.name", "Test")
    git(tmp_path, "config", "user.email", "test@example.invalid")
    git(tmp_path, "commit", "--allow-empty", "-m", "first")
    metadata = collect_metadata(tmp_path, datetime(2026, 12, 27, tzinfo=UTC))
    assert metadata["Commit"] == git(tmp_path, "rev-parse", "HEAD")
    assert metadata["Branch"] == "main"
    assert metadata["WorkingTree"] == "Clean"
    assert metadata["Version"] == "Unreleased"
    assert metadata["Tag"] == "None"
    assert metadata["Distance"] == "Unavailable"
    assert metadata["BuildDate"] == "2026-12-27 00:00:00"
    git(tmp_path, "tag", "v2026.12.27.1")
    assert collect_metadata(tmp_path)["Version"] == "v2026.12.27.1"
    git(tmp_path, "commit", "--allow-empty", "-m", "second")
    (tmp_path / "untracked.txt").write_text("dirty", encoding="utf-8")
    metadata = collect_metadata(tmp_path)
    assert metadata["Tag"] == "v2026.12.27.1"
    assert metadata["Distance"] == "1"
    assert metadata["WorkingTree"] == "Dirty"
    assert metadata["Version"] == "v2026.12.27.1 (development)"
    git(tmp_path, "checkout", "--detach")
    assert collect_metadata(tmp_path)["Branch"] == "Detached HEAD"


def test_source_archive(tmp_path):
    metadata = collect_metadata(tmp_path)
    assert metadata["Commit"] == "Unavailable"
    assert metadata["WorkingTree"] == "Unavailable"
    assert metadata["Version"] == "Unreleased"


def test_latex_escaping():
    value = latex_value("feature/a_b#c%{d}&e")
    for character in ("_", "#", "%", "{", "}", "&"):
        assert "\\" + character in value


def test_shallow_history_and_reproducible_date(tmp_path, monkeypatch):
    root = tmp_path / "source"
    root.mkdir()
    git(root, "init", "-b", "main")
    git(root, "config", "user.name", "Test")
    git(root, "config", "user.email", "test@example.invalid")
    git(root, "commit", "--allow-empty", "-m", "first")
    git(root, "tag", "v2026.12.27.1")
    git(root, "commit", "--allow-empty", "-m", "second")
    clone = tmp_path / "shallow"
    git(tmp_path, "clone", "--depth", "1", root.as_uri(), str(clone))
    monkeypatch.setenv("SOURCE_DATE_EPOCH", "0")
    result = collect_metadata(clone)
    assert result["Version"] == "Unknown (shallow history)"
    assert result["Tag"] == "Unavailable"
    assert result["Distance"] == "Unavailable"
    assert result["BuildDate"] == "1970-01-01 00:00:00"


def latex_app():
    from types import SimpleNamespace

    from docs._pdf.layout import PageGeometry

    return SimpleNamespace(
        builder=SimpleNamespace(name="latex"),
        _tracey_page_geometry=PageGeometry(483.7, 637.3, 10, 12, 6),
    )


def test_long_native_tables_are_paginated_for_pdf_only():
    from types import SimpleNamespace

    from docutils import nodes

    from docs._pdf.layout import paginate_pdf_tables

    document = nodes.document("", "")
    short_table = nodes.table()
    long_table = nodes.table()
    for _ in range(10):
        short_table += nodes.row()
    for _ in range(22):
        long_table += nodes.row()
    document += short_table
    document += long_table
    paginate_pdf_tables(
        SimpleNamespace(builder=SimpleNamespace(name="html")), document, "test"
    )
    assert "longtable" not in long_table["classes"]
    paginate_pdf_tables(latex_app(), document, "test")
    assert "longtable" in long_table["classes"]
    assert "longtable" not in short_table["classes"]


def native_table(rows, widths=(50, 50), classes=("colwidths-auto",)):
    from docutils import nodes

    table = nodes.table(classes=list(classes))
    group = nodes.tgroup(cols=len(widths))
    table += group
    for width in widths:
        group += nodes.colspec(colwidth=width)
    body = nodes.tbody()
    group += body
    for values in rows:
        row = nodes.row()
        for value in values:
            entry = nodes.entry()
            entry += nodes.paragraph(text=value)
            row += entry
        body += row
    return table


def test_pdf_full_width_tables_use_content_proportions_and_keep_pagination():
    from types import SimpleNamespace

    from docutils import nodes

    from docs._pdf.layout import paginate_pdf_tables

    short = native_table([("ID", "Descriptive column with substantially more text")])
    long = native_table([("ID", "A longer description") for _ in range(18)])
    explicit = native_table([("A", "B")], (20, 80), ("colwidths-given",))
    document = nodes.document("", "")
    for table in (short, long, explicit):
        document += table
    paginate_pdf_tables(
        SimpleNamespace(builder=SimpleNamespace(name="html")), document, "test"
    )
    assert short["classes"] == ["colwidths-auto"]
    assert [c["colwidth"] for c in short.findall(nodes.colspec)] == [50, 50]
    paginate_pdf_tables(latex_app(), document, "test")
    for table in (short, long, explicit):
        assert "colwidths-given" in table["classes"]
        assert "colwidths-auto" not in table["classes"]
    widths = [c["colwidth"] for c in short.findall(nodes.colspec)]
    assert 0 < widths[0] < widths[1]
    assert [c["colwidth"] for c in explicit.findall(nodes.colspec)] == [20, 80]
    assert "longtable" not in short["classes"]
    assert "longtable" in long["classes"]


def test_tall_prose_table_paginated_even_below_row_threshold():
    from docutils import nodes

    from docs._pdf.layout import paginate_pdf_tables

    table = native_table([("ID", "A lengthy explanation " * 24)] * 12)
    document = nodes.document("", "")
    document += table
    paginate_pdf_tables(latex_app(), document, "test")
    assert "longtable" in table["classes"]


@pytest.mark.parametrize(
    ("papersize", "geometry", "width_mm"),
    [
        ("a4paper", "left=20mm,right=20mm,top=39mm,bottom=34mm", 170),
        ("letterpaper", "landscape,left=1in,right=2in,top=1in,bottom=1in", 203.2),
    ],
)
def test_compiled_short_and_pageable_tables_fill_text_width(
    tmp_path, papersize, geometry, width_mm
):
    """Verify actual booktabs rules, not merely the generated column specifications."""
    import shutil
    import sys
    from pathlib import Path

    from pypdf import PdfReader

    if not shutil.which("latexmk") or not shutil.which("pdflatex"):
        pytest.skip("PDF fixture requires the documentation TeX toolchain")
    source = tmp_path / "source"
    output = tmp_path / "latex"
    source.mkdir()
    docs = Path(__file__).resolve().parents[1]
    (source / "conf.py").write_text(
        f"import sys\nsys.path.insert(0, {str(docs)!r})\n"
        "from _pdf.layout import paginate_pdf_tables\n"
        "project = 'Table width fixture'\n"
        "extensions = ['myst_parser']\n"
        "latex_documents = [('index', 'fixture.tex', 'Fixture', 'Test', 'howto')]\n"
        f"latex_elements = {{'papersize': {papersize!r}, 'geometry': "
        f"r'\\usepackage[{geometry}]{{geometry}}'}}\n"
        "def setup(app):\n    app.connect('doctree-resolved', paginate_pdf_tables)\n",
        encoding="utf-8",
    )
    (source / "index.md").write_text(
        "# Table width fixture\n\n"
        "## Short\n\n| Component | Version |\n|---|---|\n| Sphinx | 9.1 |\n\n"
        "## Explicit\n\n```{list-table} Explicit widths\n:widths: 20 80\n"
        ":header-rows: 1\n\n* - ID\n  - Description\n* - X\n  - Example\n```\n\n"
        "## Long\n\n| ID | Description |\n|---|---|\n"
        + "".join(f"| Item {i} | Short description |\n" for i in range(60)),
        encoding="utf-8",
    )
    subprocess.run(
        [sys.executable, "-m", "sphinx", "-W", "-b", "latex", str(source), str(output)],
        check=True,
        capture_output=True,
        text=True,
    )
    tex = (output / "fixture.tex").read_text(encoding="utf-8")
    assert r"\X{20}{100}\X{80}{100}" in tex
    assert r"\begin{longtable}" in tex
    subprocess.run(
        [
            "latexmk",
            "-pdf",
            "-interaction=nonstopmode",
            "-halt-on-error",
            "fixture.tex",
        ],
        cwd=output,
        check=True,
        capture_output=True,
        text=True,
    )
    reader = PdfReader(output / "fixture.pdf")
    # pdfTeX emits Sphinx/booktabs heavy rules as isolated horizontal strokes.
    # Their 0.8 TeX pt stroke width converts to 0.797 PDF pt. No other such
    # artwork is present in this deliberately minimal fixture.
    widths = []
    for page in reader.pages:
        operations = page.get_contents().operations
        for i in range(3, len(operations)):
            (weight, w), (start, m), (end, line), (_, stroke) = operations[
                i - 3 : i + 1
            ]
            if (w, m, line, stroke) != (b"w", b"m", b"l", b"S"):
                continue
            if abs(float(weight[0]) - 0.797) < 0.02 and start[1] == end[1]:
                widths.append(abs(float(end[0]) - float(start[0])))
    assert len(widths) >= 6, "expected short, explicitly sized and pageable table rules"
    assert all(abs(width - width_mm * 72 / 25.4) < 0.5 for width in widths), widths


def test_geometry_probe_uses_configured_paper_margins_and_font():
    import shutil

    from docs._pdf.layout import measure_page_geometry

    if not shutil.which("pdflatex"):
        pytest.skip("geometry measurement requires pdfLaTeX")

    a4 = measure_page_geometry(
        {
            "papersize": "a4paper",
            "pointsize": "10pt",
            "geometry": r"\usepackage[left=20mm,right=20mm,top=39mm,bottom=34mm]{geometry}",
        },
        "pdflatex",
    )
    letter = measure_page_geometry(
        {
            "papersize": "letterpaper",
            "pointsize": "12pt",
            "geometry": r"\usepackage[landscape,left=1in,right=2in,top=1in,bottom=1in]{geometry}",
        },
        "pdflatex",
    )
    assert a4.text_width == pytest.approx(170 * 72.27 / 25.4, abs=0.1)
    assert a4.text_height == pytest.approx(224 * 72.27 / 25.4, abs=0.1)
    assert letter.text_width == pytest.approx(8 * 72.27, abs=0.1)
    assert letter.text_height == pytest.approx(6.5 * 72.27, abs=0.1)
    custom = measure_page_geometry(
        {
            "geometry": r"\usepackage[paperwidth=180mm,paperheight=250mm,left=12mm,right=18mm,top=20mm,bottom=30mm]{geometry}"
        },
        "pdflatex",
    )
    assert custom.text_width == pytest.approx(150 * 72.27 / 25.4, abs=0.1)
    assert custom.text_height == pytest.approx(200 * 72.27 / 25.4, abs=0.1)
    assert letter.font_size > a4.font_size
    assert letter.line_height > a4.line_height


def test_geometry_changes_weights_and_pagination():
    from types import SimpleNamespace

    from docutils import nodes

    from docs._pdf.layout import PageGeometry, paginate_pdf_tables

    def optimize(width, height):
        table = native_table([("ID", "A descriptive sentence " * 8)] * 8)
        document = nodes.document("", "")
        document += table
        app = SimpleNamespace(
            builder=SimpleNamespace(name="latex"),
            _tracey_page_geometry=PageGeometry(width, height, 10, 12, 6),
        )
        paginate_pdf_tables(app, document, "test")
        return [c["colwidth"] for c in table.findall(nodes.colspec)], table["classes"]

    narrow, narrow_classes = optimize(240, 300)
    wide, wide_classes = optimize(600, 800)
    assert narrow[0] / sum(narrow) != wide[0] / sum(wide)
    assert "longtable" in narrow_classes
    assert "longtable" not in wide_classes


def test_geometry_probe_failure_preserves_native_widths_and_row_policy(monkeypatch):
    from types import SimpleNamespace

    from docutils import nodes

    from docs._pdf import layout

    calls = []

    def unavailable(elements, engine):
        calls.append((elements, engine))
        return None

    monkeypatch.setattr(layout, "measure_page_geometry", unavailable)
    app = SimpleNamespace(
        builder=SimpleNamespace(name="latex"),
        config=SimpleNamespace(
            latex_elements={"papersize": "a5paper"},
            latex_theme_options={},
            latex_engine="pdflatex",
        ),
    )
    table = native_table([("ID", "Description")] * 18)
    document = nodes.document("", "")
    document += table
    layout.paginate_pdf_tables(app, document, "first")
    layout.paginate_pdf_tables(app, document, "second")
    assert len(calls) == 1
    assert [c["colwidth"] for c in table.findall(nodes.colspec)] == [50, 50]
    assert table["width"] == "100%"
    assert "longtable" in table["classes"]


@pytest.mark.parametrize(
    ("papersize", "geometry"),
    [
        ("a4paper", "left=20mm,right=20mm,top=39mm,bottom=34mm"),
        ("letterpaper", "landscape,left=1in,right=2in,top=1in,bottom=1in"),
    ],
)
def test_adaptive_figures_compiled(tmp_path, papersize, geometry):
    """Compile real native figures and verify fitted sizes and labels."""
    import re
    import shutil
    import struct
    import sys
    import zlib
    from pathlib import Path

    from pypdf import PdfReader, PdfWriter

    if not shutil.which("latexmk") or not shutil.which("pdflatex"):
        pytest.skip("PDF fixture requires the documentation TeX toolchain")
    source = tmp_path / "source"
    source.mkdir()
    output = tmp_path / "latex"
    pdf_support = Path(__file__).resolve().parent
    for name, width, height in (("wide", 180, 90), ("tall", 300, 1200)):
        writer = PdfWriter()
        writer.add_blank_page(width=width, height=height)
        writer.write(source / f"{name}.pdf")

    # A tiny raster must retain its natural size rather than fill the page.
    def chunk(kind, data):
        return (
            struct.pack(">I", len(data))
            + kind
            + data
            + struct.pack(">I", zlib.crc32(kind + data))
        )

    raster = b"\x89PNG\r\n\x1a\n"
    raster += chunk(b"IHDR", struct.pack(">IIBBBBB", 24, 12, 8, 0, 0, 0, 0))
    raster += chunk(b"IDAT", zlib.compress((b"\0" + b"\x80" * 24) * 12))
    raster += chunk(b"IEND", b"")
    (source / "small.png").write_bytes(raster)
    (source / "conf.py").write_text(
        f"import sys\nsys.path.insert(0, {str(pdf_support.parent)!r})\n"
        "from _pdf.figures import AdaptiveFigureTranslator\n"
        "project = 'Figure fixture'\nextensions = ['myst_parser']\n"
        f"latex_additional_files = [{str(pdf_support / 'adaptive-figures.sty')!r}]\n"
        "latex_documents = [('index', 'fixture.tex', 'Fixture', 'Test', 'howto')]\n"
        "numfig = True\n"
        f"latex_elements = {{'papersize': {papersize!r}, 'geometry': "
        f"r'\\usepackage[{geometry}]{{geometry}}', "
        "'figure_align': '!htb', 'preamble': r'\\input{adaptive-figures.sty}'}\n"
        "def setup(app):\n    app.set_translator('latex', AdaptiveFigureTranslator)\n",
        encoding="utf-8",
    )
    caption = "A deliberately long caption that must wrap without scaling. " * 18
    (source / "index.md").write_text(
        "# Figure fixture\n\n"
        "See {numref}`wide` and {numref}`tall`.\n\n"
        "```{figure} wide.pdf\n:name: wide\n\nWide caption.\n```\n\n"
        "```{figure} tall.pdf\n:name: tall\n\n" + caption + "\n```\n\n"
        "A table follows.\n\n| ID | Text |\n|---|---|\n| A | B |\n\n"
        "```{figure} wide.pdf\n:width: 40%\n:name: explicit\n\nExplicit caption.\n```\n\n"
        "```{figure} small.png\n:name: raster\n\nSmall raster.\n```\n\n"
        "```{figure} wide.pdf\n:width: 40%\n:height: 200pt\n\nBounded caption.\n```\n\n"
        # Independently exercise both remaining-space policy branches.
        # Set the sampled room to a controlled value after normal sampling,
        # without depending on class-specific paragraph spacing.
        "```{raw} latex\n"
        r"\let\OriginalFigureRoom\AdaptiveFigureRoom"
        "\n"
        r"\renewcommand{\AdaptiveFigureRoom}{\OriginalFigureRoom"
        r"\AdaptiveRoom=\dimexpr.47\linewidth+2\intextsep+\baselineskip+19pt\relax}"
        "\n```\n\n"
        "```{figure} wide.pdf\n\nModerate reduction.\n```\n\n"
        "```{raw} latex\n"
        r"\renewcommand{\AdaptiveFigureRoom}{\OriginalFigureRoom"
        r"\AdaptiveRoom=\dimexpr.1\linewidth+2\intextsep+\baselineskip+19pt\relax}"
        "\n```\n\n"
        "```{figure} wide.pdf\n\nKeep readable size.\n```\n\n"
        "```{figure} small.png\n\nNative caption.\n\nNative legend.\n```\n\n"
        "```{image} small.png\n```\n",
        encoding="utf-8",
    )
    result = subprocess.run(
        [sys.executable, "-m", "sphinx", "-W", "-b", "latex", str(source), str(output)],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    tex = (output / "fixture.tex").read_text()
    assert tex.count(r"\begin{figure}[htbp]") == 7
    assert tex.count(r"\begin{AdaptiveFigureGraphic}") == 7
    assert tex.count(r"\begin{figure}[!htb]") == 1
    assert r"\begin{sphinxlegend}" in tex
    result = subprocess.run(
        [
            "latexmk",
            "-pdf",
            "-interaction=nonstopmode",
            "-halt-on-error",
            "fixture.tex",
        ],
        cwd=output,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    log = (output / "fixture.log").read_text(errors="replace")
    assert r"Overfull \vbox" not in log
    sizes = [
        tuple(map(float, match))
        for match in re.findall(
            r"AUTOFIGURE: image=([\d.]+)pt, fitted=([\d.]+)pt,\s*caption=([\d.]+)pt, budget=([\d.]+)pt",
            log,
        )
    ]
    assert len(sizes) == 7, log
    assert all(fitted + caption <= budget + 0.1 for _, fitted, caption, budget in sizes)
    assert sizes[1][1] < sizes[1][0]  # Caption reduces the tall graphic.
    assert sizes[1][2] > sizes[0][2]
    assert sizes[2][0] == pytest.approx(sizes[0][0] * 0.4, abs=1)
    assert sizes[3][0] < 30  # No automatic raster enlargement.
    assert sizes[4][0] == pytest.approx(sizes[2][0], abs=1)  # Keep aspect ratio.
    assert 0.9 * sizes[5][0] < sizes[5][1] < sizes[5][0]
    assert sizes[6][1] == sizes[6][0]  # Let LaTeX move rather than over-shrink.

    pdf = PdfReader(output / "fixture.pdf")
    contents = " ".join(page.extract_text() for page in pdf.pages)
    assert "Wide caption." in contents and "Explicit caption." in contents
    assert "Fig. 1" in contents and "Fig. 2" in contents
    assert "Native caption." in contents and "Native legend." in contents
    # Native numref links target hyperref figure counters, not the source labels.
    for number, caption_text in (
        (1, "Wide caption."),
        (2, "A deliberately long caption"),
    ):
        target = next(
            name
            for name in pdf.named_destinations
            if re.fullmatch(rf"figure\..*{number}", name)
        )
        page_index = pdf.get_destination_page_number(pdf.named_destinations[target])
        assert caption_text in pdf.pages[page_index].extract_text()
        assert any(
            annotation.get_object().get("/A", {}).get("/D") == target
            for page in pdf.pages
            for annotation in page.get("/Annots", [])
        )


def test_adaptive_plantuml_figure(tmp_path):
    """The native PlantUML visitor's generated image enters the adaptive float."""
    import shutil
    import sys
    from pathlib import Path

    if not shutil.which("plantuml"):
        pytest.skip("PlantUML fixture requires the native renderer")
    source = tmp_path / "source"
    source.mkdir()
    output = tmp_path / "latex"
    pdf_support = Path(__file__).resolve().parent
    (source / "conf.py").write_text(
        f"import sys\nsys.path.insert(0, {str(pdf_support.parent)!r})\n"
        "from _pdf.figures import AdaptiveFigureTranslator\n"
        "project = 'UML fixture'\nextensions = ['myst_parser', 'sphinxcontrib.plantuml']\n"
        "plantuml_latex_output_format = 'png'\n"
        "latex_documents = [('index', 'fixture.tex', 'Fixture', 'Test', 'howto')]\n"
        "latex_elements = {'figure_align': '!htb'}\n"
        "def setup(app):\n    app.set_translator('latex', AdaptiveFigureTranslator)\n",
        encoding="utf-8",
    )
    uml = "@startuml\nclass Source\nclass Target\nSource --> Target\n@enduml\n"
    (source / "index.md").write_text(
        "# UML fixture\n\n"
        "```{uml}\n:caption: Native caption.\n\n" + uml + "```\n\n"
        "```{uml}\n\n" + uml + "```\n",
        encoding="utf-8",
    )
    result = subprocess.run(
        [sys.executable, "-m", "sphinx", "-W", "-b", "latex", str(source), str(output)],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    tex = (output / "fixture.tex").read_text(encoding="utf-8")
    assert tex.count(r"\begin{figure}[htbp]") == 1
    assert tex.count(r"\begin{AdaptiveFigureGraphic}") == 1
    assert tex.count(r"\begin{AdaptiveFigureCaption}") == 1
    assert r"\sphinxincludegraphics[width=" not in tex
    assert r"\caption{Native caption.}" in tex


def test_pdf_artwork_inclusion_structure(tmp_path):
    """TST-29/RF-017: a native artwork transparency group survives exactly once."""
    from pathlib import Path

    from pypdf import PdfReader

    svg = tmp_path / "figure.svg"
    svg.write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100">'
        '<rect width="100" height="100" fill="red" opacity=".5"/></svg>',
        encoding="utf-8",
    )
    figure = tmp_path / "figure.pdf"
    subprocess.run(
        ["inkscape", str(svg), "--export-type=pdf", f"--export-filename={figure}"],
        check=True,
        capture_output=True,
    )
    source_group = PdfReader(figure, strict=True).pages[0]["/Group"].get_object()
    assert source_group["/S"] == "/Transparency"
    driver = Path(__file__).with_name("tracey-pdf-driver.sty")
    (tmp_path / driver.name).write_bytes(driver.read_bytes())
    (tmp_path / "witness.tex").write_text(
        r"""\documentclass{article}
\usepackage{graphicx}
\input{tracey-pdf-driver.sty}
\begin{document}
\includegraphics{figure.pdf}
\end{document}
""",
        encoding="utf-8",
    )
    subprocess.run(
        ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "witness.tex"],
        cwd=tmp_path,
        check=True,
        capture_output=True,
    )
    page = PdfReader(tmp_path / "witness.pdf", strict=True).pages[0]
    objects = page["/Resources"]["/XObject"].get_object()
    assert len(objects) == 1
    form = next(iter(objects.values())).get_object()
    assert form["/Subtype"] == "/Form"
    group = form["/Group"].get_object()
    assert group == source_group


@pytest.mark.parametrize("padding", ["1pt", "2pt", "3pt"])
@pytest.mark.parametrize("corrected", [False, True])
def test_listings_break_within_the_page(tmp_path, padding, corrected):
    """Break listings at many positions; the uncorrected package is the control."""
    import shutil
    import sys
    from pathlib import Path

    if not shutil.which("pdflatex"):
        pytest.skip("PDF fixture requires the documentation TeX toolchain")
    support = Path(__file__).resolve().parent / "listing-breaks.sty"
    source = tmp_path / "source"
    output = tmp_path / "latex"
    source.mkdir()
    preamble = r"\input{listing-breaks.sty}" if corrected else ""
    (source / "conf.py").write_text(
        "project = 'Listing fixture'\nextensions = ['myst_parser']\n"
        f"latex_additional_files = [{str(support)!r}]\n"
        "latex_documents = [('index', 'fixture.tex', 'Fixture', 'Test', 'howto')]\n"
        "latex_elements = {'papersize': 'a4paper', "
        f"'sphinxsetup': 'pre_padding-top={padding},pre_padding-bottom={padding}', "
        f"'preamble': {preamble!r}}}\n",
        encoding="utf-8",
    )
    # The distances cover every phase of a 12 pt line at the end of the page.
    cases = [(lines, 20 + 7.3 * step) for lines in (14, 30, 75) for step in range(60)]
    text = ["# Listing fixture\n"]
    for lines, distance in cases:
        text.append(
            "```{raw} latex\n"
            rf"\clearpage\noindent Start.\par\vspace*{{{distance:.2f}pt}}"
            "\n```\n\nBefore.\n\n```text\n"
            + "".join(f"line {number}\n" for number in range(lines))
            + "```\n\nAfter.\n"
        )
    (source / "index.md").write_text("\n".join(text), encoding="utf-8")
    subprocess.run(
        [sys.executable, "-m", "sphinx", "-W", "-b", "latex", str(source), str(output)],
        check=True,
        capture_output=True,
        text=True,
    )
    result = subprocess.run(
        ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "fixture.tex"],
        cwd=output,
        capture_output=True,
        text=True,
        errors="replace",
    )
    assert result.returncode == 0, result.stdout[-2000:]
    log = (output / "fixture.log").read_text(encoding="utf-8", errors="replace")
    overflows = log.count(r"Overfull \vbox")
    assert overflows == 0 if corrected else overflows > 10
