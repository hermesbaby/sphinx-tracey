"""Temporary projects that are built by the real Sphinx application."""

from __future__ import annotations

import gettext
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import textwrap
from dataclasses import dataclass, field
from pathlib import Path

import pytest
from sphinx.application import Sphinx
from sphinx.locale import translators
from sphinx.util.docutils import docutils_namespace, patch_docutils

CONF = """\
extensions = ["sphinx_tracey"]
project = "Fixture"
author = copyright = "Test"
version = release = "1"
html_theme = "alabaster"
html_last_updated_fmt = None
myst_enable_extensions = ["colon_fence", "deflist", "dollarmath", "strikethrough",
                          "substitution", "tasklist", "attrs_inline"]
suppress_warnings = ["myst.strikethrough"]
"""


@dataclass
class Result:
    """The outcome of one build."""

    statuscode: int
    status: str
    warnings: str
    out: Path
    model: dict[str, object] = field(default_factory=dict)

    @property
    def codes(self) -> list[str]:
        """The Tracey diagnostics as sorted ``line:code``."""
        found = re.findall(
            r"^(?:.*?:(\d+)(?::\d+)?: )?.*\[tracey\.(\w+)\]$",
            self.warnings,
            re.MULTILINE,
        )
        return sorted(f"{line}:{code}" if line else code for line, code in found)

    @property
    def ids(self) -> dict[str, str]:
        """The artifacts with their kind of scope."""
        return {a["id"]: a["scope"]["kind"] for a in self.model["artifacts"]}

    @property
    def edges(self) -> set[tuple[str, str, str]]:
        return {
            (e["source"], e["type"], e["target"]) for e in self.model["relationships"]
        }

    @property
    def owners(self) -> list[tuple[str, str | None]]:
        return [(o["target"], o["owner"]) for o in self.model["occurrences"]]

    @property
    def parents(self) -> dict[str, str | None]:
        return {a["id"]: a["parent"] for a in self.model["artifacts"]}

    def html(self, docname: str = "index") -> str:
        return (self.out / f"{docname}.html").read_text(encoding="utf-8")

    def body(self, docname: str = "index") -> str:
        """The main content of a page, without sidebars."""
        html = self.html(docname)
        start = html.index('<div class="body"')
        return html[start : html.index('<div class="sphinxsidebar"', start)]


