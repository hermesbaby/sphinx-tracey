# !TR-EXP-003! Native cross-references

**Status:** executed on a limited fixture using the superseded syntax; current syntax not re-verified.

## Objective and hypothesis

Can visible inline and structural IDs interoperate with Sphinx labels and PDF anchors? Hypothesis: the desired behavior is achievable using isolated integration mechanisms; this is not yet demonstrated.

## Setup and procedure

Build two documents with forward/native references, headings, row/line anchors, colliding labels, numbered figures; inspect HTML targets, inventory and PDF links.

Record exact versions, OS, input files, commands and output artifacts. Include negative controls.

## Success criteria

Correct destinations and display in both builders; no nested TOC/bookmark links; documented limitations.

## Actual results and decisions

A pre-domain transform registered explicit names. HTML anchors, inventory entries, a native reference, a numbered figure and the collision control passed. Inline and row IDs alone failed to emit LaTeX labels. Explicit targets at the marker produced three distinct PDF destinations on page 7, with the native link returning to the heading. The outline shows one heading entry. Keep builder-specific anchor tests. Cross-document collisions and arbitrary nested heading links remain open.

See [ADR 003](../03-software-architecture/09-architecture-decisions/03-native-cross-references.md). Reproduction instructions and recorded output are in `experiments/README.md` and `experiments/results.txt` at the repository root.
