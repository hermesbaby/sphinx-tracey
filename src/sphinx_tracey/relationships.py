"""Controlled relationship vocabulary and grammar (REQ-016 to REQ-019, DD-07)."""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from typing import Any, NamedTuple

from .relationship_vocabulary import (
    BUILTIN,
    CONJUNCTIONS,
    ConfigurationError,
    load_resources,
)
from .syntax import IDENTIFIER, Family, parse_identifier, scan_references

FORWARD, INVERSE, NEUTRAL = "forward", "inverse", "neutral"
#: The type of edges from ordinary mentions, which make no engineering claim.
GENERIC = "references"

#: Placeholders for "nothing" in table cells.
EMPTY_CELLS = frozenset({"", "-", "\N{EN DASH}", "\N{EM DASH}"})


# Conservative punctuation rules, not natural-language sentence inference.
# Internal dots in IDs/decimals are already excluded by the whitespace rule.
_ABBREVIATION = re.compile(
    r"(?i)(?:\b(?:e\.g|i\.e|z\.\s*b|d\.\s*h|u\.\s*a|p\.\s*ex|"
    r"etc|cf|vs|ca|dr|mr|mrs|ms|prof|fig|sec|art|no|nr|abb|avv|ing|sr|sra)"
    r"|(?<![\w.:_-])[A-Z])\.$"
)
_ALTERNATIVE_CONTINUATION = re.compile(r"(?i)^\s*(?:or|oder|ou|o|oppure)\b")
_ENCLOSURES = {
    "(": ")",
    "[": "]",
    '"': '"',
    "'": "'",
    "“": "”",
    "‘": "’",
    "„": "“",
    "«": "»",
    "‹": "›",
}


def prose_boundaries(text: str):
    """Return sentence and enclosed-text spans, retaining authored offsets.

    Sentence punctuation inside quotes/parentheses, common abbreviations,
    identifiers and numbers does not open a new declaration candidate.
    """
    sentences = []
    enclosed = []
    stack = []
    start = 0
    for pos, char in enumerate(text):
        before = text[pos - 1] if pos else ""
        after = text[pos + 1 : pos + 2]
        if char in ("'", "’") and before.isalnum() and after.isalnum():
            continue  # apostrophe inside a word
        if stack and char == stack[-1][0]:
            _, opening = stack.pop()
            if not stack:
                enclosed.append((opening, pos + 1))
            continue
        if char in _ENCLOSURES:
            if char == "'" and before.isalnum():
                continue  # possessive apostrophe, not a quotation opener
            stack.append((_ENCLOSURES[char], pos))
        elif (
            not stack
            and char in ".!?"
            and (not after or after.isspace())
            and not (
                char == "." and _ABBREVIATION.search(text[max(0, pos - 32) : pos + 1])
            )
        ):
            sentences.append((start, pos + 1))
            start = pos + 1
    if stack:
        enclosed.append((stack[0][1], len(text)))
    if start < len(text):
        sentences.append((start, len(text)))
    return sentences, enclosed


def _overlaps(start, end, spans):
    return any(start < right and left < end for left, right in spans)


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
        *,
        include_builtin: bool = True,
    ) -> Vocabulary:
        """Combine built-in and configured vocabulary, which is additive (REQ-019)."""
        phrases: dict[str, Predicate] = {}
        pairs: dict[str, frozenset[tuple[Family, Family]]] = {}
        if not isinstance(relationships or {}, Mapping):
            raise ConfigurationError("tracey_relationships must be a dictionary")
        for source in (BUILTIN if include_builtin else {}, relationships or {}):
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
        predicates = alternatives(phrases) or r"(?!)"
        declaration = re.compile(
            rf"\s*(?:(?:(?P<subject>{identifier})\s+)??(?P<predicate>{predicates})\s+)?"
            rf"(?P<targets>{targets})\s*[.;]?\s*",
            re.IGNORECASE,
        )
        return cls(phrases, pairs, declaration, re.compile(separator, re.IGNORECASE))

    @classmethod
    def from_resources(
        cls, settings, confdir, relationships=None, conjunctions=(), *, snapshots=None
    ):
        """Build the effective vocabulary before any document is parsed."""
        merged = load_resources(settings, confdir, snapshots)
        # Validate legacy shapes independently, then merge through the same parser.
        legacy = cls.create(relationships, conjunctions, include_builtin=False)
        combined = cls.create(merged, conjunctions, include_builtin=False)
        for key, predicate in legacy.phrases.items():
            other = combined.phrases.get(key)
            if other is not None and other[:2] != predicate[:2]:
                raise ConfigurationError(f"conflicting phrase {predicate.phrase!r}")
        for key, spec in (relationships or {}).items():
            entry = merged.setdefault(key, {})
            for direction, values in spec.items():
                if direction == "families":
                    if direction in entry and set(map(tuple, entry[direction])) != set(
                        map(tuple, values)
                    ):
                        raise ConfigurationError(f"conflicting families for {key!r}")
                    entry[direction] = values
                else:
                    entry[direction] = [*entry.get(direction, ()), *values]
        return cls.create(merged, conjunctions, include_builtin=False)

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

    def prose(self, text: str):
        """Yield complete prose or legacy-line declarations (REQ-052).

        Prefer complete sentence matches, including wrapped target lists, then
        consider independent authored lines without duplicating claims. Do not
        extract partial lines from quoted or explicitly continued clauses.
        """
        sentences, enclosed = prose_boundaries(text)
        accepted = []
        for start, end in sentences:
            declaration = self.parse(text[start:end])
            if declaration and declaration.predicate:
                accepted.append((start, end))
                yield start, declaration
        start = 0
        previous = ""
        lines = text.split("\n")
        for number, line in enumerate(lines):
            end = start + len(line)
            if (
                not previous.rstrip().endswith((",", ":", ";"))
                and not _ABBREVIATION.search(previous.rstrip())
                and not (
                    number + 1 < len(lines)
                    and _ALTERNATIVE_CONTINUATION.match(lines[number + 1])
                    and not line.rstrip().endswith((".", ";"))
                )
                and not _overlaps(start, end, enclosed)
                and not _overlaps(start, end, accepted)
            ):
                declaration = self.parse(line)
                if declaration and declaration.predicate:
                    yield start, declaration
            previous = line
            start = end + 1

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
