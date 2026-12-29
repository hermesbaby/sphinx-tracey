"""Independent, offline TIF reader and semantic checks (REQ-054, REQ-060)."""

from __future__ import annotations

import codecs
import hashlib
import json
from collections.abc import Mapping
from copy import deepcopy
from functools import lru_cache
from importlib.resources import files
from pathlib import Path
from urllib.parse import unquote, urlsplit

from jsonschema import Draft202012Validator
from jsonschema_rs import Draft202012Validator as CompiledValidator
from referencing import Registry

from .diagnostics import UNSAFE
from .inventory_config import InventoryConfigurationError, canonical_ref
from .sources import source_codec
from .syntax import parse_identifier


class TIFError(ValueError):
    """The interchange file violates its structural or semantic contract."""


@lru_cache(maxsize=2)
def schema(version=1):
    if type(version) is not int or version not in (1, 2):
        raise TIFError("unsupported TIF schema version")
    data = json.loads(
        files("sphinx_tracey")
        .joinpath(f"schemas/tif-{version}.schema.json")
        .read_text(encoding="utf-8")
    )
    Draft202012Validator.check_schema(data)
    return data


@lru_cache(maxsize=2)
def _schema_validator(version: int):
    """Compile the bundled schema once, with all external retrieval disabled."""
    return CompiledValidator(schema(version), offline=True)


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise TIFError(f"duplicate JSON key {key!r}")
        result[key] = value
    return result


def _constant(value):
    raise TIFError(f"nonfinite JSON value {value}")


def loads(text: str) -> dict:
    try:
        model = json.loads(text, object_pairs_hook=_pairs, parse_constant=_constant)
    except (ValueError, RecursionError) as exc:
        raise TIFError(str(exc)) from exc
    validate(model)
    return model


def load(path: Path) -> dict:
    """Load a local file; never follow schema, source or destination URLs."""
    try:
        return loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError) as exc:
        raise TIFError(str(exc)) from exc


def dumps(model: dict) -> str:
    return (
        json.dumps(
            model,
            ensure_ascii=False,
            allow_nan=False,
            sort_keys=True,
            separators=(",", ":"),
        )
        + "\n"
    )


def _require(condition, message: str):
    if not condition:
        raise TIFError(message)


def identity(ref):
    return ref["project"], ref["id"]


def unique(items, key, label):
    indexed = {}
    for item in items:
        name = key(item)
        if name in indexed:
            raise TIFError(f"duplicate {label}: {name!r}")
        indexed[name] = item
    return indexed


def safe_relative(value):
    return bool(value) and not (
        value.startswith("/")
        or "\\" in value
        or ":" in value.split("/")[0]
        or any(p in {"", ".", ".."} for p in value.split("/"))
        or any(ord(c) < 32 for c in value)
    )


def safe_uri(uri, repository=False):
    try:
        parts = urlsplit(uri)
        if (
            any(ord(c) < 32 for c in uri)
            or "\\" in uri
            or parts.username is not None
            or parts.password is not None
            or parts.query
        ):
            return False
        if parts.scheme:
            if (
                parts.scheme
                not in (
                    {"https", "http", "ssh", "git"} if repository else {"https", "http"}
                )
                or not parts.hostname
            ):
                return False
            if repository and parts.fragment:
                return False
            return True
        return (
            not repository and not parts.netloc and safe_relative(unquote(parts.path))
        )
    except ValueError:
        return False


def _coordinates(region, record):
    start = region["startLine"], region["startColumn"]
    end = region["endLine"], region["endColumn"]
    _require(start < end, "range is empty or reversed")
    if "byteOffset" in region:
        _require(
            record["state"] != "unavailable"
            and "byteLength" in record
            and bool(record.get("encoding")),
            "byte range has no source byte witness",
        )
        _require(
            region["byteOffset"] + region["byteLength"] <= record["byteLength"]
            and region["byteLength"] > 0,
            "range outside source byte bounds",
        )


