"""Similarity diagnostics (REQ-020, DD-08).

The results are advice for authors. Nothing in this module influences
identity, resolution or allocation. The rules prefer precision to recall:
engineering identifiers are short, so that a general edit-distance threshold
would report deliberate differences such as HW-REQ and SW-REQ (EXP-07).
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Sequence

from rapidfuzz import process
from rapidfuzz.distance import OSA

from .syntax import Family, Kind, natural_key

MAX_SUGGESTIONS = 3
_MIN_LENGTH = 5
_DIGITS = re.compile("[0-9]+")


def similar_segments(a: str, b: str) -> bool:
    """Tell whether one of two different segments is probably a typing error."""
    if a.casefold() == b.casefold():
        return True
    if (
        _DIGITS.sub("0", a) == _DIGITS.sub("0", b)
        or OSA.distance(a, b, score_cutoff=1) > 1
    ):
        return False
    # The first letter usually distinguishes deliberately: HWREQ, SWREQ, FREQ, NFREQ.
    if a[0] != b[0] and sorted(a) != sorted(b):
        return False
    if len(a) == len(b):
        if sorted(a) == sorted(b):
            return len(a) >= 3  # transposed letters
        # The last letter usually enumerates variants: TYPEA, TYPEB.
        return len(a) >= _MIN_LENGTH and a[-1] == b[-1]
    short, long = sorted((a, b), key=len)
    if long.startswith(short):
        return len(long) >= 4 and long[-1] in "sS"  # REQ, REQS
    return len(long) >= _MIN_LENGTH


def similar_families(a: Family, b: Family) -> bool:
    """Compare families segment by segment."""
    if a == b or a.kind != b.kind:
        return False
    if a.kind is not Kind.SINGLE:
        left, right = a.segments, b.segments
    else:
        left, right = (tuple(re.split("[-_.:]", f.segments[0])) for f in (a, b))
    if "".join(left).casefold() == "".join(right).casefold():
        return True
    if len(left) != len(right):
        return False
    different = [(x, y) for x, y in zip(left, right, strict=True) if x != y]
    return len(different) == 1 and similar_segments(*different[0])


def _keys(family: Family) -> set[str]:
    """Families within one edit share at least one of these keys."""
    text = re.sub("[-_.:]", "", "".join(family.segments)).casefold()
    return {text, *(text[:i] + text[i + 1 :] for i in range(len(text)))}


class FamilyIndex:
    """Find similar families without comparing all pairs (REQ-042)."""

    def __init__(self, families: Iterable[Family]) -> None:
        self._index: dict[tuple[Kind, str], list[Family]] = {}
        self._families = tuple(sorted(set(families)))
        self._fallback: list[Family] = []
        budget = 8_000_000
        for family in self._families:
            length = sum(map(len, family.segments))
            cost = (length + 1) ** 2
            if length > 1024 or cost > budget:
                self._fallback.append(family)
                continue
            budget -= cost
            for key in _keys(family):
                self._index.setdefault((family.kind, key), []).append(family)

    def similar(self, family: Family) -> list[Family]:
        """Return the similar known families in a deterministic order."""
        if sum(map(len, family.segments)) > 1024:
            found = self._families
        else:
            found = set(self._fallback)
            found.update(
                candidate
                for key in _keys(family)
                for candidate in self._index.get((family.kind, key), ())
            )
        return sorted(
            candidate for candidate in found if similar_families(family, candidate)
        )


def closest(word: str, candidates: Sequence[str]) -> list[str]:
    """Rank existing identifiers by their distance to an unresolved one."""
    ranked = process.extract(
        word, candidates, scorer=OSA.distance, score_cutoff=1, limit=None
    )
    ranked.sort(key=lambda item: (item[1], natural_key(item[0])))
    return [text for text, _, _ in ranked[:MAX_SUGGESTIONS]]


def _deletion_keys(word: str) -> set[str]:
    return {word, *(word[:i] + word[i + 1 :] for i in range(len(word)))}


class IdentifierIndex:
    """Bounded candidate index; the original scorer still decides the result."""

    def __init__(self, members: Sequence[str]) -> None:
        self.members = tuple(members)
        self.index: dict[str, set[str]] = {}
        # A long identifier or huge family must not cause quadratic allocation.
        self.enabled = sum((len(word) + 1) ** 2 for word in members) <= 8_000_000
        if self.enabled:
            for word in members:
                for key in _deletion_keys(word):
                    self.index.setdefault(key, set()).add(word)

    def closest(self, word: str) -> list[str]:
        if not self.enabled or len(word) > 1024:
            return closest(word, self.members)
        candidates = {
            candidate
            for key in _deletion_keys(word)
            for candidate in self.index.get(key, ())
        }
        return closest(word, sorted(candidates))
