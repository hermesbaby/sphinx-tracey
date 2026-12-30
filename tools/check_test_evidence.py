"""Check actual unmasked test outcomes and declared skip dispositions (TST-29)."""

from __future__ import annotations

import argparse
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

# The separate mandatory browser job exercises this case on Linux.
BROWSER = ("test_explorer", "test_explorer_browser")
# These exact Windows-only omissions have their positive witnesses on Linux.
# The reason must also match; an arbitrary skip of the same test is not accepted.
WINDOWS = {
    (
        "test_adapter_acceptance",
        "test_graphical_pdf_destination",
    ): "needs TinyTeX and Inkscape",
    ("test_adapter_acceptance", "test_plantuml_native_html"): "needs native PlantUML",
    (
        "test_adapter_acceptance",
        "test_resource_symlink_escape",
    ): "platform does not permit symlink creation",
    ("test_allocation", "test_links_and_modes"): "needs symbolic links and modes",
    ("test_allocation", "test_dry_run_rejects_outside_project"): "needs symbolic links",
    ("test_allocation", "test_physical_path_order"): "needs symbolic links",
    ("test_analysis_report", "test_analysis_report_pdf"): "needs latexmk and pdflatex",
    ("test_incremental", "test_parallel"): "Sphinx builds serially on Windows",
    (
        "test_inventory",
        "test_distributed_backlink_compiled_pdf",
    ): "needs latexmk and pdflatex",
    (
        "test_inventory",
        "test_federated_two_inventory_compiled_pdf",
    ): "needs latexmk and pdflatex",
    (
        "test_relationship_rows",
        "test_relationship_only_pdf_links",
    ): "needs latexmk and pdflatex",
    ("test_rendering", "test_pdf"): "needs latexmk and pdflatex",
    ("test_rendering", "test_localized_compiled_pdf"): "needs latexmk and pdflatex",
    ("test_source_adapters", "test_datatemplate_pdf"): "needs latexmk and pdflatex",
}


def summarize(xml: Path, profile: str, expected: set[str], collection=None) -> dict:
    allowed = (
        {}
        if profile == "browser"
        else {BROWSER: "needs Node, test-only Playwright and Chromium"}
    )
    if profile == "windows":
        allowed.update(WINDOWS)
    result = {"profile": profile, "cases": [], "failures": [], "scenario_passes": {}}
    seen = set()
    executed = []
    for case in ET.parse(xml).iter("testcase"):
        module = case.attrib.get("classname", "").split(".")[-1]
        name = case.attrib["name"]
        identity = (module, name)
        if identity in seen:
            result["failures"].append(f"duplicate result: {identity}")
        seen.add(identity)
        status = "passed"
        reason = None
        for outcome in ("failure", "error", "skipped"):
            detail = case.find(outcome)
            if detail is not None:
                status = outcome
                reason = detail.attrib.get("message", "").removeprefix("Skipped: ")
                break
        if status != "passed" and not (
            status == "skipped" and allowed.get(identity) == reason
        ):
            result["failures"].append(f"{identity}: {status}: {reason}")
        properties = {
            prop.attrib["name"]: prop.attrib.get("value", "")
            for prop in case.findall("./properties/property")
            if prop.attrib["name"].startswith("tracey.")
        }
        nodeid = properties.pop("tracey.nodeid", None)
        associations = {key: value.split(",") for key, value in properties.items()}
        executed.append(nodeid)
        result["cases"].append(
            {
                "nodeid": nodeid,
                "module": module,
                "name": name,
                "status": status,
                "reason": reason,
                "seconds": float(case.attrib.get("time", 0)),
                "associations": associations,
            }
        )
        if status == "passed":
            for scenario in set(
                associations.get("tracey.function", [])
                + associations.get("tracey.module", [])
            ):
                if scenario.startswith("TST-"):
                    result["scenario_passes"].setdefault(scenario, []).append(
                        f"{module}::{name}"
                    )
    if collection is not None and (
        len(executed) != len(collection)
        or set(executed) != set(collection)
        or len(set(executed)) != len(executed)
    ):
        result["failures"].append("collection and execution results differ")
    if not seen:
        result["failures"].append("no test results")
    if profile == "linux":
        missing = sorted(expected - result["scenario_passes"].keys())
        if missing:
            result["failures"].append(f"no passing cited test for {missing}")
    if profile == "browser" and not any(
        case["module"] == BROWSER[0]
        and case["name"] == BROWSER[1]
        and case["status"] == "passed"
        for case in result["cases"]
    ):
        result["failures"].append("mandatory browser witness missing")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("xml", type=Path)
    parser.add_argument("--collection", type=Path, required=True)
    parser.add_argument(
        "--profile", choices=("linux", "windows", "browser"), required=True
    )
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    spec = (
        Path(__file__).resolve().parents[1]
        / "docs"
        / "04-verification-and-assurance/02-test-specification.md"
    )
    expected = set(re.findall(r"\^(TST-\d+)\b", spec.read_text(encoding="utf-8")))
    report = summarize(
        args.xml,
        args.profile,
        expected,
        json.loads(args.collection.read_text(encoding="utf-8")),
    )
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(
        f"{len(report['cases'])} test results; {len(report['scenario_passes'])} scenarios have passing cited evidence"
    )
    if report["failures"]:
        raise SystemExit("\n".join(report["failures"]))


if __name__ == "__main__":
    main()
