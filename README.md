# sphinx-tracey

A Sphinx extension for engineering traceability in plain Markdown. Your documents are the only database.

```markdown
## Authentication ^REQ-001

The system shall authenticate the operator.

## Authentication test ^TC-001

Verifies REQ-001.
```

- **Define** an artifact with a caret and its identifier at the beginning or end of a heading, paragraph, list item, table row or any other structural element.
- **Refer** to it by writing its identifier. There are no roles, item directives or lists of types to configure.
- **State relationships** in a controlled phrase, such as `Verifies REQ-001 and REQ-002`, or in a table column.
- **Let it number:** write `^REQ-000` and run `sphinx-tracey allocate docs`.
- **Check:** duplicates, unresolved references, likely typing errors and missing coverage become ordinary Sphinx warnings.
- **Generate** indexes, lists and matrices, and export the model as JSON.
- **Connect projects** through a Git repository, without a server.

```python
# conf.py
extensions = ["sphinx_tracey"]  # includes myst_parser
```

It supports Sphinx 8.1 to 9.x, MyST-Parser 4 and 5, and Python 3.11 or later, HTML, EPUB and LaTeX/PDF, incremental and parallel builds.

- [User guide](docs/01-user-guide.md)
- [Project documentation](docs/index.md)

## Development

```sh
uv sync
uv run pytest
uv run sphinx-build -W docs docs/_build/html
```

See the [contributor's guide](docs/07-contributor-guide.md).

Status: implemented, not yet released.

## License

[MIT](LICENSE)