def _locations(value, sources):
    if isinstance(value, dict):
        if "source" in value and isinstance(value["source"], str):
            record = sources.get(value["source"])
            _require(record is not None, "unknown location source")
            if "region" in value:
                _coordinates(value["region"], record)
        if value.get("kind") == "generated":
            _require(
                all(d in sources for d in value["dependencies"]),
                "unknown generated dependency",
            )
        for child in value.values():
            if isinstance(child, (dict, list)):
                _locations(child, sources)
    elif isinstance(value, list):
        for child in value:
            if isinstance(child, (dict, list)):
                _locations(child, sources)


def location_sources(value):
    """Enumerate source IDs used by authored locations, including dependencies."""
    if isinstance(value, dict):
        if isinstance(value.get("source"), str):
            yield value["source"]
        if value.get("kind") == "generated":
            yield from value["dependencies"]
        for item in value.values():
            if isinstance(item, (dict, list)):
                yield from location_sources(item)
    elif isinstance(value, list):
        for item in value:
            if isinstance(item, (dict, list)):
                yield from location_sources(item)


def scope_hash(pieces):
    digest = hashlib.sha256(b"tracey-scope-v1\0")
    for piece in pieces:
        digest.update(len(piece).to_bytes(8, "big"))
        digest.update(piece)
    return digest.hexdigest()


def _fragment_bytes(fragment, sources):
    location = fragment["location"]
    if location["kind"] != "range" or "text" not in fragment:
        return None
    record = sources[location["source"]]
    try:
        encoding = record["encoding"]
        _require(
            codecs.lookup(encoding).name != "utf-8-sig",
            "fragment encoding must not insert BOM",
        )
        raw = fragment["text"].encode(encoding)
    except (LookupError, UnicodeError, KeyError) as exc:
        raise TIFError("invalid embedded fragment encoding") from exc
    _require(
        len(raw) == location["region"].get("byteLength"),
        "embedded fragment byte length mismatch",
    )
    return raw


def _scope(scope, sources):
    pieces = [_fragment_bytes(f, sources) for f in scope["fragments"]]
    if "contentSha256" in scope:
        _require(
            scope["status"] == "exact"
            and all(
                "byteOffset" in f["location"]["region"] for f in scope["fragments"]
            ),
            "digest needs exact authored bytes",
        )
        if all(p is not None for p in pieces):
            _require(
                scope_hash(pieces) == scope["contentSha256"], "scope digest mismatch"
            )


def _validate_inventory_inputs(model, selected):
    inputs = unique(
        model["selection"]["inventoryInputs"], lambda x: x["id"], "inventory input"
    )
    _require(
        sum(item["publish"] for item in inputs.values()) <= 1,
        "multiple inventory publication targets",
    )
    if model["selection"]["complete"]:
        _require(
            all(item["status"] in {"current", "empty"} for item in inputs.values()),
            "unavailable inventory input marked complete",
        )
    for item in inputs.values():
        ref = item.get("ref")
        if ref is None:
            continue
        try:
            _require(canonical_ref(ref) == ref, "noncanonical inventory storage ref")
        except InventoryConfigurationError as exc:
            raise TIFError("invalid inventory storage ref") from exc
        _require(item["status"] != "empty", "explicit inventory ref cannot be empty")
        branch = ref.startswith("refs/heads/")
        _require(branch or not item["publish"], "pinned inventory cannot publish")
        if "branch" in item:
            _require(
                branch and ref == "refs/heads/" + item["branch"],
                "inventory branch/ref mismatch",
            )
        if not ref.startswith("refs/") and "revisionId" in item:
            _require(ref == item["revisionId"], "inventory commit pin mismatch")
    for record in selected.values():
        witnesses = record["inventoryInputs"]
        _require(set(witnesses) <= set(inputs), "unknown inventory input witness")
        statuses = {inputs[key]["status"] for key in witnesses}
        if record["status"] == "selected":
            _require(
                "current" in statuses and statuses <= {"current", "stale"},
                "selected project lacks a current inventory witness",
            )
        if record["status"] == "stale":
            _require(
                statuses == {"stale"},
                "stale project has inconsistent inventory witnesses",
            )


