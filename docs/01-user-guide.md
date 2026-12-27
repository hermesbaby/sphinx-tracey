# User guide

**DR;TL:** Append or prepend a caret-prefixed identifier to an eligible structural element in MyST, embedded reStructuredText or CSV. Use its bare, case-sensitive identifier anywhere an authored reference is intended. No per-family configuration is necessary.

Status: intended behavior, not an installed product. Examples are independent literal fixtures.

## Recovered implementation quick start

For development and evaluation, install the package using the locked repository setup. Enable it in an independent Sphinx project:

~~~python
extensions = ["sphinx_tracey"]
~~~

The recovered extension activates MyST. Use a disposable project when testing allocation; ordinary builds do not write to sources.

~~~bash
sphinx-tracey allocate docs --dry-run
sphinx-build -b tracey docs _build/tracey
~~~

The implementation provides the directives `trace-index`, `trace-list`, `trace-matrix` and `trace-next-id`, plus the configuration keys `tracey_inventory_url`, `tracey_relationships`, `tracey_conjunctions`, `tracey_constraints` and `tracey_id_format`. The current integration does not claim that all directive and generated-source compatibility requirements below are implemented; consult the continuation ledger.

For graphical references, include the optional `provenance` column in a `trace-index` view (for example, `:columns: id,incoming,provenance`). It displays the read-only asset path, native label locator and position within the label, and links to the identified figure or enclosing artifact (or the containing document if unowned). It does not create links within the graphical file itself.

## Purpose and workflow

Tracey supports requirements, decisions, risks, test cases, work orders and arbitrary engineering artifacts. It does not interpret prose as engineering evidence or certify regulatory compliance. Authors continue to use Markdown, Git, Sphinx and their usual editors. Foam and Obsidian share the trailing-anchor convention for some blocks; Tracey's leading anchors, section scope, table rows, wider grammar and bare references deliberately extend that convention. No full wikilink interoperability is promised.

Enable the extension alongside MyST when available:

~~~python
extensions = ["myst_parser", "sphinx_tracey"]
~~~

Most projects need no Tracey-specific configuration. To participate in distributed traceability, configure the Git inventory URL (proposed public name: tracey_inventory_url). Project identity is derived from standard Sphinx project metadata; no separately configured project or branch is required.

## Definitions and references

~~~markdown
## Authentication ^REQ-001

The system shall authenticate the operator.

## ^TC-001 Authentication test

Verifies REQ-001.
~~~

Case matters. `REQ-001` is different from `req-001`. A misspelling produces an actionable warning when detected, never an automatically corrected reference. Identity is independent of files and headings.

### Structural scopes

~~~markdown
^REQ-001 The system shall authenticate
the operator before measurement.

The system shall log failed attempts. ^REQ-002
~~~

Both examples identify whole paragraphs. Blank lines separate paragraphs. Two source lines without a blank line are not two artifacts. Use separate paragraphs or list items.

~~~markdown
## Authentication ^REQ-001

Description of the requirement.

### Rationale

Prevent unauthorized access.

## Next topic
~~~

`REQ-001` encompasses the section including subordinate sections, figures and tables; the next equal or higher heading ends it. Nesting does not create engineering traces. If a nested artifact is independently identified, its references belong to that most-specific artifact.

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

This identifies the whole table, independently of any row artifacts. For a figure, listing or admonition, the caption/title may identify the whole structured element. Native MyST containers may explicitly delimit multi-block content. The full scope table is normative in the requirements.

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

Inline and incorporated local external CSV tables have the same artifact semantics, including safe allocation in the actual CSV cells. No Excel/XLSX or other spreadsheet contents participate in Tracey. Within eval-rst, authored reStructuredText uses the same Tracey syntax and structural rules; native protected constructs remain protected.

Supported standard containers, glossary entries and Sphinx Design containers can themselves be identified. For instance, a card title can identify the whole card; a glossary term identifies the entire entry including alternative terms and its definition. Internal independently identified paragraphs or nested containers own their own references. Backtick and enabled colon fences behave equivalently. Unknown directive wrappers do not become artifact scopes automatically, although compatible parsed content remains eligible. See the normative compatibility matrix.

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

