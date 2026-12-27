"""Revision-specific source observations (REQ-055, ADR-015)."""

from __future__ import annotations

import hashlib
import re
from collections import defaultdict
from pathlib import Path, PureWindowsPath
from urllib.parse import urlsplit, urlunsplit

from .git import GitError, SourceContext, git, query


def repository_uri(root: Path) -> str | None:
    remote = query("config", "--get", "remote.origin.url", cwd=root)
    if not remote:
        return None
    scp = re.fullmatch(r"(?:[^/@:]+@)?([^/:]+):(?!//)(.+)", remote)
    if scp and not re.fullmatch(r"[A-Za-z]", scp[1]):
        path = re.split(r"[?#]", scp[2], maxsplit=1)[0].lstrip("/")
        return f"ssh://{scp[1]}/{path}"
    try:
        parts = urlsplit(remote)
        if parts.scheme in {"http", "https", "ssh", "git"} and parts.hostname:
            host = parts.hostname
            if ":" in host:
                host = f"[{host}]"
            port = f":{parts.port}" if parts.port else ""
            return urlunsplit((parts.scheme, host + port, parts.path, "", ""))
    except ValueError:
        pass
    return None


def source_versions(root: Path, snapshots) -> list[dict]:
    """Match observed digests against bytes and the selected immutable Git tree.

    The current file is only a witness when its SHA-256 agrees with the
    collector's snapshot. Git blob IDs hash original bytes, without filters.
    """
    context = SourceContext.discover(root)
    tree = None
    if context:
        try:
            raw = git(
                "ls-tree", "-r", "-z", "--full-tree", context.commit, cwd=context.root
            )
            tree = {}
            for entry in raw.split(b"\0"):
                if not entry:
                    continue
                metadata, path = entry.split(b"\t", 1)
                mode, kind, oid = metadata.split()
                try:
                    tree[path.decode("utf-8")] = (mode, kind, oid.decode("ascii"))
                except UnicodeError:
                    continue
        except (GitError, ValueError, UnicodeError):
            tree = None
    by_path = defaultdict(set)
    for path, digest in snapshots:
        by_path[path].add(digest)
    records = []
    root = root.resolve()
    repo = context.root.resolve() if context else root
    uri = repository_uri(repo) if context else None
    for name, digests in sorted(by_path.items()):
        relative = Path(name)
        if (
            relative.is_absolute()
            or PureWindowsPath(name).drive
            or any(part in {"", ".", ".."} for part in name.split("/"))
            or "\\" in name
            or any(ord(char) < 32 for char in name)
        ):
            records.append({"state": "unavailable", "reason": "unsafe-path"})
            continue
        path = root / relative
        record = {"path": name, "uri": name, "state": "unavailable"}
        records.append(record)
        try:
            resolved = path.resolve()
            if (
                resolved != path
                or not resolved.is_relative_to(repo)
                or not resolved.is_relative_to(root)
            ):
                continue
            record["uri"] = resolved.relative_to(repo).as_posix()
            if context:
                record["revisionId"] = context.commit
                if context.branch:
                    record["branch"] = context.branch
                if uri:
                    record["repositoryUri"] = uri
            if len(digests) != 1 or path.is_symlink() or not resolved.is_file():
                continue
            data = resolved.read_bytes()
            digest = hashlib.sha256(data).hexdigest()
            if digest not in digests or (context and tree is None):
                continue
            state = "local"
            if context:
                entry = tree.get(record["uri"])
                if entry is None:
                    state = "untracked"
                else:
                    mode, kind, expected = entry
                    if kind != b"blob" or mode not in {b"100644", b"100755"}:
                        continue
                    algorithm = "sha256" if len(expected) == 64 else "sha1"
                    blob = hashlib.new(
                        algorithm, f"blob {len(data)}\0".encode() + data
                    ).hexdigest()
                    state = "committed" if blob == expected else "modified"
            record.update(state=state, sha256=digest, byteLength=len(data))
        except (OSError, ValueError, UnicodeError):
            continue
    return records
