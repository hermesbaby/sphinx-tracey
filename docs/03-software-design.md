# Software design

**DR;TL:** The design uses a format-independent semantic core with source-format adapters, an exact identity registry and directed relationship model, a deterministic allocator, and a Git snapshot adapter. It reuses Sphinx's native nodes, collectors and builders. Similarity serves a strictly diagnostic purpose.

Status: active design with implemented core mechanisms, accepted future architectural directions and remaining feasibility gates. Normative behavior is in the [requirements](02-software-requirements.md); implementation and test evidence are tracked in the [continuation](06-continuation.md).

## 1. Context and component model

The author writes MyST, embedded reStructuredText, CSV and graphical resources in a Git worktree. Sphinx/MyST parse source; Tracey interprets eligible syntax and structural scope, produces a registry and occurrence/edge model, and renders native references, views and exports. The optional Git adapter imports and publishes project/branch snapshots. The allocation CLI/pre-build workflow reuses the same recognition contract and is the only component authorized to edit source tokens.

~~~text
flowchart TD
    A["MyST, reStructuredText, CSV"] --> P["Definition-bearing source adapters"]
    F["PlantUML, Mermaid, SVG, Draw.io"] --> Q["Read-only graphical reference adapters"]
    Q --> X
    P --> D["Definitions and scope discovery"]
    I["Git inventory adapter"] --> R["Effective case-sensitive registry"]
    D --> R
    R --> X["References and relationship resolution"]
    P --> X
    R --> S["Similarity diagnostics"]
    X --> V["Native Sphinx rendering, views, JSON"]
    R --> N["Allocation planner"]
    N --> E["Explicit authoring write"]
    E --> A
    X --> I
~~~

This illustrates logical dependencies. The implemented Sphinx event integration is in extension.py; its compatibility and complete acceptance remain subject to the recorded gates. The registry and relationship core must be builder-independent. Generated links or labels from Tracey's own views or other protected content are not authored occurrences. REQ-050 explicitly admits eligible datatemplate-rendered document structures.

## 2. Terminology and model

| Term                | Definition                                                                                                                                                                   |
| ------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Identity            | Exact, case-sensitive full identifier; independent of location.                                                                                                              |
| Family              | Canonical key of numbered kind + segmented prefix, or singleton kind + exact non-numbered identity; delimiter kind is irrelevant to numbered family key, not exact identity. |
| Numeric slot        | Family key plus integer suffix, independent of zero padding. Zero denotes pending request, not a completed slot.                                                             |
| Scope               | Whole eligible structural element associated with an authored definition; graphical file contents cannot define scopes.                                                      |
| Occurrence          | Authored bare reference and its source/instance provenance.                                                                                                                  |
| Containment         | Strict structural inclusion metadata, not engineering trace.                                                                                                                 |
| Typed edge          | Canonical source, relationship type, target, with authored occurrence evidence.                                                                                              |
| Snapshot            | Validated committed source revision of one project/branch, containing item inventory and resolvable metadata.                                                                |
| Effective inventory | Current local definitions plus exactly one selected external snapshot per project.                                                                                           |

The logical design stores definitions with authored ID, family kind/key, numeric suffix/width, document instance, physical source path, anchor range when available, structural scope and native destination. The collector records witnessed physical ranges and ordered scope fragments. The TIF writer serializes them with optional byte-reproducible content as described in ADR-015 and ADR-016; see OD-02 and OD-08. Parent metadata is the closest strictly enclosing identified scope. The model stores direct generic/typed edges and their provenance separately. It uses half-open internal offsets with one-based diagnostics; edits preserve physical UTF-8 bytes and line endings. A structural parent is never a semantic edge, and transitive edges are not inferred. Multi-hop query results are derived on demand, separately from the authored edge model. Physical resource occurrence, inclusion/placement and owner have independent representations: source identity (normalized path plus content version and format-native locator), authored occurrence, each document placement and resolved owner. CSV retains exact cell byte ranges; graphical locators may be XML element positions or diagram page/object IDs rather than editable byte ranges. All placements are retained even when canonical owner-target edges are deduplicated.

## 3. Consolidated design decisions

| ID     | Decision and rationale                                                                                                                                                                                                                                                                                    | Related requirements               |
| ------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------- |
| ^DD-01 | The definition syntax uses a single caret, and references are bare identifiers. Markdown remains the primary source. Trailing syntax aligns where possible with Foam/Obsidian; leading syntax improves engineering readability. Neither full Wikilink semantics nor legacy paired punctuation is adopted. | REQ-001, REQ-002, REQ-023          |
| ^DD-02 | Item scopes comprise whole structural blocks, with leading or trailing boundaries, the first or last row column, whole sections and restricted detached backward anchors. Physical line fragments, sentence-level item scopes and forward attachment are excluded.                                        | REQ-003, REQ-004                   |
| ^DD-03 | Identity and resolution are exact, case-sensitive and globally unambiguous. Numbered family keys are delimiter-independent; different lexical IDs are never aliases.                                                                                                                                      | REQ-005, REQ-006, REQ-031          |
| ^DD-04 | Discovery uses two passes over the corpus and inventory. Allocation uses zero-only numeric requests and deterministic family width and slots. The model also supports singleton IDs. Bare unknown family candidates are diagnostic only.                                                                  | REQ-007, REQ-008, REQ-009, REQ-010 |
| ^DD-05 | Tracey modifies authored sources only through explicit allocation workflows, including live pre-build allocation. Source modifications use byte-preserving replacement. Completed IDs are not renumbered. Retirement is manual, and there is no central allocator.                                        | REQ-011, REQ-012, REQ-013, REQ-028 |
| ^DD-06 | Innermost scope owns occurrences; explicit subjects control typed edge endpoints; document nesting produces no semantic edge.                                                                                                                                                                             | REQ-014, REQ-015, REQ-017          |
| ^DD-07 | The model recognizes complete controlled relationship declarations, including complete sentences in prose, all table variants, localized vocabulary, type-directed neutral resolution and optional constraints. It does not infer relationships from free-form natural language.                          | REQ-016, REQ-018, REQ-019, REQ-027 |
| ^DD-08 | RapidFuzz similarity is a deterministic diagnostic only. Ordinary within-family numeric warnings and unrelated technical text are avoided.                                                                                                                                                                | REQ-020, REQ-042                   |
| ^DD-09 | Authored placement remains visible. Native Sphinx links, labels and numbering coexist with a builder-independent model and actual HTML/PDF destinations.                                                                                                                                                  | REQ-022, REQ-023, REQ-024          |
| ^DD-10 | The model and exports are derived, as are the next-ID view, indexes, backlinks, list, matrix and filters. No secondary engineering database persists.                                                                                                                                                     | REQ-025, REQ-026                   |
| ^DD-11 | The Git inventory uses one optional setting (ADR-023), automatic synchronization and derived project and branch identities. Directory-level snapshots reside on one inventory branch; fallback selects the same-branch or default snapshot, never individual items.                                       | REQ-029, REQ-030, REQ-031          |
| ^DD-12 | The inventory uses an offline cache with warnings, validated committed publications and safe concurrency. It prohibits force pushes and stale overwrites; branch collisions require explicit remediation.                                                                                                 | REQ-032, REQ-033, REQ-034, REQ-035 |
| ^DD-13 | Incremental and parallel correctness applies from the first release. Diagnostics are deterministic; source/include provenance and conditional-content restrictions are preserved.                                                                                                                         | REQ-021, REQ-036, REQ-037          |
| ^DD-14 | The development infrastructure follows filetree: uv, committed lock, pytest, Sphinx/MyST, Linux/Windows matrix, MIT and actual PDF verification.                                                                                                                                                          | REQ-038, REQ-039                   |
| ^DD-15 | Git tags are the authority for ChronVer, with a global release counter, setuptools-scm dynamic PEP 440 versions and immutable tags.                                                                                                                                                                       | REQ-039                            |
| ^DD-16 | Publication is restricted to exact validated tag artifacts after tests, using PyPI Trusted Publishing and a protected environment.                                                                                                                                                                        | REQ-039                            |
| ^DD-17 | The project dogfoods both filetree and Tracey. Filetree comes directly from its Git repository if unavailable on PyPI. Strict self-documentation HTML/PDF (Sphinx howto style, TinyTeX) with the release candidate is mandatory, not a replacement for tests.                                             | REQ-040                            |
| ^DD-18 | An explicit semantic compatibility matrix covers equivalent table syntax and directive fences through parameterized tests. The design uses native parsed structures for supported containers, glossary alternatives and Sphinx Design; unknown wrappers are not automatically item scopes.                | REQ-043, REQ-044                   |
| ^DD-19 | The Ports and Adapters design uses a shared format-independent core, definition-bearing MyST, embedded rST and CSV adapters with guarded write-back, and read-only graphical adapters. Spreadsheet support is excluded.                                                                                   | REQ-043, REQ-045, REQ-046, REQ-048 |
| ^DD-20 | Graphical source contents supply bare references only, never definitions, typed edges or edits; an authored caption or external trailing anchor may define the figure. Semantic extraction is separate from rendering and editing.                                                                        | REQ-046, REQ-047, REQ-048, REQ-049 |
| ^DD-21 | Discovery follows effective documentation inclusion for supported local resources. Physical occurrence and placement are tracked separately; each resource is parsed once with all owners, cache invalidation and provenance preserved. The embedded Draw.io model takes precedence over rendered SVG.    | REQ-045, REQ-047, REQ-048          |
| ^DD-22 | Native datatemplate-rendered document structures are read-only semantic inputs, with invocation and dependency provenance distinct from editable byte spans. Tracey-generated views remain excluded.                                                                                                      | REQ-050                            |

### Relationship-only table rows

DD-06 and DD-07 extend to REQ-053: the native table adapter uses existing controlled header recognition to collect the eligible first-cell subject occurrence separately from the row's structural owner. The same complete registry pass resolves this candidate and other explicit typed subjects. For typed cells only, an explicit row definition takes precedence, followed by a qualifying first-cell subject and then normal enclosing-scope behavior. A candidate that fails resolution must not silently fall back. The design reuses the canonical predicate, conflict, endpoint, deduplication and evidence pipeline, preserving subject, header and target source provenance and existing generic occurrence ownership. It neither creates a new structural scope nor infers a type from an ordinary column header. An unnumbered label is eligible as a subject only if recognized by the registry; numbered candidates are checked even for unknown families. The model stores the first-cell mention and native header position separately from target evidence. JSON exposes optional subject and header locations without changing generic ownership. Verification covers TST-41 across native table adapters.

### Multilingual engineering vocabulary

