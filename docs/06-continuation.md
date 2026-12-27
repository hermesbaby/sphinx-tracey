# Continuation

**DR;TL:** Start here for handover. The consolidated normative baseline is ready for specification review; the ordered checklist covers remaining decisions, feasibility, development, verification, release and transition to maintenance. Historical experiment success is not production acceptance.

## Decision and evidence status

The latest accepted design decisions G-01 through G-17 supersede prior paired-exclamation/hash syntax, configurable identifier patterns, partial/physical-line scopes, forward markers, case-insensitive identities, and deferred distributed inventory. Leading/trailing caret markers, whole structural scopes, first/last table-row anchors, precise diagnostics, inferred delimiter-independent family keys, zero-only allocation, case-sensitive exact IDs, explicit relationships, similarity-only warnings, Git directory snapshots with exclusive branch fallback, offline cache and committed validated publications are the current baseline. DD-01 through DD-22 record their realization and accepted infrastructure. The 2026-12-26 compatibility expansion accepts full MyST/list-table/local CSV and embedded reStructuredText, glossary whole-entry and Sphinx Design scopes, unknown-directive semantic handling, and incorporates local graphical resources as read-only reference sources only. Excel/spreadsheets are explicitly excluded. ADR-006 records the adapter architecture; ADR-007 records the deliberate distinction between figure-caption artifacts and reference-only graphical sources.

The former repository was renamed sphinx-tracey-old. All 124 tracked files, including the six historical probes, code, fixture and results, have been transferred from its commit df87a17f142540311e14a2d4262e921da7df20f7 into the excluded historical archive under docs/05-feasibility. No dependency on that repository is required to read those preserved artifacts. Do not delete the archive when deleting the old repository. Original paths and blob hashes are preserved; logs still refer to temporary files not committed to that repository. This is a complete tracked-file snapshot, not an archive of the former Git history.

The previous document landscape and old requirement numbers have been superseded, not silently renumbered in a running production registry: this is a fresh pre-implementation baseline. Read prior decisions via this consolidation and the migration notes, not as alternative authoring syntax.

### CLI architecture direction

ADR-012 records CLI-first access for humans, CI, scripts and AI agents, with Typer preferred for alignment with HermesBaby. A native MCP server is not planned. The recovered CLI still uses argparse; the migration and regression verification are outstanding. Resolve the public command and output contracts via OD-08; no new graph commands are included in current release acceptance on the basis of this decision alone.

## Production implementation recovery (2026-12-27)

