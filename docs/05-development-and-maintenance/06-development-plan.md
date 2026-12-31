# Development plan and original decisions

## Technical decisions and their original questions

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

See the current disposition below. The questions and original wording above are retained as historical engineering evidence.

(approved-release-1-decisions-g1-2026-12-27)=

### Approved Release 1 decisions (G-1, 2026-12-27)

- Identifier syntax: start with an ASCII letter; keep the existing allowed internal characters and family semantics. Limit the numerical suffix to 18 digits including padding.
- Allocation: highest occupied slot plus one only. On exhaustion emit an error and reject the entire batch before writes (REQ-010, REQ-013, WP-04). The identifier-boundary increment corrects the former 19-digit allocation defect; the WP-04 regression closure covers the read-only next-ID view and validated dry-run.
- Multi-hop traceability analysis is approved: shared on-demand analysis through CLI, Sphinx directives and HTML explorer, selected relationship types/families/project scope, direction, maximum depth, cycle-safe traversal and explanatory paths. No inferred semantic edge or claim of successful verification. REQ-017, ADR-011, WP-13 and WP-15 contain the details.
- All seven proposed features are in Release 1: TIF (WP-08/WP-10), exact source/scope provenance (WP-09), unified Git inventory (WP-11), Typer CLI and standalone analysis/quality gates (WP-13), declarative relationship vocabulary and explicit claim discovery (WP-14), interactive HTML explorer (WP-15). Existing requirements, including i18n and typed prose, remain mandatory.
- Detailed schema/coordinate semantics, compatibility, migration, privacy/publication requirements, declaration grammar and query/interface contracts are refined and verified within their work packages before implementation. Preserve existing explicit additive vocabulary and conjunction configuration; no extra arbitrary conjunction feature is approved here. These engineering refinements are not G-1 blockers; new product decisions are escalated when needed.

## Development plan

Every new or materially changed Tracey directive must be used meaningfully as a live invocation in the binder in its own implementation increment, with actual supported-builder output and specified other-builder behavior verified. This includes report directives in WP-13 and the HTML explorer directive in WP-15. Keep independent fixtures; do not treat fenced examples as dogfooding. This is a mandatory per-increment gate in the development methodology, REQ-040 and TST-29.

Follow the agreed incremental methodology, including risk-driven feasibility, executable red/green/refactor, review and CI before direct integration into main. Do not mark an acceptance gate closed on trace annotations or partial evidence alone. When updating this ledger, record the commit, actual test results, platform and retained items; preserve historical evidence by immutable links rather than keeping stale unchecked setup tasks. WP labels identify this execution plan, not the historical feasibility probe names, which appear as code, for example `WP-1`.

(status-model)=

### Status model

Work packages (WP), gates (G) and [review findings](07-review-findings.md) are items. Each of them is in exactly one of two states:

^ST_todo Work remains
: This includes work that has already started.

^ST_done Work is complete
: The acceptance criteria of the work package or gate, or the closure criteria of the finding, are met.

The relationship `is-in` connects an item to its state. When the state changes, edit only the item itself. Details such as dates, revisions and test results belong to the [evidence ledger](08-evidence-ledger/index.md). The following generated view shows everything that is still open:

~~~{tracey-index}
:id: ST_todo
:columns: id, incoming
:type: is-in
~~~

### Phase 1 — Consolidation

| Work package                                | Is in   | Deliverable / acceptance                                                                                                                         |
| :------------------------------------------ | :-----: | :----------------------------------------------------------------------------------------------------------------------------------------------- |
| ^WP-01 Specification reconciliation         | ST_done | Align statuses, batch behavior, actual interfaces and design; resolve product-owner choices before dependent work                                |
| ^WP-02 Verification/evidence reconciliation | ST_done | Inventory all 52 requirements, 40 scenarios, 19 ADRs, 12 experiments, 16 risks; retain gaps and CI provenance; correct numbered-binder discovery |
| ^WP-03 Backlog consolidation                | ST_done | One current backlog and historical evidence link; verify documentation and test infrastructure before integration                                |

