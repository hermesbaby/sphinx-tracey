# Software requirements

**DR;TL:** Tracey shall derive a deterministic, case-sensitive engineering item and relationship model from authored documentation and incorporated source resources, support safe automatic allocation and distributed traceability, and expose actionable diagnostics and native Sphinx outputs.

The [stakeholder specification](01-stakeholder-requirements.md) establishes the origins of the existing baseline. The requirements, tables and grammar below are normative; examples are independent fixtures. Architectural evolution does not change these requirements until explicitly approved.

## Requirements

^REQ-001
: Tracey shall recognize a definition only if a single unescaped caret immediately precedes a valid identifier at an eligible leading or trailing structural boundary. Bare complete identifiers are references. Tracey shall support neither legacy nor configurable syntax.

^REQ-002
: Tracey shall apply the lexical grammar (ASCII letter as the first character and at most 18 digits in a trailing decimal suffix) and the protected-context rules below. It shall consume each malformed definition candidate once, issue a warning with its location and correction guidance, and create no item, reference or allocation from its span.

^REQ-003
: Tracey shall determine the entire item scope using the structural scope table. Leading and trailing placements yield equivalent identity and scope. Tracey shall support neither physical-line, partial-paragraph or sentence-level item scopes nor forward attachment. Relationship recognition within prose does not change item scope.

^REQ-004
: Tracey shall permit one defining anchor per structural element and reject identical or partially overlapping identified scopes. Arbitrarily nested disjoint or contained scopes are valid.

^REQ-005
: Tracey shall require exact, case-sensitive identifier uniqueness within the effective inventory. It shall preserve authored spelling and location-independent identity. It shall never normalize spelling for semantic resolution.

^REQ-006
: Tracey shall derive the family of an item from its identifier alone, without author-specified patterns and independently of other items. An identifier with a trailing number belongs to a numbered family. An identifier without one belongs to the named family formed by all segments before its last; if it has only one segment, it is a singleton. Family keys shall be delimiter-independent and case-sensitive, preserve internal segment boundaries and distinguish these three kinds. Examples:

  | Identifier                       | Kind      | Family          |
  | :------------------------------- | :-------- | :-------------- |
  | `REQ-001`, `REQ_002`             | Numbered  | `REQ`           |
  | `REQ-CAMERA-001`                 | Numbered  | `REQ-CAMERA`    |
  | `REQCAMERA-003`                  | Numbered  | `REQCAMERA`     |
  | `STK:Author`, `STK:Engineer`     | Named     | `STK:*`         |
  | `STK:Medical:Nurse`              | Named     | `STK:Medical:*` |
  | `stk:Author`                     | Named     | `stk:*`         |
  | `STK:Tier1`                      | Numbered  | `STK-Tier`      |
  | `AUTHENTICATION`                 | Singleton | none            |

^REQ-007
: Tracey shall discover definitions, pending requests and the selected external inventory before classifying references. It shall recognize all known exact IDs and candidates of known numbered families regardless of document processing order. Unknown unrelated text, including an unknown name of a named family, remains ordinary prose.

^REQ-008
: Tracey shall allocate only a definition whose entire trailing decimal suffix has the value zero. A definition without a trailing number is complete and shall not be allocated. Tracey shall reject trailing separators.

^REQ-009
: Tracey shall enforce unique integer slots within an effective numbered family, even when two spellings or zero padding differ. It shall reserve slots of recognized unresolved references.

^REQ-010
: Tracey shall allocate the highest occupied slot plus one, starting at one. No alternative strategy is required. The allocation width shall be the maximum of the existing completed family member width, request width and required digits. Tracey shall preserve authored delimiters and capitalization. If any planned assignment exceeds 18 suffix digits, Tracey shall emit an allocation exhaustion error and reject the entire batch before source writes, including in dry-run and live-save modes.

^REQ-011
: Tracey shall allocate batches deterministically by normalized project-relative physical path and source offset. It shall reserve planned assignments, update only pending token spans and preserve all other bytes, encoding and line endings. Tracey shall never automatically rename or renumber completed IDs. Multiple eligible blocks, files and numbered families may contain simultaneous requests. Repeated identical pending tokens are independent requests, not completed duplicate identities. The one-anchor-per-element rule remains applicable.

^REQ-012
: Tracey shall support an explicit allocation CLI, dry-run and a live-save pre-build workflow using the same recognition and allocator contract. Ordinary preview, CI and release builds shall not edit authored sources. Pending requests in ordinary builds shall produce warnings and are not reference targets.

^REQ-013
: Before allocation, Tracey shall validate the complete effective source corpus, including eligible unchanged sources, supported includes, external CSV tables and read-only diagram references. It shall reject invalid or conflicting plans before writes; dry-run shall perform the same path, snapshot and exact-edit validation without writing. Tracey shall lock cooperating writers, compare source snapshots including reference-only observed inputs, atomically replace individual files, stop and report partial writes, preserve unchanged file mtimes and converge without rebuild loops.

^REQ-014
: Tracey shall identify all authored bare reference occurrences and resolve them exactly against the selected local/external registry. Recognized unresolved references shall produce warnings. Tracey shall preserve occurrences and emit generic directed edges only for resolved references with a structural owner.

^REQ-015
: Tracey shall attribute each reference to the innermost identified scope without inheriting references into enclosing items. Structural containment shall be exposed only as metadata, never as semantic links. An explicit typed subject does not alter structural ownership.

^REQ-016
: Tracey shall recognize typed relationships exclusively from complete controlled declarations, including declarations embedded as sentences in ordinary prose (REQ-052), and typed table columns as specified below. It shall support explicit and implicit subjects, active and passive direction, compatible neutral vocabulary, an optional colon between predicate and targets, and multiple full target identifiers.

^REQ-017
: Tracey shall resolve and validate both endpoints of typed edges. It shall deduplicate canonical source/type/target edges while preserving each authored occurrence, matched vocabulary, source provenance and direction. Tracey shall provide on-demand multi-hop traceability analysis through the CLI, Sphinx directives and the HTML explorer under one shared analysis contract. The analysis shall allow selection of item families, relationship types, forward, backward or bidirectional traversal, maximum hop depth and local/selected external project scope. It shall return unique reachable items and explainable paths of existing directed edges and their provenance. It shall distinguish direct from indirect connections, handle cycles without infinite traversal and report incomplete models explicitly. Multi-hop analysis shall never infer, persist or publish new semantic edges, equate containment with a semantic edge or claim verification success or transitive satisfaction from an indirect path.

^REQ-018
: Tracey shall support multiple typed table columns, explicit cell declarations, neutral headers, mixed styles, redundant compatible predicates and empty cells. It shall diagnose conflicting header/cell predicates, invalid nonempty typed cells or missing implicit subjects.

^REQ-019
: Tracey shall supply, by default, built-in English, German, French, Spanish and Italian vocabulary for all canonical relationship types listed below, including localized additive conjunctions. It shall support optional additive vocabulary, allowed family pairs and conjunction rules independently of output language. Tracey shall not infer negation, conditional assertions or semantic type solely from spelling or containment.

^REQ-020
: Tracey shall emit deterministic, actionable diagnostics for similar completed definitions, similar families and unresolved references with sufficiently similar candidates. Definition similarity shall exclude ordinary numeric variations within a family. Tracey shall use a similarity library. It shall never fuzzy-resolve, auto-correct, allocate or create semantic occurrences for unknown-family typo candidates.

^REQ-021
: Tracey shall use stable diagnostic codes, physical source path, line/column or format-native location and related inclusion locations where available. Invalid semantic data shall be excluded. Tracey shall preserve useful preview when safe; strict Sphinx warning mode shall fail as native Sphinx does.

^REQ-022
: Tracey shall render definition IDs visibly, preserving authored leading or trailing placement, with default format [ID]. It shall render references visibly as ID and link to proper destinations where supported. Formatting affects presentation only.

