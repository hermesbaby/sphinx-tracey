"""Native directive source adapters (EXP-09, REQ-043, REQ-050).

Only attach physical coordinates after matching native semantic cells/inline
nodes to the exact source. A failed mapping is not an editable span.
"""

from __future__ import annotations

import csv
import hashlib
import re
import sys
from contextlib import contextmanager
from pathlib import Path
from weakref import WeakKeyDictionary

from docutils import nodes
from docutils.parsers.rst import states
from docutils.parsers.rst.directives.tables import CSVTable
from myst_parser.mdit_to_docutils.base import (
    MockRSTParser,
    make_document,
    parse_directive_text,
    token_line,
)

from .csv_source import fields
from .syntax import CANDIDATE, parse_identifier

CONTENT = "tracey_content"
ANCHOR = "tracey_anchor"
MARKUP = "tracey_markup"
LITERAL = "tracey_literal"
PROBLEM = "tracey_adapter_problem"
GRID_DETACHED = "tracey_grid_detached"

_MODULE_FINGERPRINTS = WeakKeyDictionary()


class StaleModuleError(ValueError):
    """The native module is cached despite a changed dependency."""


_ANCHOR = re.compile(r"(?<![\w)\]}#^\\])" + CANDIDATE.pattern)


def _disable(node):
    """Preserve native rendering while denying Tracey semantics in this subtree."""
    for child in node.findall(nodes.inline):
        child.attributes.pop(CONTENT, None)
        child.attributes.pop(ANCHOR, None)


def _problem(node, message, source, line):
    node[PROBLEM] = (message, str(source), line)


def blocked_dbm_snapshot(renderer, arguments, options, source, line):
    """Reject SQLite WAL stores before native reads can create sidecars.

    A read-only SQLite connection may create or update WAL/SHM companions.
    The main file alone is also not a complete provenance witness in WAL mode.
    A stable rollback-journal snapshot and traditional DBM stores remain native.
    """
    data = options.get("source") or (arguments[0] if arguments else None)
    if not data:
        return None  # native directive reports the missing input
    env = renderer.sphinx_env
    _, filename = env.relfn2path(data)
    path = Path(filename)
    try:
        # Observe only an ordinary local project file, never probe an external
        # path or a special file on behalf of the native directive.
        if (
            not path.resolve().is_relative_to(Path(env.srcdir).resolve())
            or not path.is_file()
        ):
            return None
        with path.open("rb") as stream:
            header = stream.read(20)
    except OSError:
        return None  # native directive reports unavailable input
    if not header.startswith(b"SQLite format 3\x00"):
        return None
    companions = [Path(str(path) + suffix) for suffix in ("-wal", "-shm", "-journal")]
    present = [companion for companion in companions if companion.exists()]
    if header[18:20] == b"\x01\x01" and not present:
        return None
    env.note_dependency(path)
    for companion in present:
        env.note_dependency(companion)
    message = (
        "SQLite WAL or active journal is not a stable read-only DBM snapshot; "
        "use a checkpointed rollback-journal copy or another DBM backend"
    )
    node = nodes.paragraph("", message)
    _problem(node, message, source, line)
    return node


def _marked(text, offset=0, full=None):
    """Return ordinary inline text, with native unescaped carets annotated."""
    full = text if full is None else full
    result = []
    pos = 0
    for hit in _ANCHOR.finditer(text):
        if hit.start() > pos:
            result.append(nodes.Text(text[pos : hit.start()]))
        candidate = hit.group()
        start = offset + hit.start()
        before = full[:start]
        anchor = nodes.inline("", candidate)
        anchor[ANCHOR] = (
            candidate,
            before.count("\n"),
            len(before.rsplit("\n", 1)[-1]),
        )
        result.append(anchor)
        pos = hit.end()
    if pos < len(text):
        result.append(nodes.Text(text[pos:]))
    return result


def is_grid_row(node):
    return (
        isinstance(node, nodes.container) and node.get("design_component") == "grid-row"
    )


