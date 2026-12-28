"""Common YAML relationship resource loader (REQ-019, REQ-064, ADR-020)."""

from __future__ import annotations

import hashlib
import json
from functools import cache
from importlib.resources import files
from itertools import product
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator
from referencing import Registry

from .syntax import Family, parse_identifier


class ConfigurationError(ValueError):
    """A Tracey setting or vocabulary resource is invalid."""


def parse_family(text: str) -> Family:
    """Return the numbered family named by a configuration value."""
    identifier = parse_identifier(f"{text}-1") if isinstance(text, str) else None
    if identifier is None:
        raise ConfigurationError(f"{text!r} is not an identifier family")
    return identifier.family


def family_pairs(values):
    """Compare family restrictions by grammar, not delimiter spelling."""
    return frozenset((parse_family(a), parse_family(b)) for a, b in values)


class _Loader(yaml.SafeLoader):
    def compose_node(self, parent, index):
        # Resource files are data, not recursive graphs or alias expansion.
        if self.check_event(yaml.AliasEvent):
            raise ConfigurationError(
                "YAML aliases are not supported in vocabulary resources"
            )
        return super().compose_node(parent, index)

    def construct_mapping(self, node, deep=False):
        result = {}
        for key_node, value_node in node.value:
            key = self.construct_object(key_node, deep=deep)
            if not isinstance(key, str):
                raise ConfigurationError("YAML vocabulary mapping keys must be strings")
            if key in result:
                raise ConfigurationError(f"duplicate YAML key {key!r}")
            result[key] = self.construct_object(value_node, deep=deep)
        return result


@cache
def vocabulary_schema():
    data = json.loads(
        files("sphinx_tracey")
        .joinpath("schemas/vocabulary-1.schema.json")
        .read_text(encoding="utf-8")
    )
    Draft202012Validator.check_schema(data)
    return data


def read_vocabulary(text, origin):
    """Parse safe YAML and validate independently of Sphinx or remote schemas."""
    try:
        data = yaml.load(text, Loader=_Loader)
        error = next(
            Draft202012Validator(vocabulary_schema(), registry=Registry()).iter_errors(
                data
            ),
            None,
        )
        if error is not None:
            raise ConfigurationError(f"{error.json_path}: {error.message}")
    except (yaml.YAMLError, ConfigurationError, RecursionError) as exc:
        raise ConfigurationError(f"{origin}: {exc}") from exc
    return data["relationships"]


def _list(value):
    return [value] if isinstance(value, str) else value


def normalize(relationships):
    """Normalize scalar, sequence, and mapping declarations into legacy shape."""
    if isinstance(relationships, str):
        relationships = [relationships]
    if isinstance(relationships, list):
        relationships = dict.fromkeys(relationships)
    result = {}
    for key, definition in relationships.items():
        spec = definition or {}
        entry = {}
        for direction in ("forward", "inverse", "neutral"):
            if direction not in spec:
                if direction == "forward":
                    entry[direction] = [key]
                continue
            aliases = spec[direction]
            groups = aliases.values() if isinstance(aliases, dict) else [aliases]
            entry[direction] = list(
                dict.fromkeys(phrase for group in groups for phrase in _list(group))
            )
        if "families" in spec:
            pairs = spec["families"]
            if isinstance(pairs, dict):
                pairs = [pairs]
            entry["families"] = sorted(
                {
                    pair
                    for group in pairs
                    for pair in product(_list(group["source"]), _list(group["target"]))
                }
            )
        result[key] = entry
    return result


def _builtins():
    resource = files("sphinx_tracey").joinpath("vocabulary/builtin.yaml")
    return read_vocabulary(resource.read_text(encoding="utf-8"), "built-in vocabulary")


_BUILTIN_DATA = _builtins()
BUILTIN = {
    key: {direction: tuple(phrases) for direction, phrases in spec.items()}
    for key, spec in normalize(_BUILTIN_DATA).items()
}
# Derived compatibility projection for documentation, analysis and test consumers.
LANGUAGE_PACKS = {
    lang: {
        key: tuple(
            tuple(spec.get(direction, {}).get(lang, ()))
            for direction in ("forward", "inverse")
        )
        for key, spec in _BUILTIN_DATA.items()
    }
    for lang in ("en", "de", "fr", "es", "it")
}
CONJUNCTIONS = ("and", "und", "et", "y", "e", "ed")


def builtin_vocabulary():
    return {key: dict(spec) for key, spec in BUILTIN.items()}


def load_resources(settings, confdir: Path, snapshots=None):
    """Load selected sources; merge aliases, reject conflicting family pairs."""
    if not isinstance(settings, dict) or set(settings) - {"builtin", "files", "inline"}:
        raise ConfigurationError(
            "tracey_vocabulary must map builtin, files and/or inline"
        )
    builtin = settings.get("builtin", True)
    paths = settings.get("files", [])
    inline = settings.get("inline", "")
    if (
        not isinstance(builtin, bool)
        or not isinstance(paths, list)
        or not all(isinstance(p, str) and p.strip() for p in paths)
        or not isinstance(inline, str)
    ):
        raise ConfigurationError(
            "expected builtin boolean, files list of paths, inline YAML string"
        )
    resources = [("built-in vocabulary", normalize(_BUILTIN_DATA))] if builtin else []
    for path in sorted(paths):
        try:
            file = (confdir / path).resolve()
            data = file.read_bytes()
            if snapshots is not None:
                snapshots[file] = hashlib.sha256(data).hexdigest()
            resources.append(
                (
                    path,
                    normalize(read_vocabulary(data.decode("utf-8"), path)),
                )
            )
        except (OSError, UnicodeError) as exc:
            raise ConfigurationError(f"{path}: {exc}") from exc
    if inline.strip():
        resources.append(
            (
                "inline vocabulary",
                normalize(read_vocabulary(inline, "inline vocabulary")),
            )
        )
    merged = {}
    origins = {}
    for origin, resource in resources:
        for key, spec in resource.items():
            entry = merged.setdefault(key, {})
            for direction, values in spec.items():
                if direction == "families":
                    if direction in entry and family_pairs(
                        entry[direction]
                    ) != family_pairs(values):
                        raise ConfigurationError(
                            f"{origin}: conflicting families for {key!r} from {origins[key]}"
                        )
                    entry[direction] = values
                    origins[key] = origin
                else:
                    entry[direction] = list(
                        dict.fromkeys([*entry.get(direction, ()), *values])
                    )
    return merged
