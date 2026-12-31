"""Verify the publication gates and fail-closed checks (REQ-039, TST-30)."""

from __future__ import annotations

import copy
import importlib.util
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location(
    "release_controls", ROOT / "tools/check_release_controls.py"
)
controls = importlib.util.module_from_spec(spec)
spec.loader.exec_module(controls)


@pytest.fixture
def configuration():
    return {
        "/rulesets": [{"id": 1, "target": "tag", "enforcement": "active"}],
        "/rulesets/1": {
            "conditions": {"ref_name": {"include": ["refs/tags/v*"], "exclude": []}},
            "rules": [{"type": kind} for kind in ("creation", "update", "deletion")],
        },
        "/environments/pypi": {
            "name": "pypi",
            "deployment_branch_policy": {"custom_branch_policies": True},
            "protection_rules": [
                {"type": "required_reviewers", "reviewers": [{"id": 1}]}
            ],
        },
        "/environments/pypi/deployment-branch-policies": {
            "total_count": 1,
            "branch_policies": [{"type": "tag", "name": "v*"}],
        },
    }


def test_visible_protection_required(configuration):
    controls.validate_controls(configuration.__getitem__)
    for key in configuration:
        missing = copy.deepcopy(configuration)
        del missing[key]
        with pytest.raises((KeyError, ValueError)):
            controls.validate_controls(missing.__getitem__)


def test_unsafe_security_settings_rejected(configuration):
    mutations = [
        ("/rulesets", [{"id": 1, "target": "branch", "enforcement": "active"}]),
        ("/rulesets", [{"id": 1, "target": "tag", "enforcement": "evaluate"}]),
        (
            "/rulesets/1",
            {
                "conditions": {
                    "ref_name": {
                        "include": ["refs/tags/v*"],
                        "exclude": ["refs/tags/v1*"],
                    }
                },
                "rules": configuration["/rulesets/1"]["rules"],
            },
        ),
        (
            "/rulesets/1",
            {
                "conditions": configuration["/rulesets/1"]["conditions"],
                "rules": [{"type": "creation"}],
            },
        ),
        ("/environments/pypi", {"name": "pypi", "deployment_branch_policy": None}),
        (
            "/environments/pypi",
            {
                "name": "pypi",
                "deployment_branch_policy": {"custom_branch_policies": True},
                "protection_rules": [],
            },
        ),
        (
            "/environments/pypi/deployment-branch-policies",
            {"total_count": 1, "branch_policies": [{"type": "branch", "name": "main"}]},
        ),
        (
            "/environments/pypi/deployment-branch-policies",
            {"total_count": 2, "branch_policies": [{"type": "tag", "name": "v*"}]},
        ),
    ]
    for key, value in mutations:
        candidate = {**configuration, key: value}
        with pytest.raises(ValueError):
            controls.validate_controls(candidate.__getitem__)


def test_only_validated_successful_tag_can_publish():
    # BaseLoader preserves the GitHub Actions 'on' key rather than YAML 1.1 bool.
    release = yaml.load(
        (ROOT / ".github/workflows/release.yml").read_text(), Loader=yaml.BaseLoader
    )
    assert release["on"] == {"push": {"tags": ["v[0-9]+.[0-9]+.[0-9]+.[0-9]+"]}}
    assert release["permissions"] == {"contents": "read"}
    jobs = release["jobs"]
    assert jobs["test"]["needs"] == jobs["documentation"]["needs"] == "validate"
    assert set(jobs["build"]["needs"]) == {"validate", "test", "documentation"}
    assert jobs["publish"]["needs"] == "build"
    assert jobs["publish"]["if"] == (
        "github.event_name == 'push' && github.ref_type == 'tag' && needs.build.result == 'success'"
    )
    assert jobs["publish"]["environment"] == "pypi"
    assert jobs["publish"]["permissions"] == {"id-token": "write"}
    assert all(
        "id-token" not in job.get("permissions", {})
        for name, job in jobs.items()
        if name != "publish"
    )
    assert all("always()" not in jobs[name].get("if", "") for name in jobs)
    assert any(
        "check_release_controls.py" in step.get("run", "")
        for step in jobs["validate"]["steps"]
    )
    build_steps = jobs["build"]["steps"]
    assert any("build_release_bundle.py" in step.get("run", "") for step in build_steps)
    publish_steps = jobs["publish"]["steps"]
    verification = next(
        i
        for i, step in enumerate(publish_steps)
        if "sha256sum --check --strict" in step.get("run", "")
    )
    publication = next(
        i
        for i, step in enumerate(publish_steps)
        if "uv publish --trusted-publishing always" in step.get("run", "")
    )
    recheck = next(
        i
        for i, step in enumerate(publish_steps)
        if "dist/check_release_controls.py" in step.get("run", "")
    )
    assert verification < recheck < publication
    for workflow in (ROOT / ".github/workflows").glob("*.yml"):
        if workflow.name != "release.yml":
            assert "uv publish" not in workflow.read_text()
    ordinary = yaml.load(
        (ROOT / ".github/workflows/implementation.yml").read_text(),
        Loader=yaml.BaseLoader,
    )
    assert ordinary["jobs"]["release-dry-run"]["if"] == (
        "github.ref_type != 'tag' && inputs.tests != 'documentation'"
    )
    assert "environment" not in ordinary["jobs"]["release-dry-run"]
    assert "permissions" not in ordinary["jobs"]["release-dry-run"]


def test_manual_preflight_cannot_publish():
    preflight = yaml.load(
        (ROOT / ".github/workflows/release-controls.yml").read_text(),
        Loader=yaml.BaseLoader,
    )
    assert set(preflight["on"]) == {"workflow_dispatch"}
    assert preflight["permissions"] == {"contents": "read"}
    (job,) = preflight["jobs"].values()
    assert not {"environment", "permissions", "secrets", "continue-on-error"} & set(job)
    checkout, check = job["steps"]
    assert checkout["with"] == {"persist-credentials": "false"}
    assert check["run"] == (
        'python3 tools/check_release_controls.py "$GITHUB_REPOSITORY"'
    )
    assert "continue-on-error" not in check
