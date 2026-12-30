# Test techniques and reduction

Maintain this file (split if necessary) throughout development. Link concrete test data and selection rationale. The theoretical product of syntax × context × position × nesting × configuration × builder × lifecycle × failure mode is too large.

| Technique | Purpose |
|---|---|
| Equivalence partitioning | Valid/invalid/ambiguous IDs, contexts and declarations |
| Boundary-value analysis | Empty, first, gaps, leading zero, width overflow, physical line boundaries |
| Decision tables | Scope precedence, header/cell compatibility, direction resolution |
| Pairwise combinatorial testing | Broad low-risk interaction coverage across independent dimensions |
| State-transition testing | Watcher and incremental add/delete/rename/move/config states |
| Property-based tests | Idempotence, uniqueness, deterministic ordering, laminar scope |
| Targeted higher-order combinations | Escaping + table/list + includes; native labels + headings + PDF; allocator + watcher + concurrent edit |

Record excluded combinations and justification; do not reduce mandatory negative cases or critical interactions merely to reach pairwise coverage. Maintain a mapping from each E2E case to input Markdown/config fixtures and expected model/diagnostic/source/output artifacts. Candidate tools: pytest, Hypothesis, mature pairwise generator, HTML report plugin. No framework selection is final.
