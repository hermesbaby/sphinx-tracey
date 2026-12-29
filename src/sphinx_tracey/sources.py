"""Exact positions in physical source files (REQ-011, REQ-021, EXP-02)."""

from __future__ import annotations

import codecs
import hashlib
import re
from bisect import bisect_left, bisect_right
from pathlib import Path

from .model import PhysicalRange, Span

_NEWLINE = re.compile(r"\r\n|\r|\n")
_CODE_SPAN = re.compile(r"(?<!`)(`+)(?!`).+?(?<!`)\1(?!`)")
#: The line of directive options such as a caption is only known approximately.
_SEARCH_LINES = 40


def source_codec(raw: bytes, encoding: str):
    """Return the physical slice codec and leading encoding-signature length."""
    codec = codecs.lookup(encoding).name
    for signature, family, actual in (
        (codecs.BOM_UTF32_LE, "utf-32", "utf-32-le"),
        (codecs.BOM_UTF32_BE, "utf-32", "utf-32-be"),
        (codecs.BOM_UTF16_LE, "utf-16", "utf-16-le"),
        (codecs.BOM_UTF16_BE, "utf-16", "utf-16-be"),
        (codecs.BOM_UTF8, "utf-8", "utf-8"),
    ):
        if raw.startswith(signature) and codec in {
            family,
            actual,
            "utf-8-sig" if family == "utf-8" else family,
        }:
            return actual, len(signature)
    if codec == "utf-8-sig":
        codec = "utf-8"
    return codec, 0


class SourceFile:
    """The content of an authored file with character and byte positions."""

    def __init__(self, path: Path, encoding: str = "utf-8-sig") -> None:
        self.data = path.read_bytes()
        self.digest = hashlib.sha256(self.data).hexdigest()
        self.encoding, self._bom = source_codec(self.data, encoding)
        data = self.data[self._bom :]
        self.text = data.decode(self.encoding, errors="replace")
        # UTF-8 has independently encoded characters. Certify the round trip
        # once, then retain only the extra-byte offsets of non-ASCII characters.
        self._utf8_exact = self.encoding == "utf-8" and (
            self.text.isascii() or self.text.encode("utf-8") == data
        )
        self._wide_chars: list[int] = []
        self._wide_ends: list[int] = []
        self._wide_deltas = [0]
        if self._utf8_exact and not self.text.isascii():
            for index, character in enumerate(self.text):
                if not character.isascii():
                    extra = self._wide_deltas[-1] + len(character.encode("utf-8")) - 1
                    self._wide_chars.append(index)
                    self._wide_ends.append(index + extra + 1)
                    self._wide_deltas.append(extra)
        self.starts = [0]
        self.lines = []
        for match in _NEWLINE.finditer(self.text):
            self.lines.append(self.text[self.starts[-1] : match.start()])
            self.starts.append(match.end())
        self.lines.append(self.text[self.starts[-1] :])

    def line(self, number: int) -> str:
        """Return the one-based line or an empty string."""
        return self.lines[number - 1] if 0 < number <= len(self.lines) else ""

    def find_line(
        self, number: int, content: str, cell: int | None
    ) -> tuple[int, int] | None:
        """Locate a line of inline content as (line, zero-based column).

        Markdown removes the markers of the enclosing blocks and the outer
        white space, so that the content is the end of the physical line. A
        table cell is identified by its index.
        """
        text = content.strip()
        lead = len(content) - len(content.lstrip())
        if not text:
            return None
        if cell is not None:
            start = _cell_start(self.line(number), cell)
            if start is None:
                return None
            column = self.line(number).find(text.replace("|", "\\|"), start)
            return None if column < 0 else (number, column - lead)
        # MyST counts the line of some directive arguments from zero.
        for candidate in (number, number - 1):
            column = self.line(candidate).rfind(text)
            if column >= 0:
                return candidate, column - lead
        window = range(max(1, number - _SEARCH_LINES), number + _SEARCH_LINES)
        found = [n for n in window if text in self.line(n)]
        if len(found) == 1:
            return found[0], self.line(found[0]).rfind(text) - lead
        return None

    def _byte_offset(self, character: int) -> int:
        if self._utf8_exact:
            return (
                self._bom
                + character
                + self._wide_deltas[bisect_left(self._wide_chars, character)]
            )
        return self._bom + len(self.text[:character].encode(self.encoding))

    def _character_offset(self, offset: int) -> int | None:
        if self._utf8_exact:
            offset -= self._bom
            count = bisect_right(self._wide_ends, offset)
            character = offset - self._wide_deltas[count]
            if count < len(self._wide_chars) and character > self._wide_chars[count]:
                return None  # Inside a multibyte character.
            return character
        prefix = self.data[self._bom : offset].decode(self.encoding, errors="strict")
        if prefix.encode(self.encoding) != self.data[self._bom : offset]:
            return None
        return len(prefix)

    def span(self, line: int, column: int, text: str) -> Span | None:
        """Return the bytes of *text*, only if it is exactly at this position."""
        if not self.line(line).startswith(text, max(column, 0)) or column < 0:
            return None
        start = self.starts[line - 1] + column
        first = self._byte_offset(start)
        encoded = text.encode(self.encoding)
        span = Span(first, first + len(encoded))
        return span if self.data[span.start : span.end] == encoded else None

    def inline_witness(self, line: int, column: int, text: str):
        """Certify a literal single-line match and its exact physical coordinates."""
        span = self.span(line, column, text)
        if span is None:
            return None, None
        if self._utf8_exact and text:
            return span, (line, column + 1, line, column + len(text) + 1)
        return span, self.range_coordinates(span)

    def range_coordinates(self, span: Span | None) -> tuple[int, int, int, int] | None:
        """Map exact original byte boundaries; never convert a guessed range."""
        if span is None or not self._bom <= span.start < span.end <= len(self.data):
            return None
        try:
            if (
                not self._utf8_exact
                and self.text.encode(self.encoding) != self.data[self._bom :]
            ):
                return None
            positions = []
            for offset in span:
                char = self._character_offset(offset)
                if char is None:
                    return None
                if self.text[char - 1 : char + 1] == "\r\n":
                    return None
                line = bisect_right(self.starts, char)
                positions.extend((line, char - self.starts[line - 1] + 1))
            return tuple(positions)
        except (UnicodeError, LookupError):
            return None

    def physical_range(self, path: str, span: Span | None) -> PhysicalRange | None:
        coordinates = self.range_coordinates(span)
        if coordinates is None:
            return None
        return PhysicalRange(path, self.digest, self.encoding, *coordinates, span)

    def line_range(self, path: str, first: int, end: int) -> PhysicalRange | None:
        """Full physical lines of a witnessed native block, excluding trailing blanks."""
        if not 1 <= first < end <= len(self.lines) + 1:
            return None
        while end > first and not self.line(end - 1).strip():
            end -= 1
        if end == first:
            return None
        try:
            a = self.starts[first - 1]
            b = self.starts[end - 2] + len(self.line(end - 1))
            span = Span(
                self._byte_offset(a),
                self._byte_offset(b),
            )
            return self.physical_range(path, span)
        except (UnicodeError, LookupError):
            return None


