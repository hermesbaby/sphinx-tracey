"""Exact positions in physical source files (REQ-011, REQ-021, EXP-02)."""

from __future__ import annotations

import codecs
import hashlib
import re
from pathlib import Path

from .model import Span

_NEWLINE = re.compile(r"\r\n|\r|\n")
_CODE_SPAN = re.compile(r"(?<!`)(`+)(?!`).+?(?<!`)\1(?!`)")
#: The line of directive options such as a caption is only known approximately.
_SEARCH_LINES = 40


class SourceFile:
    """The content of an authored file with character and byte positions."""

    def __init__(self, path: Path, encoding: str = "utf-8-sig") -> None:
        self.data = path.read_bytes()
        self.digest = hashlib.sha256(self.data).hexdigest()
        self.encoding = (
            "utf-8" if encoding.lower().replace("_", "-") == "utf-8-sig" else encoding
        )
        self._bom = 0
        data = self.data
        if self.encoding.lower() in ("utf-8", "utf8") and data.startswith(
            codecs.BOM_UTF8
        ):
            self._bom = len(codecs.BOM_UTF8)
            data = data[self._bom :]
        self.text = data.decode(self.encoding, errors="replace")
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

    def span(self, line: int, column: int, text: str) -> Span | None:
        """Return the bytes of *text*, only if it is exactly at this position."""
        if not self.line(line).startswith(text, max(column, 0)) or column < 0:
            return None
        start = self.starts[line - 1] + column
        first = self._bom + len(self.text[:start].encode(self.encoding))
        span = Span(first, first + len(text.encode(self.encoding)))
        return (
            span
            if self.data[span.start : span.end] == text.encode(self.encoding)
            else None
        )


def _cell_start(line: str, index: int) -> int | None:
    """Return the position after the delimiter that opens cell *index*."""
    pipes = [m.start() for m in re.finditer(r"(?<!\\)\|", line)]
    if not line.lstrip().startswith("|"):
        pipes.insert(0, -1)
    return pipes[index] + 1 if index < len(pipes) else None


class LineFinder:
    """Find successive words of one line of inline content."""

    def __init__(self, content: str) -> None:
        if "`" in content:
            content = _CODE_SPAN.sub(lambda m: "\0" * len(m.group()), content)
        self._content = content
        self._cursor = 0

    def find(self, word: str) -> int:
        """Return the column of the next occurrence of *word*, or the last known."""
        column = self._content.find(word, self._cursor)
        if column < 0:
            return self._cursor
        self._cursor = column + len(word)
        return column
