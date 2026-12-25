# !TR-ADR-005! Structural and lexical scoping

**Status:** accepted conceptual baseline; implementation unverified.

## Context and alternatives

Heuristic prose interpretation.

## Decision and rationale

Derive scopes from parsed structure and physical source positions.

## Consequences

Constrain the subsequent implementation and verification accordingly. Revisit technical mechanisms if feasibility evidence requires it, without silently changing product semantics.

## Related requirements

TR-FR-048, TR-FR-053.

## Experiment evidence

[Structural precedence](../../05-feasibility-experiments/06-scope-resolution.md) — Given annotated intervals, choose the nearest applicable specialized ancestor. The decision remains provisional beyond this fixture.
