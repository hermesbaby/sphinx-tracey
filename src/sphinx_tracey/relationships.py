"""Controlled relationship vocabulary and grammar (REQ-016 to REQ-019, DD-07)."""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from typing import Any, NamedTuple

from .syntax import IDENTIFIER, Family, parse_identifier, scan_references

FORWARD, INVERSE, NEUTRAL = "forward", "inverse", "neutral"
#: The type of edges from ordinary mentions, which make no engineering claim.
GENERIC = "references"

#: Reusable English and German vocabulary, independent of the output language.
BUILTIN: dict[str, dict[str, tuple[str, ...]]] = {
    "see": {FORWARD: ("see", "see also", "siehe", "siehe auch")},
    "satisfies": {
        FORWARD: ("satisfies", "erfüllt"),
        INVERSE: (
            "is satisfied by",
            "satisfied by",
            "wird erfüllt durch",
            "wird erfüllt von",
            "ist erfüllt durch",
            "erfüllt durch",
        ),
    },
    "verifies": {
        FORWARD: ("verifies", "verifiziert", "prüft"),
        INVERSE: (
            "is verified by",
            "verified by",
            "wird verifiziert durch",
            "verifiziert durch",
            "wird geprüft durch",
            "geprüft durch",
        ),
    },
    "implements": {
        FORWARD: ("implements", "implementiert"),
        INVERSE: (
            "is implemented by",
            "implemented by",
            "wird implementiert durch",
            "implementiert durch",
        ),
    },
    "depends-on": {
        FORWARD: ("depends on", "hängt ab von"),
        INVERSE: (
            "is required by",
            "required by",
            "wird benötigt von",
            "wird benötigt durch",
            "benötigt von",
        ),
    },
    "supersedes": {
        FORWARD: ("supersedes", "ersetzt"),
        INVERSE: (
            "is superseded by",
            "superseded by",
            "wird ersetzt durch",
            "ersetzt durch",
        ),
    },
}
CONJUNCTIONS = ("and", "und")

#: Placeholders for "nothing" in table cells.
EMPTY_CELLS = frozenset({"", "-", "\N{EN DASH}", "\N{EM DASH}"})


class ConfigurationError(ValueError):
    """A Tracey setting is invalid."""


class Predicate(NamedTuple):
    """A recognized phrase."""

    type: str
    direction: str
    phrase: str


class Declaration(NamedTuple):
    """A parsed declaration; the numbers are positions in the parsed text."""

    subject: tuple[int, str] | None
    predicate: Predicate | None
    targets: tuple[tuple[int, str], ...]


def _normalize(phrase: str) -> str:
    return " ".join(phrase.split()).casefold()


def parse_family(text: str) -> Family:
    """Return the numbered family that a configuration value names, e.g. ``REQ``."""
    identifier = parse_identifier(f"{text}-1") if isinstance(text, str) else None
    if identifier is None:
        raise ConfigurationError(f"{text!r} is not an identifier family")
    return identifier.family


