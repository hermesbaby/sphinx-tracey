"""Verify the Python versions and locked stacks of the CI (REQ-040, TST-29)."""

from __future__ import annotations

import json
import re
import tomllib
from pathlib import Path

import pytest
import yaml
from packaging.markers import Marker
from packaging.version import Version

ROOT = Path(__file__).resolve().parents[2]
PRIMARY = "3.14"
SUPPORTED = ["3.12", "3.13", "3.14"]
#: These jobs check an older stack that has no release for the primary version.
OLDER_STACKS = {"native-adapter-compatibility", "hermesbaby-i18n"}


def workflow(name):
    text = (ROOT / ".github/workflows" / name).read_text(encoding="utf-8")
    return yaml.load(text, Loader=yaml.BaseLoader)


def selected(value):
    """Return the matrix values for the complete tests and for documentation."""
    if isinstance(value, list):
        return value, value
    match = re.fullmatch(
        r"\$\{\{ fromJSON\(inputs\.tests == 'documentation'"
        r" && '(\[.*\])' \|\| '(\[.*\])'\) \}\}",
        value,
    )
    return json.loads(match[2]), json.loads(match[1])


def python_versions(job):
    return [
        step["with"]["python-version"]
        for step in job["steps"]
        if step.get("uses", "").startswith("actions/setup-python@")
    ]


@pytest.mark.parametrize("name", ["test", "installed-distributions"])
def test_full_matrix_covers_every_supported_python(name):
    job = workflow("implementation.yml")["jobs"][name]
    matrix = job["strategy"]["matrix"]
    systems, reduced_systems = selected(matrix["os"])
    versions, reduced_versions = selected(matrix["python"])
    assert systems == ["ubuntu-latest", "windows-latest"]
    assert versions == SUPPORTED
    if name == "test":
        assert (reduced_systems, reduced_versions) == (["ubuntu-latest"], [PRIMARY])
    assert job["env"] == {"UV_PYTHON": "${{ matrix.python }}"}
    assert python_versions(job) == ["${{ matrix.python }}"]


def test_platform_omissions_are_compared_for_every_supported_python():
    job = workflow("implementation.yml")["jobs"]["complementary-execution"]
    assert job["strategy"]["matrix"] == {"python": SUPPORTED}
    command = job["steps"][-1]["run"]
    for system in ("ubuntu", "windows"):
        assert (
            f"integrated-tests-{system}-latest-python-${{{{ matrix.python }}}}/"
            in command
        )


def test_own_build_uses_the_primary_python():
    versions = {}
    for path in (ROOT / ".github/workflows").glob("*.yml"):
        for name, job in workflow(path.name)["jobs"].items():
            for version in python_versions(job) if "steps" in job else ():
                versions[path.name, name] = version
    fixed = {key: value for key, value in versions.items() if "matrix" not in value}
    older = {key for key in fixed if key[1] in OLDER_STACKS}
    assert {fixed.pop(key) for key in older} == {"3.12"}
    assert {"docs.yml", "release.yml", "python-lint.yml"} <= {key[0] for key in fixed}
    assert set(fixed.values()) == {PRIMARY}, fixed


@pytest.mark.parametrize("python", SUPPORTED)
def test_locked_docutils(python):
    lock = tomllib.loads((ROOT / "uv.lock").read_text(encoding="utf-8"))
    environment = {"python_version": python, "python_full_version": f"{python}.0"}
    selected = [
        Version(package["version"])
        for package in lock["package"]
        if package["name"] == "docutils"
        and any(
            Marker(marker).evaluate(environment)
            for marker in package.get("resolution-markers", ["python_version > '3'"])
        )
    ]
    assert len(selected) == 1
    # RF-020: only the last Sphinx release for Python 3.12 excludes the fix.
    assert (selected[0] >= Version("0.23.1")) == (python != "3.12")
