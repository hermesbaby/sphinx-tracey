# sphinx-tracey

A proposed Sphinx extension for docs-as-code engineering traceability, with minimal MyST Markdown syntax, stable identifiers, structural scopes, typed relationships and automatic number allocation.

**Status:** conceptual design consolidated; [six feasibility probes](experiments/README.md) executed with partial coverage. The current specification uses `!REQ-001!` for a definition and `REQ-001` for a reference; the prior probes exercised the superseded hash-based syntax and require re-verification. Production implementation has not started. The examples describe the intended API, not an available package.

- [Engineering documentation](docs/index.md)
- [Concept](docs/01-concept/index.md)
- [System requirements](docs/02-system-requirements/index.md)
- [Feasibility experiments](docs/05-feasibility-experiments/index.md)
- [Roadmap](docs/08-project-management/01-roadmap.md)

To build the initial documentation without Tracey itself, use Python and uv:

    uv run --with sphinx --with myst-parser sphinx-build -M html docs _build -W

For PDF, install a suitable LaTeX toolchain and SVG conversion support, then use the latexpdf builder. The documentation intentionally does not activate the unimplemented extension. The existing repository license applies.