^REQ-023
: Tracey shall preserve native Sphinx/MyST processing, labels, heading/figure/table numbering, links, roles, directives, protected contexts and builder semantics. It shall register compatible native labels and separate safe internal destinations, and reject collisions. Outside eligible definition and reference tokens, Tracey syntax shall not change the meaning of any valid CommonMark construct or enabled MyST construct, including a footnote whose label has the form of an identifier. Only bare Tracey reference syntax creates custom authored trace occurrences. All public Sphinx directives registered by Tracey shall use the `tracey-` prefix.

^REQ-024
: Tracey shall support builder-independent semantics in HTML and LaTeX/PDF, including actual link destinations. It shall suppress unsafe nested links and bookmark markup as needed. Native links are not rewritten; wikilink and embedded expressions are protected, not interpreted as Tracey relationships.

^REQ-025
: Tracey shall expose a project-wide, machine-readable, deterministic and versioned JSON model of definitions, scopes, occurrences, direct edges, structural metadata, diagnostics and provenance. Tracey-generated links shall never become authored occurrences; eligible datatemplate-rendered input is governed by REQ-050.

^REQ-026
: Tracey shall provide next-ID, index, list and trace matrix views with sensible filtering and sorting, incoming and outgoing direct coverage and support for empty results. Next-ID includes inferred numbered families, excluding named families and singletons; no configured family catalog is mandatory. At the numerical limit, the view shall display exhaustion instead of an invalid proposed identifier. Viewing an exhausted family is not an allocation request.

^REQ-027
: Tracey shall support optional explicit relationship-count constraints over selected families, direction and relationship type. It shall never treat a generic mention or declared verification as successful execution. Unreferenced objects, self-references and semantic cycles are allowed.

^REQ-028
: Tracey shall treat retired identities as ordinary definitions when retained in retirement documentation. There shall be no special retirement database or central reservation service.

^REQ-029
: Tracey shall support the optional inventory setting specified by REQ-068 as its only inventory-specific setting. Tracey shall not provide inventory-specific settings for type, protocol, project, branch or manual synchronization. Tracey shall derive project identity from standard Sphinx project metadata and source branch/default branch from Git context. Inventory storage selection is part of the locator, not a separate setting (ADR-024).

^REQ-030
: Tracey shall store each contributing project/branch snapshot in directories within the inventory repository, not one inventory Git branch per source branch. Tracey shall read and publish snapshots exclusively under the fixed `.tracey/snapshots/` namespace, using the encoded project and source branch as successive directory segments. It shall ignore and preserve unrelated repository content, including sibling entries in `.tracey/`. The former `projects/` layout is not an inventory input. For each external project, it shall select a matching branch snapshot or its default-branch snapshot if the matching snapshot is absent. It shall never fall back for individual missing IDs.

^REQ-031
: Tracey shall use the selected external snapshots and current local state as the effective registry. An older self-snapshot shall not compete with current local definitions. Tracey shall reject globally ambiguous exact identities across projects; there shall be no implicit local precedence or project-qualified reference dialect.

^REQ-032
: Tracey shall synchronize automatically when an inventory URL is configured. On remote failure, it shall warn and use the last valid cached snapshot if available; otherwise it shall continue local processing with a diagnostic. Authentication failures, stale or unavailable data and unresolved external IDs shall not be silently treated as success.

^REQ-033
: Tracey shall publish only a successfully validated snapshot corresponding to a committed source revision. Dirty working-tree previews and uncommitted allocations remain local. Tracey shall record project, branch, default branch, source commit, version/schema and available destinations. Publication shall not require rewriting authored sources.

^REQ-034
: Tracey shall preserve unrelated project/branch snapshots and the last valid publication. It shall detect conflicting concurrent updates, refuse stale overwrites, refrain from force-pushing and report conflicts. Tracey shall not claim collision-free cross-branch allocation; it shall diagnose conflicts when observed and require explicit author resolution.

^REQ-035
: Tracey shall resolve external references semantically when an exact target is available. It shall use a verified publication destination when provided and diagnose an absent or unavailable destination rather than invent a URL. Inventory absence shall not break local item processing.

^REQ-036
: Tracey shall reject repeated instantiated definitions in definition-bearing sources or unsupported conditional/builder-dependent authored semantics. Read-only figure reuse is governed by REQ-047. Tracey shall preserve source and instance provenance for includes and diagnostics. Generated substitutions producing IDs are unsupported initially.

^REQ-037
: Tracey shall produce equivalent models, diagnostics and affected outputs for clean, incremental and parallel builds, including additions, deletions, moves, renames, configuration changes and external snapshot changes.

^REQ-038
: The runtime shall be independent of uv and the PDF toolchain. Initial acceptance targets Linux and Windows; supported Python/Sphinx/MyST versions shall be explicitly established and verified.

^REQ-039
: The project shall use committed dependency resolution, automated tests, immutable tag-derived versions and release-gated tested distributions as specified in the design. It shall publish only validated release tags reachable from main.

^REQ-040
: The project shall build its own documentation with sphinx-filetree and sphinx-tracey once supported. When sphinx-filetree is unavailable on PyPI, the project shall obtain it directly from its Git repository as a pinned documentation/development dependency. Each new or materially changed Tracey directive shall be exercised by a meaningful live invocation in the project documentation within the implementing increment; a code sample alone is insufficient. Verification shall cover the supported builder output and the specified behavior in other builders, including intentional omission for builder-specific directives, alongside independent fixtures. Strict HTML and actual PDF builds with both extensions and the release candidate are mandatory release gates alongside independent tests. The project shall use Sphinx HTML and LaTeX/PDF builders, a single complete article-style PDF (latex_documents document type howto) and TinyTeX as the required LaTeX distribution. It shall archive the actual HTML and PDF artifacts and verify links and bookmarks; LaTeX source generation alone does not satisfy the gate.

^REQ-041
: Source and inventory operations shall be reproducible, non-destructive and independent of output builder. The specified solution excludes AI/NLP inference, a proprietary database, a central reservation service, a lifecycle/approval system and certification claims.

^REQ-042
: Similarity diagnostics and allocation plans shall be deterministic and practical for realistic corpora. Before release, the project shall benchmark and document performance and false-positive behavior. For the 10,000-item reference workload specified by EXP-07, on a dedicated Linux runner with the locked toolchain and one worker, the median paired ratios to native Sphinx clean HTML elapsed time over three fresh trials shall not exceed 3.0 for a clean Tracey build, 0.5 for an unchanged rebuild, and 1.5 for a one-document-change rebuild. Each trial shall retain no more than 30 MiB of serialized domain facts and produce an index of no more than 32 MiB; peak benchmark-process resident memory shall not exceed 2 GiB. Every trial shall preserve the independently checked expected item and reference counts, zero diagnostics for the reference corpus, stable semantic index digests, and equivalence of incremental and clean output after the edit. The measured native time, absolute elapsed times, individual ratios, dispersion and environment shall be retained. All approved semantic, provenance, diagnostic and safety obligations remain applicable.

^REQ-043
: Tracey shall provide equivalent item definitions, references, scopes, typed relationships and safe allocation for Markdown pipe tables, supported table directives (table, list-table, inline and local external csv-table), and parsed reStructuredText in eval-rst including supported local includes. It shall use format-native provenance and preserve original source bytes outside pending anchor spans. Excel and other spreadsheet formats are excluded entirely from Tracey semantics.

^REQ-044
: Tracey shall apply the directive compatibility and structural scope rules below to ordinary and nested MyST/Sphinx containers, glossary entries and Sphinx Design directives. It shall recognize compatible parsed structures in unknown directives without granting an unknown wrapper item scope by default, and preserve native and protected syntax. Verification shall cover both backtick and enabled colon fences.

^REQ-045
: Tracey shall discover the effective corpus from documentation and transitively incorporated supported local resources, including figure and image references, embedded/external PlantUML and Mermaid, SVG, Draw.io and editable Draw.io SVG. It shall exclude unused assets, generated copies (except the explicitly incorporated datatemplate semantics in REQ-050), unsupported formats and remote resources from semantic discovery. Tracey shall diagnose unsupported variants or unreadable resources of supported formats without claiming complete evidence. It shall track resource changes and inclusion provenance in clean, incremental and parallel builds.

