# !TR-EXP-005! Incremental and parallel builds

**Status:** executed on a limited fixture using the superseded syntax; current syntax not re-verified.

## Objective and hypothesis

Does global model and rendered output converge after changes? Hypothesis: the desired behavior is achievable using isolated integration mechanisms; this is not yet demonstrated.

## Setup and procedure

Build clean; insert, delete, rename, move definitions; change vocabulary/config and includes; compare incremental and clean results, serial and parallel, affected views and hyperlinks.

Record exact versions, OS, input files, commands and output artifacts. Include negative controls.

## Success criteria

Equivalent canonical models and affected output; no stale data; documented lifecycle hooks.

## Actual results and decisions

Serial and two-worker incremental builds matched independent clean builds for insertion, rename, deletion, include edit, vocabulary change and cross-document move. Comparisons cover per-document IDs and HTML body markup including the generated list and links. Purge on env-purge-doc, merge on env-merge-info and refresh all pages on env-updated. This conservative approach leaves selective invalidation, stale removed pages, full relationship data and scaling unproven.

See [ADR 020](../03-software-architecture/09-architecture-decisions/20-incremental-equivalence.md). Reproduction instructions and recorded output are in `experiments/README.md` and `experiments/results.txt` at the repository root.
