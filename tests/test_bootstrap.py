"""The recovered package must register and build through native Sphinx."""

import subprocess
import sys

import sphinx_tracey


def test_installed_package(tmp_path):
    assert sphinx_tracey.__version__
    (tmp_path / "conf.py").write_text(
        'extensions = ["sphinx_tracey"]\nproject = "Smoke"\n'
    )
    (tmp_path / "index.md").write_text("# Smoke\n\n^REQ-001 Definition\n\nREQ-001\n")
    output = tmp_path / "_build"
    subprocess.run(
        [sys.executable, "-m", "sphinx", "-W", str(tmp_path), str(output)],
        check=True,
        capture_output=True,
        text=True,
    )
    assert 'href="#REQ-001"' in (output / "index.html").read_text(encoding="utf-8")
