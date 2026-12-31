"""Select the CI checks that a change can affect (design section 7).

The script prints GitHub step outputs. It selects every check when the change
is unknown, and the complete tests for every file that it does not recognize::

    python tools/ci_scope.py BASE_COMMIT >> "$GITHUB_OUTPUT"
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
#: Changes to these files run the tests on the primary version on Linux only.
DOCUMENTATION_ONLY = re.compile(r"docs/.*|[^/]+\.md")
#: The strict HTML and PDF builds read these files.
DOCUMENTATION_INPUT = re.compile(
    r"docs/.*|src/.*|examples/vocabularies/.*|\.github/.*"
    r"|pyproject\.toml|uv\.lock|requirements-dogfood\.txt"
    r"|tools/check_(pdf|provenance|tif_runtime|handbook_\w+)\.py"
)
#: The reference measurements depend on these files.
PERFORMANCE_INPUT = re.compile(
    r"src/.*|pyproject\.toml|uv\.lock|\.github/workflows/implementation\.yml"
    r"|tools/(benchmark\w*|check_similarity_quality)\.py|tests/fixtures/similarity.*"
)


def scope(paths: list[str] | None) -> dict[str, str]:
    """Return the selected checks for the changed *paths*."""

    def affected(pattern: re.Pattern) -> str:
        found = not paths or any(pattern.fullmatch(path) for path in paths)
        return str(found).lower()

    reduced = paths and all(DOCUMENTATION_ONLY.fullmatch(path) for path in paths)
    return {
        "tests": "documentation" if reduced else "full",
        "documentation": affected(DOCUMENTATION_INPUT),
        "performance": affected(PERFORMANCE_INPUT),
    }


def changed_paths(base: str, root: Path = ROOT) -> list[str] | None:
    """Return the paths that differ from *base*, or None if this is unknown."""
    if not re.fullmatch(r"HEAD\^1|[0-9a-f]{40}", base):
        return None
    result = subprocess.run(
        ["git", "diff", "--name-only", "--no-renames", "-z", base, "HEAD", "--"],
        cwd=root,
        capture_output=True,
    )
    if result.returncode:
        return None
    return [path.decode() for path in result.stdout.split(b"\0") if path]


def main() -> None:
    paths = changed_paths(sys.argv[1] if len(sys.argv) > 1 else "")
    for path in paths or ["(unknown change: every check is selected)"]:
        print(path, file=sys.stderr)
    for name, value in scope(paths).items():
        print(f"{name}={value}")


if __name__ == "__main__":
    main()
