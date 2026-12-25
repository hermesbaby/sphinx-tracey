# !TR-ADR-002! Hash before braces

**Status:** superseded by [ADR 021](21-exclamation-delimiters.md). Historical decision; not current product syntax.

## Context and alternatives

The former candidate `{#ID}` conflicts with MyST attrs.

## Decision and rationale

Originally selected `#{ID}` to preserve native attributes.

## Consequences

Constrain the subsequent implementation and verification accordingly. Revisit technical mechanisms if feasibility evidence requires it, without silently changing product semantics.

## Related requirements

TR-FR-001, TR-NFR-003.