Under ADR-004 and DD-07, the design uses one canonical relationship vocabulary across English, German, French, Spanish and Italian. The existing types are extended with derivation, validation, mitigation, evaluation, evidence, result origin, justification, impact, problem addressing, defect correction, problem solving and issue resolution for general engineering and medical-device documentation. The language dictionaries contribute aliases to one validated registry, not independent relationship keys or a language-specific domain model. The types `fixes`, `solves` and `resolves` remain separate from one another and from `addresses`; where translations overlap, distinct controlled phrases avoid ambiguous aliases. The design reuses the same declaration matcher, table header recognition, canonical direction and evidence pipeline without a special issue-management or family model. Additive configuration supports further languages while preserving the existing family-constraint and conflict behavior. The vocabulary remains explicit and conservative: recognizing a phrase does not establish a successful test or regulatory conformity. Source-language phrase recognition is distinct from translated document output; no NLP or automatic translation is required. The applicable requirements and scenario are REQ-016, REQ-017, REQ-019 and TST-15.

### Evolution design decisions

The following decisions describe the agreed future architectural direction. They do not supersede the current release requirements or freeze candidate interfaces. See the [evolution strategy](09-evolution-strategy.md).

| ID     | Decision and rationale                                                                                                                        | Architecture decision |
| ------ | --------------------------------------------------------------------------------------------------------------------------------------------- | --------------------- |
| ^DD-23 | Explicit vocabulary types are collected before parsing; authored typed claims retain canonical direction and occurrence provenance.           | ADR-008, ADR-009      |
| ^DD-24 | Standalone evaluation reuses the versioned model export and distinguishes model validity from the result of an evaluation.                    | ADR-010               |
| ^DD-25 | Selection and evaluation are parameterized at the point of use via directives and CLI arguments, with shared vocabulary and semantics.        | ADR-008, ADR-011      |
| ^DD-26 | Derived reports and generated views remain outside authored semantic inputs and provide explicit trace coverage and failure outcomes.         | ADR-010, ADR-011      |

## 4. Architecture decision records

### ^ADR-001 — Structural scope rather than lexical fragments

Accepted. Previous definitions with paired exclamation marks and partial physical-line scopes made flexible authoring possible but tied semantics to wrapping and complicated association. Caret syntax with both boundary placements retains the useful conventions of knowledge-management tools while allowing row and section items. The decision rejects implicit forward attachment and retains selected detached backward rules. Consequence: two requirements within one paragraph need distinct structural blocks; editing whitespace must follow Markdown structure. See DD-01 and DD-02.

### ^ADR-002 — Family equivalence is not identity equivalence

Accepted. Exact case-sensitive references avoid accidental semantic aliasing. Delimiter normalization is only for family number spaces. For example, `REQ-001` and `REQ_001` differ lexically but cannot both occupy family REQ slot 1. A singleton REQ is distinct from the numbered family key REQ. Similarity suggestions are advisory. See DD-03, DD-04 and DD-08. Preserving internal segment boundaries and distinguishing family kinds was proposed as a refinement; carried into this baseline explicitly for review.

### ^ADR-003 — Git-based distributed inventory

Accepted. Earlier designs deferred external traceability or considered separate inventory Git branches mirroring source branches. Directory snapshots allow one consistent repository view, different source branch names and release branches with no merges back to main. Matching snapshot has exclusive precedence, then default snapshot only if matching snapshot absent. A deleted item does not silently reappear. A single optional URL replaces configurable inventory type/protocol/project/branch/mode. There is no central number reservation service; the design accepts independent branch allocation conflicts and diagnoses them when observable. See DD-11 and DD-12.

### ^ADR-004 — Explicit semantic claims

Accepted. Containment, generic reference mentions, typed edges and verification evidence are independent. The decision requires explicit controlled relationship declarations and allows grammatical active/inverse directions and optional family signatures. It excludes NLP or AI inference. See DD-06 and DD-07.

### ^ADR-005 — Native Sphinx and dogfooding

Accepted. The design reuses native reference and builder machinery rather than injecting HTML or replacing Sphinx's documentation pipeline. Verification covers real PDF destinations. The project itself serves as a living corpus together with sphinx-filetree, with bootstrapping that does not rely on unimplemented Tracey features. See DD-09 and DD-17.

### ^ADR-006 — Format-independent semantics with source-format adapters

Accepted. Equivalent native document structures should not require multiple distinct semantic implementations, while CSV, embedded reStructuredText and diagram languages have different source representations and safe editing capabilities. The adopted approach is Ports and Adapters: a format-independent domain core owns grammar, exact identities, families, ownership, relationships, allocation planning, diagnostics and inventory. Adapters supply eligible structures, text, provenance, resource dependencies and, only where authorized, precise edits. The design reuses Sphinx/MyST/Docutils parsing rather than reimplementing native semantics. Full Excel support was considered and rejected (including read-only spreadsheet discovery) to avoid additional format and preservation complexity. See DD-18, DD-19 and DD-21.

### ^ADR-007 — Graphical sources are read-only and reference-only

Accepted. **Context:** architectural drawings are essential consumers of engineering item IDs. An SVG or diagram source can contain structured labels, an editable model and generated rendering; editing or defining items within these resources would introduce format-specific item scopes, allocation, synchronization and preservation hazards (notably compressed Draw.io and editable SVG containing duplicate representations). **Decision:** Tracey recognizes eligible bare references in incorporated embedded/external PlantUML, Mermaid, SVG, Draw.io and Draw.io SVG. These graphical sources never define items, yield typed edges or trigger allocation. Tracey never modifies graphical source, including embedded diagram bodies. Ordinary listing/math/raw contexts remain protected. The authored figure caption or eligible detached trailing anchor may still define the enclosing figure; each graphical reference belongs to that figure or the nearest identified enclosing document scope. **Alternatives rejected:** full graphical authoring and write-back; ignoring graphical content; inferring relationships from diagram topology. **Consequences:** diagrams consume existing IDs, preserve native rendering and original bytes, support generic traceability with source and placement provenance, and can be reused without duplicating definitions. Embedded Draw.io models are authoritative over duplicate SVG text; no element-level hyperlink or graphical source regeneration is required. Existing rendered document/figure destinations and generated views remain available. See DD-20, DD-21, REQ-045–REQ-049.

### ^ADR-008 — Discovery and local parameterization over global configuration

Accepted as architectural direction for evolution. **Context:** requiring teams to pre-register item families, relationship types or every report duplicates knowledge and burdens ordinary authors. **Decision:** The design prefers deterministic discovery from explicit authored information, then reuse Sphinx/Git/environment information, then local directive or CLI parameters. Global configuration is introduced only when these cannot supply the needed information. **Alternatives:** mandatory project schemas and centralized report definitions, or uncontrolled inference. **Consequences:** ordinary documents remain portable; optional advanced reports can be requested without changing unrelated documents. Interfaces need clear defaults, discovery rules and diagnostics. See DD-23 and DD-25.

### ^ADR-009 — Discover relationship types while preserving explicit semantic claims

Accepted as architectural direction for evolution, refined by ADR-020 for the resource-based vocabulary interface, extending rather than overturning ADR-004. **Context:** the existing controlled vocabulary is reliable but pre-registration of every additional type creates unnecessary configuration. **Decision:** The effective vocabulary is discovered from explicit vocabulary declarations; a typed edge is registered on its first valid authored claim, without a mandatory global type list. An eligible declaration must make the intended type and direction unambiguous; ordinary prose, bare references, unqualified table headings and graphical topology cannot establish typed claims. **Alternatives:** require all types in configuration; interpret arbitrary text using heuristics or AI. **Consequences:** an emergent model can grow with the documents, while the declaration grammar, canonical identity, inverse mapping, ambiguity diagnostics, external conflicts and incremental/parallel convergence require explicit design and verification. ADR-020 specifies the approved vocabulary resource interface. See DD-23.

### ^ADR-010 — Portable semantic model independent of presentation

Accepted as architectural direction for evolution. **Context:** coverage and other quality gates should not require rebuilding HTML or PDF or reextracting the source for every threshold. **Decision:** The design retains one authoritative derived model, exposes it through the versioned machine-readable export (JSON), and allows an independent reader to evaluate that report without invoking Sphinx or accessing a new inventory. The export provides explicit validity, completeness and provenance, and is not an editable engineering database. **Alternatives:** couple evaluation to a document builder or maintain separate semantic extraction/report databases. **Consequences:** one snapshot can serve multiple evaluations and integrations; version compatibility and partial-data policies require design, and access to exported scoped content needs appropriate handling. Generated views remain outside semantic discovery. SARIF diagnostics, evaluation-result encodings and CLI status codes are candidate interfaces. See DD-24 and DD-26.

### ^ADR-011 — One analysis engine with multiple presentation and evaluation ports

Approved for Release 1. **Context:** independently implementing queries in a report reader, each Sphinx directive and future visualization would risk inconsistent trace and coverage results. **Decision:** A shared builder-independent analysis layer contains item selection, direct and multi-hop graph analysis, coverage calculations and quality criteria, exposed through locally parameterized CLI and Sphinx directive ports. Presentation-specific options remain in their ports. **Alternatives:** independent analyses per view or mandatory global configuration for all reports and limits. **Consequences:** common vocabulary and results across machines and documents; query semantics, direction, empty selections, error/exit outcomes and backward compatibility must be specified and tested. Trace coverage is not verification execution success; paths and generated displays never create authored edges. See DD-25 and DD-26.

The shared analysis contract traverses existing canonical edges in the selected direction and within the selected hop limit, relationship types and project scope. The CLI, locally parameterized Sphinx views and HTML explorer expose equivalent selection and results over the same snapshot. The analysis tracks visited items/depth to terminate cyclic paths. It preserves edge direction, type and provenance in explanatory path witnesses, deduplicates results and reports incomplete inventories instead of asserting complete coverage. A reverse traversal does not alter canonical edge direction. No derived path becomes a stored or published edge. Exact query syntax and deterministic path selection are elaborated in WP-13.

### ^ADR-012 — CLI-first automation and Typer as the preferred CLI technology