^G-1 **Specification baseline: passed (2026-12-27).** Is in ST_done. Reconciliation and backlog reviewed, product decisions and complete Release 1 scope approved. This is specification/scope approval, not runtime acceptance or authorization to release.

### Phase 2 — Existing functionality

| Work package                        | Is in   | Deliverable / acceptance                                                                                                                                                                                           |
| :---------------------------------- | :-----: | :----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| ^WP-04 Core defect correction       | ST_done | Identifier bounds, exhaustion, detached grid-item normalization, next-ID boundary, physical order and allocation preflight covered; full scope/provenance and safety acceptance remains in WP-07/WP-09/WP-16/WP-17 |
| ^WP-05 Typed prose relationships    | ST_done | REQ-052 and TST-40: exact sentence boundaries, multilingual predicates, line/cell parity, wrapped text, provenance and negative controls; no duplicate evidence or free-form NLP                                   |
| ^WP-06 Relationship authoring guide | ST_done | All five built-in phrase/conjunction tables; runnable verified authoring, direction, configuration and coverage example; view options and diagnostics documented                                                   |
| ^WP-07 Graphical compatibility      | ST_done | Bounded visible label grammar and unsupported-variant diagnostics, hidden text/layer exclusion, safe resources/placement and read-only generic references; final matrix and exact ranges in WP-16/WP-09            |
| ^WP-07a Relationship-only rows      | ST_done | REQ-053 and TST-41: existing row subjects, native typed columns, no new definitions, canonical validation and provenance; independently verified; final release acceptance pending                                 |