class Site:
    """A temporary source tree with helpers to edit and build it."""

    def __init__(self, base: Path) -> None:
        self.base = base
        self.src = base / "source"
        self.src.mkdir(parents=True)
        self.conf()

    def conf(self, extra: str = "", *, base: str = CONF) -> None:
        self.put("conf.py", base + textwrap.dedent(extra))

    def put(self, name: str, text: str | bytes = "") -> Path:
        path = self.src / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(
            text if isinstance(text, bytes) else textwrap.dedent(text).encode()
        )
        return path

    def index(self, text: str) -> None:
        self.put("index.md", text)

    def read(self, name: str = "index.md") -> bytes:
        return (self.src / name).read_bytes()

    def snapshot(self) -> dict[str, tuple[str, int]]:
        return {
            path.relative_to(self.src).as_posix(): (
                hashlib.sha256(path.read_bytes()).hexdigest(),
                path.stat().st_mtime_ns,
            )
            for path in self.src.rglob("*")
            if path.is_file() and "__pycache__" not in path.parts
        }

    def build(
        self,
        builder: str = "html",
        *,
        name: str | None = None,
        strict: bool = False,
        jobs: int = 1,
        fresh: bool = False,
        overrides: dict | None = None,
    ) -> Result:
        """Build in this process; *name* selects the output and the cache.

        Every build verifies that it does not modify the sources (REQ-012).
        """
        name = name or builder
        out, doctrees = self.base / "out" / name, self.base / "cache" / name
        status, warning = io.StringIO(), io.StringIO()
        before = self.snapshot()
        # Each real CLI build is a new process. Native Sphinx caches catalogs
        # globally, so isolate them for embedded builds (including catalog refresh).
        translators.clear()
        gettext._translations.clear()
        with patch_docutils(self.src), docutils_namespace():
            app = Sphinx(
                self.src,
                self.src,
                out,
                doctrees,
                builder,
                status=status,
                warning=warning,
                warningiserror=strict,
                parallel=jobs,
                freshenv=fresh,
                confoverrides=overrides,
            )
            app.build()
        assert self.snapshot() == before, "the build modified the sources"
        text = re.sub(r"\x1b\[[0-9;]*m", "", warning.getvalue())
        result = Result(app.statuscode, status.getvalue(), text, out)
        if (out / "tracey.json").exists():
            result.model = json.loads((out / "tracey.json").read_text(encoding="utf-8"))
        return result

    def model(self, text: str | None = None, **options) -> Result:
        """Derive the model of the project or of a single document."""
        if text is not None:
            self.index(text)
        return self.build("tracey", fresh=True, **options)

    def equals_clean(
        self, incremental: Result, builder: str = "html", **options
    ) -> None:
        """REQ-037: compare an incremental build with a clean one."""
        for directory in ("out", "cache"):
            shutil.rmtree(self.base / directory / "clean", ignore_errors=True)
        clean = self.build(builder, name="clean", **options)
        assert sorted(incremental.warnings.splitlines()) == sorted(
            clean.warnings.splitlines()
        )

        def pages(result: Result) -> dict[str, str]:
            # Sphinx itself does not update the sidebars of unchanged pages.
            return {name: result.body(name) for name in names if builder == "html"} | {
                "model": result.model
            }

        names = [
            path.relative_to(self.src).with_suffix("").as_posix()
            for path in self.src.rglob("*.md")
        ]

        assert pages(incremental) == pages(clean)


@pytest.fixture
def site(tmp_path: Path) -> Site:
    return Site(tmp_path)


@pytest.fixture
def make_site(tmp_path: Path):
    return lambda name: Site(tmp_path / name)


@pytest.fixture
def git(monkeypatch, tmp_path):
    """Run Git with a neutral configuration."""
    for key in [
        key for key in os.environ if key.startswith(("GIT_", "GITHUB_", "CI_"))
    ]:
        monkeypatch.delenv(key)
    monkeypatch.delenv("GITLAB_CI", raising=False)
    for role in ("AUTHOR", "COMMITTER"):
        monkeypatch.setenv(f"GIT_{role}_NAME", "test")
        monkeypatch.setenv(f"GIT_{role}_EMAIL", "test@example.org")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_SYSTEM", os.devnull)
    # Disposable repositories need no asynchronous maintenance. Its
    # temporary metadata locks otherwise race source snapshot assertions.
    monkeypatch.setenv("GIT_CONFIG_COUNT", "3")
    monkeypatch.setenv("GIT_CONFIG_KEY_0", "core.autocrlf")
    monkeypatch.setenv("GIT_CONFIG_VALUE_0", "false")
    monkeypatch.setenv("GIT_CONFIG_KEY_1", "maintenance.auto")
    monkeypatch.setenv("GIT_CONFIG_VALUE_1", "false")
    monkeypatch.setenv("GIT_CONFIG_KEY_2", "gc.auto")
    monkeypatch.setenv("GIT_CONFIG_VALUE_2", "0")
    monkeypatch.setenv("SPHINX_TRACEY_CACHE", str(tmp_path / "cache"))

    def run(cwd: Path, *args: str) -> str:
        return subprocess.run(
            ["git", *args],
            cwd=cwd,
            check=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
        ).stdout.strip()

    return run


@pytest.fixture
def require_pdf():
    if not (shutil.which("latexmk") and shutil.which("pdflatex")):
        if os.environ.get("TRACEY_REQUIRE_PDF"):
            pytest.fail("latexmk is required")
        pytest.skip("needs latexmk and pdflatex")