def attach_grid_markers(row, is_marker):
    """Place an authored detached marker inside the preceding native grid item.

    Native grid validation runs immediately after nested parsing. Only move a
    proven marker-only paragraph, never an arbitrary invalid child. Preserve
    its source node and record the original detached boundary for the collector.
    """
    if not is_grid_row(row):
        return
    previous = None
    for child in list(row.children):
        if (
            isinstance(previous, nodes.container)
            and previous.get("design_component") == "grid-item"
            and isinstance(child, nodes.paragraph)
            and is_marker(child)
        ):
            row.remove(child)
            previous.append(child)
            child[GRID_DETACHED] = True
        previous = child


def markdown_grid_marker(paragraph):
    """Only native MyST-observed marker text can establish the boundary."""
    if len(paragraph.children) != 1:
        return False
    wrapper = paragraph[0]
    if not isinstance(wrapper, nodes.inline) or CONTENT not in wrapper:
        return False
    text = wrapper[CONTENT][2].strip()
    anchors = [n for n in wrapper.findall(nodes.inline) if ANCHOR in n]
    return (
        len(anchors) == 1
        and anchors[0].astext() == text
        and wrapper.astext().strip() == text
        and parse_identifier(text[1:]) is not None
    )


def render_rst(renderer, token):
    """Observe the instance-local Docutils inliner, preserving native output."""
    newdoc = make_document()
    newdoc["source"] = renderer.document["source"]
    newdoc.settings = renderer.document.settings
    newdoc.reporter = renderer.reporter
    inliner = states.Inliner()
    native = inliner.parse
    observations = []
    origins = {}

    from .parser import INCLUDES, SOURCE_CONTEXT, SOURCE_LINES
    from .sources import SourceFile

    events = renderer.document[INCLUDES]
    native_events = {}
    contexts = {}

    def native_context():
        depth = max(0, len(getattr(newdoc, "include_log", [])) - 1)
        return (
            *renderer._include_chain,
            *(native_events[i] for i in range(1, depth + 1) if i in native_events),
        )

    def native_source(path, line, chain):
        if len(chain) > len(renderer._include_chain):
            event = events[chain[-1]]
            source = event.get("source")
            if source and Path(path).resolve() == Path(source[0]):
                return source[0], line + source[2] - 1
        return str(path), line

    def include_witness(path, text, options):
        """Check the actual native include reader's result against complete lines."""
        try:
            file = SourceFile(
                Path(path),
                options.get("encoding", renderer.sphinx_env.config.source_encoding),
            )
            selected = text.splitlines()
            start = options.get("start-line") or 0
            end = options.get("end-line")
            # The native reader slices first, then clips by textual delimiters.
            # Unique full-line witnesses are safe; mid-line clipping is not.
            begin, stop, _ = slice(start, end).indices(len(file.lines))
            candidates = [
                i
                for i in range(begin, stop)
                if i + len(selected) <= stop
                and file.lines[i : i + len(selected)] == selected
            ]
            if not selected or len(candidates) != 1:
                return None
            first = candidates[0] + 1
            return str(Path(path).resolve()), file.digest, first, first + len(selected)
        except (OSError, UnicodeError, LookupError, TypeError, ValueError):
            return None

    def observe(text, lineno, memo, parent):
        contexts[len(observations)] = native_context()
        output, messages = native(text, lineno, memo, parent)
        observations.append((text, lineno, output.copy()))
        return output, messages

    inliner.parse = observe
    parser = MockRSTParser(inliner=inliner)

    # Native nested parsing must use the same instance-local observer.
    # Wrap only the invoked directive class, not the global registry.
    def run_directive(state, directive, match, name, presets):
        native_run = type(state).__bases__[0].run_directive
        start = state.state_machine.line_offset
        chain = native_context()
        included = None
        generation = None
        if name == "include":

            class ObservedInclude(directive):
                def read_file(self, path):
                    nonlocal included
                    text = super().read_file(path)
                    included = {
                        "path": str(Path(path).resolve()),
                        "source": include_witness(path, text, self.options),
                    }
                    return text

            directive = ObservedInclude
        if name == "datatemplate" or name.startswith("datatemplate:"):

            class Observed(directive):
                def run(self):
                    nonlocal generation
                    start = len(observations)
                    source, line = self.state_machine.get_source_and_line(self.lineno)
                    if name == "datatemplate:dbm":
                        problem = blocked_dbm_snapshot(
                            renderer,
                            self.arguments,
                            self.options,
                            source or newdoc["source"],
                            line,
                        )
                        if problem is not None:
                            return [problem]
                    with observe_templates(renderer, name) as loaded:
                        result = super().run()
                    try:
                        generated = generated_origin(
                            renderer,
                            name,
                            self.arguments,
                            self.options,
                            source or newdoc["source"],
                            line,
                            loaded,
                            result,
                        )
                    except StaleModuleError as exc:
                        generated = None
                        for node in result:
                            if isinstance(node, nodes.Element):
                                _problem(
                                    node, str(exc), source or newdoc["source"], line
                                )
                    generation = generated
                    for index in range(start, len(observations)):
                        origins.setdefault(index, generated)
                    return result

            directive = Observed
        result = native_run(state, directive, match, name, presets)
        roots = [
            n
            for n in result[0]
            if isinstance(n, nodes.Element)
            and not isinstance(n, (nodes.target, nodes.system_message))
        ]
        if name == "include" and included is not None:
            marker = nodes.Element()
            observe_bounds(state, start, marker, chain)
            index = len(events)
            events.append(
                {
                    "parent": chain,
                    "invocation": marker.get(SOURCE_LINES),
                    "source": included["source"],
                }
            )
            if roots:
                for root in roots:
                    root[SOURCE_CONTEXT] = (*chain, index)
            else:
                depth = max(0, len(getattr(newdoc, "include_log", [])) - 1)
                if depth:
                    native_events[depth] = index
        elif len(roots) == 1:
            observe_bounds(state, start, roots[0], chain)
        if generation is not None:
            marker = nodes.Element()
            observe_bounds(state, start, marker, chain)
            events.append(
                {
                    "parent": chain,
                    "invocation": marker.get(SOURCE_LINES),
                    "source": None,
                    "generated": generation,
                }
            )
        return result

    def nested_parse(state, block, input_offset, node, *args, **kwargs):
        start = len(observations)
        result = (
            type(state)
            .__bases__[0]
            .nested_parse(state, block, input_offset, node, *args, **kwargs)
        )
        if is_grid_row(node):
            markers = set()
            for text, _, output in observations[start:]:
                if (
                    len(output) == 1
                    and isinstance(output[0], nodes.Text)
                    and str(output[0]) == text
                    and _ANCHOR.fullmatch(text)
                    and parse_identifier(text[1:]) is not None
                ):
                    markers.add(id(output[0]))
            attach_grid_markers(
                node,
                lambda paragraph: (
                    len(paragraph.children) == 1 and id(paragraph[0]) in markers
                ),
            )
        return result

    def init_state(state, machine, debug=False):
        type(state).__bases__[0].__init__(state, machine, debug)
        state.nested_sm_kwargs = {
            "state_classes": parser.state_classes,
            "initial_state": "Body",
        }

    def physical_lines(node, block, chain):
        """Use Docutils' actual input StringList source offsets, not rendered text."""
        try:
            if not block or len(block) != len(block.items):
                return
            rawpath = str(block.items[0][0])
            path, _ = native_source(rawpath, 1, chain)
            file = SourceFile(Path(path), renderer.sphinx_env.config.source_encoding)
            numbers = [
                native_source(rawpath, offset + 1, chain)[1]
                for source, offset in block.items
                if str(source) == rawpath
            ]
            if len(numbers) != len(block) or numbers != list(
                range(numbers[0], numbers[0] + len(numbers))
            ):
                return
            for line, value in zip(numbers, block, strict=True):
                physical = file.line(line)
                if physical != value and not (
                    physical.endswith(value)
                    and not physical[: len(physical) - len(value)].strip(" \t")
                ):
                    return
            first, stop = numbers[0], numbers[-1] + 1
            node[SOURCE_LINES] = (path, file.digest, first, stop, first, stop)
            node[SOURCE_CONTEXT] = chain
        except (OSError, UnicodeError, LookupError, IndexError, TypeError):
            return

    def observe_bounds(state, start, node, chain=None):
        sm = state.state_machine
        end = sm.line_offset + 1
        if 0 <= start < end <= len(sm.input_lines):
            physical_lines(
                node,
                sm.input_lines[start:end],
                native_context() if chain is None else chain,
            )

    def list_item(state, indent):
        start = state.state_machine.line_offset
        result = type(state).__bases__[0].list_item(state, indent)
        observe_bounds(state, start, result[0])
        return result

    def definition_list_item(state, termline):
        # Docutils is on the definition's first indented line.
        start = state.state_machine.line_offset - len(termline)
        result = type(state).__bases__[0].definition_list_item(state, termline)
        observe_bounds(state, start, result[0])
        return result

    def build_table_row(state, rowdata, tableline):
        row = type(state).__bases__[0].build_table_row(state, rowdata, tableline)
        # Native cell StringLists retain exactly the originating physical
        # line offsets. Spanning cells can straddle rows; do not guess there.
        cells = [cell for cell in rowdata if cell is not None]
        if len(cells) != len(rowdata) or not cells or any(cell[0] for cell in cells):
            return row
        try:
            locations = [pair for cell in cells for pair in cell[3].items]
            path = str(locations[0][0])
            if any(str(source) != path for source, _ in locations):
                return row
            chain = native_context()
            path, _ = native_source(path, 1, chain)
            file = SourceFile(Path(path), renderer.sphinx_env.config.source_encoding)
            first, last = (
                native_source(path, min(n for _, n in locations) + 1, chain)[1],
                native_source(path, max(n for _, n in locations) + 1, chain)[1],
            )
            if not all(
                value.strip() in file.line(native_source(path, offset + 1, chain)[1])
                for cell in cells
                for value, (source, offset) in zip(cell[3], cell[3].items, strict=True)
            ):
                return row
            # The physical grid separator terminating this row belongs to
            # the row's source extent. Simple tables have no row separator.
            stop = last + 1
            if re.fullmatch(r"\s*\+(?:[-=]+\+)+\s*", file.line(stop)):
                stop += 1
            row[SOURCE_LINES] = (path, file.digest, first, stop, first, stop)
            row[SOURCE_CONTEXT] = chain
        except (OSError, UnicodeError, LookupError, IndexError, TypeError, ValueError):
            pass
        return row

    def whole_structure(name, kinds):
        def observe_structure(state, *args, **kwargs):
            start = state.state_machine.line_offset
            parent = state.parent
            before = len(parent.children)
            result = getattr(type(state).__bases__[0], name)(state, *args, **kwargs)
            for node in parent.children[before:]:
                if isinstance(node, kinds):
                    observe_bounds(state, start, node)
            return result

        return observe_structure

    nested_cache = []
    parser.state_classes = tuple(
        type(
            cls.__name__,
            (cls,),
            {
                "__init__": init_state,
                "nested_sm_cache": nested_cache,
                "nested_parse": nested_parse,
                **({"list_item": list_item} if hasattr(cls, "list_item") else {}),
                **(
                    {"definition_list_item": definition_list_item}
                    if hasattr(cls, "definition_list_item")
                    else {}
                ),
                **(
                    {"build_table_row": build_table_row}
                    if hasattr(cls, "build_table_row")
                    else {}
                ),
                **(
                    {"bullet": whole_structure("bullet", nodes.bullet_list)}
                    if hasattr(cls, "bullet")
                    else {}
                ),
                **(
                    {"enumerator": whole_structure("enumerator", nodes.enumerated_list)}
                    if hasattr(cls, "enumerator")
                    else {}
                ),
                **(
                    {"run_directive": run_directive}
                    if hasattr(cls, "run_directive")
                    else {}
                ),
            },
        )
        for cls in parser.state_classes
    )
    parser.parse("\n" * token_line(token) + token.content, newdoc)

    for index, (text, line, output) in enumerate(observations):
        if not output:
            continue
        parent = output[0].parent
        if not isinstance(parent, nodes.TextElement) or any(
            node.parent is not parent for node in output
        ):
            continue
        ancestor = parent
        protected = False
        while ancestor is not None:
            if isinstance(
                ancestor,
                (nodes.substitution_definition, nodes.literal_block, nodes.raw),
            ):
                protected = True
                break
            ancestor = ancestor.parent
        if protected:
            continue
        source = parent.source or newdoc["source"]
        physical_line = line if source == newdoc["source"] else parent.line
        if not physical_line:
            continue
        chain = contexts[index]
        source, physical_line = native_source(source, physical_line, chain)
        parent[SOURCE_CONTEXT] = chain
        cursor = 0
        replacements = []
        inline_updates = []
        for child in output:
            if isinstance(child, nodes.Text):
                spelling = str(child)
                if text.startswith(spelling, cursor):
                    replacements.extend(_marked(spelling, cursor, text))
                else:
                    # An escaped or otherwise transformed spelling cannot be
                    # treated as editable authored anchor/reference.
                    break
            else:
                spelling = child.rawsource
                if (
                    isinstance(child, nodes.target)
                    and not child.astext()
                    and spelling in text[:cursor]
                ):
                    replacements.append(child)
                    continue
                if not spelling or not text.startswith(spelling, cursor):
                    break
                if isinstance(child, (nodes.emphasis, nodes.strong)):
                    delimiter = 2 if isinstance(child, nodes.strong) else 1
                    if spelling[delimiter:-delimiter] == child.astext():
                        inline_updates.append(
                            (child, _marked(child.astext(), cursor + delimiter, text))
                        )
                replacements.append(child)
            cursor += len(spelling)
        else:
            if cursor == len(text):
                for child, children in inline_updates:
                    child[MARKUP] = True
                    child[:] = children
                wrapper = nodes.inline("", "")
                generated = origins.get(index)
                if index in origins and generated is None:
                    # Do not publish any semantic observations from stale data.
                    continue
                if generated is None:
                    wrapper[CONTENT] = (str(source), physical_line, text, None)
                    if isinstance(parent, nodes.paragraph):
                        from .sources import SourceFile

                        try:
                            file = SourceFile(
                                Path(source), renderer.sphinx_env.config.source_encoding
                            )
                            lines = text.split("\n")
                            stop = physical_line + len(lines)
                            if all(
                                file.line(n) == value
                                or (
                                    file.line(n).endswith(value)
                                    and not file.line(n)[
                                        : len(file.line(n)) - len(value)
                                    ].strip(" \t")
                                )
                                for n, value in enumerate(lines, physical_line)
                            ):
                                parent["tracey_source_lines"] = (
                                    str(source),
                                    file.digest,
                                    physical_line,
                                    stop,
                                    physical_line,
                                    stop,
                                )
                        except (OSError, UnicodeError, LookupError, IndexError):
                            pass
                else:
                    wrapper[CONTENT] = (
                        str(
                            Path(renderer.sphinx_env.srcdir) / generated.invocation.path
                        ),
                        generated.invocation.line,
                        text,
                        None,
                        None,
                        generated,
                    )
                wrapper.extend(replacements)
                start = parent.index(output[0])
                parent[start : start + len(output)] = [wrapper]
    for node in newdoc:
        if node["names"]:
            renderer.document.note_explicit_target(node, node)
    renderer.current_node.extend(newdoc.children)


