# !TR-ADR-012! Shared allocator and core

**Status:** accepted conceptual baseline; implementation unverified.

## Context and alternatives

Duplicate CLI and extension logic.

## Decision and rationale

One syntax/registry/allocator contract; isolate adapters.

## Consequences

Constrain the subsequent implementation and verification accordingly. Revisit technical mechanisms if feasibility evidence requires it, without silently changing product semantics.

## Related requirements

TR-FR-038.
