# Contributing to sphinx-tracey

Start with the [development methodology](docs/00-development-methodology.md),
which is the common workflow and Definition of Done for all human and AI
contributors, then read the specification binder in `docs/` and its continuation
checklist.
During initial implementation use small commits and feature branches for major
increments; fast-forward or merge to main only when required checks pass.
The maintenance phase will use pull requests instead.

Use Python 3.12 and uv, run `uv sync --locked` and `uv run --locked pytest`.
Update the lock explicitly when changing dependencies. Keep fixture experiments
isolated from authored documentation, and record exact platform/dependency
versions, commands and observed results. Build strict HTML and article-style PDF
with the documented TinyTeX workflow and Inkscape on PATH (for build-time SVG-to-PDF conversion). Keep editable Draw.io SVG figures as source; do not commit generated PDF variants. Never run experimental allocators against
the repository's authored sources.

Keep requirements, design, ADRs and tests consistent. Report partial evidence
without marking acceptance gates complete. Release tags and publication require
the separately documented release gates; do not publish development artifacts.
