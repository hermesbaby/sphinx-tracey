"""Verify local legacy page routing without relying on Sphinx or a browser."""

import importlib.util
import json
from pathlib import Path

MODULE = (
    Path(__file__).resolve().parents[2]
    / "docs/_extensions/binder_navigation/__init__.py"
)
SPEC = importlib.util.spec_from_file_location("binder_navigation", MODULE)
navigation = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(navigation)


def test_legacy_split_route_preserves_fragment(tmp_path):
    """The old path resolves to the corresponding new chapter and exact case."""
    for page, anchors in [
        ("new/index.html", ["old-title", "shared"]),
        ("new/detail.html", ["REQ-001", "shared"]),
    ]:
        path = tmp_path / page
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            "".join(f'<h2 id="{anchor}">Heading</h2>' for anchor in anchors),
            encoding="utf-8",
        )
    entry = {
        "default": "new/index.html",
        "pages": ["new/index.html", "new/detail.html"],
        "preferred": {"REQ-001": "new/detail.html", "shared": "new/index.html"},
    }
    plan = navigation.route_plan(tmp_path, "legacy/index.html", entry)
    assert plan["default"] == "../new/index.html"
    assert plan["fragments"] == {
        "REQ-001": "../new/detail.html#REQ-001",
        "old-title": "../new/index.html#old-title",
        "shared": "../new/index.html#shared",
    }
    document = navigation.render(plan)
    assert 'href="../new/index.html"' in document
    assert 'href="../new/detail.html"' in document
    data = document.split('id="legacy-route">', 1)[1].split("</script>", 1)[0]
    assert json.loads(data) == plan
    assert "http://" not in document and "https://" not in document
