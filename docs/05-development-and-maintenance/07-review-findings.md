# Review findings

This register retains independent engineering review findings, their dispositions, corrective actions and verification evidence. The [development methodology](https://hermesbaby.github.io/engineering-handbook/02-methodology.html) defines the workflow. The [continuation ledger](08-evidence-ledger/index.md) tracks work-package and release-gate status; this register is the detailed source of truth for individual findings.

Each finding has a permanent identifier in the RF family. Allocate a new identifier for a new finding; never reuse an identifier or delete a closed finding. Historical review-local identifiers in earlier evidence remain unchanged and do not belong to this register.

## Finding index

The generated index links to all registered findings, including closed ones, and shows their state. Severity and state are maintained in the individual finding records. The [status model](06-development-plan.md#status-model) defines the states; a finding in ST_done is closed.

~~~{tracey-index}
:family: RF
:columns: id, title, outgoing
:type: is-in
:sort: id
~~~

## Independent WP-09 review — 2026-12-27

Reviewed baseline: [528d21f](https://github.com/hermesbaby/sphinx-tracey/commit/528d21f028a5c7d1f33998e41a51e7ba7fc623d9), including the merged source-provenance implementation. Review scope: requirements, design, TIF contract, implementation, executable tests, documentation and CI evidence.

All 31 existing provenance tests passed. The additional scope, adapter and incremental regression set passed 121 tests, including a successful rerun of one PDF fixture with the pinned TinyTeX toolchain after it failed with the incomplete system TeX installation. The strict dogfood model build and independent verifier passed: 196 local items with exact scopes and marker ranges, 878 occurrences with physical ranges and 1,638 physical range records verified. All four CI workflows on the reviewed baseline passed. The additional independent probes below nevertheless exposed defects. These results do not constitute full release acceptance.

Review disposition: WP-09 is implemented but not fully accepted. The two high-severity findings block its acceptance and the use of its provenance as authoritative TIF input. The remaining findings require correction or an explicit approved disposition before the applicable acceptance gate.

### ^RF-001 — Structural scope across file boundaries

- Severity: High (blocking).
- Is in ST_done.
- Work package: WP-09.
- Affected requirement and scenario: REQ-056; TST-44.

**Finding.** A native include can introduce a sibling heading that closes the including section. The following minimal files reproduce an incorrect physical scope while the native structural parentage is correct.

~~~~markdown
# Document ^DOC-001

## First section ^SEC-001

First paragraph.

~~~{include} part.inc
~~~

^REQ-002 Following requirement.
~~~~

The included file contains:

~~~~markdown
## Second section ^SEC-002

^REQ-001 Second paragraph.
~~~~

A strict model build succeeds. The native hierarchy places the following requirement under the second section. The first section's partial scope incorrectly includes that requirement's bytes; the second section reports an exact scope while omitting its descendant. See the reviewed [scope collector](https://github.com/hermesbaby/sphinx-tracey/blob/528d21f028a5c7d1f33998e41a51e7ba7fc623d9/src/sphinx_tracey/collector.py#L738-L894).

**Corrective action and closure criteria.** Derive ordered physical fragments from native structural membership across source and placement boundaries. Add independent byte-slice fixtures for sibling and ancestor headings introduced by includes, return to the including file, and nested/repeated placements. Verify that every required descendant is included, no unrelated sibling bytes are included, and exactness is never asserted for incomplete scopes. Compare clean, incremental and parallel exports.

**Closure evidence.** Corrective implementation: native heading ownership slices the expanded physical stream at the next non-descendant heading. The sibling-heading and nested include regressions assert fragment lists, placement depth and following requirements' owners; clean, incremental and parallel builds with a second document agree. Additional release matrix checks remain in WP-16.

### ^RF-002 — Generated content without inline nodes loses provenance

- Severity: High (blocking).
- Is in ST_done.
- Work package: WP-09.
- Affected requirements and scenarios: REQ-055, REQ-056; TST-43, TST-44.

**Finding.** A data template producing a literal code block can escape generated-content provenance collection.

~~~~markdown
# Document ^DOC-001

~~~{datatemplate:json} data.json

    {{ data.x }}
~~~
~~~~

With a local data file containing `{"x":"hello"}`, a strict model build succeeds. The dependency is absent from the source provenance table, the generated fragment is absent, and the enclosing scope incorrectly reports exact. The [reviewed parser](https://github.com/hermesbaby/sphinx-tracey/blob/528d21f028a5c7d1f33998e41a51e7ba7fc623d9/src/sphinx_tracey/parser.py#L289-L306) derives generation events from inline-node observations.

**Corrective action and closure criteria.** Capture invocation and effective dependencies at the native directive boundary independently of output node types. Verify literal-only, ordinary text, empty and mixed output, nested placement and dependency changes. Preserve generated and partial states without manufacturing authored output positions or re-rendering templates. Verify input-byte identities and clean/incremental/parallel equivalence.

**Closure evidence.** Corrective implementation: dependency events are captured at the native MyST and embedded rST directive boundaries, including literal-only, empty, mixed and ordinary output. Tests assert dependency SHA-256, partial scope, nested include placement and dependency-refresh equivalence across clean, incremental and parallel builds.

### ^RF-003 — Occurrence ranges near protected inline content

- Severity: Medium.
- Is in ST_done.
- Work package: WP-09.
- Affected requirement and scenario: REQ-055; TST-43.

**Finding.** When this sentence is authored on one line, the eligible plain-text reference resolves, but its physical range is null:

~~~~markdown
^REQ-001 Requirement.

^TC-001 Uses [REQ-001](https://example.com/REQ-001) and REQ-001.
~~~~

A similar case with the identifier in an HTML attribute also loses the eligible plain-text occurrence's range. The [reviewed collector](https://github.com/hermesbaby/sphinx-tracey/blob/528d21f028a5c7d1f33998e41a51e7ba7fc623d9/src/sphinx_tracey/collector.py#L1020-L1061) compares native occurrences with a separate lexical candidate count. Withholding an uncertain range is safer than guessing, but this ordinary authoring case should retain its witnessed position.

**Corrective action and closure criteria.** Align physical candidate positions with native inline decisions. Verify exact byte offsets of eligible occurrences beside explicit links, URLs, HTML attributes, escaped text, code spans and repeated identifiers. Preserve exclusion semantics and mark genuinely ambiguous mappings unavailable.

**Closure evidence.** Corrective implementation: native inline rule observations mask protected syntax in physical candidate matching. Regression fixtures assert exact eligible byte offsets beside explicit links, autolinks, HTML attributes, backticks, escaped tokens and repeated identifiers surrounded by escaped punctuation. Ambiguous range tests remain negative controls.

### ^RF-004 — CSV encoding and BOM limitations

- Severity: Medium.
- Is in ST_done.
- Work package: WP-09.
- Affected requirement and scenarios: REQ-055; TST-43, TST-44.

**Finding.** Strict builds reject an external UTF-8 CSV with a BOM (unsupported physical normalization) and a native CSV with a declared ISO-8859-1 encoding (unsupported CSV encoding). The reviewed [CSV adapter](https://github.com/hermesbaby/sphinx-tracey/blob/528d21f028a5c7d1f33998e41a51e7ba7fc623d9/src/sphinx_tracey/adapters.py#L613-L617) restricts encoding explicitly. The [TIF contract](../03-specification/05-interface-specifications/01-tracey-interchange-format.md) defines BOM treatment and reversible actual encoding. This limitation partly predates WP-09.

**Corrective action and closure criteria.** Reconcile supported CSV encodings with the approved source policy. Verify byte-accurate marker, occurrence and row ranges with a BOM and supported reversible encodings, including multiline quoted fields. Unsupported or nonreversible inputs must not claim exact provenance. Any restriction of approved behavior requires product-owner agreement, not merely a test adjustment.

**Closure evidence.** Corrective implementation: CSV ranges use the actual reversible physical codec and exclude the leading BOM from authored coordinates. Regression fixtures independently verify multiline CRLF row, marker and reference bytes in UTF-8 BOM, UTF-16 BOM and ISO-8859-1 encodings; the independent TIF reader verifies each source.

### ^RF-005 — Verification of completeness and ownership

- Severity: Medium.
- Is in ST_done.
- Work package: WP-09.
- Affected requirements and scenarios: REQ-055, REQ-056; TST-43, TST-44.

**Finding.** The byte-witness tests establish the validity of many reported ranges but do not always establish completeness or structural membership. The [ambiguous native rST test](https://github.com/hermesbaby/sphinx-tracey/blob/528d21f028a5c7d1f33998e41a51e7ba7fc623d9/tests/integration/test_exact_provenance.py#L392-L409) passes if both ranges are absent; the [included paragraph test](https://github.com/hermesbaby/sphinx-tracey/blob/528d21f028a5c7d1f33998e41a51e7ba7fc623d9/tests/integration/test_exact_provenance.py#L159-L175) allows a non-exact scope. These are useful fail-closed controls, not sufficient positive evidence. The dogfood checker establishes coordinate/digest validity for reported ranges, not exhaustive semantic membership.

**Corrective action and closure criteria.** Retain negative controls and add complementary positive tests with independently enumerated expected markers, occurrences, byte slices, fragment order, scope membership and ownership. Cover repeated native cell text, all supported structural variants, unavailable source cases (including an actual escaping symlink), generated-only output and include-induced boundary changes. A missing required witness, unintended extra fragment, falsely exact scope or incorrect owner must fail the relevant test.

**Closure evidence.** Complementary positive tests enumerate exact sibling-section fragments and owner, native repeated grid-cell references, generated-only output, and rejection of an escaping symlink as a verified source. The 44-case structural membership matrix now additionally asserts exact physical fragments and all eligible occurrence witnesses; it exposed and verifies the correction of a missing table-caption range. The full release adapter/version matrix remains in WP-16.

### ^RF-006 — Inconsistent current implementation description

- Severity: Low.
- Is in ST_done.
- Work package: WP-09.
- Affected design and documentation: ADR-015, ADR-016; [software design](../03-specification/03-software-design/index.md), [continuation](08-evidence-ledger/index.md) and [user guide](../02-user-documentation/01-user-guide/index.md).

**Finding.** The [reviewed design description](https://github.com/hermesbaby/sphinx-tracey/blob/528d21f028a5c7d1f33998e41a51e7ba7fc623d9/docs/03-software-design.md#L45) still describes the current export as lacking physical scope ranges and characterizes exact ranges as future functionality. The legacy diagnostic export already exposes these facts, subject to the open implementation findings.

**Corrective action and closure criteria.** Align the design, user guide and continuation ledger with demonstrated runtime behavior and limitations. Distinguish legacy diagnostic fields, WP-09 source collection, planned TIF serialization and final release acceptance. Verify strict documentation builds and preserve the normative contract.

**Closure evidence.** Software design and user guide distinguish the legacy model's physical provenance from the TIF writer and independent reader. The continuation ledger reflects corrective verification and remaining acceptance. Strict HTML and PDF builds and an independent TIF binder check passed; final CI passed.

All six corrections were verified in [revision a0f1baa](https://github.com/hermesbaby/sphinx-tracey/commit/a0f1baa276eec0cdaa12b83622dbede439d52687).
The locked local suite passed 823 tests (one native PlantUML dependency
unavailable, two expected failures for separate open work packages).
The 44-case scope matrix passed with exact range and membership checks.
The [implementation](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52178671128),
[documentation](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52178671203),
[Python lint](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52178671285)
and [Markdown lint](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52178671150)
workflows passed. The wider release adapter/version matrix still belongs to
WP-16/WP-17, not to this corrective increment.

## Independent WP-11 fallback review — 2026-12-27

Reviewed baseline: [ca91447](https://github.com/hermesbaby/sphinx-tracey/commit/ca914475b47ee1ebd6a1fe34f34542575a7ee746).

### ^RF-007 — Conflicting default-branch declarations

- Severity: Medium.
- Is in ST_done.
- Work package: WP-11.
- Affected requirement and scenario: REQ-059; TST-47.

**Finding.** During default-branch fallback, the inventory only considered snapshots whose own branch matched their default declaration. A valid TIF snapshot on `main` and a legacy snapshot on `feature` declaring `develop` as its default silently selected `main` for an unrelated consumer branch. This contradicts the TIF contract's requirement that conflicting default declarations make fallback unavailable.

**Corrective action and closure criteria.** Evaluate all validated branch declarations when fallback is needed. A single consistent declaration selects that exact branch, including a present invalid snapshot; conflicting declarations prevent fallback. An explicit matching branch retains precedence. Independent disposable Git fixtures must cover both consistent and conflicting mixed-format declarations, invalid selected defaults and matching branches.

**Closure evidence.** The conflicting mixed-format fixture failed before the correction. All three focused cases passed after the correction, including the invalid-default selection record and matching-branch control. No normative behavior or wire format changed. The complete local inventory regression passed all 53 tests, including compiled PDF links, using the pinned TinyTeX distribution. Ruff and Markdown lint passed. All four CI workflows passed on [revision f2bc278](https://github.com/hermesbaby/sphinx-tracey/commit/f2bc2784f4926b1113472b8cf972c1720a7358bc), now integrated into main.

## Independent WP-13 cache upgrade review — 2026-12-27

### ^RF-008 — Persisted report data schema version

- Severity: Medium.
- Is in ST_done.
- Work package: WP-13.
- Affected requirement and scenario: REQ-037, REQ-063; TST-50.

**Finding.** The recovered report implementation added a slot to persisted document data without changing the domain or extension environment version. Restoring a pre-WP-13 cache without that slot raised an exception before rendering.

**Corrective action and closure criteria.** Increment the persisted data versions. Exercise a real Sphinx cache with the earlier version and absent slot; verify that an unchanged source tree builds without manual cache removal. Preserve existing incremental behavior.

**Closure evidence.** The local regression reproduced the missing-slot failure before the correction and passed after the environment/domain version increase. The same cache regression passed on the reviewed main revision `147c357`; Linux and Windows [implementation CI](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52280304456) and strict [documentation CI](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52280304871) passed. The local G-3 review reran the old-cache fixture successfully.

(independent-g3-review-2026-12-28)=

## Independent G-3 review — 2026-12-28

Reviewed baseline: [147c357](https://github.com/hermesbaby/sphinx-tracey/commit/147c35766583e065e62cbb0ee9d5aa103b8510c9). Scope: WP-13 through WP-15, REQ-061–REQ-067, TST-49–TST-53, relevant architecture, user documentation, runtime and independent regression evidence. The review found no further WP-13 defect. The cross-project explorer destination probe verified the local and selected external project links; ambiguous identities are excluded by the registry rather than given another project's link.

### ^RF-009 — Equivalent family restrictions conflict

- Severity: Medium.
- Is in ST_done.
- Work package: WP-14.
- Affected requirement and scenario: REQ-006, REQ-064; TST-51; ADR-020.

**Finding.** Two YAML resources declaring the same directed pair with source `SYS-REQ` and `SYS.REQ` respectively were rejected as incompatible. These spellings name the same numbered family. The YAML/legacy configuration composition had the same raw-string comparison.

**Corrective action and closure criteria.** Compare directed pairs using the existing family grammar in both composition paths, preserving case, segment boundaries and orientation. Equivalent delimiter spellings shall compose; reversed pairs remain disallowed and genuinely different restrictions conflict.

**Closure evidence.** The new independent fixture failed before the correction and passed afterward; all 13 vocabulary-resource and domain-example unit tests passed. The correction is recorded in [corrective commit a0a0b96](https://github.com/hermesbaby/sphinx-tracey/commit/a0a0b9679aeb34f619a09a9a4ad3317fa58f6103). The existing conflict and reversed-orientation negative controls remain unchanged. The corrective revision passed Linux implementation and strict documentation CI; see the [corrective implementation run](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52285979969). Closure was confirmed on [integrated revision c83ef2d](https://github.com/hermesbaby/sphinx-tracey/commit/c83ef2d4b8179f7aac768fa76370960dcdd7a04a), with all applicable CI passing, including [implementation](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52287921631) and [documentation](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52287921706).

### ^RF-010 — Explorer findings ignore the selected maximum depth

- Severity: Medium.
- Is in ST_done.
- Work package: WP-15.
- Affected requirement and scenario: REQ-062, REQ-067; TST-53; ADR-011.

**Finding.** Given a two-hop path from a test case through a software requirement to a system requirement, the explorer's findings view reported the test case uncovered even with maximum depth two, while the path view reported full coverage. The findings view always requested a single hop.

**Corrective action and closure criteria.** Use the selected depth in findings and paths; the matrix remains a direct-edge view. Verify both observations in an actual offline browser, and preserve the independent portable-engine parity and invalid-depth behavior.

**Closure evidence.** The expanded native Sphinx fixture and actual Chromium regression reproduced the false uncovered result before correction and passed after it. The independent cross-project destination fixture also passed. The correction is recorded in [corrective commit 3b238c2](https://github.com/hermesbaby/sphinx-tracey/commit/3b238c2fc9020b8d5bde4bdab4a1b84913f6f6a6). No authored facts, wire format or approved scope changed. The dedicated real-browser job passed in the [G-3 implementation run](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52285979969); the strict HTML and PDF builds also passed. Closure was confirmed on [integrated revision c83ef2d](https://github.com/hermesbaby/sphinx-tracey/commit/c83ef2d4b8179f7aac768fa76370960dcdd7a04a), with all applicable CI passing, including all seven dedicated browser tests in [implementation](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52287921631) and the [documentation workflow](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52287921706).

## Independent WP-20 federation review — 2026-12-28

Reviewed baseline: [84de7e8](https://github.com/hermesbaby/sphinx-tracey/commit/84de7e84c2fe94828484043b407c3109d4eed57d). The reviewer examined configuration, input freshness, selection and conflict handling, TIF projection, publication authority, and verification evidence. The review found no other confirmed blocking defect, and independently confirmed that credentials passed through a configuration override were absent from the persisted Sphinx environment. The real handbook/consumer acceptance remains outstanding.

### ^RF-011 — Missing remote HEAD treated as empty inventory

- Severity: High (blocking).
- Is in ST_done.
- Work package: WP-20.
- Affected requirements and scenario: REQ-032, REQ-068; TST-54.

**Finding.** A nonempty Git inventory whose symbolic HEAD points to a nonexistent branch returned no HEAD from the remote query. The reader classified it as empty, deleted the last valid cache, emitted no diagnostic and thereby permitted incomplete federation evidence to authorize publication.

**Corrective action and closure criteria.** Distinguish a genuinely empty repository from a repository advertising refs without a resolvable HEAD. Preserve the cached revision and report stale evidence when available; report unavailable evidence when uncached. Both conditions shall prevent complete selection and publication. Keep the genuinely empty inventory behavior.

**Verification evidence.** The new live Git/Sphinx regression failed before the correction at the missing stale diagnostic. It passed after the correction, including cached and uncached input states, retained cached revision, incomplete selection and unchanged publication/supplier refs. The existing true-empty, unavailable and offline cache fixtures passed in the same three-test focused run. Independent corrective review and all applicable CI are still required.

### ^RF-012 — Independent schema verification omitted TIF-2

- Severity: Medium.
- Is in ST_done.
- Work package: WP-20.
- Affected requirement and scenario: REQ-068; TST-54.

**Finding.** The separately pinned schema-conformance CI environment exercised only TIF-1. The existing TIF-2 semantic-reader and schema tests ran in the production test environment, so successful independent schema CI did not establish version-2 conformance.

**Corrective action and closure criteria.** Extend the independent raw-schema probe without importing the production reader or writer. Exercise a complete federated configuration, incomplete stale evidence, structural negatives for input provenance and selected-project witnesses, and rejection across schema versions. Retain the semantic reader checks for cross-record invariants and all TIF-1 checks.

**Verification evidence.** The local standalone checker accepted two version-2 states, rejected 13 structural mutations and rejected each version against the other schema; all three version-1 profiles, 26 rejection cases and byte witnesses still passed. The separately pinned CI job and independent corrective review remain pending.

### ^RF-013 — Newline-terminated TIF-2 input hashes

- Severity: Medium.
- Is in ST_done.
- Work package: WP-20.
- Affected requirement and scenario: REQ-068; TST-54.

**Finding.** The schema patterns used the regular-expression end anchor, which may match immediately before a terminal newline. The production reader accepted an inventory identity or immutable inventory revision whose advertised hash included a trailing newline.

**Corrective action and closure criteria.** Require the actual end of the string for the federation identity, input revision and selected-project witness hash patterns. Exercise the reader and independent raw-schema checker with terminal-newline mutations. Keep the existing valid SHA-1 and SHA-256 forms and the TIF-1 contract. Review the inherited TIF hash constraints separately during integrated verification.

**Verification evidence.** Two of the focused semantic-reader cases failed before the corrective change. All 14 version-2 reader tests passed afterward. The independent-schema script passed two valid version-2 states, 16 structural rejection cases, cross-version rejection and all original version-1 cases locally.

**Corrective acceptance (RF-011 through RF-013).** Independent review reran the malformed-HEAD controls, the pinned independent schema runner and all 14 version-2 reader tests using isolated archives of the corresponding corrections. The combined exact corrective revision [5ac1a77](https://github.com/hermesbaby/sphinx-tracey/commit/5ac1a7708f6d6785f8f2d7d4408184e366ef1898) passed [implementation](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52320762274), [documentation](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52320762268), [Python lint](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52320762303) and [Markdown lint](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52320762207). This closes the individual findings, not the expanded WP-20 scope or G-3b acceptance.

### ^RF-014 — Concurrent deletion of an explicit inventory branch

- Severity: High (blocking).
- Is in ST_done.
- Work package: WP-20.
- Affected requirement, decision and scenario: REQ-068, ADR-024, TST-54.

**Finding.** Independent review of the storage-ref increment demonstrated that a normal push could recreate an explicitly selected branch deleted after a successful fetch.

**Corrective action and closure criteria.** Guard publication with a compare-and-swap lease for the exact fetched storage branch head, independently requiring the candidate to have that fetched commit as its sole parent. Reject concurrent deletion and non-fast-forward candidates. Retain the original default-branch bootstrap behavior.

**Verification evidence.** The new disposable Git regression failed before correction because the branch was recreated. Both focused cases passed after correction: normal explicit storage publication and refusal of an unrelated candidate or deletion between fetch and push. The target ref is derived directly from the configured selector. Independent corrective review reproduced the four focused cases and inspected the exact-parent guard. The final [implementation workflow](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52323333108) passed; see the WP-20 integration evidence in the continuation.

### ^RF-015 — Handbook PDF overflow diagnostic check

- Severity: Medium.
- Is in ST_done.
- Work package: WP-22.
- Affected evidence: independent handbook compiled-PDF workflow.

**Finding.** The initial workflow searched for two literal backslashes before the TeX vertical-box diagnostic rather than the single backslash present in actual logs; it also omitted the horizontal-box diagnostic.

**Corrective action and verification.** The [corrective revision](https://github.com/hermesbaby/engineering-handbook/commit/7c5f483356a3dac8c76dd4f103fc0ec97d1e8588) checks both actual diagnostic strings. Independent corrective review confirmed the change. The [feature CI](https://github.com/hermesbaby/engineering-handbook/actions/runs/52330054236) and [main CI](https://github.com/hermesbaby/engineering-handbook/actions/runs/52330920242) passed the compiled PDF check. Public HTML deployment was subsequently verified; see the continuation ledger for the historical and current revision-specific evidence.

## WP-17 performance feasibility review — 2026-12-29

### ^RF-016 — Inherited TIF exact-string schema constraints

- Severity: High.
- Is in ST_done. Independent raw-schema oracle and reconciled candidate CI passed.
- Work package: WP-17.
- Affected requirements: REQ-054, REQ-055, REQ-068; TST-48 and TST-54.

**Finding.** The inherited terminal-dollar patterns noted for follow-up in RF-013 allowed a final newline in a Python structural match. Direct runtime controls reproduced acceptance of a newline-terminated repository revision and source SHA-256. A differential experiment reported 33 differences in 5,431 version-1 fixture mutations; the compiled validator rejected those strings. This is a feasibility finding, not an independent review closure.

**Corrective action.** Require the actual end of the string in both bundled schemas, including inherited identifier, repository revision, path and digest patterns. Preserve all valid values, offline semantics, and existing independent structural and semantic checks. The compiled runtime validator may process external inputs only with the full semantic reader and independent conformance controls.

**Verification evidence.** The four version-specific hash/revision negative controls pass after correction. The same 5,431-mutation experiment now has zero differences; the maintained differential checker extends this to 7,328 mutations across both versions with zero differences. The independent Python schema checker passes 28 version-1 and 25 version-2 structural rejection cases, plus the valid profiles/states and byte witnesses. Local TIF runtime and inventory-input suites passed; the [complete implementation CI](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52531766016) on the acceptance candidate passed, including independent schema conformance, compiled/runtime equivalence and Linux/Windows integration. Independent corrective review and verification of the final integrated revision remain open.

## WP-16 rendered-artifact inspection — 2026-12-29

### ^RF-017 — Duplicate PDF transparency-group dictionary entries

- Severity: Medium (open quality risk; no demonstrated destination or semantic failure).
- Is in ST_done. Strict inspection of the corrected and final candidate CI PDFs passed.
- Work package: WP-16 discovery; WP-17 quality assessment.
- Affected requirement and scenario: REQ-040, TST-29.

**Finding.** The actual compiled PDF from candidate 99ead78928a67d81377bc8bb2786940c1aa174d8 ([documentation CI](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52538027270), artifact 18152505355) emits pypdf warnings for duplicate `/Group` dictionary keys in embedded artwork Form XObjects, including the cover logo and handbook illustration. Raw PDF inspection confirms two `/Group` keys within one dictionary. The existing actual-output checks report 228 pages, 1,543 internal links, 2,230 named destinations and zero link/layout problems, and all four external Handbook links are present. This does not establish syntactic cleanliness of every embedded PDF object.

**Corrective action and closure criteria.** Determine whether the duplicate entries originate from the native PDF artwork converter, the PDF inclusion driver or their combination, and assess rendering/interoperability impact. Preserve the actual output evidence; correct the cause if feasible and verify the resulting actual PDF with a strict structural check and the original link/layout/destination controls. Do not merely suppress the reader warning. A justified residual risk, if correction is not appropriate within scope, requires explicit documented disposition before G-4.

**Corrective evidence.** The SHA-256-verified TinyTeX v2026.12.04 archive with the CI package setup reproduces the problem on a minimal transparent SVG converted by Inkscape. Its pdftex.def sets the extra transparency-group flag on every PDF inclusion; pdfTeX also copies the input page's group. The strict reader rejects the unmodified witness. The binder-only compatibility layer restores the earlier no-synthetic-group behavior, retains the original group and fails if the affected driver interface changes unexpectedly. The executable fixture passes with the correction; the corrected and original minimal witnesses render to byte-identical PNG at 100 dpi in Poppler (SHA-256 78814427f165810ca1145430cf06832a8cd14a6df809fa39bcf24b86c034ce12). The full compiled PDF now has a strict reachable-object structural checker; exact CI and the existing destination and layout checks remain required. No runtime or general user Sphinx configuration is changed.

**Actual candidate verification.** The downloaded artifact 18155645023 from [documentation run 52544583380](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52544583380) on 025acbd passed an independent strict read of 7,242 reachable objects, 233 pages, 1,571 internal links and 2,246 destinations with zero problems. The PDF SHA-256 is `84e44fec6d905f84fba03bae47700bd1bc0d6174a2949ed763b3d778ecc53a4b`. Both downloaded HTML and PDF passed exact external Handbook link checks. These are actual candidate artifacts, not mock layouts. The standalone reader and regression fixture corroborate the correction; repeat on the integration candidate.

### ^RF-018 — Unbounded family similarity index allocation

- Severity: Medium.
- Is in ST_done. Exact candidate CI passed.
- Work package: WP-17.
- Affected requirement and scenario: REQ-042, TST-31.

**Finding.** The family deletion-key index creates strings proportional to the square of a family name's length. Unlike the identifier suggestion index, it did not bound this intermediate allocation.

**Correction and evidence.** The red test rejects index construction for a 2,048-character family and compares against exhaustive scoring in both directions. Bound the total estimated key-character budget and individual indexed family lengths, retaining exact scorer fallback for over-budget families and queries. No change to identifier grammar or fuzzy semantics. The red fixture failed before correction; all 52 similarity tests and the held-out quality calibration passed afterward. The separate CI candidate and final integrated result must verify the correction.

**WP-17 corrective acceptance.** The exact final candidate [90a2446](https://github.com/hermesbaby/sphinx-tracey/commit/90a24463fcc7267b5b8aed9850520a92fe5627e8) passed [implementation](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52546500632), including 1,052 Linux passes, 1,039 Windows passes, complementary-execution, installed distributions and independent schema/differential controls. [Documentation](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52546500625) passed; separately downloaded PDF artifact 18155326510 strictly parsed 7,336 objects and verified 236 pages, 1,611 internal links and 2,255 destinations without problems. Both actual HTML/PDF passed four exact external Handbook links. PDF SHA-256: `4d0d8c8b14341f05b212e2b1e66abcd87abdc6f47f7bde9154709119c1dc242e`. Both source linters passed. RF-016 through RF-018 are closed on the verified candidate; evidence is maintained in the continuation. This is independent-tool/fixture verification, not a second-person sign-off. The exact tree was merged into main and post-integration CI remains applicable.

## WP-18 release-preparation review — 2026-12-29

### ^RF-019 — Production publication authority not configured

- Severity: High (blocking G-4).
- Is in ST_done. External controls configured and verified; environment details confirmed by the administrator.
- Work package: WP-18.
- Affected requirement and scenario: REQ-039, TST-30.

**Finding.** GitHub public repository ruleset API returned only rule 30694371, targeting branches, and the environments endpoint returned zero environments. The GitHub administration page was not accessible through the available session. The public PyPI package API returned 404; this does not prove that the name is reserved or a pending trusted publisher exists. No tool could inspect or modify administrator-only publisher/authority settings in the available authenticated connector.

**Corrective action.** The validated release workflow now fails closed if active creation/update/deletion tag rules or a protected tag-only reviewer-gated deployment environment are absent. The exact administrator settings and pending publisher binding are specified in DD-16. The checker cannot establish private actor bypass or trusted publisher details; an authorized administrator must verify those before G-4. The dry run must not create a remote tag, request an OIDC production token or upload to PyPI. The current public preflight correctly failed with missing tag rules. No production authorization or external state change has been inferred.

**Recheck on 2026-12-30.** The preflight still fails: no tag ruleset exists. The deployment environment and the pending publisher were not observable with the available connection, and its attempt to create the immutable-tag ruleset was rejected. The finding remains open. The [continuation](08-evidence-ledger/index.md) contains the full reassessment.

**Partial evidence on 2026-12-30, after administrator configuration.** Two of the three external controls are confirmed. The evidence ledger contains the [observed settings](08-evidence-ledger/04-publication-and-maintenance.md#release-control-evidence-2026-12-30).

- Release-tag rulesets: confirmed through the authenticated repository API, including bypass actors.
- PyPI pending publisher: confirmed from the product owner's screenshot of the PyPI administration page.
- Protected `pypi` environment: not confirmed. The product owner reports that the repository settings are done, but neither the settings nor a complete preflight result has been observed.

The finding remained open until the environment was confirmed.

**Closure on 2026-12-31.** The [complete preflight](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52856591769) passed on `fff1f8d` and confirms the tag rules, the required reviewer and the tag-only deployment policy. The preflight does not cover the reviewer's identity and the disabled administrator bypass. The product owner checked both settings as administrator and confirmed them by statement; no screenshot was provided. The [acceptance record](08-evidence-ledger/04-publication-and-maintenance.md#g4-acceptance-2026-12-31) contains the complete evidence.

### ^RF-020 — Vulnerability advisories in the locked native rendering dependency

- Severity: High (security risk requiring disposition).
- Is in ST_todo. Corrected for Python 3.13 and newer; residual risk on Python 3.12 accepted and monitored within the trusted native-source boundary.
- Work package: WP-18.
- Affected requirements and scenario: REQ-038, REQ-040, TST-29.

**Finding.** The locked 39-package runtime audit on 2026-12-29 reported two reviewed advisories in Docutils 0.22.4 ([CVE-2026-144963](https://github.com/advisories/GHSA-c3cf-rq9c-2hg9) and [CVE-2026-144966](https://github.com/advisories/GHSA-v94f-35v7-v735)), with a fix starting at 0.23.1. The affected native HTML fallback writer is called from Sphinx; Sphinx has a separate native LaTeX image writer, so the precise applicability of the upstream TeX advisory to Sphinx is not asserted. Sphinx 9.1.1 requires Docutils below 0.23. Sphinx 9.2.0 supports corrected Docutils but requires Python 3.13 or later. Do not silently drop the approved Python 3.12 support or violate Sphinx's declared dependency bounds.

**Disposition.** Maintain the approved locked verification and compatibility baseline, explicitly restrict native Sphinx builds to trusted projects/sources and document isolation of unreviewed content, no credentials or private mounts, and output review. This is a risk-reduction operational boundary, not a claim that the vulnerable dependency is fixed. Tracey's standalone untrusted JSON contract remains independent and unchanged. Establish a separately verified recommended Python 3.13/Sphinx 9.2.0/Docutils 0.23.2/MyST 5.2.0 stack. The alternate exact runtime audit returned no known vulnerabilities in the scanned package set; this is a time-bound database result, not a guarantee of security. Preserve both raw reports. Track upgrading the primary lock or receiving a compatible upstream fix for the older stack before broadening the trust boundary. Do not endorse untrusted native rendering with the older stack.

**Recheck on 2026-12-30.** The PyPI advisory data still lists both advisories for Docutils 0.22.4 and none for 0.23.2. No compatible fix for the Python 3.12 stack was found. The disposition is unchanged.

**Partial correction on 2026-12-31.** The product owner decided to move the project's own build to Python 3.14 and to keep Python 3.12 supported and tested. The lock now selects Docutils 0.23.2 for Python 3.13 and newer. The published dependency ranges need no change: a new installation on these versions already receives the corrected release. Python 3.12 keeps Docutils 0.22.4, because the last Sphinx series for that version excludes the correction. For that version the finding is not fixed; the operational boundary above still applies. A test prevents the lock from returning to an uncorrected release for Python 3.13 and newer.

### ^RF-021 — SQLite DBM journal side effects and provenance

- Severity: High (source-integrity and incomplete-witness risk).
- Is in ST_done. Exact candidate original and newer-stack integration verification passed.
- Work package: WP-18 discovery through newer dependency compatibility.
- Affected requirement and scenario: REQ-050, TST-38.

**Finding.** An actual Python 3.13/Sphinx 9.2/Docutils 0.23.2 native-adapter batch initially reported 255 passes, one PlantUML tool omission and one failed DBM loader test. The standard library's SQLite DBM backend defaults to WAL mode; even a native read-only connection creates WAL/SHM companions in the source directory. Main-file bytes alone cannot certify this database's effective state.

**Corrective action and verification.** The new negative control reproduced unwanted native file creation before correction. Check the explicit native DBM invocation's local SQLite header and existing journal companions before native loading in both MyST and embedded rST. Reject an unstable source without adopting claims or changing its files. The approved stable native DBM fixture prepares a rollback-journal snapshot before taking original hashes, retaining the positive native loader, real links and exact source checks. On both Python 3.12 and 3.13, the original seven loader controls plus three argument/option/rST negatives passed. The entire newer dependency integration matrix, mandatory original matrix and actual builder outputs remain required on the exact candidate. This is a safety-preserving clarification of the existing read-only contract; no native database conversion or edit is performed by Tracey.

**WP-18 candidate corrective verification.** The exact [candidate 19662c6](https://github.com/hermesbaby/sphinx-tracey/commit/19662c657f7fcffc8f9b0e21d79ab3df62cca858) passed [implementation CI](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52550465718), including 260 newer-stack passes with no skips, the original Linux/Windows matrices and complementary checks. The actual strict HTML and compiled PDF passed on [documentation CI](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52550466038) after retrying the HTML setup cancellation. The local read-only release preflight rejected the missing external rules. RF-021 is corrected; RF-020 is not represented as a fix to upstream Docutils. RF-019 remains open until administrator-controlled prerequisites are verified.

**Integrated corrective verification.** The exact candidate was integrated by [merge a6a0491](https://github.com/hermesbaby/sphinx-tracey/commit/a6a04916d07c91e61141b7af96d991daa4b2f6d1). All post-integration CI passed, including [implementation](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52554767153) (1,058 Linux and 1,045 Windows passes; one and 14 documented omissions with complementary witnesses, plus all 260 newer-stack cases), [documentation](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52554767200), both linters, candidate and integrated actual PDF checks and all four external Handbook links. RF-020 remains a monitored residual dependency risk within the documented trusted-source boundary; the original advisory is not fixed in the old lock. RF-021 is closed. RF-019 is the remaining G-4 blocker; the software preflight deliberately fails while the external authority controls are absent. See the continuation ledger for raw reports, exact artifact IDs and the administrator procedure.

## Footnote syntax coexistence review — 2026-12-30

The product owner asked whether caret definitions can collide with MyST footnotes. Reviewed baseline: [19723d4](https://github.com/hermesbaby/sphinx-tracey/commit/19723d4f5de873651dfe58eb4cc2ccc1e34b6bb1). Native footnote references and definitions whose labels have the form of an identifier were processed correctly, but no executable fixture demonstrated it. The review also found RF-022.

### ^RF-022 — Definition directly after a footnote reference was lost silently

- Severity: Medium (silent loss of an authored definition).
- Is in ST_done. Candidate and post-integration CI passed.
- Work package: Maintenance after WP-18.
- Affected requirements and scenario: REQ-002, REQ-013, REQ-021, REQ-023; TST-07.

**Finding.** `Text[^1]^REQ-001`, without a space before the caret, neither defined an item nor produced a diagnostic. For a pending `^REQ-000`, the allocator changed other files or items and reported success, although this request was ignored.

**Corrective action and verification.** The parser adapter recognizes a definition candidate directly after a native footnote reference, and the collector rejects it as `misplaced_anchor` with a corrective hint. This also blocks allocation before any write. An exponent such as `[^1]^2` and an escaped caret remain plain text. The new controls failed before the correction and pass afterwards. They cover paragraphs, emphasis, table rows, translations and allocation. Further regression fixtures cover equal footnote labels and identifiers, undefined footnotes, separate HTML destinations and unchanged native rendering.

**Closure evidence.** The [reconciled candidate](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52797606983) `83b0902` and the [integrated revision](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52800416353) [caa6266](https://github.com/hermesbaby/sphinx-tracey/commit/caa62661760f90dd3fca22f2396030789b60689a) passed the complete implementation workflow. The integrated run reports 1,080 passed and one skipped test on Linux, 1,067 passed and 14 skipped tests on Windows, and all 260 newer-stack cases. The complementary execution job passed.
