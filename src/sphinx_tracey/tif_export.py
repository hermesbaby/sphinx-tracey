"""Translate witnessed model facts into TIF (REQ-057, REQ-058)."""

from __future__ import annotations

import hashlib
import os
import re
from collections import defaultdict
from datetime import UTC, datetime
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from urllib.parse import quote, urlsplit

from . import __version__
from .diagnostics import ERROR, UNSAFE
from .distributed import enrich
from .git import GitError, SourceContext, query, redact
from .git import text as git_text
from .provenance import repository_uri
from .relationships import GENERIC
from .tif import (
    TIFError,
    safe_relative,
    safe_uri,
    schema,
    scope_hash,
    validate,
    validate_generated,
)


def ref(project, text):
    return {"project": project, "id": text}


def unavailable(reason="unmapped", **fields):
    return {"kind": "unavailable", "reason": reason, **fields}


class Sources:
    """Use exactly the observed digest and safe physical path, never guess bytes."""

    def __init__(self, model, root, context):
        self.root = root.resolve()
        self.context = context
        self.records = {}
        self.raw = {}
        for observation in sorted(
            model.source_provenance, key=lambda x: x.get("path", "")
        ):
            path = observation.get("path")
            if not path or not safe_relative(path):
                continue
            uri = observation.get("uri", path)
            if not safe_relative(uri):
                continue
            record = self.record(path, uri)
            if context and observation.get("revisionId") == context.commit:
                record["repository"] = "repo-1"
            if observation["state"] != "unavailable":
                raw = self.read(path, observation.get("sha256"))
                if raw is not None:
                    record.update(
                        state=observation["state"],
                        sha256=observation["sha256"],
                        byteLength=len(raw),
                    )
                    self.raw[path] = raw

    def read(self, name, digest):
        try:
            path = self.root / name
            if (
                path.resolve() != path
                or not path.is_file()
                or not path.is_relative_to(self.root)
            ):
                return None
            raw = path.read_bytes()
            if hashlib.sha256(raw).hexdigest() == digest:
                return raw
        except (OSError, ValueError):
            return None
        return None

    def record(self, path, uri=None):
        if not path or not safe_relative(path):
            return None
        if path not in self.records:
            # Path-based ID is deterministic and independent of normalization/order.
            self.records[path] = {
                "id": "source-" + hashlib.sha256(path.encode()).hexdigest(),
                "uri": uri or path,
                "state": "unavailable",
            }
        return self.records[path]

    def approximate(self, location):
        if location is None:
            return unavailable()
        source = self.record(location.path)
        if not source:
            return unavailable()
        return unavailable(
            source=source["id"],
            **({"line": location.line} if location.line > 0 else {}),
        )

    def invocation(self, location):
        source = self.record(location.path) if location else None
        if not source:
            return None
        return {
            "source": source["id"],
            **({"line": location.line} if location.line > 0 else {}),
        }

    def range(self, value):
        if value is None:
            return None
        source = self.records.get(value.path)
        if source is None or source.get("sha256") != value.sha256:
            return None
        if "encoding" in source and source["encoding"] != value.encoding:
            return None
        source["encoding"] = value.encoding
        region = {
            "startLine": value.start_line,
            "startColumn": value.start_column,
            "endLine": value.end_line,
            "endColumn": value.end_column,
            "byteOffset": value.span.start,
            "byteLength": value.span.end - value.span.start,
        }
        result = {"kind": "range", "source": source["id"], "region": region}
        if value.placements:
            chain = []
            for placement in value.placements:
                mapped = self.range(placement)
                if not mapped:
                    return None
                chain.append({"source": mapped["source"], "region": mapped["region"]})
            result["placements"] = chain
        return result

    def generated(self, generated):
        invocation = self.invocation(generated.invocation)
        if invocation is None:
            return unavailable("unsupported")
        dependencies = []
        for name in (generated.data, generated.template, *generated.templates):
            record = self.record(name)
            if record and record["id"] not in dependencies:
                dependencies.append(record["id"])
        return {
            "kind": "generated",
            "invocation": invocation,
            "directive": generated.directive,
            "dependencies": dependencies,
        }

    def location(self, value, approximate=None, resource=None, generated=None):
        if generated is not None:
            return self.generated(generated)
        if resource is not None:
            source = self.records.get(resource.path)
            if source and source.get("sha256") == resource.digest:
                return {
                    "kind": "native",
                    "source": source["id"],
                    "locator": resource.locator,
                    "textOffset": max(0, approximate.column),
                }
            return unavailable("missing")
        return self.range(value) or self.approximate(approximate)

    def scope(self, item, include_content):
        if item.generated:
            location = self.generated(item.generated)
            if location["kind"] == "generated":
                return {
                    "kind": item.kind,
                    "status": "generated",
                    "fragments": [{"location": location}],
                }
        fragments = []
        pieces = []
        status = item.scope_status
        missing = defaultdict(list)
        for entry in item.scope_unavailable:
            missing[entry.get("afterFragment", 0)].append(entry)

        def insert_unavailable(index):
            for entry in missing[index]:
                from .diagnostics import Location
                from .model import Generated

                approximate = Location(entry.get("path", ""), entry.get("line", 0))
                if entry.get("kind") == "generated":
                    generated = Generated(
                        entry["directive"],
                        approximate,
                        entry.get("data"),
                        entry.get("template"),
                        tuple(entry.get("templates", ())),
                    )
                    location = self.generated(generated)
                else:
                    location = self.approximate(approximate)
                fragments.append({"location": location})

        for index, value in enumerate(item.scope_ranges):
            insert_unavailable(index)
            location = self.range(value)
            if location is None:
                status = "partial"
                fragments.append({"location": unavailable("missing")})
                continue
            piece = self.raw[value.path][value.span.start : value.span.end]
            pieces.append(piece)
            fragment = {"location": location}
            if include_content:
                try:
                    text = piece.decode(value.encoding)
                    if text.encode(value.encoding) == piece:
                        fragment.update(text=text, textKind="authored")
                except (UnicodeError, LookupError):
                    pass
            fragments.append(fragment)
        insert_unavailable(len(item.scope_ranges))
        if not fragments or all(
            f["location"]["kind"] == "unavailable" for f in fragments
        ):
            status, fragments = "unavailable", []
        elif status != "generated" and any(
            f["location"]["kind"] != "range" for f in fragments
        ):
            status = "partial"
        result = {"kind": item.kind, "status": status, "fragments": fragments}
        if status == "exact":
            result["contentSha256"] = scope_hash(pieces)
        return result


