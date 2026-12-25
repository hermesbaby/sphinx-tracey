# !TR-ADR-001! Minimal identifier syntax

**Status:** superseded by [ADR 021](21-exclamation-delimiters.md). Historical decision; not current product syntax.

## Context and alternatives

Native labels, formatting conventions, first occurrence.

## Decision and rationale

Originally selected explicit hash-and-brace definitions (`#{ID}`) and hash references (`#ID`) to express author intent.

## Consequences

Constrain the subsequent implementation and verification accordingly. Revisit technical mechanisms if feasibility evidence requires it, without silently changing product semantics.

## Related requirements

TR-FR-001, TR-FR-002.

## Experiment evidence

[Token integration](../../05-feasibility-experiments/01-parser-integration.md) — The markdown-it inline rule and custom MyST renderer found five definitions across a heading, line, row, admonition and include. This evidence applies to the superseded syntax, not the current lexical grammar.
