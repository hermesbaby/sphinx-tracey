"""sphinx-filetree and other extensions beside Tracey (EXP-08)."""

from __future__ import annotations

import warnings

import pytest


@pytest.fixture
def tree(site):
    pytest.importorskip("sphinx_filetree")
    site.conf('extensions = ["myst_parser", "sphinx_filetree", "sphinx_tracey"]')
    site.index("# Title ^DOC-1\n\nTC-1\n")
    # The title of the virtual page is the name of an artifact.
    site.put("LOGIN/page.md", "# Page\n\n^REQ-1 x\n\n^LOGIN x\n")
    site.put("LOGIN/_part.inc", "^REQ-9 x\n")
    site.put("tests/page.md", "# Tests ^TC-1\n\nVerifies REQ-1\n")
    return site


@pytest.mark.parametrize("order", ["", "reversed"])
def test_filetree(tree, order):
    """TST-29 (REQ-023, REQ-040): virtual pages contain no authored semantics."""
    if order:
        tree.conf('extensions = ["sphinx_tracey", "sphinx_filetree"]')
    result = tree.build("tracey")
    assert result.warnings == ""
    assert set(result.ids) == {"DOC-1", "LOGIN", "REQ-1", "TC-1"}
    assert [(o["target"], o["document"]) for o in result.model["occurrences"]] == [
        ("TC-1", "index"),
        ("REQ-1", "tests/page"),
    ]
    html = tree.build(strict=True)
    assert html.statuscode == 0
    assert "<h1>LOGIN<a" in html.body("LOGIN/index")
    assert 'href="LOGIN/index.html"' in html.html()


def test_filetree_incremental(tree):
    """TST-28, TST-29 (REQ-037, REQ-040)."""
    tree.build()
    (tree.src / "LOGIN").rename(tree.src / "requirements")
    tree.put("new/page.md", "# New\n\n^REQ-2 see TC-1\n")
    tree.equals_clean(tree.build())


def test_no_deprecated_interfaces(tree):
    """TST-29 (REQ-038): Tracey itself uses no interface that Sphinx will remove."""
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        tree.index("# Title\n\nREQ-1 {ref}`REQ-1`\n\n```{tracey-index}\n```\n")
        tree.build()
        tree.build("latex")
    assert [w for w in caught if "sphinx_tracey" in w.filename] == []


def test_foreign_parser_is_reported(site):
    """TST-29 (REQ-021): Markdown that Tracey does not parse has no silent gaps."""
    site.put(
        "other.py",
        "from myst_parser.parsers.sphinx_ import MystParser\n"
        "class P(MystParser): pass\n"
        "def setup(app): app.add_source_parser(P, override=True)\n",
    )
    site.conf(
        'import sys; sys.path.insert(0, ".")\nextensions = ["sphinx_tracey", "other"]'
    )
    site.index("# Title\n\n^REQ-1 x\n")
    import sys

    sys.path.insert(0, str(site.src))
    try:
        assert "invalid_configuration" in site.build().codes
    finally:
        sys.path.remove(str(site.src))
        sys.modules.pop("other", None)
