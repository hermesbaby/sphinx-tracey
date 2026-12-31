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


def selected(value, tests):
    """Evaluate a matrix value for the selected extent of the *tests*."""
    if isinstance(value, list):
        return value
    match = re.fullmatch(
        r"\$\{\{ fromJSON\(inputs\.tests == '(\w+)'"
        r" && '(\[.*\])' \|\| '(\[.*\])'\) \}\}",
        value,
    )
    return json.loads(match[2] if tests == match[1] else match[3])


def combinations(job, tests):
    """Return the (system, version) pairs, as GitHub expands the matrix."""
    matrix = {key: selected(v, tests) for key, v in job["strategy"]["matrix"].items()}
    return {
        (system, version)
        for system in matrix["os"]
        for version in matrix["python"]
        if not any(
            rule.items() <= {"os": system, "python": version}.items()
            for rule in matrix.get("exclude", ())
        )
    }


def python_versions(job):
    return [
        step["with"]["python-version"]
        for step in job["steps"]
        if step.get("uses", "").startswith("actions/setup-python@")
    ]


@pytest.mark.parametrize("name", ["test", "installed-distributions"])
def test_full_matrix_covers_every_supported_python(name):
    job = workflow("implementation.yml")["jobs"][name]
    assert combinations(job, "full") == {
        (system, version)
        for system in ("ubuntu-latest", "windows-latest")
        for version in SUPPORTED
    }
    # Both locked dependency stacks and both platforms remain represented.
    assert combinations(job, "representative") == {
        ("ubuntu-latest", SUPPORTED[0]),
        ("ubuntu-latest", PRIMARY),
        ("windows-latest", PRIMARY),
    }
    if name == "test":
        assert combinations(job, "documentation") == {("ubuntu-latest", PRIMARY)}
    assert job["env"] == {"UV_PYTHON": "${{ matrix.python }}"}
    assert python_versions(job) == ["${{ matrix.python }}"]


def test_platform_omissions_are_compared_for_every_python_on_both_platforms():
    jobs = workflow("implementation.yml")["jobs"]
    job = jobs["complementary-execution"]
    for tests, expected in (("full", SUPPORTED), ("representative", [PRIMARY])):
        assert selected(job["strategy"]["matrix"]["python"], tests) == expected
        cells = combinations(jobs["test"], tests)
        assert expected == [
            version
            for version in SUPPORTED
            if {("ubuntu-latest", version), ("windows-latest", version)} <= cells
        ]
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