^REQ-046
: Tracey shall treat graphical source contents (embedded or external) as read-only reference sources. It shall recognize eligible bare identifiers, resolve and diagnose them using the same registry, and retain source provenance and generic references only. Graphical source contents shall never define items or trigger ID allocation. Tracey shall never modify graphical sources, infer typed edges from diagram content or interpret graphical topology as relationships. It shall preserve definitions in authored figure captions and external trailing anchors.

^REQ-047
: Tracey shall attribute diagram references to the innermost identified scope of each figure placement, or leave them unowned as appropriate. It shall parse each physical resource once per build state, preserve distinct authored occurrences and all placements, and deduplicate canonical generic edges without losing placement evidence. Reuse shall not produce duplicate definitions; generated or duplicate graphical representations shall not create additional authored occurrences.

^REQ-048
: Tracey shall extract eligible authored text from supported graphical formats as specified below, not arbitrary identifiers in markup, generated geometry, URLs, internal aliases or escaped/caret-prefixed definition candidates. It shall support compressed and uncompressed Draw.io, preferring embedded editable diagram data over its rendered SVG representation. No OCR, code execution or network retrieval is required.

^REQ-049
: Tracey shall expose diagram-reference provenance and resolved destinations in traceability views and JSON. It shall maintain native rendering, figure caption definitions and links to identified figure/owner items in HTML/PDF. No element-level clickable image navigation or rewriting binary/graphical sources is required.

