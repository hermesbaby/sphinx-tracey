# Traceability explorer and Foam-inspired evolution

**DR;TL:** Tracey already derives an engineering knowledge graph. The read-only, interactive traceability explorer approved for Release 1 is designed to make that graph useful to engineers through tables, cards, trees, matrices, backlinks and findings, not a 2D node-edge visualization. It uses the existing versioned semantic model. The design extends the common CLI for automated inspection and evaluation, including AI agents, and preserves the document-centric, configuration-light philosophy.

Design discussion, 2026-12-27. The product owner's direction and explicit exclusions below inform future evolution. The explorer is approved for Release 1 at G1; WP-15 implements the embedded form and defines the detailed interface below. The integrated baseline passed browser CI; see the continuation ledger for corrective and release acceptance. This document complements [alignment with Foam and Obsidian](08-foam-obsidian-alignment.md) and the [evolution strategy](09-evolution-strategy.md).

## Decisions and disposition of ideas

| Topic                      | Direction                                                                                                         |
| -------------------------- | ----------------------------------------------------------------------------------------------------------------- |
| A and B: graph exploration | Explore artifacts through tables, cards, trees, matrices and relationship navigation, not a 2D node-edge diagram. |
| C: backlinks               | Derive incoming and outgoing connections inside the explorer.                                                     |
| D: orphan detection        | Provide explicit findings and optional quality criteria.                                                          |
| E: placeholders            | Reject placeholder artifacts; retain unresolved-reference diagnostics.                                            |
| F: graph queries and CLI   | Support independent model queries and threshold evaluation via the CLI.                                           |
| G: artifact embedding      | Do not pursue artifact transclusion.                                                                              |
| H: AI-agent access         | Use the same CLI as human engineers and CI; no native MCP server.                                                 |
| Multi-level projections    | Defer document/project-level aggregate projections as a later idea.                                               |

The graph remains a directed, typed engineering information model with precise identity, occurrence provenance and structural containment metadata. It need not be displayed as a network of connected points to support graph exploration.

## Traceability explorer

### Motivation and use cases

A large engineering knowledge graph rendered as a node-edge diagram can become difficult to read. A table or matrix often answers an engineering question more directly. An interactive explorer should let an engineer browse information, follow direct and indirect connections, locate missing traces and navigate to authoritative documentation without changing the source.

Representative use cases:

- Find a requirement by identifier, title, family, source document or project.
- Open an artifact and inspect its known properties, scope kind, containment, incoming and outgoing relationships, authored occurrences and evidence.
- Follow a relationship to another artifact and return to the previous selection; navigate to the native rendered destination or available source location.
- Inspect an artifact hierarchy, a list of matching artifacts, or a matrix of explicitly selected relationship types and directions.
- Find isolated artifacts, missing required connections, unresolved references, ambiguous references, pending allocations and relevant diagnostics.
- Filter and sort a large model and progressively narrow a selection without changing project-wide configuration.
- Inspect direct relationships or request bounded multi-hop exploration with an explainable path; a path never creates an authored edge or proves transitive satisfaction.

### Candidate views

- **Artifact catalog:** sortable/filterable table or cards with ID, title, family, document, scope and project/branch when known.
- **Artifact detail:** known metadata, links to authored documentation, containment, direct incoming and outgoing relationships, matching occurrences and evidence.
- **Tree view:** group by project, document, family or actual structural containment. Group membership is not a traceability claim. The tree view does not invent hierarchy from relationship topology.
- **Relationship table:** source, canonical type, target, occurrence count and provenance; filter by direction relative to a selected artifact.
- **Traceability matrix:** selectable row/column artifact sets and relationship type/direction, with clickable cells, visible denominator and uncovered set. A populated verification cell denotes a declared trace, not successful verification execution.
- **Findings:** isolated artifacts, missing connections, unresolved/ambiguous references, pending allocation and diagnostics, with navigation to the authored evidence where available.

The explorer populates filters from automatically discovered families, types and other available metadata. No global explorer configuration or author annotations should be needed for a useful default view. Presentation options may be supplied locally if desired. The behavior for empty selections, sorting, selected project/branch and incomplete models needs an explicit definition. User interface state is transient; it never edits the documents or inventory.

The [Tracey Interchange Format direction](11-tracey-interchange-format.md) extends the eventual consumer contract with exact revision-specific source references and optional embedded content; its unified inventory is intended to enable distributed edges. The migration is implemented; the model reports incomplete or unavailable external evidence explicitly.

