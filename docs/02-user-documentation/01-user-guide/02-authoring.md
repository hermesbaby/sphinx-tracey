# Authoring traceable documents

## Definitions and references

~~~markdown
## Authentication ^REQ-001

The system shall authenticate the operator.

## ^TC-001 Authentication test

Verifies REQ-001.
~~~

Case matters. `REQ-001` is different from `req-001`. A misspelling produces an actionable warning when detected, never an automatically corrected reference. Identity is independent of files and headings.

### Structural scopes

An identifier labels the entire native structural element, not just the line containing the marker. In nested elements, the nearest identified item owns the eligible references.

~~~{figure} ../../_figures/guide-scope.drawio.svg
:alt: A section contains two independently identified paragraphs, each owning its own reference; structural containment creates no semantic edge.

Nested scopes and exclusive reference ownership.
~~~

~~~markdown
^REQ-001 The system shall authenticate
the operator before measurement.

The system shall log failed attempts. ^REQ-002
~~~

Both examples identify whole paragraphs. Blank lines separate paragraphs. Two source lines without a blank line are not two items. Use separate paragraphs or list items.

~~~markdown
## Authentication ^REQ-001

Description of the requirement.

### Rationale

Prevent unauthorized access.

## Next topic
~~~

`REQ-001` encompasses the section including subordinate sections, figures and tables; the next equal or higher heading ends it. Nesting does not create engineering traces. If a nested item is independently identified, its references belong to that most-specific item.

~~~markdown
- ^SC-001 Camera subsystem
  - ^SC-002 Camera controller
  - ^SC-003 Image acquisition
~~~

An identified list item includes its child blocks and items. Whole-list, quotation, table, display-math, code and other supported structured blocks may have a detached trailing anchor; a detached anchor never attaches forward.

~~~markdown
| ID       | Requirement |
|----------|-------------|
| ^REQ-001 | Authentication |
| ^REQ-002 | Authorization  |
~~~

~~~markdown
| Requirement | ID       |
|-------------|----------|
| Authentication | ^REQ-001 |
~~~

Row anchors belong at the outer boundary of the first or last cell; a middle column, table header or second anchor for the same row is invalid. No special heading such as ID is required.

~~~markdown
| Parameter | Value |
|-----------|-------|
| Cameras   | 32    |

^HW-001
~~~

This identifies the whole table, independently of any row items. For a figure, listing or admonition, the caption/title may identify the whole structured element. Native MyST containers may explicitly delimit multi-block content. The full scope table is normative in the requirements.

### Definition lists

Enable MyST's `deflist` extension in `conf.py` (`myst_enable_extensions = ["deflist"]`). For item collections that have only an identifier and a definition, use a definition list:

~~~markdown
^REQ-001
: The system shall authenticate the operator.

^REQ-002
: The system shall log failed attempts.
~~~

Each defining term identifies its entire definition-list entry. References in the definition belong to that entry unless a more specific identified scope intervenes. Keep tables when additional structured columns are useful, for example to express verification relationships.

### Directive and imported table authoring

MyST list-table and table directives use the same row/caption rules as pipe tables. For example:

~~~markdown
:::{list-table} Verification
:header-rows: 1

* - ID
  - Test
  - Verifies
* - ^TC-001
  - Authentication

    Measure the response.
  - REQ-001
:::
~~~

Inline and incorporated local external CSV tables have the same item semantics, including safe allocation in the actual CSV cells. No Excel/XLSX or other spreadsheet contents participate in Tracey. Within eval-rst, authored reStructuredText uses the same Tracey syntax and structural rules; native protected constructs remain protected.

Supported standard containers, glossary entries and Sphinx Design containers can themselves be identified. For instance, a card title can identify the whole card; a glossary term identifies the entire entry including alternative terms and its definition. Internal independently identified paragraphs or nested containers own their own references. Backtick and enabled colon fences behave equivalently. Unknown directive wrappers do not become item scopes automatically, although compatible parsed content remains eligible. See the normative compatibility matrix.

(figures-and-diagrams-references-only)=

### Figures and diagrams: references only

Tracey scans supported graphical resources actually incorporated into the documentation, including embedded or external PlantUML and Mermaid, SVG, Draw.io and editable Draw.io SVG files. For example, the following source has bare references to two already defined components and an interface:

~~~markdown
```{uml}
@startuml
component "Control PC SYSC-001" as ControlPC
component "Camera Controller SYSC-002" as CameraController
ControlPC --> CameraController : IF-001
@enduml
```
~~~

The graphical source is strictly read-only and reference-only. Tracey neither defines items nor allocates IDs inside diagram labels, never changes graphical sources, and does not infer a typed link from a drawn arrow or a label. Ordinary code/listings and unrelated unused files remain protected or excluded.

