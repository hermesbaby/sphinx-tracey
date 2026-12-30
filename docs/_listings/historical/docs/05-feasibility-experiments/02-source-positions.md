# !TR-EXP-002! Exact source positions

**Status:** executed on a limited fixture using the superseded syntax; current syntax not re-verified.

## Objective and hypothesis

Can exact physical source offsets survive parsing, nesting and includes? Hypothesis: the desired behavior is achievable using isolated integration mechanisms; this is not yet demonstrated.

## Setup and procedure

Use LF/CRLF, UTF-8, nested lists, tables, soft/hard breaks and included fragments; compare ranges against original bytes and document instances.

Record exact versions, OS, input files, commands and output artifacts. Include negative controls.

## Success criteria

Exact ranges and minimal token edits; preserve physical boundaries and provenance.

## Actual results and decisions

The shadow copy maps numbered placeholders back to original UTF-8 bytes. Four LF/CRLF and multibyte combinations preserved the nested list edit and matched expected byte starts across breaks and a table. The MyST include-read event identified three occurrences of the same fragment across two documents. All three mapped the reference to bytes [3, 11) in the original CRLF file. The sidecar records document, relative path and occurrence order for whole fragments. Sliced includes and propagation onto individual rendered nodes remain open. Shadow substitution can affect Markdown parsing and is unsuitable for production writes without equivalence checks.

See [ADR 006](../03-software-architecture/09-architecture-decisions/06-physical-lines.md). Reproduction instructions and recorded output are in `experiments/README.md` and `experiments/results.txt` at the repository root.