def _physical_body(raw, body, start):
    """Match one exact body inside its invocation; reject ambiguous mappings."""
    lines = raw.splitlines(keepends=True)
    offsets = [0]
    for line in lines:
        offsets.append(offsets[-1] + len(line))
    encoded = [line.encode() for line in body]
    if (
        start < 0
        or start + len(body) > len(lines)
        or [line.rstrip(b"\r\n") for line in lines[start : start + len(body)]]
        != encoded
    ):
        raise ValueError("CSV inline body differs from its physical source")
    return offsets[start], offsets[start + len(body)]


def map_csv(
    renderer, result, first_line, content, position, additional_options, block_text
):
    """Bind native table cell observations to dialect-mapped physical bytes."""
    tables = [table for root in result for table in root.findall(nodes.table)]
    source = Path(str(renderer.document["source"]))
    if not tables:
        for node in result:
            if isinstance(node, nodes.system_message):
                _problem(node, "native CSV table could not be parsed", source, position)
        return
    table = tables[0]
    try:
        parsed = parse_directive_text(
            CSVTable,
            first_line,
            content,
            line=position if block_text is not None else None,
            additional_options=additional_options,
        )
        opts = parsed.options
        if "url" in opts:
            for group in table.findall(nodes.tgroup):
                _disable(group)
            return
        if "file" in opts:
            root = Path(renderer.sphinx_env.srcdir).resolve()
            filename = opts["file"]
            if Path(filename).suffix.lower() != ".csv":
                for group in table.findall(nodes.tgroup):
                    _disable(group)
                return
            source = (
                root / filename.lstrip("/")
                if filename.startswith("/")
                else source.parent / filename
            )
            if source.is_symlink() or not source.resolve().is_relative_to(root):
                raise ValueError("CSV file escapes source tree")
            source = source.resolve()
            raw = source.read_bytes()
            encoding = opts.get(
                "encoding", renderer.document.settings.input_encoding or "utf-8-sig"
            )
            offset = 0
            digest = hashlib.sha256(raw).hexdigest()
        else:
            raw = source.read_bytes()
            digest = hashlib.sha256(raw).hexdigest()
            start, end = _physical_body(raw, parsed.body, position + parsed.body_offset)
            offset = start
            raw = raw[start:end]
            encoding = "utf-8"
        from .sources import source_codec

        codec, bom = source_codec(raw, encoding)
        mapped = fields(raw, opts, encoding)
        rows = list(table.findall(nodes.row))
        header = table.findall(nodes.thead)
        extra = sum(len(h.children) for h in header) - opts.get("header-rows", 0)
        if extra < 0 or len(rows) - extra != len(mapped):
            raise ValueError("CSV native row count differs from source fields")
        assignments = []
        row_ranges = []
        for row, (source_row, bounds) in zip(rows[extra:], mapped, strict=True):
            row_ranges.append(
                (row, (str(source), digest, bounds[0] + offset, bounds[1] + offset))
            )
            for entry, field in zip(row.children, source_row, strict=True):
                for wrapper in entry.findall(nodes.inline):
                    if CONTENT not in wrapper:
                        continue
                    _, _, text, _, *rest = wrapper[CONTENT]
                    start = field.text.find(text)
                    if start < 0 or field.text.find(text, start + 1) >= 0:
                        raise ValueError("CSV cell observation does not map uniquely")
                    coordinates = tuple(
                        (a + offset, b + offset) if pair is not None else None
                        for pair in field.spans[start : start + len(text)]
                        for a, b in [pair or (0, 0)]
                    )
                    assignments.append(
                        (
                            wrapper,
                            (
                                str(source),
                                1,
                                text,
                                None,
                                coordinates,
                                None,
                                rest[2] if len(rest) > 2 else (),
                            ),
                        )
                    )
        if "file" in opts:
            table["tracey_external_bytes"] = (str(source), digest, bom, len(raw))
            table["tracey_csv_encoding"] = (str(source), encoding)
        for row, value in row_ranges:
            row["tracey_source_bytes"] = value
        for wrapper, value in assignments:
            wrapper[CONTENT] = value
        # Header option data is not a physical CSV body field. Prevent false provenance.
        for row in rows[:extra]:
            _disable(row)
    except (ValueError, OSError, UnicodeError, LookupError, csv.Error) as exc:
        _disable(table)
        _problem(table, f"CSV source mapping unavailable: {exc}", source, position)


