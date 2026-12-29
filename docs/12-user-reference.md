# User reference

Use this chapter to look up authoring syntax, supported scopes, commands, configuration, views, vocabulary and diagnostics. For a first project and practical workflows, start with the [user guide](01-user-guide.md). Unless explicitly identified as planned or partial, the interfaces described here are implemented in the development version; see the [continuation](06-continuation.md) for release acceptance evidence.

## Identifiers and references

An identifier starts with an ASCII letter; it may contain ASCII letters and digits, with internal hyphen, underscore, dot or colon separators. No slash, whitespace, adjacent separators or trailing separator is allowed. The final decimal suffix (if present) contains at most 18 digits, including leading zeroes. A caret immediately precedes a definition at an eligible boundary; a bare exact, case-sensitive identifier denotes a reference. A zero-only suffix requests allocation, not a reference target.

| Example                        | Meaning                                   |
| ------------------------------ | ----------------------------------------- |
| `^REQ-001` or `^REQ_001`       | Different spellings; same numerical slot. |
| `^REQ-002`, `^REQ.003`         | Same numbered family, distinct slots.     |
| `^REQ-2D-001`                  | Valid family with an internal digit.      |
| `^AUTHENTICATION`              | Singleton identifier.                     |
| `^REQ-000`                     | Request a new number.                     |
| `^123`, `^2D-REQ-001`, `^REQ-` | Invalid.                                  |
| `REQ-001`                      | An exact reference if defined.            |
| `REQ-001abc`                   | Never a partial reference to `REQ-001`.   |

See the [normative grammar](02-software-requirements.md) in the requirements for all token-boundary cases.

## Structural syntax and scope catalog

This catalog covers every structural scope in the requirements, including supported native directive and source-format variations. It distinguishes a definition's *extent* from the references it owns. The entire native element belongs to its scope; protected text and independently identified child items are included in the extent but cannot contribute references owned by the parent.

All snippets below are independent examples, not definitions in this binder. Use Markdown source files with Tracey enabled. For the scope witnesses, `SC-001` identifies the element under examination, and the `REF-10x` tokens stand for already defined targets (for example, `^REF-102 Target.` in a separate document). Each following expected extent and ownership describes the literal snippet. Where no target is present, no reference is expected. For snippets using colon fences, definition lists, task lists, block math and Sphinx Design, enable the relevant extensions:

~~~python
myst_enable_extensions = ["colon_fence", "deflist", "tasklist", "dollarmath"]
extensions = ["sphinx_tracey", "sphinx_design"]
~~~

Use a local `asset.svg` for figure and image examples, for instance:

~~~xml
<svg xmlns="http://www.w3.org/2000/svg" width="80" height="50">
  <rect x="5" y="5" width="70" height="40" fill="lightgray"/>
</svg>
~~~

### Scope overview

| Element                                      | Definition placement                                | Scope                  |
| -------------------------------------------- | --------------------------------------------------- | ---------------------- |
| Document title                               | Leading or trailing on title text                   | Entire document        |
| ATX or Setext heading                        | Leading or trailing on heading text                 | Section and children   |
| Paragraph, including wrapped content         | Leading or trailing logical boundary                | Paragraph              |
| Ordered, unordered, task or nested list item | Introduction, not arbitrary line                    | Item and descendants   |
| Whole list                                   | Detached trailing marker                            | List                   |
| Table row                                    | Body row first-cell start or last-cell end          | Row                    |
| Whole table                                  | Caption or detached trailing marker                 | Table                  |
| Figure, image                                | Figure caption or detached external marker          | Figure                 |
| Blockquote                                   | Leading, trailing or detached external marker       | Blockquote             |
| Admonition                                   | Title or detached trailing marker                   | Admonition             |
| Code listing                                 | Caption or detached trailing marker outside literal | Listing                |
| Definition list or glossary                  | Term, including alternative terms                   | Definition entry       |
| Footnote                                     | Content boundary, not the native label              | Footnote               |
| Native container or supported Design element | Eligible title or detached trailing marker          | Specific container     |
| Paragraph in parsed unknown wrapper          | Paragraph boundary                                  | Paragraph, not wrapper |
| Display equation                             | Detached trailing marker outside protected math     | Equation               |
| Diagram body or graphical file               | Bare references in eligible labels only             | No definition          |
| Detached marker after paragraph/before block | Invalid or ambiguous placement                      | No item                |

### Document title and nested scopes

~~~markdown
# ^DOC-001 Design document

## Subsystem ^SC-001

^PAR-001 Describes SYS-001.

## Next subsystem

Other material.
~~~

The title identifies the entire document, even the next subsystem. The first subsection ends before the next equal-level heading; the paragraph belongs to the first subsystem and owns the mention of the already defined `SYS-001`. Nesting itself does not create an edge. A title may instead end with the caret ID. The complete extent includes protected and independently identified children.

### Paragraph: leading marker

~~~markdown
^SC-001 First REF-102
last REF-103.
~~~

Expected scope: `paragraph`. Scope contains `REF-102`, `REF-103`; owned references: `REF-102`, `REF-103`. Other eligible references outside this extent have no owner in this independent snippet.

### Paragraph: trailing marker and hard break

~~~markdown
First REF-102  
last REF-103. ^SC-001
~~~

Expected scope: `paragraph`. Scope contains `REF-102`, `REF-103`; owned references: `REF-102`, `REF-103`. Other eligible references outside this extent have no owner in this independent snippet.

### Paragraph: same logical text rewrapped

~~~markdown
^SC-001 First REF-102 and last REF-103.
~~~

Expected scope: `paragraph`. Scope contains `REF-102`, `REF-103`; owned references: `REF-102`, `REF-103`. Other eligible references outside this extent have no owner in this independent snippet.

### Paragraph: leading marker on its own physical line

~~~markdown
^SC-001
First REF-102 and last REF-103.
~~~

Expected scope: `paragraph`. Scope contains `REF-102`, `REF-103`; owned references: `REF-102`, `REF-103`. Other eligible references outside this extent have no owner in this independent snippet.

### ATX heading and subordinate sections

~~~markdown
## ^SC-001 Heading REF-102

Body REF-103.

### Child REF-104

Body REF-105.

## Next
~~~

Expected scope: `section`. Scope contains `REF-102`, `REF-103`, `REF-104`, `REF-105`; owned references: `REF-102`, `REF-103`, `REF-104`, `REF-105`. Other eligible references outside this extent have no owner in this independent snippet.

### Setext heading

~~~markdown
Heading REF-102 ^SC-001
-----------------------

Body REF-103.

### Child REF-104

Body REF-105.

## Next
~~~

Expected scope: `section`. Scope contains `REF-102`, `REF-103`, `REF-104`, `REF-105`; owned references: `REF-102`, `REF-103`, `REF-104`, `REF-105`. Other eligible references outside this extent have no owner in this independent snippet.

### Unordered nested list item

~~~markdown
- ^SC-001 First REF-102
  - Child REF-103

  Later REF-104.
- Sibling REF-105
~~~

Expected scope: `list-item`. Scope contains `REF-102`, `REF-103`, `REF-104`; owned references: `REF-102`, `REF-103`, `REF-104`. Other eligible references outside this extent have no owner in this independent snippet.

### Ordered item with child paragraph

~~~markdown
1. First REF-102 ^SC-001

   Later REF-103.
2. Sibling REF-104
~~~