^G-2 **Existing functionality: passed (2026-12-27).** Is in ST_done. WP-04–WP-07a implementation and focused acceptance evidence are integrated. The [PDF correction](https://github.com/hermesbaby/sphinx-tracey/commit/1ec368963a4c3939e78b5422f6c07537cd5d6b9a) passed all four CI runs: [implementation](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52168749730), [documentation](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52168749752), [Python lint](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52168749701), and [Markdown lint](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52168749787). This closes the scoped implementation phase, not final release acceptance. Explicitly scheduled i18n, graph queries, exact source ranges, full adapter/version conformance, safety/performance and WP-16/WP-17 verification remain open; preserve REQ-017. No release authorization at this gate.

### Phase 3 — New architecture and functionality

| Work package                       | Is in   | Deliverable / acceptance                                                                                                                                                                                                                |
| :--------------------------------- | :-----: | :-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| ^WP-08 TIF specification           | ST_done | Normative wire contract, independent schema fixtures, coordinate framing, compatibility and migration specified; runtime verification in WP-09–WP-11                                                                                    |
| ^WP-09 Source and scope provenance | ST_done | Native byte witnesses and ordered fragments; independent fixtures and dogfood; RF-001–006 corrected and verified; closure evidence in review register                                                                                   |
| ^WP-10 TIF implementation          | ST_done | Reference/content profiles, offline semantic reader, explicit byte verification, execution and revision metadata; localized and inventory integration in WP-11/WP-12                                                                    |
| ^WP-11 Unified Git inventory       | ST_done | Atomic migration, branch precedence, reference-only publication, distributed evidence and backlinks, offline/concurrent/stale safeguards; localized destination reconciliation in WP-12                                                 |
| ^WP-12 Internationalization        | ST_done | REQ-051 and TST-39: native Locale audit, language destinations, concurrent merge, authored source language and unchanged graph; real HermesBaby workflow compatibility job                                                              |
| ^WP-13 CLI migration and queries   | ST_done | ADR-012 Typer migration with preserved allocation, independent validation/queries, reachability and quality outputs, exit semantics and subprocess tests; shared model contract                                                         |
| ^WP-14 Type discovery              | ST_done | ADR-020 and REQ-064: packaged YAML, selectable files/inline, schema, compatibility and deterministic validation; domain examples and RF-009 corrective verification                                                                     |
| ^WP-15 HTML explorer               | ST_done | Shared model, tables/cards/trees/matrices, backlinks, orphan findings and filtering; no 2D node-edge view, placeholders, transclusion or native MCP; HTML-only directive, offline browser acceptance and RF-010 corrective verification |

^G-3 **Selected feature completion: passed (2026-12-28).** Is in ST_done. All functionality in the original G-3 baseline is implemented and independently verified. Independent review of WP-13–WP-15 identified RF-009 and RF-010, both corrected and verified. G-3 is closed on main at the integrated revision recorded under G-3 integration review. Candidates are deferred only with explicit scope disposition. WP-08 precedes WP-09/WP-10, WP-11 follows the TIF contract, WP-12 coordinates with inventory, and WP-13/WP-15 consume shared semantics. Independent work may proceed after its own requirements and dependencies are resolved.

### Phase 3b — Inventory federation and Engineering Handbook

^WP-20 Federated Git inventories (REQ-068, ADR-023, TST-54). Is in ST_done. Allocated to Release 1 by the product owner on 2026-12-28; historical real Handbook acceptance evidence is recorded below. Implement the agreed single `tracey_inventory` setting with string, list and explicit publish/consume mapping forms; migrate the existing setting according to ADR-023. Implement the approved VCS-style storage-ref locator (ADR-024), refine immutable input provenance, assess TIF compatibility and independently test cache isolation, conflicts, partial failures, safe allocation/publication and single-inventory equivalence. Implement using the normal feasibility and red/green/refactor workflow and dogfood using the Engineering Handbook with a one-way consumer dependency. Update the user guide and reference to describe the actual interface before acceptance. No existing G-3/G-4 obligation is removed or deemed passed by this entry.

^WP-21 Engineering Handbook preparation. Is in ST_done. Generalize and reorganize the existing engineering guidance inside Tracey, establish the temporary handbook and project tailoring structure, assess technology applicability including BATS, and review the extraction map, licensing scope, reusable figures, and preservation of engineering obligations and traceability. Follow the [Engineering Handbook creation plan](../06-evolution/04-engineering-history/01-engineering-handbook-creation.md). This work can proceed independently of WP-20; no product requirement or existing release gate changes implicitly.

^WP-22 Engineering Handbook extraction. Is in ST_done. Depends on WP-20, WP-21 and WP-23. Move the reviewed handbook into its independent repository, apply MIT to executable sources and CC BY-SA 4.0 to non-code handbook content, rename Tracey's tailoring document, and verify independent publication, read-only consumer access, cross-repository references, and retention of product obligations and evidence. Record exact revisions, rights/attribution, strict builds and acceptance evidence according to the [creation plan](../06-evolution/04-engineering-history/01-engineering-handbook-creation.md). No release or publication of Tracey is authorized by this entry.

^WP-23 Inventory snapshot namespace (REQ-030, ADR-025, TST-55). Is in ST_done. Adopt the fixed `.tracey/snapshots/` root before handbook extraction. Confine discovery and publication to encoded project/source-branch paths, preserve unrelated repository contents, and retain legacy-format reading within the new namespace only. Verify the layout and isolation with disposable Git repositories, independent review and CI before integration. No automatic migration of the old pre-release root.

^WP-24 Published indexes and direct inventory inputs (REQ-069, REQ-070, ADR-026, TST-56). Is in ST_done. Generate the canonical index in ordinary HTML/LaTeX builds and support explicit direct file, HTTP(S) and Git inputs under the documented authoritativeness and publication rules.

^G-3b **Inventory federation and Engineering Handbook: passed (2026-12-29).** Is in ST_done. This additional gate is authorized before WP-16 through WP-19. G-3 remains accepted for its original scope. WP-20 and WP-21 can proceed independently; WP-23 builds on WP-20; WP-22 requires all three. The following acceptance criteria remain the gate contract:

- WP-20 (including explicitly selected inventory storage branches and pinned read inputs), WP-21, WP-22, WP-23 and WP-24 satisfy their specifications and are integrated; REQ-068, REQ-030, REQ-069, REQ-070 and all TST-54/TST-55/TST-56 subfixtures are implemented and verified without masking failures.
- The scalar inventory configuration preserves prior single-inventory semantics, and the read-only, conflicting-input and failure controls demonstrate the required isolation and safety. The actual handbook and product-consumer example verifies one-way dependencies and external destinations. Direct and Git consumption, published versus preview state and mixed-input isolation satisfy their agreed contracts.
- Independent review verifies engineering-obligation, identity and trace preservation during handbook preparation and extraction, the agreed licensing and attribution, and closure of blocking findings.
- Applicable locked tests, source quality checks, strict HTML and compiled PDF with the pinned Filetree dependency, actual rendered outputs and CI pass for the integrated revision; record exact revisions, commands and evidence. WP-16 and WP-17 reverify the expanded baseline.

The first production release required G-4 and explicit authorization to tag and publish; the [acceptance record](08-evidence-ledger/04-publication-and-maintenance.md#g4-acceptance-2026-12-31) contains both. The [release record](08-evidence-ledger/04-publication-and-maintenance.md#first-production-release-2026-12-31) contains the publication evidence. The handbook's independent documentation and inventory publication are part of WP-22 and WP-24, not authorization to release Tracey.

### Phase 4 — Production readiness

| Work package                   | Is in   | Deliverable / acceptance                                                                                                                                                                                                                                                                                                                              |
| :----------------------------- | :-----: | :---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| ^WP-16 Integrated verification | ST_done | All mandatory scenarios and subfixtures pass unmasked; scope extent/context/containment/exclusive ownership witnesses and negative controls; Linux/Windows dependency matrix, native links, actual strict HTML and TinyTeX howto PDF with both extensions, clean/incremental/parallel and actual installed wheel/sdist; record exact commit and items |
| ^WP-17 Quality and performance | ST_done | Realistic runtime/memory and similarity precision limits/results; safety, invalid inputs, cache/offline/concurrency, path/secret safeguards, partial failures/recovery; review risk dispositions                                                                                                                                                      |
| ^WP-18 Release preparation     | ST_done | Review documentation/code/test evidence, license and onboarding; OD-10 protected tags/environment, OIDC publisher, tag/date/counter/reachability, failed builds and untagged dry controls; no publication                                                                                                                                             |
| ^WP-19 Release and maintenance | ST_todo | On explicit authorization tag immutable ChronVer on main, verify release jobs and exact distributions, publish only tested artifacts; confirm PyPI version and installation, record provenance and switch to maintenance PR/review workflow. Released on 2026-12-31; the repository protections for pull requests are still open                      |

^G-4 **Production release: passed (2026-12-31).** Is in ST_done. The [acceptance record](08-evidence-ledger/04-publication-and-maintenance.md#g4-acceptance-2026-12-31) contains the evidence. The acceptance criteria were: all mandatory release criteria pass with reproducible evidence, no outstanding expected failures or prohibited publication paths. Explicit product-owner authorization required for tagging and publishing. Follow the design release retry/new-tag policy. Preserve the final HTML and PDF and actual release evidence.

### Deferred or excluded

The explorer and automatic relationship-type discovery are approved for Release 1; multiple-level projections, semantic diff and additional adapters are later ideas. Native MCP, placeholder items, item transclusion, mandatory project-wide catalogs, general note management and 2D node-edge explorer rendering are not planned. Spreadsheet semantics, arbitrary NLP, graphical source write-back and certification claims remain excluded from the current requirements.

### Integration and next step

WP-08 specification increment (REQ-054–REQ-060, TST-42–TST-48): the version-specific Draft 2020-12 schema defines the independent wire format; the binder fixes Unicode-code-point coordinates, original-byte provenance, fragment and scope states, content digest framing, explicit validity/completeness, semantic invariants, privacy projection and read-first migration. Three positive fixture profiles, 26 structural rejection cases and independent UTF-8/CRLF byte witnesses pass using the separate pinned JSON Schema validator. The package schema is included in distribution checks. Runtime requirements are explicitly outstanding and remain strict release gates; no directive behavior or existing export/inventory writer changed. WP-09 uses this contract next.

G-2 PDF correction: [documentation run 52167090143](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52167090143) compiled the relationship-only row increment but rejected a 1.21 pt vertical overflow at a continued framed listing. Configure 2 pt vertical listing padding instead of the default 3 pt; keep horizontal padding, page geometry, framed listing continuation hints and the strict overflow gate unchanged. The local TinyTeX build with Filetree now has no overfull vertical boxes, 118 pages, 1097 internal links, 983 destinations and zero link/layout checker problems. Implementation, Python lint and Markdown lint passed on the prior increment. The correction's implementation, documentation and both lint workflows passed; final cross-platform release acceptance remains separate.

Relationship-only table increment (REQ-053, DD-06/DD-07, TST-41): the initial ten integration fixtures reproduced missing or misattributed typed edges. The implemented collector observes the first cell independently of structural ownership and the registry resolves its subject; unresolved numbered or ambiguous candidates and conflicting explicit subjects do not fall back. The model export preserves subject and header locations in addition to target evidence. All 15 focused fixtures passed, covering native tables, multiple columns, inverse and neutral vocabulary, singleton subjects, external registry, generic ownership, invalid endpoints, clean/incremental/parallel builds and compiled PDF links. The guide contains a live relationship-only row linking the existing scenario and requirement. Strict HTML and compiled PDF with the pinned Filetree revision passed; the independent PDF link and layout checker reported 118 pages, 1098 internal links, 983 destinations and zero problems. Full locked Linux suite with TinyTeX and Filetree: 755 passed, one native PlantUML skip and two existing i18n expected failures; the separately rerun final focused set included two additional cases (directive table and compiled relationship-row PDF). Ruff and Markdown lint passed. CI and full release acceptance remain separate gates.

WP-07 completion increment: the existing XML and native diagram-resource discovery/placement adapters now use a bounded lexical PlantUML and Mermaid reader for visible labels, escaped and multiline text, reverse arrow captions, notes, legends and sequence control labels. Unsupported recognized variants fail with diagnostics rather than implying completeness. The reader excludes HTML label attributes, hidden inline SVG/HTML text and Draw.io logical hidden layers, validates page/cell identities and handles visible fallback text. Ten new integration cases cover positive/negative grammar, read-only byte preservation and hidden content. Exact revision-specific ranges, full renderer-language/stylesheet evaluation (outside the supported reader subset), and final cross-platform acceptance are not implied. No directive behavior changed.

WP-06 completion increment: the existing five-language vocabulary tables are checked against the actual registered language packs. The user guide now includes a copyable, self-contained strict-build example with custom neutral vocabulary, exact direct verification coverage, incoming index and matrix, duplicate-evidence and containment explanations, actual view options, export and troubleshooting. The new integration fixture reads the configuration and Markdown directly from the guide, tests the exact edges, evidence, HTML views and a strict negative coverage result. The planned report/explorer interfaces remain expressly distinct from implemented directives. No runtime directive changed.

Problem-resolution vocabulary increment (REQ-016–REQ-019, REQ-052; DD-07; TST-15–TST-17, TST-40): add distinct `fixes`, `solves` and `resolves` keys to all five language packs and list every built-in alias and conjunction in the user guide. The initial focused run reproduced 34 failures for the missing vocabulary, configuration collisions and exported typed edges. After implementation, focused grammar and prose tests passed (261), including a reference-table synchronization test, multilingual forward/inverse declarations, distinct exported edges and inverse table headers. Full locked Linux suite with the pinned TinyTeX toolchain: 713 passed, one native PlantUML skip, two previously recorded expected failures; Markdown lint, Ruff checks, wheel/sdist build and eight PDF layout tests passed. Strict dogfood HTML and compiled PDF passed with Tracey and pinned Filetree; the PDF had 111 pages, 1,063 internal links, 900 destinations and no checker problems, and the five language tables were extracted and checked. No directive behavior changed. Overall Release 1 acceptance and CI matrix remain separate gates.

WP-04 grid fix integrated at [b8c2713](https://github.com/hermesbaby/sphinx-tracey/commit/b8c2713a9d58d048433dcf0921ab57cb11fdd086); all four GitHub checks passed, including [implementation](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52156101353) and [documentation](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52156101409). Local full non-PDF tests: 637 passed, one skipped, three deselected and two expected failures. The old grid expected failure is now an ordinary passing regression.

WP-05: the initial test run reproduced missing sentence recognition and a partial wrapped conditional claim. The shared vocabulary matcher now processes complete prose sentence spans, preserving source mention positions, with existing line/cell forms and direct generic graphical references. The acceptance fixtures cover multilingual predicates, wrapped text, quotes and other negative cases, definition-list scope, tables, generated content, embedded rST and incremental/parallel builds. Three informational cross-reference sentences in the binder were rephrased because they had no implicit subject; the existing diagnostic was retained.

WP-04 completion increment: red/green fixtures reproduce an invalid 19-digit next-ID suggestion, a successful dry-run of an out-of-project edit and stale snapshot, alias-based allocation ordering, and stale reference-only document, include, CSV and graphical inputs. The fixes share the preflight across dry-run and write mode, resolve physical paths before ordering, retain observed source snapshots (including native template inputs and graphical dependencies), and render Exhausted without generating an invalid ID. All 18 focused cases passed on the base increment before reconciling the concurrent multilingual relationship change. Strict HTML and TinyTeX PDF dogfood with Filetree passed; the live next-ID view exposes seven real numbered families (including detailed-design and open-decision families). The independent PDF checker reported 109 pages, 1068 internal links, 886 destinations and zero problems. Exact revision-specific ranges, full adapter/version conformance, source races outside cooperating locks and release acceptance remain tracked by their existing work packages.

WP-04 grid-item increment: the original strict failure was reproduced; native validation runs during nested parsing before the collector. The fix preserves the authored marker observation while moving the marker-only paragraph inside the preceding native item, with no warning suppression. Regression witnesses cover MyST colon/backtick and embedded rST, unchanged scope membership and ownership, original marker location, negative native validation, byte-preserving allocation and real HTML.

G-1 was integrated at [987eb24](https://github.com/hermesbaby/sphinx-tracey/commit/987eb244c2eef3f95540a3bc4b9e333658e3e154). Implementation ([run 52154423277](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52154423277)), documentation ([run 52154423368](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52154423368)) and Markdown lint ([run 52154423294](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52154423294)) passed. Local strict dogfood HTML and TinyTeX PDF passed (109 pages, 1,025 internal links, 870 destinations, no checker problems); the non-PDF test run on Linux reported 605 passed, one skipped, three deselected and three known expected failures.

WP-04 identifier-boundary increment: focused tests first reproduced the incorrect acceptance of digit-leading candidates and 19-digit assignments (11 failures), then passed after enforcing the initial-letter rule and checking the numerical bound before returning any allocation plan. The tests cover the last valid slot, occupied definitions and unresolved references, same-family batch exhaustion, unrelated requests, byte and mtime preservation, explicit CLI, dry-run, cached live-save, malformed source candidates and invalid imported identities. The grid-item defect was addressed in the subsequent increment. Full scope and physical provenance acceptance stays open in the explicitly scheduled later work packages.

G-1 approved scope without a runtime acceptance waiver. Phase 2 WP-04 closes the identified core defect regressions: identifier bounds, exhaustion, detached grid-item normalization, next-ID exhaustion, physical path ordering and preflight of observed source snapshots in both allocation modes. WP-05 implements controlled prose sentences. WP-06 supplies a tested guide and WP-07 defines and implements a bounded graphical label subset. WP-07a implements relationship-only table rows; exact revision-specific provenance and full acceptance stay open. Update the requirements, design, test specification and user guide together for any normative change. Every work package must record applicable lint, full test, build and CI results separately from historical evidence.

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
matrix remain the separate WP-10, WP-11 and WP-16/WP-17 gates.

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

Independent WP-09 review (2026-12-27): the [review register](07-review-findings.md) records RF-001 through RF-006 against the reviewed baseline, including two blocking findings concerning cross-file scope boundaries and generated content provenance. Implementation and previously passing CI evidence remain recorded above; the corrective increment below closes these findings. Use the register for individual closure evidence.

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
items and 24 source files. WP-11 and WP-12 own distributed and localized
integration; WP-16/WP-17 remain full release acceptance gates.

Independent WP-11 fallback review: RF-007 records the mixed-format default-branch conflict that was silently resolved by the original fallback implementation. The regression initially failed, then passed after evaluating every validated default-branch declaration rather than only self-declared defaults. The complementary fixture verifies an invalid declared default is reported as invalid rather than missing and that an explicit matching branch remains exclusive. Three focused cases and all 53 inventory tests passed locally, including compiled PDF links with pinned TinyTeX. Ruff lint/format and Markdown lint passed; integration requires the applicable CI checks.

WP-11 integration: [revision f2bc278](https://github.com/hermesbaby/sphinx-tracey/commit/f2bc2784f4926b1113472b8cf972c1720a7358bc), including the independently corrected RF-007, passed [implementation](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52183016238), [documentation](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52183016239), [Python lint](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52183016213) and [Markdown lint](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52183016354). The exact verified revision was integrated into main. All 53 local inventory tests passed; the independent binder TIF verifier checked 203 items and 28 sources. Localized acceptance remains in WP-12.

WP-12 compatibility follow-up: the real HermesBaby 2026.11.13.55 workflow resolves Sphinx 8.2.3 and MyST 4.0.1. Its reproduction failed because MyST 4 does not accept the newer native `block_text` argument. The adapter now forwards that argument only when it was supplied by the native parser, retaining the existing fail-closed provenance behavior otherwise. Three native directive fixtures and two translation fixtures passed on the older stack, and the real gettext plus repeated PO-update workflow succeeded. This workspace has no Xvfb or process-socket support for the HermesBaby HTML theme; a separate local run of the real HermesBaby CLI with only the HTML theme/templates temporarily switched to Alabaster completed all three language builds and exact anchor assertions. The unmodified default-theme HTML workflow remains a mandatory CI check. The text-only fixture skips unrelated Xvfb startup only on hosts without Xvfb.

WP-13 recovery increment: the standalone Typer interface retains allocation and adds independent validate, query and check commands. One engine implements project-qualified deterministic paths, depth and relationship filters, incidence-based orphans, exact coverage gates and explicit incomplete evidence. The live report uses that engine and native destinations, including compiled PDF. The subprocess suite checks read-only behavior, no Sphinx import, no network/process activity, source-byte verification and exit statuses. Full workflow acceptance remains pending.

WP-12 integration: [revision 0d161ee](https://github.com/hermesbaby/sphinx-tracey/commit/0d161eec2babcc05d4594c5d9bfe607e5b0db8e7) passed [implementation](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52184848362), including the exact pinned HermesBaby integration and Linux/Windows jobs, [documentation](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52184848311), [Python lint](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52184848316) and [Markdown lint](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52184848285). The exact revision is integrated into main. All 131 targeted local tests passed.

WP-13 local full run initially exposed a nondeterministic test-fixture failure: Git's background maintenance removed its own transient `.git/objects/maintenance.lock` between source snapshots. No authored file changed. Disposable integration repositories now disable automatic Git maintenance and garbage collection, retaining the exact source snapshot assertion rather than weakening it.

WP-13 local verification after the fixture race correction: 860 passed, one native PlantUML case skipped because the executable is absent on this host. The full strict binder model and HTML builds passed; the live report displayed 3/3 coverage, the actual 171-page PDF passed independent layout and link checks (1,281 internal links, 1,719 destinations, zero problems). Independent review then reproduced a pre-WP-13 cache upgrade exception (RF-008) and corrected the persisted environment/domain versions.