def validate(model: dict) -> None:
    """Reject malformed or internally contradictory records, not honest invalid models."""
    version = model.get("schemaVersion") if isinstance(model, dict) else None
    if type(version) is not int or version not in (1, 2):
        raise TIFError("unsupported TIF schema version")
    # Both external and generated records undergo the same offline schema
    # and full semantic checks. The independent Python implementation remains
    # the reference for schema meta-validation, diagnostic details and
    # unusual values the native validator cannot convert.
    compiled_valid = False
    try:
        compiled_valid = _schema_validator(version).is_valid(model)
    except (ValueError, TypeError, OverflowError, RecursionError):
        pass
    if not compiled_valid:
        error = next(
            Draft202012Validator(schema(version), registry=Registry()).iter_errors(
                model
            ),
            None,
        )
        if error is not None:
            raise TIFError(f"schema at {error.json_path}: {error.message}")
    project = model["project"]["id"]
    selected = unique(
        model["selection"]["externalProjects"], lambda x: x["id"], "selected project"
    )
    _require(project not in selected, "self selection")
    if model["schemaVersion"] == 2:
        _validate_inventory_inputs(model, selected)
    repos = unique(model["versionControlProvenance"], lambda x: x["id"], "repository")
    for repo in repos.values():
        _require(
            "repositoryUri" not in repo
            or safe_uri(repo["repositoryUri"], repository=True),
            "unsafe repository URI",
        )
    own_repo = model["project"].get("sourceRepository")
    _require(own_repo is None or own_repo in repos, "unknown project source repository")
    if (
        own_repo is not None
        and "branch" in model["project"]
        and "branch" in repos[own_repo]
    ):
        _require(
            model["project"]["branch"] == repos[own_repo]["branch"],
            "project branch mismatch",
        )
    for record in selected.values():
        if record.get("format") == "tif" and record["status"] in {"selected", "stale"}:
            _require(
                "repository" in record and "revisionId" in record,
                "selected TIF lacks revision provenance",
            )
        if "repository" in record:
            _require(record["repository"] in repos, "unknown selected repository")
            if "branch" in record and "branch" in repos[record["repository"]]:
                _require(
                    record["branch"] == repos[record["repository"]]["branch"],
                    "selected branch mismatch",
                )
            if "revisionId" in record:
                _require(
                    record["revisionId"] == repos[record["repository"]]["revisionId"],
                    "selected revision mismatch",
                )
    sources = unique(model["sources"], lambda x: x["id"], "source")
    for source in sources.values():
        _require(safe_relative(source["uri"]), "unsafe source URI")
        _require(
            "repository" not in source or source["repository"] in repos,
            "unknown source repository",
        )
        if model["purpose"] == "inventory":
            _require(
                source.get("repository") == own_repo, "imported source in inventory"
            )
        if "encoding" in source:
            try:
                codecs.lookup(source["encoding"])
            except LookupError as exc:
                raise TIFError("unsupported source encoding") from exc
    _locations(model, sources)
    # Cache only within this validation; document paths recur in many records.
    document_is_safe = lru_cache(maxsize=4096)(safe_relative)

    def check_author_sources(record, author):
        repository = (
            own_repo if author == project else selected[author].get("repository")
        )
        for source in location_sources(record):
            used = sources[source].get("repository")
            _require(
                (author == project and used is None)
                or (repository is not None and used == repository),
                "location belongs to another project's repository",
            )

    items = unique(model["items"], lambda a: identity(a["identity"]), "item identity")
    id_names, slots = set(), set()
    for key, trace_item in items.items():
        owner, id_ = key
        identifier = parse_identifier(id_)
        _require(
            identifier is not None and not identifier.pending,
            "invalid item identifier",
        )
        _require(owner == project or owner in selected, "item project is not selected")
        _require(
            owner != project or "document" in trace_item, "local item lacks document"
        )
        if "document" in trace_item:
            _require(document_is_safe(trace_item["document"]), "unsafe item document")
        if model["validity"] == "valid":
            _require(id_ not in id_names, "globally ambiguous item ID")
            if identifier.number is not None:
                slot = identifier.family, identifier.number
                _require(slot not in slots, "duplicate numeric slot")
                slots.add(slot)
        id_names.add(id_)
        _scope(trace_item["scope"], sources)
        check_author_sources(trace_item, owner)
        if model["purpose"] == "inventory":
            _require(owner == project, "imported item in inventory")
        chain = {key}
        parent = trace_item.get("parent")
        while parent:
            p = identity(parent)
            _require(
                p in items and p not in chain and p[0] == owner,
                "invalid or cyclic containment",
            )
            _require(
                items[p].get("document") == trace_item.get("document"),
                "parent in different document",
            )
            chain.add(p)
            parent = items[p].get("parent")
    for pending in model["pending"]:
        identifier = parse_identifier(pending["id"])
        _require(
            identifier is not None and identifier.pending, "invalid pending identifier"
        )
        _require(document_is_safe(pending["document"]), "unsafe pending document")
        _scope(pending["scope"], sources)
        check_author_sources(pending, project)
    types = unique(model["relationshipTypes"], lambda x: x["key"], "relationship type")
    occurrences = unique(model["occurrences"], lambda x: x["id"], "occurrence")

    def endpoint(ref):
        key = identity(ref)
        _require(
            key in items
            or (
                model["purpose"] == "inventory"
                and key[0] in selected
                and key[0] != project
            ),
            "unknown item endpoint",
        )
        return key

    for occurrence in occurrences.values():
        declaring = occurrence["declaringProject"]
        _require(
            declaring == project or declaring in selected, "unknown declaring project"
        )
        _require(
            model["purpose"] != "inventory" or declaring == project,
            "imported occurrence in inventory",
        )
        _require(
            document_is_safe(occurrence["document"])
            and parse_identifier(occurrence["target"]) is not None,
            "invalid occurrence",
        )
        if "resolved" in occurrence:
            resolved = endpoint(occurrence["resolved"])
            _require(resolved[1] == occurrence["target"], "forged resolved target")
        check_author_sources(occurrence, declaring)
        if "resolved" in occurrence and declaring == project:
            target_project = occurrence["resolved"]["project"]
            selected_target = selected.get(target_project, {})
            if target_project != project and "revisionId" in selected_target:
                _require(
                    "resolvedVersion" in occurrence, "missing selected target version"
                )
        if "resolvedVersion" in occurrence:
            _require("resolved" in occurrence, "version without resolved target")
            target_project = occurrence["resolved"]["project"]
            _require(
                target_project != declaring, "external version on local occurrence"
            )
            if declaring == project:
                target_version = selected.get(target_project, {})
                _require(
                    all(
                        occurrence["resolvedVersion"][k] == target_version.get(k)
                        for k in ("branch", "revisionId")
                    ),
                    "forged selected target version",
                )
        if "owner" in occurrence:
            own = endpoint(occurrence["owner"])
            _require(own[0] == declaring, "occurrence owner is external")
        _require(
            "relationship" not in occurrence or occurrence["relationship"] in types,
            "unknown occurrence relationship",
        )
    edges = unique(
        model["relationships"],
        lambda e: (identity(e["source"]), e["type"], identity(e["target"])),
        "edge",
    )
    for edge in edges.values():
        left, right = endpoint(edge["source"]), endpoint(edge["target"])
        _require(edge["type"] in types, "unknown edge relationship type")
        evidence = unique(
            edge["evidence"],
            lambda e: (e["declaringProject"], e["occurrence"], e["direction"]),
            "evidence",
        )
        for item in evidence.values():
            _require(
                item["declaringProject"] == project
                or item["declaringProject"] in selected,
                "unknown evidence author",
            )
            check_author_sources(item, item["declaringProject"])
            occurrence = occurrences.get(item["occurrence"])
            _require(
                occurrence is not None
                and occurrence["declaringProject"] == item["declaringProject"],
                "unknown or foreign evidence occurrence",
            )
            _require("resolved" in occurrence, "unresolved edge evidence")
            target = endpoint(occurrence["resolved"])
            subject = item.get("subject", occurrence.get("owner"))
            _require(subject is not None, "missing authored subject")
            subject = endpoint(subject)
            if "subjectOccurrence" in item:
                observed = occurrences.get(item["subjectOccurrence"])
                _require(
                    observed is not None
                    and observed.get("resolved") is not None
                    and identity(observed["resolved"]) == subject
                    and observed["document"] == occurrence["document"]
                    and observed["declaringProject"] == occurrence["declaringProject"],
                    "forged explicit subject occurrence",
                )
                if "subjectLocation" in item:
                    _require(
                        item["subjectLocation"] == observed["location"],
                        "subject location mismatch",
                    )
            direct = (
                (subject, target)
                if item["direction"] == "forward"
                else (target, subject)
            )
            _require(
                item["direction"] != "neutral" and (left, right) == direct,
                "forged edge evidence orientation",
            )
            _require(
                edge["type"] == (occurrence.get("relationship") or "references"),
                "edge evidence type mismatch",
            )
    destinations = unique(
        model["destinations"],
        lambda d: (identity(d["item"]), d["language"], d["builder"]),
        "destination",
    )
    for destination in destinations.values():
        endpoint(destination["item"])
        _require(safe_uri(destination["uri"]), "unsafe destination URI")
    if model["validity"] == "valid":
        _require(
            not any(
                d["severity"] == "error" or d["code"].removeprefix("tracey.") in UNSAFE
                for d in model["diagnostics"]
            ),
            "asserted valid with semantic errors",
        )
    if model["selection"]["complete"] and model["purpose"] != "inventory":
        _require(
            all(
                s["status"] == "selected" and s.get("format") == "tif"
                for s in selected.values()
            ),
            "legacy or unavailable external data marked complete",
        )
        _require(
            all(s["state"] != "unavailable" for s in sources.values()),
            "unavailable source marked complete",
        )
    build = model.get("build", {})
    _require("runUrl" not in build or safe_uri(build["runUrl"]), "unsafe build URL")


