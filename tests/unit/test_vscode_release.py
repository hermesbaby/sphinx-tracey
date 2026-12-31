"""Verify the release gates of the VS Code extension (REQ-073, TST-58)."""

from __future__ import annotations

import copy
import datetime as dt
import fnmatch
import importlib.util
import json
import re
import subprocess
import tomllib
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / f"tools/{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def workflow(name):
    text = (ROOT / ".github/workflows" / name).read_text(encoding="utf-8")
    return yaml.load(text, Loader=yaml.BaseLoader)


release = load("vscode_release")
chronver = release.chronver


class Repository:
    """A repository that contains a minimal extension."""

    def __init__(self, root: Path):
        self.root = root
        self.git("init", "-q", "-b", "main")

    def git(self, *args):
        identity = ("-c", "user.name=t", "-c", "user.email=t@example.invalid")
        subprocess.run(
            ["git", *identity, *args], cwd=self.root, check=True, capture_output=True
        )

    def commit(self, message, *, version="0.0.0", name="tracey", path=None):
        directory = self.root / "editors/vscode"
        directory.mkdir(parents=True, exist_ok=True)
        package = {"name": name, "publisher": "hermesbaby", "version": version}
        (directory / "package.json").write_text(json.dumps(package), encoding="utf-8")
        file = self.root / (path or "editors/vscode/source.ts")
        file.write_text(message, encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message)

    def tag(self, tag):
        self.git("tag", tag)
        return tag


@pytest.fixture
def repository(tmp_path):
    return Repository(tmp_path)


@pytest.mark.parametrize(
    ("tag", "version"),
    [
        ("v2026.12.31.1", "2026.1231.1"),
        ("v2027.01.01.2", "2027.101.2"),
        ("v2027.01.05.3", "2027.105.3"),
        ("v2027.01.11.4", "2027.111.4"),
        ("v2027.10.01.10", "2027.1001.10"),
        ("v2027.11.01.11", "2027.1101.11"),
    ],
)
def test_marketplace_version(tag, version):
    """TST-58 (REQ-073): three numbers without leading zeros."""
    result = release.marketplace_version(chronver.Release.parse(tag))
    assert result == version
    assert re.fullmatch(r"(0|[1-9]\d*)(\.(0|[1-9]\d*)){2}", result)


def test_versions_are_unique_and_follow_the_calendar():
    """TST-58 (REQ-073): a later date never has a lower or an equal version."""
    first = dt.date(2026, 12, 1)
    versions = [
        tuple(
            map(
                int,
                release.marketplace_version(
                    chronver.Release(first + dt.timedelta(days=day), day + 1)
                ).split("."),
            )
        )
        for day in range(3 * 366)
    ]
    assert versions == sorted(versions)
    assert len({version[:2] for version in versions}) == len(versions)


def test_valid_releases(repository):
    """TST-58 (REQ-073): an own sequence on main, beside the package tags."""
    repository.commit("Add the extension")
    repository.tag("v2026.12.24.1")
    repository.tag("v2026.12.25.2")
    tag = repository.tag("vscode-v2026.12.25.1")
    assert release.validate(tag, "main", repository.root) == "2026.1225.1"
    # The tags of the extension do not disturb the sequence of the package.
    assert (
        chronver.validate_release("v2026.12.25.2", "main", repository.root).counter == 2
    )
    repository.commit("Show more")
    tag = repository.tag("vscode-v2026.12.26.2")
    assert release.validate(tag, "main", repository.root) == "2026.1226.2"


