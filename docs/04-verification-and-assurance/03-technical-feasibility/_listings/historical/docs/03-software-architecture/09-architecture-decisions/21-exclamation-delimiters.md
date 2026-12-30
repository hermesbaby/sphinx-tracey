# !TR-ADR-021! Strict exclamation delimiters and bare references

**Status:** accepted conceptual decision, December 20, 2026; parser compatibility not yet verified. Supersedes [ADR 001](01-minimal-identifier-syntax.md) and [ADR 002](02-hash-before-braces.md).

## Context and alternatives

The previous syntax required a hash and braces for definitions and a hash for every reference. Bare identifiers enable natural prose and reduce markup. A trailing colon alone conflicts with punctuation; a leading colon is asymmetric; paired colons conflict directly with MyST field lists and directive options. Equals signs, hashes and plus signs were considered as symmetric alternatives.

## Decision and rationale

Use only `!ID!` for definitions and bare `ID` for references. Both exclamation marks are mandatory with no whitespace or repetition; Shift+1 is the same on standard US and German keyboards. Number allocation uses the same delimiters, e.g. `!REQ!` or `!REQ-!`. Ordinary closing punctuation is not a definition.

A recognizable malformed definition produces a warning, with location and correction guidance, but yields no definition, reference, or allocation request. Strict grammar is not relaxed for author convenience. Literal identifiers can be protected using inline code. No legacy dialect, configurable delimiters or automatic syntax repair.

## Consequences

Configured complete patterns reserve matching bare text in eligible contexts. Unresolved bare references must be diagnosed and reserve numbered slots. Parser recognition must preserve token boundaries, escapes, native images and links, heading and table behavior, MyST extension syntax and protected contexts. Scope and relationship semantics are otherwise unchanged.

The prior feasibility probes use the superseded syntax. Retain their evidence unchanged; re-run syntax-sensitive assertions and extend the parser probe for bare references, malformed expressions and punctuation before confirming implementation feasibility.

## Related requirements

TR-FR-001, TR-FR-002, TR-FR-003, TR-FR-004, TR-FR-026, TR-FR-084, TR-FR-091, TR-FR-092, TR-NFR-003.

See the [normative grammar](../../02-system-requirements/04-syntax-grammar.md) and [syntax verification cases](../../06-test-specification/05-syntax-cases.md).