@contextmanager
def observe_templates(renderer, name):
    """Observe actual native template loads without rendering a second time."""
    if name != "datatemplate" and not name.startswith("datatemplate:"):
        yield None
        return
    env = renderer.sphinx_env
    bridge = getattr(env.get_domain("tracey").app.builder, "templates", None)
    environment = getattr(bridge, "environment", None)
    loader = getattr(environment, "loader", None)
    native = getattr(loader, "get_source", None)
    if native is None:
        yield None
        return
    root = Path(env.srcdir).resolve()
    loaded = {}

    def get_source(environment, template):
        contents, filename, uptodate = native(environment, template)
        path = Path(filename).resolve()
        env.note_dependency(path)
        loaded[template] = (
            path.relative_to(root).as_posix() if path.is_relative_to(root) else template
        )
        return contents, filename, uptodate

    # A cached Jinja template would bypass the loader and hide its dependency
    # from the current invocation. Keep this change local to one directive.
    cache = environment.cache
    had_override = "get_source" in vars(loader)
    loader.get_source = get_source
    environment.cache = None
    try:
        yield loaded
    finally:
        environment.cache = cache
        if had_override:
            loader.get_source = native
        else:
            del loader.get_source


def map_generated(
    renderer,
    result,
    name,
    first_line,
    content,
    position,
    additional_options,
    block_text,
    loaded,
):
    """Use native generated semantic nodes, but never map them to authored bytes."""
    # Invocation and dependency provenance belongs to the native directive,
    # including empty and literal-only results that contain no inline wrapper.
    if any(isinstance(node, nodes.system_message) for node in result):
        for node in result:
            if isinstance(node, nodes.system_message):
                _problem(
                    node,
                    "native data-template could not be rendered",
                    renderer.document["source"],
                    position,
                )
        return None

    from sphinxcontrib.datatemplates.directive import DataTemplateLegacy
    from sphinxcontrib.datatemplates.domain import DataTemplateDomain

    directive = (
        DataTemplateLegacy
        if name == "datatemplate"
        else DataTemplateDomain.directives[name.split(":", 1)[1]]
    )
    parsed = parse_directive_text(
        directive,
        first_line,
        content,
        line=position if block_text is not None else None,
        additional_options=additional_options,
    )
    source = Path(str(renderer.document["source"]))
    try:
        generated = generated_origin(
            renderer,
            name,
            parsed.arguments,
            parsed.options,
            source,
            position,
            loaded,
            result,
        )
    except StaleModuleError as exc:
        for node in result:
            if isinstance(node, nodes.Element):
                _disable(node)
                _problem(node, str(exc), source, position)
        return
    for node in result:
        for wrapper in node.findall(nodes.inline):
            if CONTENT in wrapper:
                _, _, text, cell, *_ = wrapper[CONTENT]
                wrapper[CONTENT] = (str(source), position, text, cell, None, generated)
    return generated


