"""Fail closed unless visible GitHub production-release controls exist (TST-30).

Checks are read-only and use the public repository API. An authorized administrator
must additionally verify bypass actors, reviewer membership and the trusted publisher;
those private authority details cannot be inferred from public metadata.
"""

from __future__ import annotations

import argparse
import json
import re
from urllib.request import Request, urlopen

PATTERN = "refs/tags/v*"
REQUIRED_RULES = {"creation", "update", "deletion"}


def validate_controls(get, environment="pypi", tags="v*"):
    covered = set()
    for summary in get("/rulesets"):
        if summary["target"] != "tag" or summary["enforcement"] != "active":
            continue
        rule = get(f"/rulesets/{int(summary['id'])}")
        names = rule.get("conditions", {}).get("ref_name", {})
        if PATTERN not in names.get("include", []) or names.get("exclude", []):
            continue
        covered.update(r["type"] for r in rule["rules"])
    if REQUIRED_RULES - covered:
        raise ValueError(
            f"missing active release-tag rules: {sorted(REQUIRED_RULES - covered)}"
        )
    env = get(f"/environments/{environment}")
    if env.get("name") != environment:
        raise ValueError(f"the {environment} environment does not exist")
    policy = env.get("deployment_branch_policy", {}) or {}
    if policy.get("custom_branch_policies") is not True:
        raise ValueError(
            f"the {environment} environment must use custom tag-only deployment policies"
        )
    if not any(
        p.get("type") == "required_reviewers" and p.get("reviewers")
        for p in env.get("protection_rules", [])
    ):
        raise ValueError(
            f"the {environment} environment requires an authorized reviewer"
        )
    deployments = get(f"/environments/{environment}/deployment-branch-policies")
    policies = deployments.get("branch_policies", [])
    if deployments.get("total_count") != len(policies) or [
        (p.get("type"), p.get("name")) for p in policies
    ] != [("tag", tags)]:
        raise ValueError(
            f"the {environment} environment must allow only {tags} tag deployments"
        )


def check(repository, environment="pypi", tags="v*"):
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repository):
        raise ValueError("invalid repository identity")
    base = f"https://api.github.com/repos/{repository}"

    def get(path):
        request = Request(
            base + path,
            headers={
                "Accept": "application/vnd.github+json",
                "User-Agent": "tracey-release-control",
            },
        )
        with urlopen(request, timeout=15) as response:
            return json.load(response)

    validate_controls(get, environment, tags)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repository")
    parser.add_argument("--environment", default="pypi")
    parser.add_argument("--tags", default="v*")
    args = parser.parse_args()
    check(args.repository, args.environment, args.tags)
    print(f"Visible release-tag and {args.environment} environment controls passed.")


if __name__ == "__main__":
    main()
