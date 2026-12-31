"""Verify that CI omits only checks that a change cannot affect (REQ-040, TST-29)."""

from __future__ import annotations

import importlib.util
import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("ci_scope", ROOT / "tools/ci_scope.py")
ci_scope = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ci_scope)

EVERYTHING = {
    "tests": "full",
    "documentation": "true",
    "performance": "true",
    "extension": "true",
}


def workflow(name):
    text = (ROOT / ".github/workflows" / name).read_text(encoding="utf-8")
    return yaml.load(text, Loader=yaml.BaseLoader)


@pytest.mark.parametrize(
    ("paths", "tests", "documentation", "performance"),
    [
        (["docs/index.md"], "documentation", True, False),
        (["docs/_pdf/layout.py", "docs/conf.py"], "documentation", True, False),
        (["README.md", "CONTRIBUTING.md"], "documentation", False, False),
        (["tests/unit/test_syntax.py"], "representative", False, False),
        (["docs/index.md", "tests/unit/test_syntax.py"], "representative", True, False),
        (["src/sphinx_tracey/parser.py"], "representative", True, True),
        (
            ["docs/index.md", "src/sphinx_tracey/parser.py"],
            "representative",
            True,
            True,
        ),
        (["uv.lock"], "full", True, True),
        (["pyproject.toml"], "full", True, True),
        (["requirements-dogfood.txt"], "full", True, False),
        (["src/sphinx_tracey/parser.py", "uv.lock"], "full", True, True),
        (["tools/benchmark.py"], "representative", False, True),
        (["tools/check_pdf.py"], "representative", True, False),
        (["examples/vocabularies/safety.yaml"], "representative", True, False),
        ([".github/workflows/implementation.yml"], "full", True, True),
        (["LICENSE"], "representative", False, False),
        (["some/new/file.xyz"], "representative", False, False),
    ],
)
def test_scope_follows_the_affected_files(paths, tests, documentation, performance):
    assert ci_scope.scope(paths) == {
        "tests": tests,
        "documentation": str(documentation).lower(),
        "performance": str(performance).lower(),
        "extension": "false",
    }


@pytest.mark.parametrize(
    "path",
    [
        "editors/vscode/src/core/syntax.ts",
        "editors/vscode/test/grammar.expected.json",
        "editors/vscode/README.md",
        ".github/workflows/vscode-extension.yml",
    ],
)
def test_scope_includes_the_extension(path):
    """TST-57 (REQ-071): changes of the extension run its own tests as well."""
    selection = ci_scope.scope([path])
    assert selection["extension"] == "true"
    assert selection["tests"] == "representative"
    assert selection["performance"] == "false"


def test_unknown_changes_require_everything():
    assert ci_scope.scope([]) == EVERYTHING
    assert ci_scope.scope(None) == EVERYTHING


@pytest.mark.parametrize("base", ["", "0" * 40, "f" * 40, "--output=x"])
def test_unusable_base_requires_everything(base, tmp_path):
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    assert ci_scope.changed_paths(base, tmp_path) is None