@pytest.mark.parametrize(
    ("options", "tag", "message"),
    [
        ({}, "v2026.12.25.1", "does not begin"),
        ({}, "vscode-v2026.1225.1", "does not match"),
        ({}, "vscode-v2026.12.25", "does not match"),
        ({}, "vscode-v2026.02.30.1", "no real calendar date"),
        ({}, "vscode-v2026.12.25.2", "contiguous"),
        ({}, "vscode-v2999.01.01.1", "in the future"),
        ({"version": "2026.1225.1"}, "vscode-v2026.12.25.1", "the tag determines"),
        ({"name": "other"}, "vscode-v2026.12.25.1", "publisher or name"),
    ],
)
def test_invalid_release_is_rejected(repository, options, tag, message):
    """TST-58 (REQ-073): the tag follows ChronVer and is the only version."""
    repository.commit("Add the extension", **options)
    repository.tag(tag)
    with pytest.raises(chronver.ChronVerError, match=message):
        release.validate(tag, "main", repository.root)


def test_unsuitable_commit_is_rejected(repository):
    """TST-58 (REQ-073): the tag exists, is checked out and is on main."""
    repository.commit("Add the extension")
    with pytest.raises(chronver.ChronVerError, match="cannot verify"):
        release.validate("vscode-v2026.12.25.1", "main", repository.root)
    tag = repository.tag("vscode-v2026.12.25.1")
    repository.git("switch", "-q", "-c", "feature")
    repository.commit("Side")
    with pytest.raises(chronver.ChronVerError, match="not the checked-out commit"):
        release.validate(tag, "main", repository.root)
    tag = repository.tag("vscode-v2026.12.26.2")
    with pytest.raises(chronver.ChronVerError, match="not reachable"):
        release.validate(tag, "main", repository.root)


def test_release_notes(repository):
    """TST-58 (REQ-073): changes of the extension since its previous release."""
    repository.commit("Add the extension")
    repository.commit("Change the package", path="parser.py")
    first = repository.tag("vscode-v2026.12.25.1")
    assert release.notes(first, repository.root) == "- Add the extension"
    repository.commit("Show more")
    repository.tag("v2026.12.26.1")
    repository.commit("Show everything")
    second = repository.tag("vscode-v2026.12.26.2")
    expected = "- Show everything\n- Show more"
    assert release.notes(second, repository.root) == expected
    # A repeated release has the same notes, also after a later one.
    assert release.notes(first, repository.root) == "- Add the extension"
    repository.commit("Change the package again", path="parser.py")
    third = repository.tag("vscode-v2026.12.26.3")
    assert release.notes(third, repository.root).startswith("- No changes")


def test_next_tag_has_the_prefix():
    """TST-58 (REQ-073): the counters of both products are independent."""
    tags = ["v2026.12.24.1", "v2026.12.25.2", "vscode-v2026.12.25.1"]
    today = dt.date(2026, 12, 27)
    for prefix, expected in (("", "v2026.12.27.3"), ("vscode-", "v2026.12.27.2")):
        own = chronver.without_prefix(tags, prefix)
        assert chronver.next_release(own, today).tag == expected


def test_sources_contain_no_version():
    """TST-58 (REQ-073): the repository never competes with the release tag."""
    release.check_sources(ROOT)
    lock = json.loads(
        (ROOT / "editors/vscode/package-lock.json").read_text(encoding="utf-8")
    )
    assert lock["version"] == lock["packages"][""]["version"] == "0.0.0"


def test_tags_do_not_affect_the_package():
    """TST-58 (REQ-073): neither release reacts to the tags of the other one."""
    (package,) = workflow("release.yml")["on"]["push"]["tags"]
    (extension,) = workflow("vscode-release.yml")["on"]["push"]["tags"]

    def matches(pattern, tag):
        # GitHub: "." is literal, "+" repeats the preceding set.
        return re.fullmatch(pattern.replace(".", r"\."), tag) is not None

    assert matches(package, "v2026.12.31.1") and matches(
        extension, "vscode-v2026.12.31.1"
    )
    assert not matches(package, "vscode-v2026.12.31.1")
    assert not matches(extension, "v2026.12.31.1")
    settings = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    command = settings["tool"]["setuptools_scm"]["scm"]["git"]["describe_command"]
    pattern = command.split("--match ")[1]
    assert fnmatch.fnmatchcase("v2026.12.31.1", pattern)
    assert not fnmatch.fnmatchcase("vscode-v2026.12.31.1", pattern)


