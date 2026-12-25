# !TR-ADR-020! Incremental and clean-build equivalence

**Status:** accepted conceptual baseline; implementation unverified.

## Context and alternatives

Only rebuild changed pages.

## Decision and rationale

Maintain per-document data and invalidate dependent outputs; prove equivalence.

## Consequences

Constrain the subsequent implementation and verification accordingly. Revisit technical mechanisms if feasibility evidence requires it, without silently changing product semantics.

## Related requirements

TR-NFR-004.

## Experiment evidence

[Incremental equivalence](../../05-feasibility-experiments/05-incremental-builds.md) — Serial and two-worker incremental builds matched independent clean builds for insertion, rename, deletion, include edit, vocabulary change and cross-document move. The decision remains provisional beyond this fixture.
