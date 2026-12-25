# !TR-ADR-006! Physical lines instead of sentences

**Status:** accepted conceptual baseline; implementation unverified.

## Context and alternatives

Sentence recognition is language-dependent.

## Decision and rationale

No sentence detection; semantic source line breaks matter.

## Consequences

Constrain the subsequent implementation and verification accordingly. Revisit technical mechanisms if feasibility evidence requires it, without silently changing product semantics.

## Related requirements

TR-FR-049, TR-FR-050.

## Experiment evidence

[Physical offsets](../../05-feasibility-experiments/02-source-positions.md) — The shadow copy maps numbered placeholders back to original UTF-8 bytes. The decision remains provisional beyond this fixture.
