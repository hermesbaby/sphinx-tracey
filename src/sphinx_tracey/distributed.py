"""Combine authoritative project publications without changing their authorship."""

from __future__ import annotations

import hashlib
import re
from copy import deepcopy

from .tif import identity


def version(branch, revision):
    """Retain a witnessed target version, never invent a legacy value."""
    if branch and re.fullmatch(r"(?:[0-9a-f]{40}|[0-9a-f]{64})", revision or ""):
        return {"branch": branch, "revisionId": revision}
    return None


def namespace(project, revision, key):
    """Separate source IDs, repository IDs and occurrence IDs by publication."""
    return (
        "foreign-"
        + hashlib.sha256(("\0".join((project, revision, key))).encode()).hexdigest()
    )


def remap(value, sources, occurrences):
    """Copy wire records, changing only document-local IDs."""
    if isinstance(value, list):
        return [remap(item, sources, occurrences) for item in value]
    if not isinstance(value, dict):
        return value
    result = {k: remap(v, sources, occurrences) for k, v in value.items()}
    if isinstance(value.get("source"), str):
        result["source"] = sources[value["source"]]
    if value.get("kind") == "generated":
        result["dependencies"] = [sources[d] for d in value["dependencies"]]
    for key in ("occurrence", "subjectOccurrence"):
        if key in value:
            result[key] = occurrences[value[key]]
    return result


