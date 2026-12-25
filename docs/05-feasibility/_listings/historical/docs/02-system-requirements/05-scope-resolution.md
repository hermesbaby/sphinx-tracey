# Scope resolution

A scope is content, not a number space or anchor. Source ranges are one-based for diagnostics, with half-open exact offsets internally; include provenance must distinguish physical source and document instance. Structural associations take precedence over line/paragraph rules.

| Context | Scope |
|---|---|
| Document title | Document content |
| Section heading / standalone marker before heading | Entire corresponding section including subsections |
| Definition introducing list item | Nearest list item including descendants |
| Later paragraph of list item | Ordinary paragraph/line rule |
| Table body cell | Entire row |
| Table caption / marker before table | Entire table |
| Figure caption / marker before figure | Entire figure |
| Admonition title / marker before admonition | Entire admonition |
| Listing caption / marker before code block | Entire listing/code block, not syntax inside code |
| Definition-list term | Definition-list item |
| Footnote content | Footnote |
| Blockquote introduction | Blockquote |
| Marker introducing native div / marker before div | Entire container |
| Marker before list | Entire list |
| Marker alone on line within ordinary paragraph | Remainder of paragraph |
| Marker followed by text on ordinary line | From marker to physical line end |
| Marker-only paragraph before next eligible block | Following structural block |
| Protected context | Ignore |

A definition in a later ordinary paragraph in a container follows normal rules unless it introduces the container. More complex structural precedence (e.g. nested lists inside table cells or custom directive nodes) must be verified by experiments; the intended rule is the nearest applicable specialized semantic element, respecting explicit table-row and introducing-list conventions.

```markdown
Some introductory text. !REQ-001! Synchronize cameras.

Introductory text.
!REQ-002!
Rest of paragraph.

!REQ-003!

Following paragraph.

!SPEC-001!
## Camera subsystem
```

Case 1 excludes preceding text. Case 2 is a partial paragraph, not a sentence. Case 3 silently attaches to the next paragraph. Case 4 is equivalent to an embedded definition in the heading. Nested partial paragraphs with distinct starts and common ends are valid.

Forward attachment skips blank lines and nonrendered comments, stops at the next eligible block, and must not cross document/container boundaries or generated views. Competing markers, existing identical scope, or no next block are errors. The source marker is consumed and rendered at the canonical position. It does not create an extra empty paragraph.

All identified scopes form a forest: disjoint or strictly nested; equal or partially overlapping scopes are invalid. Parent is the closest strictly enclosing identified scope. Unidentified intermediate sections do not interrupt containment. No toctree-based cross-document containment. References before a line marker are outside its scope; references in nested scopes belong only to the innermost identified object. Explicit typed subjects do not change structural ownership.

Two definitions on one physical line are rejected, with a suggestion to move the second definition and its associated text to the next line. Distinguish physical newline from visual wrapping; hard and soft Markdown line-break rendering does not affect lexical scope. Preserve semantic line breaks in source formatters.

See [scope illustrations](../01-concept/06-scope-model.md).
