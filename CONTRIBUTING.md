# Contributing to sphinx-tracey

See the [contributor's guide](docs/07-contributor-guide.md) for the setup, tests, conventions and the release procedure.

In short:

```sh
uv sync
uv run pytest
uv run ruff check .
uv run sphinx-build -W docs docs/_build/html
```