Expected scope: `list-item`. Scope contains `REF-102`, `REF-103`; owned references: `REF-102`, `REF-103`. Other eligible references outside this extent have no owner in this independent snippet.

### Task list item

~~~markdown
- [ ] ^SC-001 First REF-102
- [x] Sibling REF-103
~~~

Expected scope: `list-item`. Scope contains `REF-102`; owned references: `REF-102`. Other eligible references outside this extent have no owner in this independent snippet.

### Whole list with detached marker

~~~markdown
- First REF-102
  - Child REF-103
- Last REF-104

^SC-001
~~~

Expected scope: `list`. Scope contains `REF-102`, `REF-103`, `REF-104`; owned references: `REF-102`, `REF-103`, `REF-104`. Other eligible references outside this extent have no owner in this independent snippet.

### Table row: first-cell start

~~~markdown
| REF-102 | Header |
|---|---|
| ^SC-001 REF-103 | REF-104 |
| REF-105 | REF-106 |
~~~

Expected scope: `row`. Scope contains `REF-103`, `REF-104`; owned references: `REF-103`, `REF-104`. Other eligible references outside this extent have no owner in this independent snippet.

### Table row: last-cell end

~~~markdown
| REF-102 | Header |
|---|---|
| REF-103 | REF-104 ^SC-001 |
| REF-105 | REF-106 |
~~~

Expected scope: `row`. Scope contains `REF-103`, `REF-104`; owned references: `REF-103`, `REF-104`. Other eligible references outside this extent have no owner in this independent snippet.

### Single-column row

~~~markdown
| REF-102 |
|---|
| REF-103 ^SC-001 |
| REF-104 |
~~~

Expected scope: `row`. Scope contains `REF-103`; owned references: `REF-103`. Other eligible references outside this extent have no owner in this independent snippet.

### Whole pipe table

~~~markdown
| REF-102 | Header |
|---|---|
| REF-103 | REF-104 |

^SC-001
~~~

Expected scope: `table`. Scope contains `REF-102`, `REF-103`, `REF-104`; owned references: `REF-102`, `REF-103`, `REF-104`. Other eligible references outside this extent have no owner in this independent snippet.

### Whole table: native caption

~~~markdown
:::{table} ^SC-001 Caption REF-102

| REF-103 |
|---|
| REF-104 |
:::
~~~

Expected scope: `table`. Scope contains `REF-102`, `REF-103`, `REF-104`; owned references: `REF-102`, `REF-103`, `REF-104`. Other eligible references outside this extent have no owner in this independent snippet.

### Native list-table: multi-paragraph row

~~~markdown
:::{list-table}
:header-rows: 1

* - REF-102
  - Header
* - ^SC-001 REF-103
  - REF-104

    REF-105
* - REF-106
  - Sibling
:::
~~~

Expected scope: `row`. Scope contains `REF-103`, `REF-104`, `REF-105`; owned references: `REF-103`, `REF-104`, `REF-105`. Other eligible references outside this extent have no owner in this independent snippet.

### Inline CSV table row

~~~markdown
:::{csv-table}
:header-rows: 1

"REF-102", "Header"
"REF-103", "REF-104 ^SC-001"
"REF-105", "Sibling"
:::
~~~

Expected scope: `row`. Scope contains `REF-103`, `REF-104`; owned references: `REF-103`, `REF-104`. Other eligible references outside this extent have no owner in this independent snippet.

### Blockquote: leading marker

~~~markdown
> ^SC-001 First REF-102
>
> Last REF-103
~~~

Expected scope: `blockquote`. Scope contains `REF-102`, `REF-103`; owned references: `REF-102`, `REF-103`. Other eligible references outside this extent have no owner in this independent snippet.

### Blockquote: trailing marker

~~~markdown
> First REF-102
>
> Last REF-103 ^SC-001
~~~

Expected scope: `blockquote`. Scope contains `REF-102`, `REF-103`; owned references: `REF-102`, `REF-103`. Other eligible references outside this extent have no owner in this independent snippet.

### Blockquote: detached marker

~~~markdown
> First REF-102
>
> Last REF-103

^SC-001
~~~

Expected scope: `blockquote`. Scope contains `REF-102`, `REF-103`; owned references: `REF-102`, `REF-103`. Other eligible references outside this extent have no owner in this independent snippet.

### Admonition: title

~~~markdown
:::{admonition} ^SC-001 Title REF-102
First REF-103.

Last REF-104.
:::
~~~

Expected scope: `admonition`. Scope contains `REF-102`, `REF-103`, `REF-104`; owned references: `REF-102`, `REF-103`, `REF-104`. Other eligible references outside this extent have no owner in this independent snippet.

### Admonition: detached marker

~~~markdown
:::{note}
First REF-102.

Last REF-103.
:::

^SC-001
~~~

Expected scope: `admonition`. Scope contains `REF-102`, `REF-103`; owned references: `REF-102`, `REF-103`. Other eligible references outside this extent have no owner in this independent snippet.

### Native div container: detached marker

~~~markdown
:::box
First REF-102.

Last REF-103.
:::

^SC-001
~~~

Expected scope: `container`. Scope contains `REF-102`, `REF-103`; owned references: `REF-102`, `REF-103`. Other eligible references outside this extent have no owner in this independent snippet.

### Ordinary paragraph inside a container

~~~markdown
:::box
First REF-102.

^SC-001 Middle REF-103.

Last REF-104.
:::
~~~

Expected scope: `paragraph`. Scope contains `REF-103`; owned references: `REF-103`. Other eligible references outside this extent have no owner in this independent snippet.

### Definition list: term and multiple definitions

~~~markdown
Term REF-102 ^SC-001
: First REF-103.
: Last REF-104.

Next term REF-105
: REF-106.
~~~

Expected scope: `definition`. Scope contains `REF-102`, `REF-103`, `REF-104`; owned references: `REF-102`, `REF-103`, `REF-104`. Other eligible references outside this extent have no owner in this independent snippet.

### Glossary: alternative terms and definition

~~~markdown
:::{glossary}
^SC-001 Term REF-102
Alternative REF-103
    First REF-104.

    Last REF-105.

Other REF-106
    Sibling.
:::
~~~

Expected scope: `definition`. Scope contains `REF-102`, `REF-103`, `REF-104`, `REF-105`; owned references: `REF-102`, `REF-103`, `REF-104`, `REF-105`. Other eligible references outside this extent have no owner in this independent snippet.

### Footnote content

~~~markdown
Footnote [^a].

[^a]: ^SC-001 First REF-102.

    Last REF-103.
~~~

Expected scope: `footnote`. Scope contains `REF-102`, `REF-103`; owned references: `REF-102`, `REF-103`. Other eligible references outside this extent have no owner in this independent snippet.

### Figure caption and legend

~~~markdown
:::{figure} asset.svg
Caption REF-102 ^SC-001

Legend REF-103.
:::
~~~

Expected scope: `figure`. Scope contains `REF-102`, `REF-103`; owned references: `REF-102`, `REF-103`. Other eligible references outside this extent have no owner in this independent snippet.

### Figure detached marker

~~~markdown
:::{figure} asset.svg
Caption REF-102

Legend REF-103.
:::

^SC-001
~~~

Expected scope: `figure`. Scope contains `REF-102`, `REF-103`; owned references: `REF-102`, `REF-103`. Other eligible references outside this extent have no owner in this independent snippet.

### Image directive with external marker

~~~markdown
```{image} asset.svg
:alt: REF-102
```

