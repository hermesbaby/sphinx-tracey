"""Verify every authorized platform omission has a passing complement (TST-29)."""

import argparse
import json
from pathlib import Path


def compare(reports: list[dict]) -> list[str]:
    profiles = {report["profile"]: report for report in reports}
    if set(profiles) != {"linux", "windows", "browser"} or len(reports) != 3:
        return ["all three distinct evidence profiles are mandatory"]
    failures = []
    for profile, report in profiles.items():
        failures.extend(f"{profile}: {error}" for error in report["failures"])
    passing = {
        profile: {
            (case["module"], case["name"])
            for case in report["cases"]
            if case["status"] == "passed"
        }
        for profile, report in profiles.items()
    }
    for profile in ("linux", "windows"):
        for case in profiles[profile]["cases"]:
            if case["status"] != "skipped":
                continue
            identity = (case["module"], case["name"])
            complement = (
                "browser"
                if identity == ("test_explorer", "test_explorer_browser")
                else "linux"
            )
            if identity not in passing[complement]:
                failures.append(
                    f"{profile}: no passing {complement} complement for {identity}"
                )
    return failures


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reports", type=Path, nargs=3)
    args = parser.parse_args()
    failures = compare(
        [json.loads(path.read_text(encoding="utf-8")) for path in args.reports]
    )
    if failures:
        raise SystemExit("\n".join(failures))
    print(
        "All recorded platform-specific omissions have passing complementary witnesses."
    )


if __name__ == "__main__":
    main()
