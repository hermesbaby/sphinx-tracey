"""TST-30 (REQ-039): distributions carry the Git-derived version (DD-15)."""

from __future__ import annotations

import email
import re
import shutil
import subprocess
import tarfile
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.packaging
def test_wheel_and_sdist_metadata_agree(tmp_path):
    """TST-30, TST-42, TST-51, TST-52 (REQ-038, REQ-039, REQ-054, REQ-064, REQ-065): packaged metadata and schema."""
    if not shutil.which("uv") or not (ROOT / ".git").exists():
        pytest.skip("needs uv and a Git checkout")
    clone = tmp_path / "clone"
    dist = tmp_path / "dist"

    def run(*command, cwd=clone):
        subprocess.run(command, cwd=cwd, check=True, capture_output=True)

    run("git", "clone", "--quiet", str(ROOT), str(clone), cwd=tmp_path)
    for tag in subprocess.run(
        ["git", "tag"], cwd=clone, check=True, capture_output=True, text=True
    ).stdout.split():
        run("git", "tag", "--delete", tag)
    run("git", "tag", "v2026.12.05.1")
    run("git", "tag", "unrelated-9.9")
    # Builds the wheel from the unpacked sdist, which has no Git metadata.
    run("uv", "build", "--quiet", "--out-dir", str(dist))

    (wheel,) = dist.glob("*.whl")
    (sdist,) = dist.glob("*.tar.gz")
    with zipfile.ZipFile(wheel) as archive:
        (name,) = [n for n in archive.namelist() if n.endswith(".dist-info/METADATA")]
        wheel_metadata = email.message_from_bytes(archive.read(name))
        assert {"sphinx_tracey/py.typed", "sphinx_tracey/static/tracey.css"} <= set(
            archive.namelist()
        )
        for name in ("tif-1.schema.json", "tif-2.schema.json"):
            assert (
                archive.read(f"sphinx_tracey/schemas/{name}")
                == (ROOT / "src/sphinx_tracey/schemas" / name).read_bytes()
            )
        for name in ("explorer.js", "explorer.css"):
            assert (
                archive.read(f"sphinx_tracey/static/{name}")
                == (ROOT / f"src/sphinx_tracey/static/{name}").read_bytes()
            )
        for path in ("schemas/vocabulary-1.schema.json", "vocabulary/builtin.yaml"):
            assert (
                archive.read(f"sphinx_tracey/{path}")
                == (ROOT / "src/sphinx_tracey" / path).read_bytes()
            )
        assert "Requires-Dist: uv" not in str(wheel_metadata)
        assert wheel_metadata["License-Expression"] == "MIT"
        (license_name,) = [
            n for n in archive.namelist() if n.endswith(".dist-info/licenses/LICENSE")
        ]
        assert archive.read(license_name) == (ROOT / "LICENSE").read_bytes()
        assert not any("branding/" in n for n in archive.namelist())
    with tarfile.open(sdist) as archive:
        (name,) = [n for n in archive.getnames() if re.fullmatch(r"[^/]+/PKG-INFO", n)]
        sdist_metadata = email.message_from_bytes(archive.extractfile(name).read())
        for schema in ("tif-1.schema.json", "tif-2.schema.json"):
            (schema_name,) = [
                n
                for n in archive.getnames()
                if n.endswith(f"/src/sphinx_tracey/schemas/{schema}")
            ]
            assert (
                archive.extractfile(schema_name).read()
                == (ROOT / "src/sphinx_tracey/schemas" / schema).read_bytes()
            )
        for name in ("explorer.js", "explorer.css"):
            (resource,) = [
                n
                for n in archive.getnames()
                if n.endswith(f"/src/sphinx_tracey/static/{name}")
            ]
            assert (
                archive.extractfile(resource).read()
                == (ROOT / f"src/sphinx_tracey/static/{name}").read_bytes()
            )
        for path in ("schemas/vocabulary-1.schema.json", "vocabulary/builtin.yaml"):
            (name,) = [
                n
                for n in archive.getnames()
                if n.endswith(f"/src/sphinx_tracey/{path}")
            ]
            assert (
                archive.extractfile(name).read()
                == (ROOT / "src/sphinx_tracey" / path).read_bytes()
            )
        assert sdist_metadata["License-Expression"] == "MIT"
        for path in (
            "LICENSE",
            "docs/_static/branding/LICENSE.md",
            "docs/_static/branding/sphinx-tracey-favicon.ico.license",
            "docs/_pdf/hermesbaby-license.txt",
            "docs/04-verification-and-assurance/03-technical-feasibility/_listings/historical/LICENSE",
        ):
            (license_name,) = [
                n for n in archive.getnames() if n.partition("/")[2] == path
            ]
            assert (
                archive.extractfile(license_name).read() == (ROOT / path).read_bytes()
            )
        for example in (ROOT / "examples/vocabularies").glob("*.yaml"):
            (name,) = [
                n
                for n in archive.getnames()
                if n.endswith(f"/examples/vocabularies/{example.name}")
            ]
            assert archive.extractfile(name).read() == example.read_bytes()
    assert wheel_metadata["Version"] == sdist_metadata["Version"] == "2026.12.5.1"

    # A commit after the release has a development version.
    (clone / "README.md").write_text("changed", encoding="utf-8")
    identity = ("-c", "user.name=test", "-c", "user.email=test@example.org")
    run("git", *identity, "commit", "--quiet", "--all", "--message", "next")
    run("uv", "build", "--quiet", "--wheel", "--out-dir", str(tmp_path / "next"))
    (wheel,) = (tmp_path / "next").glob("*.whl")
    assert "-2026.12.5.2.dev1+g" in wheel.name