def generated_origin(
    renderer, name, arguments, options, source, position, loaded, result
):
    from .diagnostics import Location
    from .model import Generated

    env = renderer.sphinx_env
    source = Path(source)
    root = Path(env.srcdir).resolve()
    data = options.get("source") or (arguments[0] if arguments else None)
    if data:
        # The native import loader accepts a module name, not a filename.
        # Observe its already-loaded module; never import or execute it here.
        if name == "datatemplate:import-module":
            module = sys.modules.get(data)
            filename = getattr(module, "__file__", None)
            if filename:
                path = Path(filename).resolve()
                env.note_dependency(path)
                # The native loader may return the same Python module object in
                # a long-lived process. Never silently certify old data.
                try:
                    with path.open("rb") as stream:
                        fingerprint = hashlib.file_digest(stream, "sha256").digest()
                except OSError as exc:
                    raise StaleModuleError(
                        "data module unavailable; restart Sphinx"
                    ) from exc
                previous = _MODULE_FINGERPRINTS.setdefault(module, fingerprint)
                if previous != fingerprint:
                    raise StaleModuleError(
                        "data module changed while cached; restart Sphinx"
                    )
                data = (
                    path.relative_to(root).as_posix()
                    if path.is_relative_to(root)
                    else str(path)
                )
        else:
            data, filename = env.relfn2path(data)
            env.note_dependency(filename)
            data = Path(data).as_posix()
            if name == "datatemplate:dbm":
                # Some standard-library backends store multiple companion
                # files and do not create the nominal database path.
                for suffix in ("", ".db", ".dat", ".dir", ".pag"):
                    path = Path(str(filename) + suffix)
                    if path.is_file():
                        env.note_dependency(path)
    template = options.get("template")
    if loaded is None:
        for node in result:
            if isinstance(node, nodes.Element):
                _problem(
                    node,
                    "data-template loader provenance unavailable",
                    source,
                    position,
                )
        loaded = {}
    if template:
        template = loaded.get(template, template)
    return Generated(
        name,
        Location(source.resolve().relative_to(root).as_posix(), position),
        data,
        template,
        tuple(sorted(set(loaded.values()))),
    )
