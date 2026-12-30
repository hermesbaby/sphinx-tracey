# Risks and technical debt

| Risk | Assessment | Mitigation |
|---|---|---|
| !TR-RISK-001! MyST parser extensibility | High | TR-EXP-001 |
| !TR-RISK-002! Exact source positions | High | TR-EXP-002 |
| !TR-RISK-003! Native PDF/HTML destinations | Medium | TR-EXP-003 |
| !TR-RISK-004! Editor races and watcher loops | Medium | TR-EXP-004 |
| !TR-RISK-005! Incremental and parallel invalidation | High | TR-EXP-005 |
| !TR-RISK-006! Complex scope combinations | Medium | TR-EXP-006 |
| !TR-RISK-007! False typed relationships | Medium | Controlled grammar, type validation, negative test data |

Six historical probes ran with the superseded syntax; see the [experiment reports](../../05-feasibility-experiments/index.md). Bare-reference recognition in normal prose and strict delimiter handling add parser risks that require re-verification. Do not claim mitigations verified for the current notation.
