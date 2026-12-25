# !TR-ADR-011! sphinx-autobuild pre-build integration

**Status:** accepted conceptual baseline; implementation unverified.

## Context and alternatives

Sphinx event alone or IDE-specific tooling.

## Decision and rationale

Prefer CLI pre-build command; optional opt-in Sphinx hook; validate live workflow.

## Consequences

Constrain the subsequent implementation and verification accordingly. Revisit technical mechanisms if feasibility evidence requires it, without silently changing product semantics.

## Related requirements

TR-FR-039, TR-FR-040.

## Experiment evidence

[Watcher convergence](../../05-feasibility-experiments/04-live-allocation.md) — Two saves allocated 009 through 011 after reference 008. The decision remains provisional beyond this fixture.
