# !TR-EXP-001! MyST parser integration

**Status:** executed on a limited fixture using the superseded syntax; current syntax not re-verified.

## Objective and hypothesis

Can custom syntax be recognized while preserving native syntax, escapes and protected contexts? Hypothesis: the desired behavior is achievable using isolated integration mechanisms; this is not yet demonstrated.

## Setup and procedure

Try token-level integration vs source-aware preprocessing plus doctree transforms. Parse headings, directive Markdown bodies, table cells, code, math, escapes and native attributes/links. Inspect tokens and tree. The original run tested escaped hashes; the follow-up must test exclamation delimiters and bare identifier recognition.

Record exact versions, OS, input files, commands and output artifacts. Include negative controls.

## Success criteria

No false recognition; correct native nodes; document supported versions and extension hook.

## Actual results and decisions

The markdown-it inline rule and custom MyST renderer found five definitions across a heading, line, row, admonition and include. The negative sample yielded one eligible token from four raw matches. Native links and attributes survived. An escaped hash becomes ordinary text in the tree, so text-only matching loses intent. Keep token recognition isolated. The parser override skips front matter configuration and the shadow preprocessing probe covers plain Markdown only. A complete preprocessing plus transform alternative remains unverified.

See [ADR 001](../03-software-architecture/09-architecture-decisions/01-minimal-identifier-syntax.md). Reproduction instructions and recorded output are in `experiments/README.md` and `experiments/results.txt` at the repository root.

## Follow-up for the current syntax (not executed)

Exercise the [strict lexical decision table](../02-system-requirements/04-syntax-grammar.md) and [syntax cases](../06-test-specification/05-syntax-cases.md). A parser rule triggered only by punctuation may miss bare identifiers consumed by Markdown's text rule; prove it detects identifiers at every eligible token boundary without redefining native text, images, alerts, escaped punctuation, links or protected contexts. Enable documented optional MyST extensions including field lists, attributes, definition lists, colon fences and substitutions; inspect both tokens and rendered outputs. Verify malformed spans are consumed without semantic recovery and report exact source offsets. Repeat syntax-sensitive source position, anchor, scope, allocation, incremental and parallel assertions using the new notation. See [ADR 021](../03-software-architecture/09-architecture-decisions/21-exclamation-delimiters.md).
