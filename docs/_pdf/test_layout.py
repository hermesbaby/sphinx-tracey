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