def _build(app, context):
    toolchain = {"tracey": __version__}
    for name in (
        "sphinx",
        "myst-parser",
        "docutils",
        "sphinx-design",
        "sphinxcontrib-datatemplates",
        "sphinxcontrib-plantuml",
        "sphinxcontrib-mermaid",
    ):
        try:
            toolchain[name] = version(name)
        except PackageNotFoundError:
            pass
    import platform

    toolchain["python"] = platform.python_version()
    result = {"toolchain": toolchain}
    if context:
        try:
            status = git_text(
                "--no-optional-locks", "status", "--porcelain", cwd=context.root
            )
            result["workingTree"] = "dirty" if status else "clean"
        except GitError:
            result["workingTree"] = "unavailable"
    if getattr(app, "_tracey_started", None):
        result["started"] = app._tracey_started
    result["finished"] = datetime.now(UTC).isoformat()
    run = os.environ.get("GITHUB_RUN_ID", "")
    repository = os.environ.get("GITHUB_REPOSITORY", "")
    if re.fullmatch(r"[0-9]+", run) and re.fullmatch(
        r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repository
    ):
        result.update(provider="github-actions", runId=run)
        attempt = os.environ.get("GITHUB_RUN_ATTEMPT", "")
        if re.fullmatch(r"[1-9][0-9]*", attempt):
            result["attempt"] = int(attempt)
        # Do not export arbitrary environment URLs or credentials.
        server = os.environ.get("GITHUB_SERVER_URL", "https://github.com")
        if re.fullmatch(r"https://[A-Za-z0-9.-]+(?::[0-9]+)?", server):
            result["runUrl"] = f"{server}/{repository}/actions/runs/{run}"
    return result


def _message(text, root):
    text = redact(text).replace(str(root), "<source>")
    # Git or OS error details may contain arbitrary credential-bearing URLs or absolute paths.
    text = re.sub(r"(?:https?|ssh|git)://[^\s'\"<>]+", "<url>", text)
    return re.sub(r"(?<!\w)(?:[A-Za-z]:[\\/]|/)[^\s'\"<>]+", "<path>", text)


