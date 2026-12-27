"""Native CSV field provenance (EXP-09). Strict UTF-8 and native dialect parity."""

from __future__ import annotations

import csv
from dataclasses import dataclass

from docutils.parsers.rst.directives.tables import CSVTable


@dataclass
class Field:
    text: str
    spans: list[tuple[int, int] | None]


def normalized(raw):
    text = raw.decode("utf-8", errors="strict")
    if any(c in text for c in "\v\f\x1c\x1d\x1e\x85\u2028\u2029\ufeff"):
        raise ValueError("unsupported physical normalization")
    chars = []
    spans = []
    i = 0
    pos = 0
    while i < len(text):
        c = text[i]
        b = len(c.encode())
        if c == "\r" and i + 1 < len(text) and text[i + 1] == "\n":
            chars.append("\n")
            spans.append((pos, pos + 2))
            pos += 2
            i += 2
        else:
            chars.append("\n" if c == "\r" else c)
            spans.append((pos, pos + b))
            pos += b
            i += 1
    if chars and chars[-1] != "\n":
        chars.append("\n")
        spans.append(None)
    return "".join(chars), spans


def fields(raw, options):
    dialect = CSVTable.DocutilsDialect(options)
    text, mapping = normalized(raw)
    expected = list(
        csv.reader((line + "\n" for line in raw.decode().splitlines()), dialect=dialect)
    )
    rows = []
    row = []
    bounds = []
    row_start = 0
    values = []
    coords = []
    state = "start"
    i = 0

    def add(c, span):
        values.append(c)
        coords.append(span)

    def finish():
        row.append(Field("".join(values), coords.copy()))
        values.clear()
        coords.clear()

    def join_span(a, b):
        x, y = mapping[a], mapping[b]
        return (x[0], y[1]) if x is not None and y is not None else None

    while i < len(text):
        c = text[i]
        if state == "start" and dialect.skipinitialspace and c == " ":
            i += 1
            continue
        if (
            state in ("start", "unquoted", "quoted")
            and dialect.escapechar
            and c == dialect.escapechar
        ):
            if i + 1 >= len(text):
                raise ValueError("dangling escape")
            add(text[i + 1], join_span(i, i + 1))
            i += 2
            if state == "start":
                state = "unquoted"
            continue
        if state == "quoted":
            if c == dialect.quotechar:
                if dialect.doublequote and i + 1 < len(text) and text[i + 1] == c:
                    add(c, join_span(i, i + 1))
                    i += 2
                    continue
                state = "after_quote"
            else:
                add(c, mapping[i])
            i += 1
            continue
        if c == dialect.delimiter:
            finish()
            state = "start"
            i += 1
            continue
        if c == "\n":
            if state != "start" or row or values or (i > 0 and text[i - 1] not in "\n"):
                finish()
            rows.append(row)
            boundary = mapping[i] or (len(raw), len(raw))
            bounds.append((row_start, boundary[0]))
            row_start = boundary[1]
            row = []
            state = "start"
            i += 1
            continue
        if state == "after_quote":
            raise ValueError("unexpected data after quote")
        if state == "start" and c == dialect.quotechar:
            state = "quoted"
            i += 1
            continue
        state = "unquoted"
        add(c, mapping[i])
        i += 1
    if state == "quoted":
        raise ValueError("unclosed quote")
    if state != "start" or row or values:
        finish()
        rows.append(row)
        bounds.append((row_start, len(raw)))
    if [[f.text for f in r] for r in rows] != expected:
        raise ValueError("native dialect parity failed")
    return list(zip(rows, bounds, strict=True))


def exact_span(raw, field, start, end):
    coords = field.spans[start:end]
    if not coords or None in coords:
        return None
    if any(a[1] != b[0] for a, b in zip(coords, coords[1:], strict=False)):
        return None
    a, b = coords[0][0], coords[-1][1]
    return (a, b) if raw[a:b] == field.text[start:end].encode() else None