def test_only_the_approved_tested_package_is_published():
    """TST-58 (REQ-073): approval, short-lived credential and minimal authority."""
    definition = workflow("vscode-release.yml")
    assert set(definition["on"]) == {"push"}
    assert definition["permissions"] == {"contents": "read"}
    jobs = definition["jobs"]
    assert jobs["expectations"]["needs"] == jobs["test"]["needs"] == "validate"
    assert jobs["test"]["with"] == {"version": "${{ needs.validate.outputs.version }}"}
    steps = workflow("vscode-extension.yml")["jobs"]["test"]["steps"]
    commands = [step.get("run", "") for step in steps]
    stamp = next(i for i, run in enumerate(commands) if "npm version" in run)
    assert steps[stamp]["if"] == "inputs.version != ''"
    assert stamp < commands.index("npm test") < commands.index("npm run package")
    publish = jobs["publish"]
    assert set(publish["needs"]) == {"validate", "expectations", "test"}
    assert publish["environment"] == "vscode-marketplace"
    assert publish["permissions"] == {"contents": "read", "id-token": "write"}
    assert "always()" not in json.dumps(definition)
    runs = [step.get("run", "") for step in publish["steps"]]
    verified = next(i for i, run in enumerate(runs) if "sha256sum --check" in run)
    published = next(i for i, run in enumerate(runs) if "vsce publish" in run)
    assert verified < published
    assert "--oidc" in runs[published] and "--packagePath" in runs[published]
    # Nothing between the tests and the publication builds the package again.
    assert not any("package" in run and "npm run" in run for run in runs)
    assert "npm ci --ignore-scripts" in runs
    assert "secrets." not in json.dumps(definition)
    for name, job in jobs.items():
        if name != "publish":
            assert "id-token" not in job.get("permissions", {})
            assert "environment" not in job
    assert set(jobs["github-release"]["needs"]) == {"validate", "publish"}
    assert "--latest=false" in jobs["github-release"]["steps"][-1]["run"]
    for path in (ROOT / ".github/workflows").glob("*.yml"):
        if path.name != "vscode-release.yml":
            assert "vsce publish" not in path.read_text(encoding="utf-8")


def test_marketplace_environment_is_protected():
    """TST-58 (REQ-073): the preflight checks the environment of this release."""
    controls = load("check_release_controls")
    configuration = {
        "/rulesets": [{"id": 1, "target": "tag", "enforcement": "active"}],
        "/rulesets/1": {
            "conditions": {"ref_name": {"include": ["refs/tags/v*"], "exclude": []}},
            "rules": [{"type": kind} for kind in ("creation", "update", "deletion")],
        },
        "/environments/vscode-marketplace": {
            "name": "vscode-marketplace",
            "deployment_branch_policy": {"custom_branch_policies": True},
            "protection_rules": [
                {"type": "required_reviewers", "reviewers": [{"id": 1}]}
            ],
        },
        "/environments/vscode-marketplace/deployment-branch-policies": {
            "total_count": 1,
            "branch_policies": [{"type": "tag", "name": "vscode-v*"}],
        },
    }
    arguments = ("vscode-marketplace", "vscode-v*")
    controls.validate_controls(configuration.__getitem__, *arguments)
    unprotected = copy.deepcopy(configuration)
    unprotected["/environments/vscode-marketplace"]["protection_rules"] = []
    wrong_tags = copy.deepcopy(configuration)
    policies = "/environments/vscode-marketplace/deployment-branch-policies"
    wrong_tags[policies]["branch_policies"][0]["name"] = "v*"
    for candidate in (unprotected, wrong_tags):
        with pytest.raises(ValueError, match="vscode-marketplace"):
            controls.validate_controls(candidate.__getitem__, *arguments)
    step = workflow("vscode-release.yml")["jobs"]["validate"]["steps"][-1]
    assert '--environment vscode-marketplace --tags "vscode-v*"' in step["run"]