def _cell_start(line: str, index: int) -> int | None:
    """Return the position after the delimiter that opens cell *index*."""
    pipes = [m.start() for m in re.finditer(r"(?<!\\)\|", line)]
    if not line.lstrip().startswith("|"):
        pipes.insert(0, -1)
    return pipes[index] + 1 if index < len(pipes) else None


def exact_word_offsets(content: str) -> dict[str, list[int]]:
    """Authored positions, excluding code; lexical syntax masks escaped words."""
    from .syntax import scan_references

    masked = _CODE_SPAN.sub(lambda match: "\0" * len(match.group()), content)
    # Native Markdown punctuation escapes are not identifier escapes. Retain
    # their physical offsets while exposing the punctuation to the scanner.
    masked = re.sub(r"\\(?=[!-/:-@\[-`{-~])", "\x00", masked)
    positions: dict[str, list[int]] = {}
    for position, candidate in scan_references(masked):
        positions.setdefault(candidate, []).append(position)
    return positions


def exact_inline_base(line: str, content: str, cell: int | None) -> int | None:
    """Certify a unique literal content match within its native cell or line."""
    if not content:
        return None
    start, stop = 0, len(line)
    if cell is not None:
        start = _cell_start(line, cell)
        if start is None:
            return None
        next_cell = _cell_start(line, cell + 1)
        if next_cell is not None:
            stop = next_cell - 1
        content = content.replace("|", "\\|")
    found = line.find(content, start, stop)
    if found < 0 or line.find(content, found + 1, stop) >= 0:
        return None
    return found


class LineFinder:
    """Find successive words of one line of inline content."""

    def __init__(self, content: str) -> None:
        # For ordinary text the cursor and independently certified literal
        # positions share the same index. Preserve the historical extra code
        # masking step for the cursor when backticks occur.
        self.exact_positions = exact_word_offsets(content)
        if "`" in content:
            content = _CODE_SPAN.sub(lambda m: "\0" * len(m.group()), content)
            self._positions = exact_word_offsets(content)
        else:
            self._positions = self.exact_positions
        self._content = content
        self._cursor = 0

    def find(self, word: str) -> int:
        """Return the column of the next occurrence of *word*, or the last known."""
        positions = self._positions.get(word, ())
        index = bisect_left(positions, self._cursor)
        column = positions[index] if index < len(positions) else -1
        if column < 0:
            column = self._content.find(word, self._cursor)
        if column < 0:
            return self._cursor
        self._cursor = column + len(word)
        return column