def semantic_projection(model: Mapping) -> dict:
    """Presentation- and execution-independent comparison; retain ordered scopes."""
    output = deepcopy(dict(model))
    for key in ("build", "destinations", "contentProfile"):
        output.pop(key, None)
    for trace_item in [*output["items"], *output["pending"]]:
        trace_item.pop("title", None)
        trace_item["scope"].pop("contentSha256", None)
        for fragment in trace_item["scope"]["fragments"]:
            fragment.pop("text", None)
            fragment.pop("textKind", None)
    for item in output["relationshipTypes"]:
        for key in ("forward", "inverse", "neutral"):
            item.pop(key, None)
    for edge in output["relationships"]:
        for evidence in edge["evidence"]:
            evidence.pop("phrase", None)
    for diagnostic in output["diagnostics"]:
        diagnostic.pop("message", None)
    return _sort_record_sets(output)


def canonical_records(model: Mapping) -> dict:
    """Compare complete TIF records without treating set order as a difference."""
    return _sort_record_sets(deepcopy(dict(model)))


def _sort_record_sets(output: dict) -> dict:
    # Record arrays are sets by contract; scope fragments and placements are ordered.
    output["versionControlProvenance"].sort(key=lambda r: r["id"])
    output["sources"].sort(key=lambda r: r["id"])
    output["items"].sort(key=lambda a: identity(a["identity"]))
    output["pending"].sort(key=lambda p: (p["id"], p["document"], dumps(p["marker"])))
    output["occurrences"].sort(key=lambda o: o["id"])
    output["relationshipTypes"].sort(key=lambda t: t["key"])
    output["relationships"].sort(
        key=lambda e: (identity(e["source"]), e["type"], identity(e["target"]))
    )
    for edge in output["relationships"]:
        edge["evidence"].sort(
            key=lambda e: (e["declaringProject"], e["occurrence"], e["direction"])
        )
    output["diagnostics"].sort(key=dumps)
    if "destinations" in output:
        output["destinations"].sort(key=dumps)
    output["selection"]["externalProjects"].sort(key=lambda s: s["id"])
    if "inventoryInputs" in output["selection"]:
        output["selection"]["inventoryInputs"].sort(key=lambda item: item["id"])
        for selected in output["selection"]["externalProjects"]:
            selected["inventoryInputs"].sort()
    if "documents" in output["selection"]:
        output["selection"]["documents"].sort()
    return output


