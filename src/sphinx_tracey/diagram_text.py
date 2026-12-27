"""Bounded lexical reader for native labels (REQ-045, REQ-048)."""

import re

_ALIAS = r"[\w.-]+"
_QUOTED = r'"((?:\\.|[^"\\])*)"'
_DECL = r"component|class|actor|participant|rectangle|state|database|usecase|node|queue|interface|package|boundary|control|entity|collections"
_SHAPES = {
    "[[": "]]",
    "((": "))",
    "([": "])",
    "[(": ")]",
    "{{": "}}",
    "[": "]",
    "(": ")",
    "{": "}",
}


def _statements(content, marker, first_line):
    """Preserve physical offsets through quoted multiline statements."""
    quoted = escaped = False
    buffer = ""
    start = first_line
    for line, text in enumerate(content.splitlines(), first_line):
        if not buffer:
            start = line
        for index, char in enumerate(text):
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                quoted = not quoted
            elif (
                not quoted
                and text.startswith(marker, index)
                and (marker != "'" or index == 0 or text[index - 1].isspace())
            ):
                text = text[:index]
                break
        buffer += text
        if quoted:
            buffer += "\n"
        else:
            yield start, buffer
            buffer = ""
        escaped = False
    if quoted:
        raise ValueError(f"unclosed diagram quote at line {start}")


def _plantuml(text):
    """Yield visible caption spans, or reject unsupported statements."""
    if not text.strip():
        return
    if re.match(r"^\s*@", text):
        return
    if text.lstrip().startswith("!"):
        raise ValueError("unsupported PlantUML preprocessing")
    patterns = [
        rf"^\s*(?:{_DECL})\s+{_QUOTED}",
        r"^\s*(?:(?:component|rectangle)\s+)?\[([^\]]+)\]",
        rf"^\s*{_ALIAS}\s*[<ox]?[\-.]+[<>ox]*\s*{_ALIAS}\s*:\s*(.+)",
        rf"^\s*note\s+{_QUOTED}",
        r"^\s*(?:title|caption|header|footer|legend)\s+(.+)",
        r"^\s*note\s+(?:left|right|top|bottom|over)\b[^:]*:\s*(.+)",
        rf"^\s*(?:{_DECL})\s+({_ALIAS})(?:\s+as\s+{_ALIAS})?\s*(?:\{{)?\s*$",
    ]
    for pattern in patterns:
        match = re.match(pattern, text, re.S | re.I)
        if match:
            yield match.start(1), match[1]
            return
    if re.match(
        r"^\s*(?:(?:skinparam|hide|show|activate|deactivate|destroy|autonumber|left to right direction|top to bottom direction|end)\b|\}\s*$)",
        text,
        re.I,
    ):
        return
    if re.fullmatch(rf"\s*{_ALIAS}\s*[<ox]?[\-.]+[<>ox]*\s*{_ALIAS}\s*", text):
        return
    raise ValueError("unsupported PlantUML statement")


