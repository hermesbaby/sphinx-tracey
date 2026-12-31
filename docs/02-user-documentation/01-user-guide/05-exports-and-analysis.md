# Exports and analysis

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

The optional document selection uses comma-separated Sphinx document names. It includes the necessary endpoint descriptors without claiming completeness. Content inclusion is explicit; do not use it to publish private source material. The independent Python reader `sphinx_tracey.tif.load` validates the bundled schema and semantic invariants without fetching anything. `verify_source_bytes` optionally verifies a supplied local checkout against the witnessed byte identities. The [complete wire contract](../../03-specification/05-interface-specifications/01-tracey-interchange-format.md) explains the fields. The standalone Typer CLI consumes the versioned export directly.

### Physical provenance in the diagnostic export ^GUIDE-001

The existing `tracey` builder exposes definition markers, occurrence ranges
and structural scope fragments separately. The following included paragraph
is itself a live provenance example in this guide.

~~~{include} ../../_includes/provenance.inc
~~~

A scope with unwitnessed content reports `partial` or `unavailable`. Generated
content and native graphical locators remain distinct from authored physical
ranges. The versioned TIF carries the same witnessed facts, including ordered placement chains.

Generated indexes, lists, next-number views, matrices, backlinks and machine-readable data are derived from the semantic model; generated links are not authored occurrences. Native Sphinx targets and rendering should be preserved. HTML and PDF must expose visible definition identifiers and working destinations where supported.

Typical diagnostics: duplicate unique identifier or numeric slot; stray/misplaced/multiple anchors; invalid candidate; unresolved references and similar suggestions; near-duplicate definitions or families; conflicting typed relationship; inaccessible or stale inventory. Warnings fail a strict Sphinx build with -W. Similarity never resolves a reference or edits source. Use literal code or escaped anchor syntax when you need to show an identifier without semantics.

The core implementation, native adapters and current JSON/inventory contracts are available for development. The graphical reader implements its bounded subset; full release verification remains open. The TIF local writer and independent reader are implemented; the standalone CLI is implemented and the HTML explorer is available; see the continuation ledger. The supported version matrix remains subject to verification. See [requirements](../../03-specification/02-software-requirements.md), [design](../../03-specification/03-software-design/index.md) and [tests](../../04-verification-and-assurance/02-test-specification.md).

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

A strict build fails if the optional threshold is false or indeterminate. The report links to source, target and path items in HTML and PDF. For complete syntax see the [user reference](../04-reference/index.md). No analysis edits authored sources or creates edges; coverage indicates trace connectivity, not test execution or verification success. The HTML explorer offers interactive, read-only navigation over the same effective model.

### Interactive HTML explorer

Add the following directive wherever navigation through the effective model is useful.

~~~markdown
```{tracey-explorer}
:view: table
:family: REQ, TST
```
~~~

The explorer is included in HTML only; PDF and model exports omit it. It embeds the reference-only TIF snapshot and its controls in the generated page without external runtime retrieval. Browse tables, cards or a tree, inspect authored evidence and backlinks, select a relationship matrix or multi-hop path view, and narrow findings with filters. The current model validity and completeness remain visible. Use the independent CLI for CI quality gates. The [live binder explorer](../../03-specification/05-interface-specifications/02-traceability-explorer.md#live-explorer) is a working example.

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

See the [user reference](../04-reference/index.md) for current interfaces and the [continuation](../../05-development-and-maintenance/08-evidence-ledger/index.md) for authoritative evidence and remaining work. This status overview is not a new acceptance gate.
