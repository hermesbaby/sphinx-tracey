"""Verification of repository-specific PDF provenance, independent of Sphinx."""

import subprocess
from datetime import UTC, datetime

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
    paginate_pdf_tables(
        SimpleNamespace(builder=SimpleNamespace(name="latex")), document, "test"
    )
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
    paginate_pdf_tables(
        SimpleNamespace(builder=SimpleNamespace(name="latex")), document, "test"
    )
    for table in (short, long, explicit):
        assert "colwidths-given" in table["classes"]
        assert "colwidths-auto" not in table["classes"]
    widths = [c["colwidth"] for c in short.findall(nodes.colspec)]
    assert 0 < widths[0] < widths[1]
    assert [c["colwidth"] for c in explicit.findall(nodes.colspec)] == [20, 80]
    assert "longtable" not in short["classes"]
    assert "longtable" in long["classes"]


def test_tall_prose_table_paginated_even_below_row_threshold():
    from types import SimpleNamespace

    from docutils import nodes

    from docs._pdf.layout import paginate_pdf_tables

    table = native_table([("ID", "A lengthy explanation " * 24)] * 12)
    document = nodes.document("", "")
    document += table
    paginate_pdf_tables(
        SimpleNamespace(builder=SimpleNamespace(name="latex")), document, "test"
    )
    assert "longtable" in table["classes"]


def test_compiled_short_and_pageable_tables_fill_text_width(tmp_path):
    """Verify actual booktabs rules, not merely the generated column specifications."""
    import shutil
    import sys
    from pathlib import Path

    import pytest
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
        "latex_elements = {'papersize': 'a4paper', 'geometry': "
        "r'\\usepackage[left=20mm,right=20mm,top=39mm,bottom=34mm]{geometry}'}\n"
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
    assert all(abs(width - 170 * 72 / 25.4) < 0.5 for width in widths), widths