def enrich(export, selected, *, include_imported=True, unavailable_projects=()):
    """Import selected, validated publications; never follow their dependencies."""
    project = export["project"]["id"]
    artifacts = {identity(a["identity"]): a for a in export["artifacts"]}
    destinations = {
        (identity(d["artifact"]), d["language"], d["builder"]): d
        for d in export["destinations"]
    }
    occurrences = {o["id"]: o for o in export["occurrences"]}
    types = {t["key"]: t for t in export["relationshipTypes"]}
    edges = {
        (identity(e["source"]), e["type"], identity(e["target"])): e
        for e in export["relationships"]
    }
    descriptions = {p["id"]: p for p in export["selection"]["externalProjects"]}
    descriptions.update((p["id"], p) for p in unavailable_projects)
    versions = {
        name: version(snapshot.branch, snapshot.commit)
        for name, snapshot in selected.items()
    }
    own_repository = next(
        (
            r
            for r in export["versionControlProvenance"]
            if r["id"] == export["project"].get("sourceRepository")
        ),
        None,
    )
    versions[project] = version(
        export["project"].get("branch"),
        own_repository["revisionId"] if own_repository else None,
    )
    # Wire metadata describes the selected version, not a version the remote
    # publisher happened to refer to at some earlier build.
    incomplete = any(
        (p.get("format") == "legacy" and p["id"] not in selected)
        or p["status"] in {"invalid", "unavailable"}
        for p in descriptions.values()
    )
    unavailable = any(
        i["status"] not in {"current", "empty"}
        for i in export["selection"].get("inventoryInputs", [])
    ) or any(
        d["code"]
        in {
            "tracey.inventory_unavailable",
            "tracey.inventory_stale",
            "tracey.inventory_authentication",
            "tracey.inventory_conflict",
        }
        for d in export["diagnostics"]
    )
    for name, snapshot in sorted(selected.items()):
        # In a federated export the project has its own input witnesses. A
        # stale unrelated input does not make this selected project stale.
        previous = descriptions.get(name, {})
        status = (
            previous.get("status")
            if "inventoryInputs" in previous
            else (
                "stale"
                if any(
                    d["code"] == "tracey.inventory_stale" for d in export["diagnostics"]
                )
                else "selected"
            )
        )
        description = {
            "id": name,
            "branch": snapshot.branch,
            "status": status,
            "format": "tif" if snapshot.tif is not None else "legacy",
        }
        if "inventoryInputs" in previous:
            description["inventoryInputs"] = previous["inventoryInputs"]
        if versions[name]:
            description["revisionId"] = versions[name]["revisionId"]
        descriptions[name] = description
        if snapshot.tif is None:
            incomplete = True
            continue
        model = snapshot.tif
        repo = deepcopy(
            next(
                r
                for r in model["versionControlProvenance"]
                if r["id"] == model["project"]["sourceRepository"]
            )
        )
        repo["id"] = namespace(name, snapshot.commit, "repository:" + repo["id"])
        export["versionControlProvenance"].append(repo)
        description["repository"] = repo["id"]
        source_ids = {
            s["id"]: namespace(name, snapshot.commit, "source:" + s["id"])
            for s in model["sources"]
        }
        occurrence_ids = {
            o["id"]: namespace(name, snapshot.commit, "occurrence:" + o["id"])
            for o in model["occurrences"]
        }
        imported_sources = []
        for source in model["sources"]:
            item = deepcopy(source)
            item["id"] = source_ids[source["id"]]
            item["repository"] = repo["id"]
            imported_sources.append(item)
        export["sources"].extend(imported_sources)
        for artifact in model["artifacts"]:
            key = identity(artifact["identity"])
            if key not in artifacts:
                if include_imported:
                    incomplete = True  # ambiguous identity excluded by the registry
                continue
            item = remap(artifact, source_ids, occurrence_ids)
            if "parent" in item and identity(item["parent"]) not in artifacts:
                item.pop("parent")
                incomplete = True
            artifacts[key] = item
        # The publication, not the current consumer locale, determines the
        # language, native builder and destination of each remote artifact.
        destinations = {
            key: value for key, value in destinations.items() if key[0][0] != name
        }
        for destination in model["destinations"]:
            key = identity(destination["artifact"])
            if key in artifacts:
                destinations[key, destination["language"], destination["builder"]] = (
                    deepcopy(destination)
                )
        if not include_imported:
            continue
        for t in model["relationshipTypes"]:
            types.setdefault(t["key"], {"key": t["key"]})
        # A foreign assertion whose endpoint is absent is not a current edge.
        # Mark the effective graph incomplete rather than manufacturing a target.
        for occurrence in model["occurrences"]:
            if any(
                identity(occurrence[k]) not in artifacts
                for k in ("resolved", "owner")
                if k in occurrence
            ):
                incomplete = True
                continue
            item = remap(occurrence, source_ids, occurrence_ids)
            item["id"] = occurrence_ids[occurrence["id"]]
            if "resolved" in item and item["resolved"]["project"] != name:
                target_project = item["resolved"]["project"]
                if "resolvedVersion" not in item:
                    observed = next(
                        (
                            p
                            for p in model["selection"]["externalProjects"]
                            if p["id"] == target_project
                        ),
                        {},
                    )
                    known = version(observed.get("branch"), observed.get("revisionId"))
                    if known:
                        item["resolvedVersion"] = known
                current = versions.get(target_project)
                if not current or current != item.get("resolvedVersion"):
                    incomplete = True
            occurrences[item["id"]] = item
        for edge in model["relationships"]:
            key = identity(edge["source"]), edge["type"], identity(edge["target"])
            if key[0] not in artifacts or key[2] not in artifacts:
                incomplete = True
                continue
            item = remap(edge, source_ids, occurrence_ids)
            item["evidence"] = [
                e
                for e in item["evidence"]
                if e["occurrence"] in occurrences
                and (
                    "subjectOccurrence" not in e
                    or e["subjectOccurrence"] in occurrences
                )
            ]
            if len(item["evidence"]) != len(edge["evidence"]):
                incomplete = True
            if not item["evidence"]:
                continue
            if key in edges:
                edges[key]["evidence"].extend(
                    e for e in item["evidence"] if e not in edges[key]["evidence"]
                )
            else:
                edges[key] = item
    for occurrence in occurrences.values():
        if occurrence["declaringProject"] == project and "resolved" in occurrence:
            known = versions.get(occurrence["resolved"]["project"])
            if occurrence["resolved"]["project"] != project and known:
                occurrence["resolvedVersion"] = known
    export["artifacts"] = [artifacts[k] for k in sorted(artifacts)]
    export["destinations"] = [destinations[k] for k in sorted(destinations)]
    export["occurrences"] = [occurrences[k] for k in sorted(occurrences)]
    export["relationshipTypes"] = [types[k] for k in sorted(types)]
    export["relationships"] = [edges[k] for k in sorted(edges)]
    export["selection"]["externalProjects"] = [
        descriptions[k] for k in sorted(descriptions)
    ]
    export["selection"]["complete"] = not (
        incomplete
        or unavailable
        or not include_imported
        or any(s["state"] == "unavailable" for s in export["sources"])
    )
    if export["validity"] != "invalid":
        export["validity"] = "unknown" if incomplete or unavailable else "valid"
    if incomplete and not any(
        d["code"] == "tracey.inventory_incomplete" for d in export["diagnostics"]
    ):
        export["diagnostics"].append(
            {
                "code": "tracey.inventory_incomplete",
                "severity": "warning",
                "message": "Some distributed evidence is unavailable, legacy or refers to another selected revision.",
            }
        )
    return export
