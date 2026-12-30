# !TR-EXP-004! Live allocation

**Status:** executed on a limited fixture using the superseded syntax; current syntax not re-verified.

## Objective and hypothesis

Does sphinx-autobuild pre-build allocation converge safely? Hypothesis: the desired behavior is achievable using isolated integration mechanisms; this is not yet demonstrated.

## Setup and procedure

Start watcher with allocator; save several pending definitions; observe disk/editor reload/browser; exercise autosave, no-op, concurrent changes, read-only files, partial failures.

Record exact versions, OS, input files, commands and output artifacts. Include negative controls.

## Success criteria

Stable completed IDs, no unrelated edits, no endless loop, actionable conflict diagnostics.

## Actual results and decisions

Two saves allocated 009 through 011 after reference 008. Chromium reloaded and the pre-build count stopped increasing during the observation window. Vim autoread with explicit checktime loaded an external edit. A no-op preserved mtime. A changed snapshot stopped replacement and a read-only second file reported the first commit. Retain the external pre-build approach. Automated saves simulate autosave. A directory lock coordinates allocators and a new Markdown file detected before replacement aborts the plan. Unsaved buffers, project-wide corpus discovery and the final rename race remain open.

See [ADR 011](../03-software-architecture/09-architecture-decisions/11-pre-build-integration.md). Reproduction instructions and recorded output are in `experiments/README.md` and `experiments/results.txt` at the repository root.