The earlier production branch at [c565112](https://github.com/hermesbaby/sphinx-tracey/commit/c5651120fc806c852f55fb9ad727f5affbbc1e2a) has 15 unique commits, with successful historical CI for its earlier specification. The integration preserves those commits as merge ancestry, keeps the current binder and quality configurations authoritative, and recovers the production package, CLI, regression tests, packaging/benchmark/PDF tools and adapted release workflow. The discarded older document and configuration variants remain accessible in the preserved ancestry; they do not supersede this binder.

The current implementation covers the earlier core workstreams: parsing and structural scopes, registry and relationships, allocation, Sphinx destinations/views/JSON, Git inventory, similarity and lifecycle. Existing test traces cover the earlier 42 requirements and 31 scenarios, but their presence or earlier success is not current normative acceptance. In particular, review the changed wording of existing requirements and resolve the remaining source-provenance and version-matrix decisions before freezing the design.

| Remaining gap              | Requirements             | Scenarios      | Next action                                           |
| -------------------------- | ------------------------ | -------------- | ----------------------------------------------------- |
| Table and directive scopes | REQ-043, REQ-044         | TST-32, TST-33 | Complete native adapters and exact allocation spans.  |
| Diagram and resource graph | REQ-045 through REQ-049  | TST-34–TST-37  | Implement read-only references, placement provenance. |
| Generated data templates   | REQ-050                  | TST-38         | Run EXP-12; implement read-only semantic observation. |
| Full dogfooding            | REQ-040                  | TST-29         | Pinned; repeat on final integrated candidate.         |

The trace-coverage regression asserts the exact outstanding set. The earlier completeness assertions are retained as strict expected failures for these known gaps; release runs with --runxfail, so publication is blocked until the assertions genuinely pass. Closing a gap requires behavioral evidence, not merely adding a requirement identifier to source or a test docstring. Filetree was unavailable in the package registry and the external Git transport in the local verification environment failed certificate validation; no TLS bypass was used. Obtain the pinned direct dependency as specified before final acceptance.

The first integration run had 305 passing tests, two failing completeness assertions and two skips. The current source-quality rules have been applied to the recovered code without changing requirements. Strict Tracey-enabled HTML (with native toctree fallback) passed after joining the detached TST-38 table row to the table and protecting literal example identifiers in the WP-2 report. A TinyTeX howto PDF build passed with 60 pages; the independent PDF checker found 523 internal links, 522 named destinations and zero invalid links before this ledger entry was added. This is partial dogfood evidence, not complete Filetree coexistence or final production acceptance. The reconciled local suite subsequently reported 306 passing tests, five skips (four Filetree cases and one historical-document fixture absent from the local scratch checkout), and two explicit expected failures; the unmasked release-coverage checks failed as intended. The current model-builder run reported a valid model (159 artifacts, 314 relationships, 471 authored occurrences before this ledger entry). The subsequent strict binder build produced HTML and a readable 61-page PDF with 538 internal links, 524 destinations and no invalid links. All Markdown and Ruff lint/format checks passed. CI on the actual repository, including the preserved historical fixture, remains the integration gate.

## Native adapter implementation increment

The first production adapter increment adds native list-table and glossary regression fixtures, external and inline CSV byte mapping (including CRLF, quoted multiline cells, custom dialects and exact-byte allocation), selected embedded reStructuredText inliner observations, and nested Sphinx Design card/dropdown title scopes. The enabled colon-fence eval-rst spelling is explicitly dispatched to the same native rST adapter as the backtick spelling, as native MyST does not do so on the tested version. Failed native CSV rendering is diagnosed and prevents allocation. It preserves native rendering and denies allocation when mapped CSV anchor bytes are not exact. The prior embedded reStructuredText exclusion test has been aligned with the expanded normative baseline; standalone rST remains native.

The graphical path records effective placements, derives separate reference-only facts in the master after worker merge, and records the resource hash, format-native label locator, and placement in JSON. It supports plain and editable SVG, Draw.io compressed and uncompressed XML, and a conservative subset of PlantUML and Mermaid labels from native directives and diagram fences. Graphical source stays outside the definition and allocation pipeline. Reused SVGs and changes to their source have integration fixtures. A conservative local PlantUML include resolver now records transitive dependencies, rejects remote/escaping/cyclic includes, and passes dependency-only incremental verification. Compressed Draw.io and editable SVG deduplication pass native figure-placement tests. A mixed graphical/generated-content fixture verifies parallel/serial model equivalence. The optional trace-index provenance column links graphical evidence to the native figure/owner or containing document and exposes resource/label position; strict HTML and separate-document view invalidation now pass. Full diagram grammars, broader protected contexts, and PDF view/destination and placement-removal verification remain to be completed.

The pinned sphinxcontrib.datatemplates 0.11.0 renders a JSON fixture through the native MyST nested parse before Tracey collects it. Completed generated definitions and references are observed at their invocation, with no fabricated physical column or editable span; pending generated definitions are rejected. The version and native template/data integration are not yet fully accepted: actual template-loader observations cover dynamically selected external includes and typed declarations, including independent changes to the data or included template. A builder-local native template bridge avoids the extension's process-global fallback loader. Actual PDF destination, repeated-definition rejection, parallel/serial equivalence and native JSON, YAML, CSV, XML, nodata, DBM and import-module fixtures pass. Broader native template structures, loader-specific dependency invalidation (especially module and multi-file database sources), legacy directives and the supported-version matrix still require evidence.

Local Linux verification before the final component and diagram fixtures: 315 passing tests, five skips (four Filetree cases and the absent historical fixture), and two expected failures for outstanding coverage. Strict HTML and TinyTeX howto PDF (61 pages) passed with native navigation fallback. The Filetree registry lookup still failed; the dedicated dogfood dependency file now pins its Git revision and CI is configured to exercise both extensions rather than silently fall back. The pinned checkout passed strict HTML and TinyTeX PDF on the first adapter branch commit in GitHub Actions (Documentation run 52091944523), including the independent PDF link check and artifact uploads. The first implementation matrix passed as well (Implementation run 52091944542): Linux 322 passing tests, Windows 319 passing tests with three platform-dependent skips, and the same two explicit expected failures on both. Both strict dogfood artifacts were produced; the PDF has 63 pages. Follow-up increments remain subject to CI. No acceptance gate has been marked complete merely on the strength of these partial fixtures, and no release is authorized.

## WP-3, WP-4 and WP-5 verification increment

The native integration fixtures now exercise the following expanded scenarios. The scenario and requirement gates reflect demonstrated coverage, not merely the existence of source annotations. Actual Linux/Windows CI remains mandatory before integration.

| Scenario | Status  | Evidence and remaining work                                                                                                                                                                  |
| -------- | ------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| TST-32   | Covered | Native table and list-table variants, caption/row scope, glossary alternatives, hlist, Design grid/card/tab, unknown wrappers, protected content and HTML/PDF links.                         |
| TST-33   | Covered | Native rST tables/includes, CSV dialect/multiline and exact edit spans, read-only remote CSV cells and spreadsheet-import boundary; native spreadsheet reader not installed.                 |
| TST-34   | Covered | Embedded/external native PlantUML and Mermaid, node/edge labels and notes, local dependency, unresolved/typo/protected tokens, locators, unchanged bytes and actual native HTML.             |
| TST-35   | Covered | Plain SVG, tspan and foreignObject, authoritative editable model, compressed/uncompressed and multipage Draw.io, unsafe/malformed inputs and unchanged source bytes.                         |
| TST-36   | Covered | Caption, detached and unowned placement, multiple owners, occurrence deduplication, HTML trace-index links and actual compiled PDF figure destinations.                                      |
| TST-37   | Covered | Removal/recovery, moves, dependency edits, cycles, missing paths, XML/expansion bounds, symlink escape and clean/incremental/parallel equivalence.                                           |
| TST-38   | Covered | All native loaders, legacy and both extension orders, MyST/rST, template/data removal and edits, actual PDF, duplicate/pending IDs, module/DBM changes, cache diagnostic and version matrix. |

The tests found and corrected generated rST content being attributed to the data file, remote CSV exclusion suppressing the authored caption, missing common diagram label forms, and missing legacy data dependencies. Native rST parsing now tracks each generated invocation with an instance-local state and inliner observer; data-module provenance uses the already imported module's file, and DBM companion files are registered as dependencies. Tracey does not independently execute data modules. The CLI module test uses distinct Python processes for incremental and clean builds, matching normal Sphinx invocation; in a persistent Python process, a changed cached module is rejected with a restart diagnostic rather than falsely certifying stale output. Tracey deliberately does not reload native Python modules. The spreadsheet exclusion uses a native Docutils table stand-in to verify the adapter boundary without introducing any spreadsheet-reader dependency.

The trace-coverage regression now recognizes the completed table/scope, read-only graphical, ownership and output requirements. All 38 current scenarios now have automated verification. The remaining requirement-level gaps are REQ-045 and REQ-048: the complete supported diagram grammar and diagnosis of unsupported variants have not been established. This is an implementation completeness gap, not an absence of executable tests for the specified scenarios. The pinned verification combination is Python 3.12, Sphinx 9.1.1, MyST 5.2.0, Sphinx Design 0.8.0, sphinxcontrib.datatemplates 0.11.0, sphinxcontrib-plantuml 0.31 and sphinxcontrib-mermaid 2.1.1. The Linux CI PDF test uses TinyTeX and Inkscape. CI additionally runs native PlantUML and the adapter suite with Sphinx 9.1.0 and the other pinned dependencies. The additional native adapter compatibility job passed (73 tests), and the main verification matrix passed (Linux 387 tests; Windows 381 tests, with six platform skips; both with two expected failures before updating the acceptance ledger). Strict HTML and TinyTeX PDF builds also passed on the combined tree. The scenario completeness assertion is now expected to pass normally; release remains blocked by the remaining strict requirement completeness assertion. No tag or publication is authorized.

## Scope conformance verification increment

The [scope conformance subfixtures](04-software-test-specification.md) refine existing scenarios. The independent test-only Sphinx transform observes the selected native subtree before destination placement, including protected text, and compares it with independently authored boundary witnesses. The exported model is separately checked for scope kind, containment, direct occurrence ownership, and rejection of invalid associations. This adds 60 executable cases, without changing production scope resolution, public interfaces or the JSON schema.

Local evidence (2026-12-27; Linux x86-64, Python 3.12.16, locked Sphinx 9.1.1, MyST 5.2.0, Sphinx Design 0.8.0): the new suite passes 59 cases with one strict expected failure. The detached grid-item fixture establishes correct structural membership and exclusive occurrence ownership but the native Sphinx Design validator emits a design.grid warning for the detached marker, causing a strict build failure. The expected failure is restricted to that exact diagnostic after all semantic assertions pass; it becomes a release failure under --runxfail. Keep OD-02 and EXP-02 / EXP-09 open; resolve the native marker integration without disabling general layout diagnostics or changing approved scope semantics.

The final local non-PDF regression run passed 445 tests, with one PlantUML skip, three PDF tests deselected and two strict expected failures (the pre-existing requirement gate and the new native grid-item case). A targeted --runxfail run fails at the grid-item native warning as intended. The preceding full local run with 58 new cases had 444 passing tests, one PlantUML skip, one existing expected failure and three actual PDF compilation failures. The system TeX installation could not find pdflatex.fmt; the strict dogfood HTML build with pinned Filetree passed, but the article PDF could not compile locally. This is not PDF acceptance evidence. The CI native-adapter lower-version job now also executes the new suite; the normal implementation and release jobs already discover it. The complete native compatibility/placement matrix and exact physical provenance remain open; complete the scope release gate below before tagging.

## Multilingual relationship vocabulary increment

The approved vocabulary extends the original six canonical relationship types with nine additional engineering claims: derivation, validation, mitigation, evaluation, evidential support, result origin, justification, impact and addressing a problem. English, German, French, Spanish and Italian authoring phrases are merged into one registry. Preserve existing types and aliases, optional family constraints and custom type/phrase configuration. Identical cross-language aliases refer to the same claim; conflicts remain errors. No output translation, arbitrary sentence inference or test-result/compliance inference is introduced. REQ-019 and TST-15–TST-17 specify the behavior.

Local verification (Linux x86-64, Python 3.12.16; Sphinx 9.1.1 and MyST 5.2.0): the new independent vocabulary examples first produced 130 failures against the old implementation; after implementation all 188 relationship unit cases passed. The focused registry/rendering suite passed 232 non-PDF tests, including a real Sphinx model export of every built-in alias and multilingual typed headers. The full non-PDF regression passed 600 tests, with five skips (PlantUML and Filetree unavailable), three PDF tests deselected and two existing strict expected failures. After installing the pinned Filetree revision, all five coexistence cases passed; strict HTML and LaTeX source generation passed with both extensions. Markdownlint, Ruff lint/format and wheel/sdist builds passed. Compiled PDF and CI platform evidence remain separate gates; the local TeX installation lacks the pdflatex format.

## Internationalization increment

ADR-013 records the single authoritative semantic model and localized presentation decision. REQ-051 and TST-39 specify the remaining end-to-end acceptance gate. The existing native Sphinx translation test covers translated headings, moved anchors, phrases and model equality. Source inspection confirms the Collector runs before the Locale transform; Destinations runs later. The current inventory stores one URI per artifact and permits same-commit replacement, so multiple published languages could overwrite one another's destinations. Do not mark language-specific publication or translation-ID diagnostics covered.

The current HermesBaby revision d6d91ba47c9b86c67e837c4afb396669748cf353 declares MyST 4.x, Sphinx Design 0.6.x, Mermaid 0.9.x and PlantUML 0.29.x; Tracey's current locked baseline requires MyST 5.2+, and its development stack pins newer extensions. Native end-to-end HermesBaby testing is blocked until a mutually compatible stack is established. Do not bypass these constraints or report a simulated workflow as actual HermesBaby evidence. The test specification captures the real commands and additional inventory and output checks to execute once compatible. No new runtime HermesBaby dependency is introduced.

Local verification (Linux, Python 3.12.16; pinned Sphinx 9.1.1 and MyST 5.2.0): the new native gettext round-trip test extracts the POT via the real Sphinx builder, creates French PO/MO catalogs under the HermesBaby-style locale directory, renders an inverse relationship in French and compares the entire model to the original. The two native translation tests passed. The non-PDF regression run passed 441 tests, with five skips (PlantUML and Filetree unavailable), three PDF tests deselected and three strict expected failures (existing graphical and grid-item gaps, and the newly specified i18n scenario). The exact-gap regression retains the new requirement and scenario as outstanding; release runs with --runxfail. Markdown lint, Ruff lint/format and strict native HTML documentation build passed. PDF compilation was attempted but the available TeX installation lacks the pdflatex format; full dogfood verification is not claimed. A joint dependency resolution using uv pip compile on both project manifests fails because the MyST version ranges do not overlap.

## Tracey Interchange Format evolution

The [interchange concept](11-tracey-interchange-format.md) and ADR-014 through ADR-019 establish the accepted architectural direction for one independent .tracey.json format, exact revision-specific scope references, optional scoped content, separated provenance and unified reference-only distributed inventory. Current exports and snapshot readers/writers stay unchanged until a reviewed migration is implemented. No new production behavior or passing acceptance evidence is claimed.

- [ ] Specify and approve the new schema, source-coordinate and fragment rules, semantic/provenance separation, content/publication projections and compatibility policy; resolve physical-source mapping and generated-content feasibility before implementing.
- [ ] Refine the requirements and test specification, create positive/negative fixture-based acceptance tests, implement schema validation and reader/writer migration, verify cross-project and i18n compatibility, and update the user guide and release gates with actual evidence.

## Open technical decisions

^OD-01
: Stable MyST parser integration, protected contexts, numeric-only lexical safeguard, compound family key refinements, supported versions and precise Setext handling: EXP-01, EXP-02.

^OD-02
: Scope/source provenance for complex nested tables/captions/containers, includes and exact node mapping: EXP-02.

^OD-03
: Case-sensitive native anchors, collisions, native label interoperability, PDF destinations and safe heading links: EXP-03.

^OD-04
: CLI/authoring interface, exact allocation/editor races, Windows lock and per-file replacement: EXP-04.

^OD-05
: Sphinx lifecycle, cache schema, invalidation, worker merge and stale removed outputs: EXP-05.

^OD-06
: Git cache path, snapshot schema, safe project/branch encoding, detached CI resolution, auth, revision ancestry, synchronized update/retry algorithm and destination handling: EXP-06.

^OD-07
: RapidFuzz scorer, conservative candidate discovery, thresholds, tie-breaking/limits and workload performance acceptance: EXP-07.

^OD-08
: Public configuration/directive names, exact JSON schema/failure export policy, diagnostic-to-Sphinx logger mapping and release dependency matrix: detailed design and EXP-01, EXP-02, EXP-03, EXP-04, EXP-05, EXP-06, EXP-07, EXP-08.

^OD-09
: Filetree coexistence, native TOC fallback and eventual strict dogfood build: EXP-08.

^OD-10
: PyPI package name/publisher setup, protected tags, full CI and actual release smoke evidence: before release.

^OD-11
: Stable embedded reStructuredText and local CSV source adapters, native table/container equivalence, exact source spans and safe quoting-preserving allocation, supported Sphinx Design versions: EXP-09. Native colon-fenced eval-rst incompatibility addressed by the supplemental dispatch in the adapter increment; broader source provenance and version-matrix verification remains open.

^OD-12
: Graphical text extraction boundaries, PlantUML/Mermaid local includes, SVG text, Draw.io compression and authoritative embedded model, bounded safe parsing and format-native locators: EXP-10. No definitions, typed edges or write-back in figures.

^OD-13
: Effective transitive resource graph, placement/physical occurrence schema, resource cache/dependency invalidation, document/figure destination projection and actual output equivalence: EXP-11. No mandatory graphical element hyperlinking.

^OD-14
: Datatemplates compatibility (EXP-12): confirm native extension compatibility, invocation/render provenance, template/data dependencies and invalidation, semantic scope parity, supported versions and extension load order. Read-only semantic input supports completed definitions and references; no inverse rendering or allocation from generated tokens.

Proposed refinements: preserve internal segment boundaries while normalizing delimiter type in numbered families, and separate singleton from numbered keys; the requirements provisionally exclude numeric-only numbered identifiers. These are explicitly identified so they can be reviewed rather than silently assumed. Previously supported first-free allocation or arbitrary conjunction options are optional, not default and not needed for first-release acceptance unless made explicit in detailed design.

## Handover and execution plan

Use this document as the implementation backlog and status ledger. Follow the [development methodology](00-development-methodology.md). Start with the [documentation index](index.md), then read the [user guide](01-user-guide.md), [requirements](02-software-requirements.md), [design](03-software-design.md), [test specification](04-software-test-specification.md) and [feasibility plan](05-feasibility/index.md). The requirements govern product behavior; the design records agreed choices and explicitly provisional mechanisms; experiments and tests provide evidence. Historical material is informative only. No chat history or access to the former repository is required.

All checkboxes below are outstanding unless supported by recorded evidence. Keep this ledger current in the repository: link completed tasks to decisions, commits, test results and reproducible evidence; do not mark a gate passed on the strength of a proposed solution. The implementer may resolve engineering choices consistent with the requirements; obtain product-owner agreement for altered observable behavior, normative contradictions or scope changes and update the affected specifications and tests together.

### 1. Confirm the normative baseline

- [ ] Review all 50 requirements, 38 verification scenarios, design decisions and open decisions; establish the reviewed baseline commit. Resolve any inconsistencies between the guide, requirements, design and tests.
- [ ] Explicitly confirm the provisional numeric-only identifier exclusion, compound-family segment boundaries and distinction between singleton and numbered family keys (OD-01). Decide whether optional first-free allocation and arbitrary conjunctions are in the first version; do not silently substitute them for required defaults.
- [ ] Make support for multiple simultaneous zero-valued allocation definitions explicit in requirements, guide and tests: within one block only one defining anchor is permitted; multiple eligible blocks in the same file, multiple files and multiple numbered families must be handled in one valid batch. Multiple identical pending tokens are requests, not completed duplicate identities. Cover mixed padding/delimiters, occupied and reserved slots, deterministic source ordering, digit growth and no-op reruns (REQ-008–REQ-013, TST-11–TST-13). Resolve any ambiguity with the product owner before freezing the acceptance fixtures.
- [ ] Turn scenario descriptions into concrete input/expected-output fixtures, including grammar and punctuation, malformed and protected syntax, nested scope precedence and source positions, case/slot collisions, batch allocation, relationship declaration/direction/vocabulary, diagnostics, Git branch fallback and generated views. Specify the exact expected model, warnings and absence of unintended artifacts/edges. Include the directive compatibility matrix and read-only diagram/CSV/rST format profiles, explicit unsupported contexts and resource placement cases. Verify requirement-to-test trace coverage after every normative change.

**Exit:** reviewed, internally consistent normative baseline; approved outstanding product choices; traceable and objectively testable acceptance criteria. Technical experiments may proceed while product choices are being reviewed, but do not freeze dependent behavior prematurely.

### 2. Establish the development environment and contribution workflow

- [ ] Create the repository/package layout, pyproject.toml, committed uv.lock, test directories, tools/chronver.py and production CI/release workflows described in design section 7. The Tracey-enabled documentation workflow exists already. Adopt sphinx-filetree's existing tooling and conventions where applicable; confirm package name, license, dependency bounds, and tag-derived setuptools-scm metadata. Use uv as the development workflow, not a runtime dependency.
- [ ] Establish reproducible bootstrap documentation builds: MyST and sphinx-filetree from PyPI, or a pinned direct Git dependency recorded in uv.lock when filetree is unavailable on PyPI. Ordinary native toctree fallback is interim only. Resolve the previously blocked dependency installation; run strict Sphinx HTML and LaTeX/PDF builds using the howto document type and the pinned TinyTeX distribution, recording results and retaining both artifacts. Do not enable unimplemented Tracey features prematurely.
- [ ] Use incremental commits for minor development steps; use feature branches for major steps, with coherent intermediate commits, tests and direct merges into the default branch (main). During initial production-grade first-version development, use no pull requests. Preserve reviewable history and keep main buildable; do not bypass test/release gates. After the first production-grade version is accepted and the maintenance phase begins, switch to a pull-request-based workflow as specified in design section 7.
- [ ] Create a contributor's guide (CONTRIBUTING.md, linked from README). Document environment setup, uv commands, code/test/documentation conventions, issue/decision and requirement/test traceability, fixture and feasibility evidence conventions, incremental commits, feature-branch/direct-merge workflow for initial development, transition to maintenance pull requests, CI/quality gates, ChronVer/tag/release rules and safe handling of source edits, Git inventory and credentials. Keep it aligned with project policy; verify a new contributor can follow it on a clean checkout.

- [x] Establish shared source-quality conventions in CONTRIBUTING.md, AGENTS.md and CLAUDE.md; root Markdownlint CLI2 and Ruff configurations, locked dependencies, VS Code integration and independently path-filtered, non-mutating CI lint/format checks. Preserve archived experiment code and fixed parser inputs by narrowly scoped exclusions. Enforce aligned pipe tables including delimiter rows.

Local quality-baseline verification (2026-12-27): locked npm and uv installation; Markdownlint CLI2 0.25.0 (Markdownlint 0.42.2), zero findings in 17 maintained Markdown files and 17 tables realigned without changing cell content; Ruff 0.17.8, zero lint or formatting findings in 11 maintained Python files; 12 passing pytest tests and successful wheel/sdist build. Strict bootstrap HTML and TinyTeX howto PDF (58 pages at the time of this check) passed. A disposable MyST fixture preserved definition lists, both directive fence styles, list tables, inline code and escaped pipe-table content after automatic Markdown fixes. The independent WP-2 link probe verified four distinct native anchors, eight HTML links and eight PDF links, including a heading bookmark. The original historical snapshots and fixed parser input files remain unchanged. The actual CI runs on the feature branch remain the integration gate; this local evidence does not close the final dogfood or release tasks.

**Exit:** reproducible development setup, bootstrap documentation results recorded, documented contributor workflow and CI foundation. A bootstrap build is not final dogfooding.

### 3. Resolve feasibility and freeze the detailed design

Execute the current experiment plan, not the superseded historical probes. Use disposable fixtures and remotes, and record commands, versions, OS, expected/actual results, diagnostics, artifacts, measured limitations and decisions in the feasibility documentation.

- [ ] EXP-01 / OD-01 (partial WP-1 evidence): parser hook, lexical boundaries and protected contexts, numeric-only safeguard, family grammar, supported MyST/Sphinx versions.
- [ ] EXP-02 / OD-01, OD-02 (partial WP-1 evidence): complete structural scopes, nested precedence, Setext, detached anchors and includes, source byte/line/column provenance.
- [ ] EXP-03 / OD-03: case-distinct native destinations, collisions, actual HTML and PDF link targets and safe bookmarks.
- [ ] EXP-04 / OD-04: explicit CLI and live-save allocation, deterministic multi-request plans, source safety, locking, Windows replacements, race/partial-write reporting and convergence.
- [ ] EXP-05 / OD-05: Sphinx lifecycle, cache schema, invalidation, worker merge, removal and incremental/parallel equivalence.
- [ ] EXP-06 / OD-06: inventory schema and cache, safe path encoding, branch and project identification including detached CI, validated offline fallback, authentication, destination provenance, revision ancestry and safe concurrent synchronization.
- [ ] EXP-07 / OD-07: RapidFuzz scorer, conservative candidate discovery, thresholds, tie-breaking/limits, realistic performance and precision acceptance targets.
- [ ] EXP-08 / OD-09: filetree integration, virtual navigation and actual strict HTML and TinyTeX article-style LaTeX/PDF (howto) feasibility.
- [ ] EXP-09 / OD-11 (partial evidence recorded): verify the supplemental colon-fence eval-rst dispatch across the supported matrix; implement source-aware position capture independent of doctree line numbers, then adapter contracts and actual table/directive variants, glossary and Sphinx Design scope, embedded reStructuredText, local CSV exact byte-preserving allocation; no spreadsheet support.
- [ ] EXP-10 / OD-12 (partial evidence recorded): expand beyond the constrained grammar/codec fixtures to complete supported label syntax and safe bounded resource handling for reference-only embedded/external PlantUML/Mermaid, SVG and compressed/uncompressed Draw.io, embedded Draw.io SVG model deduplication, source hashes and negative controls for definitions/typed edges/write-back; record limits and safe parsing.
- [ ] EXP-11 / OD-13 (partial evidence recorded): build on demonstrated master env-updated extraction, resource dependency recording, worker merge and stale-placement purge; finish transitive supported resource discovery, placement ownership and provenance, dependency changes and reuse, native figure links, clean/incremental/parallel equivalence.
- [ ] EXP-12 / OD-14: investigate sphinxcontrib.datatemplates integration before freezing the adapter contract; implement read-only semantic observation and dependency/provenance handling, test TST-38 with actual native HTML/PDF and clean/incremental/parallel builds.
- [ ] Close OD-08: specify public configuration names/defaults, CLI syntax and exit status, directives/options, built-in multilingual predicate and conjunction vocabulary and optional customization, relationship directions/constraints, versioned JSON schema/ordering/failure behavior, stable diagnostic codes and native Sphinx severity/logging, internal module interfaces and supported platform/Python/Sphinx/MyST matrix. Update guide, requirements, design and test fixtures consistently.
- [ ] Review all risks in design section 8 and record dispositions. If an experiment disproves a proposed mechanism, adjust the design; if a requirement cannot be satisfied, seek explicit approval for a normative change rather than silently dropping it.

**Exit:** reproducible feasibility evidence and accepted remaining design decisions for each affected implementation workstream. No irreversible mechanism choices based solely on historical results.

### 4. Implement the production package incrementally

Implement independent unit tests and actual Sphinx integration tests with each workstream; every normative requirement must be covered, not just the examples below. Use the architecture and interfaces finalized in the preceding gates.

- [ ] Source discovery, parser/definition detection, protected contexts, structural scopes, provenance and diagnostics (REQ-001–REQ-007, REQ-021, REQ-036).
- [ ] Global registry, family/slot inference, exact reference classification and ownership, explicit typed relationships, multilingual vocabulary, graph model, constraints and similarity diagnostics (REQ-005–REQ-009, REQ-014–REQ-021, REQ-027–REQ-028, REQ-042).
- [ ] Shared allocation planner and explicit authoring CLI/live-save workflow, including batch requests, dry run, complete-corpus validation, locks, safe per-file edits and failure handling (REQ-008–REQ-013).
- [ ] Native Sphinx/MyST labels, HTML/PDF presentation and links, JSON export, index/list/next-ID/trace matrix views, deterministic filtering and rendering (REQ-022–REQ-027).
- [ ] Git inventory, branch selection, offline cache, external identities/destinations, committed validated publication, concurrency and failure handling (REQ-029–REQ-035).
- [ ] Implement source-format adapters for supported native directive/table variants, glossary/Sphinx Design/unknown structures, embedded reStructuredText and CSV with guarded exact edits (REQ-043–REQ-044). Explicitly exclude Excel and remote data sources.
- [ ] Implement read-only graphical adapters, effective resource graph and safe extraction with physical source/placement provenance, generic reference attribution, authoritative Draw.io SVG model, figure-caption/owner navigation and JSON/views (REQ-045–REQ-049). Prohibit graphical definitions and all source mutation, including in live allocation.
- [ ] Implement native datatemplates interoperability (REQ-050) and verify TST-38 before release; preserve template/data bytes and exclude Tracey-generated outputs.
- [ ] Global lifecycle and incremental/parallel rebuilding, invalidation, generated-output isolation and builder-independent model (REQ-036–REQ-037).
- [ ] Packaging, runtime independence, bootstrap and progressive dogfooding, documentation and development/release infrastructure (REQ-038–REQ-041); keep the user and contributor guides accurate as interfaces stabilize.

**Exit:** implemented requirements with unit and integration test evidence, no knowingly incomplete mandatory feature hidden behind a successful build. Major features merged into main without pull requests under the initial-development workflow.

### 5. Verify the integrated first production-grade version

- [ ] Execute all current TST scenarios and subfixtures; report pass/fail, environment, exact commit and evidence. Recheck full requirement coverage; every mandatory requirement needs passing evidence or a formally approved normative change.
- [ ] Scope conformance release gate: verify the exact native structural extent, context, containment and exclusive reference ownership for every mandatory supported context and boundary placement (REQ-003, REQ-004, REQ-015); require both positive witnesses and adjacent negative controls, including protected descendants, nested scopes and cross-format cases. Execute the scope-conformance fixtures and remaining adapter/feasibility gates on the supported matrix; no recognition-only test or incomplete evidence qualifies.
- [ ] Exercise real HTML and compiled PDF, including actual native/Tracey/external destinations, clean/incremental/parallel outputs and invalidation on document/configuration/snapshot changes. Test production dogfooding strictly with both extensions and independent fixtures; require the full HTML output and compiled article-style PDF from TinyTeX (record release/package/tool provenance and archive both); no fallback-only build qualifies. Check directive variants and graphical reference-only behavior including caption definitions, reused figures, unused assets, changed dependencies, SVG/model duplicate suppression and original graphical source hashes across all operations.
- [ ] Verify non-destructive source and inventory operations, unsafe/invalid data rejection, offline and concurrent updates, secret-safe logging, path traversal/symlink safeguards, partial failures and recovery in isolated fixtures. Document limitations such as unsaved editor buffers and cross-branch allocation conflicts.
- [ ] Run the supported Linux/Windows dependency matrix, including installed-package runtime without uv or PDF tools; measure realistic corpus runtime/memory and similarity precision against the approved acceptance bounds.
- [ ] Review final code, test evidence, requirements/design/guide consistency, dependency/license metadata, installation/upgrade instructions, known limitations and contributor onboarding. Resolve release-blocking defects and repeat affected tests. Update README status only when supported by evidence.

**Exit:** all normative release acceptance criteria met with reproducible evidence; production version candidate and documentation ready for release review.

### 6. Establish and execute the release procedure

- [ ] Close OD-10: confirm PyPI project name, repository permissions, protected tags, protected publishing environment and PyPI Trusted Publishing OIDC configuration. Obtain maintainer/admin action where required; never commit secrets.
- [ ] Verify CI on main and feature branches during initial development; require successful checks before the direct merge. Test release-gate failures (invalid tag/date/counter/reachability, failed builds, untagged commit) without publishing. Validate ChronVer exactly as specified in design section 7.
- [ ] For an authorized release, create the immutable ChronVer tag reachable from main; run the full tag-gated tests, strict self-documentation, and wheel/sdist build. Verify both distributions' metadata and installation, including rebuilding the sdist without Git metadata. Publish only the exact verified distribution artifacts via the protected OIDC job.
- [ ] Confirm published package version and installability from PyPI; record release tag, exact commit, workflow provenance and evidence. Follow the specified retry/new-tag policy on failure. Do not claim publication until confirmed.
- [ ] Record first-version acceptance and transition to maintenance. Update CONTRIBUTING.md and CI/branch protection as necessary to require the pull-request workflow (review and successful CI before merge); preserve tag-only publication rules. Subsequent fixes/enhancements follow that workflow.

**Exit:** first production-grade release accepted, verified published artifacts (when release authorized), handover evidence complete, and maintenance contribution policy in effect.

Package and test infrastructure is bootstrapped (uv lock, pytest, development wheel/sdist, Linux/Windows CI and contributor guide). The extension deliberately fails closed until semantic integration is ready. [WP-2](05-feasibility/03-04-link-allocation.md) records partial EXP-03/EXP-04 evidence; native pending references and explicit case-preserving targets work in the selected actual PDF/HTML fixture, and planned byte edits work from prevalidated observations. No production semantic implementation, release tag or package publication is claimed. Partial EXP-09–EXP-11 results and their limitations are recorded in the [experimental report](05-feasibility/09-11-source-adapters.md). WP-1 extends evidence for EXP-01, EXP-02 and EXP-09: [parser observation and physical provenance](05-feasibility/01-02-09-parser-provenance.md). [WP-1 round 2](05-feasibility/01-02-09-adapter-followup.md) demonstrates selected lexical/family semantics, transformed pipe cells, recovered directive titles, native rST observations and dialect-aware CSV byte maps on two exact dependency stacks. Prioritize automatic invocation provenance, full lexical/protected-context coverage, complex scope precedence and transformation maps, then integrated multi-format edits and typed-edge parity. Start independent package/test infrastructure and EXP-03/EXP-04 feasibility without treating the remaining WP-1 gates as closed. EXP-09 native PDF compilation now passes in TinyTeX; no semantic PDF link or full adapter gate is closed.

## Original baseline checks (documentation only)

Static check: 125 distinct active specification item definitions, 42 requirements and 31 planned verification scenarios, each requirement referenced by at least one test; no duplicate IDs, unknown requirement references in the test specification or missing active-document relative links. Bootstrap conf.py syntax compiled. The historical tracked-file snapshot comprises 124 files with original Git blob SHA verification. A strict Sphinx HTML build was attempted using the offline dependency cache, but Sphinx/MyST were unavailable; no rendered HTML or PDF check was completed in this environment. These results do not constitute production Tracey verification.

## Expanded baseline checks (documentation only)

2026-12-26 static verification: 154 distinct active item definitions (49 requirements, 21 design decisions, 7 ADRs, 16 risks, 37 test scenarios, 11 experiments and 13 open decisions). All 49 requirements are referenced in the test specification; no duplicate active IDs, missing relative document links, unclosed literal fences or gaps in specification item tables were detected. This checks specification consistency, not executed product tests, native Sphinx builds or feasibility evidence.

## Bootstrap documentation CI

The .github/workflows/docs.yml workflow now builds strict native HTML and TinyTeX howto PDF in independent Linux jobs and uploads the HTML, PDF and per-job build evidence separately. The pinned bootstrap environment is independent of the unimplemented package. Manual dispatch and file filters support specification review; final dogfooding and production CI/release remain outstanding. See the [repository Actions tab](https://github.com/hermesbaby/sphinx-tracey/actions/workflows/docs.yml) for actual run status and artifacts.

## TinyTeX bootstrap evidence

The earlier bootstrap exercise used the then-current manual LaTeX document configuration (superseded by howto for subsequent builds) with TinyTeX v2026.12.04 and the pinned EXP-09–EXP-11 Python dependencies. Both native HTML and actual PDF creation are recorded in docs/05-feasibility/_listings/dogfood-tinytex/ (including the package revisions, commands and output checks). The bootstrap still lacks the production Tracey/filetree extensions and independent traceability verification; EXP-08 and the final dogfood gate remain open.
