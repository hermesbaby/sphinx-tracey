"""TST-30 (REQ-039): versioning and release gates (DD-15, DD-16)."""

from __future__ import annotations

import datetime as dt
import importlib.util
import os
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location(
    "chronver", ROOT / "tools" / "chronver.py"
)
chronver = importlib.util.module_from_spec(spec)
spec.loader.exec_module(chronver)
ChronVerError = chronver.ChronVerError


@pytest.mark.parametrize(
    ("tag", "version"),
    [
        ("v2026.12.25.1", "2026.12.25.1"),
        ("v2026.12.26.2", "2026.12.26.2"),
        ("v2027.01.05.13", "2027.1.5.13"),
    ],
)
def test_tag_maps_to_pep440_version(tag, version):
    assert chronver.Release.parse(tag).version == version


@pytest.mark.parametrize(
    "tag",
    [
        "v2026.02.30.1",
        "v2026.12.25.0",
        "v2026.12.25.01",
        "v2026.12.25",
        "2026.12.25.1",
        "v2026.1.5.1",
        "v2026.12.25.1\n",
        "v2026.12.25.1rc1",
        "2026-12-25-1",
    ],
)
def test_malformed_tags_are_rejected(tag):
    with pytest.raises(ChronVerError):
        chronver.Release.parse(tag)


def test_counter_is_global_and_dates_never_decrease():
    tags = ["v2026.12.25.1", "v2026.12.26.2", "unrelated", "v2026.12.26.3"]
    chronver.check_sequence("v2026.12.26.3", tags)
    chronver.check_sequence("v2026.12.26.2", tags)  # a retry of an earlier release
    for tag in ("v2026.12.27.1", "v2026.12.27.3", "v2026.12.27.5", "v2026.12.24.4"):
        with pytest.raises(ChronVerError):
            chronver.check_sequence(tag, [*tags, tag])
    with pytest.raises(ChronVerError):
        chronver.check_sequence(
            "v2026.12.25.2", ["v2026.12.25.2"]
        )  # first counter is 1


def test_next_release():
    today = dt.date(2026, 12, 27)
    assert chronver.next_release([], today).tag == "v2026.12.27.1"
    assert chronver.next_release(["v2026.12.25.1"], today).tag == "v2026.12.27.2"
    with pytest.raises(ChronVerError):
        chronver.next_release(["v2026.12.28.1"], today)


@pytest.fixture
def repo(tmp_path, monkeypatch):
    path = tmp_path / "repo"
    path.mkdir()
    for key in [key for key in os.environ if key.startswith("GIT_")]:
        monkeypatch.delenv(key)
    for role in ("AUTHOR", "COMMITTER"):
        monkeypatch.setenv(f"GIT_{role}_NAME", "test")
        monkeypatch.setenv(f"GIT_{role}_EMAIL", "test@example.org")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)

    def git(*args):
        subprocess.run(["git", *args], cwd=path, check=True, capture_output=True)

    def commit(name):
        (path / "file").write_text(name, encoding="utf-8")
        git("add", ".")
        git("commit", "-m", name)

    git("init", "-b", "main")
    commit("one")
    return path, git, commit


def test_release_must_be_on_main(repo):
    path, git, commit = repo
    git("tag", "v2026.12.25.1")
    assert (
        chronver.validate_release("v2026.12.25.1", "main", path).version
        == "2026.12.25.1"
    )
    git("checkout", "-b", "side")
    commit("two")
    git("tag", "v2026.12.26.2")
    with pytest.raises(ChronVerError, match="not reachable"):
        chronver.validate_release("v2026.12.26.2", "main", path)
    with pytest.raises(ChronVerError, match="checked-out"):
        chronver.validate_release("v2026.12.25.1", "main", path)
    with pytest.raises(ChronVerError, match="cannot verify"):
        chronver.validate_release("v2026.12.26.2", "origin/main", path)


def test_shallow_history_fails_closed(repo, tmp_path):
    path, git, commit = repo
    commit("two")
    git("tag", "v2026.12.25.1")
    clone = tmp_path / "clone"
    subprocess.run(
        ["git", "clone", "--depth", "1", path.as_uri(), str(clone)],
        check=True,
        capture_output=True,
    )
    with pytest.raises(ChronVerError, match="shallow"):
        chronver.validate_release("v2026.12.25.1", "origin/main", clone)