### Backlinks

The explorer indexes both incoming and outgoing adjacency using the canonical directed edges. For the selected artifact, a relationship authored in either active or inverse form appears once in its canonical direction with all recorded evidence. Incoming relationships are the reverse view of the same edges, not independently authored or stored semantic claims. Where an inverse display label is known, it may aid readability; otherwise use the canonical relationship label and explicit direction. Do not invent inverse types.

The explorer displays direct evidence occurrences separately, including resolved mentions without an artifact owner, if available. The definition of an orphan must not confuse no artifact-owned edge with no mentions anywhere. External references and missing destinations should remain distinguishable; do not fabricate external backlinks that are absent from the model.

### Orphans and missing traces

An isolated artifact has no incident resolved engineering relationship in the selected effective model (with a declared policy for self-edges). Additional useful views include no incoming edges, no outgoing edges and missing connections of a selected type between selected artifact sets. Structural containment alone is not a relationship.

These are findings, not automatically defects. A root requirement or other intentionally isolated artifact may be legitimate. Differentiate isolation in the complete available model from isolation within a filtered view, and report when external information is unavailable. Use explicit CLI thresholds or local evaluation criteria for CI failure; a valid empty selection must not silently imply perfect coverage.

Unresolved references are not future artifacts. The explorer displays their real authored occurrences and diagnostics, never creating placeholder nodes or treating them as resolved relationships. Pending identifiers likewise remain pending allocation requests, not completed artifacts. Preserve existing strict-build behavior.

## Deployment and architecture

### One model, two presentation forms

The Tracey builder writes the versioned TIF export containing artifacts, relationships, occurrences, pending requests, diagnostics and source provenance. The default reference-only profile excludes authored scope text. The unified inventory supplies selected external relationship evidence when available. The explorer should disclose these limitations instead of simulating unavailable content, destinations or external edges.

The HTML template, JavaScript and CSS could be shipped as package resources. The explorer consumes the same canonical export contract as the independent CLI; it does not parse the source or acquire its own inventory. Two deployment forms are worth investigating:

- Embedded (implemented): a Sphinx directive contributes an explorer mounted in the generated HTML document. Export or embed the model from the same Sphinx environment, rather than requiring users to run a second, possibly different model build. Shared static resources and a shared snapshot avoid redundant copies when several explorers occur in one site.
- Standalone (deferred option): an optional CLI operation takes an explicitly supplied model JSON and produces a single HTML file with safely embedded data, JavaScript and CSS, or a reusable viewer template that opens an explicitly chosen JSON file. The embedded-data form works without a web server or separate JSON fetch. Loading a neighboring JSON file via browser fetch from a local file URL is not reliably portable; a file picker or embedded data avoids this dependency.

Neither form needs an external CDN, server, proprietary database or runtime network dependency for browsing. Do not assume a standalone copy retains live documentation destinations: retain known external or relative destination metadata and label unavailable links. Sphinx HTML output must escape embedded JSON, authored text and links safely; do not execute untrusted model contents or interpolate them as executable markup. Evaluate publication scope and sensitive content before exposing the report. Validate schema versions and model validity/completeness, visibly label partial or invalid data, and never present a failed evaluation as complete.

### Explorer directive

Illustrative MyST syntax:

```markdown
:::{tracey-explorer}
:::
```

A locally parameterized initial view could be requested:

```markdown
:::{tracey-explorer}
:family: REQ, TC
:view: matrix
:::
```

The implemented directive accepts optional initial view, family, project and canonical relationship filters. See the [user reference](12-user-reference.md) for precise options. The matrix shows direct authored edges, while path inspection uses the shared breadth-first analysis semantics. Other controls select document, scope, target family/project, traversal project, direction, depth, grouping and sort.

| Output                                | Candidate behavior                                                                     |
| ------------------------------------- | -------------------------------------------------------------------------------------- |
| Sphinx HTML                           | Render the requested explorer in the documentation, with native artifact destinations. |
| LaTeX/PDF and other non-HTML builders | Skip the interactive explorer without substituting a 2D graph.                         |
| Tracey model builder                  | Export the model as usual; never render the explorer as source.                        |
| Standalone HTML (optional)            | Generate an offline, single-file viewer of a supplied model snapshot.                  |

A skipped explorer must not create invalid links, empty headings from its own rendering, or new semantic input. Ordinary static Tracey directives remain available for PDF and other supported outputs. Verify real HTML and PDF builds, including multiple directive instances, non-root document URLs, incremental invalidation and consistent snapshot provenance.