The authored document figure caption can still identify the figure:

~~~markdown
```{figure} _figures/architecture.drawio.svg

^FIG-001 System architecture
```
~~~

Bare references in the graphic belong to FIG-001 in this example. If the caption has no definition, the nearest identified enclosing scope owns them (or they remain unowned). Reusing the same graphic preserves each inclusion location and corresponding owner without duplicating physical occurrences. Tracey reads textual content, not text converted to vector outlines, and prefers embedded editable Draw.io data over its rendered duplicate text. Traceability views and the exported model expose these references without requiring clickable links inside the image. Figure source files are never written back.

The supported textual diagram subset covers PlantUML declarations with explicit quoted or bracket labels, plain declarations, arrow captions, inline/multiline notes and title/legend/header/footer/caption text. Simple local PlantUML includes are supported; preprocessing such as conditional or macro expansion is not. Mermaid supports flowchart/graph node shapes, edge and subgraph captions, and sequence participants, message captions, notes and labeled control blocks. Quoted labels may contain escaped quotes or span physical lines. Use explicit labels for flowchart nodes (internal node IDs alone are not references).

Unsupported recognized variants, such as Mermaid Gantt or expanded node syntax and PlantUML preprocessing, produce an unsupported-context diagnostic instead of implying a complete traceability model. SVG visibility is limited to authored inline visibility attributes/styles and supported HTML text; Draw.io logical hidden cells/layers are excluded. The reader does not run a diagram renderer, evaluate stylesheet or script behavior, or recover text from outlines. For diagram text the exported provenance gives a physical label-start line/column plus a position within the extracted label; exact original source ranges are a separate future contract.

### Invalid placements

~~~markdown
Content ^REQ-001 more content.

The system shall authenticate.

^REQ-002

Another paragraph.
~~~

The embedded anchor and detached paragraph anchor are invalid. A caret inside a linking expression, code, math, comment, literal context or graphical source does not define an item. A diagram caret token is not reinterpreted as a bare reference. A single physical newline inside a paragraph does not create another scope. For Setext headings, put the identifier at the end or beginning of the heading text; unsupported or ambiguous marker placement warns.

### Footnotes

A MyST footnote also uses a caret, but inside square brackets. Tracey leaves footnotes unchanged, even if the label has the form of an identifier. In the following example, `^REQ-001` defines an item, whereas `[^REQ-001]` is a footnote with an independent link destination:

~~~markdown
^REQ-001 The system shall authenticate users[^REQ-001].

The system shall log failed attempts[^1]. ^REQ-002

[^REQ-001]: This is a footnote, not an item.
[^1]: See the security concept.
~~~

Do not put the identifier of a definition in square brackets: the result is a footnote and no item exists. The square brackets around a rendered identifier are only its default output format. Put a space between a footnote reference and a following definition. Without the space, as in `attempts[^1]^REQ-002`, Tracey warns and defines nothing. To avoid confusion for readers, prefer footnote labels that do not resemble identifiers.

## Identifier families and allocation

Allowed identifier characters are ASCII letters/digits with internal hyphen, underscore, dot or colon separators. Slash, whitespace, empty segments and terminating separators are not allowed. The final contiguous decimal digits form a number; absence of such a suffix gives a non-numbered singleton identity.

Numbered family selection ignores the kind of delimiter, including the separator immediately before the numeric suffix. Case and internal segment boundaries remain significant (see termination and family rules in the requirements). `REQ-001` and `REQ_002` share the same number space. An identifier without numbers, such as `AUTHENTICATION`, is a valid singleton. Exact references still require the authored spelling. The agreed Release 1 grammar requires an ASCII letter at the start; for example, `REQ-2D-001` is valid but `2D-REQ-001` and `123` are not. A numerical suffix may contain up to 18 digits, including leading zeros.

~~~markdown
^REQ-000 New requirement.

^REQ:0000 New requirement with a wider preferred number.
~~~

An all-zero numerical suffix requests allocation; `REQ-010` and `REQ-100` are completed IDs. A bare `^REQ` defines the singleton `REQ`; `^REQ-` is malformed. Allocate via the explicit authoring command or the live-save pre-build workflow. Ordinary preview and release builds never edit authored sources. In live mode the allocator changes only the pending anchor token in an eligible definition-bearing source (including safe CSV and embedded reStructuredText); any embedded/external graphical content is read-only. It chooses the highest occupied number plus one, respecting occupied slots, existing width, request width, and delimiter choice. One allocation command handles independent pending requests in multiple eligible blocks, files and numbered families, even when pending tokens have identical spelling. Two defining anchors in one structural element are invalid. The allocator reserves recognized unresolved slots, preserves padding and delimiters, and a no-op rerun does not change sources. Completed IDs never change automatically. If this would require a 19-digit suffix, allocation must emit an error and leave the entire batch untouched. The allocator reports `tracey.allocation_exhausted` before writing any files, even when other families in the batch still have available numbers. Retire a definition by keeping it in an ordinary retirement chapter if its number must stay reserved. Dry-run validates the same source snapshots and edits as allocation without writing anything. If a reference-only input changes during planning, the command rejects the stale plan; run it again after saving. Numbering follows physical paths and byte offsets, including when a source is accessed through an in-project symlink. The read-only next-ID view shows Exhausted when no valid next number remains, rather than suggesting an invalid identifier.