^REQ-050
: Tracey shall interoperate with [sphinxcontrib.datatemplates](https://pypi.org/project/sphinxcontrib.datatemplates/) as a Release 1 compatibility requirement. It shall process eligible content rendered by its native data-template directives as semantic document input, including completed definitions, bare references, explicit typed relationships and native structural scopes. Tracey shall preserve native rendering, exact identity and collision checks, and HTML/PDF destinations. It shall recognize only the incorporated rendered content, not arbitrary fields of unused data, template markup or hidden branches. It shall preserve directive invocation, template/data dependency and rendered placement provenance and never fabricate physical token positions. Data and templates shall remain read-only, including during allocation: a rendered zero-suffix definition is an unsupported allocation request and shall be diagnosed, not allocated or registered as a completed definition. Repeated rendered definitions are subject to normal duplicate checks. Graphical contents shall remain reference-only and Tracey's own generated output shall remain excluded. Verification shall cover version compatibility and clean/incremental/parallel equivalence, including changes to inputs independently of the containing document.

^REQ-051
: Tracey shall support Sphinx gettext-based internationalization, including HermesBaby's translation workflow, from one authoritative authored corpus. Output language shall not change exact IDs, scopes, authored occurrences, canonical relationships, allocation or coverage. Catalogs are presentation inputs, never a second corpus or allocation targets. Tracey shall preserve valid links and report altered, omitted or introduced identifier tokens in translations without changing the model. Localized text and destinations are presentation metadata. Tracey shall maintain one semantic inventory identity per project and branch, preserving destinations for multiple languages without overwriting another language or publishing during gettext extraction. It shall select the requested language when available, otherwise the authoritative source-language destination, with existing branch precedence unchanged. No additional Tracey language configuration is mandatory; Tracey shall reuse standard Sphinx settings. Verification shall cover HTML and compiled PDF, catalog updates, and clean/incremental/parallel and publication-order equivalence.

^REQ-052
: Tracey shall recognize complete controlled typed relationship declarations occurring as sentences in ordinary prose, including definition-list bodies, with the same canonical semantics as standalone declarations. It shall preserve the structural scope, existing occurrence provenance and direction, and shall not infer relationships from partial, qualified or protected text. Tracey shall apply the sentence-boundary rules below in addition to the existing line and cell forms.

^REQ-053
: Tracey shall support authored relationship-only tables whose items are defined elsewhere. In a row without an item definition, an eligible first cell containing exactly one bare full identifier supplies the subject for recognized relationship columns, regardless of the first column's heading. Tracey shall resolve this subject and all targets against the selected local/external registry without defining, allocating, relocating or changing the scope of any item. It shall support multiple typed columns, active/inverse and neutral predicates, localized vocabulary, additive target lists, empty cells, canonical deduplication and authored provenance as in REQ-016–REQ-019. An explicit row definition retains precedence; the bare subject takes precedence over an enclosing scope for typed cells only. Generic reference ownership is unchanged. An unresolved numbered subject shall be diagnosed and shall not fall back to an enclosing scope or create typed edges. Unnumbered words are recognized as subjects only when recognized by the registry (REQ-007), so ordinary non-item labels retain their existing behavior. A conflicting explicit subject in a typed cell shall be diagnosed. Non-typed columns remain ordinary references; Tracey shall not infer relationships from arbitrary headers or ambiguous subject cells. This behavior shall apply to all supported native table formats (REQ-043) without extra configuration or directives.

Graphical text support for REQ-045 and REQ-048 is a bounded authored-label subset, not a general native diagram-language interpreter. PlantUML supports explicit quoted and bracket node captions, plain declarations, arrow labels, notes, title/caption/header/footer/legend blocks and simple local includes. Mermaid supports graph/flowchart node and edge labels, subgraph captions, and sequence participants, message captions, notes and labeled control blocks. Tracey shall handle escaped and multiline quoted labels and exclude internal flowchart aliases, metadata, comments, HTML markup attributes and recognized hidden inline text and logical Draw.io layers. It shall diagnose recognized unsupported diagram variants rather than silently claiming complete evidence. No macro execution, CSS stylesheet evaluation or generated text reconstruction is required.

^REQ-054
: Specify and package a version-specific, independent JSON Schema Draft 2020-12 for TIF, with explicit format discriminator, independent schema version and stable versioned schema URI. Deliver the identical offline schema in wheel and sdist and verify the schema and positive/negative fixtures with an independent validator. Do not equate the legacy schema version with TIF.

^REQ-055
: Preserve exact revision-specific provenance for authored definition markers and occurrences. For textual sources record witnessed half-open one-based Unicode-code-point line/column ranges and zero-based original byte offset/length when known, encoding and file SHA-256. Distinguish committed, modified, untracked, local and unavailable observations without guessing; verify committed bytes against the recorded Git tree. Preserve format-native locator and inclusion/placement or generated invocation/dependencies for nonphysical observations. No false exact positions, implicit network access or source writes.

^REQ-056
: Preserve the exact structural scope of each identified item as ordered physical source fragments, separate from marker and exclusive reference ownership. Include authored syntax, protected content and nested identified scopes, exclude detached markers and unrelated siblings, and retain physical source/placement across includes and native adapters. Represent generated, partial and unavailable scope states explicitly; never manufacture a contiguous range or reconstruct original text from rendering.

^REQ-057
: Export a project-wide TIF by default under the fixed name `index.tracey.json`, independent of the Sphinx project name, optionally a declared document projection, with stable item identities, source and scope provenance, structural containment, direct canonical typed/generic relationships and occurrence evidence, pending requests, diagnostics, relationship types and native destinations. Omit scoped source content by default; embed byte-reproducible authored text or explicitly labeled generated text only on request, preserving identical semantic facts. Apply the defined optional ordered-fragment content digest; distinguish validity and completeness, including partial projection and unavailable external evidence.

^REQ-058
: Discover available source repository, full revision, branch, project/version and build invocation/toolchain metadata without requiring Git, CI or new mandatory configuration. Separate execution metadata and presentation from semantic equivalence, preserve independent source and target versions, and never leak credentials, machine-local paths, arbitrary environment data or fabricated values. Equivalent clean, incremental, parallel and localized builds preserve the same authored facts.

^REQ-059
: Unify local reporting and Git inventory using the same TIF contract with a validated reference-only authoritative-local publication projection that excludes scoped content, titles, evidence phrases, diagnostic messages, arbitrary vocabulary strings and imported facts. Preserve exclusive project/branch selection, independent declaring/target provenance, localized destination merging, offline/cache/concurrency safeguards and committed-source gate. Migrate read-first with legacy readers explicitly recognized as incomplete; select a present TIF snapshot exclusively, replace legacy atomically only after migration checks, never silently fall back from invalid selected data or force-push.

^REQ-060
: Independently read and validate supported TIF versions without Sphinx, rebuilding or network access: structural schema checks plus semantic consistency, including uniqueness, resolution, canonical orientation, containment, source references/ranges, optional byte/content witnesses, projection boundaries, privacy, validity/completeness and diagnostic reporting. Reject malformed, duplicate-key, unknown-version and structurally/semantically invalid input; distinguish invalid model, unavailable evidence and unsuccessful quality evaluation. No implicit retrieval or execution of untrusted input.

The [TIF wire contract](05-interface-specifications/01-tracey-interchange-format.md) specifies the normative field, coordinate, content framing, migration and semantic details for these Release 1 requirements. Existing runtime interfaces remain in place until their scheduled implementation and migration are verified.

## Independent analysis and quality gates

^REQ-061
: Tracey shall provide a Typer command-line interface retaining the existing allocation command, options, safety and exit behavior. The independent `validate`, `query` and `check` commands shall accept a local versioned TIF file without invoking Sphinx, rebuilding, writing sources, publishing or retrieving external data. Validation shall distinguish wire-contract failure and model validity, and allow explicit source-byte verification against a supplied checkout. Query and check shall expose versioned JSON on stdout and human-readable text by default; diagnostics about invalid inputs shall go to stderr. Exit status 0 denotes successful execution or a satisfied criterion, 1 an evaluated failed quality criterion, and 2 invalid input or indeterminate evaluation.

^REQ-062
: One independent engine shall select exact project-qualified items by case-sensitive identifier or family selector (REQ-074), intersecting source/target filters with optional project scope; repeated values within a filter are alternatives. It shall traverse resolved canonical direct relationships in forward, backward or both directions, filtered by canonical relationship keys, with maximum hop count (one by default, zero for unbounded). It shall count unique target identities and return a deterministic shortest nonempty path for each reachable distinct target, retaining direct edge keys, canonical orientation and traversal direction. Cycles shall terminate and shall not make a starting item cover itself. Paths are observations, never new authored edges. Intermediate nodes need not match source or target families but shall be in the selected traversal projects. Direct and indirect coverage count unique source items having at least one qualifying target, report numerator, denominator and uncovered identities, and compare exact ratios before rounding. Orphans are selected items with no incident eligible edge. Reports shall distinguish known results in an incomplete/unknown model from complete valid results. Empty source or target sets, invalid/partial/stale evidence, or invalid arguments shall not satisfy a quality gate.

^REQ-063
: The same analysis semantics shall be available in locally parameterized Sphinx-generated reports for coverage, uncovered items and explainable paths. The reports shall render source and target links using native destinations in HTML and PDF, show completeness and empty selections, and shall not introduce authored references or inferred edges. An optional minimum-coverage criterion shall emit a native diagnostic when false or indeterminate. Existing direct index/list/matrix and allocation views retain compatible behavior. The live binder shall use the new report directive and its output shall be verified.

^REQ-064
: Tracey shall support a versioned declarative YAML relationship vocabulary schema for packaged defaults and optional dedicated files or inline YAML selected by the Sphinx configuration `tracey_vocabulary`. The built-in vocabulary shall be enabled by default and independently disableable; generic references, identity discovery and additive conjunctions shall remain available. Tracey shall validate vocabulary structure and semantics before collecting typed claims, combine compatible aliases, reject conflicting normalized predicate types/directions or incompatible explicit family restrictions, and preserve the existing additive Python configuration interface. Optional language annotations shall not depend on output language. Relative file paths shall resolve against the configuration directory. Scalar, sequence and mapping type declarations, directional aliases and directed source/target family pairs shall normalize as specified in ADR-020. Invalid or unreadable resources shall emit an invalid-configuration diagnostic without silently re-enabling disabled defaults. Resource changes shall invalidate stale collected claims in incremental builds, and parallel and clean builds shall agree. Dedicated files used for inventory publication shall be committed without changed observed bytes. Tracey shall not interpret vocabulary declarations as edges, infer types from unqualified prose, or support Markdown frontmatter vocabulary.

^REQ-065
: The Tracey source distribution shall include optional, schema-valid example vocabulary modules for systems and software engineering, risk management, medical devices, Automotive SPICE, functional safety, cybersecurity and quality management. Each module shall compose with packaged defaults and the other examples without conflicting definitions. The binder shall document the example families and their directed relationships with rendered UML models consistent with the YAML, explain the effect of explicit family restrictions and distinguish vocabulary from compliance criteria. The examples shall not activate automatically, create items or edges, or claim regulatory conformity.

## Interactive HTML explorer

^REQ-066
: Tracey shall provide a read-only HTML explorer through a locally parameterized Sphinx directive. The explorer shall use the effective validated reference-only TIF snapshot from the same build, with no external runtime retrieval, and shall present item table and card views, structural containment/grouped trees, canonical relationship and occurrence evidence, backlinks, a direct relationship matrix and findings. Searches and filters shall include identifier, title, inferred family, scope, document, project and canonical type as applicable. Navigation shall preserve qualified identity and expose native available destinations. Unknown, incomplete, empty, pending and unresolved facts shall remain distinct; generated views shall neither create authored claims nor edit documents or inventory. Non-HTML builders shall omit the explorer entirely.

^REQ-067
: The explorer shall provide type/direction/maximum-depth filters and explainable direct and multi-hop paths, coverage, uncovered and orphan observations consistent with REQ-062. Browser evaluation shall be observational, never declare passed verification or replace independent CI gates. The explorer shall safely render untrusted text and URI metadata, support multiple independent instances, offline HTML use, non-root document links, keyboard controls and incremental updates. It shall avoid network dependencies, node-edge diagrams, placeholder items and content transclusion.

## Inventory federation

The existing inventory requirements remain applicable, with the configuration name and cardinality superseded by the following requirement.

^REQ-068
: Tracey shall support a set of independently managed Git inventories as semantic inputs to one documentation project, with zero or one explicitly designated publication inventory. Tracey shall permit consumption without publication and shall not write to consumption-only repositories or discover, fetch or require unconfigured inventories transitively. It shall resolve authored references against the local model and all selected external snapshots deterministically, preserving existing exact identifier and numbered-slot uniqueness, branch selection, provenance and diagnostics. Conflicting snapshots or identifiers shall not be silently selected by configuration order. Tracey shall preserve the distinction between local authoritative facts and imported facts, publish only the existing reference-only local projection to the designated destination, and disclose neither credentials nor imported facts. A stale, invalid or unavailable input shall remain observable and shall not establish complete verification evidence. Tracey shall expose one optional setting, `tracey_inventory`. A nonempty string shall identify one inventory for both consumption and publication; a list of strings shall identify consumption-only inventories, including when it contains a single locator; a mapping shall permit an optional `publish` string and an optional `consume` list of strings, with the publication inventory also consumed. An omitted or empty setting shall disable inventory synchronization and publication. Invalid types, keys or locator values shall produce an invalid-configuration diagnostic before inventory access; Tracey shall not infer publication authority from list order, duplicate locators, or an invalid configuration. The single-string form shall preserve the existing single-inventory semantics. This requirement supersedes the inventory setting name and cardinality in REQ-029. Tracey shall diagnose an explicitly configured obsolete `tracey_inventory_url` setting as invalid configuration, direct the user to the new setting, and perform no inventory access when the obsolete setting is present, even when both settings are supplied. A project without inventory configuration shall remain independent of Git inventories. The inventory locator shall optionally select a Git storage branch or immutable read baseline using the VCS-style suffix defined in ADR-024. An omitted selector shall use the repository default branch. A bare selector or an explicit `refs/heads/` selector shall designate an existing named storage branch for consumption or authorized publication; explicit `refs/tags/` selectors and full hexadecimal commit selectors shall be consumption-only. Tracey shall reject a tag or commit as a publication destination before any inventory access. Tracey shall accept ordinary Git URLs and corresponding `git+` prefixed VCS URLs. The storage selector shall be independent of the source project branch used for snapshot paths and resolution. A missing explicitly selected ref is unavailable, not an empty inventory or permission to fall back to another ref or create a branch. Tracey shall isolate selected storage references in caches and input provenance; a fetched tag shall resolve to a commit and an immutable commit selector shall match the fetched commit. Publication shall preserve unrelated files and refs, including when a storage branch shares the source repository. Tracey shall never modify the source checkout or use a tag or commit as a push target.

^REQ-069
: Tracey shall write `index.tracey.json` in the root of each HTML, dirhtml and LaTeX output directory, independently of optional Git inventory publication and the Sphinx project name. The LaTeX/PDF build shall retain this separate file alongside the generated document. An eligible rendered build shall use the authoritative reference-only inventory projection of REQ-059; a noneligible build shall label its index as an export, not an inventory. It shall never expose scoped content automatically. The dedicated Tracey builder retains its explicit export options.

^REQ-070
: Tracey shall permit read-only consumption of independently published indexes through filesystem paths and HTTP(S) URLs in the existing inventory configuration. An explicit `index.tracey.json` locator or directory locator ending in a slash shall select the direct index, with Git transport locators retaining their storage-ref semantics. A direct input shall identify one exact published source revision, not a Git branch-selection namespace. Reject direct publication targets before access. Independently validate the retrieved authoritative index, record the exact input byte digest and freshness status, and combine it with other selected inputs under REQ-068. Never accept an export or malformed publication as authoritative; preserve a valid cache only for access failure, report stale evidence and never retrieve external dependencies transitively. Relative HTML destinations received via HTTP(S) shall resolve relative to the index location; a filesystem input without a public destination provides semantic evidence only.

## Source-level navigation in the editor

^REQ-071
: Tracey shall provide a VS Code extension for navigation at source level. The extension shall require neither Sphinx nor Python nor network access. For the identifiers of a documentation project it shall offer the definition, the references, relationship backlinks, titles and direct relationships on hover, completion with titles, and a search over all items. It shall include unsaved editor content. It shall cover MyST Markdown, files of any type that Markdown includes, embedded reStructuredText, CSV tables, PlantUML, Mermaid, SVG and Draw.io. It shall also find numbered identifiers of known items in other text files, such as source code, and count these mentions separately from references. It shall report undefined identifiers of known numbered families and items with several definitions. It shall neither execute project configuration nor write an index, and it shall change a source only when the author selects an offered correction.

^REQ-072
: For the source formats of REQ-071 and valid documents, the extension shall determine the same definitions, references, direct relationships and undefined identifiers as Tracey, at the same source positions. Automated tests shall derive the expected results from Tracey and shall fail if the two implementations differ. The Sphinx build shall remain the authority for diagnostics and quality gates, and messages of the extension shall not claim otherwise. The extension shall disclose configuration that it cannot determine without executing it. It shall obtain items that a build generates or imports only from an existing index of a Tracey build. Structural scopes, coverage evaluation, allocation, and access to inventories shall remain outside of the extension.

^REQ-073
: The project shall release the VS Code extension independently of the Python package, but with the same version scheme: a calendar date and a counter of its own releases, determined only by an immutable release tag. The version for the marketplace shall combine month and day into one number, because the marketplace accepts only three numbers; later releases shall have higher versions. The project shall publish only the package that the checks of the same workflow run have tested, from a tag that is reachable from main, and only after approval by a release authority. The publication shall use no stored credential. The published package shall also be available for installation without a marketplace.

(stakeholder-derivation)=

## Family selection

^REQ-074
: Wherever Tracey accepts a family, a plain name such as `STK` shall select the numbered family, and a name followed by a delimiter and an asterisk, such as `STK:*`, shall select the named family. This applies to views, reports, constraints, vocabulary pairs, the CLI and the explorer. The kind of the delimiter shall not matter. A selector shall not include families with further segments. Generated views shall display named families in the same form.

^REQ-075
: Tracey shall warn if the family of a configured constraint contains no local definition or allocation request, because such a constraint checks nothing. Items of other projects shall not count, because constraints apply to local items only.

## Stakeholder derivation

The [stakeholder requirements](01-stakeholder-requirements.md) define why Tracey exists and the outcomes expected by its stakeholders. The following explicit relationship-only table allocates the existing software requirements to their stakeholder-level origins. The table defines no new software items and does not change item scopes or verification obligations. A derivation expresses a contribution to an outcome, not proof of satisfaction.

The release-engineering and dogfood obligations remain in the normative baseline for continuity of existing verification and release gates; they also support stakeholder tool assurance. Their process and infrastructure responsibilities are documented in the engineering tailoring and design. A future relocation must preserve their identities, obligations and verification evidence.

| Software requirement | Derives from                                                  |
| :------------------- | :------------------------------------------------------------ |
| REQ-001              | STR-002, STR-003, STR-004, STR-019                            |
| REQ-002              | STR-005, STR-009, STR-014, STR-025                            |
| REQ-003              | STR-002, STR-004, STR-019                                     |
| REQ-004              | STR-002, STR-009, STR-014                                     |
| REQ-005              | STR-005, STR-013, STR-023                                     |
| REQ-006              | STR-003, STR-008                                              |
| REQ-007              | STR-003, STR-005, STR-006, STR-014                            |
| REQ-008              | STR-003, STR-005, STR-015                                     |
| REQ-009              | STR-005, STR-009, STR-011, STR-015                            |
| REQ-010              | STR-003, STR-005, STR-015                                     |
| REQ-011              | STR-005, STR-015                                              |
| REQ-012              | STR-003, STR-015                                              |
| REQ-013              | STR-013, STR-014, STR-015                                     |
| REQ-014              | STR-005, STR-006, STR-007, STR-009                            |
| REQ-015              | STR-002, STR-007, STR-014                                     |
| REQ-016              | STR-003, STR-007, STR-019                                     |
| REQ-017              | STR-007, STR-009, STR-013, STR-020, STR-021, STR-024          |
| REQ-018              | STR-002, STR-007                                              |
| REQ-019              | STR-003, STR-007, STR-008                                     |
| REQ-020              | STR-009, STR-014, STR-025                                     |
| REQ-021              | STR-009, STR-014, STR-018, STR-025                            |
| REQ-022              | STR-001, STR-005, STR-017                                     |
| REQ-023              | STR-001, STR-002, STR-004, STR-017, STR-019                   |
| REQ-024              | STR-004, STR-017                                              |
| REQ-025              | STR-006, STR-012, STR-020                                     |
| REQ-026              | STR-003, STR-009, STR-017                                     |
| REQ-027              | STR-009, STR-010, STR-014, STR-025                            |
| REQ-028              | STR-005, STR-006, STR-015                                     |
| REQ-029              | STR-003, STR-011                                              |
| REQ-030              | STR-011, STR-013                                              |
| REQ-031              | STR-005, STR-011, STR-014                                     |
| REQ-032              | STR-011, STR-014                                              |
| REQ-033              | STR-011, STR-013, STR-015                                     |
| REQ-034              | STR-011, STR-013, STR-015                                     |
| REQ-035              | STR-011, STR-013, STR-014                                     |
| REQ-036              | STR-002, STR-013, STR-014                                     |
| REQ-037              | STR-014, STR-021                                              |
| REQ-038              | STR-012, STR-018, STR-022                                     |
| REQ-039              | STR-013, STR-018, STR-021                                     |
| REQ-040              | STR-017, STR-018, STR-025                                     |
| REQ-041              | STR-004, STR-006, STR-015, STR-021, STR-022                   |
| REQ-042              | STR-016, STR-021                                              |
| REQ-043              | STR-001, STR-002, STR-004, STR-019                            |
| REQ-044              | STR-001, STR-002, STR-004, STR-019                            |
| REQ-045              | STR-002, STR-006, STR-013                                     |
| REQ-046              | STR-002, STR-007, STR-015                                     |
| REQ-047              | STR-002, STR-006, STR-013                                     |
| REQ-048              | STR-002, STR-013, STR-015                                     |
| REQ-049              | STR-013, STR-017, STR-020                                     |
| REQ-050              | STR-002, STR-006, STR-012                                     |
| REQ-051              | STR-001, STR-005, STR-017, STR-021                            |
| REQ-052              | STR-001, STR-003, STR-007, STR-019                            |
| REQ-053              | STR-002, STR-003, STR-007                                     |
| REQ-054              | STR-012, STR-018, STR-020                                     |
| REQ-055              | STR-013, STR-014, STR-023                                     |
| REQ-056              | STR-002, STR-013, STR-020, STR-023                            |
| REQ-057              | STR-006, STR-012, STR-013, STR-020, STR-023                   |
| REQ-058              | STR-013, STR-021, STR-023                                     |
| REQ-059              | STR-006, STR-011, STR-012, STR-013                            |
| REQ-060              | STR-012, STR-014, STR-018, STR-021, STR-025                   |
| REQ-061              | STR-010, STR-012, STR-014, STR-020, STR-021, STR-025          |
| REQ-062              | STR-009, STR-010, STR-014, STR-020, STR-021, STR-024, STR-025 |
| REQ-063              | STR-009, STR-010, STR-017, STR-024                            |
| REQ-064              | STR-003, STR-007, STR-008, STR-021                            |
| REQ-065              | STR-008, STR-018                                              |
| REQ-066              | STR-004, STR-009, STR-017, STR-020, STR-024                   |
| REQ-067              | STR-009, STR-014, STR-017, STR-024                            |
| REQ-068              | STR-011, STR-013, STR-014, STR-015                            |
| REQ-069              | STR-011, STR-012, STR-017, STR-020, STR-023                   |
| REQ-070              | STR-011, STR-012, STR-013, STR-014, STR-023                   |
| REQ-071              | STR-003, STR-009, STR-015, STR-016, STR-024                   |
| REQ-072              | STR-006, STR-009, STR-014, STR-021                            |
| REQ-073              | STR-013, STR-018, STR-021                                     |
| REQ-074              | STR-003, STR-008                                              |
| REQ-075              | STR-009, STR-014                                              |

## Syntax and boundaries

~~~ebnf
definition = "^", identifier ;
reference = identifier ;
identifier = initial_segment, { delimiter, segment } ;
initial_segment = ASCII letter, { alphanumeric } ;
segment = alphanumeric, { alphanumeric } ;
delimiter = "-" | "_" | "." | ":" ;
alphanumeric = ASCII letter | ASCII decimal digit ;
~~~

A definition has no internal whitespace, repeated separator, trailing separator or slash. Tracey shall not accept a prefix of a longer malformed candidate as a valid identifier. Carets inside native syntax are protected. A leading/trailing anchor lies at a logical content boundary (after structural Markdown markers), not merely at the start/end of an arbitrary wrapped line. Whitespace outside the token is permitted. A detached leading marker warns. For a table row the first cell must start with the anchor or the last cell end with it; one-column tables permit either. Header cells are not row items. Explicit captions/title associations take precedence.

The maximal nonempty decimal suffix determines a numbered identity; zero is reserved for pending allocations. Separator type before the suffix is immaterial, and the other separators separate family segments irrespective of kind. Case and segment boundaries remain significant. A contiguous prefix without internal delimiter is one segment. An identity without a trailing number consists of a common part and a name, which is its last segment. The common part determines a named family; it may contain several segments. A non-numbered identity with a single segment is a singleton. Numbered families, named families and singletons are distinct even if their segments are equal. Every identifier starts with an ASCII letter; numeric-only and digit-leading identifiers are invalid. The trailing decimal suffix, if present, contains at most 18 digits, including leading zeros. Internal digits remain permitted. Family membership does not normalize the exact identifier used for linking.

| Literal candidate                                                   | Interpretation                                                                        |
| :------------------------------------------------------------------ | :------------------------------------------------------------------------------------ |
| `^REQ-001, ^REQ_001, ^REQ.001, ^REQ:001, ^REQ001`                   | Same numbered family and integer slot; distinct spellings, not aliases                |
| `^req-001`                                                          | Different case-sensitive family                                                       |
| `^REQ, ^AUTHENTICATION`                                             | Completed singletons, not members of the numbered family REQ                          |
| `^STK:Author, ^STK-Engineer`                                        | Completed members of one named family; no number, no allocation                       |
| `^123, ^2D-REQ-001, ^REQ-1000000000000000000`                       | Invalid initial character or suffix longer than 18 digits                             |
| `^REQ-000, ^REQ:0`                                                  | Pending allocation                                                                    |
| `^REQ-010, ^REQ-100`                                                | Completed IDs                                                                         |
| `^REQ-, ^REQ., ^REQ:, ^REQ_, ^REQ--001, ^REQ/001`                   | Malformed, no definition                                                              |
| `REQ-001. or REQ-001:`                                              | Recognized reference plus ordinary punctuation, when exact candidate/boundary permits |
| `REQ-001abc`                                                        | Never recognize a shorter substring                                                   |
| `[[requirements#^REQ-001]], ![[requirements#^REQ-001]], [^REQ-001]` | Native/wikilink/footnote expression, not a Tracey definition                          |
| `Text[^1]^REQ-001`                                                  | Missing space after a footnote reference: misplaced, warning, no definition           |
| `escaped caret, inline/fenced code, math, comment`                  | Literal, no Tracey expression                                                         |

Reference tokenization uses the maximal eligible candidate, distinguishing terminal sentence punctuation from internal separators; no partial match of a longer valid identifier. Unknown-family candidates are not reference occurrences even if a conservative typo diagnostic is emitted. Definition anchors are removed for controlled relationship parsing before evaluating text. Escaped opening carets protect the associated token from bare-reference recognition too.

## Structural scope table

| Anchor associated with                                                                               | Item scope                                                                                                  |
| :--------------------------------------------------------------------------------------------------- | :---------------------------------------------------------------------------------------------------------- |
| Document title                                                                                       | Entire document                                                                                             |
| ATX heading or Setext heading text                                                                   | Entire corresponding section including subsections; terminates at next equal/higher heading or end          |
| Paragraph                                                                                            | Entire paragraph, regardless of physical soft/hard line breaks                                              |
| List item introduction                                                                               | Entire list item including descendants; identified inner blocks own their references                        |
| Whole-list trailing detached anchor                                                                  | Entire list                                                                                                 |
| Table body row at outer first/last cell boundary                                                     | Entire row                                                                                                  |
| Table caption or standalone trailing anchor                                                          | Entire table                                                                                                |
| Figure caption or trailing external anchor                                                           | Entire figure                                                                                               |
| Blockquote introduction/boundary or detached trailing anchor                                         | Entire blockquote                                                                                           |
| Admonition title or detached trailing anchor                                                         | Entire admonition                                                                                           |
| Listing caption or detached trailing anchor outside fence                                            | Entire listing/code block, not syntax inside code                                                           |
| Definition-list term or glossary term (including alternatives)                                       | Entire definition-list/glossary entry, including all terms and definition                                   |
| Footnote content anchor                                                                              | Entire footnote, not native footnote label syntax                                                           |
| Recognized native or supported Sphinx Design container title or unambiguous external trailing anchor | Entire specific container: group, card, dropdown, tab set/item, grid/item or equivalent supported structure |
| Eligible paragraph inside an unknown directive with a recognized parsed structure                    | Ordinary paragraph or nearest recognized specialized structure; unknown wrapper is not itself a scope       |
| Ordinary anchored paragraph inside container                                                         | Paragraph, except explicitly specialized contexts above                                                     |
| Display equation or other explicitly supported structured block with external trailing anchor        | Entire structured block                                                                                     |
| Detached anchor after ordinary paragraph; marker before a block separated by blank lines             | Stray; warning, no item                                                                                     |
| Unsupported or ambiguous context                                                                     | Diagnostic, no item                                                                                         |

Blank-line separation is allowed for structured detached trailing anchors only, never forward; attachment must be unambiguous and remain within the same structural container/document. A marker-only line within the same ordinary paragraph is a paragraph-boundary candidate, not a separate scope. Setext anchors on text are supported; a separate following anchor whose association cannot be determined must warn. No inferred hierarchy semantics. An identified parent may contain independently identified children: each occurrence belongs only to its innermost owner. The structural extent includes the entire selected native element, including protected descendants and independently identified child items; it excludes siblings outside the element. Structural membership does not make protected text eligible for references or transfer child-owned references to a parent.

Protected contexts: inline/fenced/indented literal code, math content, comments, raw HTML/LaTeX, YAML frontmatter, native explicit targets, substitutions, strikethrough, URL/path/link/image destinations and text, wikilink/embeds, native footnote marker syntax, escaped anchors. Ordinary text in supported headings, emphasis, table cells, parsed MyST directive bodies and embedded reStructuredText remains eligible. The reference-only graphical-source exception to literal-code protection is limited to the supported diagram contexts below; ordinary code blocks remain protected. Exact complex nested structural precedence is a feasibility question; the intended rule is the applicable nearest specialized structure, never a partial line.

## Directive compatibility and source formats

The following profiles specify Release 1 behavior, not verified compatibility. A directive's accepted semantic structure depends on native parsing, not merely its name. Full means definitions, references, structural scopes, typed relationships and safe allocation where applicable; reference-only means generic bare occurrences with no source editing or definitions.

| Authoring construct / directive                                                                                                                                                           | Profile and scope                                                                                                                                                                                                                                                                                                                                                                                                                   |
| :---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Markdown pipe table; table, list-table                                                                                                                                                    | Full; same body-row, whole-table and typed-column semantics for equivalent parsed structures. Test multi-paragraph cells, header rows, one-column tables and captions.                                                                                                                                                                                                                                                              |
| csv-table (inline and external local CSV)                                                                                                                                                 | Full; same row semantics, parse the effective CSV dialect, quoting, headers and selected text. Map each eligible cell to original physical byte spans for safe allocation. Reject unsafe/ambiguous edits, generated values and unsupported remote CSV; do not reserialize unrelated cells.                                                                                                                                          |
| xlsx-table and other imported spreadsheets                                                                                                                                                | Excluded, including references in spreadsheet cells; native Sphinx output is unaffected. Authored caption text retains normal scope semantics.                                                                                                                                                                                                                                                                                      |
| eval-rst                                                                                                                                                                                  | Full for authored reStructuredText and supported included reStructuredText resources; use native parsed scopes, including grid/simple tables where representable. Apply the same protected contexts and byte-preserving allocator; generated content remains excluded except the explicit datatemplates profile (REQ-050). Standalone rst documents may reuse the adapter, but are not a mandatory additional Release 1 commitment. |
| admonition, note, tip, warning and other native admonition variants; div, container, topic, sidebar, compound, epigraph, pull-quote, highlights; versionadded, versionchanged, deprecated | Full for eligible parsed text and supported semantic scopes; preserve titles, options and native behavior.                                                                                                                                                                                                                                                                                                                          |
| glossary, hlist                                                                                                                                                                           | Full; all glossary alternative terms share one whole-entry scope, and hlist items follow list semantics.                                                                                                                                                                                                                                                                                                                            |
| card, dropdown, tab-set, tab-item, grid, grid-item, grid-item-card                                                                                                                        | Full when sphinx-design is enabled; recognized containers may themselves be items. Innermost ownership applies across nested containers; internal layout options are protected.                                                                                                                                                                                                                                                     |
| include                                                                                                                                                                                   | Full for supported authored content; preserve source and instance provenance. Repeated instantiated definitions remain invalid.                                                                                                                                                                                                                                                                                                     |
| figure, image, uml/plantuml, mermaid and supported diagram directives or language-specific diagram fences                                                                                 | Full for eligible authored captions and external anchors, reference-only within the graphical source itself; ordinary code fences are protected.                                                                                                                                                                                                                                                                                    |
| code, code-block, literalinclude, math, raw                                                                                                                                               | Protect literal/raw content. An eligible listing/equation caption or external anchor still follows the structural scope table.                                                                                                                                                                                                                                                                                                      |
| only                                                                                                                                                                                      | Reject unsupported conditional/builder-dependent semantics rather than silently vary the item model.                                                                                                                                                                                                                                                                                                                                |
| sphinxcontrib.datatemplates (native datatemplate directives)                                                                                                                              | Semantic input, read-only; eligible rendered definitions, references, typed edges and native scopes participate normally. No raw-data scanning, reverse template mapping or write-back; pending definitions are diagnosed. The applicable requirement is REQ-050.                                                                                                                                                                   |
| toctree, contents, Tracey-generated records                                                                                                                                               | Protect directive navigation entries and Tracey-generated output; no authored occurrences from those entries.                                                                                                                                                                                                                                                                                                                       |
| Unknown third-party directive                                                                                                                                                             | Process compatible ordinary or specialized parsed authored structures with reliable provenance; never infer wrapper identity/scope. Protect opaque content and diagnose recognized unsupported semantics.                                                                                                                                                                                                                           |

Both standard backtick directives and the enabled MyST colon-fence syntax shall have equivalent semantics, including nested fences of different lengths. Directive arguments and options are not scanned indiscriminately: Tracey shall parse only eligible authored labels, captions and body text according to their native semantics.

### Read-only graphical resources

| Format                                                                       | Eligible text and provenance                                                                                                                                                                                                                                                  |
| :--------------------------------------------------------------------------- | :---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Embedded or external PlantUML (including local included sources) and Mermaid | Authored visible labels, notes, node/edge captions and text; preserve original source file/offset and diagram placement. Exclude comments, internal aliases, syntax, URLs, directives/options and generated representations.                                                  |
| SVG                                                                          | Authored textual elements, including formatted text within supported foreignObject elements; use XML element/location provenance. Exclude path geometry, styles, script, IDs/classes, URLs and non-text metadata. Text converted to paths is not recoverable by this feature. |
| Draw.io (.drawio)                                                            | Logical page/object labels including shape, connector, group and note text, compressed or uncompressed; record page/object identifiers and text position. Exclude internal metadata, control attributes and geometry.                                                         |
| Editable Draw.io SVG (.drawio.svg or SVG with embedded model)                | Read the embedded logical diagram model as authoritative; never additionally scan the rendered duplicate representation. If no model is present and the file is a valid plain SVG, apply SVG rules; malformed embedded models are diagnosed rather than silently substituted. |

Bare references inside eligible graphical text use exact case, known-family recognition, unresolved/typo diagnostics and generic ownership as elsewhere. Caret-prefixed tokens in graphical source do not define or allocate and are not recovered as bare references; no typed declaration or inferred relationship from connections is recognized there. Diagram files and embedded diagram bodies are never modified by Tracey, including during allocation. Rendering may retain ordinary native graphics; traceability views and JSON expose the references without requiring hyperlink injection into the graphic.

An authored caption such as a figure ID still identifies the whole figure, including the references found in its source. With no figure definition, the nearest identified enclosing document scope owns the references; otherwise they are unowned. The same file placed under multiple identified owners contributes the appropriate generic edges for each owner. Tracey shall preserve physical occurrence plus placement provenance instead of duplicating source tokens. A local diagram resource not incorporated into the effective documentation is ignored.

## Relationships

~~~ebnf
declaration = [reference, whitespace], predicate, [[whitespace], ":"], whitespace, targets, [terminator] ;
targets = reference, { separator, reference } ;
separator = "," | "&" | "+" | enabled_additive_conjunction ;
terminator = "." | ";" ;
~~~

Tracey shall match complete controlled declarations on eligible lines (after removing structural markers/defining anchors), in complete cells, or as complete sentences within eligible prose. It shall normalize whitespace and match predicate vocabulary case-insensitively, not IDs. It shall accept comma-plus-conjunction including Oxford comma. A row definition supplies the implicit cell subject; for recognized typed columns, a relationship-only row may instead supply an existing subject under REQ-053. Otherwise, the nearest enclosing identified scope supplies the subject. Recognized header predicates supply types for bare reference lists; compatible explicit direction may refine neutral header. Opposing typed directions/conflicting relations are invalid. Ordinary prose references still produce generic occurrences. A complete implicit declaration without owner is a diagnostic.

A single colon may separate the predicate from its targets, as in `Verifies: REQ-001`. Whitespace may precede the colon and shall follow it. The colon shall not change the type, direction, targets or evidence of the declaration, and it shall apply equally to built-in and configured predicates in all languages, with explicit and implicit subjects, in lines, sentences and cells. It shall not make a qualified, negated or alternative statement a declaration. Without whitespace after the colon, the token is a single identifier candidate, because a colon is also an identifier delimiter (REQ-002). A configured phrase that itself ends with a colon shall keep its configured meaning and shall take precedence over the same phrase followed by a separating colon. A column header is a predicate without targets and shall not contain the separating colon.

Canonical direction runs from subject to target for a forward declaration and from target to subject for an inverse declaration. Neutral vocabulary requires exactly one allowed orientation; if neither or both are permitted, Tracey shall issue a warning or error rather than infer a direction. Optional allowed family pairs validate direction; no type is inferred from identifier spelling alone. The vocabulary includes see/see also, satisfies/is satisfied by, verifies/is verified by, implements/is implemented by, depends on/is required by, supersedes/is superseded by, derives from/is the basis for, validates/is validated by, mitigates/is mitigated by, evaluates/is evaluated by, evidences/is evidenced by, results from/results in, justifies/is justified by, affects/is affected by, addresses/is addressed by, fixes/is fixed by, solves/is solved by, resolves/is resolved by, equivalents in all five built-in authoring languages and optional user phrases. See is distinct from verification/satisfaction. Arbitrary single-word conjunction support is explicitly opt-in if retained; the default recognizes only enabled additive words. No inferred negation or natural-language qualifiers. Graphical source text contributes only generic reference edges, never typed relationships, even when it resembles a controlled declaration; an authored figure caption or surrounding documentation remains eligible for typed declarations.

### Typed declarations in prose

A controlled declaration may follow or precede unrelated prose in the same paragraph or definition-list entry; multiple controlled declarations may coexist with ordinary sentences. Moving an otherwise identical declaration between its own source line and a prose sentence shall not change the canonical edges or structural ownership. A soft line break within a prose sentence shall not change its semantics.

For example, assuming the test case exists, the following creates a canonical verification edge from the test case to the requirement:

~~~markdown
^REQ-001 This is the summary
: This is the text. It may have some more sentences. Verified by TST-001.
~~~

Tracey shall recognize complete declarations at unambiguous sentence boundaries rather than arbitrary matching substrings. It shall preserve the existing standalone-line and typed-column forms. It shall distinguish sentence termination from punctuation inside identifiers, decimal numbers and abbreviations. A qualified, conditional, negated, alternative, interrogative or merely quoted mention shall not become a positive typed claim through partial matching. Tracey shall preserve existing bare reference recognition, protected contexts, table-header conflict checks and endpoint diagnostics. It shall retain the exact eligible occurrence positions, canonical direction and evidence without generating duplicate occurrences or edges merely because both line and sentence recognition apply.

No natural-language inference, arbitrary clause extraction, pronoun resolution or implicit relationship from proximity is required. Sentence candidates extend from a paragraph start or unambiguous preceding sentence terminator to the next terminator or paragraph end. A period, question mark or exclamation mark followed by whitespace or the end of the paragraph can delimit a sentence; questions and exclamations are not declarations. Internal punctuation in identifiers and numbers does not delimit sentences. Tracey shall conservatively avoid boundaries inside quotations, parentheses or brackets, after common abbreviations or initials, and inside protected inline content. It shall require the complete candidate to match the controlled grammar without stripping enclosing quotation or qualifier text to find a claim. Complete wrapped sentence matches shall take precedence over independent legacy source-line matches, and Tracey shall never emit overlapping evidence. Tracey shall not recover a line from enclosed text or explicitly continued clauses (previous line ending in comma, colon or semicolon, or an unfinished line followed by a disjunction). When a line and surrounding text are ambiguous, authors shall use separate paragraphs for unambiguous declarations.

### Built-in engineering vocabulary

The canonical type keys are independent of authoring and output language. Tracey shall preserve existing keys and their accepted vocabulary. The additional keys are `derives-from`, `validates`, `mitigates`, `evaluates`, `evidences`, `results-from`, `justifies`, `affects`, `addresses`, `fixes`, `solves` and `resolves`. Each represents a distinct explicit claim: derivation, validation, risk control, evaluation, evidential support, origin of a result, rationale, impact, addressing a problem, correcting a defect or nonconformity, providing a solution to a problem, and settling an open issue or conflict respectively. A fix, solution or resolution is an authored claim, not proof of correction, verification or issue closure. These types have distinct canonical keys and unambiguous aliases in each built-in language; they shall not imply one another or impose default family restrictions. A link to a planned measure is not a successful execution result; no regulatory conformity or implied edge follows from the vocabulary alone.

All five languages are available together with no mandatory language selection. Tracey shall accept their explicit unambiguous active and passive phrases, including common singular gender forms where appropriate. It shall recognize additive conjunctions and additive punctuation as specified by the grammar; alternatives and negation are not additive. Configuration may add phrases and types, extra conjunctions and optional canonical family restrictions via `tracey_relationships` and `tracey_conjunctions`. Same-meaning aliases are allowed; contradictory type/direction mappings are configuration errors. Existing custom definitions of the same type and direction remain compatible; a formerly custom phrase that conflicts with a new built-in type must be migrated explicitly. This vocabulary is not a standard-specific metamodel.

## Diagnostics

| Code suffix (tracey.)                                                                  | Default    | Condition                                                                                               |
| :------------------------------------------------------------------------------------- | :--------: | :------------------------------------------------------------------------------------------------------ |
| malformed_definition, misplaced_anchor, stray_identifier                               | Warning    | Invalid token or placement; no semantic occurrence                                                      |
| multiple_definitions, ambiguous_scope                                                  | Error      | Competing or duplicate scope definitions                                                                |
| duplicate_id, duplicate_number, anchor_collision                                       | Error      | Identity, numeric slot or native label conflict                                                         |
| undefined_reference, potential_typo                                                    | Warning    | Known unresolved, or conservative suggestion for an unknown family or name                              |
| similar_definition, similar_family                                                     | Warning    | Near-duplicate; valid identities retained                                                               |
| pending_allocation                                                                     | Warning    | Read-only build has pending allocation                                                                  |
| allocation_exhausted                                                                   | Error      | Next number exceeds the 18-digit suffix limit; reject the whole batch before writes                     |
| allocation_conflict, allocation_write_failed                                           | Error      | Unsafe plan/snapshot or partial write                                                                   |
| relationship_conflict, missing_subject, ambiguous_predicate, invalid_relationship_cell | Error      | Invalid controlled relation                                                                             |
| unsupported_context, repeated_definition                                               | Error      | Recognized but unsupported structural semantic state                                                    |
| inventory_unavailable, inventory_stale, inventory_authentication, missing_destination  | Warning    | External state incomplete                                                                               |
| inventory_conflict, invalid_configuration                                              | Error      | Ambiguous/unsafe state                                                                                  |
| resource_unavailable, resource_unsupported                                             | Warning    | Incorporated supported resource unreadable, malformed or unsupported variant; no fabricated occurrences |
| constraint_violation                                                                   | Configured | Explicit coverage constraint not satisfied                                                              |
| empty_constraint                                                                       | Warning    | Constraint of a family without a local item; it checks nothing                                          |

No unknown-family typo or similar-definition warning constitutes an occurrence, a relationship or an allocation request. Strict builds fail warnings; ordinary builds remain source-read-only. The allocator shall refuse invalid configuration, malformed anchors, duplicate slots or unsafe snapshots, even if ordinary preview could proceed.

## Acceptance and out of scope

Acceptance includes deterministic clean/incremental/parallel outputs, strict real HTML/PDF builds, exact links, protected parsing, safe source updates, Git inventory concurrency/failure tests, Linux/Windows matrix, actual tested wheel/sdist, and dogfooding. See [test specification](../04-verification-and-assurance/02-test-specification.md). Datatemplate source/template write-back, Excel/XLSX and other spreadsheet semantics, graphical source definitions/write-back, required element-level graphical hyperlinks, OCR, remote diagram/CSV discovery, standalone mystmd, a language server, editor integrations beyond REQ-071, fuzzy semantic resolution, item transclusion, arbitrary NLP, central numbering service, product variants, external test-result execution, and automatic regulatory certification are not Release 1 commitments.