def export_tif(app, model, *, content=False, documents=()):
    """Build a validated local TIF export; legacy interfaces remain untouched."""
    root = Path(app.srcdir)
    context = SourceContext.discover(root)
    project = str(app.config.project)
    language = app.config.language or "en"
    from .localization import source_language

    meta = {"id": project, "sourceLanguage": source_language(app.config)}
    if app.config.version:
        meta["version"] = str(app.config.version)
    repos = []
    if context:
        repo = {"id": "repo-1", "revisionId": context.commit}
        uri = repository_uri(context.root)
        if uri and safe_uri(uri, repository=True):
            repo["repositoryUri"] = uri
        if context.branch:
            repo["branch"] = meta["branch"] = context.branch
        if context.default_branch:
            meta["defaultBranch"] = context.default_branch
        tag = query(
            "describe", "--exact-match", "--tags", context.commit, cwd=context.root
        )
        if tag:
            repo["revisionTag"] = tag
        repos.append(repo)
        meta["sourceRepository"] = repo["id"]
    sources = Sources(model, root, context)
    external = {}
    items = []
    destinations = []
    refs = {
        a.id: ref(a.external.project if a.external else project, a.id)
        for a in model.items.values()
    }
    selected_docs = set(documents)
    if selected_docs - app.env.found_docs:
        raise TIFError("document projection contains unknown document names")

    def definition(item):
        return {
            "document": item.docname,
            "marker": sources.location(
                item.marker_range, item.location, generated=item.generated
            ),
            "scope": sources.scope(
                item, content and (not selected_docs or item.docname in selected_docs)
            ),
            **({"title": item.title} if item.title else {}),
        }

    for trace_item in model.items.values():
        record = {"identity": refs[trace_item.id]}
        if trace_item.definition:
            item = trace_item.definition
            record.update(definition(item))
            if trace_item.parent:
                record["parent"] = refs[trace_item.parent]
            # These are actual native anchors; HTML route is the Sphinx standalone convention.
            suffix = (
                app.config.html_link_suffix or app.config.html_file_suffix or ".html"
            )
            uri = (
                quote(item.docname, safe="/")
                + suffix
                + "#"
                + quote(item.anchor, safe="-_.:")
            )
        else:
            item = trace_item.external
            external[item.project] = {
                "id": item.project,
                "branch": item.branch,
                "status": "selected",
                "format": "legacy",
            }
            record.update(
                marker=unavailable("legacy"),
                scope={"kind": item.kind, "status": "unavailable", "fragments": []},
            )
            if item.title:
                record["title"] = item.title
            uri = item.uri
        items.append(record)
        if uri and safe_uri(uri):
            destinations.append(
                {
                    "item": record["identity"],
                    "language": language,
                    "builder": "html",
                    "uri": uri,
                }
            )
    occurrences = []
    index = defaultdict(list)
    by_position = defaultdict(list)
    for number, item in enumerate(model.occurrences, 1):
        occurrence = {
            "id": f"occ-{number:09d}",
            "declaringProject": project,
            "document": item.docname,
            "target": item.target,
            "status": item.status,
            "location": sources.location(
                item.physical_range, item.location, item.resource, item.generated
            ),
        }
        if item.owner is not None:
            occurrence["owner"] = refs[item.owner]
        if item.status == "resolved":
            occurrence["resolved"] = refs[item.target]
        if item.relationship:
            occurrence["relationship"] = item.relationship
        if item.resource:
            placement = sources.invocation(item.resource.placement)
            if placement:
                occurrence["placement"] = placement
        occurrences.append(occurrence)
        by_position[item.docname, item.location, item.target].append(occurrence)
        index[
            item.docname,
            item.location,
            item.target,
            item.relationship,
            item.physical_range,
            item.resource,
            item.generated,
        ].append(occurrence)
    edges = []
    for edge, witnesses in model.edges.items():
        evidence = []
        for witness in witnesses:
            if witness.declaring_project:
                continue
            target = edge.target if witness.direction == "forward" else edge.source
            key = (
                witness.docname,
                witness.location,
                target,
                edge.type if edge.type != GENERIC else None,
                witness.physical_range,
                witness.resource,
                witness.generated,
            )
            candidates = index.get(key, [])
            if not candidates:
                # Explicit user-defined 'references' uses a typed occurrence; do not infer missing evidence.
                candidates = index.get((*key[:3], edge.type, *key[4:]), [])
            if not candidates:
                raise TIFError(f"missing occurrence witness for {edge.type} edge")
            for occurrence in candidates:
                record = {
                    "declaringProject": project,
                    "occurrence": occurrence["id"],
                    "direction": witness.direction,
                }
                if witness.subject:
                    record["subject"] = refs[witness.subject]
                if witness.phrase:
                    record["phrase"] = witness.phrase
                if witness.subject_location:
                    subjects = by_position[
                        witness.docname, witness.subject_location, witness.subject
                    ]
                    if len(subjects) == 1:
                        record["subjectOccurrence"] = subjects[0]["id"]
                        record["subjectLocation"] = subjects[0]["location"]
                    else:
                        record["subjectLocation"] = sources.approximate(
                            witness.subject_location
                        )
                if witness.header_location:
                    record["headerLocation"] = sources.approximate(
                        witness.header_location
                    )
                if record not in evidence:
                    evidence.append(record)
        if not evidence:
            continue
        edges.append(
            {
                "source": refs[edge.source],
                "type": edge.type,
                "target": refs[edge.target],
                "evidence": sorted(
                    evidence,
                    key=lambda e: (
                        e["declaringProject"],
                        e["occurrence"],
                        e["direction"],
                    ),
                ),
            }
        )
    types = defaultdict(lambda: defaultdict(set))
    types[GENERIC]
    for predicate in app.env.get_domain("tracey").vocabulary.phrases.values():
        types[predicate.type][predicate.direction].add(predicate.phrase)
    for edge in edges:
        types[edge["type"]]
    pending = [{"id": p.id, **definition(p)} for p in model.pending]
    diagnostics = []
    for d in model.diagnostics:
        row = {
            "code": f"tracey.{d.code}",
            "severity": d.severity,
            "message": _message(d.message, root.resolve()),
        }
        if d.location:
            row["location"] = sources.approximate(d.location)
        if d.related:
            row["related"] = [sources.approximate(r) for r in d.related]
        diagnostics.append(row)
    if selected_docs:
        occurrences = [o for o in occurrences if o["document"] in selected_docs]
        occurrence_ids = {o["id"] for o in occurrences}
        edges = [
            dict(
                e,
                evidence=[
                    v for v in e["evidence"] if v["occurrence"] in occurrence_ids
                ],
            )
            for e in edges
        ]
        edges = [e for e in edges if e["evidence"]]
        keep = {
            a["identity"]["id"] for a in items if a.get("document") in selected_docs
        }
        keep |= {e[k]["id"] for e in edges for k in ("source", "target")}
        keep |= {
            o[k]["id"] for o in occurrences for k in ("owner", "resolved") if k in o
        }
        parents = {
            a["identity"]["id"]: a["parent"]["id"] for a in items if "parent" in a
        }
        for text in list(keep):
            while text in parents and parents[text] not in keep:
                text = parents[text]
                keep.add(text)
        items = [a for a in items if a["identity"]["id"] in keep]
        destinations = [d for d in destinations if d["item"]["id"] in keep]
        pending = [p for p in pending if p["document"] in selected_docs]
    unavailable_inputs = any(
        s["state"] == "unavailable" for s in sources.records.values()
    )
    external_gap = bool(external) or any(
        d.code
        in {"inventory_stale", "inventory_unavailable", "inventory_authentication"}
        for d in model.diagnostics
    )
    invalid = any(d.severity == ERROR or d.code in UNSAFE for d in model.diagnostics)
    selection = {
        "kind": "documents" if selected_docs else "project",
        "complete": not (selected_docs or unavailable_inputs or external_gap),
        "externalProjects": sorted(external.values(), key=lambda p: p["id"]),
    }
    if selected_docs:
        selection["documents"] = sorted(selected_docs)
    result = {
        "$schema": schema()["$id"],
        "format": "tracey-interchange",
        "schemaVersion": 1,
        "purpose": "export",
        "contentProfile": "content-inclusive" if content else "reference-only",
        "project": meta,
        "selection": selection,
        "validity": "invalid" if invalid else "unknown" if external_gap else "valid",
        "versionControlProvenance": repos,
        "sources": sorted(sources.records.values(), key=lambda s: s["id"]),
        "build": _build(app, context),
        "items": sorted(
            items, key=lambda a: (a["identity"]["project"], a["identity"]["id"])
        ),
        "pending": sorted(
            pending, key=lambda p: (p["id"], p["document"], str(p["marker"]))
        ),
        "relationshipTypes": [
            {"key": key, **{d: sorted(phrases) for d, phrases in sorted(spec.items())}}
            for key, spec in sorted(types.items())
        ],
        "occurrences": occurrences,
        "relationships": sorted(
            edges,
            key=lambda e: (
                e["source"]["project"],
                e["source"]["id"],
                e["type"],
                e["target"]["project"],
                e["target"]["id"],
            ),
        ),
        "diagnostics": diagnostics,
        "destinations": sorted(
            destinations,
            key=lambda d: (
                d["item"]["project"],
                d["item"]["id"],
                d["language"],
                d["builder"],
            ),
        ),
    }
    inventory = getattr(app, "_tracey_inventory", None)
    if inventory and getattr(inventory, "input_records", []):
        result["schemaVersion"] = 2
        result["$schema"] = schema(2)["$id"]
        result["selection"]["inventoryInputs"] = inventory.input_records
    if inventory and (
        inventory.selected
        or inventory.selection_records
        or result["schemaVersion"] == 2
    ):
        enrich(
            result,
            inventory.selected,
            include_imported=not selected_docs,
            unavailable_projects=inventory.selection_records.values(),
        )
    validate_generated(result)
    return result


