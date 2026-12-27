# User guide

**DR;TL:** Append or prepend a caret-prefixed identifier to an eligible structural element in MyST, embedded reStructuredText or CSV. Use its bare, case-sensitive identifier anywhere an authored reference is intended. No per-family configuration is necessary.

Status: development version with implemented core behavior and explicitly identified planned capabilities. Examples are independent literal fixtures. See the [continuation](06-continuation.md) for known gaps; passing examples do not establish complete acceptance.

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

Most projects need no Tracey-specific configuration. To participate in distributed traceability, configure the Git inventory URL (configuration key `tracey_inventory_url`). Project identity is derived from standard Sphinx project metadata; no separately configured project or branch is required.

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

The supported textual diagram subset covers PlantUML declarations with explicit quoted or bracket labels, plain declarations, arrow captions, inline/multiline notes and title/legend/header/footer/caption text. Simple local PlantUML includes are supported; preprocessing such as conditional or macro expansion is not. Mermaid supports flowchart/graph node shapes, edge and subgraph captions, and sequence participants, message captions, notes and labeled control blocks. Quoted labels may contain escaped quotes or span physical lines. Use explicit labels for flowchart nodes (internal node IDs alone are not references).

Unsupported recognized variants, such as Mermaid Gantt or expanded node syntax and PlantUML preprocessing, produce an unsupported-context diagnostic instead of implying a complete traceability model. SVG visibility is limited to authored inline visibility attributes/styles and supported HTML text; Draw.io logical hidden cells/layers are excluded. The reader does not run a diagram renderer, evaluate stylesheet or script behavior, or recover text from outlines. For diagram text the exported provenance gives a physical label-start line/column plus a position within the extracted label; exact original source ranges are a separate future contract.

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

Numbered family selection ignores the kind of delimiter, including the separator immediately before the numeric suffix. Case and internal segment boundaries remain significant (see termination and family rules in the requirements). `REQ-001` and `REQ_002` share the same number space. An identifier without numbers, such as `AUTHENTICATION`, is a valid singleton. Exact references still require the authored spelling. The agreed Release 1 grammar requires an ASCII letter at the start; for example, `REQ-2D-001` is valid but `2D-REQ-001` and `123` are not. A numerical suffix may contain up to 18 digits, including leading zeros.

~~~markdown
^REQ-000 New requirement.

^REQ:0000 New requirement with a wider preferred number.
~~~

An all-zero numerical suffix requests allocation; `REQ-010` and `REQ-100` are completed IDs. A bare `^REQ` defines the singleton `REQ`; `^REQ-` is malformed. Allocate via the explicit authoring command or the live-save pre-build workflow. Ordinary preview and release builds never edit authored sources. In live mode the allocator changes only the pending anchor token in an eligible definition-bearing source (including safe CSV and embedded reStructuredText); any embedded/external graphical content is read-only. It chooses the highest occupied number plus one, respecting occupied slots, existing width, request width, and delimiter choice. One allocation command handles independent pending requests in multiple eligible blocks, files and numbered families, even when pending tokens have identical spelling. Two defining anchors in one structural element are invalid. The allocator reserves recognized unresolved slots, preserves padding and delimiters, and a no-op rerun does not change sources. Completed IDs never change automatically. If this would require a 19-digit suffix, allocation must emit an error and leave the entire batch untouched. The allocator reports `tracey.allocation_exhausted` before writing any files, even when other families in the batch still have available numbers. Retire a definition by keeping it in an ordinary retirement chapter if its number must stay reserved. Dry-run validates the same source snapshots and edits as allocation without writing anything. If a reference-only input changes during planning, the command rejects the stale plan; run it again after saving. Numbering follows physical paths and byte offsets, including when a source is accessed through an in-project symlink. The read-only next-ID view shows Exhausted when no valid next number remains, rather than suggesting an invalid identifier.

## Internationalized documents