^SC-001
~~~

Expected scope: `figure`. Scope contains `REF-102`; owned references: none. Other eligible references outside this extent have no owner in this independent snippet.

### Listing caption and protected code

~~~markdown
:::{code-block} text
:caption: ^SC-001 Caption REF-102

REF-103
REF-104
:::
~~~

Expected scope: `listing`. Scope contains `REF-102`, `REF-103`, `REF-104`; owned references: `REF-102`. Other eligible references outside this extent have no owner in this independent snippet.

### Fenced code listing with external marker

~~~markdown
```text
REF-102
REF-103
```

^SC-001
~~~

Expected scope: `listing`. Scope contains `REF-102`, `REF-103`; owned references: none. Other eligible references outside this extent have no owner in this independent snippet.

### Indented code listing with external marker

~~~markdown
    REF-102
    REF-103

^SC-001
~~~

Expected scope: `listing`. Scope contains `REF-102`, `REF-103`; owned references: none. Other eligible references outside this extent have no owner in this independent snippet.

### Display equation and external marker

~~~markdown
$$
REF-102 + REF-103
$$

^SC-001
~~~

Expected scope: `equation`. Scope contains `REF-102`, `REF-103`; owned references: none. Other eligible references outside this extent have no owner in this independent snippet.

### Sphinx Design card title

~~~markdown
:::{card} ^SC-001 Card REF-102
First REF-103.

Last REF-104.
:::
~~~

Expected scope: `card`. Scope contains `REF-102`, `REF-103`, `REF-104`; owned references: `REF-102`, `REF-103`, `REF-104`. Other eligible references outside this extent have no owner in this independent snippet.

### Sphinx Design dropdown title

~~~markdown
:::{dropdown} Drop REF-102 ^SC-001
First REF-103.

Last REF-104.
:::
~~~

Expected scope: `dropdown`. Scope contains `REF-102`, `REF-103`, `REF-104`; owned references: `REF-102`, `REF-103`, `REF-104`. Other eligible references outside this extent have no owner in this independent snippet.

### Sphinx Design tab item

~~~markdown
::::{tab-set}
:::{tab-item} ^SC-001 Tab REF-102
REF-103
:::
:::{tab-item} Other REF-104
REF-105
:::
::::
~~~

Expected scope: `tab-item`. Scope contains `REF-102`, `REF-103`; owned references: `REF-102`, `REF-103`. Other eligible references outside this extent have no owner in this independent snippet.

### Sphinx Design grid container

~~~markdown
::::{grid} 2
:::{grid-item}
REF-102
:::
:::{grid-item}
REF-103
:::
::::

^SC-001
~~~

Expected scope: `grid`. Scope contains `REF-102`, `REF-103`; owned references: `REF-102`, `REF-103`. Other eligible references outside this extent have no owner in this independent snippet.

### Horizontal list item

~~~markdown
```{hlist}
:columns: 2

- ^SC-001 REF-102
- REF-103
```
~~~

Expected scope: `list-item`. Scope contains `REF-102`; owned references: `REF-102`. Other eligible references outside this extent have no owner in this independent snippet.

### Sphinx Design tab set

~~~markdown
::::{tab-set}
:::{tab-item} First REF-102
REF-103
:::
:::{tab-item} Second REF-104
REF-105
:::
::::

^SC-001
~~~

Expected scope: `tab-set`. Scope contains `REF-102`, `REF-103`, `REF-104`, `REF-105`; owned references: `REF-102`, `REF-103`, `REF-104`, `REF-105`. Other eligible references outside this extent have no owner in this independent snippet.

### Backtick directive fence (same semantics)

~~~markdown
```{note}
First REF-102.

Last REF-103.
```

^SC-001
~~~

Expected scope: `admonition`. Scope contains `REF-102`, `REF-103`; owned references: `REF-102`, `REF-103`. Other eligible references outside this extent have no owner in this independent snippet.

### Embedded reStructuredText grid table

~~~markdown
```{eval-rst}
+----------------------+---------+
| Header REF-102       | Header  |
+======================+=========+
| ^SC-001 REF-103      | REF-104 |
+----------------------+---------+
| REF-105              | REF-106 |
+----------------------+---------+
```
~~~

Expected scope: `row`. Scope contains `REF-103`, `REF-104`; owned references: `REF-103`, `REF-104`. Other eligible references outside this extent have no owner in this independent snippet.

### Embedded reStructuredText paragraph

~~~markdown
:::{eval-rst}
^SC-001 First REF-102
last REF-103.

Other REF-104.
:::
~~~

Expected scope: `paragraph`. Scope contains `REF-102`, `REF-103`; owned references: `REF-102`, `REF-103`. Other eligible references outside this extent have no owner in this independent snippet.

### Embedded reStructuredText list item

~~~markdown
:::{eval-rst}
* ^SC-001 First REF-102

  Last REF-103.
* Other REF-104.
:::
~~~

Expected scope: `list-item`. Scope contains `REF-102`, `REF-103`; owned references: `REF-102`, `REF-103`. Other eligible references outside this extent have no owner in this independent snippet.

### Grid item and grid-item card

~~~markdown
:::::{grid} 2
::::{grid-item-card} ^CARD-001 Card
Description REF-102.
::::

::::{grid-item}
Description.
::::

:::::

^GRID-001
~~~

The entire grid is identified; the card is independently identified and owns the reference. A grid item can also be identified by a trailing marker immediately after its closing fence, inside the grid. For example:

~~~markdown
::::{grid} 2
:::{grid-item}
Description REF-102.
:::

^ITEM-001
:::{grid-item}
Sibling.
:::
::::
~~~

Only the first grid item is identified. Do not put an identifier into a protected layout option or an ambiguous location between unrelated containers.

### Other native containers and admonitions

The native parser provides the structure for `container`, `topic`, `sidebar`, `compound`, `epigraph`, `pull-quote`, `highlights`, `versionadded`, `versionchanged`, `deprecated`, `warning`, `tip` and other admonition variants. Use an eligible title or unambiguous external anchor where the native element supports it; otherwise identify an internal paragraph. For example:

~~~markdown
```{topic} Background ^SC-001
Context REF-102.
```

```{warning}
^SC-002 Check REF-103 before proceeding.
```

```{versionadded} 1.0
Initial note.

^SC-003 This paragraph describes the change.
```
~~~

The topic is a titled `admonition` scope in the current adapter; internal paragraphs remain individually identified. The version number and unrelated options are not Tracey definitions. Native version-change directives can produce an inline introductory node rather than an eligible paragraph; place the identifier in a separate parsed paragraph, not the initial inline text. The supported directive profile in the requirements gives the exact compatibility obligations; equivalent native constructs and version combinations still require final release acceptance.

The following additional examples show the native variants together. They are intentionally independently identified rather than silently granting arbitrary directive wrappers semantic scopes.

~~~markdown
```{container} box
^VAR-001 Internal paragraph.
```

```{sidebar} Side note ^VAR-002
Body text.
```

```{compound}
^VAR-003 Internal paragraph.
```

```{epigraph}
^VAR-004 Quoted text.
```

```{pull-quote}
^VAR-005 Quoted text.
```

```{highlights}
^VAR-006 Quoted text.
```

```{tip}
^VAR-007 Internal paragraph.
```

```{versionchanged} 1.0
Initial note.

^VAR-008 Internal paragraph.
```

```{deprecated} 1.0
Initial note.

^VAR-009 Internal paragraph.
```
~~~

