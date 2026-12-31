# Public interfaces and internal organization

## 5. Public interfaces and candidate internal organization

Enable myst_parser and sphinx_tracey in conf.py. No configured identifier type list or mandatory setup. The optional inventory setting `tracey_inventory` selects explicit read inputs and an optional publication destination. Standard project metadata supplies project identity. Optional relationship language/vocabulary/family constraints, view formats and numeric strategy remain additive, not required for identity discovery. The implemented optional configuration keys also include `tracey_vocabulary`, `tracey_relationships`, `tracey_conjunctions`, `tracey_constraints` and `tracey_id_format`. Defaults are registered in extension.py; complete public interface freeze and compatibility remain open under OD-08.

Implemented direct-view directives: `tracey-next-id`, `tracey-index`, `tracey-list`, `tracey-matrix`. The analysis and explorer directives are `tracey-report` and `tracey-explorer` (ADR-022). Common filtering by family, qualifier/ID pattern, document path, scope, within/exclude-within and deterministic sorting. Matrix selects row/column families and direction; incoming means edge from column to row. Empty results readable, generated hyperlinks excluded from occurrence collection. External objects need provenance and a destination if available. Machine-readable model exports deterministic ordering and schema version; failure policy must not claim validity if errors affected semantics.

For the CLI adapter, ADR-012 favors Typer over argparse as the interface evolves. Graph consumption and allocation operations remain independent of the command framework. The recovered implementation currently uses argparse; migration is not yet implemented.

Actual module organization at the reviewed baseline (not a commitment to future refactoring):

~~~text
src/sphinx_tracey/
    __init__.py
    adapters.py
    allocation.py
    cli.py
    collector.py
    csv_source.py
    diagnostics.py
    domain.py
    export.py
    extension.py
    git.py
~~~

~~~text
src/sphinx_tracey/
    inventory.py
    links.py
    locking.py
    model.py
    parser.py
    registry.py
    relationship_vocabulary.py
    relationships.py
    resources.py
    similarity.py
    sources.py
    syntax.py
    views.py
~~~

The design defines adapter capability profiles (definition-bearing vs reference-only), discovery and extraction ports, immutable format-native source/placement locators, optional edit-plan validation/application for permitted formats, and a distinct rendering adapter. Read-only graphical adapters cannot expose an edit operation. The design prefers native dependency resolution for local resources and tracks canonical physical locations and placement paths. It rejects unsafe paths, symlink escapes, XML external entities, unbounded decompression and network retrieval. It neither executes diagram scripts nor expands unrestricted preprocessors. Detailed parser/library choices remain feasibility gates.

EXP-09 confirms that native tables, including list-table and CSV, converge to the same Docutils table/row/entry structures in the tested versions. Native doctrees establish logical scope, but node line numbers do not serve as the write-back map: rows/cells can have no location, wrapper cells can lose paragraph provenance, and external CSV paragraphs can misleadingly identify the including Markdown file. The design requires source-aware parser/directive provenance capture independent of the doctree and preserves physical offsets before semantic normalization. For CSV, the design uses the actual directive dialect and source encoding, a field-span map cross-checked against the native parser, and exact token-span replacements followed by reparsing and unchanged-byte validation. The tested scanner is limited to one dialect and is not a production implementation.

The [`WP-1` parser and provenance probe](../../04-verification-and-assurance/03-technical-feasibility/01-02-09-parser-provenance.md) supports a per-instance MyST adapter: register a parser subclass, observe native inline rule decisions without consuming candidates, and convey logical spans through the native renderer. The adapter preserves the native file-level configuration and suppresses observations from generated substitution expansion. This is a version-sensitive candidate mechanism, not a frozen parser API; do not patch module globals or assume that a native doctree can reconstruct authored positions. Logical token identity and inline offset are separate from physical source range, source snapshot and inclusion instance. The adapter uses native structural ancestry and format-native substructure (e.g. row/cell ordinal), aligns physical source transformations and verifies exact original bytes. It fails closed on ambiguous or missing ranges. The native footnote rules consume their brackets and label before the caret rule sees them; Tracey therefore needs no second footnote grammar. The caret rule only recognizes an anchor directly after a native footnote reference token, so that the collector reports the missing space instead of losing the definition silently. Scope parser must handle physical includes, Unicode and CRLF. Alternate leading/trailing placements map to the same structural span but retain distinct source anchor offsets. EXP-01, EXP-02 and EXP-09 remain open for complete protected contexts, scope precedence, version compatibility and rST/CSV provenance.

[`WP-1` round 2](../../04-verification-and-assurance/03-technical-feasibility/01-02-09-adapter-followup.md) demonstrates why observations must survive native node reparenting: temporary inline render parents can be discarded by directive implementations. The parser instance tracks provisional observations and native child identities and reconciles them against surviving nodes before scope construction. Observations include directive invocation ancestry and physical source snapshot, not only native line hints. The adapter uses recognized native title roles and Sphinx Design component markers. It never infers identity for an arbitrary wrapper. Frame the adapter output as an authored observation: logical token and candidate range, native structural role, protected/generated classification, source/instance and invocation identity, and proven physical half-open byte range when available. Scope and registry resolution are separate; ambiguous association is diagnostic. A byte-range capability is independent of native render eligibility and mandatory before an allocator may edit.

A separate native Docutils observation port handles eval-rst: the tested instance-local Inliner.parse wrapper preserves native behavior and yields the authored title line where the title node points to the underline. The design avoids global patches and fragile subclass customization. For CSV carry the effective native dialect and decoded-character-to-physical-byte mapping (including synthesized escape/newline spans), validate against csv.reader and the native directive row/cell structure, and allow only contiguous exact replacements. Follow the same transformation-map approach for escaped Markdown pipe delimiters and native column padding/truncation. Current and alternate dependency stacks pass the selected round-2 probes, with version-specific table trimming and nested invocation offsets observed. Pin the current stack for initial development; preserve alternate compatibility tests without promising the complete intervening version range.

Sphinx Design validates grid-row children before the collector runs. At the end of the native nested parse, the adapter moves only a proven authored, valid, marker-only paragraph that immediately follows a grid item into that item as its final paragraph. It preserves its original source observation and annotates the detached boundary so the collector associates the entire preceding item rather than its last child. The mechanism uses the MyST renderer and the instance-local Docutils nested parse observation for embedded rST. It does not patch Sphinx Design, suppress its warnings, accept arbitrary text or move forward anchors. The output grid row retains only its native permitted children; the actual visible marker stays next to the identified content. A competing definition remains a conflict, and only the original source marker is eligible for allocation.