def _flowchart(text):
    if re.match(r"^\s*(?:classDef|class|style|linkStyle|click|direction)\b", text):
        return
    if re.search(r"@\s*\{", text):
        raise ValueError("unsupported Mermaid expanded node syntax")
    masked = list(text)
    cursor = 0
    node = re.compile(rf"(?<![\w.-]){_ALIAS}\s*(\[\[|\(\(|\(\[|\[\(|\{{\{{|\[|\(|\{{)")
    edge = re.compile(r"--[>-]+\|([^|]+)\||--\s+([^|]+?)\s+--+>", re.S)
    while True:
        match = node.search(text, cursor)
        caption = edge.search(text, cursor)
        if caption and (not match or caption.start() < match.start()):
            group = 1 if caption[1] is not None else 2
            yield caption.start(group), caption[group]
            cursor = caption.end()
            masked[caption.start() : cursor] = " " * (cursor - caption.start())
            continue
        if not match:
            break
        opener = match[1]
        closer = _SHAPES[opener]
        pos = match.end()
        while pos < len(text) and text[pos].isspace():
            pos += 1
        if text[pos : pos + 1] == '"':
            label = re.match(_QUOTED, text[pos:], re.S)
            if not label:
                raise ValueError("unclosed Mermaid node label")
            start = pos + label.start(1)
            end = pos + label.end()
            while end < len(text) and text[end].isspace():
                end += 1
            if not text.startswith(closer, end):
                raise ValueError("unsupported Mermaid node label delimiter")
            value = label[1]
        else:
            start = pos
            end = text.find(closer, pos)
            if end == -1:
                raise ValueError("unclosed Mermaid node shape")
            value = text[start:end]
        cursor = end + len(closer)
        masked[match.start() : cursor] = " " * (cursor - match.start())
        yield start, value
    remainder = "".join(masked)
    subgraph = re.fullmatch(r"\s*subgraph\s+(.+?)\s*", remainder)
    if subgraph:
        yield subgraph.start(1), subgraph[1]
        return
    if remainder.strip() == "subgraph" and "subgraph" in text:
        return
    # After removing known labels, only native topology tokens can remain.
    # Do not silently interpret other syntaxes (e.g. expanded edge labels).
    if not re.fullmatch(r"[\w.\s;:&<>!=\-]+|", remainder):
        raise ValueError("unsupported Mermaid flowchart statement")


def _sequence(text):
    patterns = [
        rf"^\s*(?:participant|actor)\s+{_ALIAS}\s+as\s+(.+)",
        rf"^\s*(?:participant|actor)\s+({_ALIAS})\s*$",
        rf"^\s*{_ALIAS}\s*[-]+(?:>>?|x)\s*[+-]?{_ALIAS}\s*:\s*(.+)",
        r"^\s*note\s+(?:over|left of|right of)\s+[^:]+:\s*(.+)",
        r"^\s*(?:loop|alt|else|opt|par|and|critical|option|break)\s+(.+)",
    ]
    for pattern in patterns:
        match = re.match(pattern, text, re.S | re.I)
        if match:
            yield match.start(1), match[1]
            return
    if not text.strip() or re.match(
        r"^\s*(?:end|activate|deactivate|autonumber|rect)\b", text
    ):
        return
    raise ValueError("unsupported Mermaid sequence statement")


def textual_labels(content, kind, first_line):
    """Extract native label text with original one-based label start coordinates."""
    mode = None
    block_end = None
    marker = "'" if kind == "plantuml" else "%%"
    for line, text in _statements(content, marker, first_line):
        stripped = text.strip()
        if not stripped:
            continue
        if kind == "plantuml":
            if block_end:
                if re.fullmatch(block_end, stripped, re.I):
                    block_end = None
                    continue
                spans = [(len(text) - len(text.lstrip()), stripped)]
            elif re.match(
                r"^note\s+(?:left|right|top|bottom|over)\b[^:]*$", stripped, re.I
            ):
                block_end = r"end\s*note"
                continue
            elif stripped.lower() in {"legend", "title", "header", "footer", "caption"}:
                block_end = r"end\s*" + stripped
                continue
            else:
                spans = _plantuml(text)
        elif mode is None:
            if re.fullmatch(
                r"(?:flowchart|graph)(?:\s+(?:TB|TD|BT|RL|LR))?;?", stripped
            ):
                mode = "flow"
            elif stripped == "sequenceDiagram":
                mode = "sequence"
            else:
                raise ValueError("unsupported Mermaid diagram type")
            continue
        else:
            spans = _flowchart(text) if mode == "flow" else _sequence(text)
        for offset, label in spans:
            prefix = text[:offset]
            physical_line = line + prefix.count("\n")
            column = len(prefix.rsplit("\n", 1)[-1]) + 1
            label = re.sub(r"\\[nlr]", "  ", label)
            yield f"{kind}/line-{physical_line}:{column}", label
    if block_end:
        raise ValueError("unclosed PlantUML label block")
