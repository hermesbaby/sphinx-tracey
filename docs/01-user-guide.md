# User guide

**DR;TL:** Append or prepend a caret-prefixed identifier to an eligible structural element in MyST, embedded reStructuredText or CSV. Use its bare, case-sensitive identifier anywhere an authored reference is intended. No per-family configuration is necessary.

This guide describes current user-facing functionality unless explicitly marked partial or planned. Implementation is not final release acceptance. Examples are independent literal fixtures unless marked as live views. See the [user reference](12-user-reference.md) for comprehensive syntax, configuration, commands and diagnostics, and the [continuation](06-continuation.md) for acceptance evidence.

## Getting started

This tutorial takes an existing Python installation to a small, navigable documentation project. Tracey requires Python 3.12 or newer; the development baseline uses Sphinx 9.1 and MyST 5.2. The first production release is still pending. For evaluation of the current source, clone the repository and install it in a dedicated virtual environment.

~~~bash
git clone https://github.com/hermesbaby/sphinx-tracey.git
python -m venv .venv
# POSIX shells:
source .venv/bin/activate
# Windows PowerShell (instead of source): .venv\Scripts\Activate.ps1
python -m pip install ./sphinx-tracey
mkdir my-project
cd my-project
~~~

Create `conf.py`:

~~~python
project = "My first Tracey project"
extensions = ["sphinx_tracey"]
~~~

Create `index.md`:

~~~markdown
# My system

## Authentication ^DEMO-REQ-001

The system shall authenticate its users.

## Authentication test ^DEMO-TC-001

Verifies DEMO-REQ-001.

```{tracey-matrix}
:rows: DEMO-REQ
:columns: DEMO-TC
:type: verifies
:direction: incoming
```
~~~

Build the project:

~~~bash
sphinx-build -b html -W . _build/html
~~~

Open `_build/html/index.html` in a browser. The definition caret is replaced by the visible identifier (by default in square brackets). Follow the link in the test to the requirement. The matrix contains one marked intersection and a total of one. No Tracey-specific configuration was needed.

~~~{figure} _figures/guide-source-output.drawio.svg
:alt: Markdown source with a caret definition and bare reference, and corresponding rendered linked identifiers and matrix.

Illustrative source and rendered result. The exact typography depends on the Sphinx theme.
~~~

To inspect the underlying model, run `sphinx-build -b tracey -W . _build/tracey` and open `_build/tracey/index.tracey.json` (the canonical interchange index). It records the two items, the verification relationship, its authored evidence and any diagnostics. The matrix and hyperlinks are generated output, not additional evidence.