Accepted design direction, 2026-12-27. **Context:** Tracey already derives a builder-independent engineering knowledge graph and exports versioned JSON. Humans, CI jobs, shell scripts and AI agents need access to that information. HermesBaby implements its command-line interface using [Typer](https://github.com/hermesbaby/hermesbaby/blob/main/src/hermesbaby/__main__.py) (see also its [package dependencies](https://github.com/hermesbaby/hermesbaby/blob/main/pyproject.toml)). The recovered Tracey allocation CLI used Python's argparse before WP-13.

**Decision:** The design favors a single, self-describing command-line interface as the common automation and knowledge-graph access surface for all consumers, including AI agents. Typer is preferred for Tracey's CLI development, with migration of the existing argparse front end when the CLI evolves, subject to dependency compatibility and regression verification. The design reuses the interface technology and command-group conventions of HermesBaby, not the HermesBaby package itself. A thin adapter around independent domain operations handles argument parsing and presentation. Explicit command arguments and useful defaults take precedence over separate configuration for each consumer. Read-only inspection of an existing model export should not require a Sphinx rebuild, source edits, inventory publication or a new server. The CLI provides documented, versioned machine-readable output, stable diagnostic codes and meaningful exit statuses. When a machine-readable format is selected, result output on stdout remains separate from diagnostics on stderr.

**Alternatives considered:** retain argparse indefinitely (minimal dependency cost, but less consistent with HermesBaby); implement a separate Model Context Protocol (MCP) server (another interface, dependency, lifecycle and test surface without a demonstrated requirement). Rejected as the default architecture: duplicating commands or semantic logic in an agent-specific integration. A native MCP server is not planned or required; a future demonstrated interoperability need would require a separate architectural decision. AI agents with terminal access can invoke the same CLI as human engineers and CI.

**Consequences:** The framework migration preserves the existing public allocation command, options, exit semantics, source-safety checks and dry-run behavior. Implementation requires a selected and locked mutually compatible Typer version, rather than blindly copying HermesBaby's version range. Verification uses Typer's CLI testing facilities and actual installed-package subprocess tests on the supported platforms. WP-13 specifies and implements the independent validation, query and check commands below. See REQ-012, REQ-025, REQ-038 and OD-08.

### Shared analysis query and evaluation contract

The engine consumes validated TIF rather than Sphinx nodes (REQ-061–REQ-063; DD-24–DD-26). Identity is the tuple of project and exact identifier. The query creates a filtered adjacency map from canonical direct edges, including reverse arcs only when requested. A breadth-first search per selected source records one shortest path per target; deterministic ordering by qualified endpoint, type and traversal direction breaks ties. The visited set includes the start, excluding reflexive coverage and guaranteeing termination for cycles. A maximum depth of zero means unbounded; the default is one. Source and target family/identity selection and traversal project restrictions are independent; source and target need not be adjacent. Quality evaluation uses exact integer arithmetic for percentage thresholds; an empty selection or insufficient completeness is indeterminate, never a successful percentage. The public JSON result has `schemaVersion: "1.0"`, qualified identities, direct edge steps, covered/uncovered lists, numerator/denominator and status. Query may inspect known results from valid but incomplete TIF; check requires complete valid export. Orphans use incidence, not transitive reachability.

The Typer adapter retains the existing allocation parser interface and maps validated arguments to the engine. A native `tracey-report` directive stores only local query options, renders shared results at write time, and can request a minimum coverage gate. It emits ordinary native tables/links, not new semantic input. Existing direct views retain their earlier APIs. No new mandatory project configuration is introduced.

### HTML explorer contract

The `tracey-explorer` directive (REQ-066, REQ-067; DD-25, DD-26) uses the same reference-only export as a report and carries only local initial view and filter options. HTML output embeds inert JSON and packaged JavaScript/CSS, without fetching a neighboring JSON file or loading external resources. One snapshot is shared by explorer instances in the same page. Each instance has independent transient state. The browser uses DOM text nodes for all model text and validated native links for navigation. The Python exporter supplies resolved destinations relative to each containing HTML page, plus normalized family metadata. Non-HTML builders remove the view node. The pure browser traversal port consumes already resolved canonical edges, performs only deterministic filtered breadth-first search, and is verified against the Python analysis with the same TIF fixtures. No browser-side parser or engineering acceptance gate is introduced. Matrix cells represent direct edges; a separate path report enables multi-hop exploration.

### ^ADR-013 — One engineering model, multiple localized presentations

Accepted, 2026-12-27. **Context:** HermesBaby uses native Sphinx gettext catalogs and language-specific builds. Translating an engineering assertion must not create another item or change its identity, scope, direction, coverage or source provenance.

**Decision:** The design collects semantics from the authoritative authored document before Sphinx localization. Rendering and destination resolution follow localization. Catalogs are presentation-only, never sources of definitions or allocation edits. The design reuses Sphinx language and locale settings instead of adding mandatory Tracey configuration. Localized labels, descriptions and destination URIs may differ; canonical keys and graph remain unchanged. One inventory identity is preserved per project and source branch, with language-specific presentation metadata associated with the same source revision. The requested output-language destination takes precedence over the authoritative source-language destination; branch selection never changes. Gettext extraction must not publish inventory changes. Tracey diagnoses altered/missing/introduced ID tokens in catalogs and does not silently infer claims from translated text.

**Alternatives rejected:** extracting semantics independently from each localized doctree; making a separate inventory project per language; last-language-built wins for links. These permit inconsistent coverage and unstable navigation.

**Consequences:** the Collector precedes native Sphinx Locale (priority 20); presentation-only transforms immediately before and after Locale compare exact identifier-token multisets per translated message, distinguishing caret definitions and ordinary references while excluding protected literals and links. Bare words are recognized using the effective registry and numbered families, case-insensitively for diagnostic detection only. The diagnostics are logged at the authored message location and do not enter the authoritative TIF model or allocation. The source language comes from the original Sphinx configuration before output overrides, including the authored HermesBaby DOC__LANGUAGE setting; projects calculating output language themselves may optionally specify `tracey_source_language`. Inventory publication recomputes the merge after each fetch and retries normal fast-forward pushes. A matching authored revision and matching selected external inputs permit only destination reconciliation; different URI claims for the same language/builder or conflicting semantic data for identical inputs are rejected. A changed authored revision or changed selected external input revision is a new effective semantic revision and replaces earlier destination metadata without mixing revisions. When the requested language is absent, only the authored language is a fallback; legacy data has one unspecified-language URI. Native integration with HermesBaby uses mutually compatible dependency ranges, not a second semantic parser or a runtime HermesBaby dependency. When MyST-NB owns the Markdown suffix, its cooperative parser delegation selects Tracey for standard Markdown and translated messages; actual notebook processing remains native and notebook contents are not an additional semantic input in this release. See REQ-051 and TST-39.

### ^ADR-014 — Independent Tracey Interchange Format

Accepted architectural direction, 2026-12-27. **Context:** local reports and distributed snapshots need a stable, tool-independent contract. **Decision:** The proposed Tracey Interchange Format is specified as UTF-8 JSON using the .tracey.json suffix, version-specific public immutable JSON Schema Draft 2020-12 and an offline schema copy. Schema version is independent of package version. The design reuses relevant SARIF location/provenance semantics, OSLC engineering concepts and SLSA build concepts without subclassing SARIF or claiming standards conformance. Actual SARIF diagnostics are offered separately; ReqIF/ATX adapters remain candidates. **Consequences:** independent schema and semantic validation, explicit compatibility and no application-specific database. See ADR-010 and the [interchange concept](11-tracey-interchange-format.md).

### ^ADR-015 — Revision-specific source scope references

Accepted architectural direction. **Context:** scope kind and start line alone cannot recover the information chunk. **Decision:** Persistent item identity is separate from physical source and build identity. The design uses immutable source revision, repository-relative path, one-based exact half-open line/column ranges and byte offsets/length when determinable; it permits ordered fragments and explicit generated/dirty/unavailable provenance. The marker is distinct from scope extent. Git/SARIF metadata is reused without fabricated coordinates. **Consequences:** clarify column encoding, multiple sources, range extraction and physical-byte verification before implementation; uncommitted sources cannot be reported as committed. See ADR-001 and ADR-006.

### ^ADR-016 — Reference content by default; embed only by request

Accepted architectural direction. **Context:** offline consumers may need actual text; distributing every scope replicates information and creates confidentiality risks. **Decision:** one schema with reference-only default and explicit content-inclusive export, preserving original format and text as native JSON strings, not Base64; retain source references and semantic equivalence. Generated content is explicitly marked. **Consequences:** define lossless extraction, availability and a privacy-conscious automatic publication projection; optional content digests require a defined byte/framing contract. The authored source remains authoritative.

### ^ADR-017 — Separate build provenance from semantic identity

Accepted architectural direction. **Context:** a source revision can have multiple builds; execution metadata must not destabilize semantics. **Decision:** The design discovers project/source, CI invocation, toolchain and timestamps automatically where available. Execution metadata is separate from semantic equivalence, and missing fields are never fabricated or secrets leaked. The approach aligns with SLSA and in-toto where appropriate without implying an attestation. **Consequences:** test reproducibility independently of run-specific data; an optional semantic digest requires canonicalization.

### ^ADR-018 — Unify local export and shared Git inventory

Accepted architectural direction extending ADR-003. **Context:** the former tracey.json export and snapshot.json inventory duplicated serialization contracts and lacked distributed relationship information. **Decision:** The independent interchange format serves local exports and reference-only project/branch inventory snapshots. The design preserves exclusive matching-branch/default-branch fallback, committed validated publication, offline and concurrency safeguards and one project identity across localized presentations. Authoritative local facts and edge evidence remain intact; distributed backlinks are derived rather than republishing imported definitions. **Consequences:** specify migration, legacy compatibility, publication projection, incomplete-model semantics and language metadata merge before changing current behavior; no new content publication by default.

### ^ADR-019 — Independent structural and semantic interchange validation

Accepted architectural direction. **Context:** structural validity does not establish graph, provenance or scope consistency. **Decision:** TIF validation uses its versioned JSON Schema plus a standalone semantic validator on the same core model. It exposes meaningful diagnostics through the CLI and an optional SARIF export. Input is untrusted data, and resource retrieval remains explicit. **Consequences:** define compatibility, completeness and failed-validation status; require independent schema and cross-project semantic acceptance fixtures. See ADR-011 and ADR-012.

### ^ADR-020 — One declarative relationship vocabulary for built-in and authored types

Accepted, 2026-12-28 (WP-14). **Context:** The built-in relationship vocabulary was maintained in Python language packs, while additional types required configuration. ADR-008 and ADR-009 prefer explicit semantic declarations to uncontrolled inference. Separate formats for built-in and authored vocabulary duplicate canonicalization, language handling, direction and validation rules.

**Decision:** One declarative YAML model represents built-in and project relationship definitions. A packaged resource is the authoritative source of the built-in relationship vocabulary. A versioned JSON Schema Draft 2020-12 governs structural validation; a shared semantic normalizer and validator enforce alias and direction consistency. The optional Sphinx setting `tracey_vocabulary` accepts a Boolean `builtin` (default true), `files` (default empty list of paths relative to the Sphinx configuration directory), and `inline` (default empty YAML string). The built-in resource needs no configuration and can be excluded completely. Existing `tracey_relationships` dictionaries remain compatible through the shared semantic validator. Conjunctions remain independently configured; generic references remain reserved.

Vocabulary is declared independently of Markdown content. This decision refines ADR-009: discover the effective set of explicitly declared vocabulary types before parsing documents, and register actual relationship claims only on eligible authored occurrences. No automatic discovery from arbitrary prose or table headings, no Markdown frontmatter vocabulary, no mandatory catalog and no magical filename tokens. A vocabulary declaration is not an item, occurrence or edge.

A project configuration can select independent resources and inline definitions:

~~~python
tracey_vocabulary = {
    "builtin": False,
    "files": ["vocabulary/systems.yaml"],
    "inline": """
relationships: supports
""",
}
~~~

The packaged and custom resources share the same root structure without a Markdown-specific namespace. The following illustrates a custom resource:

~~~yaml
schemaVersion: "1.0"
relationships:
  supports:
    forward:
      en: [supports, provides support for]
      de: unterstützt
    inverse:
      en: is supported by
      de: wird unterstützt durch
    families:
      - source: [REQ, DESIGN]
        target: STK
      - source: TST
        target: REQ
~~~

A scalar type, sequence of types or null-valued mapping entry supplies its key as a default forward predicate. A mapping with no forward entry also supplies that default; explicit forward entries do not implicitly add the key. Predicates accept scalar, sequence or language-code mapping; language annotations never filter recognition by output language. Optional family entries describe the Cartesian product of canonical source and target selections, not grammatical subject and object. Separate entries express separate allowed pairs. A neutral predicate requires exactly one permitted orientation. Restrictions do not create families or change identity discovery. Aliases consolidate additively; identical family restrictions consolidate, while differing explicit restrictions for the same key are an error. Missing restrictions contribute no override. Conflicting normalized aliases are errors, never last-resource-wins.

**Alternatives considered:** hard-coded language packs and a separate frontmatter schema (duplication and drift); document frontmatter (coupled vocabulary scope, order and incremental discovery); magic built-in token mixed with paths (ambiguous); arbitrary prose inference (incompatible with explicit claims). Dedicated files and an inline YAML string use the same schema; the existing Python configuration is retained for compatibility, not a second new authoring format.

**Consequences:** Migration preserves all existing aliases, types, directions and conjunctions by default. Safe YAML loading rejects duplicate keys, aliases, unsafe tags and invalid structures; schema resolution is local. The vocabulary is prepared before source collection; effective changes invalidate cached documents. Resource ordering does not resolve semantic conflicts. Missing or invalid resources emit a model-invalid configuration diagnostic; disabled defaults are not silently restored. Files used to publish an inventory must be committed with the source revision. Verify vocabulary regression, schema and package resources, compatibility, incremental and parallel builds, and directed constraints. See REQ-019, REQ-064, TST-51, ADR-004, ADR-008, ADR-009, ADR-013 and DD-23.

### ^ADR-021 — Domain semantics as optional reusable vocabulary resources

Accepted. **Context:** Domain-specific engineering terminology and permitted family pairs differ, while the Tracey engine remains domain-independent. **Decision:** Maintain copyable, optional YAML examples in `examples/vocabularies/` following ADR-020. Each module owns distinct relationship definitions and can be selected in combination with the built-in resource. Family names are illustrative conventions, not a configured identity catalogue. The binder illustrates the canonical source-to-target pairs using native PlantUML class diagrams and includes the actual YAML source. **Alternatives:** hard-code industry metamodels or activate one monolithic profile; both couple the engine to a domain and impede tailoring. **Consequences:** examples require schema, composition and diagram consistency tests; explicit family restrictions apply to all aliases of the canonical type. Vocabulary and compliance criteria remain separate; no standard compliance is implied. See REQ-065, TST-52 and [domain-specific vocabularies](13-domain-vocabularies.md).

### ^ADR-022 — Tracey-specific directive namespace

Accepted, 2026-12-28. **Context:** Sphinx directives share a registration namespace. Directive names need to be recognizable, discoverable and unlikely to collide with other extensions. **Decision:** All Tracey directives use the `tracey-` prefix, consistent with the `tracey_` configuration namespace and `tracey` builder name. Item identifiers, families, relationship vocabulary and natural-language authoring remain independent of the product namespace. **Alternatives:** Unprefixed names or a generic traceability prefix are less distinctive and increase the risk of namespace collisions. **Consequences:** Each public directive has a single, recognizable name identifying its providing extension. This convention applies to all Tracey directives regardless of their function or supported output builders. See REQ-023 and TST-20.

### ^ADR-023 — Federated consumption and a single publication inventory

Accepted architectural direction for REQ-068 in G3b, 2026-12-28; implemented and verified in WP-20. **Context:** The Engineering Handbook may be shared by independent projects without depending on their specifications. A consumer may also import a private company inventory or a supplier inventory. A single shared Git repository couples ownership, authorization and publication lifecycles. **Decision:** Compose independently synchronized, explicitly selected inventories into one effective read model and designate at most one repository as the publication target. Expose one configuration setting with a scalar shorthand for one read/write inventory, a sequence shorthand for read-only federation, and a mapping for explicit consumption and optional publication. Normalize these forms into one internal read set and optional write destination. Use the existing Git/TIF adapter and snapshot-selection policy for each input; introduce a federation coordinator rather than separate semantic engines. **Alternatives:** One shared repository for all participants couples permissions; unrestricted publication to every configured inventory risks leakage; selecting a publication destination by list position creates an implicit, order-sensitive write permission; separate settings add configuration surface without improving the normalized model; automatic traversal of upstream inventories creates implicit dependencies and access attempts. **Consequences:** Inputs can be read-only and independently unavailable, and a handbook can publish without importing downstream specifications. As with the present model, reverse analysis is possible only over the data explicitly available to the consumer. Exact identity, local-fact publication and fail-closed validation remain essential. TST-54 defines acceptance.

### ^ADR-024 — VCS-style inventory storage reference selection

Accepted, 2026-12-28; implemented and verified in WP-20. **Context:** A project may store its inventory on an orphan branch of the same Git repository as its source documents. Other users may need to consume a frozen baseline. The storage reference is not the source branch carried by an individual snapshot.

**Decision:** Extend locator strings with the familiar [pip VCS URL](https://pip.pypa.io/en/stable/topics/vcs-support/) separator `@`, after the repository URL path, not in the authority. Accept optional `git+` prefixes for supported Git transport URLs. Preserve the existing string, list and mapping permission forms. With no suffix, discover the default branch. A bare suffix designates a branch; normalize it with the explicit `refs/heads/` form. Only explicit `refs/tags/` and full 40- or 64-digit hexadecimal commit selectors pin a read-only input; there is no branch/tag guessing. Use `file://` or `git+file://` for selected local repository paths; plain filesystem paths remain literal. SSH user information and scp-style host separators are not revision delimiters. Percent-encoded URL path characters are not delimiters. Reject invalid or ambiguous selectors, remote helper syntax, and a tag/commit in a scalar write form or mapping publication field before any repository access.

**Alternatives:** Nested locator mappings add another configuration grammar; a colon conflicts with transport, port and scp syntax; separate configuration variables cannot naturally associate each reference with its inventory; implicit tag/branch fallback makes the write destination ambiguous. A separate inventory repository remains supported but is not mandatory.

**Consequences:** Normalize the transport URL and reference independently; cache and credential-free input identity include the canonical selector. For a requested branch or tag, fetch only its exact ref; for a commit, fetch that exact object if the server allows it and verify its type and identity. Tag objects are resolved to their commit. A missing explicit branch is a failure even on an empty repository: initialize an intended orphan branch administratively before configuring Tracey. Never fall back to the default branch or create an explicit missing storage branch. Existing default-branch empty-repository initialization remains unchanged. Push only the configured storage branch with a compare-and-swap guard on its fetched head, retaining unrelated tree contents and refs. A valid candidate has the exact fetched commit as its sole parent; use a lease for the expected ref solely to refuse deletion or concurrent change, never to permit a non-fast-forward overwrite. Include the requested selector and witnessed commit in local TIF-2 provenance; continue publishing the reference-only TIF-1 projection. See REQ-068 and TST-54.

### ^ADR-025 — Namespaced inventory snapshots

Accepted for Release 1 with WP-23. **Context:** A Git inventory may share a repository or storage branch with unrelated content. The generic `projects/` root does not identify ownership or distinguish generated snapshots from other project content.

**Decision:** Reserve `.tracey/snapshots/` as the fixed inventory namespace, with encoded project and source branch segments and the canonical `index.tracey.json` filename. Read and write only the specified snapshot paths in that namespace. Preserve unrelated repository entries, including siblings of `snapshots/` under `.tracey/`. The legacy `snapshot.json` format remains readable and migratable within the new namespace only.

**Alternatives:** A generic `projects/` root is ambiguous; a configurable root adds settings, compatibility obligations and inconsistent discovery. A dual-root reader introduces ambiguous precedence and potentially imports unrelated data. As no production release exists, the old root is not read or migrated automatically. Existing development inventories require explicit relocation or republication before adoption. No unrelated entries are removed.

**Consequences:** No change to encoding, branch selection, storage-ref configuration or TIF wire contracts. REQ-030 and TST-55 specify and verify the layout; WP-22 uses this namespace.

### Interchange contract refinements (WP-08)

The [normative TIF wire contract](11-tracey-interchange-format.md) refines ADR-014 through ADR-019 for REQ-054 through REQ-060. The schema is a package resource, with a value-level format/version discriminator and closed record shapes. Keep collection (physical byte witnesses, scope/placement/ownership), graph evaluation, interchange projection, structural and semantic validation, and publication as distinct components. WP-09 produces authoritative fragments and markers while retaining the legacy renderer/allocator contract. WP-10 consumes those facts and the existing semantic model rather than re-reading mutable sources or reconstructing a doctree. Schema and semantic validation are reusable outside Sphinx; no network, Git or Sphinx dependency is required to validate a TIF file structurally. Explicit source verification is a separate capability.

The inventory port filters authoritative local facts before serialization, keeps selected external version identities but not their facts, and validates the stricter publication profile. The read-first migration reuses existing segment encoding and preserves branch-before-format precedence; writer switch waits for WP-11 acceptance. Localized destinations merge independently for the same source revision, never alter identities/edges and never combine revisions. Use per-file exact digests independently of Git checkout state; compare Git tree bytes, not status heuristics. The schema verifier is a separately pinned independent tool, not a dependency of the production package. Runtime dependency choices and locking for WP-10 remain separate.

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

The [WP-1 parser and provenance probe](05-feasibility/01-02-09-parser-provenance.md) supports a per-instance MyST adapter: register a parser subclass, observe native inline rule decisions without consuming candidates, and convey logical spans through the native renderer. The adapter preserves the native file-level configuration and suppresses observations from generated substitution expansion. This is a version-sensitive candidate mechanism, not a frozen parser API; do not patch module globals or assume that a native doctree can reconstruct authored positions. Logical token identity and inline offset are separate from physical source range, source snapshot and inclusion instance. The adapter uses native structural ancestry and format-native substructure (e.g. row/cell ordinal), aligns physical source transformations and verifies exact original bytes. It fails closed on ambiguous or missing ranges. Scope parser must handle physical includes, Unicode and CRLF. Alternate leading/trailing placements map to the same structural span but retain distinct source anchor offsets. EXP-01, EXP-02 and EXP-09 remain open for complete protected contexts, scope precedence, version compatibility and rST/CSV provenance.

[WP-1 round 2](05-feasibility/01-02-09-adapter-followup.md) demonstrates why observations must survive native node reparenting: temporary inline render parents can be discarded by directive implementations. The parser instance tracks provisional observations and native child identities and reconciles them against surviving nodes before scope construction. Observations include directive invocation ancestry and physical source snapshot, not only native line hints. The adapter uses recognized native title roles and Sphinx Design component markers. It never infers identity for an arbitrary wrapper. Frame the adapter output as an authored observation: logical token and candidate range, native structural role, protected/generated classification, source/instance and invocation identity, and proven physical half-open byte range when available. Scope and registry resolution are separate; ambiguous association is diagnostic. A byte-range capability is independent of native render eligibility and mandatory before an allocator may edit.

A separate native Docutils observation port handles eval-rst: the tested instance-local Inliner.parse wrapper preserves native behavior and yields the authored title line where the title node points to the underline. The design avoids global patches and fragile subclass customization. For CSV carry the effective native dialect and decoded-character-to-physical-byte mapping (including synthesized escape/newline spans), validate against csv.reader and the native directive row/cell structure, and allow only contiguous exact replacements. Follow the same transformation-map approach for escaped Markdown pipe delimiters and native column padding/truncation. Current and alternate dependency stacks pass the selected round-2 probes, with version-specific table trimming and nested invocation offsets observed. Pin the current stack for initial development; preserve alternate compatibility tests without promising the complete intervening version range.

Sphinx Design validates grid-row children before the collector runs. At the end of the native nested parse, the adapter moves only a proven authored, valid, marker-only paragraph that immediately follows a grid item into that item as its final paragraph. It preserves its original source observation and annotates the detached boundary so the collector associates the entire preceding item rather than its last child. The mechanism uses the MyST renderer and the instance-local Docutils nested parse observation for embedded rST. It does not patch Sphinx Design, suppress its warnings, accept arbitrary text or move forward anchors. The output grid row retains only its native permitted children; the actual visible marker stays next to the identified content. A competing definition remains a conflict, and only the original source marker is eligible for allocation.

## 6. Algorithms and lifecycle

### 6.1 Discovery and resolution

1. Discovery follows Sphinx's native project inclusion/discovery semantics, including sphinx-filetree virtual documents without generating semantic items from them. It follows supported local include/table/diagram/figure and datatemplate dependencies transitively, excluding unused assets and generated outputs except eligible incorporated datatemplate content. It detects cycles, resolves paths relative to their actual inclusion context and tracks resource fingerprints and all placements.
2. Valid anchor candidates and structural scopes are parsed. Pending requests are collected but remain outside the completed identity index.
3. External snapshots are synchronized and selected, with the current local corpus distinguished from an old self-snapshot.
4. The exact ID dictionary, family keys and integer slot sets are constructed. Duplicate identities/slots and invalid scopes are rejected. The registry is frozen for recognition.
5. Eligible bare candidates are scanned with exact token boundaries. Exact matches or known families are classified, and unresolved known occurrences are retained. Unknown-family candidate similarity is a diagnostic only.
6. Occurrences are attributed to the innermost scope. Full eligible declarations (including complete controlled sentences within prose) are parsed after removing anchor tokens and structural markers; typed predicates/headers and canonical direction are applied in eligible authored text. Graphical occurrences create generic edges per placement owner only, never typed relationships.
7. The processing pipeline emits a deterministic model and deterministic diagnostics. Rendering uses native Sphinx cross-reference nodes where feasible. Unresolved targets appear visibly without invented destinations.

The refinement of DD-07 retains the existing complete-declaration matcher and registry rather than introducing a second vocabulary or NLP dependency. The algorithm derives eligible sentence spans from the format-native text and provenance stream, alongside existing line and cell candidates. The algorithm preserves token boundaries and protected regions, maps matched target/subject positions back to existing authored occurrences and deduplicates overlapping recognition paths. Sentence recognition remains separate from structural scope selection and canonical direction. The algorithm builds a paragraph text/offset map from the existing rows and mention records, with soft breaks represented by whitespace and protected objects by an opaque sentinel. Complete conservative sentence spans take precedence over non-overlapping legacy line declarations. Typed-column matching remains on the full cell. The algorithm maps subject/targets back to the same mention records, without rescanning or inventing occurrence provenance. The algorithm does not treat an arbitrary suffix of qualified prose as a declaration (REQ-016, REQ-052, TST-16, TST-40).

Family key for numbered `REQ_CAMERA.001` is (numbered, ["REQ","CAMERA"]); key for singleton `REQ` is (singleton,"REQ"). The maximal trailing decimal suffix gives integer slot, width and original spelling. Define separator punctuation boundaries using parsed source contexts. A dot/colon after bare ID may be prose punctuation; do not strip an internal separator or match a prefix within a longer valid candidate. Require an ASCII initial letter and at most 18 trailing decimal digits (including padding), consistently across definitions, references, imported identities and allocation. Keep the existing delimiter and family rules.

The [WP-2 mechanism probe](05-feasibility/03-04-link-allocation.md) supports explicit case-preserving target IDs and native pending-reference resolution using the original source document before LaTeX combines doctrees. Do not construct cross-document links late using the assembled document identity. This is partial evidence; native label collision checks, inventory, bookmark-safe heading references and full registry integration remain open.

### Datatemplates interoperability

For REQ-050, the adapter uses the native output of sphinxcontrib.datatemplates rather than implementing a second Jinja rendering or data-loading engine. The adapter captures the effective directive invocation and resulting parsed rST structures and feeds eligible observations into the shared core, with the same scope, identity, relation and destination rules. This explicit semantic-input origin remains separate from generated navigation, Tracey views and protected substitutions. Native nested diagram contexts remain reference-only. The adapter does not independently import data modules, execute templates, crawl data fields or interpret database contents. Test the extension's native CSV, JSON, YAML, XML, DBM, import-module and nodata directives (inline and external templates where supported). Native data-module execution remains the responsibility of the configured Sphinx extension, not Tracey. The adapter identifies local data, template and nested dependencies via native dependency tracking or a verified adapter and diagnoses unsupported provenance/invalidation rather than claiming stale results are valid. Provenance records the invocation and rendered logical position, plus available actual dependencies, without invented byte spans. The adapter does not reverse-map generated anchors into author data or template text. The adapter has no edit capability, even if a completed item participates fully in the registry. A pending ID receives an actionable unsupported-context diagnostic and blocks unsafe allocation. The adapter records the actual file of a module already loaded by the native extension and registers DBM companion files as dependencies. If the same observed module object has a changed file digest, it rejects its semantic observations and requires a fresh Sphinx process; it does not reload modules or silently certify cached results. EXP-12 determines the supported version range, reliable origin markers, dependency invalidation and extension order.

Implementation evidence: the current adapter observes MyST's native nested parse, not a second template render. The generated JSON provenance records invocation, data and template paths separately from the physical location; source columns and allocation spans are absent. When the native extension would use its process-global template loader, instantiate a builder-local Sphinx template bridge instead. Observe actual transitive named template loads through the builder-local native Jinja loader, temporarily bypassing its cache for the directive observation; this also tracks dynamically selected includes. Non-MyST nested parsing and loader-specific dependency invalidation remain open verification work. Graphical evidence stores normalized resource path, SHA-256, native locator, one-based label-text offset and a separate effective placement. For resource evidence without a physical text position, JSON line and column are null, rather than pretending XML/model labels have editable line coordinates. These implementation choices are partial evidence, not closure of the compatibility requirements.

### 6.2 Allocation

The allocation workflow begins with discovery of all definitions and recognized references, baseline validation and collection of zero-valued pending requests. Occupied numeric slots include valid selected external definitions and unresolved recognized references. Before ordering, the allocator resolves eligible pending paths within the project, including symlinks to an in-project physical file. It sorts requests by normalized project-relative physical path, then exact byte offset, not the spelling of a symlink alias. For each request, it allocates the highest occupied slot plus one (the only supported strategy) and reserves it in memory. Width is the maximum of existing, request and required widths. The 18-digit suffix bound is checked before any assignment is added. On exhaustion, the allocator raises allocation_exhausted with the family/location and rejects the entire plan, including dry-run and live-save, before reaching source replacement. Exact nonnumeric spelling and delimiters are preserved. The complete plan is revalidated. Pending CSV anchors are mapped through the actual CSV quoting/dialect into exact byte spans. The allocator verifies that reparsing produces only the intended semantic edits, including quoted multiline and escaped fields. An edit plan never includes a graphical resource, embedded graphical body, datatemplate-generated token, template or data source as reached through a datatemplate invocation. The allocator locks cooperating allocators across snapshot/plan/write, compares saved byte snapshots, rejects out-of-root unsafe symlinks, writes atomically per file and preserves unrelated bytes. It retains digests for every observed authored text source, including reference-only documents, includes and CSV files, native template inputs and read-only diagram dependencies acquired by the resource reader. It combines snapshots from the effective model without silently overwriting conflicting observations and validates all digests, destinations and exact replacements in dry-run as well as write mode. The persisted domain data version is incremented so older caches cannot omit reference-only snapshots. The next-ID view uses the same occupied-slot limit as the allocator: it displays Exhausted if no valid next suffix exists, retains the last completed ID and count, and does not emit a write error merely for displaying the valid exhausted state. On partial write, the allocator stops and reports completed paths; it does not claim multi-file atomicity. Unsaved editor changes and independent branches are inherent risks. Ordinary preview and release builds do not mutate sources; live auto-allocation is an explicit authoring workflow. Idempotence and watcher convergence are required.

### 6.3 Similarity

RapidFuzz (MIT) is the selected library. Similarity compares case-preserving exact identifiers and canonical numbered family shapes; case-folded comparison may aid warnings only. Edit distance including transpositions is a candidate metric. Near-definition warnings exclude nominal numeric-only variations in one family. For unresolved known-family occurrences, similarity ranks candidate corrections (including alternate delimiter spelling and padding). For unknown families, it compares only defensible identifier-shaped lexical candidates to known family shapes; these do not count as references or numeric reservations. Precision takes precedence over recall. Sorting and tie-breaking are stable by exact ID and source provenance, with a cap on suggestion count. Threshold, short-ID heuristics and workload performance must be determined empirically, not treated as semantic grammar. EXP-07.

### 6.4 Git inventory

Storage shape on the selected inventory branch or read-only commit (ADR-024, ADR-025):

~~~text
.tracey/
    snapshots/
        <encoded-project-key>/
            <encoded-source-branch>/
                index.tracey.json
~~~

Branch/project path segments use reversible safe encoding; slash-containing branches are not path traversal. The inventory derives project name from standard Sphinx project metadata and detects different source repository provenance reusing one project key. It derives the current branch and remote default branch via Git; detached CI checkouts must establish the actual source branch through trustworthy CI/Git context, or warn and avoid publication if ambiguous. The inventory adapter does not invent a branch. The TIF snapshot includes project metadata, branch/default branch, committed source revision, portable source repository provenance, exact exported identities, physical scope facts, authored occurrences, canonical relationships and destinations if known. Legacy snapshots in the new namespace remain readable during format migration but cannot establish full distributed evidence. Publication destinations should use native Sphinx publication settings such as html_baseurl where valid; absence is diagnosed when an external hyperlink is needed, not filled with a guessed host. Scope/content transclusion is not promised.

The inventory adapter synchronizes automatically from validated cache/remote. It selects a match by source branch name, then default branch per project. It never merges item sets across snapshots. On failure it uses the cache and marks stale/unavailable state. Publishing uses a complete validated, clean committed source snapshot, not dirty local text. Ordinary builds are source-read-only; automatic inventory publication is a separate external side effect when configured and eligibility holds. An invalid build never publishes. Publication uses atomic Git commits against the fetched inventory head. The adapter re-fetches, detects competing changes to the same project/branch, merges unrelated updates safely and never force-pushes. It rejects stale source revision overwrites; if ancestry cannot be safely established, it diagnoses rather than guesses. Failure preserves the previous valid snapshot. Retry policy, credential handling, cache location/revision and schema migration require EXP-06. Publication does not send source contents beyond the necessary inventory fields.

(planned-inventory-federation-wp-20)=

#### Inventory federation (WP-20)

The following design elaborates ADR-023 and defines the configuration interface. One setting, `tracey_inventory`, replaces the URL-specific setting. The value determines explicit consumption and publication permissions as follows.

Single shared inventory (consume and publish):

~~~python
tracey_inventory = "https://git.example/product-inventory.git"
~~~

Read-only federation (consume, never publish, even with one list element):

~~~python
tracey_inventory = [
    "https://git.example/handbook-inventory.git",
    "https://git.example/supplier-inventory.git",
]
~~~

Explicit publication and additional consumption-only sources:

~~~python
tracey_inventory = {
    "publish": "https://git.example/product-inventory.git",
    "consume": [
        "https://git.example/handbook-inventory.git",
        "https://git.example/supplier-inventory.git",
    ],
}
~~~

A mapping may omit either key; an omitted `publish` means no publication, and an omitted `consume` means no additional read-only inputs. The publication destination always contributes to the read model, so a mapping with only `publish` is equivalent to the scalar shorthand. A mapping with only `consume` is equivalent to the list shorthand. The default empty string, empty list and empty mapping disable inventory operations; so does a mapping with an empty `consume` and no `publish`. The supported forms are a string, a list of strings or a dictionary with only the two named keys. Any locator in a nonempty form must be a nonblank string containing an eligible Git URL or local repository path. A supplied `publish` must be a nonblank string, not an empty string, list or null. A supplied `consume` must be a list of valid strings. Other types and unknown keys are invalid.

Normalize configuration into a read set of validated locators and one optional write locator. A pure configuration component first validates the supported string, list and dictionary shapes and built-in Git transport or local-path syntax; relative paths resolve from the project configuration directory, and duplicate normalized locators are removed. A locator containing control bytes, an option-like leading hyphen, a malformed transport URL or an explicit external Git remote helper is invalid. The subsequent repository synchronization resolves remote identities; configuration normalization itself does not contact Git. Error details must not include supplied locator secrets. The scalar creates both; the list creates only the read set; the mapping creates the union of explicitly consumed locators and the optional publication locator. Deduplicate repeated locators, including the publication locator repeated in `consume`, without changing the designated write destination. List order never chooses a publication target or resolves identity conflicts. Validate the full shape and locators before contacting any repository, reporting invalid configuration without fetching or publishing, rather than silently accepting a subset. Resolve repository identities while synchronizing and retain the existing snapshot conflict policy. No input form grants write access beyond its designated publication repository; actual Git authorization and the existing publication eligibility checks still apply.

The implementation before WP-20 used `tracey_inventory_url`; the Release 1 interface uses `tracey_inventory` instead. Because there is no published production release, the implementation does not maintain a second read/write configuration alias. Detect explicitly supplied obsolete settings during configuration validation and report an invalid-configuration diagnostic with the replacement name, without synchronizing, allocating from external data or publishing. Do not silently interpret the obsolete setting as disabled or combine the two settings. Migrate the existing tests, examples and dependent configurations to the scalar shorthand, retaining independent obsolete-setting negative controls. Storage-ref selection and read-only revision pinning follow ADR-024.

~~~text
  Handbook inventory       Supplier inventory
           |                       |
           +---- read-only --------+
                       |
             Federation coordinator <--> Product inventory
                       |                  (read and publish)
                  Effective model
                       |
              Local source collection
~~~

Storage-ref examples (ADR-024), including a product consuming the handbook's orphan branch and publishing to its own:

~~~python
tracey_inventory = {
    "publish": "https://github.com/hermesbaby/sphinx-tracey.git@inventory",
    "consume": [
        "git+https://github.com/hermesbaby/engineering-handbook.git@inventory",
        "https://git.example/supplier.git@refs/tags/v1.0",
    ],
}
~~~

The federation coordinator obtains an isolated cache and validated inventory revision for each configured source. It applies the existing matching-branch/default-branch selection within each repository and never falls back for an individual missing item. Identical authoritative snapshots of the same project/branch/revision and semantic content can be deduplicated while retaining all input provenance; reordering set-like TIF records does not constitute a conflict, whereas differing destination records or ordered scope fragments are not identical; conflicting selected snapshots of one project identity are diagnosed rather than merged or resolved by ordering. Different projects with identical full identifiers or competing numbered-family slots are conflicts under the existing registry rules. No project-qualified authoring syntax or transitive upstream discovery is introduced by this design.

The coordinator assembles one deterministic effective model before collection and allocation. Changes to the configured source set, selected inventory revisions, branch selections or availability invalidate the affected cached model; clean, incremental and parallel builds must agree. Each input retains its own validation and freshness state, including stale-cache use. In federated mode, incomplete or invalid external evidence does not establish a successful global quality gate or safe global allocation/publication; local-only diagnostics and previews remain possible. The single-string configuration retains the existing single-inventory behavior. No external reference may cause an implicit fetch from an unconfigured repository.

The publication adapter accepts an explicit destination and the validated authoritative-local TIF projection only. Never invoke a write/push path against a consumption-only source, including on failure or retry. Imported definitions and edges are not republished. Authored local edges to external targets retain endpoint and source-revision provenance; published metadata can reveal identifiers, project identities and reference destinations, so a private consumer requires a suitably private destination. No credentials enter stored provenance, diagnostics or published data. Record each selected input's credential-free locator/identity, immutable inventory revision, selected source revision, branch and availability in the build evidence. The version-1 selected-project records do not represent immutable inventory revisions or individual input availability. The [TIF-2 local export contract](11-tracey-interchange-format.md#inventory-input-provenance-tif-2) adds explicit input provenance and references while retaining TIF-1 for privacy-preserving authoritative publication. Both versions use bundled schema and semantic validation. Do not fetch an upstream inventory merely because its identity is present in imported provenance.

For the Engineering Handbook example, the handbook publishes its own snapshot and configures no consumer imports. A product configures the handbook as consumption-only and can publish its own snapshot separately. The handbook build neither requests nor requires that product inventory. A separate analysis consumer may explicitly select both to derive backlinks, without modifying either source or creating reverse authored dependencies. Scoped implementation includes configuration, synchronization, registry composition, invalidation, allocation and publication safety; use isolated Git fixtures and meaningful cross-repository dogfooding as specified by TST-54.

### 6.5 Sphinx lifecycle

The extension uses native environment extension data, invalidation and merging mechanisms to collect a deterministic model across documents. EXP-11 validates a two-phase Sphinx lifecycle for SVG figures: document placements are collected and resolved dependency paths registered with env.note_dependency during doctree-read; per-document state is replaced on env-purge-doc and worker-owned records merged using env-merge-info. On the master at env-updated, the collector assembles sorted unique assets, extracts using a physical path/content fingerprint cache, and associates extraction output with all placements; export follows a successful build. The same asset is not separately extracted in every worker. For transitive resources, every resolved leaf dependency per consuming document is registered, a dependency/content fingerprint is required and removal/rename triggers invalidation; these extensions remain unverified. Stale model data differs from stale generated files: the probe removed the deleted document's model records but Sphinx left its old HTML file on disk. Production must verify/handle stale affected outputs, not rely on native output deletion. The lifecycle tracks affected references, generated views, label destinations, resource dependency graph (including removed/changed/reused figures and CSV) and external selected snapshot fingerprint. Extraction is cached by source identity/content and adapter; separate placement ownership is associated at model assembly. Physical source changes are tracked even if the referencing document is unchanged. Add/move/delete/rename and config change invalidate affected outputs; verification compares clean/parallel/incremental model, emitted diagnostics and actual output. The lifecycle rejects builder-dependent semantics and preserves native numbering, toctree behavior and builder-specific formatting. It uses a collision-checked native label mapping and independent internal anchor namespace that distinguishes case reliably, even where builder slugs normalize characters. HTML and PDF link destinations must be tested, including heading links, ToC/bookmark restrictions and native label collisions.

### 6.6 Graphical reference extraction and navigation

Graphical adapters use format-specific parsers or constrained lexical extraction for eligible authored text, rather than a global regex over diagram code or XML. EXP-10 demonstrates an XML/codec prototype with case-sensitive bare reference detection in visible text, Draw.io page/object native locators and local diagram include rejection controls. The fixture-specific PlantUML/Mermaid recognizers are disposable probes, never complete language parsers. Production adapters need complete supported label grammar or reliable parser-backed source spans, including multiline/escaped labels, local includes, lexical maximality and protected spans; they diagnose recognized unsupported forms. Compressed Draw.io extraction uses XML with DTD/entity expansion disabled, size-bounded Base64/raw DEFLATE and URL decoding, followed by parsing the logical mxGraphModel. SVG extraction reconstructs text runs across tspan nodes and distinguishes foreignObject from equivalent switch fallback text; for editable SVG, only the model is read when present. Format-native locators are unique even for repeated references in the same label (within-label position). The fixture limits are not release security thresholds. PlantUML/Mermaid extraction inspects visible labels and notes, not aliases, directives or generated graph labels. Supported local diagram source includes are resolved without executing arbitrary scripts or fetching remote dependencies. SVG parsing handles text and supported formatted text nodes safely, not geometric paths, internal attributes or links. Draw.io extraction decodes validated compressed/uncompressed pages with bounded expansion, reads literal object labels and retains stable native page/object locators. For editable SVG, the adapter detects the embedded model regardless of filename and extracts only that model; fallback to plain SVG occurs only when no model exists. Equivalent text across SVG fallback graphics is not repeated. The adapters reject malformed or unsafe resources with precise provenance. Extraction occurs once per physical source version, followed by association of eligible reference occurrences with figure/document placements, preserving distinct owners. Caret candidates in figure text are not recovered as bare references. Graphical sources are never mutated, including in live allocation. Traceability views/JSON list resolved references and provenance; standard native figure/owner destinations support navigation without altering rendered images. Graphical element-level clickable output is not required for release.

### 6.7 Evidence and remaining detailed-design gates (EXP-01, EXP-02, EXP-09–EXP-11)

The [experimental record](05-feasibility/09-11-source-adapters.md) establishes the above implementation directions on Python 3.12.16, Sphinx 9.1.1, MyST 5.2.0, Docutils 0.22.4 and sphinx-design 0.8.0 on Linux. It is not proof of the complete public compatibility matrix.

- Native table structure is proven in seven representative table variants, not complete source-span or Tracey scope/relationship/allocator parity.
- MyST 5.2 treats backtick eval-rst specially; a colon-fenced eval-rst emits an unknown directive warning. Preserve native behavior; the recommended release interpretation is equivalence only where both fence forms are natively supported. The general fence-equivalence requirement is not silently narrowed: OD-11 records the needed resolution (backtick-only exception or additional explicit support approved by product owner).
- XML and compressed/uncompressed Draw.io extraction, authoritative embedded editable SVG model selection, bounded decoding and limited read-only label fixtures have been demonstrated; the bounded PlantUML/Mermaid lexical reader now handles quoted and multiline label statements, recognized unsupported syntax diagnostics and excludes inline-hidden SVG and logically hidden Draw.io layer content. Full native diagram-language and stylesheet evaluation are outside this subset; exact original source ranges remain open.
- Real incremental and parallel Sphinx HTML builds demonstrate shared SVG placement ownership, dependency-only invalidation, one extraction per physical asset/version, cache reuse, model purge and native figure destinations. Complete transitive dependency fingerprints, owner inheritance outside the caption, malformed-resource diagnostics, stale item output cleanup, actual PDF links and definition-bearing CSV/rST allocation integration remain open.
- Native LaTeX source generation passed in the initial EXP-09 run; PDF compilation was then blocked. The subsequent WP-1 TinyTeX rerun compiled the actual native seven-table PDF successfully. Tracey-specific PDF links and semantic parity remain unverified. Do not close OD-01, OD-02 or OD-11–OD-13 or mark acceptance tests passed on this partial evidence.
- WP-1 demonstrated native HTML byte parity in four ASCII/UTF-8 and LF/CRLF variants, 25 selected physical observation spans per variant, nine selected item scopes and twelve reference owners, plus ten positive/negative placement controls. Naive matching missed or ambiguously matched six ranges per variant; exact physical mapping and explicit generated-context protection are required. The fixture-specific aligner and lexical masks are not production implementations. Round 2 extends the evidence to two exact dependency stacks, 13 lexical groups, 20 pipe spans, 30 CSV exact edits, six real directive pending spans, 18 embedded-rST spans, and 20 specialized-scope spans per stack. It establishes candidate mechanisms, not production coverage or complete platform/version support.

### Performance implementation constraints

For REQ-042, the reference benchmark measures native clean and Tracey clean, unchanged and changed HTML builds on the same generated input, checks paired median ratios and absolute storage and RSS limits, and fails acceptance on invalid evidence or semantic divergence. Preserve the reference digest witnesses and use an explicit checked acceptance mode separate from exploratory profiling. Collect lexical candidate positions once per masked source line and group by exact spelling. Preserve the existing cursor fallback, protected syntax, repeated-mention multiplicity and independent physical byte witnesses. Use bounded, document-local indexes rather than a persistent global cache of authored text. Use measured phase costs to prioritize subsequent optimization; no optimization may weaken validation or provenance. UTF-8 physical byte offsets use an exact round-trip check and sparse multibyte offsets; other encodings retain the existing strict mapping. For an exact UTF-8 literal matched within one original physical line, derive coordinates directly from its verified column and byte span. Store candidate mention witnesses as a compact range tuple with shared path, digest, encoding and include-placement context; reconstruct the full range only for resolved model facts. Change the domain cache version when its stored representation changes. Cache path checks within the observation of a single document; independent current-source and allocation checks still revalidate paths and bytes. Compute the global rendering fingerprint only when a document contains a generated view. For generated and externally supplied TIF records, compile the bundled Draft 2020-12 schemas once using jsonschema-rs (MIT) with external retrieval disabled; retain all semantic validation, duplicate-key checks and independent Python jsonschema meta-schema validation and error diagnostics. Verify exact whole-string patterns and both runtime validators against independent structural fixtures and deterministic mutations. Reuse an already-validated internal inventory projection rather than serializing it solely to parse it again. Serialize machine indexes as compact sorted UTF-8 JSON with no nonfinite values. Construct duplicate-record diagnostics only when uniqueness fails; reuse document path validity within a single validation with a bounded local cache, and traverse nested dictionaries and lists without recursing into scalar values. All coordinate, source ownership and semantic checks remain unchanged. Similarity suggestions use a lazily allocated, bounded deletion-key index for repeatedly queried large families; the existing OSA scorer and tie-breakers determine the final suggestions and fall back to exhaustive scoring if the index budget is exceeded. Within one resolved complete registry, cache bounded classification and suggestion results; retain every authored occurrence and diagnostic witness.

## 7. Infrastructure, versioning and publication

The project adopts the exact [sphinx-filetree infrastructure and release design](https://github.com/basejumpa/sphinx-filetree/blob/main/docs/03-software-design.md#71-project-infrastructure-and-technology), adapted to the package name and MyST-dependent semantics. Use Python, Sphinx, MyST, RapidFuzz, Git, MIT license, uv as single environment/dependency/package workflow, committed uv.lock, pytest, GitHub Actions. Linux and Windows are initial acceptance targets; experiments establish the dependency matrix. Actual PDF compilation in at least one CI environment with TinyTeX as the required distribution; do not substitute a different distribution for the dogfood acceptance build. Installed users need neither uv nor a PDF toolchain for ordinary package use. The ordinary implementation workflow installs both distributions into disposable isolated environments from the locked runtime dependencies and checks local authoring, allocation, HTML, index and CLI validation without a release tag. The initial compatibility verification matrix covers CPython 3.12, 3.13 and 3.14 on Linux and Windows with the locked Sphinx/MyST stack, plus the separate lower Sphinx adapter and HermesBaby stack checks. Record actual tested combinations; do not infer exhaustive compatibility from package dependency ranges.

~~~text
sphinx-tracey/
    README.md
    CONTRIBUTING.md
    AGENTS.md
    CLAUDE.md
    .markdownlint-cli2.yaml
    package.json
    package-lock.json
    .vscode/
    LICENSE
    pyproject.toml
    uv.lock
    src/sphinx_tracey/
    tests/unit/
    tests/integration/
    tools/chronver.py
    docs/
~~~

Continuous integration and publication tooling:

~~~text
    .github/workflows/docs.yml
    .github/scripts/setup-tinytex.sh
    .github/workflows/implementation.yml
    .github/workflows/markdown-lint.yml
    .github/workflows/python-lint.yml
    .github/workflows/release.yml
~~~

Use uv sync --locked, uv run pytest, uv run sphinx-build, uv build and uv publish. Reuse filetree release tooling where applicable rather than invent a divergent procedure. Project-specific ChronVer tag format `vYYYY.MM.DD.i`: UTC real calendar date, nondecreasing dates, globally increasing positive counter starting at one, independent of workflows, never resets at date boundary; allocated when tagging even if release fails. Git tags are immutable version authority. setuptools-scm derives PEP 440 package version (e.g. `v2027.01.05.2` -> `2027.1.5.2`); no manually maintained source/pyproject version. Untagged dev builds never publish. GitHub run ID/number/attempt are provenance only. Wheel and sdist metadata agree, including sdist rebuild without .git. chronver.py validates calendar/counter and reachability from origin/main.

1. Push strict release tag; validate calendar, counter sequence, unique immutable identity, reachability from origin/main; fetch complete required history, fail closed.
2. Test exact commit across required Linux/Windows matrix, incremental and parallel cases, real HTML/PDF, strict self-documentation builds and independent unit/integration suites.
3. Build wheel/sdist once, use the installed-distribution checker with the locked runtime and exact version, retain SHA-256 manifest and both exact tested artifacts. Reject extra files and mismatched versions.
4. Separate protected publishing job downloads those artifacts, verifies the manifest against the two tested distributions, and runs uv publish using PyPI Trusted Publishing OIDC, minimal job-only publication authority. Require a tag push and successful build/test/documentation prerequisites; no ordinary PR/branch publication. The read-only release preflight rejects absent or incomplete visible tag/deployment rules. An administrator independently verifies private bypass permissions and the actual PyPI publisher before the first release.
5. Record tag, commit, test results and workflow provenance. Retry only the failed publication job with the same retained tested files when possible; never rebuild after a publication attempt and substitute different bytes. If the original artifact is unavailable or code must change, use the next authorized tag. Never replace a published version with different content. Protect tags; configure PyPI publisher and GitHub release rules first.

Ordinary CI uses a nonpublishing synthetic ChronVer tag in a disposable local clone with no Git remote; it exercises the same build and smoke script, then discards the tag and files. Reject missing tag and corrupt bundle controls. This does not test the actual provider's OIDC exchange or authorize a production release.

The release administrator establishes two active tag rulesets for the `v*` name pattern: restricted creation by designated release authorities, and immutable updates/deletions without bypass. The protected `pypi` environment permits only the `v*` tag deployment policy, with an authorized reviewer and no administrator bypass. For the first upload, configure a PyPI pending trusted publisher for project `sphinx-tracey`: owner `hermesbaby`, repository `sphinx-tracey`, workflow `release.yml`, environment `pypi`. Verify authorized actor assignments and exact publisher binding through administrator views; the public preflight does not certify their private details. No API token, production tag or test publication is needed for preparation.

### Development and maintenance workflow

Follow the [development methodology](https://github.com/hermesbaby/engineering-handbook/blob/2bdfe525d0de7e096bd5459f3bec23cef6c7333d/docs/02-methodology.md) for all development increments, including Initial Assessment, Definition of Ready, the conditional feasibility activity and feedback paths. During development of the first production-grade version, make incremental commits for minor steps and use feature branches for major steps. Integrate completed feature branches with merge commits into the default branch (main) after successful applicable tests; no pull requests during this phase. Keep commits coherent and reviewable, preserve the history of incremental work and keep the default branch buildable. The implementation and release acceptance gates remain mandatory.

Once the first production-grade version has been accepted and the maintenance phase begins, switch to a pull-request workflow: changes are developed on branches, reviewed and checked by CI before merging into the default branch. Configure repository protections to support this workflow at the transition. The release tag and publication procedure remains unchanged.

Create and maintain a root CONTRIBUTING.md linked from README, covering onboarding, development commands, conventions, tests and traceability, the two-phase contribution workflow, documentation/evidence, and release procedure. Its creation and verification are mandatory tasks in the [continuation](06-continuation.md).

### Source quality gates

Maintain readable Markdown source, including vertically aligned pipe-table separators and delimiter rows, and consistent Python source structure, imports and formatting. The root Markdownlint CLI2 configuration and Ruff configuration in pyproject.toml are authoritative. Markdownlint is a development-only npm dependency locked by package-lock.json; Ruff is a development-only uv dependency locked by uv.lock. Node.js is not a runtime dependency.

Run independent, non-mutating Markdown lint and Python lint/format checks in GitHub Actions on pushes and pull requests that affect their input files, configuration, tooling locks or workflow definitions. Both workflows also support manual runs. Documentation builds and implementation tests remain independent, with their own path filters. Applicable quality checks must pass before integration; a lint check is not a replacement for strict documentation builds or behavioral tests.

Use the same configurations locally and in CI. The optional committed VS Code workspace recommends compatible extensions and enables safe fixes on save. Preserve original historical experiment evidence and deliberate parser fixture inputs through narrow, documented exclusions. Fix violations by default; do not broaden exclusions to bypass checks. CONTRIBUTING.md describes the conventions and commands for everyone; root AGENTS.md is the canonical AI instruction file and CLAUDE.md delegates to it.

### Dogfooding

The recovered implementation is now enabled for strict HTML/PDF documentation CI using the locked uv environment. Changes to package source also trigger documentation builds because of dogfooding. Changes to normative requirements, test specification or the feasibility index trigger implementation CI because the executable trace-coverage checks read those sources. Linux implementation CI uses the same pinned TinyTeX setup for actual PDF integration fixtures. Release invokes the full acceptance tests with expected failures disabled and requires both extensions in strict documentation builds; an incomplete current specification or absent Filetree blocks publishing.

Bootstrap docs with MyST and filetree. Obtain sphinx-filetree from PyPI when available; if it is not available on PyPI at the time, use its [Git repository](https://github.com/basejumpa/sphinx-filetree) as a direct documentation/development dependency, pinned to a specific Git commit and recorded in uv.lock. This is not a production runtime dependency of sphinx-tracey. Native toctree fallback is permitted only for an interim preview when filetree cannot be obtained; it does not satisfy the dogfooding or release gate. Enable Tracey capabilities progressively only once implemented; final release candidate must build its own docs under strict HTML and actual PDF with both extensions. Documentation items exercise definition-list entry, row and heading scopes and test coverage; examples remain literal. Enable MyST's deflist extension; use definition lists for item-ID/definition-only collections and retain tables with additional structured columns. This is supplementary integration evidence, not independent exhaustive verification.

Each directive increment contributes a useful live invocation to the binder (for example a requirement/test matrix or a filtered trace list). Keep view output derived and outside semantic discovery. Require actual output semantics and destinations in each supported builder, and verify intentional omission or other specified behavior in unsupported builders. The project documentation is the integrated dogfood corpus; isolated fixtures remain necessary for independent assertions and error cases.

#### Required dogfood build targets

The documentation workflow at .github/workflows/docs.yml builds independent HTML/PDF matrix jobs for changes to documentation, production code, the workflow, its TinyTeX setup script and relevant dependency configuration; it also supports manual dispatch. Install the locked project environment via uv. The TinyTeX setup script pins the release archive and checks its SHA-256, installs required packages, verifies the tool paths and records the actual revisions. Both successful outputs are uploaded separately (sphinx-tracey-html and sphinx-tracey-pdf); job-specific diagnostics and environment manifests are uploaded even on failure. The intermediate Tracey-enabled builds do not constitute full dogfooding without Filetree. The release workflow requires both extensions and complete current acceptance coverage.

The same documentation source tree and release candidate shall produce both outputs. Configure the LaTeX document explicitly in docs/conf.py with root_doc, target sphinx-tracey.tex, document type/theme howto, and pdflatex as the selected engine. The compact article-style document includes the complete toctree, not only selected pages. The cover, running header and footer follow the [documentation identity and provenance convention](00-engineering-tailoring.md#pdf-document-identity); these repository-local LaTeX customizations do not change Tracey semantics.

~~~sh
uv run sphinx-build -M html docs docs/_build -W --keep-going
uv run sphinx-build -M latexpdf docs docs/_build -W --keep-going
~~~

Use a pinned [TinyTeX release](https://github.com/rstudio/tinytex-releases) in the PDF build environment, install any required LaTeX packages with tlmgr, and use TinyTeX's pdflatex and latexmk via PATH (rather than a system TeX distribution). Record the selected release, TeX Live/package versions and tool paths in the build evidence. Provision the complete required package set, including latexmk, before the release gate; missing packages or a failed LaTeX compilation fail the PDF job. A successful Linux bootstrap with TinyTeX v2026.12.04 needed the additional packages capt-of, cmap, eqparbox, fncychap, footnotehyper, hypcap, tabulary, ellipse, pict2e and txfonts; install and verify the required package set in CI, revising it if the documentation changes. Retain the tested package revision manifest rather than relying on an unrecorded live repository. The Linux CI environment must provide make and any other native build prerequisites. The runtime package and HTML-only development environment do not require TinyTeX.

Archive docs/_build/html/ and docs/_build/latex/sphinx-tracey.pdf as independent CI artifacts, together with build diagnostics. Check that the PDF is nonempty and readable, includes all active documentation sections and has valid expected native/Tracey/external hyperlinks and bookmarks. Generating only .tex files, using another TeX distribution, or building only HTML does not fulfill the dogfood release gate. An interim bootstrap build may run before either extension is available, but does not count as final dogfooding.

## 8. Explicit risks and technical gates

| ID       | Risk                                                                                                                                    | Mitigation / gate                                                                                          |
| -------- | --------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------- |
| ^RSK-001 | Nonstandard caret parsing damages native syntax, link boundaries or offsets.                                                            | EXP-01, EXP-02; protected contexts, grammar fixtures and round-trip byte checks.                           |
| ^RSK-002 | Nested directives, rows, includes and virtual indexes are assigned wrong scope.                                                         | EXP-02, EXP-08; reject unsupported ambiguous cases.                                                        |
| ^RSK-003 | Native labels normalize case or PDF links target wrong anchors.                                                                         | EXP-03; collision-checked mapping, verify actual destinations.                                             |
| ^RSK-004 | Source editing races, unsafe symlinks, unsaved buffer overwritten or rebuild loop.                                                      | EXP-04; snapshot checks, explicit operations, per-file atomic writes and lock; disclose buffer limitation. |
| ^RSK-005 | Dirty cache/parallel state hides missing references or stale outputs.                                                                   | EXP-05; clean-equivalence regressions.                                                                     |
| ^RSK-006 | Inventory publishes conflicting, stale or incomplete data; offline builds misleading.                                                   | EXP-06; atomic Git commits, provenance, no force, cache warnings; strict release.                          |
| ^RSK-007 | Similarity warnings flood engineering text or miss significant case/typo issues.                                                        | EXP-07; precision-first corpus/benchmark, no semantic fuzzy matches.                                       |
| ^RSK-008 | Independent branch allocations collide when merged.                                                                                     | Diagnose duplicate slots; manual resolution, no automatic completed ID change.                             |
| ^RSK-009 | External project key collision, detached HEAD or unsafe path encoding.                                                                  | EXP-06; provenance, safe encoding and no publication when ambiguous.                                       |
| ^RSK-010 | Filetree virtual docs or generated navigation affect trace discovery.                                                                   | EXP-08; dedicated integration fixture and dogfood.                                                         |
| ^RSK-011 | Release artifact metadata or publishing identity diverges.                                                                              | TST-30; strict tag and tested-artifact provenance.                                                         |
| ^RSK-012 | Historical feasibility outputs unavailable or use superseded semantics.                                                                 | Preserve status honestly; re-run critical probes before commitment.                                        |
| ^RSK-013 | Distinct parser/CSV offsets or quoting cause corrupt allocation or native rST behavior.                                                 | EXP-09; round-trip byte comparisons, native doctree parity and exact source ranges.                        |
| ^RSK-014 | Diagram extraction mistakes aliases/markup for IDs, counts duplicate SVG/model text or mutates graphical sources.                       | EXP-10; format- and label-aware fixtures, reference-only controls and byte/hash equality.                  |
| ^RSK-015 | Resource reuse, nested includes, malformed/compressed data or stale dependency caches yield ambiguous ownership or incomplete evidence. | EXP-10, EXP-11; safe bounded parsing, path/cycle checks, placement provenance and incremental equivalence. |
| ^RSK-016 | Directive variants produce incompatible scopes or extension-specific generated nodes introduce unintended definitions.                  | EXP-02, EXP-09; explicit compatibility fixtures, supported extension/version matrix and negative controls. |

See the [technical feasibility plan](05-feasibility/index.md) and [continuation](06-continuation.md). Implementation interfaces, supported dependency versions, exact diagnostic/Sphinx event mapping, experimental thresholds and failure-export details remain technical gates, not silently assumed product behavior.

### ^ADR-026 — Published documentation indexes

REQ-069 and REQ-070 separate output generation from remote Git write authority. A successful HTML, dirhtml or LaTeX build writes the canonical index in its output root. Apply the existing committed-source/validity gate and local-only publication projection, with no scoped content or imported facts. A preview uses the reference-only export contract, not the authoritative inventory contract. LaTeX/PDF includes no invented HTML destination. HTML uses configured public destinations or actual relative HTML page routes; the HTTP consumer resolves the latter against its explicitly configured index URL. Filesystem consumers use absolute public destinations when present. The dedicated model builder remains an explicit export.

A direct index is read-only and names one exact publication. A list or mapping consume entry can mix direct filesystem paths, HTTP(S) URLs and Git inventory locators. A trailing slash denotes the index at a documentation root; use the explicit file name to avoid ambiguity, and a Git VCS prefix or .git URL for Git. Do not fetch redirects, transitive sources or arbitrary embedded URLs. Limit a direct input to 32 MiB and use a 15-second network timeout; cache only validated bytes, and on access failure mark cached bytes as stale. A readable malformed or non-authoritative input is rejected without fallback. TIF-2 uses a content digest instead of a Git storage revision for direct inputs.
