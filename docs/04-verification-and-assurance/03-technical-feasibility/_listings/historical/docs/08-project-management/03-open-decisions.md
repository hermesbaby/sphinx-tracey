# Open decisions and technical questions

The conceptual direction is established. The following must be resolved through technical feasibility/detailed design, not by inventing product behavior.

| ID | Question | Resolution |
|---|---|---|
| !TR-OD-001! | Supported Sphinx/MyST/Python versions and parser hook | EXP-001 |
| !TR-OD-002! | Exact source offsets, include provenance and structural precedence in complex nested table/list contexts | EXP-002/006 |
| !TR-OD-003! | Native labels/anchors, PDF destinations and heading-link suppression | EXP-003 |
| !TR-OD-004! | Effective corpus discovery/config loading, source edits and watcher/editor races | EXP-004 |
| !TR-OD-005! | Incremental invalidation and parallel merging | EXP-005 |
| !TR-OD-006! | JSON schema details, failed-build export policy and paths | SWDD |
| !TR-OD-007! | Exact directive option interfaces, table spans and large matrix layouts | SWDD |
| !TR-OD-008! | Language pack API, localization coverage, phrase collision validation | SWDD |
| !TR-OD-009! | Diagnostic mapping to Sphinx fatal/error/warning behavior | SWDD |
| !TR-OD-010! | Performance targets, reference machine, benchmark results | Verification |
| !TR-OD-011! | Package-name availability on PyPI | Before publication |
| !TR-OD-012! | Complete E2E test cases, reduction rationale, report framework | Test specification |

The experiment reports record initial evidence with the superseded notation. Re-verify strict exclamation delimiters and bare references under TR-OD-001, including malformed-expression warnings, punctuation, native syntax and all protected contexts. The new syntax is an accepted decision, not an open alternative. These decisions remain open beyond the tested fixtures. If experiments expose incompatible requirements, raise a decision with rationale rather than silently relaxing semantics. The approved conceptual decisions include manual retirement, optional trailing hyphen, forward attachment, no sentence parsing, all table variants and explicit engineering relations. Optional arbitrary-word conjunction and neutral direction behavior retain the conservative proposed defaults.
