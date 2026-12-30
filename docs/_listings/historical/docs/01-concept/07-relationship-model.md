# Relationship model

Containment is structural; references record authored mentions; typed edges record explicit engineering assertions. Never infer satisfaction or verification merely from containment or artifact types.

![Three independent relationship layers](_figures/relationship-model.svg)

```markdown
## !SPEC-001! Synchronization

Satisfies REQ-001 and REQ-002.
Depends on ADR-001.

REQ-001 is satisfied by SPEC-001.
```

Controlled full-line declarations and table cells support implicit or explicit subjects, active and passive vocabulary, neutral vocabulary with type-directed resolution, and multiple targets. Canonical edges are deduplicated; each authored occurrence retains provenance. Transitive paths are computed on demand.

![Canonical direction inferred or validated](_figures/relationship-direction.svg)

All three table styles, plus mixed tables and neutral headers, are supported simultaneously:

```markdown
| ID | Description | Traceability |
|---|---|---|
| !SPEC-001! | PTP synchronization | Satisfies REQ-001 |
| !SPEC-002! | Timestamp processing | Satisfies REQ-002 |

| ID | Description | Satisfies |
|---|---|---|
| !SPEC-001! | PTP synchronization | REQ-001 |
| !SPEC-002! | Timestamp processing | REQ-002 |

| ID | Description | Satisfies | Depends on | Verified by |
|---|---|---|---|---|
| !SPEC-001! | Synchronization | REQ-001, REQ-002 | ADR-001 | TC-001 and TC-002 |
| !SPEC-002! | Image capture | REQ-003 | ADR-002 | TC-003 |
```

![Cell predicates and inherited column predicates](_figures/table-relationships.svg)

These examples are independent alternatives, not definitions to copy together into one project. See [relationship resolution](../02-system-requirements/06-relationship-resolution.md).
