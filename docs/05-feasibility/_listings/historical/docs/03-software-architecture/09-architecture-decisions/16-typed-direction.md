# !TR-ADR-016! Type-directed direction

**Status:** accepted conceptual baseline; implementation unverified.

## Context and alternatives

Always infer/reverse regardless of authored voice.

## Decision and rationale

Use type signatures for neutral vocabulary; reject explicit contradictions.

## Consequences

Constrain the subsequent implementation and verification accordingly. Revisit technical mechanisms if feasibility evidence requires it, without silently changing product semantics.

## Related requirements

TR-FR-069.
