# !TR-ADR-009! Read-only ordinary builds

**Status:** accepted conceptual baseline; implementation unverified.

## Context and alternatives

Always edit during build.

## Decision and rationale

Separate explicit authoring mutations from normal CI/preview.

## Consequences

Constrain the subsequent implementation and verification accordingly. Revisit technical mechanisms if feasibility evidence requires it, without silently changing product semantics.

## Related requirements

TR-FR-045, TR-NFR-002.