Expected scope kinds in order: paragraph, admonition, paragraph, blockquote, blockquote, blockquote, paragraph, paragraph, paragraph. The version-change examples deliberately place the definition after a separate introductory paragraph.

### External CSV table

`measurements.csv`:

~~~text
ID,Description
^SC-001,Operator authentication
Other label,Ordinary unmarked row
~~~

`index.md`:

~~~markdown
```{csv-table} Measurement records
:header-rows: 1
:file: measurements.csv
```
~~~

The first body row defines an independent row. Allocation, if requested, operates on the physical local CSV cell and preserves the CSV dialect and unrelated bytes. A native table caption may instead identify the whole table. Remote CSV and spreadsheet formats are excluded from cell semantics; eligible authored captions retain native scope behavior.

### Includes and listings

`part.inc`:

~~~markdown
^SC-001 Included paragraph.
~~~

`sample.py`:

~~~python
# A literal example containing REF-102, not a Tracey occurrence.
print("example")
~~~

`index.md`:

~~~markdown
```{include} part.inc
```

```{literalinclude} sample.py
:caption: ^LIST-001 Example program
```
~~~

The include contributes the authored paragraph and its source placement. Repeated instantiation of the same definition is invalid. The listing caption identifies the whole listing, but the literal Python file is protected. A pending ID in an included authored source can be allocated only when the physical write is safe.

### Diagram sources and figure boundaries

~~~markdown
```{uml}
@startuml
component "Control PC SYSC-001" as PC
component "Camera SYSC-002" as CAM
PC --> CAM : IF-001
@enduml
```

^FIG-001
~~~

An eligible diagram's external marker identifies the figure; internal labels are read-only generic references to already defined items. A declared arrow is not a typed edge. The same applies to the bounded Mermaid label grammar:

~~~markdown
```{mermaid}
flowchart LR
  PC[Control PC SYSC-001] -->|IF-001| CAM[Camera SYSC-002]
```
~~~

To use external local diagram files instead of embedded bodies, save the PlantUML text as `model.puml` and the Mermaid text as `model.mmd`, then incorporate them with eligible captions:

~~~markdown
```{uml} model.puml
:caption: ^FIG-002 External PlantUML.
```

```{mermaid} model.mmd
:caption: ^FIG-003 External Mermaid.
```
~~~

Without an identified figure, the nearest identified enclosing item owns the eligible references, or they remain unowned. Use native `sphinxcontrib.plantuml` and `sphinxcontrib.mermaid` rendering extensions as needed. Internal alias names and unsupported chart syntax do not supply authored references. SVG text, supported SVG HTML labels, Draw.io shape/connector/group/note labels, and editable Draw.io SVG embedded logical model text follow the same read-only profile. For a plain SVG:

~~~xml
<svg xmlns="http://www.w3.org/2000/svg" width="200" height="60">
  <text x="5" y="20">Camera SYSC-002</text>
</svg>
~~~

