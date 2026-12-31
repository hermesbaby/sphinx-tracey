# sphinx-tracey

![sphinx-tracey logo](https://raw.githubusercontent.com/hermesbaby/sphinx-tracey/main/docs/_static/branding/sphinx-tracey-logo.svg)

> “Sphinx, trace why!”

**Trace what. Understand why.**

sphinx-tracey is called **Tracey** for short, pronounced like the first name.

[Online documentation](https://hermesbaby.github.io/sphinx-tracey/) · [Complete specification (PDF)](https://hermesbaby.github.io/sphinx-tracey/sphinx-tracey.pdf)

A Sphinx extension for docs-as-code engineering traceability, using minimal Markdown syntax, structural item scopes, explicit relationships, automatic numbering and a Git-backed shared inventory.

## Philosophy of sphinx-tracey

- Natural-language documentation
- Minimal configuration for ordinary usage
- Flexible, configurable semantics for advanced usage
- No mandatory engineering methodology
- Domain-independent implementation
- Machine-readable, analyzable traceability

Highly conceptually aligned with [Foam](https://foambubble.github.io/) and [Obsidian](https://obsidian.md/), sphinx-tracey shares their Markdown-first, interconnected-knowledge philosophy and identifier-based block references. It extends these ideas with structural engineering scopes, location-independent references and typed traceability. The same source repository can serve both workflows; full syntactic or graph interoperability is not implied. See [alignment and shared-repository authoring](https://hermesbaby.github.io/sphinx-tracey/01-overview/05-ecosystem-and-interoperability.html).

A [VS Code extension](https://github.com/hermesbaby/sphinx-tracey/tree/main/editors/vscode) follows identifiers in the sources while you write, without Sphinx or Python.

Releases are available on [PyPI](https://pypi.org/project/sphinx-tracey/); install with `python -m pip install sphinx-tracey`, `uv add sphinx-tracey` or `poetry add sphinx-tracey`. See the [open issues](https://github.com/hermesbaby/sphinx-tracey/issues) for planned work.

Build trusted documentation projects only: Sphinx executes project configuration and extensions. See the [trust boundaries](https://hermesbaby.github.io/sphinx-tracey/02-user-documentation/01-user-guide/01-getting-started.html#trust-boundaries) before processing unreviewed inputs.

See [engineering documentation](https://hermesbaby.github.io/sphinx-tracey/). See [contributing](https://github.com/hermesbaby/sphinx-tracey/blob/main/CONTRIBUTING.md) for the development workflow. The project uses uv, pytest, Sphinx, MyST, RapidFuzz and GitHub Actions. Markdownlint and Ruff enforce shared source-quality rules; see the contributor guide for the locked local commands and optional VS Code integration. Release versions are derived from immutable ChronVer Git tags.

[Visual identity and asset license](https://github.com/hermesbaby/sphinx-tracey/blob/main/docs/_static/branding/README.md). The software is licensed under [MIT](https://github.com/hermesbaby/sphinx-tracey/blob/main/LICENSE); the visual assets have a separate license.
