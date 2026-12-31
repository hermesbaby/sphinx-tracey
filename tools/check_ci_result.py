"""Accept a CI run only if every selected check passed (design section 7)."""

from __future__ import annotations

import json
import os

REQUIRED = {"scope", "implementation"}


def failures(needs: dict, event: str) -> list[str]:
    """Return the jobs of the ``needs`` context that prevent acceptance."""
    problems = [f"{name}: missing" for name in sorted(REQUIRED - set(needs))]
    selected = needs.get("scope", {}).get("outputs", {})
    omissions = {
        # The Documentation Pages workflow builds the pushed default branch.
        "documentation": event == "push" or selected.get("documentation") == "false",
        "vscode-extension": selected.get("extension") == "false",
    }
    for name, job in needs.items():
        omitted = omissions.get(name, False)
        if job["result"] != "success" and not (job["result"] == "skipped" and omitted):
            problems.append(f"{name}: {job['result']}")
    return problems


def main() -> None:
    problems = failures(json.loads(os.environ["NEEDS"]), os.environ["EVENT"])
    if problems:
        raise SystemExit("\n".join(problems))
    print("Every selected check passed.")


if __name__ == "__main__":
    main()