### Shared semantics

Follow ADR-010, ADR-011 and ADR-012. The Python semantic core and shared analysis layer remain authoritative. JavaScript may index the exported edges, filter, sort and render the available data directly. Avoid reimplementing recognition, identity, type resolution or engineering acceptance rules in the browser. Where browser-side matrix, coverage or traversal calculations are needed, specify one portable analysis contract and verify both ports against the same fixtures, including deduplication, direction, empty selections and invalid/partial input. Alternatively precompute authoritative query results where appropriate. CI acceptance is performed by the CLI and cannot depend on browser state.

Test offline standalone behavior, safe rendering of unusual authored text, data and link validation, view filters and navigation, reasonable performance on larger corpora, accessibility through keyboard controls and actual builder behavior. Confirm these in risk-driven feasibility experiments before selecting an implementation technology. No new Python or JavaScript runtime dependency is approved by this concept alone.

## CLI queries and AI agents

Extend the independent CLI reader discussed in the evolution strategy. It can expose artifact discovery, incoming/outgoing connections, orphan findings, bounded traversal, coverage checks and machine-readable outputs from a supplied model snapshot. The CLI should follow the Typer preference and shared analysis interfaces in ADR-012. Its arguments select what is needed; no separate global query configuration is required.

The standalone validation, query and check commands are implemented. The following additional illustrative command names are not implemented or frozen:

```bash
sphinx-tracey connections tracey.json REQ-001 --format json
sphinx-tracey orphans tracey.json --family REQ --format json
sphinx-tracey impact tracey.json REQ-001 --depth 3
sphinx-tracey check tracey.json --max-unresolved 0
```

AI agents with terminal access should use the same commands as engineers and CI. A native MCP server is unnecessary and not planned. If additional content access becomes useful, consider an explicitly defined artifact-scope retrieval operation; the current model does not provide complete scoped content. This does not imply artifact embedding in rendered documents. Keep all existing source-editing safeguards and separate read-only query operations from explicit allocation.

## Deferred idea: multiple levels of projection

A future extension could aggregate existing artifact relationships to document-level or project-level views, allowing drill-down to underlying authored edges. Use tables, trees or matrices for the aggregation rather than requiring a 2D graph visual. A grouped relationship is an analytical projection, not an authored trace. Full cross-project traversal would require adequate relationship data beyond the current artifact inventory; do not claim remote completeness from external identities alone.

Consider this after artifact-level exploration and shared query semantics are established. No implementation commitment.

## Exclusions

To preserve Tracey's philosophy, do not introduce:

- Placeholder artifacts for unresolved references or automatically created engineering content.
- Artifact transclusion or embed directives as a feature of this evolution; no demonstrated added value justifies duplicating or projecting authored content into other locations.
- Mandatory wikilinks, frontmatter, per-artifact schemas, one file per artifact, or additional manually maintained inverse relationship declarations.
- A separate editable knowledge database or a second semantic extraction engine.
- Mandatory graph configuration, automatic typed engineering claims inferred from arbitrary prose or similarity, or treating structural containment as a trace.
- A general-purpose note-taking system, daily notes, note templates or general tagging as core Tracey features.
- A native MCP server or separate AI-specific semantic model.
- Two-dimensional node-edge diagrams as the explorer's presentation.

Foam can continue to serve its knowledge-management use cases on the same Markdown workspace. Tracey should expose engineering knowledge without becoming a competing note-taking environment.

## Next discussion and feasibility questions

- Should the first increment be the embedded Sphinx HTML explorer, the portable standalone form, or a common viewer with both entry points?
- Which artifact metadata and native destination information are needed in the versioned export?
- Which views, filters, backlink/occurrence distinctions, orphan policies and matrix interactions form the first useful increment?
- Can the shared analysis contract be implemented in browser and CLI ports without divergent results?
- How should the explorer expose invalid, incomplete and unavailable external information while preserving useful local navigation?

Apply the [development methodology](https://github.com/hermesbaby/engineering-handbook/blob/7c5f483356a3dac8c76dd4f103fc0ec97d1e8588/docs/02-methodology.md) and formal requirements, design and verification process to the selected increment. None of these candidates changes the current release acceptance baseline.

## Live explorer

The following instance explores the effective traceability model of this binder. It is included only in HTML output.

```{tracey-explorer}
:view: table
:family: REQ, TST
```
