"""Rendered output indexes and read-only direct inventory inputs (REQ-069, REQ-070, ADR-026)."""

from __future__ import annotations

import hashlib
import os
import tempfile
from http.client import HTTPException
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urljoin, urlsplit
from urllib.request import HTTPRedirectHandler, build_opener

from .git import SourceContext
from .inventory import Snapshot, SnapshotError, Synchronizer, cache_directory
from .inventory_config import input_identity
from .locking import LockTimeout, file_lock
from .tif import TIFError, dumps, safe_uri
from .tif_export import export_tif

MAX_BYTES = 32 * 1024 * 1024
RENDERED = {"html", "dirhtml", "latex"}


def atomic_write(path, data):
    """Replace only after the complete file was written."""
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as handle:
        temporary = Path(handle.name)
        try:
            handle.write(data)
            handle.close()
            os.replace(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)


def write_rendered_index(app):
    """Publish a content-free inventory if eligible; otherwise a preview export."""
    if app.builder.name not in RENDERED:
        return
    model = app.env.get_domain("tracey").model
    context = SourceContext.discover(Path(app.srcdir))
    sync = Synchronizer("", str(app.config.project), context)
    data = None
    if sync.project not in {"", "Project name not set"} and not sync.ineligible(
        app, model
    ):
        try:
            data = sync.snapshot(app, model, rendered=True).tif
        except (TIFError, SnapshotError):
            pass
    if data is None:
        data = export_tif(app, model)
        if app.builder.name == "latex":
            data["destinations"] = [
                d
                for d in data["destinations"]
                if d["item"]["project"] != data["project"]["id"]
            ]
    atomic_write(Path(app.outdir) / "index.tracey.json", dumps(data).encode("utf-8"))


class NoRedirect(HTTPRedirectHandler):
    """Require the configured URL to name the publication directly."""

    def redirect_request(self, *args, **kwargs):
        return None


class DirectIndex(Synchronizer):
    """A single explicit publication, without Git or transitive retrieval."""

    content_sha256 = None

    def read(self):
        if urlsplit(self.url).scheme in {"http", "https"}:
            with build_opener(NoRedirect()).open(self.url, timeout=15) as stream:
                data = stream.read(MAX_BYTES + 1)
        else:
            with Path(self.url).open("rb") as stream:
                data = stream.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise SnapshotError("index exceeds size limit")
        return data

    def parse(self, data):
        snapshot = Snapshot.parse_tif(data, None)
        if urlsplit(self.url).scheme in {"http", "https"}:
            for destination in snapshot.tif["destinations"]:
                if not urlsplit(destination["uri"]).scheme:
                    destination["uri"] = urljoin(self.url, destination["uri"])
                    if not safe_uri(destination["uri"]):
                        raise SnapshotError("unsafe resolved destination")
        else:
            # A filesystem-relative URL is not relative to the consumer's site.
            # Do not leak absolute host paths or invent a network destination.
            snapshot.tif["destinations"] = [
                d
                for d in snapshot.tif["destinations"]
                if urlsplit(d["uri"]).scheme in {"http", "https"}
            ]
        return snapshot

    def load(self):
        self.selected = {}
        self.selection_records = {}
        self.diagnostics = []
        self.content_sha256 = None
        self.status = "unavailable"
        cache = cache_directory() / (input_identity(self.url) + ".json")
        try:
            cache.parent.mkdir(parents=True, exist_ok=True)
            with file_lock(cache.with_suffix(".lock")):
                try:
                    data = self.read()
                except (OSError, HTTPException) as exc:
                    if isinstance(exc, HTTPError) and exc.code in {401, 403}:
                        self.report(
                            "inventory_authentication", "no access to the direct index"
                        )
                    with cache.open("rb") as stream:
                        data = stream.read(MAX_BYTES + 1)
                    if len(data) > MAX_BYTES:
                        raise SnapshotError("cached index exceeds size limit") from None
                    self.status = "stale"
                snapshot = self.parse(data)
                if self.status == "stale":
                    self.report(
                        "inventory_stale",
                        "direct index is unreachable; cached publication is used",
                    )
                else:
                    atomic_write(cache, data)
                    self.status = "current"
                self.content_sha256 = hashlib.sha256(data).hexdigest()
        except (OSError, HTTPException, LockTimeout, SnapshotError, ValueError):
            self.status = "unavailable"
            self.report(
                "inventory_unavailable", "direct index is unavailable or invalid"
            )
            return []
        if snapshot.project == self.project:
            if self.is_foreign(snapshot):
                self.report(
                    "inventory_conflict", "direct index has the local project identity"
                )
            return []
        # An explicitly located document chooses its exact source revision.
        self.selected[snapshot.project] = snapshot
        return snapshot.for_language(self.language)
