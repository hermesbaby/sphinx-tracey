"""Lexical rules of identifiers, definitions and references.

This module knows neither Markdown nor Sphinx. It realizes the grammar of
REQ-001 and REQ-002 and the family rules of REQ-006 (DD-01, DD-03, ADR-002, ADR-029).
"""

from __future__ import annotations

import re
from collections.abc import Iterator
from enum import IntEnum
from functools import lru_cache
from typing import NamedTuple

# Scan the entire identifier-shaped candidate, even with an invalid leading
# digit, so that no valid fragment can be salvaged from it.
_ID = r"[A-Za-z0-9]+(?:[-_.:][A-Za-z0-9]+)*"
_INITIAL_LETTER = re.compile(r"[A-Za-z]")
_DELIMITER = re.compile(r"[-_.:]")
_NAMED_SELECTOR = re.compile(r"(.*[-_.:])\*", re.DOTALL)
_SUFFIX = re.compile(r"(.*?)([0-9]+)", re.DOTALL)
#: Maximum trailing decimal suffix width (REQ-002, REQ-010).
MAX_DIGITS = 18

IDENTIFIER = re.compile(_ID)

#: A caret and everything that an author could have meant as its identifier.
#: The complete run is consumed, so that no shorter identifier is recovered
#: from a malformed one (REQ-002).
CANDIDATE = re.compile(r"\^+(?=[A-Za-z0-9])[\w.:/^-]*")

# A reference starts and ends at a token boundary. Terminal sentence
# punctuation and a double hyphen (a dash) are allowed, other continuations
# are not.
_BEFORE = r"(?<![\w.:/\\@#^])(?<!(?<!-)-)"
_AFTER = r"(?![\w/\\@^])(?!-(?!-))(?![.:]+[\w/\\])"
_REFERENCE = re.compile(rf"{_BEFORE}(?>{_ID}){_AFTER}")
# "REQ-001/REQ-002" lists two identifiers, "docs/REQ-001" is a path.
_SLASHED = re.compile(rf"{_BEFORE}(?>{_ID}(?:/{_ID})+){_AFTER}")
_NUMBERED = re.compile(r"[A-Za-z].*[0-9]")
# URLs and wikilinks are native or foreign syntax (REQ-024).
WIKILINK = re.compile(r"!?\[\[[^\[\]\n]*\]\]")
_PROTECTED = re.compile(
    rf"{WIKILINK.pattern}|\b[A-Za-z][A-Za-z0-9+.-]*://\S+|\bwww\.\S+"
)


class Kind(IntEnum):
    """The kinds of families (REQ-006, ADR-029)."""

    SINGLE = 0
    NUMBERED = 1
    NAMED = 2


class Family(NamedTuple):
    """What an identifier has in common with others, by its spelling alone.

    A number space, the common part of several names or the single place of an
    identity without delimiters. The kinds of the delimiters are irrelevant,
    case and the boundaries between the segments are not (REQ-006).
    """

    kind: Kind
    segments: tuple[str, ...]

    @property
    def numbered(self) -> bool:
        return self.kind is Kind.NUMBERED

    @property
    def selector(self) -> str:
        """The canonical name of a family, empty for a single item (REQ-074)."""
        if self.kind is Kind.NAMED:
            return ":".join((*self.segments, "*"))
        return "-".join(self.segments) if self.numbered else ""

    def __str__(self) -> str:
        return self.selector or "".join(self.segments)


class Identifier(NamedTuple):
    """A syntactically valid identifier."""

    text: str
    family: Family
    #: Everything before the trailing number or the last segment, as authored.
    prefix: str
    number: int | None
    width: int

    @property
    def pending(self) -> bool:
        """An all-zero number requests an allocation (REQ-008)."""
        return self.number == 0

    @property
    def shape(self) -> Family:
        """What similarity compares: a number space or a complete name (REQ-020)."""
        if self.number is not None:
            return self.family
        return Family(Kind.SINGLE, (self.text,))

    def with_number(self, number: int, width: int) -> str:
        """Keep the authored spelling and replace the number (REQ-010)."""
        return f"{self.prefix}{number:0{width}d}"


@lru_cache(maxsize=65536)
def parse_identifier(text: str) -> Identifier | None:
    """Return the identifier *text*, or ``None`` if it violates the grammar."""
    if not _INITIAL_LETTER.match(text) or not IDENTIFIER.fullmatch(text):
        return None
    match = _SUFFIX.fullmatch(text)
    if match is None:
        *common, name = _DELIMITER.split(text)
        if not common:
            return Identifier(text, Family(Kind.SINGLE, (text,)), text, None, 0)
        family = Family(Kind.NAMED, tuple(common))
        return Identifier(text, family, text[: -len(name)], None, 0)
    prefix, digits = match.groups()
    if len(digits) > MAX_DIGITS:
        return None
    segments = tuple(filter(None, _DELIMITER.split(prefix)))
    family = Family(Kind.NUMBERED, segments)
    return Identifier(text, family, prefix, int(digits), len(digits))


def parse_selector(text: str) -> Family | None:
    """Return the family that ``REQ`` or ``STK:*`` selects (REQ-074)."""
    common = _NAMED_SELECTOR.fullmatch(text)
    identifier = parse_identifier(f"{common[1]}x" if common else f"{text}-1")
    return identifier.family if identifier else None


def explain_malformed(candidate: str) -> str:
    """Tell the author how to correct a malformed definition (REQ-002)."""
    body = candidate.lstrip("^")
    if not candidate.startswith("^") or candidate[1:2] == "^" or "^" in body:
        return "use exactly one caret"
    if "/" in body:
        return "a slash is not allowed; use '-', '_', '.' or ':' as delimiter"
    if body[-1] in "-_.:":
        return f"it must not end with {body[-1]!r}; put a space after the identifier"
    if re.search(r"[-_.:]{2}", body):
        return "delimiters must not be repeated"
    if not _INITIAL_LETTER.match(body):
        return "it must start with an ASCII letter"
    if IDENTIFIER.fullmatch(body):
        return f"the number has more than {MAX_DIGITS} digits"
    return "only ASCII letters, digits and single delimiters are allowed"


def scan_references(text: str) -> Iterator[tuple[int, str]]:
    """Yield position and text of every complete identifier in *text*.

    Nearly every word is an identifier by its grammar. Only the registry
    decides which of them are references (REQ-007).
    """
    spans = (
        [m.span() for m in _PROTECTED.finditer(text)]
        if "//" in text or "[[" in text or "www." in text
        else []
    )
    found = [(m.start(), m.group()) for m in _REFERENCE.finditer(text)]
    if "/" in text:
        for match in _SLASHED.finditer(text):
            parts = match.group().split("/")
            if all(_NUMBERED.fullmatch(part) for part in parts):
                position = match.start()
                for part in parts:
                    found.append((position, part))
                    position += len(part) + 1
        found.sort()
    for position, word in found:
        if _INITIAL_LETTER.match(word) and not any(
            start <= position < end for start, end in spans
        ):
            yield position, word


def natural_key(text: str) -> tuple[object, ...]:
    """Sort REQ-2 before REQ-10, with a deterministic order of equal keys."""
    parts = re.split(r"([0-9]+)", text)
    key = tuple(
        (1, int(p), "") if p.isdecimal() else (0, 0, p.casefold()) for p in parts if p
    )
    return (key, text)
