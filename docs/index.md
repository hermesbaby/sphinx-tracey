# sphinx-tracey

**DR;TL:** Define an engineering artifact by placing a caret and its identifier at the boundary of a structural element. Refer to it by writing its full identifier. Markdown is the source of truth. Tracey derives identity, scope, explicit relationships and navigable output without a proprietary database.

Status: implemented and verified, not yet released. The [continuation](06-continuation.md) lists the remaining steps to the first release.

## Documentation

- [User guide](01-user-guide.md): syntax, authoring patterns, settings, views, commands and diagnostics.
- [Software requirements](02-software-requirements.md): normative behavior, decision tables and acceptance conditions.
- [Software design](03-software-design.md): architecture, design decisions, risks, infrastructure and release procedure.
- [Software test specification](04-software-test-specification.md): verification scenarios, their automation and the coverage of the requirements.
- [Technical feasibility](05-feasibility/index.md): hypotheses, experiments and evidence.
- [Continuation](06-continuation.md): resolved questions, known limitations and remaining steps.
- [Contributor's guide](07-contributor-guide.md): development environment, conventions, workflow and releases.

## Document conventions

This documentation uses its own subject: it is built with sphinx-tracey and [sphinx-filetree](https://github.com/basejumpa/sphinx-filetree). Definitions use the caret convention in the first column of tables or at the boundary of a heading. References use full identifiers.

| Prefix | Meaning |
|---|---|
| REQ | Requirement |
| DD | Design decision |
| ADR | Architecture decision record with its rationale |
| RSK | Risk |
| TST | Verification scenario |
| EXP | Feasibility experiment |
| OD | Open decision and its resolution |

Each identifier is defined once. Containment does not imply a relationship. Code examples are literal and do not define artifacts of this project.