def inventory_projection(export, *, relative_destinations=False, _generated=False):
    """Project a complete, committed local export onto the publication contract."""
    from copy import deepcopy

    if _generated:
        validate_generated(export)
    else:
        validate(export)
    if (
        export["purpose"] != "export"
        or export["contentProfile"] != "reference-only"
        or export["selection"]["kind"] != "project"
        or export["validity"] == "invalid"
        or any(
            item["status"] not in {"current", "empty"}
            for item in export["selection"].get("inventoryInputs", [])
        )
        or export["pending"]
        or any(s["state"] != "committed" for s in export["sources"])
        or any(
            d["code"]
            in {
                "tracey.inventory_stale",
                "tracey.inventory_unavailable",
                "tracey.inventory_authentication",
                "tracey.inventory_conflict",
            }
            for d in export["diagnostics"]
        )
    ):
        raise TIFError("export is not eligible for complete committed publication")
    result = deepcopy(export)
    project = result["project"]["id"]
    result.pop("build", None)
    result["purpose"] = "inventory"
    # The local federation input graph must never be published to another repository.
    result["schemaVersion"] = 1
    result["$schema"] = schema(1)["$id"]
    result["selection"].pop("inventoryInputs", None)
    for selected in result["selection"]["externalProjects"]:
        selected.pop("inventoryInputs", None)
    result["validity"] = "valid"
    result["selection"]["complete"] = True
    result["items"] = [
        a for a in result["items"] if a["identity"]["project"] == project
    ]
    for trace_item in result["items"]:
        trace_item.pop("title", None)
    result["destinations"] = [
        d
        for d in result["destinations"]
        if d["item"]["project"] == project
        and (relative_destinations or urlsplit(d["uri"]).scheme in ("http", "https"))
    ]
    result["occurrences"] = [
        o for o in result["occurrences"] if o["declaringProject"] == project
    ]
    for edge in result["relationships"]:
        edge["evidence"] = [
            e for e in edge["evidence"] if e["declaringProject"] == project
        ]
        for evidence in edge["evidence"]:
            evidence.pop("phrase", None)
    result["relationships"] = [e for e in result["relationships"] if e["evidence"]]
    authored_types = {e["type"] for e in result["relationships"]} | {
        o["relationship"] for o in result["occurrences"] if "relationship" in o
    }
    result["relationshipTypes"] = [
        {"key": t["key"]}
        for t in result["relationshipTypes"]
        if t["key"] in authored_types
    ]
    result["diagnostics"] = [
        d for d in result["diagnostics"] if d["code"] != "tracey.inventory_incomplete"
    ]
    for diagnostic in result["diagnostics"]:
        diagnostic.pop("message", None)
    external = {
        ref["project"]
        for edge in result["relationships"]
        for ref in (edge["source"], edge["target"])
        if ref["project"] != project
    }
    external |= {
        o["resolved"]["project"]
        for o in result["occurrences"]
        if "resolved" in o and o["resolved"]["project"] != project
    }
    result["selection"]["externalProjects"] = [
        p for p in result["selection"]["externalProjects"] if p["id"] in external
    ]
    own = result["project"]["sourceRepository"]
    repos = {own} | {
        p["repository"]
        for p in result["selection"]["externalProjects"]
        if "repository" in p
    }
    result["versionControlProvenance"] = [
        r for r in result["versionControlProvenance"] if r["id"] in repos
    ]
    result["sources"] = [s for s in result["sources"] if s.get("repository") == own]
    validate_generated(result)
    return result