The graphical source is strictly read-only and reference-only. Tracey neither defines artifacts nor allocates IDs inside diagram labels, never changes graphical sources, and does not infer a typed link from a drawn arrow or a label. Ordinary code/listings and unrelated unused files remain protected or excluded.

The authored document figure caption can still identify the figure:

~~~markdown
```{figure} _figures/architecture.drawio.svg

^FIG-001 System architecture
```
~~~

Bare references in the graphic belong to FIG-001 in this example. If the caption has no definition, the nearest identified enclosing scope owns them (or they remain unowned). Reusing the same graphic preserves each inclusion location and corresponding owner without duplicating physical occurrences. Tracey reads textual content, not text converted to vector outlines, and prefers embedded editable Draw.io data over its rendered duplicate text. Traceability views and the exported model expose these references without requiring clickable links inside the image. Figure source files are never written back.

### Invalid placements

~~~markdown
Content ^REQ-001 more content.

The system shall authenticate.

^REQ-002

Another paragraph.
~~~

The embedded anchor and detached paragraph anchor are invalid. A caret inside a linking expression, code, math, comment, literal context or graphical source does not define an artifact. A diagram caret token is not reinterpreted as a bare reference. A single physical newline inside a paragraph does not create another scope. For Setext headings, put the identifier at the end or beginning of the heading text; unsupported or ambiguous marker placement warns.

## Identifier families and allocation

Allowed identifier characters are ASCII letters/digits with internal hyphen, underscore, dot or colon separators. Slash, whitespace, empty segments and terminating separators are not allowed. The final contiguous decimal digits form a number; absence of such a suffix gives a non-numbered singleton identity.

Numbered family selection ignores the kind of delimiter, including the separator immediately before the numeric suffix. Case and internal segment boundaries remain significant (see termination and family rules in the requirements). `REQ-001` and `REQ_002` share the same number space. An identifier without numbers, such as `AUTHENTICATION`, is a valid singleton. Exact references still require the authored spelling.

~~~markdown
^REQ-000 New requirement.

^REQ:0000 New requirement with a wider preferred number.
~~~

An all-zero numerical suffix requests allocation; `REQ-010` and `REQ-100` are completed IDs. A bare `^REQ` defines the singleton `REQ`; `^REQ-` is malformed. Allocate via the explicit authoring command or the live-save pre-build workflow. Ordinary preview and release builds never edit authored sources. In live mode the allocator changes only the pending anchor token in an eligible definition-bearing source (including safe CSV and embedded reStructuredText); any embedded/external graphical content is read-only. It chooses the next sequential number by default, respecting occupied slots, existing width, request width, and delimiter choice. Completed IDs never change automatically. Retire a definition by keeping it in an ordinary retirement chapter if its number must stay reserved.

## Internationalized documents

