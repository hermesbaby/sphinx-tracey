# sphinx-tracey

![sphinx-tracey logo](docs/_static/branding/sphinx-tracey-logo.svg)

Pronounced *“Sphinx, trace why!”*

**Trace what. Understand why.**

[Online documentation](https://hermesbaby.github.io/sphinx-tracey/) · [Complete specification (PDF)](https://hermesbaby.github.io/sphinx-tracey/sphinx-tracey.pdf)

A Sphinx extension for docs-as-code engineering traceability, using minimal Markdown syntax, structural item scopes, explicit relationships, automatic numbering and a Git-backed shared inventory.

## Philosophy of sphinx-tracey

- Natural-language documentation
- Minimal configuration for ordinary usage
- Flexible, configurable semantics for advanced usage
- No mandatory engineering methodology
- Domain-independent implementation
- Machine-readable, analyzable traceability

Highly conceptually aligned with [Foam](https://foambubble.github.io/) and [Obsidian](https://obsidian.md/), sphinx-tracey shares their Markdown-first, interconnected-knowledge philosophy and identifier-based block references. It extends these ideas with structural engineering scopes, location-independent references and typed traceability. The same source repository can serve both workflows; full syntactic or graph interoperability is not implied. See [alignment and shared-repository authoring](docs/01-overview/05-ecosystem-and-interoperability.md).

**Status:** All approved first-release functionality is implemented. Independent corrective verification and production release acceptance remain separate gates. See the continuation ledger for remaining requirements and release gates.

Build trusted documentation projects only: Sphinx executes project configuration and extensions. See the [trust boundaries](docs/02-user-documentation/01-user-guide/01-getting-started.md#trust-boundaries) before processing unreviewed inputs.

See [engineering documentation](docs/index.md). See [contributing](CONTRIBUTING.md) for the development workflow. The project uses uv, pytest, Sphinx, MyST, RapidFuzz and GitHub Actions. Markdownlint and Ruff enforce shared source-quality rules; see the contributor guide for the locked local commands and optional VS Code integration. Release versions will be derived from immutable ChronVer Git tags.

[Visual identity and asset license](docs/_static/branding/README.md). The software is licensed under [MIT](LICENSE); the visual assets have a separate license.