Author an identifier and its engineering relationship once in the authoritative Markdown source, then translate with Sphinx gettext (for example, HermesBaby's `hb i18n gettext` and `hb i18n update-po` commands). Keep the exact, case-sensitive identifiers and caret markers in the translated messages; text and marker placement may be localized.

Tracey collects the authored semantics before translation. A translated phrase does not establish a second relationship, and changing the output language does not require configuring additional relationship vocabulary. Native Sphinx translation is already covered by an integration fixture. Full HermesBaby interoperability, translation-token diagnostics and multi-language external inventory destinations are being verified against the internationalization requirement; do not rely on multi-language inventory publication yet. The applicable specifications are ADR-013 and REQ-051.

## Relationships

### Generic references, typed relationships and containment

Use an exact bare identifier anywhere in eligible authored text to refer to another artifact. A generic reference records a mention (canonical type `references` when the resolved occurrence has an owner). A typed relationship makes an explicit engineering claim, such as verification or mitigation. Structural containment merely records which artifact contains another; it creates neither a typed nor a generic edge by itself.

For example, the following are different claims:

~~~markdown
## Verification ^TC-001

The test setup is described in REQ-001.
Verifies REQ-002 and REQ-003.
See ADR-001.
~~~

The first mention is generic; the second line declares two `verifies` edges; the third declares a `see` edge. The referenced IDs must resolve for edges to be created. A declaration is not evidence that the specified test passed.

### Subjects and canonical direction

The nearest identified structural scope supplies the implicit subject. Alternatively, name an explicit subject, even when it differs from the surrounding artifact. The occurrence still belongs to the innermost structural scope.

These three forms assert the same canonical edge, from the test case to the requirement:

~~~markdown
## Verification ^TC-001

Verifies REQ-001.

TC-001 verifies REQ-001.

REQ-001 is verified by TC-001.
~~~

An inverse phrase reverses the written endpoints. Tracey stores only the canonical direction and retains each authored declaration as evidence, not three separate canonical edges. Predicate phrases are case-insensitive; identifiers are case-sensitive.

When a configured neutral phrase does not establish a direction, an allowed source/target family pair must determine exactly one orientation. Otherwise Tracey reports ambiguity. Family names are inferred from artifact definitions; neither test nor requirement semantics follow from the ID prefix alone.

### On-demand multi-hop traceability analysis (Release 1, planned)

Follow existing direct relationships to find indirect connections without asserting a new relationship. For example, in a disposable model, a software test verifies a software requirement, which satisfies a system requirement. A backward traversal from the system requirement can find the test two hops away; this does not assert that the test verifies the system requirement directly or that it passed.

The planned shared analysis engine supports forward, backward and bidirectional traversal, selected relationship types and artifact families, maximum depth, and selected local/external projects. The CLI, Sphinx report directives and interactive HTML explorer will show direct and indirect connections with explanatory paths, terminate cycles and identify incomplete evidence. No analysis edits authored sources or adds edges to the inventory. See the [evolution strategy](09-evolution-strategy.md) and [explorer design](10-traceability-explorer.md). Command and directive syntax remain to be specified in WP-13.

### Built-in relationship vocabulary

All five built-in authoring languages are enabled together. The following tables list every accepted built-in forward and inverse phrase, including aliases and supported singular gender variants. Use the canonical key when filtering model exports, views or relationship-count constraints. An em dash means there is no built-in inverse phrase.

The engineering meanings apply across languages. The tables describe engineering intent, not imposed artifact families or a standard-specific metamodel. Without optional family restrictions, any resolved artifact IDs may be endpoints. Inverse phrases reverse the written endpoints; they do not create a second canonical type.

`addresses` expresses that an artifact addresses a problem or finding without necessarily solving it. Use `fixes` for correcting a defect, `solves` for providing a solution to a problem, and `resolves` for settling an issue or conflict. These are separate authored claims, not evidence that a defect has been verified as corrected or that an issue tracker has been closed. No one relationship implies another. Some natural-language translations overlap; the controlled vocabulary uses different phrases to preserve the intended canonical type.

#### English (en)

| Canonical type | Forward phrases               | Inverse phrases                   | Engineering meaning                                             |
| -------------- | ----------------------------- | --------------------------------- | --------------------------------------------------------------- |
| `see`          | see, see also                 | —                                 | Related information without a stronger claim.                   |
| `satisfies`    | satisfies                     | is satisfied by, satisfied by     | An artifact fulfills a requirement or need.                     |
| `verifies`     | verifies                      | is verified by, verified by       | A verification artifact checks a requirement.                   |
| `implements`   | implements                    | is implemented by, implemented by | A realization implements a specification or design.             |
| `depends-on`   | depends on                    | is required by, required by       | An artifact needs another artifact.                             |
| `supersedes`   | supersedes                    | is superseded by, superseded by   | A newer artifact replaces an earlier one.                       |
| `derives-from` | derives from, is derived from | is the basis for                  | An artifact originates from a source requirement or need.       |
| `validates`    | validates                     | is validated by, validated by     | A validation artifact checks intended use or stakeholder needs. |
| `mitigates`    | mitigates                     | is mitigated by, mitigated by     | A control reduces a risk or addresses its consequences.         |
| `evaluates`    | evaluates                     | is evaluated by, evaluated by     | An assessment evaluates an artifact or risk.                    |
| `evidences`    | evidences                     | is evidenced by, evidenced by     | An artifact provides evidence for a claim.                      |
| `results-from` | results from                  | results in                        | An outcome originates from an activity or event.                |
| `justifies`    | justifies                     | is justified by, justified by     | A rationale supports a decision or claim.                       |
| `affects`      | affects                       | is affected by, affected by       | A change or artifact has an impact on another.                  |
| `addresses`    | addresses                     | is addressed by, addressed by     | An artifact addresses a problem or finding.                     |
| `fixes`        | fixes                         | is fixed by, fixed by             | An artifact corrects a defect, fault or nonconformity.          |
| `solves`       | solves                        | is solved by, solved by           | An artifact provides a solution to a problem or challenge.      |
| `resolves`     | resolves                      | is resolved by, resolved by       | An artifact settles an open issue or conflict.                  |

Additive conjunctions: `and`.

#### German (de)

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

#### French (fr)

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

#### Spanish (es)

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

#### Italian (it)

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

For example, the following declarations can be used in a project with the corresponding artifact definitions:

~~~markdown
CHG-001 fixes BUG-001.
PRB-001 is solved by ADR-001.
ISS-001 wird geklärt durch ADR-002.
~~~

The canonical edges point from the change to the defect, from the first decision to the problem, and from the second decision to the issue.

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

The whole definition-list entry is the artifact; the term supplies the title and the definition contains the description and relationship. The passive declaration makes the test case the canonical source and the requirement the target of `verifies`. Enable MyST's `deflist` extension for this syntax.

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

When the artifacts are already defined elsewhere, REQ-053 allows a bare identifier in the first cell to supply the subject of recognized relationship columns:

~~~markdown
| ID     | Verifies         |
| ------ | ---------------- |
| TC-001 | REQ-001, REQ-002 |
| TC-002 | REQ-003          |
~~~

This declares three direct verification relationships without creating new artifact definitions. Multiple recognized predicate columns and inverse headers work the same way. The first cell must contain exactly one bare identifier; its heading need not be ID. The subject and targets must resolve to existing artifacts. Ordinary non-relationship columns keep their normal reference semantics. No additional configuration is needed.

The first cell is an ordinary reference, not a new structural scope. A numbered subject that cannot be resolved is diagnosed; a single unnumbered word is a subject only if the registry recognizes it as an artifact, so ordinary labels retain their existing behavior.

This document uses the same syntax to refer to existing verification scenarios and requirements:

| Scenario | Verifies |
| -------- | -------- |
| TST-41   | REQ-053  |

### Adding languages and project terminology

English, German, French, Spanish and Italian declarations can be mixed in the same authored corpus, regardless of Sphinx output language. For example:

~~~markdown
TC-001 vérifie REQ-001.
REQ-001 wird geprüft durch TC-001.
TC-001 verifica REQ-001.
REQ-001 è verificata da TC-001.
~~~

All four declarations describe the same canonical edge, with separate authored evidence. The complete built-in type and phrase reference is listed above. See has forward vocabulary only. Generic bare references and structural containment remain separate. Use the same keys in views, constraints and exports.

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

This adds Dutch phrases and the additive conjunction without changing built-in aliases. Additional types and optional `families` pairs can also be configured. Conflicting assignments of the same phrase are rejected. Only explicitly listed forms are recognized; arbitrary inflection, disjunction, negation and free-form language inference are not supported. Adding a trace is not proof of verification success or conformity.

### A complete verification and review example

The following two files form a runnable, independent documentation project. Install sphinx-tracey in the Python environment first. The example uses explicit authored claims, a custom neutral review heading, direct verification coverage and generated views. Neither the family names nor the coverage constraint imply that any test was executed or passed.

Create `conf.py`:

~~~python
extensions = ["sphinx_tracey"]
project = "Verification example"
myst_enable_extensions = ["deflist"]
tracey_relationships = {
    "reviews": {
        "forward": ["reviews"],
        "inverse": ["is reviewed by"],
        "neutral": ["Review link"],
        "families": [("AUDIT", "REQ")],
    },
    "verifies": {"families": [("TC", "REQ")]},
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

```{trace-index}
:family: REQ
:columns: id, title, incoming
:type: verifies
```

```{trace-matrix}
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

The index lists incoming verification relationships for each requirement. The matrix has requirements as rows and tests as columns: three marked cells, with one and two incoming verification relationships respectively. A repeated declaration of the same source/type/target adds evidence, not another edge or an additional coverage count. The neutral review heading has exactly one valid orientation because the configured pair is AUDIT to REQ. The generic rationale mention is independent of that review relationship. The document section contains the requirements but does not add semantic containment edges. Open `_build/tracey/tracey.json` to inspect `artifacts`, `occurrences`, `relationships` and `diagnostics`.

The coverage rule is optional and project-specific. It counts unique direct relationships of the selected type for locally defined artifacts in the configured numbered family. By default the direction is incoming, the type is `references`, the minimum is one, and severity is warning. Use `max` for an upper bound and `"severity": "error"` when specifying a stricter project policy in Python configuration. An absent `max` means no upper bound. Changing the content to remove all verification declarations targeting the second requirement makes the constraint fail; a generic mention of that requirement or an indirect path does not satisfy the rule. A strict build treats warnings as failures as well. This is a declared-link completeness check, not an execution or compliance certificate.

### Using generated relationship views

The currently implemented directives work with direct relationships in the effective model. Their options belong to each invocation, not to a global view catalog.

| Directive       | Purpose                                                               |
| --------------- | --------------------------------------------------------------------- |
| `trace-index`   | Table of selected artifacts, with optional incoming/outgoing links.   |
| `trace-list`    | Compact linked artifact list.                                         |
| `trace-matrix`  | Direct edges between two sets of numbered artifact families.          |
| `trace-next-id` | Next available number per numbered family (not an allocation action). |

For index and list views, filter by `:family:`, `:id:` (glob patterns), `:document:` (Sphinx document names or glob patterns without file extensions), `:scope:`, `:within:` or `:exclude-within:`. The latter two select descendants of an identified artifact, not the artifact itself. Use `:sort: id` (default natural identifier order) or `:sort: document` and `:external:` to include external inventory artifacts. For an index, `:columns:` accepts `id`, `title`, `document`, `family`, `scope`, `outgoing`, `incoming` and `provenance`; the last column exposes graphical occurrence locations. The optional `:type:` filter selects relationship keys for incoming/outgoing links, not artifacts.

For a matrix, specify `:rows:` and `:columns:` as comma-separated family names. Row filters (except `:family:`) follow the index/list options; column selection uses the column families and external-visibility flag. `:direction: outgoing` (default) counts row-to-column edges; incoming counts column-to-row edges. `:type:` limits matching edges. An intersection mark means at least one selected direct relationship exists, with totals counting marked cells. No matrix cell or generated link constitutes new authored evidence. The interactive explorer, on-demand multi-hop reports and standalone CLI quality gates are planned, not current interfaces.

For more examples with real project artifacts, inspect the generated views in the [continuation](06-continuation.md) under Live binder navigation.

### Troubleshooting authored relationships

| Symptom or diagnostic                        | What to check                                                                                          |
| -------------------------------------------- | ------------------------------------------------------------------------------------------------------ |
| `undefined_reference`                        | Match the exact defined spelling, case and delimiters; check the selected inventory.                   |
| No typed relationship, only a generic edge   | Write a complete supported predicate sentence or typed cell; avoid qualifiers and protected contexts.  |
| `missing_subject`                            | Put an implicit declaration inside an identified scope or explicitly name its subject.                 |
| `ambiguous_predicate`                        | Use a forward/inverse phrase or configure exactly one valid source/target family orientation.          |
| `relationship_conflict`                      | Check the typed header, written predicate direction and configured canonical family pair.              |
| `invalid_relationship_cell`                  | Use a complete declaration, bare full target IDs joined additively, or an empty cell.                  |
| `constraint_violation`                       | Inspect incoming/outgoing links of the selected direct type; correct missing or excess declarations.   |
| External artifact resolves but cannot link   | Check published destinations and the selected project/branch snapshot; do not invent URLs.             |

An unsafe or rejected declaration may leave resolved generic occurrences but cannot create the claimed typed edge. Unknown unrelated text does not become an artifact or edge; a similar identifier is only a suggestion. The JSON diagnostics and authored occurrence evidence help identify the source, and strict Sphinx builds surface the corresponding native diagnostics. Do not suppress a relationship error to make a quality gate appear successful.

## Data-driven documentation

Release 1 shall support [sphinxcontrib.datatemplates](https://pypi.org/project/sphinxcontrib.datatemplates/) alongside Tracey. Eligible content rendered from templates and data may contain completed artifact definitions, bare references and typed relationships just like native document structures. Only the incorporated result is inspected, not unused data fields or template source. Data and templates are read-only to Tracey; use completed IDs in rendered definitions, because zero-suffix allocation cannot write back through a template. Tracey's own generated indexes and diagram reference-only rules remain unchanged. The supported versions and exact integration behavior are recorded by EXP-12 and the continuation ledger. If a Python data module changes while cached by a persistent Sphinx process, restart Sphinx. Tracey rejects stale semantic observations rather than reloading or independently executing the module. Separate normal Sphinx CLI builds observe changed local module files.

## Distributed traceability

A configured inventory URL identifies a Git repository. The extension discovers the current project's branch and selects one snapshot per external project: matching branch if present, otherwise the external project's default branch. Missing artifacts do not fall back within another snapshot. A committed, successfully validated source revision can publish its snapshot; uncommitted changes remain local. The effective inventory requires globally unambiguous exact IDs. Offline builds may use cache with a warning or proceed with local data. No force-push or implicit renumbering occurs.

The shared inventory publishes `projects/<project>/<branch>/project.tracey.json` using the reference-only TIF contract. It requires a portable source repository URL and a committed, validated source revision. Upgrade readers before migrating publishers: the new reader recognizes legacy `snapshot.json`, but a present TIF snapshot takes precedence even if invalid. Automatic publication excludes scoped text, titles, evidence phrases, diagnostics messages and imported facts. Authoritative external relationships appear in incoming and outgoing views without duplicating an authored assertion. A stale historical target version or missing external endpoint makes the effective model incomplete; a legacy snapshot supplies identities and links but not distributed edge evidence. Localized destination reconciliation remains part of WP-12.

## Views, diagnostics and compatibility

### Tracey Interchange Format

The independent format uses the suffix `.tracey.json` and a bundled version-specific [JSON Schema](https://raw.githubusercontent.com/hermesbaby/sphinx-tracey/main/src/sphinx_tracey/schemas/tif-1.schema.json). Its format discriminator distinguishes it from the existing `tracey.json` export. It describes identity, direct relationships, evidence, scope fragments and exact source revision information. Coordinates are one-based Unicode-code-point line/column ranges with an exclusive end; byte coordinates count the original physical file bytes. A detached definition marker remains distinct from the artifact's scope. Generated, dirty, native-locator and unavailable sources are labeled rather than given fictitious positions. Reference-only export is the default; scoped text is included only by explicit request. An automatic Git inventory snapshot is an even stricter content-free projection. A filtered or incomplete model cannot establish complete project coverage.

The `tracey` builder writes `project.tracey.json` alongside the compatible diagnostic `tracey.json`. For example:

~~~bash
sphinx-build -b tracey docs _build/tracey
sphinx-build -b tracey -D tracey_tif_content=1 docs _build/content
sphinx-build -b tracey -D tracey_tif_documents=index docs _build/selection
~~~

The optional document selection uses comma-separated Sphinx document names. It includes the necessary endpoint descriptors without claiming completeness. Content inclusion is explicit; do not use it to publish private source material. The independent Python reader `sphinx_tracey.tif.load` validates the bundled schema and semantic invariants without fetching anything. `verify_source_bytes` optionally verifies a supplied local checkout against the witnessed byte identities. The [complete wire contract](11-tracey-interchange-format.md) explains the fields. Inventory migration and the Typer CLI remain separate increments.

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

The core implementation, native adapters and current JSON/inventory contracts are available for development. The graphical reader implements its bounded subset; full release verification and localized inventory publication remain open. The TIF local writer and independent reader are implemented; inventory unification, the CLI and the interactive explorer remain pending; see the continuation ledger. The supported version matrix remains subject to verification. See [requirements](02-software-requirements.md), [design](03-software-design.md) and [tests](04-software-test-specification.md).
