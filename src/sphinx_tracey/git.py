"""Non-interactive Git commands and the context of the documented sources."""

from __future__ import annotations

import os
import re
import subprocess
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit

TIMEOUT = 60
_AUTHENTICATION = re.compile(
    r"authentication failed|could not read (?:username|password)|permission denied|"
    r"terminal prompts disabled|returned error: 40[13]|invalid (?:username|credentials)|"
    r"access denied|not authorized|host key verification failed",
    re.IGNORECASE,
)
_CREDENTIALS = re.compile(r"(?<=://)[^/@\s]+@")


class GitError(Exception):
    """A Git command failed. The message contains no credentials."""

    def __init__(self, message: str, returncode: int | None = None) -> None:
        super().__init__(redact(message))
        self.returncode = returncode

    @property
    def authentication(self) -> bool:
        return bool(_AUTHENTICATION.search(str(self)))


def redact(text: str) -> str:
    """Remove user names and passwords from URLs."""
    return _CREDENTIALS.sub("", text)


def git(
    *args: str,
    cwd: Path | None = None,
    data: bytes | None = None,
    env: Mapping[str, str] | None = None,
) -> bytes:
    """Run Git without prompts, in English and independent of a calling hook."""
    environment = {
        key: value
        for key, value in os.environ.items()
        if key
        not in (
            "GIT_DIR",
            "GIT_WORK_TREE",
            "GIT_INDEX_FILE",
            "GIT_PREFIX",
            "GIT_OBJECT_DIRECTORY",
            "GIT_COMMON_DIR",
            "GIT_NAMESPACE",
        )
    }
    environment |= {
        "GIT_TERMINAL_PROMPT": "0",
        "LC_ALL": "C",
        "GCM_INTERACTIVE": "never",
    }
    environment.setdefault("GIT_SSH_COMMAND", "ssh -oBatchMode=yes")
    environment |= env or {}
    try:
        process = subprocess.run(
            ["git", *args],
            cwd=cwd,
            input=data,
            capture_output=True,
            timeout=TIMEOUT,
            env=environment,
            stdin=subprocess.DEVNULL if data is None else None,
            check=False,
        )
    except FileNotFoundError as exc:
        raise GitError("Git is not installed") from exc
    except subprocess.TimeoutExpired as exc:
        raise GitError(f"git {args[0]} did not finish within {TIMEOUT} s") from exc
    if process.returncode:
        detail = process.stderr.decode(errors="replace").strip() or "no message"
        raise GitError(f"git {args[0]}: {detail}", process.returncode)
    return process.stdout


def text(*args: str, cwd: Path) -> str:
    return git(*args, cwd=cwd).decode(errors="replace").strip()


def query(*args: str, cwd: Path) -> str | None:
    """Return the output of a command, or ``None`` if it fails or is empty."""
    try:
        return text(*args, cwd=cwd) or None
    except GitError:
        return None


def normalize_url(url: str) -> str:
    """Compare repositories independent of protocol, user and suffix."""
    url = redact(url.strip())
    match = re.fullmatch(r"(?:[^/@:]+@)?([^/:]{2,}):(?!//)(.+)", url)
    if match:
        host, path = match.groups()
    else:
        parts = urlsplit(url)
        host, path = parts.hostname or "", parts.path or url
    return f"{host.lower()}/{path.strip('/').removesuffix('.git')}"


@dataclass(frozen=True)
class SourceContext:
    """The committed revision and the branch of the sources (REQ-029)."""

    root: Path
    commit: str
    committed: str
    branch: str | None
    #: The commit belongs to this branch, so that it may be published.
    publishable: bool
    #: Why there is no branch, if that is expected (a tag).
    detached: str | None
    default_branch: str | None
    repository: str | None

    @classmethod
    def discover(cls, directory: Path) -> SourceContext | None:
        """Return the context, or ``None`` outside of a repository with commits."""
        root = query("rev-parse", "--show-toplevel", cwd=directory)
        commit = query("rev-parse", "--verify", "HEAD^{commit}", cwd=directory)
        if not root or not commit:
            return None
        path = Path(root)
        branch, publishable, detached = _branch(path, commit)
        remote = query("config", "--get", "remote.origin.url", cwd=path)
        return cls(
            path,
            commit,
            text("show", "-s", "--format=%cI", commit, cwd=path),
            branch,
            publishable,
            detached,
            _default_branch(path),
            normalize_url(remote) if remote else None,
        )

    def is_ancestor(self, commit: str) -> bool | None:
        """Tell whether *commit* precedes this revision; ``None`` if unknown."""
        return self._compare(commit, self.commit)

    def is_successor(self, commit: str) -> bool | None:
        """Tell whether *commit* follows this revision; ``None`` if unknown."""
        return self._compare(self.commit, commit)

    def _compare(self, older: str, newer: str) -> bool | None:
        try:
            git("merge-base", "--is-ancestor", older, newer, cwd=self.root)
        except GitError as exc:
            return False if exc.returncode == 1 else None
        return True

    def modified(self) -> set[Path]:
        """Return the tracked files that differ from the commit."""
        # Git diff can refresh cached stat data and rewrite .git/index even
        # though it only reads source files. A documentation build is read-only.
        output = git(
            "--no-optional-locks",
            "-c",
            "diff.autoRefreshIndex=false",
            "diff",
            "--name-only",
            "--no-renames",
            "-z",
            "HEAD",
            cwd=self.root,
        )
        return {self.root / os.fsdecode(name) for name in output.split(b"\0") if name}

    def tracked(self) -> set[Path]:
        output = git("ls-files", "-z", cwd=self.root)
        return {self.root / os.fsdecode(name) for name in output.split(b"\0") if name}


def _branch(root: Path, commit: str) -> tuple[str | None, bool, str | None]:
    """Return (branch, publishable, reason); never guess (RSK-009)."""
    branch = query("symbolic-ref", "--quiet", "--short", "HEAD", cwd=root)
    if branch:
        return branch, True, None
    env = os.environ
    if env.get("GITHUB_ACTIONS") == "true":
        if env.get("GITHUB_HEAD_REF"):  # A pull request builds a temporary merge.
            return env["GITHUB_HEAD_REF"], False, None
        if env.get("GITHUB_REF_TYPE") == "tag":
            return None, False, f"tag {env.get('GITHUB_REF_NAME')}"
        if env.get("GITHUB_REF_TYPE") == "branch" and env.get("GITHUB_SHA") == commit:
            return env.get("GITHUB_REF_NAME") or None, True, None
    if env.get("GITLAB_CI") == "true":
        if env.get("CI_MERGE_REQUEST_SOURCE_BRANCH_NAME"):
            return env["CI_MERGE_REQUEST_SOURCE_BRANCH_NAME"], False, None
        if env.get("CI_COMMIT_TAG"):
            return None, False, f"tag {env['CI_COMMIT_TAG']}"
        if env.get("CI_COMMIT_BRANCH") and env.get("CI_COMMIT_SHA") == commit:
            return env["CI_COMMIT_BRANCH"], True, None
    return None, False, None


def _default_branch(root: Path) -> str | None:
    name = query(
        "symbolic-ref", "--quiet", "--short", "refs/remotes/origin/HEAD", cwd=root
    )
    if name:
        return name.removeprefix("origin/")
    if os.environ.get("CI_DEFAULT_BRANCH"):
        return os.environ["CI_DEFAULT_BRANCH"]
    output = query("ls-remote", "--symref", "origin", "HEAD", cwd=root) or ""
    match = re.search(r"^ref: refs/heads/(\S+)\s+HEAD$", output, re.MULTILINE)
    return match[1] if match else None
