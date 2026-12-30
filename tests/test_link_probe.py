import subprocess
import sys
from pathlib import Path

import pytest


@pytest.mark.parametrize("source", ["index", "other"])
def test_html_exact_links(tmp_path, source):
    fixture = (
        Path(__file__).parents[1]
        / "docs/04-verification-and-assurance/03-technical-feasibility"
        / "_listings/wp2/links"
    )
    subprocess.run(
        [
            sys.executable,
            "-m",
            "sphinx",
            "-W",
            "-b",
            "html",
            str(fixture),
            str(tmp_path),
        ],
        check=True,
    )
    page = (tmp_path / f"{source}.html").read_text()
    for identifier, doc in [
        ("REQ-001", "index"),
        ("req-001", "other"),
        ("REQ-002", "index"),
        ("REQ-003", "index"),
    ]:
        anchor = "trace-" + identifier.encode().hex()
        href = ("" if source == doc else doc + ".html") + "#" + anchor
        assert f'href="{href}"' in page
        assert f'id="{anchor}"' in (tmp_path / f"{doc}.html").read_text()