Author an identifier and its engineering relationship once in the authoritative Markdown source, then translate with Sphinx gettext (for example, HermesBaby's `hb i18n gettext` and `hb i18n update-po` commands). Keep the exact, case-sensitive identifiers and caret markers in the translated messages; text and marker placement may be localized.

Tracey collects the authored semantics before translation. A translated phrase does not establish a second relationship, and changing the output language does not require configuring additional relationship vocabulary. Native Sphinx translation is already covered by an integration fixture. Full HermesBaby interoperability, translation-token diagnostics and multi-language external inventory destinations are being verified against the internationalization requirement; do not rely on multi-language inventory publication yet. See ADR-013 and REQ-051.

## Relationships

An ordinary recognized identifier mention creates a generic authored reference. Explicit controlled declarations create typed edges. For example:

~~~markdown
## Verification ^TC-001

Verifies REQ-001 and REQ-002.
REQ-003 is verified by TC-001.
See ADR-001.
~~~

Explicit subjects and inverse vocabulary are supported; direction is canonicalized. No arbitrary sentence parsing, implied hierarchy, satisfaction or test success is inferred. A full declaration may appear in a cell, or a recognized column header can supply its predicate.

~~~markdown
| ID       | Description | Verifies |
|----------|-------------|----------|
| ^TC-001  | Test A      | REQ-001, REQ-002 |
| ^TC-002  | Test B      | REQ-003 |
~~~

Multiple relationship columns, explicit cell predicates, English, German, French, Spanish and Italian vocabulary, additive conjunctions and optional allowed family directions are supported. See the normative grammar. Unknown or invalid declarations are diagnosed as specified; mere mention is not a typed verification result.

### Adding languages and project terminology

English, German, French, Spanish and Italian declarations can be mixed in the same authored corpus, regardless of Sphinx output language. For example:

~~~markdown
TC-001 vérifie REQ-001.
REQ-001 wird geprüft durch TC-001.
TC-001 verifica REQ-001.
REQ-001 è verificata da TC-001.
~~~

All four declarations describe the same canonical edge, with separate authored evidence. The built-in type keys are `see`, `satisfies`, `verifies`, `implements`, `depends-on`, `supersedes`, `derives-from`, `validates`, `mitigates`, `evaluates`, `evidences`, `results-from`, `justifies`, `affects` and `addresses`. See has forward vocabulary only. Generic bare references and structural containment remain separate. Use the same keys in views, constraints and exports.

For other languages or organization-specific terms, extend the vocabulary in Sphinx configuration:

~~~python
tracey_relationships = {
    "verifies": {
        "forward": ["verifieert"],
        "inverse": ["wordt geverifieerd door"],
    },
}
tracey_conjunctions = ["en"]
~~~

This adds Dutch phrases and the additive conjunction without changing built-in aliases. Additional types and optional `families` pairs can also be configured. Conflicting assignments of the same phrase are rejected. Only explicitly listed forms are recognized; arbitrary inflection, disjunction, negation and sentence parsing are not supported. Adding a trace is not proof of verification success or conformity.

## Data-driven documentation

Release 1 shall support [sphinxcontrib.datatemplates](https://pypi.org/project/sphinxcontrib.datatemplates/) alongside Tracey. Eligible content rendered from templates and data may contain completed artifact definitions, bare references and typed relationships just like native document structures. Only the incorporated result is inspected, not unused data fields or template source. Data and templates are read-only to Tracey; use completed IDs in rendered definitions, because zero-suffix allocation cannot write back through a template. Tracey's own generated indexes and diagram reference-only rules remain unchanged. The supported versions and exact integration behavior are recorded by EXP-12 and the continuation ledger. If a Python data module changes while cached by a persistent Sphinx process, restart Sphinx. Tracey rejects stale semantic observations rather than reloading or independently executing the module. Separate normal Sphinx CLI builds observe changed local module files.

## Distributed traceability

A configured inventory URL identifies a Git repository. The extension discovers the current project's branch and selects one snapshot per external project: matching branch if present, otherwise the external project's default branch. Missing artifacts do not fall back within another snapshot. A committed, successfully validated source revision can publish its snapshot; uncommitted changes remain local. The effective inventory requires globally unambiguous exact IDs. Offline builds may use cache with a warning or proceed with local data. No force-push or implicit renumbering occurs.

## Views, diagnostics and compatibility

Generated indexes, lists, next-number views, matrices, backlinks and machine-readable data are derived from the semantic model; generated links are not authored occurrences. Native Sphinx targets and rendering should be preserved. HTML and PDF must expose visible definition identifiers and working destinations where supported.

Typical diagnostics: duplicate unique identifier or numeric slot; stray/misplaced/multiple anchors; invalid candidate; unresolved references and similar suggestions; near-duplicate definitions or families; conflicting typed relationship; inaccessible or stale inventory. Warnings fail a strict Sphinx build with -W. Similarity never resolves a reference or edits source. Use literal code or escaped anchor syntax when you need to show an identifier without semantics.

The earlier production implementation is available for development, but the expanded adapter requirements and supported version matrix remain subject to the feasibility and verification gates. See [requirements](02-software-requirements.md), [design](03-software-design.md) and [tests](04-software-test-specification.md).
