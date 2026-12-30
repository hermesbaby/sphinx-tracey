# Historical baselines and review evidence

## Baseline and evidence

Reviewed source revision: [90c2ec7](https://github.com/hermesbaby/sphinx-tracey/commit/90c2ec7242adf2c9d1e2364365e0348ca758b74a), 2026-12-27. The current [requirements](../../03-specification/02-software-requirements.md) govern behavior; [design](../../03-specification/03-software-design/index.md) records accepted decisions and future directions; the [test specification](../../04-verification-and-assurance/02-test-specification.md) defines acceptance. The [methodology](https://hermesbaby.github.io/engineering-handbook/02-methodology.html) and CONTRIBUTING.md govern each increment; the methodology at this historical baseline is retained at [its reviewed revision](https://github.com/hermesbaby/engineering-handbook/blob/399319ca8138d0d37b02e48a7a08c656aa0a1064/docs/02-methodology.md). This document replaces the previous accumulation of historical status and unchecked setup tasks.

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

Local verification on Python 3.12.16 and the locked stack with pinned Filetree: strict `sphinx-build -b tracey` and strict HTML builds passed. A comparison of the baseline and revised model exports (with presentation titles, line/column offsets and checkout-root prefixes normalized) preserved all 181 items, zero pending requests, 834 authored reference occurrences and 351 canonical relationships, including identity, family, scope kind, containment, reference owner, relationship type/direction, evidence and source document. Both models were valid with no diagnostics. Markdownlint, Ruff lint and format checks passed. The focused trace-coverage regression reported three passes and two existing expected failures for internationalization. The full local suite reported 753 passes, one skip (native PlantUML missing), two existing expected failures and four PDF integration failures. The strict documentation PDF build generated LaTeX but could not compile with the incomplete local system TeX installation (`pdflatex.fmt` missing); the pinned TinyTeX CI gate remains mandatory. The branch is not accepted or merged, and independent semantic review and CI verification remain pending. The model comparison does not establish natural-language equivalence on its own.

Review follow-up on `d0856b332583bd2d8b84e381bd5edae0386e5661`: all eight findings were addressed in a dedicated corrective increment. The corrections restore the exclusion of extra inventory settings (`RF-01`), preserve all explicit allocation workflows (`RF-02`), require verification of CSV reparsing (`RF-03`), restore explicit model/diagnostic emission (`RF-04`), scope the graphical-source and multi-hop prohibitions (`RF-05`, `RF-06`), avoid new component responsibility assignments in the discovery and allocation algorithms (`RF-07`), and distinguish approved Release 1 capabilities from unimplemented behavior (`RF-08`). The technical writing convention now records the corresponding review lessons.

The local strict model and HTML builds, Markdownlint and Ruff checks passed after the corrections. Comparison with both the convention-only baseline and the reviewed revision again preserved all 181 items, zero pending requests, 834 authored reference occurrences and 351 canonical relationships; all three models were valid with no diagnostics. The focused trace-coverage regression again reported three passes and two existing internationalization expected failures. The previous local PDF limitation remains; the corrected revision requires its own CI verification and follow-up semantic review before integration. No merge is authorized by this evidence.

Integration follow-up: the corrected branch passed [Markdown lint](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52171340359), [documentation including compiled PDF](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52171340401) and [implementation CI](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52171340328). When reconciling with main revision `0230cd11b5caf8249e1e860d06b6f5cbf0c60022`, the newer TIF wire contract takes precedence over the superseded conceptual wording in the three conflicting passages. Its schema, implementation and tests are unchanged by this refactoring. Both strict model builds are valid and preserve the same 195 items, 872 authored occurrences, 358 canonical relationships, zero pending requests and zero diagnostics after normalizing presentation titles, coordinates and checkout roots. The product owner authorized integration, subject to the applicable checks on the combined revision.

The combined revision passed implementation, Python lint, Markdown lint and strict HTML CI. Its [compiled PDF check](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52172279005) detected a 2.17 pt vertical overflow. Use the flexible `needspace` reservation for framed listings instead of the exact `Needspace` break, retaining six baselines, existing padding, page geometry and the strict overflow gate. The local TinyTeX pagination experiment compiled 128 pages with 1155 internal links, 1015 destinations, no overfull vertical boxes and zero independent link/layout checker problems. The specification prose is unchanged by this presentation correction.

### User guide and reference review (feature branch)

Review baseline: `528d21f`. This documentation-only increment addresses findings `UG-00` through `UG-15`, high priorities before medium and low. The cover retains its approved identity/provenance design and names the user guide and reference, requirements, architecture and detailed design, test specification, technical feasibility and development plan. The new user reference is a separate chapter, with source and expected scope/ownership examples for all 44 positive ordinary scope-conformance fixtures and supplementary document/title, native container, grid item, included source, external CSV, graphical and generated-source cases; invalid and protected contexts are explicit. The guide provides first-project, engineering, inventory and verification workflows, with current and planned interfaces clearly separated. The reference consolidates configuration, commands, allocation, direct views, vocabulary, diagnostics and the diagnostic export. All four existing view directives have live examples using actual binder items. New editable Draw.io SVG conceptual illustrations supplement the literal examples.

The executable guide/reference tests verify the actual copyable snippets and keep the documented vocabulary, diagnostics and structural witnesses synchronized with the implementation and test oracles. No runtime source, approved requirement or release scope is changed. The strict trace export of the revised binder retains the baseline's 196 item identities, 878 authored occurrences (including ownership and document), 360 direct canonical relationships, zero pending requests and zero diagnostics. The first HTML/model builds passed; the first compiled PDF revealed a methodology figure/table pagination conflict. Reducing the existing workflow figure's display width from 95% to 80% restored margins without changing its source or content. The new cover was visually inspected, and the corrected TinyTeX build produced 156 pages, 1201 internal links and 1589 destinations with zero link/layout checker problems and no overfull boxes. The initial full regression discovered a vocabulary-test path still referencing the old chapter; it has been redirected to the reference, preserving its exact phrase order, conjunction and parse assertions. A corrected full local regression with the pinned Python stack and TinyTeX reported 795 passed, one native PlantUML skip and the two pre-existing expected failures for outstanding release scenarios. After the supplementary native directive variants and small presentation improvements, the focused documentation, scope, relationship and trace regression reported 309 passed and the same two expected failures. Markdownlint, Ruff lint and formatting passed. Final verification and feature-branch CI remain integration gates; no merge or release publication is authorized by this evidence.

### PDF figure placement

The documentation-only configuration now requests `!htb`, following [HermesBaby product#1](https://github.com/hermesbaby/product/issues/1). The PDF workflow checks for the native placement option and compiles and validates the complete PDF. The [documentation run 52158464003](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52158464003) on [7a4580f](https://github.com/hermesbaby/sphinx-tracey/commit/7a4580f457f5a03560708097ccebbc928f7d1470) passed strict HTML, all eight PDF layout tests, the generated native placement assertion, the TinyTeX PDF build, and the independent link/layout checker (106 pages, 974 internal links, 879 destinations, zero problems). Rendered item review of physical pages 1, 6, 101, 103 and 104 confirmed the cover and all five numbered figures, captions, surrounding text and representative tables remain readable and within the running-page margins.

### Adaptive PDF figures

The adaptive figure policy replaces the eight manually tuned figure widths in the live binder. The repository-local LaTeX translator retains Sphinx's ordinary figure markup and measures the graphic and actual caption separately, allowing safe proportion-preserving reduction and native floating with a dedicated-page fallback. Explicit dimensions remain bounds, small raster artwork is not enlarged by default, and complex figure forms retain native Sphinx behavior. See the [methodology](../01-engineering-tailoring.md#figure-placement).

Two compiled regression fixtures initially failed because the adaptive translator was missing; they now pass on A4 portrait and asymmetric US Letter landscape with the pinned Sphinx 9.1.1 and TinyTeX/pdfTeX 1.40.29. The fixtures verify long captions, preferred vector width, explicit dimensions, small raster images, the bounded remaining-space heuristic, the native fallback for legends, numbering and actual PDF destinations. All 14 PDF layout tests passed. Strict dogfood HTML, PDF and Tracey builds passed; the PDF checker reported 159 physical pages, 1201 internal links, 1641 destinations and zero problems, with no overfull boxes. Physical pages 6 and 7 show the formerly conflicting workflow figure and activity table safely occupying separate pages. The trace model retains 196 items, 878 authored occurrences, 360 relationships, zero pending identifiers and zero diagnostics; its 1638 physical ranges passed the provenance checker. Ruff and Markdownlint passed locally. The feature branch remains unmerged; CI and final document approval remain separate gates.

Integration rehearsal with the current main review register: both the executable-documentation guidance and the engineering-review workflow are retained after resolving their adjacent insertion conflict. Strict HTML, Tracey and compiled TinyTeX PDF builds and both linters passed on the reconciled tree before this evidence note. The PDF had 163 physical pages, 1243 internal links, 1678 destinations, no checker problems and no overfull boxes. The combined model contained 202 items (including six review findings), 899 authored occurrences, 377 relationships, zero pending identifiers and zero diagnostics; 1688 physical ranges passed the independent provenance checker. The pre-existing review findings remain open as recorded in their register; this guide increment does not accept WP-09. Remote CI is the remaining integration gate.

### PDF table presentation verification

Geometry-driven sizing increment: the isolated TeX geometry and comparative sizing tests initially failed because the geometry provider was absent. All 12 PDF layout tests then passed with Python 3.12.16, Sphinx 9.1.1 and TinyTeX/pdfTeX 1.40.29, including compiled A4 and landscape US Letter fixtures, custom paper measurements and the unavailable-geometry fallback. Strict dogfood HTML and the full compiled PDF with the pinned Filetree revision passed; the independent checker reported 108 pages, 1063 internal links, 887 destinations and zero problems. All 128 measured native heavy table rules were 481.9 PDF points (170 mm); physical pages 24 and 25 were inspected, and the LaTeX log contained no overfull boxes. This is local evidence; CI remains the integration gate. The approach is also proposed for future measurement optimization in [sphinx-latex-autotable](https://github.com/basejumpa/sphinx-latex-autotable/pull/32).

The documentation-only full-width policy is described in the [engineering tailoring](../01-engineering-tailoring.md#pdf-document-identity). The focused regression initially failed on the missing full-width class, then passed all eight layout tests, including an independently compiled short/explicit/pageable table fixture. Using Sphinx 9.1.1 and TinyTeX/pdfTeX 1.40.29 with both extensions, the complete PDF rendered at 170 mm table width; representative short and multi-page tables were inspected and every measured native heavy table rule matched the text width. The build had no overfull horizontal or vertical boxes and passed the independent PDF link and layout checker. HTML remains native. This is presentation verification, not new runtime requirement acceptance.

### Standards-oriented binder

The standards, quality and tool-assurance chapters describe adoption objectives and candidate assessments, not formal conformance or additional Release 1 acceptance criteria. The methodology was renamed into the ordered introductory group; repository references, the authored navigation and the fallback toctree were updated. On the initial local integration baseline, Markdown lint, Ruff checks, strict dogfood HTML and Tracey builds passed with the pinned Filetree revision. Semantic comparison against the same baseline before the change preserved all 209 items, 925 authored occurrences and 385 relationships, with no pending identifiers or diagnostics; independent checks verified 1736 physical source ranges and the interchange data. All four new SVGs were rendered and visually inspected. Sphinx generated LaTeX and the converted figures; local PDF compilation was blocked by the system TeX installation's missing format file. The change was rebased onto the newer main containing the vocabulary implementation; final combined CI remains required before integration. No release or conformance gate is accepted by this note.

### Live binder navigation

The following generated views use the current binder model rather than manually maintained copies of the items. The next-number table is a guide for contributors when extending the specifications, detailed design or open technical decisions; it does not allocate identifiers. An exhausted number space is displayed as Exhausted without a proposed invalid identifier. The actual binder families are not exhausted; independent boundary tests cover that state.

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

### Historical requirement review at the initial baseline

Every current requirement is listed below, with the corresponding specified scenario(s), the formal trace status and the main remaining qualification. Traced means present in the implementation and test trace checks, not accepted. The complete G3b baseline is integrated; all items must satisfy their entire stated acceptance criteria before release.

| Requirement | Subject                          | Specified scenarios                            | Trace  | Review / remaining qualification                                        |
| :---------- | :------------------------------- | :--------------------------------------------- | :----: | :---------------------------------------------------------------------- |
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
| REQ-068     | Federated Git inventories        | TST-54                                         | Traced | G3b: integrated; acceptance reconciliation                              |
| REQ-069     | Published documentation indexes  | TST-56                                         | Traced | G3b: integrated; rendered-index and Git publication parity              |
| REQ-070     | Direct file and HTTP(S) inputs   | TST-56                                         | Traced | G3b: integrated; direct and mixed input controls                        |

### Historical scenario and evidence review

The scenario groups below account for all 56 scenarios. Existing executable tests cite the scenario IDs in test docstrings; the trace regression independently checks their existence. Use the [reviewed tests tree](https://github.com/hermesbaby/sphinx-tracey/tree/90c2ec7242adf2c9d1e2364365e0348ca758b74a/tests) and the named executable fixtures and compare against the **entire** scenario specification, including its negative and boundary cases.

| Scenarios     | Executable evidence / location                                             | Disposition                                                   |
| :------------ | :------------------------------------------------------------------------- | :------------------------------------------------------------ |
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
| TST-54        | Disposable federated inventory and real handbook/consumer fixtures         | G3b: integrated; acceptance reconciliation                    |
| TST-55        | Namespaced snapshots and unrelated Git content                             | G3b: verified and integrated                                  |
| TST-56        | Rendered index, file/HTTP and mixed inventory fixtures                     | G3b: verified and integrated                                  |

### Historical feasibility and risk review

Experiments are not marked closed simply because production fixtures exist. The original reports and historical probes are retained in the [feasibility binder](../../04-verification-and-assurance/03-technical-feasibility/index.md). Each remaining gap has an execution owner in the work-package plan below.

| Experiment | Open decision | Evidence / remaining action                                                      | Work package        |
| :--------- | :------------ | :------------------------------------------------------------------------------- | :------------------ |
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
| :--------------------------------- | :------------------------------------------------------------------------------------------ | :------------------ |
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