@dataclass(frozen=True)
class Vocabulary:
    """The built-in phrases plus those of the project."""

    phrases: Mapping[str, Predicate]
    #: Allowed (source, target) families of a type; absent if unrestricted.
    pairs: Mapping[str, frozenset[tuple[Family, Family]]]
    declaration: re.Pattern[str]
    separator: re.Pattern[str]

    @classmethod
    def create(
        cls,
        relationships: Mapping[str, Mapping[str, Any]] | None = None,
        conjunctions: Iterable[str] = (),
    ) -> Vocabulary:
        """Combine built-in and configured vocabulary, which is additive (REQ-019)."""
        phrases: dict[str, Predicate] = {}
        pairs: dict[str, frozenset[tuple[Family, Family]]] = {}
        if not isinstance(relationships or {}, Mapping):
            raise ConfigurationError("tracey_relationships must be a dictionary")
        for source in (BUILTIN, relationships or {}):
            for name, spec in source.items():
                if not isinstance(name, str) or not isinstance(spec, Mapping):
                    raise ConfigurationError(
                        "tracey_relationships must map a type name to a dictionary"
                    )
                if name == GENERIC:
                    raise ConfigurationError(
                        f"the relationship type {GENERIC!r} is reserved"
                    )
                unknown = set(spec) - {FORWARD, INVERSE, NEUTRAL, "families"}
                if unknown:
                    raise ConfigurationError(
                        f"unknown keys of relationship {name!r}: {', '.join(sorted(unknown))}"
                    )
                for direction in (FORWARD, INVERSE, NEUTRAL):
                    values = spec.get(direction, ())
                    if isinstance(values, str):
                        raise ConfigurationError(
                            f"{direction!r} of relationship {name!r} must be a list of phrases"
                        )
                    for phrase in values:
                        key = _normalize(phrase)
                        if not key:
                            raise ConfigurationError(
                                f"empty phrase of relationship {name!r}"
                            )
                        predicate = Predicate(name, direction, " ".join(phrase.split()))
                        other = phrases.setdefault(key, predicate)
                        if other[:2] != predicate[:2]:
                            raise ConfigurationError(
                                f"phrase {phrase!r} of relationship {name!r} already means "
                                f"{other.type!r} ({other.direction})"
                            )
                if "families" in spec:
                    try:
                        pairs[name] = frozenset(
                            (parse_family(a), parse_family(b))
                            for a, b in spec["families"]
                        )
                    except (TypeError, ValueError) as exc:
                        raise ConfigurationError(
                            f"'families' of relationship {name!r} must be a list of "
                            f"(source, target) pairs: {exc}"
                        ) from exc
        words = [*CONJUNCTIONS]
        if isinstance(conjunctions, str):
            raise ConfigurationError("tracey_conjunctions must be a list")
        for word in conjunctions:
            if not isinstance(word, str) or not word.strip():
                raise ConfigurationError("tracey_conjunctions must contain words")
            words.append(word)

        def alternatives(values: Iterable[str]) -> str:
            ordered = sorted(values, key=lambda v: (-len(v), v))
            return "|".join(r"\s+".join(map(re.escape, v.split())) for v in ordered)

        identifier = IDENTIFIER.pattern
        conjunction = rf"(?:{alternatives(words)})"
        separator = rf"(?:\s*[,&+]\s*(?:{conjunction}\s+)?|\s+{conjunction}\s+)"
        targets = rf"{identifier}(?:{separator}{identifier})*"
        declaration = re.compile(
            rf"\s*(?:(?:(?P<subject>{identifier})\s+)??(?P<predicate>{alternatives(phrases)})\s+)?"
            rf"(?P<targets>{targets})\s*[.;]?\s*",
            re.IGNORECASE,
        )
        return cls(phrases, pairs, declaration, re.compile(separator, re.IGNORECASE))

    def find(self, phrase: str) -> Predicate | None:
        """Return the meaning of a complete phrase, such as a column header."""
        return self.phrases.get(_normalize(phrase))

    def parse(self, text: str) -> Declaration | None:
        """Parse a complete declaration or a bare list of targets."""
        match = self.declaration.fullmatch(text)
        if match is None:
            return None
        words = dict(scan_references(text))
        start, end = match.span("targets")
        targets = []
        while start < end:
            separator = self.separator.search(text, start, end)
            stop = separator.start() if separator else end
            targets.append((start, text[start:stop]))
            start = separator.end() if separator else end
        subject = None
        if match["subject"]:
            subject = (match.start("subject"), match["subject"])
        if any(
            words.get(position) != word
            for position, word in filter(None, [subject, *targets])
        ):
            return None
        predicate = self.find(match["predicate"]) if match["predicate"] else None
        return Declaration(subject, predicate, tuple(targets))

    def orient(
        self, predicate: Predicate, subject: Family, target: Family
    ) -> str | None:
        """Return the direction, or ``None`` if a neutral phrase stays ambiguous."""
        if predicate.direction != NEUTRAL:
            return predicate.direction
        pairs = self.pairs.get(predicate.type, frozenset())
        forward, inverse = (subject, target) in pairs, (target, subject) in pairs
        if forward == inverse:
            return None
        return FORWARD if forward else INVERSE

    def allows(self, type_: str, source: Family, target: Family) -> bool:
        """Check the optional family restriction of a canonical edge."""
        pairs = self.pairs.get(type_)
        return pairs is None or (source, target) in pairs