This tutorial uses implemented functionality. For reproducible development of Tracey itself, follow the locked setup in [CONTRIBUTING.md](https://github.com/hermesbaby/sphinx-tracey/blob/main/CONTRIBUTING.md). The [continuation](06-continuation.md) records acceptance evidence and outstanding release gates.

## Purpose and workflow

Tracey supports requirements, decisions, risks, test cases, work orders and arbitrary engineering items. It does not interpret prose as engineering evidence or certify regulatory compliance. Authors continue to use Markdown, Git, Sphinx and their usual editors. Foam and Obsidian share the trailing-anchor convention for some blocks; Tracey's leading anchors, section scope, table rows, wider grammar and bare references deliberately extend that convention. No full wikilink interoperability is promised.

Tracey enables MyST itself. If your project already explicitly enables MyST, keep it before Tracey:

~~~python
extensions = ["myst_parser", "sphinx_tracey"]
~~~

Most projects need no Tracey-specific configuration. To participate in distributed traceability, configure the Git inventory URL (configuration key `tracey_inventory`). Project identity is derived from standard Sphinx project metadata; no separately configured project or branch is required.

### Traceable from the start or later

Tracey uses the structure that a document already has. You decide when to make it traceable. Set identifiers while you write if you know your items, or write first and add them when the text has settled. The same approach makes existing Markdown documentation traceable step by step.

~~~{figure} _figures/auditor-from_the_start_or_later.drawio.svg
:alt: Three steps. Write the text, add identifiers behind the headings, then add a sentence that connects the test with the requirement.

Write, identify and connect. The existing text stays as it is. Identifiers are fictional.
~~~

Start with ordinary text:

~~~markdown
# Blocked infusion line

## Alarm on a blocked line

The pump shall raise an audible alarm within 10 seconds.

## Test with a clamped line

Clamp the line and measure the time until the alarm sounds.
~~~

Later, add an identifier to each relevant element and one sentence for the relationship:

~~~markdown
# Blocked infusion line

## Alarm on a blocked line ^ALM-001

The pump shall raise an audible alarm within 10 seconds.

## Test with a clamped line ^CHK-001

Verifies ALM-001.

Clamp the line and measure the time until the alarm sounds.
~~~

Text without identifiers is valid and produces no items, so a document can be partly traceable during the transition. A coverage check only considers items that already exist. It does not report a requirement that nobody has identified yet.

### Trust boundaries

Build only documentation projects and sources you trust. Sphinx executes Python configuration and extensions, and native markup may read local resources or generate active output. Tracey is not a sandbox for Sphinx, native renderers, data modules or TeX. Run builds of unreviewed sources in a disposable, isolated environment with no secrets, private mounts, production publication credentials or unrestricted network access. Review actual rendered outputs before publishing them. The standalone interchange validator consumes untrusted JSON as data without executing it or following embedded destinations; that guarantee does not make an arbitrary Sphinx build safe. Consult the current dependency security disposition in the [continuation](06-continuation.md).

For native DBM data templates, use a stable database snapshot. Python's SQLite DBM backend may use WAL journaling by default, where a nominally read-only open can create journal files and the main file alone is not a complete source witness. Prepare a checkpointed rollback-journal copy or a stable traditional DBM backend outside Tracey. The explicit native DBM directive rejects a SQLite WAL-mode or active-journal source rather than modifying or certifying it.

### AI-assisted authoring and independent checks

Use the same Git-controlled documentation for human and AI authors. Ask an AI assistant or agent to explain or propose relationships using the project's explicit vocabulary, then review the authored claims. Tracey does not infer a typed link from plausible natural language. A generic identifier link may resolve even when the intended typed predicate is absent.

For example, the following snippets are literal alternatives in a fictional project:

~~~markdown
Verifies DEMO-REQ-001.

Confirms the intent of DEMO-REQ-001.
~~~

The second sentence, if its phrase is not configured in the vocabulary, is not a verification claim. Configure a separate coverage criterion, and deliberately replace a recognized declaration with an unrecognized phrase to confirm that the gate fails. Do not treat a green build or an AI's assessment as proof of test execution, completeness or engineering approval.

~~~bash
sphinx-tracey check index.tracey.json --source DEMO-REQ --target DEMO-TC --relationship verifies --direction backward --min-coverage 100
~~~

Use the canonical index for this example and the actual family names in your own project. See the [tool assurance](00-engineering-tailoring.md#tool-assurance) guidance and [stakeholder requirements](02-a-stakeholder-requirements.md).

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

~~~{figure} _figures/guide-scope.drawio.svg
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

~~~{figure} _figures/guide-direction.drawio.svg
:alt: Active and passive declarations produce the same canonical edge from test to requirement, preserving two authored declarations.

One canonical relationship, multiple authored declarations.
~~~

An inverse phrase reverses the written endpoints. Tracey stores only the canonical direction and retains each authored declaration as evidence, not three separate canonical edges. Predicate phrases are case-insensitive; identifiers are case-sensitive.

When a configured neutral phrase does not establish a direction, an allowed source/target family pair must determine exactly one orientation. Otherwise Tracey reports ambiguity. Family names are inferred from item definitions; neither test nor requirement semantics follow from the ID prefix alone.

### Built-in relationship vocabulary

All five authoring languages work together, independently of the output language. Use the canonical key in views, constraints and exports. The [complete vocabulary reference](12-user-reference.md#built-in-relationship-vocabulary) contains all accepted forward and inverse phrases, their engineering meanings, and additive conjunctions. The built-in types impose no item family semantics.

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

All four declarations describe the same canonical edge, with separate authored evidence. The [complete built-in type and phrase reference](12-user-reference.md#built-in-relationship-vocabulary) lists the accepted aliases. See has forward vocabulary only. Generic bare references and structural containment remain separate. Use the same keys in views, constraints and exports.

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

This adds Dutch phrases and the additive conjunction without changing built-in aliases. To load reusable definitions from disk, set `tracey_vocabulary = {"files": ["vocabulary.yaml"]}` and place that YAML file beside the configuration. Files contain the same YAML structure as the inline string. The packaged vocabulary is enabled by default; set `"builtin": False` in the same dictionary to start with a custom vocabulary. See the [configuration reference](12-user-reference.md#configuration). Additional types and optional `families` pairs can also be configured. Conflicting assignments of the same phrase are rejected. Only explicitly listed forms are recognized; arbitrary inflection, disjunction, negation and free-form language inference are not supported. Adding a trace is not proof of verification success or conformity.

## Engineering workflows

A traceable design begins with the engineering claims you need to make, not with a centrally configured item metamodel. Start with a need, refine it into requirements, document realization and decisions, and describe how the requirements are verified. The following independent example uses ordinary heading and paragraph scopes; every identifier is defined exactly once.

~~~markdown
# Access control design

^NEED-001 Prevent unauthorized access.

^SYS-001 Authenticate the operator. Satisfies NEED-001.

^SW-001 Check the operator credential before use. Derives from SYS-001.

^DES-001 Credential check design. Satisfies SW-001.

^IMPL-001 Credential-check module. Implements DES-001.

^TEST-001 Check rejection of an invalid credential. Verifies SW-001.

^RISK-001 Unauthorized measurement.

^CTRL-001 Refuse unauthorized requests. Mitigates RISK-001.

^BUG-001 Rejected request was logged incorrectly.

^CHG-001 Correct logging on rejection. Fixes BUG-001.
~~~

The named items and controlled sentences express direct engineering claims. A test definition does not show that the test was run; a risk control declaration does not prove that the control is effective. Use separate evidence items or your existing test and risk records to substantiate those claims. These patterns support traceability in systems and software engineering and risk management; they do not certify compliance with a process assessment or regulatory standard.

Use incoming and outgoing views to inspect links before a change. If a changed requirement has no directly linked verification item, add or correct the authored relationship only if it reflects a real verification plan. Use a multi-hop report or CLI query to follow further direct relationships.

### A complete verification and review example

Install sphinx-tracey to run this independent two-file project. It demonstrates explicit claims, a custom neutral review heading, direct verification coverage and generated views. Family names and coverage constraints do not prove test execution or success. Create `conf.py`:

~~~python
extensions = ["sphinx_tracey"]
project = "Verification example"
myst_enable_extensions = ["deflist"]
tracey_vocabulary = {
    "inline": """
relationships:
  reviews:
    forward: reviews
    inverse: is reviewed by
    neutral: Review link
    families: {source: AUDIT, target: REQ}
  verifies:
    families: {source: TC, target: REQ}
""",
}
tracey_constraints = [
    {"family": "REQ", "direction": "incoming", "type": "verifies", "min": 1},
]
~~~

Create `index.md`:

~~~markdown
# Verification example

## Requirements ^DOC-001

^REQ-001 Start safely
: The rationale is documented in AUDIT-001.

^REQ-002 Stop safely
: The device shall stop when requested.

## Startup test ^TC-001

The test uses the standard startup sequence. Verifies REQ-001 and REQ-002.
REQ-001 is verified by TC-001.

## Additional tests

| ID      | Description | Verifies |
| ------- | ----------- | -------- |
| ^TC-002 | Stop test   | REQ-002  |

## Reviews

| ID         | Description | Review link |
| ---------- | ----------- | ----------- |
| ^AUDIT-001 | Risk review | REQ-001     |

~~~

Append the direct verification coverage views to `index.md`:

~~~markdown
## Direct verification coverage

```{tracey-index}
:family: REQ
:columns: id, title, incoming
:type: verifies
```

```{tracey-matrix}
:rows: REQ
:columns: TC
:type: verifies
:direction: incoming
```
~~~

Build the project and export its semantic model separately:

~~~bash
sphinx-build -b html -W . _build/html
sphinx-build -b tracey -W . _build/tracey
~~~

The index lists incoming verification relationships for each requirement. The matrix has requirements as rows and tests as columns: three marked cells, with one and two incoming verification relationships respectively. A repeated declaration of the same source/type/target adds evidence, not another edge or an additional coverage count. The neutral review heading has exactly one valid orientation because the configured pair is AUDIT to REQ. The generic rationale mention is independent of that review relationship. The document section contains the requirements but does not add semantic containment edges. Open `_build/tracey/index.tracey.json` to inspect `items`, `occurrences`, `relationships` and `diagnostics`.

The coverage rule is optional and project-specific. It counts unique direct relationships of the selected type for locally defined items in the configured numbered family. By default the direction is incoming, the type is `references`, the minimum is one, and severity is warning. Use `max` for an upper bound and `"severity": "error"` when specifying a stricter project policy in Python configuration. An absent `max` means no upper bound. Changing the content to remove all verification declarations targeting the second requirement makes the constraint fail; a generic mention of that requirement or an indirect path does not satisfy the rule. A strict build treats warnings as failures as well. This is a declared-link completeness check, not an execution or compliance certificate.

### Using generated relationship views

All Tracey directives use the `tracey-` prefix. The following directives work with direct relationships in the effective model. Their options belong to each invocation, not to a global view catalog.

| Directive        | Purpose                                                               |
| :--------------- | :-------------------------------------------------------------------- |
| `tracey-index`   | Table of selected items, with optional incoming/outgoing links.       |
| `tracey-list`    | Compact linked item list.                                             |
| `tracey-matrix`  | Direct edges between two sets of numbered item families.              |
| `tracey-next-id` | Next available number per numbered family (not an allocation action). |

For index and list views, filter by `:family:`, `:id:` (glob patterns), `:document:` (Sphinx document names or glob patterns without file extensions), `:scope:`, `:within:` or `:exclude-within:`. The latter two select descendants of an identified item, not the item itself. Use `:sort: id` (default natural identifier order) or `:sort: document` and `:external:` to include external inventory items. For an index, `:columns:` accepts `id`, `title`, `document`, `family`, `scope`, `outgoing`, `incoming` and `provenance`; the last column exposes graphical occurrence locations. The optional `:type:` filter selects relationship keys for incoming/outgoing links, not items.

For a matrix, specify `:rows:` and `:columns:` as comma-separated family names. Row filters (except `:family:`) follow the index/list options; column selection uses the column families and external-visibility flag. `:direction: outgoing` (default) counts row-to-column edges; incoming counts column-to-row edges. `:type:` limits matching edges. An intersection mark means at least one selected direct relationship exists, with totals counting marked cells. No matrix cell or generated link constitutes new authored evidence. The multi-hop reports and standalone CLI quality gates use the same direct-edge evidence. The HTML explorer offers interactive, read-only navigation over the same effective model.

For more examples with real project items, inspect the generated views in the [continuation](06-continuation.md) under Live binder navigation.

### Troubleshooting authored relationships

| Symptom or diagnostic                      | What to check                                                                                         |
| :----------------------------------------- | :---------------------------------------------------------------------------------------------------- |
| `undefined_reference`                      | Match the exact defined spelling, case and delimiters; check the selected inventory.                  |
| No typed relationship, only a generic edge | Write a complete supported predicate sentence or typed cell; avoid qualifiers and protected contexts. |
| `missing_subject`                          | Put an implicit declaration inside an identified scope or explicitly name its subject.                |
| `ambiguous_predicate`                      | Use a forward/inverse phrase or configure exactly one valid source/target family orientation.         |
| `relationship_conflict`                    | Check the typed header, written predicate direction and configured canonical family pair.             |
| `invalid_relationship_cell`                | Use a complete declaration, bare full target IDs joined additively, or an empty cell.                 |
| `constraint_violation`                     | Inspect incoming/outgoing links of the selected direct type; correct missing or excess declarations.  |
| External item resolves but cannot link     | Check published destinations and the selected project/branch snapshot; do not invent URLs.            |

An unsafe or rejected declaration may leave resolved generic occurrences but cannot create the claimed typed edge. Unknown unrelated text does not become an item or edge; a similar identifier is only a suggestion. The JSON diagnostics and authored occurrence evidence help identify the source, and strict Sphinx builds surface the corresponding native diagnostics. Do not suppress a relationship error to make a quality gate appear successful.

## Recommended authoring practices

- Use stable, meaningful identifiers. Define each item once and keep its identity when moving or renaming files or headings. Choose globally distinct identifiers when distributing projects.
- Prefer definition lists for short ID-and-description records, tables for records with multiple attributes, headings for substantial items, and list items for naturally hierarchical collections. Use the structure that reads naturally without Tracey.
- Write an explicit controlled relationship when making an engineering claim; use a bare reference for a contextual mention. Structural containment is not an engineering relationship.
- Keep evidence, test execution and conclusions distinct from declared links. A coverage constraint can check declared-link completeness but cannot certify engineering evidence.
- Keep the authored document as the source of truth. Generate matrices, indexes and reports; do not copy rendered output back as independent evidence.
- Save files before allocation, review the dry run and diff, and preserve retired identifiers when their slots must remain unavailable. Avoid autonomous allocation from independent branches without coordinating IDs before integration.
- In a docs-as-code workflow, run a strict HTML build and diagnostic export in CI. Use warnings to find gaps, not to justify suppressing them. Do not treat stale inventory or an incomplete model as project-wide coverage.
- Design diagrams for people first; add existing exact identifiers to visible labels to link the surrounding documentation. Do not place definition requests in diagrams or generated data.

The [user reference](12-user-reference.md) provides the complete examples for syntax, views, allocation and diagnostics.

See [ideas and impulses](15-ideas-and-impulses.md) for suggestions beyond authoring, such as recording approvals by engineers and stakeholders.

## Data-driven documentation

Tracey supports a bounded native [sphinxcontrib.datatemplates](https://pypi.org/project/sphinxcontrib.datatemplates/) integration. Eligible content rendered from templates and data may contain completed item definitions, bare references and typed relationships just like native document structures. Only the incorporated result is inspected, not unused data fields or template source. Data and templates are read-only to Tracey; use completed IDs in rendered definitions, because zero-suffix allocation cannot write back through a template. Tracey's own generated indexes and diagram reference-only rules remain unchanged. The supported versions and exact integration behavior are recorded by EXP-12 and the continuation ledger. If a Python data module changes while cached by a persistent Sphinx process, restart Sphinx. Tracey rejects stale semantic observations rather than reloading or independently executing the module. Separate normal Sphinx CLI builds observe changed local module files.

(distributed-traceability)=

## Distributed traceability

Use a dedicated Git repository as the shared inventory when requirements, design and test documentation live in separate projects. Each project retains authority over its own definitions. The inventory stores reference-only TIF snapshots with definitions and direct relationship evidence; legacy snapshots remain readable.

### Set up two projects

Use disposable repositories for this tutorial. Create an empty bare inventory with Git (or use a dedicated hosted Git repository):

~~~bash
git init --bare -b main inventory.git
~~~

Create two independent Sphinx source repositories, each with a configured `origin` and a known default branch (`git remote set-head origin main` if appropriate). Start both on the branch `main`. Use a unique standard Sphinx project name in each. Configure the absolute path to the same disposable inventory in each `conf.py` (replace the example path with your local path; use a Git URL for a hosted inventory):

~~~python
extensions = ["sphinx_tracey"]
project = "System"
tracey_inventory = "/absolute/path/to/inventory.git"
html_baseurl = "https://docs.example.org/system/"
~~~

In the System project's `index.md`:

~~~markdown
# System requirements

## Operator authentication ^SYS-001

Only authenticated operators may initiate measurements.
~~~

Commit the source and configuration, then run `sphinx-build -b html -W . _build/html`. The eligible HTML build publishes the System snapshot automatically. Set `html_baseurl` to the real deployed documentation URL before publishing a real project; the example domain is illustrative, and building does not deploy HTML.

In the Software project's `conf.py` use the same inventory URL, set `project = "Software"` and its own `html_baseurl`. In its `index.md`:

~~~markdown
# Software requirements

## Credential check ^SW-001

Satisfies SYS-001.

```{tracey-index}
:family: SYS, SW
:columns: id,title,outgoing
:external:
```
~~~

Commit the Software sources and build HTML in the same way. The System identifier resolves from the inventory and links to the System documentation's published destination. The Software snapshot includes its own local items. For a project that should only consume snapshots, use a list containing the inventory locator instead of the scalar. Tracey never attempts publication to a consumption-only inventory.

### Synchronization and publication

The `tracey_inventory` setting controls read inputs and publication authority. A string consumes and publishes to one repository. A list consumes without publishing, even if it contains just one locator. A mapping separates the publication destination from additional consumption-only repositories:

~~~python
tracey_inventory = {
    "publish": "https://git.example/product-inventory.git",
    "consume": [
        "https://git.example/handbook-inventory.git",
        "https://git.example/supplier-inventory.git",
    ],
}
~~~

The publication repository is also consumed. Never configure a downstream consumer as an input just to publish upstream documentation; reverse relationships are available in the context that consumes both sides. Omit the setting for local-only builds. Replace the obsolete `tracey_inventory_url` key, rather than specifying both. See the [configuration design](03-software-design.md#planned-inventory-federation-wp-20).

A configured inventory URL identifies a Git repository. The extension discovers the current project's branch and selects one snapshot per external project: matching branch if present, otherwise the external project's default branch. Missing items do not fall back within another snapshot. A committed, successfully validated source revision can publish its snapshot; uncommitted changes remain local. The effective inventory requires globally unambiguous exact IDs. Offline builds may use cache with a warning or proceed with local data. No force-push or implicit renumbering occurs.

The current publisher runs after successful `html` and `dirhtml` builds, with a known source branch and default branch of `origin`. It refuses publication for errors, pending definitions, relevant uncommitted sources or warnings in a strict build. The `tracey` builder and allocation command do not publish snapshots. Git read/write permissions and ordinary Git authentication apply; use a credential helper or SSH credentials, not secrets embedded in configuration.

The shared inventory publishes `.tracey/snapshots/<project>/<branch>/index.tracey.json` using the reference-only TIF contract. Other repository content is allowed and preserved; only the namespaced snapshot paths are discovered. Existing pre-release inventories under `projects/` must be explicitly relocated or republished; Tracey does not read or delete that old location. It requires a portable source repository URL and byte-identical committed sources (disable Git checkout text conversion or set appropriate attributes if necessary). Upgrade readers before migrating publishers: the new reader recognizes legacy `snapshot.json`, but a present TIF snapshot takes precedence even if invalid. Automatic publication excludes scoped text, titles, evidence phrases, diagnostics messages and imported facts. Give the inventory the same access classification as the shared metadata: project, branch, revision, identifiers, scope kinds and documentation URLs may be visible to inventory readers. Use a disposable inventory when experimenting.

Authoritative external relationships appear in incoming and outgoing views without duplicating an authored assertion. A stale historical target version or missing external endpoint makes the effective model incomplete; a legacy snapshot supplies identities and links but not distributed edge evidence. Offline use may warn about stale or missing snapshots; do not treat a partial model as proof of coverage. A duplicate exact ID across contributing projects is ambiguous. Use globally distinct families or identifiers, or resolve collisions with the responsible authors. The [reference](12-user-reference.md#configuration) describes settings and the [continuation](06-continuation.md) records remaining localization changes.

(selecting-an-inventory-storage-reference)=

### Selecting an inventory storage reference

The storage reference syntax (ADR-024) is implemented and independently verified in WP-20. Use a URL ending in `@inventory` to select an existing orphan branch in a documentation repository. Without a suffix, Tracey selects the default branch. An explicit `refs/heads/inventory` is equivalent to the bare branch suffix.

~~~python
tracey_inventory = {
    "publish": "https://github.com/hermesbaby/sphinx-tracey.git@inventory",
    "consume": [
        "git+https://github.com/hermesbaby/engineering-handbook.git@inventory",
    ],
}
~~~

For read-only analysis, select a tag with `@refs/tags/v1.0` or a full commit hash. Tags may move; use a full commit hash for an immutable baseline. Place such locators only in a consumption list, not in a scalar read/write value or publication field. Initialize an orphan storage branch explicitly before configuring it; a missing ref is unavailable, not a request to create it. Ordinary Git URL prefixes remain supported, as do the equivalent VCS-prefixed forms. The inventory stores source branch snapshots in its usual directories; other files in the selected storage branch are preserved.

## Export, diagnostics and feature status

### Tracey Interchange Format

The independent format uses the suffix `.tracey.json` and a bundled version-specific [JSON Schema](https://raw.githubusercontent.com/hermesbaby/sphinx-tracey/main/src/sphinx_tracey/schemas/tif-1.schema.json). Configured inventory inputs are recorded in version 2 local exports, with immutable inventory revisions and freshness status. Automatic inventories continue to publish version 1 without input metadata. Its format discriminator distinguishes it from the existing `tracey.json` export. It describes identity, direct relationships, evidence, scope fragments and exact source revision information. Coordinates are one-based Unicode-code-point line/column ranges with an exclusive end; byte coordinates count the original physical file bytes. A detached definition marker remains distinct from the item's scope. Generated, dirty, native-locator and unavailable sources are labeled rather than given fictitious positions. Reference-only export is the default; scoped text is included only by explicit request. An automatic Git inventory snapshot is an even stricter content-free projection. A filtered or incomplete model cannot establish complete project coverage.

### Published documentation index

Ordinary HTML, dirhtml and LaTeX/PDF builds write `index.tracey.json` in their respective output roots, whether or not a Git inventory is configured. Publish the entire HTML output directory to expose the index alongside the pages. A valid committed build provides the authoritative local reference-only inventory; a dirty, invalid or otherwise noneligible build provides a reference-only preview export instead. Preview exports are not inventory inputs. The PDF remains a separate file alongside the index.

Use a consumption list or mapping to read published indexes:

~~~python
tracey_inventory = [
    "../supplier/_build/html/index.tracey.json",
    "https://docs.example.org/handbook/",
    "https://example.org/shared.git@inventory",
]
~~~

A direct locator is read-only; use the explicit index filename or a directory ending in a slash. A Git locator can use the explicit VCS prefix or .git suffix to distinguish it from a documentation URL. Each direct input identifies the source revision in that index, without branch fallback. Configure Sphinx's `html_baseurl` for portable public links from filesystem inventories. HTTP(S) consumers resolve relative HTML routes against the index location. Direct inputs reject malformed or preview indexes, do not follow redirects, and use cached valid bytes only as stale evidence on access failure.

The `tracey` builder writes `index.tracey.json` alongside the separate diagnostic `tracey.json`. For example:

~~~bash
sphinx-build -b tracey docs _build/tracey
sphinx-build -b tracey -D tracey_tif_content=1 docs _build/content
sphinx-build -b tracey -D tracey_tif_documents=index docs _build/selection
~~~

The optional document selection uses comma-separated Sphinx document names. It includes the necessary endpoint descriptors without claiming completeness. Content inclusion is explicit; do not use it to publish private source material. The independent Python reader `sphinx_tracey.tif.load` validates the bundled schema and semantic invariants without fetching anything. `verify_source_bytes` optionally verifies a supplied local checkout against the witnessed byte identities. The [complete wire contract](11-tracey-interchange-format.md) explains the fields. The standalone Typer CLI consumes the versioned export directly.

### Physical provenance in the diagnostic export ^GUIDE-001

The existing `tracey` builder exposes definition markers, occurrence ranges
and structural scope fragments separately. The following included paragraph
is itself a live provenance example in this guide.

~~~{include} _includes/provenance.inc
~~~

A scope with unwitnessed content reports `partial` or `unavailable`. Generated
content and native graphical locators remain distinct from authored physical
ranges. The versioned TIF carries the same witnessed facts, including ordered placement chains.

Generated indexes, lists, next-number views, matrices, backlinks and machine-readable data are derived from the semantic model; generated links are not authored occurrences. Native Sphinx targets and rendering should be preserved. HTML and PDF must expose visible definition identifiers and working destinations where supported.

Typical diagnostics: duplicate unique identifier or numeric slot; stray/misplaced/multiple anchors; invalid candidate; unresolved references and similar suggestions; near-duplicate definitions or families; conflicting typed relationship; inaccessible or stale inventory. Warnings fail a strict Sphinx build with -W. Similarity never resolves a reference or edits source. Use literal code or escaped anchor syntax when you need to show an identifier without semantics.

The core implementation, native adapters and current JSON/inventory contracts are available for development. The graphical reader implements its bounded subset; full release verification remains open. The TIF local writer and independent reader are implemented; the standalone CLI is implemented and the HTML explorer is available; see the continuation ledger. The supported version matrix remains subject to verification. See [requirements](02-software-requirements.md), [design](03-software-design.md) and [tests](04-software-test-specification.md).

### On-demand multi-hop traceability analysis

Follow existing direct relationships to find indirect connections without asserting a new relationship. For example, in a disposable model, a software test verifies a software requirement, which satisfies a system requirement. A backward traversal from the system requirement can find the test two hops away; this does not assert that the test verifies the system requirement directly or that it passed.

Build a TIF export and inspect it independently of Sphinx:

~~~bash
sphinx-build -b tracey docs _build/tracey
sphinx-tracey validate _build/tracey/index.tracey.json
sphinx-tracey query _build/tracey/index.tracey.json --source SYS --target TC --relationship satisfies --relationship verifies --direction backward --max-depth 2 --format json
sphinx-tracey check _build/tracey/index.tracey.json --source SYS --target TC --relationship satisfies --relationship verifies --direction backward --max-depth 2 --min-coverage 100
~~~

The query reports covered and uncovered source items, orphan sources and one deterministic shortest path per reachable target. The check returns 0 for a satisfied criterion, 1 for an evaluated failure and 2 for invalid or indeterminate evidence. An empty selection or partial export cannot pass the quality gate. The optional JSON format provides structured output for CI consumers.

The same query is available in a Sphinx report:

~~~markdown
```{tracey-report}
:source: SYS
:target: TC
:relationship: satisfies, verifies
:direction: backward
:max-depth: 2
:min-coverage: 100
```
~~~

A strict build fails if the optional threshold is false or indeterminate. The report links to source, target and path items in HTML and PDF. For complete syntax see the [user reference](12-user-reference.md). No analysis edits authored sources or creates edges; coverage indicates trace connectivity, not test execution or verification success. The HTML explorer offers interactive, read-only navigation over the same effective model.

### Interactive HTML explorer

Add the following directive wherever navigation through the effective model is useful.

~~~markdown
```{tracey-explorer}
:view: table
:family: REQ, TST
```
~~~

The explorer is included in HTML only; PDF and model exports omit it. It embeds the reference-only TIF snapshot and its controls in the generated page without external runtime retrieval. Browse tables, cards or a tree, inspect authored evidence and backlinks, select a relationship matrix or multi-hop path view, and narrow findings with filters. The current model validity and completeness remain visible. Use the independent CLI for CI quality gates. The [live binder explorer](10-traceability-explorer.md) is a working example.

### Current feature boundary

| Capability                              | Status                                         |
| :-------------------------------------- | :--------------------------------------------- |
| Definitions, scopes, references         | Implemented; final acceptance pending          |
| Allocation, direct typed relationships  | Implemented; final acceptance pending          |
| Native views and diagnostic JSON export | Implemented; final acceptance pending          |
| Git snapshot inventory                  | Implemented; legacy read-only and TIF writing  |
| Graphical sources and datatemplates     | Implemented within documented bounded profiles |
| Internationalized documents             | Implemented; WP-12 accepted                    |
| TIF local writer and independent reader | Implemented; WP-10 accepted                    |
| Unified TIF Git inventory               | Implemented; localization supported            |
| Multi-hop analysis, CLI queries, gates  | Implemented; acceptance pending                |
| Automatic type discovery                | Planned                                        |
| HTML explorer                           | Implemented; acceptance pending                |

See the [user reference](12-user-reference.md) for current interfaces and the [continuation](06-continuation.md) for authoritative evidence and remaining work. This status overview is not a new acceptance gate.
