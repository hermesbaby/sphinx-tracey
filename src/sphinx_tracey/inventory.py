"""Exchange items between projects through a Git repository.

Each project stores one snapshot per source branch in a directory of the
inventory repository (REQ-030, REQ-059, DD-11, DD-12, ADR-003)::

    .tracey/snapshots/<project>/<branch>/index.tracey.json

Legacy snapshot.json files in this namespace remain readable until atomically migrated.
All operations use a bare cache repository, so that branch names never become
paths of the local file system (RSK-009).
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
import tempfile
from collections.abc import Sequence
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import TYPE_CHECKING
from urllib.parse import quote, unquote, urlsplit

from sphinx.util import logging

from .diagnostics import ERROR, Diagnostic
from .git import GitError, SourceContext, git, normalize_url
from .inventory_config import input_identity, split_locator
from .locking import LockTimeout, file_lock
from .model import External, Model
from .provenance import repository_uri
from .syntax import natural_key, parse_identifier
from .tif import TIFError, canonical_records, safe_uri, semantic_projection
from .tif import dumps as dump_tif
from .tif import loads as load_tif
from .tif_export import export_tif, inventory_projection

if TYPE_CHECKING:
    from sphinx.application import Sphinx

logger = logging.getLogger(__name__)

SNAPSHOT_ROOT = ".tracey/snapshots"
SCHEMA_VERSION = 1
CACHED = "refs/tracey/inventory"
ATTEMPTS = 5
#: Builders whose pages are the destinations of external references.
PUBLISHING_BUILDERS = frozenset({"html", "dirhtml"})


def encode(name: str) -> str:
    """Encode a project or branch reversibly as one safe path segment."""
    return quote(name, safe="").replace(".", "%2E")


def snapshot_path(project: str, branch: str) -> str:
    """Legacy path, retained for reader compatibility and migrations."""
    return f"{SNAPSHOT_ROOT}/{encode(project)}/{encode(branch)}/snapshot.json"


def tif_path(project: str, branch: str) -> str:
    return f"{SNAPSHOT_ROOT}/{encode(project)}/{encode(branch)}/index.tracey.json"


class SnapshotError(ValueError):
    """A snapshot does not have the expected structure."""


@dataclass(frozen=True)
class Snapshot:
    """The published items of one project and branch."""

    project: str
    branch: str
    default_branch: str
    commit: str
    committed: str
    repository: str | None
    items: tuple[External, ...]
    tif: dict | None = None

    @classmethod
    def parse_tif(cls, data: bytes, path: str | None) -> Snapshot:
        """Read a validated authoritative local publication; never import content."""
        try:
            content = load_tif(data.decode("utf-8"))
        except (TIFError, UnicodeError, KeyError, TypeError, ValueError) as exc:
            raise SnapshotError(f"invalid TIF inventory: {exc}") from exc
        return cls._from_validated_tif(content, path)

    @classmethod
    def _from_validated_tif(cls, content: dict, path: str | None) -> Snapshot:
        """Use only the result of a successful complete TIF validation."""
        try:
            meta = content["project"]
            project, branch, default_branch = (
                meta[k] for k in ("id", "branch", "defaultBranch")
            )
            expected = tif_path(project, branch)
            if path is not None and path != expected:
                raise SnapshotError("project and branch contradict the path")
            if (
                content["purpose"] != "inventory"
                or content["validity"] != "valid"
                or content["selection"]["kind"] != "project"
                or not content["selection"]["complete"]
            ):
                raise SnapshotError("not a complete valid inventory publication")
            revision = next(
                r
                for r in content["versionControlProvenance"]
                if r["id"] == meta["sourceRepository"]
            )
            items = tuple(
                External(
                    a["identity"]["id"], project, branch, a["scope"]["kind"], "", None
                )
                for a in content["items"]
            )
            snapshot = cls(
                project,
                branch,
                default_branch,
                revision["revisionId"],
                "",
                normalize_url(revision["repositoryUri"]),
                items,
                content,
            )
            return replace(
                snapshot, items=snapshot.for_language(meta["sourceLanguage"])
            )
        except SnapshotError:
            raise
        except (
            TIFError,
            UnicodeError,
            KeyError,
            TypeError,
            StopIteration,
            ValueError,
        ) as exc:
            raise SnapshotError(f"invalid TIF inventory: {exc}") from exc

    def for_language(self, language: str) -> tuple[External, ...]:
        """Resolve links in the requested language, then the authored language."""
        if self.tif is None:
            return self.items
        destinations = {}
        source = self.tif["project"]["sourceLanguage"]
        for d in self.tif["destinations"]:
            if d["builder"] not in PUBLISHING_BUILDERS or urlsplit(
                d["uri"]
            ).scheme not in ("http", "https"):
                continue
            if d["language"] not in (language, source):
                continue
            rank = (d["language"] == language, d["builder"] == "html")
            key = d["item"]["id"]
            if key not in destinations or rank > destinations[key][0]:
                destinations[key] = (rank, d["uri"])
        return tuple(
            replace(a, uri=destinations.get(a.id, (None, None))[1]) for a in self.items
        )

    def equivalent(self, other: Snapshot) -> bool:
        """Compare complete publications, respecting the TIF set ordering rules."""
        if self.tif is not None and other.tif is not None:
            return canonical_records(self.tif) == canonical_records(other.tif)
        return self.dumps() == other.dumps()

    def reconcile(self, prior: Snapshot) -> Snapshot:
        """Merge only presentation destinations of the identical authored model."""
        if self.tif is None or prior.tif is None or self.commit != prior.commit:
            return self
        if semantic_projection(self.tif) != semantic_projection(prior.tif):
            # External selection changes can legitimately resolve or invalidate
            # authored references without any local source edit. This is a new
            # effective semantic revision, not another presentation of the old one.
            if (
                self.tif["selection"]["externalProjects"]
                != prior.tif["selection"]["externalProjects"]
            ):
                return self
            raise SnapshotError(
                "same source revision and selection have conflicting semantic publications"
            )
        merged = {}
        for d in (*prior.tif["destinations"], *self.tif["destinations"]):
            key = (
                d["item"]["project"],
                d["item"]["id"],
                d["language"],
                d["builder"],
            )
            if key in merged and merged[key] != d:
                raise SnapshotError(
                    "conflicting destination for the same source revision, language and builder"
                )
            merged[key] = d
        return replace(
            self, tif={**self.tif, "destinations": [merged[k] for k in sorted(merged)]}
        )

    @classmethod
    def parse(cls, data: bytes, path: str) -> Snapshot:
        """Validate foreign data completely before it is used."""
        if path.endswith("/index.tracey.json"):
            return cls.parse_tif(data, path)
        try:
            content = json.loads(data)
            if content["schema_version"] != SCHEMA_VERSION:
                raise SnapshotError(f"unsupported schema {content['schema_version']!r}")
            texts = [
                content[k]
                for k in ("project", "branch", "default_branch", "commit", "committed")
            ]
            repository = content["repository"]
            if not all(isinstance(t, str) and t for t in texts) or not isinstance(
                repository, str | None
            ):
                raise SnapshotError("invalid metadata")
            project, branch = texts[:2]
            if snapshot_path(project, branch) != path:
                raise SnapshotError("project and branch contradict the path")
            items = []
            for item in content["artifacts"]:  # Legacy snapshot wire key
                identifier = parse_identifier(item["id"])
                if identifier is None or identifier.pending:
                    raise SnapshotError(f"invalid identifier {item['id']!r}")
                uri = item["uri"]
                if uri is not None and (
                    not safe_uri(uri) or urlsplit(uri).scheme not in ("http", "https")
                ):
                    raise SnapshotError(f"invalid destination {uri!r}")
                items.append(
                    External(
                        item["id"],
                        project,
                        branch,
                        str(item["kind"]),
                        str(item["title"]),
                        uri,
                    )
                )
        except SnapshotError:
            raise
        except (ValueError, KeyError, TypeError, AttributeError) as exc:
            raise SnapshotError(f"{type(exc).__name__}: {exc}") from exc
        if len({a.id for a in items}) != len(items):
            raise SnapshotError("duplicate identifiers")
        return cls(*texts, repository, tuple(items))

    def dumps(self) -> bytes:
        """Serialize without source contents that no consumer needs."""
        if self.tif is not None:
            return dump_tif(self.tif).encode("utf-8")
        content = {
            "schema_version": SCHEMA_VERSION,
            "project": self.project,
            "branch": self.branch,
            "default_branch": self.default_branch,
            "commit": self.commit,
            "committed": self.committed,
            "repository": self.repository,
            "artifacts": [  # Legacy snapshot wire key
                {"id": a.id, "kind": a.kind, "title": a.title, "uri": a.uri}
                for a in sorted(self.items, key=lambda a: natural_key(a.id))
            ],
        }
        return (json.dumps(content, ensure_ascii=False, indent=1) + "\n").encode()


def cache_directory() -> Path:
    """Return the per-user cache directory of the platform."""
    if os.environ.get("SPHINX_TRACEY_CACHE"):
        return Path(os.environ["SPHINX_TRACEY_CACHE"])
    if sys.platform == "win32" and os.environ.get("LOCALAPPDATA"):
        return Path(os.environ["LOCALAPPDATA"], "sphinx-tracey", "cache")
    base = os.environ.get("XDG_CACHE_HOME")
    return (Path(base) if base else Path.home() / ".cache") / "sphinx-tracey"


class Repository:
    """The cached inventory repository."""

    def __init__(self, url: str, cache: Path | None = None) -> None:
        self.url, self.ref = split_locator(url)
        key_material = self.url + ("\0" + self.ref if self.ref else "")
        key = hashlib.sha256(key_material.encode()).hexdigest()[:20]
        self.path = (cache or cache_directory()) / f"{key}.git"
        self.lock = self.path.with_suffix(".lock")
        self.branch: str | None = None

    def initialize(self) -> None:
        if not (self.path / "HEAD").exists():
            self.path.mkdir(parents=True, exist_ok=True)
            git("init", "--quiet", "--bare", cwd=self.path)

    def head(self) -> str | None:
        """Return the cached revision."""
        if not (self.path / "HEAD").exists():
            return None
        try:
            return (
                git("rev-parse", "--verify", "--quiet", CACHED, cwd=self.path)
                .decode()
                .strip()
            )
        except GitError:
            return None

    def fetch(self) -> str | None:
        """Update the cache; return ``None`` if the inventory is still empty."""
        self.initialize()
        if self.ref is not None:
            return self.fetch_selected()
        output = git("ls-remote", "--symref", "--", self.url, cwd=self.path).decode()
        self.branch, exists, has_refs = None, False, False
        for line in output.splitlines():
            if line.startswith("ref: refs/heads/") and line.endswith("\tHEAD"):
                self.branch = line.split()[1].removeprefix("refs/heads/")
            elif line.endswith("\tHEAD"):
                exists = True
            elif "\trefs/" in line and not line.startswith("ref: "):
                has_refs = True
        if not exists:
            if has_refs:
                raise GitError("Inventory has refs but no resolvable default HEAD")
            self.branch = self.branch or "main"
            if self.head():
                git("update-ref", "-d", CACHED, cwd=self.path)
            return None
        source = f"refs/heads/{self.branch}" if self.branch else "HEAD"
        git(
            "fetch",
            "--quiet",
            "--no-tags",
            "--depth=1",
            "--no-write-fetch-head",
            "--",
            self.url,
            f"+{source}:{CACHED}",
            cwd=self.path,
        )
        return self.head()

    def fetch_selected(self) -> str:
        """Fetch the exact storage ref without overwriting a valid cache on failure."""
        ref = self.ref
        self.branch = (
            ref.removeprefix("refs/heads/") if ref.startswith("refs/heads/") else None
        )
        temporary = CACHED + "-candidate"
        try:
            git(
                "fetch",
                "--quiet",
                "--no-tags",
                "--depth=1",
                "--no-write-fetch-head",
                "--",
                self.url,
                f"+{ref}:{temporary}",
                cwd=self.path,
            )
            revision = (
                git("rev-parse", "--verify", f"{temporary}^{{commit}}", cwd=self.path)
                .decode()
                .strip()
            )
            if not ref.startswith("refs/") and revision != ref:
                raise GitError("Inventory commit selector did not match fetched commit")
            git("update-ref", CACHED, revision, cwd=self.path)
            return revision
        finally:
            git("update-ref", "-d", temporary, cwd=self.path)

    def files(self, revision: str) -> dict[str, bytes]:
        """Return the snapshot files of a revision."""
        listing = git(
            "ls-tree",
            "-r",
            "-t",
            "-z",
            revision,
            "--",
            f"{SNAPSHOT_ROOT}/",
            cwd=self.path,
        )
        blobs = {}
        result = {}
        for entry in listing.split(b"\0"):
            if entry:
                meta, name = entry.split(b"\t", 1)
                mode, kind, digest = meta.split()
                path = name.decode(errors="replace")
                if (
                    path.startswith(f"{SNAPSHOT_ROOT}/")
                    and path.count("/") == 4
                    and path.endswith(("/snapshot.json", "/index.tracey.json"))
                ):
                    if kind == b"blob" and mode in (b"100644", b"100755"):
                        blobs[path] = digest
                    else:
                        # Presence of a malformed path must block fallback.
                        result[path] = b""
        if not blobs:
            return result
        data = git(
            "cat-file",
            "--batch",
            data=b"\n".join(blobs.values()) + b"\n",
            cwd=self.path,
        )
        position = 0
        for path in blobs:
            end = data.index(b"\n", position)
            size = int(data[position:end].split()[2])
            result[path] = data[end + 1 : end + 1 + size]
            position = end + size + 2
        return result

    def commit(
        self,
        parent: str | None,
        path: str,
        content: bytes,
        message: str,
        *,
        remove: str | None = None,
    ) -> str:
        """Change one snapshot, atomically removing its legacy path on migration."""
        blob = (
            git("hash-object", "-w", "--stdin", data=content, cwd=self.path)
            .decode()
            .strip()
        )
        with tempfile.TemporaryDirectory() as directory:
            env = {"GIT_INDEX_FILE": str(Path(directory, "index"))}
            if parent:
                git("read-tree", parent, cwd=self.path, env=env)
            git(
                "update-index",
                "--add",
                "--cacheinfo",
                f"100644,{blob},{path}",
                cwd=self.path,
                env=env,
            )
            if remove:
                git(
                    "update-index",
                    "--index-info",
                    data=f"0 {'0' * len(blob)}\t{remove}\n".encode(),
                    cwd=self.path,
                    env=env,
                )
            tree = git("write-tree", cwd=self.path, env=env).decode().strip()
        parents = ["-p", parent] if parent else []
        return (
            git(
                *self.identity(),
                "commit-tree",
                tree,
                *parents,
                "-m",
                message,
                cwd=self.path,
            )
            .decode()
            .strip()
        )

    def identity(self) -> list[str]:
        """Provide an author for environments without a configured one."""
        try:
            git("var", "GIT_COMMITTER_IDENT", cwd=self.path)
            git("var", "GIT_AUTHOR_IDENT", cwd=self.path)
        except GitError:
            return [
                "-c",
                "user.name=sphinx-tracey",
                "-c",
                "user.email=sphinx-tracey@localhost",
            ]
        return []

    def push(self, revision: str) -> None:
        """Push without force, so that a competing update is never lost."""
        options = []
        if self.ref is not None:
            if not self.ref.startswith("refs/heads/"):
                raise GitError("Inventory tag or commit is read-only")
            expected = self.head()
            parents = (
                git("rev-list", "--parents", "-n", "1", revision, cwd=self.path)
                .decode()
                .split()
            )
            if not expected or parents != [revision, expected]:
                raise GitError(
                    "Inventory update must directly extend the fetched revision"
                )
            # A normal push can recreate a branch deleted after fetch. The explicit
            # lease is a compare-and-swap guard, not permission for non-FF history:
            # the candidate is independently required to have the expected sole parent.
            options.append(f"--force-with-lease={self.ref}:{expected}")
        git(
            "push",
            "--quiet",
            *options,
            "--",
            self.url,
            f"{revision}:{self.ref or f'refs/heads/{self.branch}'}",
            cwd=self.path,
        )


@dataclass
class Synchronizer:
    """Load the effective inventory and publish the own snapshot."""

    url: str
    project: str
    context: SourceContext | None
    repository: Repository | None = None
    diagnostics: list[Diagnostic] = field(default_factory=list)
    selected: dict[str, Snapshot] = field(default_factory=dict)
    selection_records: dict[str, dict] = field(default_factory=dict)
    language: str = "en"

    revision: str | None = None
    status: str = "unavailable"

    def report(self, code: str, message: str) -> None:
        self.diagnostics.append(Diagnostic(code, message))

    # Reading (REQ-030 to REQ-032)

    def load(self) -> list[External]:
        """Synchronize and return the selected items of the other projects."""
        if self.repository is None:
            return []
        try:
            with file_lock(self.repository.lock):
                revision = self.synchronize()
                self.revision = revision
                files = self.repository.files(revision) if revision else {}
        except (GitError, OSError, LockTimeout):
            self.status = "unavailable"
            self.report(
                "inventory_unavailable",
                f"cannot read inventory cache {input_identity(self.url)}",
            )
            return []
        if any(d.code == "inventory_stale" for d in self.diagnostics):
            self.status = "stale"
        elif any(d.code == "inventory_unavailable" for d in self.diagnostics):
            self.status = "unavailable"
        else:
            self.status = "current" if revision else "empty"
        if self.context and not self.context.branch and not self.context.detached:
            self.report(
                "inventory_unavailable",
                "the branch of the sources is unknown (detached HEAD); the default "
                "branches of the other projects are used and nothing is published",
            )
        return self.select(files)

    def synchronize(self) -> str | None:
        repository = self.repository
        try:
            return repository.fetch()
        except GitError as exc:
            if exc.authentication:
                self.report(
                    "inventory_authentication",
                    f"no access to the inventory {input_identity(self.url)}",
                )
            revision = repository.head()
            if revision:
                self.report(
                    "inventory_stale",
                    f"the inventory {input_identity(self.url)} is not reachable; the cached "
                    f"revision {revision[:12]} is used",
                )
            else:
                self.report(
                    "inventory_unavailable",
                    f"the inventory {input_identity(self.url)} is not reachable and not "
                    "cached; external items are unknown",
                )
            return revision

    def select(self, files: dict[str, bytes]) -> list[External]:
        """Select exactly one snapshot per external project."""
        self.selected = {}
        self.selection_records = {}
        projects: dict[str, dict[str, Snapshot | SnapshotError]] = {}
        for path, data in sorted(
            files.items(),
            key=lambda item: (item[0].endswith("/index.tracey.json"), item[0]),
        ):
            project, branch = (unquote(part) for part in path.rsplit("/", 3)[1:3])
            try:
                snapshot: Snapshot | SnapshotError = Snapshot.parse(data, path)
            except SnapshotError as exc:
                snapshot = exc
            projects.setdefault(project, {})[branch] = snapshot
        own = projects.pop(self.project, {})
        for snapshot in own.values():
            if self.is_foreign(snapshot):
                self.report(
                    "inventory_conflict",
                    f"the project name {self.project!r} is already used by another repository",
                )
                break
        result: list[External] = []
        for project, snapshots in projects.items():
            branch = self.context.branch if self.context else None
            if branch not in snapshots:
                defaults = {
                    s.default_branch
                    for s in snapshots.values()
                    if isinstance(s, Snapshot)
                }
                if len(defaults) > 1:
                    self.selection_records[project] = {
                        "id": project,
                        "status": "unavailable",
                    }
                    self.report(
                        "inventory_unavailable",
                        f"project {project} has conflicting default branch declarations",
                    )
                    continue
                branch = next(iter(defaults)) if defaults else None
            if branch not in snapshots:
                self.selection_records[project] = {
                    "id": project,
                    "status": "unavailable",
                }
                self.report(
                    "inventory_unavailable",
                    f"project {project} has no snapshot of its default branch",
                )
                continue
            snapshot = snapshots[branch]
            if isinstance(snapshot, SnapshotError):
                self.selection_records[project] = {
                    "id": project,
                    "branch": branch,
                    "status": "invalid",
                }
                self.report(
                    "inventory_unavailable",
                    f"the snapshot of project {project}, branch {branch} is invalid",
                )
                continue
            self.selected[project] = snapshot
            result.extend(snapshot.for_language(self.language))
        return result

    def is_foreign(self, snapshot: Snapshot | SnapshotError) -> bool:
        """Detect another repository that uses the same project name."""
        repository = self.context.repository if self.context else None
        return (
            isinstance(snapshot, Snapshot)
            and None not in (repository, snapshot.repository)
            and repository != snapshot.repository
        )

    # Publication (REQ-033, REQ-034)

    def publish(self, app: Sphinx) -> list[Diagnostic]:
        """Publish the snapshot of this build if it is eligible."""
        if self.repository is None or app.builder.name not in PUBLISHING_BUILDERS:
            return []
        self.diagnostics = []
        domain = app.env.get_domain("tracey")
        try:
            reason = self.ineligible(app, domain.model)
            if reason:
                logger.info(
                    "tracey: the inventory snapshot is not published: %s", reason
                )
                return []
            snapshot = self.snapshot(app, domain.model)
            with file_lock(self.repository.lock):
                published = self.upload(snapshot)
        except (GitError, OSError, LockTimeout, TIFError, SnapshotError) as exc:
            code = (
                "inventory_authentication"
                if getattr(exc, "authentication", False)
                else "inventory_unavailable"
            )
            self.report(
                code,
                "the inventory snapshot is not published; check the destination and snapshot",
            )
        else:
            if published:
                logger.info(
                    "tracey: published %s items of %s, branch %s, commit %s",
                    len(snapshot.items),
                    snapshot.project,
                    snapshot.branch,
                    snapshot.commit[:12],
                )
        return self.diagnostics

    def ineligible(self, app: Sphinx, model: Model) -> str | None:
        """Return why this build does not represent a valid committed revision."""
        context = self.context
        if (
            model.unsafe
            or model.pending
            or any(d.severity == ERROR for d in model.diagnostics)
        ):
            return "the traceability model has errors or pending requests"
        strict = getattr(
            app, "_fail_on_warnings", getattr(app, "warningiserror", False)
        )
        if strict and getattr(app, "_warncount", 0):
            return "the strict build has warnings"
        if context is None:
            return "the sources are not in a Git repository"
        if not context.branch or not context.publishable:
            return (
                f"this is no build of a branch ({context.detached or 'detached HEAD'})"
            )
        if not context.default_branch:
            return "the default branch of the remote 'origin' is unknown"
        if repository_uri(context.root) is None:
            return "the source repository has no portable URI"
        changed = self.uncommitted(app, context)
        if changed:
            return f"{changed} is not committed"
        return None

    def uncommitted(self, app: Sphinx, context: SourceContext) -> Path | None:
        """Return a used file that differs from the commit."""
        srcdir = Path(os.path.realpath(app.srcdir))
        root = Path(os.path.realpath(context.root))
        used = {Path(os.path.realpath(Path(app.confdir, "conf.py")))}
        definitions = set()
        for document in app.env.get_domain("tracey").documents.values():
            definitions |= {
                Path(os.path.realpath(srcdir / path)) for path in document.sources
            }
        for files in app.env.dependencies.values():
            used |= {Path(os.path.realpath(srcdir / path)) for path in files}
        modified = {root / p.relative_to(context.root) for p in context.modified()}
        tracked = {root / p.relative_to(context.root) for p in context.tracked()}
        dirty = {p for p in modified if p.is_relative_to(srcdir) or p in used}
        dirty |= definitions - tracked
        for path, digest in getattr(app, "_tracey_vocabulary_sources", {}).items():
            # A vocabulary is a semantic source even outside the Sphinx source
            # directory. No publication from untracked or changed loaded bytes.
            if path not in tracked or path in modified:
                dirty.add(path)
                continue
            try:
                if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
                    dirty.add(path)
            except OSError:
                dirty.add(path)
        return min(dirty, default=None)

    def snapshot(self, app: Sphinx, model: Model, *, rendered=False) -> Snapshot:
        export = export_tif(app, model)
        if (
            getattr(app._tracey_inventory, "federated", False)
            and not export["selection"]["complete"]
        ):
            raise TIFError("federated input evidence is incomplete")
        base = str(app.config.html_baseurl or "").rstrip("/")
        export["destinations"] = []
        if app.builder.name in PUBLISHING_BUILDERS and (
            rendered or urlsplit(base).scheme in ("http", "https")
        ):
            for trace_item in model.items.values():
                item = trace_item.definition
                if item is not None:
                    target = app.builder.get_target_uri(item.docname)
                    if not base and target.endswith("/"):
                        target += "index.html"
                    if not base and not target:
                        target = "index.html"
                    uri = f"{base + '/' if base else ''}{target}#{item.anchor}"
                    if not safe_uri(uri):
                        continue
                    export["destinations"].append(
                        {
                            "item": {"project": self.project, "id": item.id},
                            "language": app.config.language or "en",
                            "builder": app.builder.name,
                            "uri": uri,
                        }
                    )
        publication = inventory_projection(
            export, relative_destinations=rendered, _generated=True
        )
        return Snapshot._from_validated_tif(
            publication, tif_path(self.project, self.context.branch)
        )

    def upload(self, snapshot: Snapshot) -> bool:
        """Commit on the latest revision; retry if another publication wins."""
        repository = self.repository
        path, content = (
            (tif_path if snapshot.tif is not None else snapshot_path)(
                snapshot.project, snapshot.branch
            ),
            snapshot.dumps(),
        )
        message = (
            f"{snapshot.project}: {snapshot.branch} at {snapshot.commit[:12]}\n\n"
            f"Source-Commit: {snapshot.commit}"
        )
        for attempt in range(1, ATTEMPTS + 1):
            parent = repository.fetch()
            files = repository.files(parent) if parent else {}
            legacy = snapshot_path(snapshot.project, snapshot.branch)
            remove = legacy if snapshot.tif is not None and legacy in files else None
            if not self.may_replace(files, path):
                return False
            if path in files and snapshot.tif is not None:
                prior = Snapshot.parse(files[path], path)
                content = snapshot.reconcile(prior).dumps()
            if files.get(path) == content and remove is None:
                return False
            revision = (
                repository.commit(parent, path, content, message, remove=remove)
                if remove
                else repository.commit(parent, path, content, message)
            )
            try:
                repository.push(revision)
            except GitError:
                # Somebody else published; look at the new state before retrying.
                if attempt == ATTEMPTS or repository.fetch() == parent:
                    raise
            else:
                git("update-ref", CACHED, revision, cwd=repository.path)
                return True
        return False

    def may_replace(self, files: dict[str, bytes], path: str) -> bool:
        """Refuse to overwrite a newer, unrelated or foreign snapshot."""
        previous = []
        for name, data in files.items():
            if name.startswith(path.rsplit("/", 2)[0] + "/"):
                try:
                    previous.append((name, Snapshot.parse(data, name)))
                except SnapshotError:
                    # An unknown source revision cannot be safely overwritten.
                    if name in (
                        path,
                        path.removesuffix("index.tracey.json") + "snapshot.json",
                    ):
                        self.report(
                            "inventory_conflict",
                            f"the published snapshot {name} is invalid and requires explicit remediation",
                        )
                        return False
                    continue
        if any(self.is_foreign(snapshot) for _, snapshot in previous):
            return False  # Reported while reading.
        prior_by_path = dict(previous)
        current = prior_by_path.get(path) or prior_by_path.get(
            path.removesuffix("index.tracey.json") + "snapshot.json"
        )
        if (
            current is None
            or current.commit == self.context.commit
            or self.context.is_ancestor(current.commit)
        ):
            return True
        if self.context.is_successor(current.commit):
            reason = "is newer than this build"
        else:
            reason = (
                "is no known ancestor of this build; fetch the complete history, or "
                f"remove {path} from the inventory if the branch was rewritten"
            )
        self.report(
            "inventory_conflict",
            f"the published snapshot of branch {current.branch} is kept, because its "
            f"commit {current.commit[:12]} {reason}",
        )
        return False


__all__: Sequence[str] = ("Repository", "Snapshot", "Synchronizer", "snapshot_path")
