"""Resolve half-open byte ranges given innermost-first structural annotations."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Block:
    kind: str
    start: int
    end: int


def resolve(marker, ancestors, following=None, *, alone=False, intro=False):
    for block in ancestors:
        if (
            block.kind
            in (
                "title",
                "heading",
                "row",
                "table-caption",
                "figure-caption",
                "admonition-title",
                "listing-caption",
                "term",
                "footnote",
            )
            or intro
            and block.kind in ("item", "quote", "div")
        ):
            return block.start, block.end
    if alone:
        if following is None or following.kind in ("boundary", "view"):
            raise ValueError("no eligible block")
        return following.start, following.end
    return marker, ancestors[0].end


def forest(ranges):
    stack = []
    parents = {}
    for key, (a, b) in sorted(ranges.items(), key=lambda x: (x[1][0], -x[1][1])):
        if a >= b:
            raise ValueError("empty")
        while stack and ranges[stack[-1]][1] <= a:
            stack.pop()
        if stack:
            outer = ranges[stack[-1]]
            if outer == (a, b):
                raise ValueError("equal scope")
            if outer[1] < b:
                raise ValueError("overlap")
        parents[key] = stack[-1] if stack else None
        stack.append(key)
    return parents


def owner(ranges, x):
    return min(
        (k for k, (a, b) in ranges.items() if a <= x < b),
        key=lambda k: ranges[k][1] - ranges[k][0],
        default=None,
    )


def check():
    for kind in [
        "title",
        "heading",
        "row",
        "table-caption",
        "figure-caption",
        "admonition-title",
        "listing-caption",
        "term",
        "footnote",
        "quote",
        "div",
        "item",
    ]:
        assert resolve(8, [Block(kind, 4, 50)], intro=True) == (4, 50)
    for kind in [
        "heading",
        "paragraph",
        "table",
        "figure",
        "admonition",
        "listing",
        "div",
        "list",
    ]:
        assert resolve(1, [], Block(kind, 4, 50), alone=True) == (4, 50)
    line = Block("line", 35, 45)
    item = Block("item", 25, 70)
    row = Block("row", 20, 80)
    ranges = {
        "section": resolve(4, [Block("heading", 0, 100)]),
        "row": resolve(21, [row]),
        "item": resolve(27, [item, row], intro=True),
        "line": resolve(37, [line, item]),
        "partial": resolve(50, [Block("paragraph", 47, 67)]),
        "inner": resolve(60, [Block("paragraph", 47, 67)]),
    }
    parents = forest(ranges)
    assert list(parents.values()) == [None, "section", "row", "item", "item", "partial"]
    assert [owner(ranges, x) for x in (36, 37, 45, 59, 60, 67, 100)] == [
        "item",
        "line",
        "item",
        "partial",
        "inner",
        "item",
        None,
    ]
    print("006", ranges, parents)
    for reason, fn in [
        ("equal scope", lambda: forest({"a": (1, 3), "b": (1, 3)})),
        ("overlap", lambda: forest({"a": (1, 3), "b": (2, 4)})),
        ("no eligible block", lambda: resolve(1, [], Block("view", 2, 5), alone=True)),
    ]:
        try:
            fn()
        except ValueError as e:
            assert str(e) == reason
        else:
            raise AssertionError(reason)
        print("006 rejected", reason)


def parsed(raw):
    """Derive byte intervals from Markdown block maps for the source fixture."""
    from bisect import bisect_right
    from itertools import accumulate

    from markdown_it import MarkdownIt
    from positions import ranges

    lines = raw.splitlines(keepends=True)
    offsets = [0, *accumulate(map(len, lines))]
    blocks = [
        t
        for t in MarkdownIt().enable("table").parse(raw.decode())
        if t.map and t.type != "inline"
    ]

    def span(t):
        a, b = t.map
        if t.type == "heading_open":
            b = next(
                (
                    h.map[0]
                    for h in blocks
                    if h.type == "heading_open" and h.map[0] > a and h.tag <= t.tag
                ),
                len(lines),
            )
        return offsets[a], offsets[b]

    result = {}
    seen = set()
    for a, b in ranges(raw):
        if raw[a : a + 2] != b"#{":
            continue
        key = raw[a + 2 : b - 1].decode()
        i = bisect_right(offsets, a) - 1
        if i in seen:
            raise ValueError(f"line {i + 1}: move second definition to next line")
        seen.add(i)
        context = [t for t in blocks if t.map[0] <= i < t.map[1]]
        specialized = next(
            (
                t
                for t in reversed(context)
                if t.type in ("heading_open", "tr_open")
                or (t.type == "list_item_open" and t.map[0] == i)
            ),
            None,
        )
        if specialized:
            result[key] = span(specialized)
            continue
        paragraph = context[-1]
        if lines[i].strip() != raw[a:b]:
            result[key] = (a, offsets[i] + len(lines[i].rstrip(b"\r\n")))
        elif paragraph.map[0] < i or paragraph.map[1] > i + 1:
            result[key] = (a, span(paragraph)[1])
        else:
            following = next(
                (
                    t
                    for t in blocks
                    if t.map[0] > i
                    and not (t.type == "html_block" and t.content.startswith("<!--"))
                ),
                None,
            )
            if not following or following.level != paragraph.level:
                raise ValueError("no eligible block")
            if (
                raw[offsets[following.map[0]] : offsets[following.map[1]]]
                .strip()
                .startswith(b"#{")
            ):
                raise ValueError("competing markers")
            result[key] = span(following)
    return result


def check_parsed():
    raw = """#{REQ-001}

<!-- skip -->

## Heading

é #REQ-001 #{REQ-002} line #REQ-002
next
#{REQ-003}
tail #REQ-003

- #{REQ-004} item
  - #{REQ-005} inner

| A | B |
|---|---|
| #{REQ-006} | #REQ-006 |

## End
""".replace("\n", "\r\n").encode()
    spans = parsed(raw)
    assert spans["REQ-001"] == (raw.index(b"## Heading"), raw.index(b"## End"))
    assert spans["REQ-002"][1] == raw.index(b"\r\nnext")
    assert spans["REQ-003"][1] == raw.index(b"\r\n- ")
    assert forest(spans) == {
        f"REQ-{n:03}": parent
        for n, parent in enumerate(
            [None, "REQ-001", "REQ-001", "REQ-001", "REQ-004", "REQ-001"], 1
        )
    }
    for n in [1, 2, 3, 6]:
        key = f"REQ-{n:03}"
        assert owner(spans, raw.index(("#" + key).encode())) == key
    for bad, reason in [
        (b"#{REQ-001} #{REQ-002}", "second definition"),
        (b"#{REQ-001}\n\n#{REQ-002}\n\nbody", "competing markers"),
        (b"#{REQ-001}", "no eligible block"),
    ]:
        try:
            parsed(bad)
        except ValueError as exc:
            assert reason in str(exc)
        else:
            raise AssertionError(bad)
    print("006 parsed CRLF source", spans)
