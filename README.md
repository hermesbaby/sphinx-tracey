# sphinx-tracey

A planned Sphinx extension for docs-as-code engineering traceability, using minimal Markdown syntax, structural artifact scopes, explicit relationships, automatic numbering and a Git-backed shared inventory.

**Status:** package and test infrastructure bootstrapped; production traceability processing has not been implemented. Historical feasibility findings are not verification of the current syntax.

See [engineering documentation](docs/index.md). See [contributing](CONTRIBUTING.md) for the development workflow. The project uses uv, pytest, Sphinx, MyST, RapidFuzz and GitHub Actions. Markdownlint and Ruff enforce shared source-quality rules; see the contributor guide for the locked local commands and optional VS Code integration. Release versions will be derived from immutable ChronVer Git tags.
