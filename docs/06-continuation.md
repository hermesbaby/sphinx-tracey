# Continuation and development plan

**DR;TL:** This is the live handover, evidence ledger and ordered backlog. The core implementation is integrated; the first production release is not accepted. The next increment closes known defects and completes existing requirements. Product-owner decisions and future architectural directions are explicit; no release or publication is authorized by this plan.

## Baseline and evidence

Reviewed source revision: [90c2ec7](https://github.com/hermesbaby/sphinx-tracey/commit/90c2ec7242adf2c9d1e2364365e0348ca758b74a), 2026-12-27. The current [requirements](02-software-requirements.md) govern behavior; [design](03-software-design.md) records accepted decisions and future directions; the [test specification](04-software-test-specification.md) defines acceptance. The [methodology](https://github.com/hermesbaby/engineering-handbook/blob/399319ca8138d0d37b02e48a7a08c656aa0a1064/docs/02-methodology.md) and CONTRIBUTING.md govern each increment. This document replaces the previous accumulation of historical status and unchecked setup tasks.

The full prior evidence ledger is preserved verbatim in [the reviewed revision](https://github.com/hermesbaby/sphinx-tracey/blob/90c2ec7242adf2c9d1e2364365e0348ca758b74a/docs/06-continuation.md). That revision records the pre-implementation and recovery history, experiment commands/results, adapter increments, scope conformance, vocabulary, i18n and PDF evidence; it is historical, not a parallel normative baseline. The former repository's 124 tracked files and original probe inputs remain preserved under the excluded feasibility historical archive. Do not remove or edit them. No access to sphinx-tracey-old or chat history is needed.

### Completed foundations

- [x] Package, uv lock, test suites, ChronVer tools, release workflow, contributor/agent guides, coding conventions and lint/format CI are present.
- [x] Core parser, structural scopes, exact registry, deterministic allocation, native links/views, JSON export, Git snapshots, similarity and lifecycle are integrated.
- [x] Independent simultaneous allocation fixture verifies mixed blocks/files/families, padding, reserved slots, digit growth and no-op behavior; the identifier-boundary increment adds explicit exhaustion rejection tests.
- [x] Native table, CSV, embedded reStructuredText, glossary, Sphinx Design and graphical adapter fixtures are present; complete scope and graphical grammar acceptance is still open.
- [x] Native datatemplates loaders, read-only generated semantics and dependency fixtures are integrated; remaining supported-version acceptance is open.
- [x] Eighteen canonical typed relationship keys and five authoring language packs are implemented, independent of output language.
- [x] Strict HTML and actual TinyTeX howto PDF dogfood with both extensions have passed CI; the new branded cover, running layout, table pagination and link checker are integrated.
- [x] Prose requirement and scenario have executable witnesses, including the definition-list form.
- [x] The new interchange concept and its six architectural decisions are documented; implementation is not implied.

### Verification status at the reviewed revision

- [Implementation run 34](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52150745914): Linux and Windows pinned-stack tests and lower Sphinx adapter compatibility passed. Standard runs permit explicit expected failures; release mode does not.
- [Documentation run 63](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52150745874): strict HTML and actual PDF with both extensions, including layout tests and independent PDF checks, passed.
- [Python lint](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52150745852) and [Markdown lint](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52150745786) passed.
- Focused review of traceability, scope and PDF layout using Python 3.12.16/Sphinx 9.1.1/MyST 5.2.0: 66 passed, three strict expected failures. The full local non-PDF regression on the reviewed runtime reported 600 passed, five skipped (PlantUML/Filetree absent), three PDF tests deselected and three expected failures. A disposable definition-list fixture confirmed the sentence-in-prose form yields only a generic edge while the separate-line form yields a canonical verification edge.
- The formal regression identifies 48 of 52 requirements and 38 of 40 scenarios as traced; it does not prove complete behavioral acceptance. At the reviewed revision the two completeness assertions and detached grid-item test were strict expected failures. The grid-item regression has since been corrected. Release invokes pytest with --runxfail.

### Reconciliation verification

Local checks on the reviewed runtime and reconciliation changes (Python 3.12.16 and the locked stack): the new numbered-binder discovery test failed before the test-infrastructure correction and passed afterward; focused traceability/layout tests report eight passes and two expected failures, and focused Filetree coexistence/traceability tests report eight passes and two expected failures. Ruff lint/format and Markdownlint pass. Strict HTML and compiled TinyTeX howto PDF with the pinned Filetree revision passed; the independent checker reported 108 pages, 1022 internal links, 865 destinations and zero problems, with no overfull vertical boxes. These checks cover the documentation and regression infrastructure, not new runtime functionality. Actual feature-branch CI remains the integration gate.

### Linguistic refactoring (feature-branch review)

The editorial increment uses [the technical writing convention](https://github.com/hermesbaby/engineering-handbook/blob/399319ca8138d0d37b02e48a7a08c656aa0a1064/docs/04-conventions.md). Its starting main revision is `1ec368963a4c3939e78b5422f6c07537cd5d6b9a`; the convention-only baseline is the identical tree of commit `44a43e84585d4829d081a50e81a02857b778b1e8`. The revision covers all 53 identified software requirements, the design decision table and architectural narrative, selected test-specification prose, and the evolution, explorer and interchange concepts. The user guide, test actions, work-package instructions and historical experiment evidence remain instructional or unchanged where appropriate. Literal fenced blocks and defining-anchor sequences are unchanged in every refactored document. No runtime, test implementation, dependency, acceptance commitment or trace change is intended.

Local verification on Python 3.12.16 and the locked stack with pinned Filetree: strict `sphinx-build -b tracey` and strict HTML builds passed. A comparison of the baseline and revised model exports (with presentation titles, line/column offsets and checkout-root prefixes normalized) preserved all 181 artifacts, zero pending requests, 834 authored reference occurrences and 351 canonical relationships, including identity, family, scope kind, containment, reference owner, relationship type/direction, evidence and source document. Both models were valid with no diagnostics. Markdownlint, Ruff lint and format checks passed. The focused trace-coverage regression reported three passes and two existing expected failures for internationalization. The full local suite reported 753 passes, one skip (native PlantUML missing), two existing expected failures and four PDF integration failures. The strict documentation PDF build generated LaTeX but could not compile with the incomplete local system TeX installation (`pdflatex.fmt` missing); the pinned TinyTeX CI gate remains mandatory. The branch is not accepted or merged, and independent semantic review and CI verification remain pending. The model comparison does not establish natural-language equivalence on its own.

Review follow-up on `d0856b332583bd2d8b84e381bd5edae0386e5661`: all eight findings were addressed in a dedicated corrective increment. The corrections restore the exclusion of extra inventory settings (`RF-01`), preserve all explicit allocation workflows (`RF-02`), require verification of CSV reparsing (`RF-03`), restore explicit model/diagnostic emission (`RF-04`), scope the graphical-source and multi-hop prohibitions (`RF-05`, `RF-06`), avoid new component responsibility assignments in the discovery and allocation algorithms (`RF-07`), and distinguish approved Release 1 capabilities from unimplemented behavior (`RF-08`). The technical writing convention now records the corresponding review lessons.

The local strict model and HTML builds, Markdownlint and Ruff checks passed after the corrections. Comparison with both the convention-only baseline and the reviewed revision again preserved all 181 artifacts, zero pending requests, 834 authored reference occurrences and 351 canonical relationships; all three models were valid with no diagnostics. The focused trace-coverage regression again reported three passes and two existing internationalization expected failures. The previous local PDF limitation remains; the corrected revision requires its own CI verification and follow-up semantic review before integration. No merge is authorized by this evidence.

Integration follow-up: the corrected branch passed [Markdown lint](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52171340359), [documentation including compiled PDF](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52171340401) and [implementation CI](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52171340328). When reconciling with main revision `0230cd11b5caf8249e1e860d06b6f5cbf0c60022`, the newer TIF wire contract takes precedence over the superseded conceptual wording in the three conflicting passages. Its schema, implementation and tests are unchanged by this refactoring. Both strict model builds are valid and preserve the same 195 artifacts, 872 authored occurrences, 358 canonical relationships, zero pending requests and zero diagnostics after normalizing presentation titles, coordinates and checkout roots. The product owner authorized integration, subject to the applicable checks on the combined revision.

The combined revision passed implementation, Python lint, Markdown lint and strict HTML CI. Its [compiled PDF check](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52172279005) detected a 2.17 pt vertical overflow. Use the flexible `needspace` reservation for framed listings instead of the exact `Needspace` break, retaining six baselines, existing padding, page geometry and the strict overflow gate. The local TinyTeX pagination experiment compiled 128 pages with 1155 internal links, 1015 destinations, no overfull vertical boxes and zero independent link/layout checker problems. The specification prose is unchanged by this presentation correction.

### User guide and reference review (feature branch)

Review baseline: `528d21f`. This documentation-only increment addresses findings `UG-00` through `UG-15`, high priorities before medium and low. The cover retains its approved identity/provenance design and names the user guide and reference, requirements, architecture and detailed design, test specification, technical feasibility and development plan. The new user reference is a separate chapter, with source and expected scope/ownership examples for all 44 positive ordinary scope-conformance fixtures and supplementary document/title, native container, grid item, included source, external CSV, graphical and generated-source cases; invalid and protected contexts are explicit. The guide provides first-project, engineering, inventory and verification workflows, with current and planned interfaces clearly separated. The reference consolidates configuration, commands, allocation, direct views, vocabulary, diagnostics and the diagnostic export. All four existing view directives have live examples using actual binder artifacts. New editable Draw.io SVG conceptual illustrations supplement the literal examples.

The executable guide/reference tests verify the actual copyable snippets and keep the documented vocabulary, diagnostics and structural witnesses synchronized with the implementation and test oracles. No runtime source, approved requirement or release scope is changed. The strict trace export of the revised binder retains the baseline's 196 artifact identities, 878 authored occurrences (including ownership and document), 360 direct canonical relationships, zero pending requests and zero diagnostics. The first HTML/model builds passed; the first compiled PDF revealed a methodology figure/table pagination conflict. Reducing the existing workflow figure's display width from 95% to 80% restored margins without changing its source or content. The new cover was visually inspected, and the corrected TinyTeX build produced 156 pages, 1201 internal links and 1589 destinations with zero link/layout checker problems and no overfull boxes. The initial full regression discovered a vocabulary-test path still referencing the old chapter; it has been redirected to the reference, preserving its exact phrase order, conjunction and parse assertions. A corrected full local regression with the pinned Python stack and TinyTeX reported 795 passed, one native PlantUML skip and the two pre-existing expected failures for outstanding release scenarios. After the supplementary native directive variants and small presentation improvements, the focused documentation, scope, relationship and trace regression reported 309 passed and the same two expected failures. Markdownlint, Ruff lint and formatting passed. Final verification and feature-branch CI remain integration gates; no merge or release publication is authorized by this evidence.

### PDF figure placement

The documentation-only configuration now requests `!htb`, following [HermesBaby product#1](https://github.com/hermesbaby/product/issues/1). The PDF workflow checks for the native placement option and compiles and validates the complete PDF. The [documentation run 52158464003](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52158464003) on [7a4580f](https://github.com/hermesbaby/sphinx-tracey/commit/7a4580f457f5a03560708097ccebbc928f7d1470) passed strict HTML, all eight PDF layout tests, the generated native placement assertion, the TinyTeX PDF build, and the independent link/layout checker (106 pages, 974 internal links, 879 destinations, zero problems). Rendered artifact review of physical pages 1, 6, 101, 103 and 104 confirmed the cover and all five numbered figures, captions, surrounding text and representative tables remain readable and within the running-page margins.

### Adaptive PDF figures

The adaptive figure policy replaces the eight manually tuned figure widths in the live binder. The repository-local LaTeX translator retains Sphinx's ordinary figure markup and measures the graphic and actual caption separately, allowing safe proportion-preserving reduction and native floating with a dedicated-page fallback. Explicit dimensions remain bounds, small raster artwork is not enlarged by default, and complex figure forms retain native Sphinx behavior. See the [methodology](00-engineering-tailoring.md#figure-placement).

Two compiled regression fixtures initially failed because the adaptive translator was missing; they now pass on A4 portrait and asymmetric US Letter landscape with the pinned Sphinx 9.1.1 and TinyTeX/pdfTeX 1.40.29. The fixtures verify long captions, preferred vector width, explicit dimensions, small raster images, the bounded remaining-space heuristic, the native fallback for legends, numbering and actual PDF destinations. All 14 PDF layout tests passed. Strict dogfood HTML, PDF and Tracey builds passed; the PDF checker reported 159 physical pages, 1201 internal links, 1641 destinations and zero problems, with no overfull boxes. Physical pages 6 and 7 show the formerly conflicting workflow figure and activity table safely occupying separate pages. The trace model retains 196 artifacts, 878 authored occurrences, 360 relationships, zero pending identifiers and zero diagnostics; its 1638 physical ranges passed the provenance checker. Ruff and Markdownlint passed locally. The feature branch remains unmerged; CI and final document approval remain separate gates.

Integration rehearsal with the current main review register: both the executable-documentation guidance and the engineering-review workflow are retained after resolving their adjacent insertion conflict. Strict HTML, Tracey and compiled TinyTeX PDF builds and both linters passed on the reconciled tree before this evidence note. The PDF had 163 physical pages, 1243 internal links, 1678 destinations, no checker problems and no overfull boxes. The combined model contained 202 artifacts (including six review findings), 899 authored occurrences, 377 relationships, zero pending identifiers and zero diagnostics; 1688 physical ranges passed the independent provenance checker. The pre-existing review findings remain open as recorded in their register; this guide increment does not accept WP-09. Remote CI is the remaining integration gate.

### PDF table presentation verification

Geometry-driven sizing increment: the isolated TeX geometry and comparative sizing tests initially failed because the geometry provider was absent. All 12 PDF layout tests then passed with Python 3.12.16, Sphinx 9.1.1 and TinyTeX/pdfTeX 1.40.29, including compiled A4 and landscape US Letter fixtures, custom paper measurements and the unavailable-geometry fallback. Strict dogfood HTML and the full compiled PDF with the pinned Filetree revision passed; the independent checker reported 108 pages, 1063 internal links, 887 destinations and zero problems. All 128 measured native heavy table rules were 481.9 PDF points (170 mm); physical pages 24 and 25 were inspected, and the LaTeX log contained no overfull boxes. This is local evidence; CI remains the integration gate. The approach is also proposed for future measurement optimization in [sphinx-latex-autotable](https://github.com/basejumpa/sphinx-latex-autotable/pull/32).

The documentation-only full-width policy is described in the [engineering tailoring](00-engineering-tailoring.md#pdf-document-identity). The focused regression initially failed on the missing full-width class, then passed all eight layout tests, including an independently compiled short/explicit/pageable table fixture. Using Sphinx 9.1.1 and TinyTeX/pdfTeX 1.40.29 with both extensions, the complete PDF rendered at 170 mm table width; representative short and multi-page tables were inspected and every measured native heavy table rule matched the text width. The build had no overfull horizontal or vertical boxes and passed the independent PDF link and layout checker. HTML remains native. This is presentation verification, not new runtime requirement acceptance.

### Standards-oriented binder

The standards, quality and tool-assurance chapters describe adoption objectives and candidate assessments, not formal conformance or additional Release 1 acceptance criteria. The methodology was renamed into the ordered introductory group; repository references, the authored navigation and the fallback toctree were updated. On the initial local integration baseline, Markdown lint, Ruff checks, strict dogfood HTML and Tracey builds passed with the pinned Filetree revision. Semantic comparison against the same baseline before the change preserved all 209 artifacts, 925 authored occurrences and 385 relationships, with no pending identifiers or diagnostics; independent checks verified 1736 physical source ranges and the interchange data. All four new SVGs were rendered and visually inspected. Sphinx generated LaTeX and the converted figures; local PDF compilation was blocked by the system TeX installation's missing format file. The change was rebased onto the newer main containing the vocabulary implementation; final combined CI remains required before integration. No release or conformance gate is accepted by this note.

### Live binder navigation

The following generated views use the current binder model rather than manually maintained copies of the artifacts. The next-number table is a guide for contributors when extending the specifications, detailed design or open technical decisions; it does not allocate identifiers. An exhausted number space is displayed as Exhausted without a proposed invalid identifier. The actual binder families are not exhausted; independent boundary tests cover that state.

```{tracey-next-id}
:family: REQ, TST, ADR, DD, OD, RSK, EXP
```

The published architectural decision titles are listed directly from their definitions.

```{tracey-list}
:family: ADR
```

The risk index provides direct outbound links to the recorded evidence and mitigations.

```{tracey-index}
:family: RSK
:columns: id, title, outgoing
```

The following matrix shows direct references from the first two parser and scope risks to the feasibility experiments. A mark denotes an authored relationship, not acceptance of an experiment or mitigation of a risk.

```{tracey-matrix}
:rows: RSK
:columns: EXP
:id: RSK-001, RSK-002
```

Local dogfood evidence for these four existing directives before reconciliation with the full-width PDF tables (the original branch passed all applicable CI): strict HTML and TinyTeX PDF with Filetree succeeded; HTML displays five numbered families, all 19 decisions, 16 risks with outbound links, and four risk-to-experiment matrix marks. The compiled PDF contains the same views (long identifiers can wrap in narrow columns); the independent checker reported 114 pages, 1133 internal links, 875 destinations and zero problems. The generated view links are not additional authored evidence. CI is the integration gate.

### Requirement review

Every current requirement is listed below, with the corresponding specified scenario(s), the formal trace status and the main remaining qualification. Traced means present in the implementation and test trace checks, not accepted. REQ-068 has an outstanding implementation and verification obligation in G3b; all items must satisfy their entire stated acceptance criteria before release.

| Requirement | Subject                          | Specified scenarios                            | Trace  | Review / remaining qualification                                        |
| ----------- | -------------------------------- | ---------------------------------------------- | ------ | ----------------------------------------------------------------------- |
| REQ-001     | Caret grammar                    | TST-01, TST-02                                 | Traced | Regression evidence; final acceptance pending                           |
| REQ-002     | Protected malformed tokens       | TST-01, TST-02, TST-05, TST-06, TST-07, TST-13 | Traced | Regression evidence; final acceptance pending                           |
| REQ-003     | Whole structural scopes          | TST-01, TST-03, TST-04, TST-05, TST-06, TST-32 | Traced | Scope witnesses; detached grid regression covered                       |
| REQ-004     | Unique non-overlapping anchors   | TST-02, TST-03, TST-04, TST-05, TST-32         | Traced | Boundary controls; full matrix open                                     |
| REQ-005     | Exact identity                   | TST-08, TST-09, TST-19, TST-23, TST-38         | Traced | Regression evidence; final acceptance pending                           |
| REQ-006     | Family inference                 | TST-08, TST-09                                 | Traced | Regression evidence; final acceptance pending                           |
| REQ-007     | Corpus discovery                 | TST-09, TST-10, TST-31                         | Traced | Regression evidence; final acceptance pending                           |
| REQ-008     | Zero-only requests               | TST-09, TST-11                                 | Traced | Regression evidence; final acceptance pending                           |
| REQ-009     | Reserved numeric slots           | TST-08, TST-10, TST-11, TST-21, TST-23         | Traced | Regression evidence; final acceptance pending                           |
| REQ-010     | Sequential allocation            | TST-11                                         | Traced | Exhaustion regression covered; final acceptance open                    |
| REQ-011     | Batch order and byte edits       | TST-11, TST-12, TST-33, TST-38                 | Traced | Batch and exhaustion regressions covered                                |
| REQ-012     | CLI and live save                | TST-12, TST-13, TST-33                         | Traced | Regression evidence; final acceptance pending                           |
| REQ-013     | Source safety                    | TST-12, TST-13, TST-33, TST-38                 | Traced | Exhaustion rejects whole batch; safety matrix open                      |
| REQ-014     | Bare references                  | TST-08, TST-10, TST-14, TST-16, TST-34         | Traced | Regression evidence; final acceptance pending                           |
| REQ-015     | Exclusive ownership              | TST-03, TST-04, TST-14, TST-36                 | Traced | Regression evidence; final acceptance pending                           |
| REQ-016     | Typed declarations               | TST-14, TST-15, TST-16, TST-17, TST-34         | Traced | Controlled prose implemented; final acceptance pending                  |
| REQ-017     | Canonical edges and reachability | TST-15, TST-16, TST-17                         | Traced | Multi-hop implemented; CI acceptance pending                            |
| REQ-018     | Typed table columns              | TST-17                                         | Traced | Regression evidence; final acceptance pending                           |
| REQ-019     | Multilingual vocabulary          | TST-15, TST-16                                 | Traced | Regression evidence; final acceptance pending                           |
| REQ-020     | Similarity diagnostics           | TST-10, TST-18, TST-31                         | Traced | Regression evidence; final acceptance pending                           |
| REQ-021     | Diagnostic provenance            | TST-02, TST-18, TST-24, TST-31, TST-37         | Traced | Exact physical positions still incomplete                               |
| REQ-022     | Visible IDs                      | TST-01, TST-19, TST-36                         | Traced | Regression evidence; final acceptance pending                           |
| REQ-023     | Native compatibility             | TST-06, TST-07, TST-19, TST-32, TST-38         | Traced | Regression evidence; final acceptance pending                           |
| REQ-024     | HTML/PDF links                   | TST-07, TST-19, TST-36, TST-38                 | Traced | Regression evidence; final acceptance pending                           |
| REQ-025     | JSON model                       | TST-20, TST-28, TST-36                         | Traced | Current scope metadata only; target TIF separate                        |
| REQ-026     | Generated views                  | TST-20                                         | Traced | Regression evidence; final acceptance pending                           |
| REQ-027     | Coverage constraints             | TST-20, TST-21                                 | Traced | Regression evidence; final acceptance pending                           |
| REQ-028     | Retirement                       | TST-21                                         | Traced | Regression evidence; final acceptance pending                           |
| REQ-029     | Inventory configuration          | TST-22, TST-25                                 | Traced | Regression evidence; final acceptance pending                           |
| REQ-030     | Branch snapshots                 | TST-22, TST-55                                 | Traced | Regression evidence; final acceptance pending                           |
| REQ-031     | Effective registry               | TST-22, TST-23                                 | Traced | Regression evidence; final acceptance pending                           |
| REQ-032     | Offline synchronization          | TST-24, TST-26                                 | Traced | Regression evidence; final acceptance pending                           |
| REQ-033     | Validated publication            | TST-25, TST-26                                 | Traced | Regression evidence; final acceptance pending                           |
| REQ-034     | Concurrent updates               | TST-26                                         | Traced | Regression evidence; final acceptance pending                           |
| REQ-035     | External destinations            | TST-23, TST-24                                 | Traced | Regression evidence; final acceptance pending                           |
| REQ-036     | Repeated/conditional content     | TST-07, TST-12, TST-27, TST-33, TST-38         | Traced | Regression evidence; final acceptance pending                           |
| REQ-037     | Incremental and parallel         | TST-27, TST-28, TST-31, TST-37, TST-38         | Traced | Full matrix remains open                                                |
| REQ-038     | Runtime/platform matrix          | TST-29                                         | Traced | Verified pinned stacks; support bounds open                             |
| REQ-039     | Version and release              | TST-30                                         | Traced | Publication not authorized or verified                                  |
| REQ-040     | Dogfood and PDF                  | TST-29, TST-30                                 | Traced | Both builders passed on reviewed baseline; final candidate pending      |
| REQ-041     | Non-destructive operations       | TST-13, TST-21, TST-25, TST-29, TST-37         | Traced | Regression evidence; final acceptance pending                           |
| REQ-042     | Performance and precision        | TST-18, TST-28, TST-31                         | Traced | Benchmark exists; precision and limits open                             |
| REQ-043     | Table and CSV/rST parity         | TST-05, TST-17, TST-32, TST-33                 | Traced | Exact-byte and adapter fixtures; matrix open                            |
| REQ-044     | Directive scopes                 | TST-06, TST-32                                 | Traced | Detached grid regression covered                                        |
| REQ-045     | Graphical discovery              | TST-34, TST-35, TST-36, TST-37                 | Traced | Bounded grammar and discovery; final acceptance pending                 |
| REQ-046     | Read-only graphical references   | TST-34, TST-35, TST-36                         | Traced | Regression evidence; final acceptance pending                           |
| REQ-047     | Placement ownership              | TST-36, TST-37                                 | Traced | Regression evidence; final acceptance pending                           |
| REQ-048     | Graphical extraction             | TST-34, TST-35, TST-37                         | Traced | Bounded label grammar; final acceptance pending                         |
| REQ-049     | Resource provenance and links    | TST-36, TST-37                                 | Traced | Regression evidence; final acceptance pending                           |
| REQ-050     | Datatemplates                    | TST-38                                         | Traced | Native loader fixtures; version matrix open                             |
| REQ-051     | Internationalization             | TST-39                                         | Traced | Localization and language destinations accepted in WP-12                |
| REQ-052     | Prose sentences                  | TST-40                                         | Traced | Sentence and line fixtures; final acceptance pending                    |
| REQ-053     | Relationship-only rows           | TST-41                                         | Traced | Native table and external registry fixtures; acceptance pending         |
| REQ-054     | TIF wire schema                  | TST-42                                         | Traced | Independent schema and packaging checks                                 |
| REQ-055     | Physical source provenance       | TST-43                                         | Traced | WP-09 byte witnesses and source state verified                          |
| REQ-056     | Exact scope fragments            | TST-44                                         | Traced | WP-09 native extents and ordered placements verified                    |
| REQ-057     | TIF export profiles              | TST-45                                         | Traced | Local reference/content and document projection fixtures                |
| REQ-058     | Build provenance                 | TST-46                                         | Traced | Git/CI and lifecycle fixtures; localized publication in WP-12           |
| REQ-059     | Unified inventory                | TST-47                                         | Traced | WP-11 migration, localized destination acceptance in WP-12              |
| REQ-060     | Independent validation           | TST-48                                         | Traced | Independent structural and semantic reader fixtures                     |
| REQ-061     | Independent Typer CLI            | TST-49                                         | Traced | Subprocess CLI, local validation and allocation regression              |
| REQ-062     | Shared analysis                  | TST-49                                         | Traced | Deterministic paths, exact gates, unknown evidence                      |
| REQ-063     | Shared Sphinx report             | TST-50                                         | Traced | Strict HTML and actual PDF links                                        |
| REQ-064     | Declarative vocabularies         | TST-51                                         | Traced | WP-14 schema, loader and strict-build acceptance                        |
| REQ-065     | Domain vocabulary examples       | TST-52                                         | Traced | Schema, composition, UML and authored-claim fixtures                    |
| REQ-066     | HTML explorer                    | TST-53                                         | Traced | Offline model, native destinations and read-only views                  |
| REQ-067     | Portable analysis                | TST-53                                         | Traced | Browser/Python parity, filters and path observations                    |
| REQ-068     | Federated Git inventories        | TST-54                                         | Traced | G3b: core implementation; full verification pending                     |

### Scenario and evidence review

The scenario groups below account for all 55 scenarios. Existing executable tests cite the scenario IDs in test docstrings; the trace regression independently checks their existence. Use the [reviewed tests tree](https://github.com/hermesbaby/sphinx-tracey/tree/90c2ec7242adf2c9d1e2364365e0348ca758b74a/tests) and the named executable fixtures and compare against the **entire** scenario specification, including its negative and boundary cases.

| Scenarios     | Executable evidence / location                                             | Disposition                                                   |
| ------------- | -------------------------------------------------------------------------- | ------------------------------------------------------------- |
| TST-01–TST-10 | `test_syntax.py`, `test_scope_conformance.py`, registry and adapter suites | Traced; remaining scope matrix open                           |
| TST-11–TST-13 | `test_allocation.py`                                                       | Traced; exhaustion regression covered; final safety open      |
| TST-14–TST-18 | `test_relationships.py`, registry, similarity, native scope/adapter suites | Traced; provenance and precision remain open                  |
| TST-19–TST-21 | `test_rendering.py`, registry and allocation suites                        | Traced; actual links passed CI; final candidate review open   |
| TST-22–TST-26 | `test_inventory.py`                                                        | Traced; existing snapshot format only                         |
| TST-27–TST-28 | `test_incremental.py`, coexistence, native scope and adapter suites        | Traced; full matrix and exact physical provenance open        |
| TST-29–TST-30 | traceability, coexistence, package, ChronVer and release workflows         | Traced; release gate fails known gaps; publication unverified |
| TST-31        | similarity and registry unit suites; tools/benchmark.py                    | Traced; acceptance limits and corpus evidence open            |
| TST-32–TST-33 | `test_source_adapters.py`, scope and adapter acceptance                    | Traced; exact mappings remain open                            |
| TST-34–TST-37 | `test_adapter_acceptance.py`, source adapters and rendering                | Traced; bounded reader, final acceptance pending              |
| TST-38        | adapter acceptance, source adapters and generated scope fixtures           | Traced; datatemplates version matrix open                     |
| TST-39        | native translation, inventory, PDF and real HermesBaby workflow            | Traced; compatibility CI pending                              |
| TST-40        | `test_prose.py`, line/cell/adapter regression suites                       | Traced; prose fixtures pass; final acceptance pending         |
| TST-41        | `test_relationship_rows.py`, inventory integration suite                   | Traced; native tables and PDF links verified                  |
| TST-42        | Independent schema checker, packaging tests                                | Traced; schema profile fixtures passed locally                |
| TST-43–TST-44 | Independent exact provenance fixtures and binder export checker            | Traced; WP-09 byte and placement witnesses                    |
| TST-45–TST-46 | `test_tif_runtime.py`, binder TIF verifier                                 | Traced; localized verification in WP-12                       |
| TST-47        | `test_inventory.py`: mixed formats, migration, evidence and PDF backlinks  | Traced; localized verification in WP-12                       |
| TST-48        | `test_tif_runtime.py`, independent schema and byte verification            | Traced; runtime positive and negative controls                |
| TST-49        | `test_analysis_cli.py`, `test_analysis.py`                                 | Traced; local verification complete                           |
| TST-50        | `test_analysis_report.py`                                                  | Traced; strict HTML and actual PDF                            |
| TST-51        | `test_vocabulary_resources.py`, `test_vocabulary_resource_builds.py`       | Traced; schema and resource verification                      |
| TST-52        | `test_domain_vocabulary_examples.py`, packaging and binder builds          | Traced; examples and diagram verification                     |
| TST-53        | `test_explorer.py`, `explorer_browser.cjs`                                 | Traced; browser CI passed on reviewed baseline                |
| TST-54        | Disposable federated inventory and real handbook/consumer fixtures         | G3b: unit and live fixtures pass; full verification pending   |
| TST-55        | Namespaced snapshots and unrelated Git content                             | G3b: verified and integrated                                  |

### Feasibility and risk review

Experiments are not marked closed simply because production fixtures exist. The original reports and historical probes are retained in the [feasibility binder](05-feasibility/index.md). Each remaining gap has an execution owner in the work-package plan below.

| Experiment | Open decision | Evidence / remaining action                                                      | Work package        |
| ---------- | ------------- | -------------------------------------------------------------------------------- | ------------------- |
| EXP-01     | OD-01         | Parser/lexical fixtures; verify approved lexical bounds and version matrix       | WP-04, WP-16        |
| EXP-02     | OD-02         | Scope witnesses, selected byte mappings; grid defect and exact scope ranges      | WP-04, WP-09, WP-16 |
| EXP-03     | OD-03         | Native actual HTML/PDF link tests; final case and bookmark matrix                | WP-16               |
| EXP-04     | OD-04         | Allocation tests and byte-edit probes; exhaustion, safety and CLI migration      | WP-04, WP-13, WP-17 |
| EXP-05     | OD-05         | Incremental/parallel fixture evidence; final lifecycle matrix                    | WP-16               |
| EXP-06     | OD-06         | Existing Git snapshot tests; migration, concurrent language metadata             | WP-11, WP-12, WP-16 |
| EXP-07     | OD-07         | Similarity tests and benchmark tool; approve realistic bounds and record results | WP-17               |
| EXP-08     | OD-09         | Dogfood HTML/PDF and Filetree fixtures passed; final release candidate           | WP-16               |
| EXP-09     | OD-11         | Native CSV/rST and grid fixtures; exact physical provenance                      | WP-04, WP-09, WP-16 |
| EXP-10     | OD-12         | Selected diagram grammar/codec tests; complete supported syntax and diagnostics  | WP-07               |
| EXP-11     | OD-13         | Placement, safe includes, reuse, dependency tests; complete discovery            | WP-07, WP-16        |
| EXP-12     | OD-14         | Native datatemplates loaders, dependencies and outputs; complete version matrix  | WP-16               |

Risk dispositions: all 16 risks remain monitored; the controls and evidence exist in varying degrees, not formal risk acceptance.

| Risks                              | Disposition / residual risk                                                                 | Work package        |
| ---------------------------------- | ------------------------------------------------------------------------------------------- | ------------------- |
| RSK-001, RSK-002, RSK-013, RSK-016 | Parser/byte/scope controls tested; complex native boundary and provenance gaps remain       | WP-04, WP-09, WP-16 |
| RSK-003, RSK-010                   | Native destination and Filetree tests pass selected stacks; repeat final matrix             | WP-16               |
| RSK-004, RSK-008                   | Source safety and exhaustion tests; unsaved-buffer limitation                               | WP-04, WP-17        |
| RSK-005                            | Incremental and parallel regressions; verify affected outputs after migration               | WP-11, WP-16        |
| RSK-006, RSK-009                   | Inventory safeguards implemented; validate migration, provenance and concurrent publication | WP-11, WP-12, WP-17 |
| RSK-007                            | Similarity controls; realistic workload and false-positive acceptance outstanding           | WP-17               |
| RSK-011                            | Tag/workflow and packaging tests; actual protected publisher setup not verified             | WP-18, WP-19        |
| RSK-012                            | Original historical files preserved; do not infer acceptance from superseded probes         | WP-16               |
| RSK-014, RSK-015                   | Read-only bounded resource controls exercised; complete grammar/discovery remains open      | WP-07, WP-16        |

### Architecture review and scope

ADR-001 through ADR-007 remain the current accepted core design (structural scope, identity/families, inventory, explicit relationships, native processing, adapter boundary and graphical reference-only policy). ADR-008 through ADR-012 and DD-23 through DD-26 are implemented Release 1 directions. ADR-013 is implemented under WP-12; native HermesBaby acceptance CI passed. ADR-014 through ADR-019 are refined by the WP-08 wire contract and schema; the TIF runtime and inventory migration are verified in WP-10/11. ADR-020 and ADR-021 govern the implemented vocabulary resources and examples. ADR-022 defines the implemented directive namespace. DD-01 through DD-22 remain the core design. The detailed implementation organization differs from the original candidate module names and is recorded in the software design.

The local builder writes the versioned TIF alongside the legacy diagnostic export. Both carry witnessed exact scope information; TIF optionally embeds scoped content and has an independent validator. Inventory writes reference-only TIF and reads legacy snapshot.json files with explicitly incomplete evidence. Distributed evidence, localized destinations, CLI queries, shared analysis, declarative vocabularies and the interactive explorer are implemented and integrated. The G3 corrective review and final production acceptance are separate gates. Do not publish extra source content by default or republish imported facts as local evidence. Preserve current branch-selection semantics during migration.

## Open technical decisions

^OD-01
: Stable MyST parser integration, protected contexts, approved ASCII-letter initial and 18-digit suffix bounds, compound family key verification, supported versions and precise Setext handling: EXP-01, EXP-02.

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

### Approved Release 1 decisions (G1, 2026-12-27)

- Identifier syntax: start with an ASCII letter; keep the existing allowed internal characters and family semantics. Limit the numerical suffix to 18 digits including padding.
- Allocation: highest occupied slot plus one only. On exhaustion emit an error and reject the entire batch before writes (REQ-010, REQ-013, WP-04). The identifier-boundary increment corrects the former 19-digit allocation defect; the WP-04 regression closure covers the read-only next-ID view and validated dry-run.
- Multi-hop traceability analysis is approved: shared on-demand analysis through CLI, Sphinx directives and HTML explorer, selected relationship types/families/project scope, direction, maximum depth, cycle-safe traversal and explanatory paths. No inferred semantic edge or claim of successful verification. See REQ-017, ADR-011, WP-13 and WP-15.
- All seven proposed features are in Release 1: TIF (WP-08/10), exact source/scope provenance (WP-09), unified Git inventory (WP-11), Typer CLI and standalone analysis/quality gates (WP-13), declarative relationship vocabulary and explicit claim discovery (WP-14), interactive HTML explorer (WP-15). Existing requirements, including i18n and typed prose, remain mandatory.
- Detailed schema/coordinate semantics, compatibility, migration, privacy/publication requirements, declaration grammar and query/interface contracts are refined and verified within their work packages before implementation. Preserve existing explicit additive vocabulary and conjunction configuration; no extra arbitrary conjunction feature is approved here. These engineering refinements are not G1 blockers; new product decisions are escalated when needed.

## Development plan

Every new or materially changed Tracey directive must be used meaningfully as a live invocation in the binder in its own implementation increment, with actual supported-builder output and specified other-builder behavior verified. This includes report directives in WP-13 and the HTML explorer directive in WP-15. Keep independent fixtures; do not treat fenced examples as dogfooding. This is a mandatory per-increment gate in the development methodology, REQ-040 and TST-29.

Follow the agreed incremental methodology, including risk-driven feasibility, executable red/green/refactor, review and CI before direct integration into main. Do not mark an acceptance gate closed on trace annotations or partial evidence alone. When updating this ledger, record the commit, actual test results, platform and retained artifacts; preserve historical evidence by immutable links rather than keeping stale unchecked setup tasks. WP labels identify this execution plan, not the historical feasibility probe names.

### Phase 1 — Consolidation

| Work package                               | Status                    | Deliverable / acceptance                                                                                                                         |
| ------------------------------------------ | ------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------ |
| WP-01 Specification reconciliation         | Approved                  | Align statuses, batch behavior, actual interfaces and design; resolve product-owner choices before dependent work                                |
| WP-02 Verification/evidence reconciliation | Reviewed; acceptance open | Inventory all 52 requirements, 40 scenarios, 19 ADRs, 12 experiments, 16 risks; retain gaps and CI provenance; correct numbered-binder discovery |
| WP-03 Backlog consolidation                | Approved                  | One current backlog and historical evidence link; verify documentation and test infrastructure before integration                                |

**G1 — Specification baseline: passed (2026-12-27).** Reconciliation and backlog reviewed, product decisions and complete Release 1 scope approved. This is specification/scope approval, not runtime acceptance or authorization to release.

### Phase 2 — Existing functionality

| Work package                       | Status      | Deliverable / acceptance                                                                                                                                                                                                           |
| ---------------------------------- | ----------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| WP-04 Core defect correction       | Implemented | Identifier bounds, exhaustion, detached grid-item normalization, next-ID boundary, physical order and allocation preflight covered; full scope/provenance and safety acceptance remains in WP-07/09/16/17                          |
| WP-05 Typed prose relationships    | Implemented | REQ-052 and TST-40: exact sentence boundaries, multilingual predicates, line/cell parity, wrapped text, provenance and negative controls; no duplicate evidence or free-form NLP                                                   |
| WP-06 Relationship authoring guide | Implemented | All five built-in phrase/conjunction tables; runnable verified authoring, direction, configuration and coverage example; view options and diagnostics documented                                                                   |
| WP-07 Graphical compatibility      | Implemented | Bounded visible label grammar and unsupported-variant diagnostics, hidden text/layer exclusion, safe resources/placement and read-only generic references; final matrix and exact ranges in WP-16/09                               |
| WP-07a Relationship-only rows      | Implemented | REQ-053 and TST-41: existing row subjects, native typed columns, no new definitions, canonical validation and provenance; independently verified; final release acceptance pending                                                 |

**G2 — Existing functionality: passed (2026-12-27).** WP-04–WP-07a implementation and focused acceptance evidence are integrated. The [PDF correction](https://github.com/hermesbaby/sphinx-tracey/commit/1ec368963a4c3939e78b5422f6c07537cd5d6b9a) passed all four CI runs: [implementation](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52168749730), [documentation](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52168749752), [Python lint](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52168749701), and [Markdown lint](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52168749787). This closes the scoped implementation phase, not final release acceptance. Explicitly scheduled i18n, graph queries, exact source ranges, full adapter/version conformance, safety/performance and WP-16/17 verification remain open; preserve REQ-017. No release authorization at this gate.

### Phase 3 — New architecture and functionality

| Work package                      | Status                  | Deliverable / acceptance                                                                                                                                                                                                                |
| --------------------------------- | ----------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| WP-08 TIF specification           | Specified               | Normative wire contract, independent schema fixtures, coordinate framing, compatibility and migration specified; runtime verification in WP-09–WP-11                                                                                    |
| WP-09 Source and scope provenance | Implemented; verified   | Native byte witnesses and ordered fragments; independent fixtures and dogfood; RF-001–006 corrected and verified; closure evidence in review register                                                                                   |
| WP-10 TIF implementation          | Implemented; verified   | Reference/content profiles, offline semantic reader, explicit byte verification, execution and revision metadata; localized and inventory integration in WP-11/12                                                                       |
| WP-11 Unified Git inventory       | Implemented; verified   | Atomic migration, branch precedence, reference-only publication, distributed evidence and backlinks, offline/concurrent/stale safeguards; localized destination reconciliation in WP-12                                                 |
| WP-12 Internationalization        | Implemented; verified   | REQ-051 and TST-39: native Locale audit, language destinations, concurrent merge, authored source language and unchanged graph; real HermesBaby workflow compatibility job                                                              |
| WP-13 CLI migration and queries   | Implemented; verified   | ADR-012 Typer migration with preserved allocation, independent validation/queries, reachability and quality outputs, exit semantics and subprocess tests; shared model contract                                                         |
| WP-14 Type discovery              | Implemented; verified   | ADR-020 and REQ-064: packaged YAML, selectable files/inline, schema, compatibility and deterministic validation; domain examples and RF-009 corrective verification                                                                     |
| WP-15 HTML explorer               | Implemented; verified   | Shared model, tables/cards/trees/matrices, backlinks, orphan findings and filtering; no 2D node-edge view, placeholders, transclusion or native MCP; HTML-only directive, offline browser acceptance and RF-010 corrective verification |

**G3 — Selected feature completion: passed (2026-12-28).** All functionality in the original G3 baseline is implemented and independently verified. Independent review of WP-13–WP-15 identified RF-009 and RF-010, both corrected and verified. G3 is closed on main at the integrated revision recorded under G3 integration review. Candidates are deferred only with explicit scope disposition. WP-08 precedes WP-09/10, WP-11 follows the TIF contract, WP-12 coordinates with inventory, and WP-13/15 consume shared semantics. Independent work may proceed after its own requirements and dependencies are resolved.

### Phase 3b — Inventory federation and Engineering Handbook

WP-20 — Federated Git inventories (open; REQ-068, ADR-023, TST-54). Allocated to Release 1 by the product owner on 2026-12-28; reviewed core implementation is integrated into main, with real handbook acceptance still open. Implement the agreed single `tracey_inventory` setting with string, list and explicit publish/consume mapping forms; migrate the existing setting according to ADR-023. Implement the approved VCS-style storage-ref locator (ADR-024), refine immutable input provenance, assess TIF compatibility and independently test cache isolation, conflicts, partial failures, safe allocation/publication and single-inventory equivalence. Implement using the normal feasibility and red/green/refactor workflow and dogfood using the Engineering Handbook with a one-way consumer dependency. Update the user guide and reference to describe the actual interface before acceptance. No existing G3/G4 obligation is removed or deemed passed by this entry.

WP-21 — Engineering Handbook preparation (integrated; independently reviewed and verified). Generalize and reorganize the existing engineering guidance inside Tracey, establish the temporary handbook and project tailoring structure, assess technology applicability including BATS, and review the extraction map, licensing scope, reusable figures, and preservation of engineering obligations and traceability. Follow the [Engineering Handbook creation plan](14-engineering-handbook-creation.md). This work can proceed independently of WP-20; no product requirement or existing release gate changes implicitly.

WP-22 — Engineering Handbook extraction (in progress; depends on accepted WP-21 and working WP-20 and WP-23). Move the reviewed handbook into its independent repository, apply MIT to executable sources and CC BY-SA 4.0 to non-code handbook content, rename Tracey's tailoring document, and verify independent publication, read-only consumer access, cross-repository references, and retention of product obligations and evidence. Record exact revisions, rights/attribution, strict builds and acceptance evidence according to the [creation plan](14-engineering-handbook-creation.md). No release or publication of Tracey is authorized by this entry.

WP-23 — Inventory snapshot namespace (integrated; independently reviewed and verified; REQ-030, ADR-025, TST-55). Adopt the fixed `.tracey/snapshots/` root before handbook extraction. Confine discovery and publication to encoded project/source-branch paths, preserve unrelated repository contents, and retain legacy-format reading within the new namespace only. Verify the layout and isolation with disposable Git repositories, independent review and CI before integration. No automatic migration of the old pre-release root.

**G3b — Inventory federation and Engineering Handbook: open (2026-12-28).** This additional gate is authorized before WP-16 through WP-19. G3 remains accepted for its original scope. WP-20 and WP-21 can proceed independently; WP-23 builds on WP-20; WP-22 requires all three. Close G3b only after the following acceptance criteria are met:

- WP-20 (including explicitly selected inventory storage branches and pinned read inputs), WP-21, WP-22 and WP-23 satisfy their specifications and are integrated; REQ-068, REQ-030 and all TST-54/TST-55 subfixtures are implemented and verified without masking failures.
- The scalar inventory configuration preserves prior single-inventory semantics, and the read-only, conflicting-input and failure controls demonstrate the required isolation and safety. The actual handbook and product-consumer example verifies one-way dependencies and external destinations.
- Independent review verifies engineering-obligation, identity and trace preservation during handbook preparation and extraction, the agreed licensing and attribution, and closure of blocking findings.
- Applicable locked tests, source quality checks, strict HTML and compiled PDF with the pinned Filetree dependency, actual rendered outputs and CI pass for the integrated revision; record exact revisions, commands and evidence. WP-16 and WP-17 reverify the expanded baseline.

The first production release still requires G4 and explicit authorization to tag and publish. The handbook's independent documentation and inventory publication are part of WP-22, not authorization to release Tracey.

### Phase 4 — Production readiness

| Work package                  | Status         | Deliverable / acceptance                                                                                                                                                                                                                                                                                                                                  |
| ----------------------------- | -------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| WP-16 Integrated verification | Open           | All mandatory scenarios and subfixtures pass unmasked; scope extent/context/containment/exclusive ownership witnesses and negative controls; Linux/Windows dependency matrix, native links, actual strict HTML and TinyTeX howto PDF with both extensions, clean/incremental/parallel and actual installed wheel/sdist; record exact commit and artifacts |
| WP-17 Quality and performance | Open           | Realistic runtime/memory and similarity precision limits/results; safety, invalid inputs, cache/offline/concurrency, path/secret safeguards, partial failures/recovery; review risk dispositions                                                                                                                                                          |
| WP-18 Release preparation     | Open           | Review documentation/code/test evidence, license and onboarding; OD-10 protected tags/environment, OIDC publisher, tag/date/counter/reachability, failed builds and untagged dry controls; no publication                                                                                                                                                 |
| WP-19 Release and maintenance | Not authorized | On explicit authorization tag immutable ChronVer on main, verify release jobs and exact distributions, publish only tested artifacts; confirm PyPI version and installation, record provenance and switch to maintenance PR/review workflow                                                                                                               |

**G4 — Production release:** all mandatory release criteria pass with reproducible evidence, no outstanding expected failures or prohibited publication paths. Explicit product-owner authorization required for tagging and publishing. Follow the design release retry/new-tag policy. Preserve the final HTML and PDF and actual release evidence.

### Deferred or excluded

The explorer and automatic relationship-type discovery are approved for Release 1; multiple-level projections, semantic diff and additional adapters are later ideas. Native MCP, placeholder artifacts, artifact transclusion, mandatory project-wide catalogs, general note management and 2D node-edge explorer rendering are not planned. Spreadsheet semantics, arbitrary NLP, graphical source write-back and certification claims remain excluded from the current requirements.

### Integration and next step

WP-08 specification increment (REQ-054–REQ-060, TST-42–TST-48): the version-specific Draft 2020-12 schema defines the independent wire format; the binder fixes Unicode-code-point coordinates, original-byte provenance, fragment and scope states, content digest framing, explicit validity/completeness, semantic invariants, privacy projection and read-first migration. Three positive fixture profiles, 26 structural rejection cases and independent UTF-8/CRLF byte witnesses pass using the separate pinned JSON Schema validator. The package schema is included in distribution checks. Runtime requirements are explicitly outstanding and remain strict release gates; no directive behavior or existing export/inventory writer changed. WP-09 uses this contract next.

G2 PDF correction: [documentation run 52167090143](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52167090143) compiled the relationship-only row increment but rejected a 1.21 pt vertical overflow at a continued framed listing. Configure 2 pt vertical listing padding instead of the default 3 pt; keep horizontal padding, page geometry, framed listing continuation hints and the strict overflow gate unchanged. The local TinyTeX build with Filetree now has no overfull vertical boxes, 118 pages, 1097 internal links, 983 destinations and zero link/layout checker problems. Implementation, Python lint and Markdown lint passed on the prior increment. The correction's implementation, documentation and both lint workflows passed; final cross-platform release acceptance remains separate.

Relationship-only table increment (REQ-053, DD-06/DD-07, TST-41): the initial ten integration fixtures reproduced missing or misattributed typed edges. The implemented collector observes the first cell independently of structural ownership and the registry resolves its subject; unresolved numbered or ambiguous candidates and conflicting explicit subjects do not fall back. The model export preserves subject and header locations in addition to target evidence. All 15 focused fixtures passed, covering native tables, multiple columns, inverse and neutral vocabulary, singleton subjects, external registry, generic ownership, invalid endpoints, clean/incremental/parallel builds and compiled PDF links. The guide contains a live relationship-only row linking the existing scenario and requirement. Strict HTML and compiled PDF with the pinned Filetree revision passed; the independent PDF link and layout checker reported 118 pages, 1098 internal links, 983 destinations and zero problems. Full locked Linux suite with TinyTeX and Filetree: 755 passed, one native PlantUML skip and two existing i18n expected failures; the separately rerun final focused set included two additional cases (directive table and compiled relationship-row PDF). Ruff and Markdown lint passed. CI and full release acceptance remain separate gates.

WP-07 completion increment: the existing XML and native diagram-resource discovery/placement adapters now use a bounded lexical PlantUML and Mermaid reader for visible labels, escaped and multiline text, reverse arrow captions, notes, legends and sequence control labels. Unsupported recognized variants fail with diagnostics rather than implying completeness. The reader excludes HTML label attributes, hidden inline SVG/HTML text and Draw.io logical hidden layers, validates page/cell identities and handles visible fallback text. Ten new integration cases cover positive/negative grammar, read-only byte preservation and hidden content. Exact revision-specific ranges, full renderer-language/stylesheet evaluation (outside the supported reader subset), and final cross-platform acceptance are not implied. No directive behavior changed.

WP-06 completion increment: the existing five-language vocabulary tables are checked against the actual registered language packs. The user guide now includes a copyable, self-contained strict-build example with custom neutral vocabulary, exact direct verification coverage, incoming index and matrix, duplicate-evidence and containment explanations, actual view options, export and troubleshooting. The new integration fixture reads the configuration and Markdown directly from the guide, tests the exact edges, evidence, HTML views and a strict negative coverage result. The planned report/explorer interfaces remain expressly distinct from implemented directives. No runtime directive changed.

Problem-resolution vocabulary increment (REQ-016–REQ-019, REQ-052; DD-07; TST-15–TST-17, TST-40): add distinct `fixes`, `solves` and `resolves` keys to all five language packs and list every built-in alias and conjunction in the user guide. The initial focused run reproduced 34 failures for the missing vocabulary, configuration collisions and exported typed edges. After implementation, focused grammar and prose tests passed (261), including a reference-table synchronization test, multilingual forward/inverse declarations, distinct exported edges and inverse table headers. Full locked Linux suite with the pinned TinyTeX toolchain: 713 passed, one native PlantUML skip, two previously recorded expected failures; Markdown lint, Ruff checks, wheel/sdist build and eight PDF layout tests passed. Strict dogfood HTML and compiled PDF passed with Tracey and pinned Filetree; the PDF had 111 pages, 1,063 internal links, 900 destinations and no checker problems, and the five language tables were extracted and checked. No directive behavior changed. Overall Release 1 acceptance and CI matrix remain separate gates.

WP-04 grid fix integrated at [b8c2713](https://github.com/hermesbaby/sphinx-tracey/commit/b8c2713a9d58d048433dcf0921ab57cb11fdd086); all four GitHub checks passed, including [implementation](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52156101353) and [documentation](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52156101409). Local full non-PDF tests: 637 passed, one skipped, three deselected and two expected failures. The old grid expected failure is now an ordinary passing regression.

WP-05: the initial test run reproduced missing sentence recognition and a partial wrapped conditional claim. The shared vocabulary matcher now processes complete prose sentence spans, preserving source mention positions, with existing line/cell forms and direct generic graphical references. The acceptance fixtures cover multilingual predicates, wrapped text, quotes and other negative cases, definition-list scope, tables, generated content, embedded rST and incremental/parallel builds. Three informational cross-reference sentences in the binder were rephrased because they had no implicit subject; the existing diagnostic was retained.

WP-04 completion increment: red/green fixtures reproduce an invalid 19-digit next-ID suggestion, a successful dry-run of an out-of-project edit and stale snapshot, alias-based allocation ordering, and stale reference-only document, include, CSV and graphical inputs. The fixes share the preflight across dry-run and write mode, resolve physical paths before ordering, retain observed source snapshots (including native template inputs and graphical dependencies), and render Exhausted without generating an invalid ID. All 18 focused cases passed on the base increment before reconciling the concurrent multilingual relationship change. Strict HTML and TinyTeX PDF dogfood with Filetree passed; the live next-ID view exposes seven real numbered families (including detailed-design and open-decision families). The independent PDF checker reported 109 pages, 1068 internal links, 886 destinations and zero problems. Exact revision-specific ranges, full adapter/version conformance, source races outside cooperating locks and release acceptance remain tracked by their existing work packages.

WP-04 grid-item increment: the original strict failure was reproduced; native validation runs during nested parsing before the collector. The fix preserves the authored marker observation while moving the marker-only paragraph inside the preceding native item, with no warning suppression. Regression witnesses cover MyST colon/backtick and embedded rST, unchanged scope membership and ownership, original marker location, negative native validation, byte-preserving allocation and real HTML.

G1 was integrated at [987eb24](https://github.com/hermesbaby/sphinx-tracey/commit/987eb244c2eef3f95540a3bc4b9e333658e3e154). Implementation ([run 52154423277](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52154423277)), documentation ([run 52154423368](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52154423368)) and Markdown lint ([run 52154423294](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52154423294)) passed. Local strict dogfood HTML and TinyTeX PDF passed (109 pages, 1,025 internal links, 870 destinations, no checker problems); the non-PDF test run on Linux reported 605 passed, one skipped, three deselected and three known expected failures.

WP-04 identifier-boundary increment: focused tests first reproduced the incorrect acceptance of digit-leading candidates and 19-digit assignments (11 failures), then passed after enforcing the initial-letter rule and checking the numerical bound before returning any allocation plan. The tests cover the last valid slot, occupied definitions and unresolved references, same-family batch exhaustion, unrelated requests, byte and mtime preservation, explicit CLI, dry-run, cached live-save, malformed source candidates and invalid imported identities. The grid-item defect was addressed in the subsequent increment. Full scope and physical provenance acceptance stays open in the explicitly scheduled later work packages.

G1 approved scope without a runtime acceptance waiver. Phase 2 WP-04 closes the identified core defect regressions: identifier bounds, exhaustion, detached grid-item normalization, next-ID exhaustion, physical path ordering and preflight of observed source snapshots in both allocation modes. WP-05 implements controlled prose sentences. WP-06 supplies a tested guide and WP-07 defines and implements a bounded graphical label subset. WP-07a implements relationship-only table rows; exact revision-specific provenance and full acceptance stay open. Update the requirements, design, test specification and user guide together for any normative change. Every work package must record applicable lint, full test, build and CI results separately from historical evidence.

WP-09 provenance (REQ-055, REQ-056, TST-43, TST-44): native parser and
adapter observations identify original-byte ranges, Unicode-code-point
coordinates, SHA-256 identities, whole structural extents and ordered
fragments with invocation chains for repeated or nested includes. Native
Markdown, supported table and CSV formats, embedded rST, glossaries,
footnotes, listings and design containers use their native boundaries.
Unwitnessed or transformed content remains explicitly partial, generated or
unavailable, not reconstructed. The Git source observation compares bytes
against the immutable tree rather than the index or checkout status.
The legacy diagnostic export carries these facts; it is not the TIF writer.
Independent fixtures exercise the physical bytes, CR/LF/CRLF, repeated and
protected text, staged and unstaged Git changes, native locators, generated
dependencies, missing/unsafe inputs, and clean/incremental/parallel reads.
The guide's identified physical-provenance section includes an actual
separate authored file; the documentation workflow builds the semantic
export and independently checks its original byte ranges and placement.
The runtime TIF validation, inventory migration and broader release/version
matrix remain the separate WP-10, WP-11 and WP-16/17 gates.

The WP-09 implementation revision [0fd009a](https://github.com/hermesbaby/sphinx-tracey/commit/0fd009a74c296acf72f01a32acd5e7faef82987c)
passed [implementation CI](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52172955940)
on Linux and Windows, including native-adapter and independent TIF schema
checks, [documentation CI](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52172955913)
including HTML, compiled PDF and the dogfood provenance check,
[Python lint](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52172955943)
and [Markdown lint](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52172956014).
The locked local Linux suite passed 788 tests with one native PlantUML skip
and two expected failures for outstanding release requirements. The local
dogfood verifier checked 1638 physical ranges. The integration revision
preserves the subsequent main-branch specification-language refactoring
and flexible PDF listing reservation without modifying the WP-09 runtime.

Independent WP-09 review (2026-12-27): the [review register](99-review-findings.md) records RF-001 through RF-006 against the reviewed baseline, including two blocking findings concerning cross-file scope boundaries and generated content provenance. Implementation and previously passing CI evidence remain recorded above; the corrective increment below closes these findings. Use the register for individual closure evidence.

WP-10 runtime TIF and corrective provenance acceptance (REQ-054–REQ-058,
REQ-060; TST-42–TST-46 and TST-48): the reference-only default and opt-in
content-inclusive exporter preserve the observed source bytes and ordered
fragments, authored relationship occurrence evidence and explicit validity
and completeness. The independent offline reader validates the bundled
schema and semantic invariants; explicit byte checking never retrieves
sources implicitly. RF-001–RF-006 were corrected and independently verified
in the same increment. Nested include boundaries, native generated
dependencies, protected inline text, reversible CSV encodings and the
44-case exact scope membership matrix were verified. The integrated
[revision a0f1baa](https://github.com/hermesbaby/sphinx-tracey/commit/a0f1baa276eec0cdaa12b83622dbede439d52687)
passed all checks: [implementation](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52178671128)
on Windows and Ubuntu, native-adapter and independent TIF schema checks;
[documentation](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52178671203)
including HTML, compiled PDF and TIF dogfood;
[Python lint](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52178671285)
and [Markdown lint](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52178671150).
The locked local Linux run passed 823 tests, with one unavailable native
PlantUML dependency and two expected failures for outstanding inventory and
localized acceptance. The independent strict binder check validated 202
artifacts and 24 source files. WP-11 and WP-12 own distributed and localized
integration; WP-16/17 remain full release acceptance gates.

Independent WP-11 fallback review: RF-007 records the mixed-format default-branch conflict that was silently resolved by the original fallback implementation. The regression initially failed, then passed after evaluating every validated default-branch declaration rather than only self-declared defaults. The complementary fixture verifies an invalid declared default is reported as invalid rather than missing and that an explicit matching branch remains exclusive. Three focused cases and all 53 inventory tests passed locally, including compiled PDF links with pinned TinyTeX. Ruff lint/format and Markdown lint passed; integration requires the applicable CI checks.

WP-11 integration: [revision f2bc278](https://github.com/hermesbaby/sphinx-tracey/commit/f2bc2784f4926b1113472b8cf972c1720a7358bc), including the independently corrected RF-007, passed [implementation](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52183016238), [documentation](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52183016239), [Python lint](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52183016213) and [Markdown lint](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52183016354). The exact verified revision was integrated into main. All 53 local inventory tests passed; the independent binder TIF verifier checked 203 artifacts and 28 sources. Localized acceptance remains in WP-12.

WP-12 compatibility follow-up: the real HermesBaby 2026.11.13.55 workflow resolves Sphinx 8.2.3 and MyST 4.0.1. Its reproduction failed because MyST 4 does not accept the newer native `block_text` argument. The adapter now forwards that argument only when it was supplied by the native parser, retaining the existing fail-closed provenance behavior otherwise. Three native directive fixtures and two translation fixtures passed on the older stack, and the real gettext plus repeated PO-update workflow succeeded. This workspace has no Xvfb or process-socket support for the HermesBaby HTML theme; a separate local run of the real HermesBaby CLI with only the HTML theme/templates temporarily switched to Alabaster completed all three language builds and exact anchor assertions. The unmodified default-theme HTML workflow remains a mandatory CI check. The text-only fixture skips unrelated Xvfb startup only on hosts without Xvfb.

WP-13 recovery increment: the standalone Typer interface retains allocation and adds independent validate, query and check commands. One engine implements project-qualified deterministic paths, depth and relationship filters, incidence-based orphans, exact coverage gates and explicit incomplete evidence. The live report uses that engine and native destinations, including compiled PDF. The subprocess suite checks read-only behavior, no Sphinx import, no network/process activity, source-byte verification and exit statuses. Full workflow acceptance remains pending.

WP-12 integration: [revision 0d161ee](https://github.com/hermesbaby/sphinx-tracey/commit/0d161eec2babcc05d4594c5d9bfe607e5b0db8e7) passed [implementation](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52184848362), including the exact pinned HermesBaby integration and Linux/Windows jobs, [documentation](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52184848311), [Python lint](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52184848316) and [Markdown lint](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52184848285). The exact revision is integrated into main. All 131 targeted local tests passed.

WP-13 local full run initially exposed a nondeterministic test-fixture failure: Git's background maintenance removed its own transient `.git/objects/maintenance.lock` between source snapshots. No authored file changed. Disposable integration repositories now disable automatic Git maintenance and garbage collection, retaining the exact source snapshot assertion rather than weakening it.

WP-13 local verification after the fixture race correction: 860 passed, one native PlantUML case skipped because the executable is absent on this host. The full strict binder model and HTML builds passed; the live report displayed 3/3 coverage, the actual 171-page PDF passed independent layout and link checks (1,281 internal links, 1,719 destinations, zero problems). Independent review then reproduced a pre-WP-13 cache upgrade exception (RF-008) and corrected the persisted environment/domain versions.

### Domain vocabulary example increment

The optional source-distribution examples and binder chapter refine WP-14 through REQ-065, ADR-021 and TST-52. Eight schema-valid modules demonstrate directed family pairs and composition without changing defaults or introducing a compliance-profile schema. The focused resource, consistency and explicit-claim checks passed (five tests); the source-distribution build included all eight YAML files. The documentation configuration enables native PlantUML, with SVG HTML and vector PDF via the existing Inkscape converter. The first HTML attempt exposed a fallback PNG scaling warning; the HTML format was changed to SVG-only and strict HTML passed with all eight diagrams. The first LaTeX build generated all eight vector diagrams, but this host's system TeX lacks `pdflatex.fmt`; compiled PDF and final CI acceptance remain open. No WP-14 release gate is closed by this increment.

### Embedded explorer increment

WP-15 embedded explorer increment: a reference-only inert snapshot and inline package resources preserve offline operation and independent directive instances. The pure JavaScript traversal port is compared with Python on an actual TIF export. An incremental regression changes an unowned mention without changing any edge and verifies explorer regeneration. The initial local Chromium wrapper resolves to a missing executable, so browser interaction remains a mandatory new CI job rather than a claimed local success. The optional standalone CLI viewer is deferred; the embedded explorer is self-contained and does not fetch files.

The local explorer dogfood built strict HTML and the model export, independently validating 212 artifacts and 28 source files; the actual 173-page PDF omitted the explorer and passed layout/link verification (1,305 internal links, 1,735 destinations, zero problems). Native HTML, DirHTML and SingleHTML route fixtures, safe payload encoding and the portable analysis parity checks passed. Browser CI and integration remain open.

### Directive namespace verification

The public directive namespace (ADR-022, REQ-023, TST-20) is covered by eight focused passing tests for registration, unknown-directive diagnostics and direct-view output. Strict HTML and Tracey model builds with pinned Filetree passed; independent checks validated 219 artifacts and 1836 physical source ranges. The compiled TinyTeX PDF passed the independent layout/link checker (202 pages, 1410 internal links, 2069 destinations, zero checker problems). The local non-PDF regression reported 883 passes, two environment-dependent skips and seven deselected PDF cases. Ruff lint/format and Markdown lint passed. Branch CI remains the integration gate.

### G3 integration review

The reviewed main revision [147c357](https://github.com/hermesbaby/sphinx-tracey/commit/147c35766583e065e62cbb0ee9d5aa103b8510c9) contains WP-13, WP-14 and WP-15, the eight vocabulary examples, standards-oriented binder chapters and ADR-022. All four workflows passed: [implementation](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52280304456), [documentation](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52280304871), [Python lint](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52280304468) and [Markdown lint](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52280304490). Linux reported 891 passing tests and one skip; Windows reported 879 passing tests and 13 skips. The dedicated real-browser job passed all seven tests. The TIF schema, adapter compatibility and HermesBaby translation jobs also passed. The trace-completeness assertions have no declared outstanding requirements or scenarios; full release acceptance remains distinct.

The independent review checked the WP-13 analysis engine, CLI and native report, WP-14 vocabulary loader, schema, directed family normalization, compatibility and inventory resource publication, and WP-15 portable traversal, view filters, scope/evidence presentation, native links and offline browser behavior. RF-008 is closed. RF-009 and RF-010 record reproducible defects and corrective evidence. The local focused regression includes the cache migration, resource composition, real Chromium interaction, and cross-project analysis, publication and explorer destinations. The strict Tracey dogfood build with pinned Filetree passed; independent checks verified 1870 physical ranges and a valid TIF with 221 artifacts and 36 verified sources. All five trace-completeness tests, Markdown lint, Ruff lint/format and wheel/sdist creation passed locally. The locked non-PDF regression reported 884 passes, two environment-dependent skips and seven deselected PDF cases. The native browser regression was rerun separately with Chromium 158 and passed; the independently added distributed destination check also passed. The [corrective revision 6e8009b](https://github.com/hermesbaby/sphinx-tracey/commit/6e8009bf9beeae0b73495331a2c91bd2e6ff35c3) is the recorded code and test baseline. Its [documentation](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52285980065), [Python lint](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52285979973) and [Markdown lint](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52285980029) workflows passed. Its [implementation CI](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52285979969) also passed, including Windows. The product owner authorized closure and integration following successful applicable checks.

**Final G3 acceptance evidence (2026-12-28).** The integrated main revision [c83ef2d](https://github.com/hermesbaby/sphinx-tracey/commit/c83ef2d4b8179f7aac768fa76370960dcdd7a04a) passed all four integration-triggered workflows: [implementation](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52287921631), [documentation](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52287921706), [Python lint](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52287921665) and [Markdown lint](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52287921842). Linux reported 893 passes and one skip; Windows reported 881 passes and 13 skips. The dedicated real-browser job passed all seven tests; the TIF schema, adapter compatibility and HermesBaby translation jobs passed. RF-009 and RF-010 are closed. WP-16 through WP-19 are unchanged; G3 closure does not constitute G4 production acceptance or authorize release or publication.

### G3b entry baseline

Starting revision: [d7ecf02](https://github.com/hermesbaby/sphinx-tracey/commit/d7ecf024813a8dc8b68b6b518376604c9e44905b). The integrated G3 acceptance evidence above remains valid for its reviewed scope. The subsequent [implementation run](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52299940141) and [Markdown lint](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52299940180) passed. The [documentation run](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52299940162) passed strict HTML but the compiled PDF failed the existing layout check: an overfull vertical box of 1.62466 pt at generated LaTeX line 2808. Do not waive this check; investigate and verify the source correction with the compiled PDF and independent layout/link checker before integrating G3b. No acceptance or release is implied by the allocation decision.

WP-20 entry increment: the inventory configuration is normalized in a pure component before any repository access. The focused tests cover disablement, the scalar/read-only/mapping equivalences, deterministic ordering, duplicate inputs, explicit authority, configuration-wide rejection, credential-free error messages, local path handling and SSH syntax. The initial test run failed because the component did not exist; later red/green boundary cases exercised malformed URI boundaries, control bytes and bracketed IPv6 hosts. All 30 focused unit cases passed. This supplies formal implementation/test traces only, not complete scenario acceptance. The new Sphinx integration witnesses for two independent inventories and obsolete-setting rejection remain red until the coordinator and configuration adapter exist.

WP-20 wire-format assessment: the existing export has source-revision provenance and per-project selection descriptions, but no independently identified inventory input records or immutable inventory revisions. The selection schema is closed; a new field cannot be inserted into a version-1 object without a contract change. The existing enrichment also marks every selected project stale when any inventory diagnostic reports staleness. Before coordinator integration, elaborate a versioned wire-compatible migration and independently verify per-input freshness, deduplication provenance and publication projection. Do not equate source revision and inventory revision or infer input completeness from the selected project list.

### WP-20 implementation increment

The versioned contract and migration are specified in the interchange-format chapter and ADR-023. Local exports with configured inventory inputs use TIF-2, while the authoritative publication projection remains TIF-1. Eleven focused version-2 reader/validation cases passed, as did the existing 17 TIF runtime cases. The Sphinx adapter now validates configuration before access, and the federation coordinator retains an isolated read cache per locator and a single explicit write destination. The initial ten acceptance cases were red before integration and subsequently passed. Additional live fixtures demonstrate a three-repository publication, unchanged consumption-only Git refs, local-only TIF-1 output, deduplication with both witnesses, conflict exclusion independent of input order, per-input stale status, safe allocation using all current inputs, blocking allocation with stale inputs, and incremental removal and restoration of inputs. The guide and reference now use the implemented setting.

Local verification on the locked development stack (Python 3.12, Sphinx 9.1.1): all 421 unit tests passed. The first complete inventory integration run had 67 passes and two failures: an old exact selected-project assertion needed the newly required input witness, and the local PDF toolchain could not compile the distributed-backlink fixture. The assertion was updated to check the exact witness rather than remove the existing checks. The non-PDF inventory rerun passed all 70 cases; the subsequent allocation/input-change case passed in a focused two-case run with the corrected assertion. The authoring-guide, analysis CLI, explorer and report regression run passed 20 cases, with one browser-dependent skip and one PDF case deselected locally. The PDF test remains enabled in CI and is not waived. Ruff and Markdown lint passed. The full TST-54 scenario is not accepted: broader CI, the independent review, additional federation-specific failure and destination witnesses, and real handbook/consumer dogfood remain required. No gate or release status changes.

### WP-20 verification follow-up

The [b416207 implementation run](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52305306666) completed successfully: Linux 947 passed/1 skipped, Windows 935 passed/13 skipped; schema, real-browser, native-adapter compatibility and HermesBaby localization jobs passed. Python and Markdown lint passed. Both [documentation jobs](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52305307096) failed on a missing explicit MyST label for the TIF-2 section. The [label correction](https://github.com/hermesbaby/sphinx-tracey/commit/df2f1da60f8c7ac63764ec7e749eaf16434f131b) produced passing strict HTML in the [subsequent documentation run](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52306430716); the PDF compiled but again failed the unchanged overfull-vertical-box check (1.62466 pt, line 2808). Diagnostic local LaTeX generation independently identified that line as the end of the user guide's verification-example configuration listing. That local run lacked the pinned PDF toolchain and PlantUML, so it is localization evidence only. The introductory prose is shortened without changing the runnable example. The corrective revision requires actual pinned-toolchain PDF and layout/link verification in CI.

Additional TST-54 fixtures exercise disabled and equivalent live configuration forms, explicit read/write authority, independent matching/default branches, exact and numerical slot conflicts, empty/current/unavailable inputs and invalid snapshots, credential-free authentication diagnostics, and one-way publication and independent analysis without transitively fetching the handbook. They compare clean and incremental/parallel semantic models and immutable inventory refs. The wire-order regression reproduced a conflict when valid snapshots differed only in ordering of set-like records; canonical comparison now retains all data and preserves ordered scope fragments while normalizing record-set order. A changed destination remains a conflict. The 17 non-PDF targeted cases passed, as did 19 authoring-guide and TIF unit cases. A new compiled-PDF fixture checks the actual URI annotations from two separate inventories; its execution on the pinned CI toolchain remains required. These are implementation verification results, not an independent review or final WP-20 acceptance.

### WP-20 independent review and corrective increment

The [84de7e8 implementation](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52307492224), [documentation](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52307492345), [Python lint](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52307492173) and [Markdown lint](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52307492267) workflows passed. Linux reported 961 tests passed and one skip, including compiled federation PDF coverage. The independent review nevertheless identified RF-011, a fail-open remote HEAD condition. The corrective regression was red before the fix and green afterward, including the cached and uncached negative controls and true-empty control. The review register records the finding and outstanding corrective acceptance. Neither successful baseline CI nor the local correction constitutes integration approval. Real handbook dogfood remains required for G3b.

The same independent review identified RF-012: the separate schema-conformance job previously verified only TIF-1. The standalone raw-schema checker now includes two TIF-2 positive cases, 13 structural negatives and both cross-version rejection controls, alongside all original version-1 and semantic-reader tests. The local checker passed; the independently pinned CI execution and corrective review remain required.

Independent corrective verification of RF-011 passed both the malformed-HEAD and true-empty/unavailable controls from an isolated archive of the corrective revision. RF-012 passed the separately pinned offline schema runner from an isolated archive. The reviewer also identified RF-013, concerning newline-terminated TIF-2 hashes; the focused reader tests reproduced the error and passed following the exact-ending pattern correction. The independent checker now exercises 16 structural rejections. Applicable CI and independent corrective verification of RF-013 remain outstanding. A broader local federation run passed 21 tests but failed the compiled-PDF fixture using the incomplete local TeX installation; retain the fixture for pinned-toolchain CI.

### WP-20 storage-reference scope refinement

The product owner approved VCS-style inventory URLs with an optional storage reference on 2026-12-28 (ADR-024). The storage branch is independent of the source branch encoded in a snapshot path. Extend the existing locator strings, not the configuration shape; named storage branches can be writable, explicit tags and full commit hashes are read-only. The handbook will dogfood a preinitialized orphan inventory branch in its own repository. Requirements, design, TIF provenance, verification and guide now describe the approved target. Implementation, independent review and CI evidence for this refinement remain open; the previous federation verification does not establish this new behavior.

The locator-normalization tests first failed on all 13 new cases and then passed (43 configuration cases total). The live Git/Sphinx red/green fixture publishes from two source branches into a separate orphan storage branch in the same repository, preserves the source and unrelated inventory content, reads an annotated tag and exact commit independently, retains stale evidence on branch deletion, and rejects a missing explicit branch. The semantic reader test also failed before adding storage-ref provenance and passes with the new pin invariants. The separate schema checker validates four version-2 positive states and 18 structural negatives, plus the original version-1 and cross-version cases. These are local implementation witnesses; independent review, complete CI and real handbook dogfood remain required.

The pre-refinement corrective revision [5ac1a77](https://github.com/hermesbaby/sphinx-tracey/commit/5ac1a7708f6d6785f8f2d7d4408184e366ef1898) passed all four workflows; the review register records RF-011 through RF-013 closure. The independent PDF-layout correction was integrated into main at [6b2c2bb](https://github.com/hermesbaby/sphinx-tracey/commit/6b2c2bb0217bf601a44440b36c66b8f26c2fa2e9) after [implementation](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52320160864), [documentation](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52320160793) and [Markdown lint](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52320160794) passed. This does not integrate WP-20.

The strict clean-checkout dogfood model at the initial storage-ref implementation produced 228 artifacts and 437 relationships, complete evidence and zero diagnostics. Independent review passed 63 focused tests and the pinned schema checker, but reproduced RF-014: concurrent branch deletion could cause an explicit storage branch to be recreated. The corrective regression failed before implementation and passed afterward, including a non-fast-forward candidate rejection and the ordinary explicit-storage publication control. Exact-head independent corrective review and CI remain pending.

The full local non-PDF unit and inventory regression passed 524 tests (two PDF cases deselected). Independent corrective verification of RF-014 passed all four focused cases, including concurrent publication, explicit branch deletion and refusal of an unrelated commit. The [initial storage-ref documentation CI](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52322782579) failed due to a missing explicit MyST anchor in the guide. The anchor correction retains the link and all existing checks. Exact corrected CI remains pending.

### WP-20 integration and WP-23 allocation

The independently reviewed RF-014 corrective implementation and final documentation refinement at [953057d](https://github.com/hermesbaby/sphinx-tracey/commit/953057dec08d544ff80b104705bf0515f44c9136) passed [implementation](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52323333108), [documentation](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52323333039) and [Markdown lint](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52323332926); [Python lint](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52323161858) passed on the unchanged Python sources. The merge [574053c](https://github.com/hermesbaby/sphinx-tracey/commit/574053c32434587d4bcbc70e7a7c5d3cd3e74439) has the identical tested tree and preserves both parents. This is implementation integration, not G3b acceptance. The product owner allocated WP-23 to G3b before handbook extraction.

### WP-23 implementation and independent review

The TST-55 red test demonstrated that the old root was incorrectly discovered. After the namespace change, the new Git fixture passed, including encoded path, matching-branch destination and byte preservation controls. The complete non-PDF inventory and trace regression passed 93 tests, with two PDF cases deselected locally for the CI toolchain. Independent review of the identical [implementation tree](https://github.com/hermesbaby/sphinx-tracey/commit/a25eaa65a670ef35c341c8d51d45eab9a5eeb0cf) found no blocking or significant nonblocking findings and reran eight focused tests successfully in an isolated archive. The strict dogfood tracey builder also succeeded. The [implementation](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52326233343), [documentation](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52326233451), [Python lint](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52326233449) and [Markdown lint](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52326233396) workflows provide the integration evidence; the gate remains open until applicable checks and actual handbook dogfood pass.

### WP-21 preparation entry

The preparation baseline and destination map are recorded in the Engineering Handbook creation chapter, including the source section classifications, product-specific retention, figure and licensing review boundaries, and a Tracey-specific BATS applicability assessment. This work does not move or relicense source material. The temporary chapter structure, complete tailoring, baseline/result semantic comparison, independent review and strict verification remain open. WP-22 remains dependent on accepted preparation and working federation.

### WP-21 preparation implementation

The temporary handbook chapter tree and explicit Tracey tailoring now replace the four original engineering chapters. The extraction map refers to immutable baseline sources; project instructions, native indexes and internal references point to their new owners. The shared diagrams were reviewed for product labels and moved (four byte-identical figures; the tool-assurance supplier label generalized). The versioned source and license inventory is recorded in the creation plan. No license change is made in WP-21.

Strict Tracey model builds of the pre-move merge baseline and the initial prepared revision both produced 229 artifacts, 440 canonical relationships, 1067 authored occurrences, zero diagnostics and complete valid models. Comparing artifact identities, source documents, parents and scope kinds, canonical source/type/target edges, and authored occurrence records excluding source-position and occurrence-ID fields produced identical sets and multiplicities. This does not substitute for independent natural-language review or actual HTML/PDF verification.

Independent semantic review found no blocking loss of existing obligations, confirming the workflow, exact Tracey standards/quality priorities, dogfood and independent verification, source hygiene and all product layout rules. The two bounded recommendations (mandatory reading of the separated philosophy and conventions, shared ISO quality model orientation) are implemented. The final strict build, applicable CI and extraction/rights checks remain pending. WP-21 is not yet accepted.

### WP-21 integration and G3b convergence

The final prepared revision [4d50e7d](https://github.com/hermesbaby/sphinx-tracey/commit/4d50e7de6448881f78bfc2ae43c6e866e59a78a9) passed [implementation](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52324954878), [documentation](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52324954861), [Python lint](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52324955022) and [Markdown lint](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52324954922). The final pre/post preparation models both contained 229 artifacts, 440 canonical relationships, 1067 author occurrences, complete validity and zero diagnostics. The merge [a9d2497](https://github.com/hermesbaby/sphinx-tracey/commit/a9d249745433330da0192c3fc18a3fab3a1185f6) preserved the exact tested tree. The combined WP-21/WP-23 convergence branch [34975a4](https://github.com/hermesbaby/sphinx-tracey/commit/34975a4390c9718e377b4d7d95770cb7c8d31bf8) preserves both histories and passed local Markdown lint and strict Tracey model build; combined CI is pending. The intended independent handbook repository main branch contains only the initial README at commit 2b7bed71c444bc4ab738ecb5e2513362a918e190; no inventory branch exists. Do not start extraction acceptance until WP-23 and its integration checks pass.

### WP-23 integration and WP-22 entry

The combined final revision [5260cc1](https://github.com/hermesbaby/sphinx-tracey/commit/5260cc1f56f2621ae394308cd09c3358371f5169) passed [implementation](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52327244073), [documentation](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52327244168) and [Markdown lint](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52327244047); [Python lint](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52326233449) passed on the unchanged Python sources. Merge [5928f29](https://github.com/hermesbaby/sphinx-tracey/commit/5928f29b48e259c67aef588a80502343ca8d8457) retains the identical tested tree and both parents. This accepts the inventory namespace increment, not G3b.

### WP-22 extraction increment

The independently reviewed [handbook extraction](https://github.com/hermesbaby/engineering-handbook/commit/e6234f01f1f75e7413cc4963f92d497bd77cef93) retains the exact prepared text except for standalone status and three new explicit shared section identities, and all five figures are byte-identical. The original MIT grant is preserved; original handbook documentation is CC BY-SA 4.0, executable code MIT, with full license texts and attribution. Independent strict HTML and trace builds passed; the reviewer found a PDF log-check defect and an outstanding public destination deployment dependency. The [correction and guarded initialization/publication workflow](https://github.com/hermesbaby/engineering-handbook/commit/7c5f483356a3dac8c76dd4f103fc0ec97d1e8588) are under [handbook CI](https://github.com/hermesbaby/engineering-handbook/actions/runs/52330054236). Local compiled PDF was blocked by the system TeX installation's missing pdflatex format; the pinned CI toolchain remains mandatory.

The actual extracted source published three artifacts from a disposable main checkout into a preinitialized orphan inventory branch of a bare handbook repository. The Tracey consumer used only read access. Local clean strict trace builds of the pre-extraction baseline and extracted consumer produced respectively 231 and 235 artifacts, 444 and 447 relationships, 1083 and 1086 authored occurrences, all complete and valid with zero diagnostics. The exact existing identity and edge sets are preserved; the only additional facts are the three handbook definitions, the local tailoring definition and three forward references. The inventory head remained unchanged during consumption. The independent physical range checker verified 2007 local ranges; the existing TIF byte checker initially failed because foreign sources cannot be verified in the local checkout. The refined checker retains all local validation and separately verifies 12 imported source witnesses in the actual producer snapshot against the exact producer checkout, matches destinations, and tests the cross-project edges. It passed with 32 verified local sources. The final remote publication, public HTML destination and independent dual-inventory acceptance remain outstanding; the feature branch must not merge before those checks and CI pass.

The corrected handbook [CI](https://github.com/hermesbaby/engineering-handbook/actions/runs/52330054236) passed strict HTML, trace, compiled PDF, and guarded administrative initialization. The remote empty inventory branch was independently fetched and verified to have an orphan root, [7f46eb0](https://github.com/hermesbaby/engineering-handbook/commit/7f46eb065fc44256a1674b2b36944d1a2a58f550). The standalone handbook was merged at [399319c](https://github.com/hermesbaby/engineering-handbook/commit/399319ca8138d0d37b02e48a7a08c656aa0a1064) with the exact tested tree; its independent [main workflow](https://github.com/hermesbaby/engineering-handbook/actions/runs/52330920242) is responsible for inventory publication. Product source links pin that approved main revision; the remote byte verifier rejects any unapproved source revision rather than silently accepting inventory drift. Local fixture overrides are explicit and cannot substitute for remote CI.

Independent review of the extraction at local intermediate revision 8b149ea and subsequent evidence increment confirmed every prior artifact, scope/parent, canonical edge and authored occurrence multiplicity is preserved, ignoring only the tailoring path rename, source locations and generated IDs. A standalone CLI backward query of the consumer model returned the one-hop HB-001 to TAIL-001 path with complete evidence and 100% coverage. No significant consumer correction was identified other than the approved revision guard above. Actual public HTML deployment remains an open acceptance condition: the intended GitHub Pages settings could not be accessed without an authenticated GitHub browser session. Keep WP-22 and G3b open; no release is authorized.

Remote independent handbook publication succeeded in [main CI](https://github.com/hermesbaby/engineering-handbook/actions/runs/52330920242), including the compiled PDF and publisher validation. A separate fetch confirmed the inventory branch extends the orphan root and contains exactly `.tracey/snapshots/engineering-handbook/main/project.tracey.json` at [c59aba7](https://github.com/hermesbaby/engineering-handbook/commit/c59aba79f8048a3cab3337c16f45de44bed476de); the snapshot is complete and valid, owns all three handbook identities, has no external inputs and records the exact approved main revision. Tracey's normal read-only configuration now pins that immutable inventory commit. The foreign verifier requires both pins and accepts the canonical repository URL with or without the Git suffix. This avoids silent drift between the stated tailoring baseline and its actual inventory.
