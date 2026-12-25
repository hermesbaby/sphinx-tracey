# !TR-EXP-006! Scope resolution

**Status:** executed on a limited fixture using the superseded syntax; current syntax not re-verified.

## Objective and hypothesis

Can structural and physical scope be reconciled in complex nesting? Hypothesis: the desired behavior is achievable using isolated integration mechanisms; this is not yet demonstrated.

## Setup and procedure

Use all normative scope cases: middle-line, partial paragraph, marker-only forward attachment, heading equivalence, div, nested lists/tables/captions, repeated includes and invalid overlap.

Record exact versions, OS, input files, commands and output artifacts. Include negative controls.

## Success criteria

Correct forest, scope ranges, ownership and diagnostics; specify precedence for complex nesting.

## Actual results and decisions

Given annotated intervals, choose the nearest applicable specialized ancestor. An introducing item inside a row wins over the row. A later plain paragraph uses lexical bounds outside specialized contexts. Tests cover caption and container categories, heading equivalence, common ends, ownership before and after a marker, and rejection of equal, crossing and blocked scopes. A separate Markdown fixture derives ranges from block maps and UTF-8 bytes with CRLF endings. It verifies forward attachment across a comment, a mid-line marker, partial paragraph, nested list, row ownership, competing markers, same-line conflicts and a missing next block. Caption, div and nested table precedence still use synthetic annotations. Repeated include ownership across the full forest remains open.

See [ADR 005](../03-software-architecture/09-architecture-decisions/05-structural-scoping.md). Reproduction instructions and recorded output are in `experiments/README.md` and `experiments/results.txt` at the repository root.
