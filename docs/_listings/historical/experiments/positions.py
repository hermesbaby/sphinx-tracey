"""Sidecar source mapping probe for plain Markdown fragments."""

from markdown_it import MarkdownIt
from probe import pattern, rule


def tokens(source):
    md = MarkdownIt().enable("table")
    md.inline.ruler.before("text", "trace", rule)
    return [c for t in md.parse(source) for c in t.children or [] if c.type == "trace"]


def ranges(raw):
    # Tag candidates in a shadow copy only. Never save the shadow.
    text = raw.decode()
    spans = {}

    def tag(m):
        key = "REQ-" + str(len(spans))
        a = len(text[: m.start()].encode())
        spans[key] = (a, a + len(m[0]))
        return "#{" + key + "}" if m[1] else "#" + key

    shadow = pattern.sub(tag, text)
    return [spans[t.content] for t in tokens(shadow)]


def check():
    for newline in ["\n", "\r\n"]:
        for prefix in ["é", "日本語"]:
            raw = newline.join(
                [
                    prefix + " `#REQ-001` #REQ-001",
                    "soft #REQ-002  ",
                    "hard #REQ-003",
                    "",
                    "- outer",
                    "  - #{REQ-004}",
                    "",
                    "| A | B |",
                    "|---|---|",
                    "| x | #REQ-005 |",
                    "",
                ]
            ).encode()
            expected = [
                raw.rindex((f"REQ-{i:03d}").encode()) - (2 if i == 4 else 1)
                for i in range(1, 6)
            ]
            found = ranges(raw)
            assert [a for a, b in found] == expected
            a, b = found[3]
            assert raw[:a] + b"#{REQ-099}" + raw[b:] == raw.replace(
                b"#{REQ-004}", b"#{REQ-099}"
            )
            instances = [
                (doc, "part.inc", span) for doc in ["a", "b"] for span in ranges(raw)
            ]
            assert len(set(instances)) == 10
            print("002", repr(newline), prefix, found)
    assert len(tokens("\\#REQ-001 [#REQ-002](url) `#REQ-003` #REQ-004")) == 1
    print("001 naive matches 4, eligible tokens 1")
