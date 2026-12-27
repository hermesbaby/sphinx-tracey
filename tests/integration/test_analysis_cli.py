"""Actual standalone CLI acceptance."""

import json
import subprocess
import sys

from test_analysis_report import GRAPH

from sphinx_tracey.tif import dumps, load


def test_standalone_cli(site):
    """TST-49 (REQ-061, REQ-062): local model, bytes, results and exit status."""
    result = site.model(GRAPH, strict=True)
    file = result.out / "project.tracey.json"
    before = site.snapshot()
    original = file.read_bytes()

    def run(*args, expected=0, json_result=True):
        # Deny any Sphinx, network or process invocation inside the CLI itself.
        script = """
import sys
from sphinx_tracey.cli import main
def deny(event, args):
    if event in ('socket.connect', 'subprocess.Popen', 'os.system'):
        raise AssertionError(event)
sys.addaudithook(deny)
status = main(sys.argv[1:])
assert 'sphinx' not in sys.modules
raise SystemExit(status)
"""
        completed = subprocess.run(
            [sys.executable, "-c", script, *map(str, args)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            cwd=site.base,
        )
        assert completed.returncode == expected, completed.stderr
        if json_result:
            assert not completed.stderr
            return json.loads(completed.stdout)
        assert not completed.stdout
        assert completed.stderr
        return completed.stderr

    result = run("validate", file, "--source-root", site.src, "--format", "json")
    assert result["validity"] == "valid"
    assert set(result["sourceBytes"].values()) == {"verified"}
    filters = (
        "--source",
        "SYS",
        "--target",
        "TC",
        "--relationship",
        "satisfies",
        "--relationship",
        "verifies",
        "--direction",
        "backward",
        "--max-depth",
        "2",
        "--format",
        "json",
    )
    result = run("query", file, *filters)
    assert result["schemaVersion"] == "1.0"
    assert (result["numerator"], result["denominator"], result["coverage"]) == (
        1,
        2,
        50,
    )
    assert len(result["paths"][0]["steps"]) == 2
    assert all(step["evidence"] for step in result["paths"][0]["steps"])
    for limit, status, assessment in (
        ("50", 0, "pass"),
        ("50.00001", 1, "fail"),
    ):
        assert (
            run("check", file, *filters, "--min-coverage", limit, expected=status)[
                "assessment"
            ]
            == assessment
        )
    assert (
        run(
            "check",
            file,
            *filters,
            "--source-id",
            "SYS-999",
            "--min-coverage",
            "0",
            expected=2,
        )["assessment"]
        == "unknown"
    )
    for extra in (
        ("--max-depth", "-1"),
        ("--direction", "sideways"),
        ("--source-id", "SYS-000"),
        ("--format", "xml"),
        ("--relationship", "unregistered"),
    ):
        run("query", file, *extra, expected=2, json_result=False)
    run("check", file, "--min-coverage", "NaN", expected=2, json_result=False)
    assert site.snapshot() == before and file.read_bytes() == original
    malformed = site.base / "malformed.tracey.json"
    malformed.write_text("{}", encoding="utf-8")
    run("validate", malformed, expected=2, json_result=False)
    site.index(GRAPH + "\nChanged.")
    run("validate", file, "--source-root", site.src, expected=2, json_result=False)


def test_partial_projection_cli(site):
    """TST-49 (REQ-061, REQ-062): valid partial projections cannot pass gates."""
    site.conf('tracey_tif_documents = "index"')
    file = site.model(GRAPH, strict=True).out / "project.tracey.json"
    assert not load(file)["selection"]["complete"]
    before = dumps(load(file))
    for command, args, expected in (
        ("query", [], 0),
        ("check", ["--min-coverage", "0"], 2),
    ):
        completed = subprocess.run(
            [
                sys.executable,
                "-m",
                "sphinx_tracey.cli",
                command,
                str(file),
                "--format",
                "json",
                *args,
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        assert completed.returncode == expected, completed.stderr
        assert json.loads(completed.stdout)["status"] == "unknown"
        assert not completed.stderr
    assert dumps(load(file)) == before