def test_renamed_and_deleted_files_count_with_their_old_name(tmp_path):
    def git(*args):
        return subprocess.run(
            ["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", *args],
            cwd=tmp_path,
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()

    git("init", "-q")
    (tmp_path / "src").mkdir()
    (tmp_path / "src/module ä.py").write_text("x = 1\n" * 20, encoding="utf-8")
    git("add", ".")
    git("commit", "-qm", "base")
    base = git("rev-parse", "HEAD")
    (tmp_path / "docs").mkdir()
    git("mv", "src/module ä.py", "docs/module.py")
    git("commit", "-qm", "move")
    assert set(ci_scope.changed_paths(base, tmp_path)) == {
        "src/module ä.py",
        "docs/module.py",
    }


def test_each_change_is_checked_once():
    ci = workflow("ci.yml")
    assert set(ci["on"]) == {"pull_request", "push", "schedule", "workflow_dispatch"}
    assert ci["on"]["push"] == {"branches": ["main"]}
    # A path filter would leave a required check pending forever.
    assert not ci["on"]["pull_request"]
    for name in (
        "implementation",
        "docs",
        "markdown-lint",
        "python-lint",
        "vscode-extension",
    ):
        assert set(workflow(f"{name}.yml")["on"]) <= {
            "workflow_call",
            "workflow_dispatch",
        }


def test_nightly_run_is_complete_and_separate():
    ci = workflow("ci.yml")
    (nightly,) = ci["on"]["schedule"]
    assert len(nightly["cron"].split()[2:]) == 3
    assert nightly["cron"].split()[2:] == ["*", "*", "*"]
    # A scheduled run has no earlier revision, which selects every check.
    assert ci_scope.scope(ci_scope.changed_paths("")) == EVERYTHING
    # It must not cancel the integration check of the same revision.
    assert "github.event_name" in ci["concurrency"]["group"]


def test_performance_is_not_measured_for_pull_requests():
    call = workflow("ci.yml")["jobs"]["implementation"]["with"]
    assert call["performance"] == (
        "${{ github.event_name != 'pull_request'"
        " && needs.scope.outputs.performance == 'true' }}"
    )
    job = workflow("implementation.yml")["jobs"]["reference-performance"]
    assert job["if"] == "inputs.performance"


def test_required_result_covers_every_job():
    jobs = workflow("ci.yml")["jobs"]
    result = jobs["result"]
    assert result["name"] == "CI result"
    assert result["if"] == "always()"
    assert set(result["needs"]) == set(jobs) - {"result"}
    assert "check_ci_result.py" in result["steps"][-1]["run"]


def test_release_is_never_reduced():
    release = workflow("release.yml")["jobs"]
    assert release["test"]["with"] == {"release": "true"}
    for trigger in ("workflow_call", "workflow_dispatch"):
        inputs = workflow("implementation.yml")["on"][trigger]["inputs"]
        assert inputs["tests"]["default"] == "full"
        assert inputs["performance"]["default"] == "true"


def test_every_job_has_a_time_limit():
    for path in (ROOT / ".github/workflows").glob("*.yml"):
        for name, job in workflow(path.name)["jobs"].items():
            if "uses" not in job:
                assert int(job["timeout-minutes"]) <= 35, (path.name, name)


def test_repository_paths_leave_room_for_windows():
    # Documentation changes do not run on Windows. Its path limit is 260 characters.
    paths = subprocess.run(
        ["git", "ls-files", "-z"], cwd=ROOT, check=True, capture_output=True
    ).stdout.split(b"\0")
    assert max(len(path.decode()) for path in paths) <= 130


@pytest.mark.parametrize(
    ("results", "accepted"),
    [
        ({"scope": "success", "implementation": "success"}, True),
        (
            {
                "scope": "success",
                "implementation": "success",
                "documentation": "skipped",
            },
            True,
        ),
        (
            {
                "scope": "success",
                "implementation": "success",
                "vscode-extension": "skipped",
            },
            True,
        ),
        (
            {
                "scope": "success",
                "implementation": "success",
                "vscode-extension": "failure",
            },
            False,
        ),
        ({"scope": "success", "implementation": "failure"}, False),
        ({"scope": "success", "implementation": "cancelled"}, False),
        ({"scope": "success", "implementation": "skipped"}, False),
        ({"scope": "failure", "implementation": "skipped"}, False),
        ({"scope": "success"}, False),
        ({}, False),
    ],
)
def test_result_accepts_only_intended_omissions(results, accepted):
    spec = importlib.util.spec_from_file_location(
        "check_ci_result", ROOT / "tools/check_ci_result.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    needs = {
        name: {"result": result, "outputs": {}} for name, result in results.items()
    }
    if "scope" in needs:
        needs["scope"]["outputs"] = {"documentation": "false", "extension": "false"}
    assert (module.failures(needs, "pull_request") == []) is accepted
    if "documentation" in needs:
        needs["scope"]["outputs"] = {"documentation": "true"}
        assert module.failures(needs, "pull_request") != []
        # Documentation Pages builds the documentation of the default branch.
        assert module.failures(needs, "push") == []


def test_result_requires_the_selected_extension_check():
    """TST-57 (REQ-071): a selected check of the extension cannot be omitted."""
    spec = importlib.util.spec_from_file_location(
        "check_ci_result", ROOT / "tools/check_ci_result.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    needs = {
        "scope": {"result": "success", "outputs": {"extension": "true"}},
        "implementation": {"result": "success", "outputs": {}},
        "vscode-extension": {"result": "skipped", "outputs": {}},
    }
    for event in ("pull_request", "push"):
        assert module.failures(needs, event) == ["vscode-extension: skipped"]
