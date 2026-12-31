"""Verify the release gates of the VS Code extension (REQ-073, TST-58)."""

from __future__ import annotations

import copy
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

    def commit(self, version, *, lock=None, notes="Text.", name="tracey"):
        directory = self.root / "editors/vscode"
        directory.mkdir(parents=True, exist_ok=True)
        package = {"name": name, "publisher": "hermesbaby", "version": version}
        locked = lock or version
        contents = {
            "package.json": json.dumps(package),
            "package-lock.json": json.dumps(
                {"version": locked, "packages": {"": {"version": locked}}}
            ),
            "CHANGELOG.md": f"# Changelog\n\n## {version}\n\n{notes}\n\n## 0.0.1\n\nOld.\n",
        }
        for file, text in contents.items():
            (directory / file).write_text(text, encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", version)

    def tag(self, version):
        self.git("tag", f"vscode-v{version}")
        return f"vscode-v{version}"


@pytest.fixture
def repository(tmp_path):
    return Repository(tmp_path)


def test_valid_releases(repository):
    """TST-58 (REQ-073): increasing versions on main, beside the package tags."""
    repository.commit("0.2.0")
    repository.git("tag", "v2026.12.31.1")
    assert release.validate(repository.tag("0.2.0"), "main", repository.root) == "0.2.0"
    repository.commit("0.10.0")
    assert (
        release.validate(repository.tag("0.10.0"), "main", repository.root) == "0.10.0"
    )
    assert release.notes(repository.root, "0.10.0") == "Text."


@pytest.mark.parametrize(
    ("options", "tag", "message"),
    [
        ({}, "v0.2.0", "does not begin"),
        ({}, "vscode-v0.2", "no version"),
        ({}, "vscode-v0.2.0-beta", "no version"),
        ({}, "vscode-v00.2.0", "no version"),
        ({}, "vscode-v0.2.1", "does not match"),
        ({"lock": "0.1.9"}, "vscode-v0.2.0", "package-lock"),
        ({"notes": ""}, "vscode-v0.2.0", "CHANGELOG"),
        ({"name": "other"}, "vscode-v0.2.0", "publisher or name"),
        ({}, "vscode-v0.2.0", "cannot verify"),  # the tag does not exist
    ],
)
def test_invalid_release_is_rejected(repository, options, tag, message):
    """TST-58 (REQ-073): tag, version, lock, notes and identity must agree."""
    repository.commit("0.2.0", **options)
    with pytest.raises(release.ReleaseError, match=message):
        release.validate(tag, "main", repository.root)


def test_release_outside_of_main_is_rejected(repository):
    """TST-58 (REQ-073): only a commit that is reachable from main is released."""
    repository.commit("0.2.0")
    repository.git("switch", "-q", "-c", "feature")
    repository.commit("0.4.0")
    with pytest.raises(release.ReleaseError, match="not reachable"):
        release.validate(repository.tag("0.4.0"), "main", repository.root)


def test_other_commit_and_older_version_are_rejected(repository):
    """TST-58 (REQ-073): the tag is checked out and newer than every other tag."""
    repository.commit("0.4.0")
    repository.tag("0.4.0")
    repository.commit("0.2.0")
    with pytest.raises(release.ReleaseError, match="not newer"):
        release.validate(repository.tag("0.2.0"), "main", repository.root)
    repository.commit("0.2.0", notes="Changed.")
    with pytest.raises(release.ReleaseError, match="not the checked-out commit"):
        release.validate("vscode-v0.2.0", "main", repository.root)


def test_declared_version_can_be_released():
    """TST-58 (REQ-073): the files of the extension always describe a release."""
    version = release.declared_version(ROOT)
    assert release.notes(ROOT, version)
    assert not release.is_preview("0.2.1")
    assert release.is_preview("0.3.0")
    script = (ROOT / "editors/vscode/scripts/package.mjs").read_text(encoding="utf-8")
    assert "split('.')[1]) % 2 === 1" in script


def test_tags_do_not_affect_the_package():
    """TST-58 (REQ-073): neither release reacts to the tags of the other one."""
    (package,) = workflow("release.yml")["on"]["push"]["tags"]
    (extension,) = workflow("vscode-release.yml")["on"]["push"]["tags"]

    def matches(pattern, tag):
        # GitHub: "." is literal, "+" repeats the preceding set.
        return re.fullmatch(pattern.replace(".", r"\."), tag) is not None

    assert matches(package, "v2026.12.31.1") and matches(extension, "vscode-v0.2.0")
    assert not matches(package, "vscode-v0.2.0")
    assert not matches(extension, "v2026.12.31.1")
    settings = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    command = settings["tool"]["setuptools_scm"]["scm"]["git"]["describe_command"]
    pattern = command.split("--match ")[1]
    assert fnmatch.fnmatchcase("v2026.12.31.1", pattern)
    assert not fnmatch.fnmatchcase("vscode-v0.2.0", pattern)


def test_only_the_approved_tested_package_is_published():
    """TST-58 (REQ-073): approval, short-lived credential and minimal authority."""
    definition = workflow("vscode-release.yml")
    assert set(definition["on"]) == {"push"}
    assert definition["permissions"] == {"contents": "read"}
    jobs = definition["jobs"]
    assert jobs["expectations"]["needs"] == jobs["test"]["needs"] == "validate"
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