Use the same delimiters within a family. `REQ-001` and `REQ_002` belong together, but a reference, a text search or the pattern `:id: REQ-*` finds only the exact spelling. Tracey therefore warns with `tracey.mixed_delimiters` and names the prevailing spelling. Correct a request such as `^REQ_000` before the allocation; afterwards its identifier is permanent. If a project already has completed identifiers with mixed delimiters, do not rename them. Switch the warning off in `conf.py`:

~~~python
suppress_warnings = ["tracey.mixed_delimiters"]
~~~

## Internationalized documents

Author an identifier and its engineering relationship once in the authoritative Markdown source, then translate with Sphinx gettext (for example, HermesBaby's `hb i18n gettext` and `hb i18n update-po` commands). Keep the exact, case-sensitive identifiers and caret markers in the translated messages; text and marker placement may be localized.

Tracey collects the authored semantics before translation. A translated phrase does not establish a second relationship, and changing the output language does not require configuring additional relationship vocabulary. Tracey reports missing, changed and introduced identifier tokens as presentation-only `tracey.translation_identifier` diagnostics. It preserves the authored source language in the exported model; use native Sphinx output-language overrides or HermesBaby’s language option. Only configurations calculating their own output language need the optional `tracey_source_language` setting. Localized HTML publications for the same semantic inputs preserve the available languages; links prefer the requested language and then the original language. A newer effective semantic revision replaces old destinations. Gettext extraction never publishes. The applicable specifications are ADR-013 and REQ-051.

## Relationships

### Generic references, typed relationships and containment

Use an exact bare identifier anywhere in eligible authored text to refer to another item. A generic reference records a mention (canonical type `references` when the resolved occurrence has an owner). A typed relationship makes an explicit engineering claim, such as verification or mitigation. Structural containment merely records which item contains another; it creates neither a typed nor a generic edge by itself.

For example, the following are different claims:

~~~markdown
## Verification ^TC-001

The test setup is described in REQ-001.
Verifies REQ-002 and REQ-003.
See ADR-001.
~~~

The first mention is generic; the second line declares two `verifies` edges; the third declares a `see` edge. The referenced IDs must resolve for edges to be created. A declaration is not evidence that the specified test passed.

### Subjects and canonical direction

The nearest identified structural scope supplies the implicit subject. Alternatively, name an explicit subject, even when it differs from the surrounding item. The occurrence still belongs to the innermost structural scope.

These three forms assert the same canonical edge, from the test case to the requirement:

~~~markdown
## Verification ^TC-001

Verifies REQ-001.

TC-001 verifies REQ-001.

REQ-001 is verified by TC-001.
~~~

~~~{figure} ../../_figures/guide-direction.drawio.svg
:alt: Active and passive declarations produce the same canonical edge from test to requirement, preserving two authored declarations.

One canonical relationship, multiple authored declarations.
~~~

An inverse phrase reverses the written endpoints. Tracey stores only the canonical direction and retains each authored declaration as evidence, not three separate canonical edges. Predicate phrases are case-insensitive; identifiers are case-sensitive.

When a configured neutral phrase does not establish a direction, an allowed source/target family pair must determine exactly one orientation. Otherwise Tracey reports ambiguity. Family names are inferred from item definitions; neither test nor requirement semantics follow from the ID prefix alone.

### Built-in relationship vocabulary

All five authoring languages work together, independently of the output language. Use the canonical key in views, constraints and exports. The [complete vocabulary reference](../04-reference/03-vocabulary-and-allocation.md#built-in-relationship-vocabulary) contains all accepted forward and inverse phrases, their engineering meanings, and additive conjunctions. The built-in types impose no item family semantics.

### Optional colon

A colon may follow the predicate. Both lines declare the same type of relationship:

~~~markdown
Verifies REQ-001.
Verifies: REQ_002
~~~

This works for all built-in and configured phrases in every language, in lines, sentences and table cells. Put a space after the colon. `Verifies:REQ_002` is a single identifier candidate, because a colon can also be a delimiter within an identifier. A column header contains the phrase without a colon.

### Declaring multiple targets

A declaration can contain several full target identifiers. Use commas, ampersands, plus signs or a recognized additive conjunction; an Oxford comma is allowed.

~~~markdown
Verifies REQ-001, REQ-002, and REQ-003.
Verifies REQ-001 & REQ-002.
Verifies REQ-001 + REQ-002.
~~~

Every target yields a separate canonical edge when resolved. Do not express alternatives with “or” or omit repeated ID prefixes; Tracey does not infer a list of IDs from arbitrary prose.

### Typed relationships in prose

A complete controlled declaration is recognized as a sentence within ordinary prose. This works naturally with a definition list:

~~~markdown
^REQ-001 This is the summary
: This is the text. It may have some more sentences. Verified by TST-001.
~~~

The whole definition-list entry is the item; the term supplies the title and the definition contains the description and relationship. The passive declaration makes the test case the canonical source and the requirement the target of `verifies`. Enable MyST's `deflist` extension for this syntax.

This is equivalent to a complete declaration on its own source line, and a soft line break within a complete declaration can wrap its predicate or target list. Use clear sentence punctuation; clauses, quotations, interrogatives, alternatives and qualifiers are not positive claims. Tracey conservatively avoids splitting inside identifiers, decimal numbers, common abbreviations and quoted or parenthesized text. If boundaries are ambiguous, use a separate paragraph. A typed column still requires a complete cell declaration or bare target list. See the requirements for the exact rules.

### Relationships in tables

A complete declaration may appear in a cell. Alternatively, a recognized column header supplies the predicate to a cell of bare target identifiers, with the identified row supplying its subject.

~~~markdown
| ID      | Description | Verifies         |
| ------- | ----------- | ---------------- |
| ^TC-001 | Test A      | REQ-001, REQ-002 |
| ^TC-002 | Test B      | REQ-003          |
~~~

Use multiple predicate columns for different relationship types. Empty relationship cells add no edge; conflicting header/cell predicates and invalid nonempty typed cells are diagnosed. The direction is canonicalized exactly as for declarations in text.

#### Relationship-only tables

When the items are already defined elsewhere, REQ-053 allows a bare identifier in the first cell to supply the subject of recognized relationship columns:

~~~markdown
| ID     | Verifies         |
| ------ | ---------------- |
| TC-001 | REQ-001, REQ-002 |
| TC-002 | REQ-003          |
~~~

This declares three direct verification relationships without creating new item definitions. Multiple recognized predicate columns and inverse headers work the same way. The first cell must contain exactly one bare identifier; its heading need not be ID. The subject and targets must resolve to existing items. Ordinary non-relationship columns keep their normal reference semantics. No additional configuration is needed.

The first cell is an ordinary reference, not a new structural scope. A numbered subject that cannot be resolved is diagnosed; a single unnumbered word is a subject only if the registry recognizes it as an item, so ordinary labels retain their existing behavior.

This document uses the same syntax to refer to existing verification scenarios and requirements:

| Scenario | Verifies |
| :------- | :------- |
| TST-41   | REQ-053  |

### Adding languages and project terminology

English, German, French, Spanish and Italian declarations can be mixed in the same authored corpus, regardless of Sphinx output language. For example:

~~~markdown
TC-001 vérifie REQ-001.
REQ-001 wird geprüft durch TC-001.
TC-001 verifica REQ-001.
REQ-001 è verificata da TC-001.
~~~

All four declarations describe the same canonical edge, with separate authored evidence. The [complete built-in type and phrase reference](../04-reference/03-vocabulary-and-allocation.md#built-in-relationship-vocabulary) lists the accepted aliases. See has forward vocabulary only. Generic bare references and structural containment remain separate. Use the same keys in views, constraints and exports.

For other languages or organization-specific terms, extend the vocabulary with inline YAML in Sphinx configuration:

~~~python
tracey_vocabulary = {
    "inline": """
relationships:
  verifies:
    forward:
      nl: verifieert
    inverse:
      nl: wordt geverifieerd door
""",
}
tracey_conjunctions = ["en"]
~~~

This adds Dutch phrases and the additive conjunction without changing built-in aliases. To load reusable definitions from disk, set `tracey_vocabulary = {"files": ["vocabulary.yaml"]}` and place that YAML file beside the configuration. Files contain the same YAML structure as the inline string. The packaged vocabulary is enabled by default; set `"builtin": False` in the same dictionary to start with a custom vocabulary. See the [configuration reference](../04-reference/02-configuration-and-cli.md#configuration). Additional types and optional `families` pairs can also be configured. Conflicting assignments of the same phrase are rejected. Only explicitly listed forms are recognized; arbitrary inflection, disjunction, negation and free-form language inference are not supported. Adding a trace is not proof of verification success or conformity.
