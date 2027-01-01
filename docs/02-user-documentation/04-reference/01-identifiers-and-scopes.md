# Identifiers and structural scopes

(identifiers-and-references)=

## Identifiers and references

An identifier starts with an ASCII letter; it may contain ASCII letters and digits, with internal hyphen, underscore, dot or colon separators. No slash, whitespace, adjacent separators or trailing separator is allowed. The final decimal suffix (if present) contains at most 18 digits, including leading zeroes. A caret immediately precedes a definition at an eligible boundary; a bare exact, case-sensitive identifier denotes a reference. A zero-only suffix requests allocation, not a reference target.

| Example                        | Meaning                                     |
| :----------------------------- | :------------------------------------------ |
| `^REQ-001` or `^REQ_001`       | Different spellings; same numerical slot.   |
| `^REQ-002`, `^REQ.003`         | Same numbered family, distinct slots.       |
| `^REQ-2D-001`                  | Valid family with an internal digit.        |
| `^STK:Author`, `^STK:Engineer` | Same named family `STK:*`, without numbers. |
| `^STK:Tier1`                   | Numbered family `STK-Tier`, not `STK:*`.    |
| `^AUTHENTICATION`              | Singleton identifier.                       |
| `^REQ-000`                     | Request a new number.                       |
| `^123`, `^2D-REQ-001`, `^REQ-` | Invalid.                                    |
| `REQ-001`                      | An exact reference if defined.              |
| `REQ-001abc`                   | Never a partial reference to `REQ-001`.     |

The last segment of an identifier is a number or a name, and everything before it determines the family. The named family `STK:*` is separate from the numbered family `STK` of `STK-001`. A name that ends with a digit is a number: `STK:Tier1` belongs to `STK-Tier`. An identifier with neither a number nor a delimiter, such as `AUTHENTICATION`, is a singleton without a family.

See the [normative grammar](../../03-specification/02-software-requirements.md) in the requirements for all token-boundary cases.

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
| :------------------------------------------- | :-------------------------------------------------- | :--------------------- |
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

The document incorporates that file using a `figure` or `image` directive. In a Draw.io file place the ID in visible shape or connector label text; Tracey reads the embedded editable model preferentially in a `.drawio.svg`. Text converted to outlines, hidden layers/cells, geometry, scripts and metadata are not occurrences. A caret inside a label is neither a definition nor recovered as a bare reference. See the [diagram authoring guide](../01-user-guide/02-authoring.md#figures-and-diagrams-references-only) for the full bounded grammar and unsupported variants.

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
