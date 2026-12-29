"""Install and exercise both real distributions before publication (TST-29, TST-30)."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = (
    "# Smoke\n\n^SMK-001 Original\n\n^SMK-000 New\n\n^CHECK-001 Verifies SMK-001.\n"
)
EXPECTED = SOURCE.replace("^SMK-000", "^SMK-002")


def distributions(directory: Path) -> tuple[Path, Path]:
    wheels = sorted(directory.glob("*.whl"))
    sdists = sorted(directory.glob("*.tar.gz"))
    if (
        len(wheels) != 1
        or len(sdists) != 1
        or {p.name for p in directory.iterdir()}
        - {p.name for p in (*wheels, *sdists)}
        - {".gitignore"}
    ):
        raise ValueError("expected exactly one wheel and one source distribution")
    return wheels[0], sdists[0]


class Destinations(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.links = set()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        if tag == "a" and "href" in attrs:
            self.links.add(attrs["href"])


def check_html(html: str) -> None:
    document = Destinations()
    document.feed(html)
    assert "SMK-001" in document.ids, document.ids
    assert "#SMK-001" in document.links, document.links


def check_index(model: dict, source: bytes) -> None:
    assert model["validity"] == "valid"
    assert model["selection"]["complete"] is True
    assert model["diagnostics"] == []
    assert model["pending"] == []
    assert len(model["items"]) == 3
    assert {item["identity"]["id"] for item in model["items"]} == {
        "SMK-001",
        "SMK-002",
        "CHECK-001",
    }
    assert [
        (r["source"]["id"], r["type"], r["target"]["id"])
        for r in model["relationships"]
    ] == [("CHECK-001", "verifies", "SMK-001")]
    sources = {record["id"]: record for record in model["sources"]}
    for item in model["items"]:
        marker = item["marker"]
        assert marker["kind"] == "range"
        witness = sources[marker["source"]]
        assert witness["sha256"] == hashlib.sha256(source).hexdigest()
        start = marker["region"]["byteOffset"]
        length = marker["region"]["byteLength"]
        assert source[start : start + length] == ("^" + item["identity"]["id"]).encode()


def run(*args, cwd: Path, env=None, expect=0) -> str:
    result = subprocess.run(
        [str(arg) for arg in args],
        cwd=cwd,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if result.returncode != expect:
        raise RuntimeError(
            f"{args[0]} returned {result.returncode}, expected {expect}:\n{result.stdout}"
        )
    return result.stdout


def windows_system_directory(env: dict[str, str]) -> Path:
    root = next(
        (value for key, value in env.items() if key.upper() == "SYSTEMROOT"), None
    )
    if not root:
        raise ValueError("Windows system directory is unavailable")
    return Path(root) / "System32"


def runtime_environment(scripts: Path) -> dict[str, str]:
    env = {
        k: v
        for k, v in os.environ.items()
        if k.upper() not in {"PYTHONPATH", "PYTHONHOME", "VIRTUAL_ENV", "PATH"}
    }
    entries = [str(scripts)]
    if os.name == "nt":
        entries.append(str(windows_system_directory(env)))
    env["PATH"] = os.pathsep.join(entries)
    env["PYTHONUTF8"] = "1"
    for executable in ("uv", "git", "latexmk", "pdflatex"):
        assert not shutil.which(executable, path=env["PATH"]), executable
    return env


def verify(artifact: Path, runtime_lock: Path, directory: Path) -> str:
    directory.mkdir()
    venv = directory / "venv"
    source = directory / "source"
    source.mkdir()
    output = directory / "html"
    scripts = venv / ("Scripts" if os.name == "nt" else "bin")
    suffix = ".exe" if os.name == "nt" else ""
    python = scripts / f"python{suffix}"
    cli = scripts / f"sphinx-tracey{suffix}"
    sphinx = scripts / f"sphinx-build{suffix}"
    run("uv", "venv", "--python", sys.executable, venv, cwd=directory)
    run(
        "uv",
        "pip",
        "install",
        "--python",
        python,
        "--require-hashes",
        "-r",
        runtime_lock,
        cwd=directory,
    )
    run(
        "uv", "pip", "install", "--python", python, "--no-deps", artifact, cwd=directory
    )
    run("uv", "pip", "check", "--python", python, cwd=directory)
    env = runtime_environment(scripts)
    metadata = json.loads(
        run(
            python,
            "-I",
            "-c",
            "import json, sys, pathlib, importlib.metadata as m, sphinx_tracey as t; "
            "assert pathlib.Path(t.__file__).resolve().is_relative_to(pathlib.Path(sys.prefix).resolve()); "
            "assert t.__version__ == m.version('sphinx-tracey'); "
            "print(json.dumps({'version': t.__version__, 'python': sys.version.split()[0], "
            "'sphinx': m.version('sphinx'), 'myst': m.version('myst-parser')}))",
            cwd=source,
            env=env,
        )
    )
    assert run(cli, "--version", cwd=source, env=env).strip() == metadata["version"]
    (source / "conf.py").write_text(
        'extensions = ["sphinx_tracey"]\nproject = "Smoke"\n', encoding="utf-8"
    )
    page = source / "index.md"
    page.write_bytes(SOURCE.encode())
    run(cli, "allocate", "--dry-run", source, cwd=source, env=env)
    assert page.read_bytes() == SOURCE.encode()
    run(cli, "allocate", source, cwd=source, env=env)
    assert page.read_bytes() == EXPECTED.encode()
    run(cli, "allocate", source, cwd=source, env=env)
    assert page.read_bytes() == EXPECTED.encode()
    run(sphinx, "-b", "html", "-W", source, output, cwd=source, env=env)
    check_html((output / "index.html").read_text(encoding="utf-8"))
    index = output / "index.tracey.json"
    check_index(json.loads(index.read_text(encoding="utf-8")), page.read_bytes())
    run(cli, "validate", index, cwd=source, env=env)
    bad = directory / "invalid.json"
    bad.write_text('{"schemaVersion": 1}', encoding="utf-8")
    run(cli, "validate", bad, cwd=source, env=env, expect=2)
    print(
        json.dumps(
            {
                "artifact": artifact.name,
                "sha256": hashlib.sha256(artifact.read_bytes()).hexdigest(),
                **metadata,
                "result": "passed",
            }
        ),
        flush=True,
    )
    return metadata["version"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dist", type=Path)
    parser.add_argument("--expected-version")
    options = parser.parse_args()
    pair = distributions(options.dist.resolve())
    with tempfile.TemporaryDirectory(prefix="tracey-installed-") as temp:
        directory = Path(temp)
        lock = directory / "runtime.txt"
        run(
            "uv",
            "export",
            "--locked",
            "--no-dev",
            "--no-emit-project",
            "--output-file",
            lock,
            cwd=ROOT,
        )
        versions = [
            verify(artifact, lock, directory / str(n))
            for n, artifact in enumerate(pair)
        ]
        assert versions[0] == versions[1], versions
        if options.expected_version:
            assert versions[0] == options.expected_version, versions


if __name__ == "__main__":
    main()
