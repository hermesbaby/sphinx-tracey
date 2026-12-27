# Review findings

This register retains independent engineering review findings, their dispositions, corrective actions and verification evidence. The [development methodology](00-development-methodology.md) defines the workflow. The [continuation ledger](06-continuation.md) tracks work-package and release-gate status; this register is the detailed source of truth for individual findings.

Each finding has a permanent identifier in the RF family. Allocate a new identifier for a new finding; never reuse an identifier or delete a closed finding. Historical review-local identifiers in earlier evidence remain unchanged and do not belong to this register.

## Finding index

The generated index links to all registered findings, including closed ones. Severity and status are maintained in the individual finding records.

~~~{trace-index}
:family: RF
:columns: id, title
:sort: id
~~~

## Independent WP-09 review — 2026-12-27

Reviewed baseline: [528d21f](https://github.com/hermesbaby/sphinx-tracey/commit/528d21f028a5c7d1f33998e41a51e7ba7fc623d9), including the merged source-provenance implementation. Review scope: requirements, design, TIF contract, implementation, executable tests, documentation and CI evidence.

All 31 existing provenance tests passed. The additional scope, adapter and incremental regression set passed 121 tests, including a successful rerun of one PDF fixture with the pinned TinyTeX toolchain after it failed with the incomplete system TeX installation. The strict dogfood model build and independent verifier passed: 196 local artifacts with exact scopes and marker ranges, 878 occurrences with physical ranges and 1,638 physical range records verified. All four CI workflows on the reviewed baseline passed. The additional independent probes below nevertheless exposed defects. These results do not constitute full release acceptance.

Review disposition: WP-09 is implemented but not fully accepted. The two high-severity findings block its acceptance and the use of its provenance as authoritative TIF input. The remaining findings require correction or an explicit approved disposition before the applicable acceptance gate.

### ^RF-001 — Structural scope across file boundaries

- Severity: High (blocking).
- Status: Open.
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

**Closure evidence.** Pending.

### ^RF-002 — Generated content without inline nodes loses provenance

- Severity: High (blocking).
- Status: Open.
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

**Closure evidence.** Pending.

### ^RF-003 — Occurrence ranges near protected inline content

- Severity: Medium.
- Status: Open.
- Work package: WP-09.
- Affected requirement and scenario: REQ-055; TST-43.

**Finding.** When this sentence is authored on one line, the eligible plain-text reference resolves, but its physical range is null:

~~~~markdown
^REQ-001 Requirement.

^TC-001 Uses [REQ-001](https://example.com/REQ-001) and REQ-001.
~~~~

A similar case with the identifier in an HTML attribute also loses the eligible plain-text occurrence's range. The [reviewed collector](https://github.com/hermesbaby/sphinx-tracey/blob/528d21f028a5c7d1f33998e41a51e7ba7fc623d9/src/sphinx_tracey/collector.py#L1020-L1061) compares native occurrences with a separate lexical candidate count. Withholding an uncertain range is safer than guessing, but this ordinary authoring case should retain its witnessed position.

**Corrective action and closure criteria.** Align physical candidate positions with native inline decisions. Verify exact byte offsets of eligible occurrences beside explicit links, URLs, HTML attributes, escaped text, code spans and repeated identifiers. Preserve exclusion semantics and mark genuinely ambiguous mappings unavailable.

**Closure evidence.** Pending.

### ^RF-004 — CSV encoding and BOM limitations

- Severity: Medium.
- Status: Open.
- Work package: WP-09.
- Affected requirement and scenarios: REQ-055; TST-43, TST-44.

**Finding.** Strict builds reject an external UTF-8 CSV with a BOM (unsupported physical normalization) and a native CSV with a declared ISO-8859-1 encoding (unsupported CSV encoding). The reviewed [CSV adapter](https://github.com/hermesbaby/sphinx-tracey/blob/528d21f028a5c7d1f33998e41a51e7ba7fc623d9/src/sphinx_tracey/adapters.py#L613-L617) restricts encoding explicitly. The [TIF contract](11-tracey-interchange-format.md) defines BOM treatment and reversible actual encoding. This limitation partly predates WP-09.

**Corrective action and closure criteria.** Reconcile supported CSV encodings with the approved source policy. Verify byte-accurate marker, occurrence and row ranges with a BOM and supported reversible encodings, including multiline quoted fields. Unsupported or nonreversible inputs must not claim exact provenance. Any restriction of approved behavior requires product-owner agreement, not merely a test adjustment.

**Closure evidence.** Pending.

### ^RF-005 — Verification of completeness and ownership

- Severity: Medium.
- Status: Open.
- Work package: WP-09.
- Affected requirements and scenarios: REQ-055, REQ-056; TST-43, TST-44.

**Finding.** The byte-witness tests establish the validity of many reported ranges but do not always establish completeness or structural membership. The [ambiguous native rST test](https://github.com/hermesbaby/sphinx-tracey/blob/528d21f028a5c7d1f33998e41a51e7ba7fc623d9/tests/integration/test_exact_provenance.py#L392-L409) passes if both ranges are absent; the [included paragraph test](https://github.com/hermesbaby/sphinx-tracey/blob/528d21f028a5c7d1f33998e41a51e7ba7fc623d9/tests/integration/test_exact_provenance.py#L159-L175) allows a non-exact scope. These are useful fail-closed controls, not sufficient positive evidence. The dogfood checker establishes coordinate/digest validity for reported ranges, not exhaustive semantic membership.

**Corrective action and closure criteria.** Retain negative controls and add complementary positive tests with independently enumerated expected markers, occurrences, byte slices, fragment order, scope membership and ownership. Cover repeated native cell text, all supported structural variants, unavailable source cases (including an actual escaping symlink), generated-only output and include-induced boundary changes. A missing required witness, unintended extra fragment, falsely exact scope or incorrect owner must fail the relevant test.

**Closure evidence.** Pending.

### ^RF-006 — Inconsistent current implementation description

- Severity: Low.
- Status: Open.
- Work package: WP-09.
- Affected design and documentation: ADR-015, ADR-016; [software design](03-software-design.md), [continuation](06-continuation.md) and [user guide](01-user-guide.md).

**Finding.** The [reviewed design description](https://github.com/hermesbaby/sphinx-tracey/blob/528d21f028a5c7d1f33998e41a51e7ba7fc623d9/docs/03-software-design.md#L45) still describes the current export as lacking physical scope ranges and characterizes exact ranges as future functionality. The legacy diagnostic export already exposes these facts, subject to the open implementation findings.

**Corrective action and closure criteria.** Align the design, user guide and continuation ledger with demonstrated runtime behavior and limitations. Distinguish legacy diagnostic fields, WP-09 source collection, planned TIF serialization and final release acceptance. Verify strict documentation builds and preserve the normative contract.

**Closure evidence.** Pending.
