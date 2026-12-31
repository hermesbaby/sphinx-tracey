"""Controls for the execution-evidence gate, separate from static trace coverage."""

import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

SPEC = importlib.util.spec_from_file_location(
    "check_test_evidence",
    Path(__file__).resolve().parents[2] / "tools" / "check_test_evidence.py",
)
assert SPEC is not None and SPEC.loader is not None
evidence = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(evidence)


def xml(tmp_path, content):
    path = tmp_path / "report.xml"
    path.write_text(
        f"<testsuites><testsuite>{content}</testsuite></testsuites>", encoding="utf-8"
    )
    return path


def test_cited_passing_evidence_is_required(tmp_path):
    """TST-29 (REQ-040): passing execution evidence, not merely a declared trace."""
    report = xml(
        tmp_path,
        """<testcase classname="test_sample" name="test_one">
        <properties><property name="tracey.function" value="TST-01,REQ-001"/></properties>
        </testcase>""",
    )
    assert evidence.summarize(report, "linux", {"TST-01"})["failures"] == []
    assert evidence.summarize(report, "linux", {"TST-02"})["failures"]


def test_only_exact_platform_omission_is_accepted(tmp_path):
    """TST-29 (REQ-040): arbitrary skips and expected failures cannot pass."""
    allowed = xml(
        tmp_path,
        """<testcase classname="tests.integration.test_incremental" name="test_parallel">
        <skipped message="Sphinx builds serially on Windows"/></testcase>""",
    )
    assert evidence.summarize(allowed, "windows", set())["failures"] == []
    assert evidence.summarize(allowed, "linux", set())["failures"]
    bad = xml(
        tmp_path,
        """<testcase classname="tests.integration.test_incremental" name="test_parallel">
        <skipped message="xfail"/></testcase>""",
    )
    assert evidence.summarize(bad, "windows", set())["failures"]


def test_browser_job_must_actually_run_browser(tmp_path):
    """TST-53 (REQ-067): the separate real-browser witness cannot disappear."""
    report = xml(
        tmp_path, '<testcase classname="test_explorer" name="test_explorer_browser"/>'
    )
    assert evidence.summarize(report, "browser", set())["failures"] == []
    report = xml(tmp_path, '<testcase classname="test_explorer" name="test_other"/>')
    assert evidence.summarize(report, "browser", set())["failures"]


def test_collection_and_execution_must_match(tmp_path):
    """TST-29 (REQ-040): a missing collected subfixture cannot pass."""
    report = xml(
        tmp_path,
        """<testcase classname="test_sample" name="test_one">
        <properties><property name="tracey.nodeid" value="tests/test_sample.py::test_one"/></properties>
        </testcase>""",
    )
    assert (
        evidence.summarize(
            report, "windows", set(), ["tests/test_sample.py::test_one"]
        )["failures"]
        == []
    )
    assert evidence.summarize(
        report,
        "windows",
        set(),
        ["tests/test_sample.py::test_one", "tests/test_sample.py::test_two"],
    )["failures"]


def test_allowed_skip_needs_passing_complement():
    """TST-29 (REQ-040): the matching positive witness must actually execute."""
    spec = importlib.util.spec_from_file_location(
        "combined",
        Path(__file__).resolve().parents[2]
        / "tools"
        / "check_combined_test_evidence.py",
    )
    assert spec is not None and spec.loader is not None
    combined = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(combined)

    def report(profile, status):
        return {
            "profile": profile,
            "failures": [],
            "cases": [{"module": "test_sample", "name": "test_one", "status": status}],
        }

    assert (
        combined.compare(
            [
                report("linux", "passed"),
                report("windows", "skipped"),
                report("browser", "passed"),
            ]
        )
        == []
    )
    assert combined.compare(
        [
            report("linux", "skipped"),
            report("windows", "skipped"),
            report("browser", "passed"),
        ]
    )


def test_parameter_nodeid_preserves_comma(tmp_path):
    """TST-29 (REQ-040): parameter identities are opaque, not comma-separated lists."""
    nodeid = "tests/test_sample.py::test_one[a,b]"
    report = xml(
        tmp_path,
        f"""<testcase classname="test_sample" name="test_one[a,b]">
        <properties><property name="tracey.nodeid" value="{nodeid}"/></properties>
        </testcase>""",
    )
    assert evidence.summarize(report, "windows", set(), [nodeid])["failures"] == []


def test_parallel_run_keeps_complete_evidence(tmp_path):
    """TST-29 (REQ-040): parallel workers lose neither results nor associations."""
    root = Path(__file__).resolve().parents[2]
    environment = {
        key: value for key, value in os.environ.items() if not key.startswith("PYTEST_")
    }
    environment["TRACEY_TEST_COLLECTION"] = str(tmp_path / "collected.json")
    command = [sys.executable, "-m", "pytest", "-q", "-n", "2", "--dist", "worksteal"]
    subprocess.run(
        [
            *command,
            "tests/unit/test_chronver.py",
            "tests/unit/test_syntax.py",
            f"--junitxml={tmp_path / 'report.xml'}",
            f"--basetemp={tmp_path / 'base'}",
        ],
        cwd=root,
        env=environment,
        check=True,
        capture_output=True,
    )
    collected = json.loads((tmp_path / "collected.json").read_text(encoding="utf-8"))
    report = evidence.summarize(tmp_path / "report.xml", "linux", set(), collected)
    assert report["failures"] == []
    assert len(report["cases"]) == len(collected) > 2
    assert report["scenario_passes"]