def verify_source_bytes(model: dict, root: Path) -> dict[str, str]:
    """Explicitly check local source bytes; unavailable sources stay unverified.

    ``root`` is the checkout root for repository-relative source URIs, or the
    Sphinx source directory for unversioned ones. No Git/network lookup occurs.
    A mismatched digest or byte witness is an error, not a reconstruction.
    """
    validate(model)
    root = root.resolve()
    sources = {s["id"]: s for s in model["sources"]}
    raw = {}
    result = {}
    for key, source in sources.items():
        path = root / source["uri"]
        if source.get("repository") not in (
            None,
            model["project"].get("sourceRepository"),
        ):
            result[key] = "unavailable"
            continue
        if source["state"] == "unavailable" or not path.is_file():
            result[key] = "unavailable"
            continue
        try:
            _require(
                path.resolve() == path and path.is_relative_to(root),
                "unsafe source retrieval",
            )
            data = path.read_bytes()
        except OSError:
            result[key] = "unavailable"
            continue
        _require(
            len(data) == source["byteLength"]
            and hashlib.sha256(data).hexdigest() == source["sha256"],
            "source byte identity mismatch",
        )
        raw[key] = data
        result[key] = "verified"

    def inspect(value):
        if isinstance(value, dict):
            if isinstance(value.get("source"), str) and "region" in value:
                region, key = value["region"], value["source"]
                if key in raw and "byteOffset" in region:
                    encoding = sources[key]["encoding"]
                    for offset, prefix in (
                        (region["byteOffset"], "start"),
                        (region["byteOffset"] + region["byteLength"], "end"),
                    ):
                        data = raw[key]
                        try:
                            codec, bom = source_codec(data, encoding)
                            _require(offset >= bom, "range starts inside BOM")
                            text = data[bom:offset].decode(codec)
                            cr, lf = "\r".encode(codec), "\n".encode(codec)
                        except (UnicodeError, LookupError) as exc:
                            raise TIFError("invalid byte boundary") from exc
                        _require(
                            data[offset - len(cr) : offset + len(lf)] != cr + lf,
                            "range splits CRLF",
                        )
                        text = text.replace("\r\n", "\n").replace("\r", "\n")
                        _require(
                            (text.count("\n") + 1, len(text.rsplit("\n", 1)[-1]) + 1)
                            == (region[prefix + "Line"], region[prefix + "Column"]),
                            "source coordinate mismatch",
                        )
            for child in value.values():
                inspect(child)
        elif isinstance(value, list):
            for child in value:
                inspect(child)

    inspect(model)
    for trace_item in [*model["items"], *model["pending"]]:
        scope = trace_item["scope"]
        pieces = []
        for fragment in scope["fragments"]:
            loc = fragment["location"]
            if (
                loc["kind"] != "range"
                or loc["source"] not in raw
                or "byteOffset" not in loc["region"]
            ):
                continue
            start, length = loc["region"]["byteOffset"], loc["region"]["byteLength"]
            piece = raw[loc["source"]][start : start + length]
            if "text" in fragment:
                _require(
                    _fragment_bytes(fragment, sources) == piece,
                    "embedded text differs from source bytes",
                )
            pieces.append(piece)
        if "contentSha256" in scope and len(pieces) == len(scope["fragments"]):
            _require(
                scope_hash(pieces) == scope["contentSha256"],
                "scope digest differs from source bytes",
            )
    return result