The document incorporates that file using a `figure` or `image` directive. In a Draw.io file place the ID in visible shape or connector label text; Tracey reads the embedded editable model preferentially in a `.drawio.svg`. Text converted to outlines, hidden layers/cells, geometry, scripts and metadata are not occurrences. A caret inside a label is neither a definition nor recovered as a bare reference. See the [diagram authoring guide](01-user-guide.md#figures-and-diagrams-references-only) for the full bounded grammar and unsupported variants.

### Template-generated and unknown directive content

With the native datatemplates extension installed and added to `extensions` as `"sphinxcontrib.datatemplates"`, use completed IDs in the incorporated output.

`data.json`:

~~~json
{"id": "TC-001", "target": "REQ-001", "unused": "REQ-099"}
~~~

`index.md`:

~~~markdown
# Generated verification

^REQ-001 Requirement.

```{datatemplate:json} data.json

^{{ data.id }} Verification. Verifies {{ data.target }}.
```
~~~

The incorporated result defines a paragraph and its direct verification relationship, while the unused ID in the data does not contribute an occurrence. Tracey observes the native result, not unused data fields, raw template source or opaque content. It cannot allocate back into generated inputs. For unknown third-party directives, compatible parsed paragraphs or other recognized native structures may contribute semantics, but the wrapper itself is not automatically an item.

~~~markdown
```{foreign-wrapper}
^SC-001 Parsed paragraph.
```
~~~

This schematic example assumes an installed directive that parses its body into native paragraphs. A detached marker attempting to identify that unknown wrapper is unsupported. `only` (conditional or builder-dependent input) is not supported as a source of semantic variation. `toctree`, `contents` and generated Tracey views do not contribute authored occurrences.

### Invalid placements and protected contexts

~~~markdown
Content ^SC-001 in the middle.

Another paragraph.

^SC-002

Next paragraph.

| ^SC-003 Header | Middle | Last |
| -------------- | ------ | ---- |
| First          | ^SC-004 Middle | Last |
~~~

The middle marker, detached paragraph marker, header marker and middle-cell marker are invalid. A marker never associates forward with a following block across blank lines. Two defining anchors in one native element are invalid. For a row, a leading anchor in the first cell or trailing anchor in the last cell is valid, including a one-column table; a marker in any other position is not.

Native syntax is protected, including escaped caret tokens, inline/fenced/indented literal code, math, comments, raw HTML/LaTeX, YAML frontmatter, explicit targets, substitutions, strikethrough, URL/path/link/image destinations and text, wikilinks and native footnote label syntax. The protected text is still part of an enclosing structural scope, but it does not contribute semantic occurrences.

~~~markdown
---
title: ^SC-001
---

Escaped \^SC-002; inline code `^SC-003 REF-102`; math $REF-102$.

<!-- ^SC-004 REF-102 -->

[REF-102](https://example.org/REF-102)

[[notes#^SC-005]] and ![[notes#^SC-005]]

~~^SC-006 REF-102~~

```text
^SC-007 REF-102
```
~~~

None of these tokens defines an item or contributes a Tracey reference. A native footnote reference like `[^a]` is not a caret definition; the footnote content can have its own definition as shown above. A graphical resource's eligible visible labels are the explicit exception to normal literal-code protection; ordinary code remains protected.

(configuration)=

## Configuration

Tracey requires no additional configuration for local authoring. Add `"sphinx_tracey"` to `extensions`; MyST is activated automatically. If also listing `"myst_parser"`, list it first.

| Setting                | Default    | Purpose                                                            |
| ---------------------- | ---------- | ------------------------------------------------------------------ |
| `tracey_inventory`     | `""`       | Optional Git inventory string, list or mapping.                    |
| `tracey_vocabulary`    | `{}`       | Select packaged, file and inline YAML relationship vocabulary.     |
| `tracey_relationships` | `{}`       | Extend typed relationship vocabulary.                              |
| `tracey_conjunctions`  | `[]`       | Additive conjunctions in target lists.                             |
| `tracey_constraints`   | `[]`       | Relationship-count checks.                                         |
| `tracey_id_format`     | `"[{id}]"` | Visible spelling of definition identifiers.                        |
| `tracey_tif_content`   | `False`    | Explicitly include scoped text in the local TIF export.            |
| `tracey_tif_documents` | `""`       | Comma-separated Sphinx document names for an incomplete selection. |

The inventory setting accepts the forms in the [federation interface](03-software-design.md#planned-inventory-federation-wp-20) (REQ-068, TST-54). The string shorthand retains single-inventory read/write semantics; the list shorthand is read-only, and a mapping explicitly selects optional `publish` and `consume` inputs. Empty string, list or mapping disables inventory access. The storage-ref suffix syntax (ADR-024) is implemented in the WP-20 development increment; see the [storage reference guide](01-user-guide.md#selecting-an-inventory-storage-reference). Snapshots occupy `.tracey/snapshots/<encoded-project>/<encoded-source-branch>/index.tracey.json` (ADR-025); unrelated files are not inventory inputs. Relative paths resolve from the configuration directory; invalid configuration, including the obsolete `tracey_inventory_url` key, prevents all inventory access.

The format controls definition presentation only; use the `{id}` placeholder. It does not change exact identity or reference syntax.

~~~python
tracey_id_format = "({id})"
~~~

A definition authored as `^REQ-001` displays as `(REQ-001)` instead of `[REQ-001]`. The bare reference `REQ-001` still resolves to the same item.

See [domain-specific vocabulary examples](13-domain-vocabularies.md) for optional composable engineering resources.

The optional `tracey_vocabulary` dictionary accepts `builtin` (Boolean, default true), `files` (list of YAML paths relative to the configuration directory, default empty) and `inline` (YAML string, default empty). These options can be combined. Disabling the built-in relationship vocabulary does not disable generic references or additive conjunctions.

~~~python
tracey_vocabulary = {
    "builtin": False,
    "files": ["custom.yaml"],
    "inline": "relationships: enables",
}
~~~

A vocabulary file contains a `relationships` root property, with optional `schemaVersion: "1.0"`. Use the [version 1 vocabulary schema](https://raw.githubusercontent.com/hermesbaby/sphinx-tracey/main/src/sphinx_tracey/schemas/vocabulary-1.schema.json) in a YAML-capable editor. The schema is also shipped in the package. Tracey accepts scalar or list shorthand and full mappings with optional `forward`, `inverse`, `neutral` and `families` keys. Directional aliases can use scalar, list or language-code mappings; family restrictions use `source` and `target` selections. The canonical key is the default forward alias if no forward value is supplied. Conflicting aliases or differing explicit family restrictions are rejected, not overridden by file order. Vocabulary files are configuration resources, not Markdown frontmatter or sources of relationship edges.

The existing `tracey_relationships` Python dictionary remains supported as an additive compatibility interface; its family pairs retain the `(source, target)` tuple syntax. The same semantic conflict checks apply. `tracey_conjunctions` adds phrases without replacing the built-in conjunctions.

`tracey_constraints` is a list of dictionaries. Each includes `family`; options are `direction` (default `incoming`), `type` (default `references`), `min` (default 1), `max` (default no upper bound), and `severity` (default `warning`, alternatively `error`). Each counts unique direct relationships for the selected locally defined items. Use strict Sphinx builds to fail on warnings as well. This does not execute tests or prove compliance.

Relevant native Sphinx settings:

| Setting                  | Purpose                                                            |
| ------------------------ | ------------------------------------------------------------------ |
| `project`                | Unique project name for the shared inventory.                      |
| `html_baseurl`           | Absolute HTTP(S) base URL for published external destinations.     |
| `language`               | Output language, independent of authoring vocabulary.              |
| `tracey_source_language` | Optional authored language override for custom language selection. |
| `myst_enable_extensions` | Enable syntax such as `deflist`, `colon_fence` and `dollarmath`.   |
| `extensions`             | Enable native third-party directives such as `sphinx_design`.      |

See [distributed traceability](01-user-guide.md#distributed-traceability) before configuring inventory synchronization; eligible builds can publish Git snapshots.

## Command-line interface

| Command or option                         | Effect                                                 |
| ----------------------------------------- | ------------------------------------------------------ |
| `sphinx-tracey --help`                    | Show commands and help.                                |
| `sphinx-tracey --version`                 | Show the installed version.                            |
| `sphinx-tracey allocate --help`           | Show allocation arguments and options.                 |
| `sphinx-tracey allocate docs`             | Allocate pending zero-suffix IDs in eligible sources.  |
| `-n`, `--dry-run`                         | Validate and show assignments without writing.         |
| `-c PATH`                                 | Directory of `conf.py` (defaults to source directory). |
| `-d PATH`                                 | Separate persistent allocator doctree cache.           |
| `-D NAME=VALUE`                           | Override a configuration setting; repeat as needed.    |
| `sphinx-build -b tracey -W docs _build/t` | Export diagnostic model; no source writes.             |
| `sphinx-build -b html -W docs _build/h`   | Render HTML; may publish an enabled Git inventory.     |

The `allocate` positional path is the Sphinx source directory, not an individual Markdown file. Its configuration determines the effective corpus. Do not share its `-d` cache with `sphinx-build`. Allocation returns 0 for successful dry runs, writes and no-op runs; allocation conflicts/exhaustion return 1, and incorrect arguments or Sphinx setup errors return 2. Inventory diagnostics may be warnings. Read the actual command output; these exit codes do not represent test execution or a standalone coverage gate.

~~~bash
sphinx-tracey allocate docs --dry-run
sphinx-tracey allocate docs
sphinx-build -b html -W docs _build/html
~~~

Save all editor buffers first. Review the dry-run assignments, execute allocation, then inspect `git diff` and reload changed files in the editor. For a live-save workflow, run the explicit allocation command before rebuilding on saved changes, with a separate cache if desired. Ensure the watcher converges after its own edits (the allocator is idempotent). It is not an implicit Sphinx build action. Do not run allocation against this specification binder.

If the inventory is enabled, even a dry run can read Git/cache state but the allocator never publishes snapshots. Unsafe, conflicting or stale observations prevent allocation; fix the diagnostics before retrying. The independent analysis commands are described below.

(built-in-relationship-vocabulary)=

## Built-in relationship vocabulary

All five built-in authoring languages are enabled together. The following tables list every accepted built-in forward and inverse phrase, including aliases and supported singular gender variants. Use the canonical key when filtering model exports, views or relationship-count constraints. An em dash means there is no built-in inverse phrase.

The engineering meanings apply across languages. The tables describe engineering intent, not imposed item families or a standard-specific metamodel. Without optional family restrictions, any resolved item IDs may be endpoints. Inverse phrases reverse the written endpoints; they do not create a second canonical type.

`addresses` expresses that an item addresses a problem or finding without necessarily solving it. Use `fixes` for correcting a defect, `solves` for providing a solution to a problem, and `resolves` for settling an issue or conflict. These are separate authored claims, not evidence that a defect has been verified as corrected or that an issue tracker has been closed. No one relationship implies another. Some natural-language translations overlap; the controlled vocabulary uses different phrases to preserve the intended canonical type.

### English (en)

| Canonical type | Forward phrases               | Inverse phrases                   | Engineering meaning                                             |
| -------------- | ----------------------------- | --------------------------------- | --------------------------------------------------------------- |
| `see`          | see, see also                 | —                                 | Related information without a stronger claim.                   |
| `satisfies`    | satisfies                     | is satisfied by, satisfied by     | An item fulfills a requirement or need.                         |
| `verifies`     | verifies                      | is verified by, verified by       | A verification item checks a requirement.                       |
| `implements`   | implements                    | is implemented by, implemented by | A realization implements a specification or design.             |
| `depends-on`   | depends on                    | is required by, required by       | An item needs another item.                                     |
| `supersedes`   | supersedes                    | is superseded by, superseded by   | A newer item replaces an earlier one.                           |
| `derives-from` | derives from, is derived from | is the basis for                  | An item originates from a source requirement or need.           |
| `validates`    | validates                     | is validated by, validated by     | A validation item checks intended use or stakeholder needs.     |
| `mitigates`    | mitigates                     | is mitigated by, mitigated by     | A control reduces a risk or addresses its consequences.         |
| `evaluates`    | evaluates                     | is evaluated by, evaluated by     | An assessment evaluates an item or risk.                        |
| `evidences`    | evidences                     | is evidenced by, evidenced by     | An item provides evidence for a claim.                          |
| `results-from` | results from                  | results in                        | An outcome originates from an activity or event.                |
| `justifies`    | justifies                     | is justified by, justified by     | A rationale supports a decision or claim.                       |
| `affects`      | affects                       | is affected by, affected by       | A change or item has an impact on another.                      |
| `addresses`    | addresses                     | is addressed by, addressed by     | An item addresses a problem or finding.                         |
| `fixes`        | fixes                         | is fixed by, fixed by             | An item corrects a defect, fault or nonconformity.              |
| `solves`       | solves                        | is solved by, solved by           | An item provides a solution to a problem or challenge.          |
| `resolves`     | resolves                      | is resolved by, resolved by       | An item settles an open issue or conflict.                      |

Additive conjunctions: `and`.

### German (de)

| Canonical type | Forward phrases                                             | Inverse phrases                                                              |
| -------------- | ----------------------------------------------------------- | ---------------------------------------------------------------------------- |
| `see`          | siehe, siehe auch                                           | —                                                                            |
| `satisfies`    | erfüllt                                                     | wird erfüllt durch, wird erfüllt von, ist erfüllt durch, erfüllt durch       |
| `verifies`     | verifiziert, prüft                                          | wird verifiziert durch, verifiziert durch, wird geprüft durch, geprüft durch |
| `implements`   | implementiert                                               | wird implementiert durch, implementiert durch                                |
| `depends-on`   | hängt ab von                                                | wird benötigt von, wird benötigt durch, benötigt von                         |
| `supersedes`   | ersetzt                                                     | wird ersetzt durch, ersetzt durch                                            |
| `derives-from` | leitet sich ab von, ist abgeleitet von, wird abgeleitet aus | ist Grundlage für, dient als Grundlage für                                   |
| `validates`    | validiert                                                   | wird validiert durch, validiert durch                                        |
| `mitigates`    | mindert, reduziert                                          | wird gemindert durch, wird reduziert durch                                   |
| `evaluates`    | bewertet, evaluiert                                         | wird bewertet durch, wird evaluiert durch                                    |
| `evidences`    | belegt                                                      | wird belegt durch, ist belegt durch                                          |
| `results-from` | resultiert aus, ergibt sich aus                             | führt zu                                                                     |
| `justifies`    | begründet, rechtfertigt                                     | wird begründet durch, wird gerechtfertigt durch                              |
| `affects`      | betrifft, beeinflusst                                       | ist betroffen von, wird beeinflusst durch                                    |
| `addresses`    | adressiert                                                  | wird adressiert durch                                                        |
| `fixes`        | behebt                                                      | wird behoben durch, behoben durch                                            |
| `solves`       | löst                                                        | wird gelöst durch, gelöst durch                                              |
| `resolves`     | klärt                                                       | wird geklärt durch, geklärt durch                                            |

Additive conjunctions: `und`.

### French (fr)

| Canonical type | Forward phrases       | Inverse phrases                         |
| -------------- | --------------------- | --------------------------------------- |
| `see`          | voir, voir aussi      | —                                       |
| `satisfies`    | satisfait             | est satisfait par, est satisfaite par   |
| `verifies`     | vérifie               | est vérifié par, est vérifiée par       |
| `implements`   | implémente            | est implémenté par, est implémentée par |
| `depends-on`   | dépend de             | est requis par, est requise par         |
| `supersedes`   | remplace              | est remplacé par, est remplacée par     |
| `derives-from` | découle de, dérive de | sert de base à                          |
| `validates`    | valide                | est validé par, est validée par         |
| `mitigates`    | atténue               | est atténué par, est atténuée par       |
| `evaluates`    | évalue                | est évalué par, est évaluée par         |
| `evidences`    | atteste               | est attesté par, est attestée par       |
| `results-from` | résulte de            | donne lieu à                            |
| `justifies`    | justifie              | est justifié par, est justifiée par     |
| `affects`      | affecte               | est affecté par, est affectée par       |
| `addresses`    | traite                | est traité par, est traitée par         |
| `fixes`        | corrige               | est corrigé par, est corrigée par       |
| `solves`       | résout                | est résolu par, est résolue par         |
| `resolves`     | règle                 | est réglé par, est réglée par           |

Additive conjunctions: `et`.

### Spanish (es)

| Canonical type | Forward phrases                        | Inverse phrases                                                              |
| -------------- | -------------------------------------- | ---------------------------------------------------------------------------- |
| `see`          | véase, véase también, ver, ver también | —                                                                            |
| `satisfies`    | satisface                              | es satisfecho por, es satisfecha por                                         |
| `verifies`     | verifica                               | es verificado por, es verificada por                                         |
| `implements`   | implementa                             | es implementado por, es implementada por                                     |
| `depends-on`   | depende de                             | es requerido por, es requerida por                                           |
| `supersedes`   | reemplaza, sustituye                   | es reemplazado por, es reemplazada por, es sustituido por, es sustituida por |
| `derives-from` | se deriva de                           | sirve de base para                                                           |
| `validates`    | valida                                 | es validado por, es validada por                                             |
| `mitigates`    | mitiga                                 | es mitigado por, es mitigada por                                             |
| `evaluates`    | evalúa                                 | es evaluado por, es evaluada por                                             |
| `evidences`    | aporta evidencia de                    | está respaldado por, está respaldada por                                     |
| `results-from` | resulta de                             | da lugar a                                                                   |
| `justifies`    | justifica                              | es justificado por, es justificada por                                       |
| `affects`      | afecta                                 | es afectado por, es afectada por                                             |
| `addresses`    | aborda                                 | es abordado por, es abordada por                                             |
| `fixes`        | corrige                                | es corregido por, es corregida por                                           |
| `solves`       | soluciona                              | es solucionado por, es solucionada por                                       |
| `resolves`     | resuelve                               | es resuelto por, es resuelta por                                             |

Additive conjunctions: `y`.

### Italian (it)

| Canonical type | Forward phrases          | Inverse phrases                      |
| -------------- | ------------------------ | ------------------------------------ |
| `see`          | vedi, vedi anche         | —                                    |
| `satisfies`    | soddisfa                 | è soddisfatto da, è soddisfatta da   |
| `verifies`     | verifica                 | è verificato da, è verificata da     |
| `implements`   | implementa               | è implementato da, è implementata da |
| `depends-on`   | dipende da               | è richiesto da, è richiesta da       |
| `supersedes`   | sostituisce              | è sostituito da, è sostituita da     |
| `derives-from` | deriva da                | è alla base di                       |
| `validates`    | valida                   | è validato da, è validata da         |
| `mitigates`    | mitiga                   | è mitigato da, è mitigata da         |
| `evaluates`    | valuta                   | è valutato da, è valutata da         |
| `evidences`    | attesta                  | è attestato da, è attestata da       |
| `results-from` | risulta da               | dà luogo a                           |
| `justifies`    | giustifica               | è giustificato da, è giustificata da |
| `affects`      | influisce su             | è influenzato da, è influenzata da   |
| `addresses`    | affronta                 | è affrontato da, è affrontata da     |
| `fixes`        | corregge                 | è corretto da, è corretta da         |
| `solves`       | fornisce una soluzione a | trova soluzione in                   |
| `resolves`     | risolve                  | è risolto da, è risolta da           |

Additive conjunctions: `e`, `ed`.

For example, the following declarations can be used in a project with the corresponding item definitions:

~~~markdown
CHG-001 fixes BUG-001.
PRB-001 is solved by ADR-001.
ISS-001 wird geklärt durch ADR-002.
~~~

The canonical edges point from the change to the defect, from the first decision to the problem, and from the second decision to the issue.

## Identifier allocation examples

Start with a saved, disposable project. The explicit `allocate` command discovers occupied numerical slots across all eligible files and the selected effective inventory, including recognized unresolved references. It uses the highest occupied slot plus one, not the lowest unused slot. Every pending request is ordered by physical project-relative path and byte position. The chosen suffix uses the greatest existing completed width, requested width and required digit count. Delimiter and case are preserved.

| Existing definitions / reserved slots | Pending request(s)     | Result(s)                      |
| ------------------------------------- | ---------------------- | ------------------------------ |
| `REQ-001`, `REQ-003`, `REQ-007`       | `^REQ-000`             | `^REQ-008` (gaps not reused)   |
| `REQ-009`                             | `^REQ:0000`            | `^REQ:0010`                    |
| `REQ-009`, `REQ-012` unresolved       | `^REQ-0`               | `^REQ-013`                     |
| `REQ-001`, `TC-003`                   | `^REQ-000`, `^TC-000`  | `^REQ-002`, `^TC-004`          |
| external `REQ-100`                    | `^REQ-000`             | `^REQ-101`                     |
| `REQ-001`, `REQ_001`                  | Any allocation request | Reject duplicate numeric slot  |
| `REQ-999999999999999999`              | `^REQ-000`             | Exhaustion: reject whole batch |

For example, `a.md` and `b.md` contain two independent pending requirements after a completed requirement:

~~~markdown
# A

^REQ-007 Existing requirement.

^REQ-000 New first requirement.
~~~

~~~markdown
# B

^REQ:0000 New second requirement.
~~~

With these files included in one Sphinx corpus, dry-run shows assignments to `REQ-008` and `REQ:0009` in that order. Run without `--dry-run` to replace only these tokens. A second run reports no pending numbers. There is no central ID reservation service: separate branches can allocate competing numbers. Resolve conflicts with the authors before merging; completed IDs never change automatically. Retain retired definitions in a clearly labeled retirement chapter if their number must remain reserved. Save files and re-run after stale-snapshot diagnostics. In a partial I/O failure, inspect reported completed paths and source changes; per-file atomic replacement is not a guarantee of transactionality across multiple files.

## Generated views

All Tracey directives use the `tracey-` prefix. All current views are derived from the effective semantic model. They do not create evidence or modify sources. Output is available in supported builders; generated links are navigable where the builder supports internal and external destinations. Arguments are local to each invocation.

### Item index

~~~markdown
```{tracey-index}
:id: REQ-055, REQ-056
:columns: id,scope,incoming
:type: verifies
```
~~~

The following live invocation uses two actual requirements in this binder; it shows their incoming verification relationships, not test results.

~~~{tracey-index}
:id: REQ-055, REQ-056
:columns: id,scope,incoming
:type: verifies
~~~

`:columns:` defaults to `id,title,document`. Accepted values are `id`, `title`, `document`, `family`, `scope`, `incoming`, `outgoing`, `provenance`. The `provenance` column exposes graphical occurrence locations; for precise native textual ranges inspect the diagnostic export. `:type:` restricts incoming/outgoing relationship display, not which items appear.

### Item list

~~~markdown
```{tracey-list}
:id: TST-43, TST-44
```
~~~

~~~{tracey-list}
:id: TST-43, TST-44
~~~

This compact list links to the selected test scenarios and displays their titles. It shares item-selection options with the index but does not accept `:columns:` or `:type:`.

### Traceability matrix

~~~markdown
```{tracey-matrix}
:rows: REQ
:columns: GUIDE
:id: REQ-055, REQ-056
:direction: incoming
```
~~~

~~~{tracey-matrix}
:rows: REQ
:columns: GUIDE
:id: REQ-055, REQ-056
:direction: incoming
~~~

In this live view the rows are two provenance requirements and the column is the guide's physical provenance example. An incoming mark denotes a direct relationship from the column item to a row item (generic by default if present alongside other types). A mark and totals count intersections, not occurrences or test outcomes. Both `:rows:` and `:columns:` are required and accept comma-separated family names. Matrix filters act on rows; column selection uses column families and external visibility. `:direction:` defaults to `outgoing`; `:type:` restricts the included canonical keys (when absent, all types are considered).

### Next-ID view

~~~markdown
```{tracey-next-id}
:family: GUIDE
```
~~~

~~~{tracey-next-id}
:family: GUIDE
~~~

Shows the next available ID, last completed ID and item count for each selected numbered family. If the family is exhausted, it displays Exhausted. The optional `:family:` filter limits the families; when omitted, all discovered numbered families with completed members are shown. It is not an allocation operation.

### Selection options

These options apply to the index and list; the matrix has the same row filters except `:family:` and uses the separately required row families.

| Option             | Meaning                                                        |
| ------------------ | -------------------------------------------------------------- |
| `:family:`         | Comma-separated inferred family names.                         |
| `:id:`             | Comma-separated case-sensitive identifier/glob patterns.       |
| `:document:`       | Sphinx document names or glob patterns, without extensions.    |
| `:scope:`          | Comma-separated scope kinds (see scope catalog).               |
| `:within:`         | Descendants of exact identified scope, excluding scope itself. |
| `:exclude-within:` | Exclude descendants of exact scope, not the scope itself.      |
| `:sort:`           | `id` (natural ID order, default) or `document` (source order). |
| `:external:`       | Presence flag to include external inventory items.             |

Filters combine conjunctively; a comma-separated filter permits any of its listed values. Empty selections render a message rather than inventing items. A matrix always represents direct links, not implicit containment, reachability or transitive satisfaction.

### Multi-hop analysis and coverage report

The independent CLI accepts a local TIF export; it never rebuilds or retrieves an inventory. Run `sphinx-tracey --help` or the individual subcommand help for all arguments.

| Command                 | Purpose                                           |
| ----------------------- | ------------------------------------------------- |
| `validate MODEL`        | Validate wire structure and model validity.       |
| `query MODEL`           | Inspect direct or indirect paths and coverage.    |
| `check MODEL`           | Evaluate the required `--min-coverage` threshold. |

All three commands accept `--format text` (default) or `--format json`. Validation also accepts `--source-root ROOT` for explicit local source-byte verification. Query and check accept the following options; the corresponding `tracey-report` directive uses colon-delimited option names, with multiple values separated by commas rather than repeated flags.

| CLI option                             | Meaning                                                       |
| -------------------------------------- | ------------------------------------------------------------- |
| `--source`, `--target`                 | Select source and target by inferred family.                  |
| `--source-id`, `--target-id`           | Select exact, case-sensitive completed identifiers.           |
| `--source-project`, `--target-project` | Select endpoint projects by exact project identity.           |
| `--project`                            | Restrict all vertices, including intermediate path vertices.  |
| `--relationship`                       | Select canonical relationship keys.                           |
| `--direction`                          | `forward` (default), `backward` or `both`.                    |
| `--max-depth`                          | Maximum hops (default 1; 0 means unbounded).                  |
| `--min-coverage`                       | Exact threshold from 0 to 100 (check only).                   |

Repeated options are alternatives within one filter; different filters intersect. Omitted filters impose no restriction. Quality gates compare exact ratios before rounding; 0 denotes pass, 1 an evaluated failure and 2 invalid or indeterminate input. Query returns known observations even for incomplete valid input, labeled unknown; it does not certify coverage. Invalid arguments are reported on stderr. Empty source or target sets cannot pass a gate.

~~~markdown
```{tracey-report}
:source: REQ
:target: TST
:relationship: verifies
:direction: backward
:max-depth: 2
:uncovered:
```
~~~

The optional `:uncovered:` flag hides successful paths but retains coverage totals and uncovered sources. The optional `:min-coverage:` emits a native warning on failure or indeterminate evidence. Generated links do not add authored occurrences. See the live report in the [test specification](04-software-test-specification.md).

### Interactive HTML explorer

`tracey-explorer` takes no body or mandatory arguments. Its optional `:view:` selects `table` (default), `cards`, `tree`, `relationships`, `matrix`, `findings` or `paths`. Optional comma-separated `:family:`, `:project:` and `:relationship:` set the initial filter values. All instances are independently interactive and retain one shared inert snapshot per containing HTML page. The matrix shows direct edges and clips the visible grid to 40 rows/columns with an explicit notice; coverage totals use the full selection. The adjacent path view supports the shared depth/direction semantics, and findings distinguish observed orphans, uncovered sources, pending allocation, unresolved/ambiguous occurrences and diagnostics. The explorer does not expose optional authored scope text or evaluate CI pass/fail.

The directive is rendered only by Sphinx HTML, DirHTML and SingleHTML builders. Other builders omit it completely. The [live explorer](10-traceability-explorer.md) demonstrates the default presentation. Use the available native links to navigate to source documentation; missing destinations are not invented.

## Diagnostics and troubleshooting

Tracey uses stable diagnostic codes, normally displayed by Sphinx as `[tracey.code]`. Use the source location and related locations, correct source rather than suppressing findings, and rebuild. Strict builds (`-W`) fail on warnings too. Errors indicate invalid or unsafe semantics; the diagnostic export may still contain the unaffected portions. A valid local model is not a guarantee of complete external evidence.

| Code                        | Default severity | What to check                                                                 |
| --------------------------- | ---------------- | ----------------------------------------------------------------------------- |
| `malformed_definition`      | Warning          | Grammar, separators, initial letter and suffix width.                         |
| `misplaced_anchor`          | Warning          | Put marker at an eligible logical boundary.                                   |
| `stray_identifier`          | Warning          | Detached markers attach only to supported preceding structured blocks.        |
| `multiple_definitions`      | Error            | Keep one definition per native scope.                                         |
| `ambiguous_scope`           | Error            | Separate competing or overlapping structural scopes.                          |
| `duplicate_id`              | Error            | Define the exact ID once in the effective inventory.                          |
| `duplicate_number`          | Error            | Avoid reusing a numerical slot with a different spelling.                     |
| `anchor_collision`          | Error            | Check competing native Sphinx destinations.                                   |
| `undefined_reference`       | Warning          | Check exact spelling, case, selected branch and inventory.                    |
| `potential_typo`            | Warning          | Confirm the intended ID; suggestions never resolve automatically.             |
| `similar_definition`        | Warning          | Check whether closely similar IDs are deliberate.                             |
| `similar_family`            | Warning          | Check whether closely similar families are deliberate.                        |
| `pending_allocation`        | Warning          | Save and run explicit allocation; pending IDs are not targets.                |
| `allocation_exhausted`      | Error            | The 18-digit slot limit was reached; whole batch rejected.                    |
| `allocation_conflict`       | Error            | Fix contradictory/stale observations or competing writes; try again.          |
| `allocation_write_failed`   | Error            | Check permissions and reported completed paths; inspect diff.                 |
| `relationship_conflict`     | Error            | Check header, written predicate and allowed endpoint family pair.             |
| `missing_subject`           | Error            | Identify enclosing scope or write an explicit subject.                        |
| `ambiguous_predicate`       | Error            | Write active/passive predicate or a unique family orientation.                |
| `invalid_relationship_cell` | Error            | Use a full declaration, additive bare target list or empty cell.              |
| `unsupported_context`       | Error            | Choose a supported native context; check bounded source profiles.             |
| `repeated_definition`       | Error            | Do not instantiate the same identified include more than once.                |
| `inventory_unavailable`     | Warning          | Check Git reachability, cache and selected default branch.                    |
| `inventory_stale`           | Warning          | Restore access before making completeness claims.                             |
| `inventory_authentication`  | Warning          | Check credentials and Git read/write permissions.                             |
| `translation_identifier`    | Warning          | Correct missing, changed or introduced identifiers in the translated message. |
| `missing_destination`       | Warning          | Publish valid HTML with the correct HTTP(S) `html_baseurl`.                   |
| `inventory_conflict`        | Error            | Resolve project identity or effective-snapshot conflicts.                     |
| `invalid_configuration`     | Error            | Check type, values, vocabulary and configuration format.                      |
| `report_coverage`           | Warning          | Correct the criterion or supply complete evidence for the selected paths.     |
| `constraint_violation`      | Warning          | Check unique direct links against the configured min/max and type.            |

Constraint severity can be configured as `error`. Allocation can report errors directly on the command line; correct the source and retry rather than bypassing safety checks. If an external ID resolves but cannot link, inspect its published destination. A generic edge instead of the expected typed edge usually means a declaration is not a complete supported sentence/cell (or it is in a protected context). A caret not disappearing can indicate a literal/escaped context, an invalid placement or a parser configuration conflict. Do not edit generated output as a remedy.

## Machine-readable outputs

The `tracey` Sphinx builder writes `tracey.json` in its output directory. In the current schema, inspect the `items`, `pending`, `occurrences`, `relationships`, `diagnostics` and source-provenance information. A definition marker range is distinct from the ordered scope fragments and occurrence source range. Native graph labels and generated data use their own locator/provenance information; partial or unavailable locations are explicit. The legacy Git inventory remains readable with missing provenance and edge evidence. New publication uses reference-only TIF, including the locally authored item identities, source revision, destinations and direct edge evidence, without body text, titles or imported facts.

The `tracey` builder writes the canonical versioned interchange file `index.tracey.json`, alongside its separate diagnostic export. Ordinary HTML, dirhtml and LaTeX builds also write that canonical index. Its independent reader is available as `sphinx_tracey.tif.load(path)` (a pathlib path), which validates the schema and semantic invariants without fetching anything. Use `verify_source_bytes(model, root)` to check a local checkout against witnessed byte identities. The default export is reference-only and complete for the effective local project; enabling content or selecting documents is explicit. Document selection produces an incomplete model with required endpoint descriptors, not proof of complete coverage. Inventory publication uses TIF; the legacy reader remains for migration. The standalone CLI accepts this versioned export. See the [TIF specification](11-tracey-interchange-format.md) and the [user guide](01-user-guide.md) for exact commands and limitations.
