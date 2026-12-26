# Contributing to sphinx-tracey

**DR;TL:** Install uv, run `uv sync` and `uv run pytest`, work on a feature branch, and keep code, tests and specification consistent.

Audience: Developers and maintainers of the extension. For the use of the extension see the [user guide](docs/01-user-guide.md).

## 1. Set up the development environment

You need Git and [uv](https://docs.astral.sh/uv/). uv installs Python, if necessary, and all dependencies.

```sh
git clone https://github.com/basejumpa/sphinx-tracey
cd sphinx-tracey
uv sync
```

Clone the complete history, because the package version is derived from Git tags.

## 2. Find your way around

| Path | Contents |
| --- | --- |
| `src/sphinx_tracey/` | The extension. The [design](docs/03-software-design.md#5-public-interfaces-and-internal-organization) describes each module. |
| `tests/unit/` | Fast tests of single modules, versioning, packaging and traceability. |
| `tests/integration/` | Real Sphinx builds of small generated projects. |
| `tools/chronver.py` | Next release tag and release validation. |
| `tools/check_pdf.py` | Checks the links of a compiled PDF. |
| `tools/benchmark.py` | Measures a generated project. |
| `docs/` | Specification and guides, built with the extension itself. |

The [software design](docs/03-software-design.md) explains the reasons behind this structure.

## 3. Run the tests

```sh
uv run pytest               # everything, less than a minute
uv run pytest tests/unit    # a few seconds
uv run pytest -k inventory  # selected by name
uv run ruff check .         # static checks
```

The PDF test needs `latexmk` and `pdflatex`, and is skipped without them. On Debian and Ubuntu:

```sh
sudo apt-get install latexmk make texlive-latex-recommended texlive-latex-extra \
  texlive-fonts-recommended tex-gyre poppler-utils
```

To test another supported version, replace it in the environment and restore the locked one afterwards:

```sh
uv sync --python 3.11
uv pip install "sphinx==8.1.*" "myst-parser==4.*"
uv run --no-sync pytest
uv sync
```

The supported combinations are listed in the [test specification](docs/04-software-test-specification.md#supported-versions).

## 4. Build this documentation

```sh
uv run sphinx-build -W docs docs/_build/html

uv run sphinx-build -W -b latex docs docs/_build/latex
make -C docs/_build/latex
uv run python tools/check_pdf.py docs/_build/latex/sphinx-tracey.pdf
```

CI treats warnings as errors. sphinx-filetree adds a new file in `docs/` to the navigation automatically, and its name determines its position. The rules of the [user guide](docs/01-user-guide.md) apply here too: identifiers outside of code are definitions and references. A requirement without a scenario that verifies it is an error.

Images are stored as SVG for HTML and as PDF for LaTeX. Update both files.

## 5. Make a change

The project has two phases. The maintainer decides when the first one ends.

| Phase | Way to `main` |
| --- | --- |
| Initial development (now) | Feature branches are merged directly after successful checks, without pull requests |
| Maintenance, after the acceptance of the first production-grade version | Every change is a pull request with a review and successful CI. `main` is protected |

1. Create a branch `feature/<topic>` from `main`.
2. If the behavior changes, update the specification first: [requirements](docs/02-software-requirements.md), [design](docs/03-software-design.md) and [test specification](docs/04-software-test-specification.md). Update the user guide if authors notice the change.
3. Write a test that fails without the change.
4. Implement the change.
5. Run the complete tests and the static checks, and build the documentation.
6. Commit in small, self-contained steps and push the branch. CI runs for `feature/**` branches, pull requests and `main`.
7. When CI has passed, merge with a merge commit (`git merge --no-ff`), so that the steps of a branch stay recognizable. In the maintenance phase, merge the reviewed pull request instead. Contributors without write access always propose a pull request.

`main` must stay buildable at any time. Ask the maintainer before you change the observable behavior, a requirement or the scope.

### 5.1 Item identifiers

Requirements, design decisions, ADRs, risks and test cases have identifiers; see the [document conventions](docs/index.md#document-conventions). Refer to them in code and tests where they explain why something exists:

- A docstring or comment in `src/` names the requirement or decision that it realizes.
- The docstring of a test names its scenario and the verified requirements, e.g. `"""TST-11 (REQ-010): ..."""`.

`tests/unit/test_traceability.py` fails if a reference has no definition, if an item is defined twice, if a test case has no test, or if a requirement is not referred to in both `src/` and `tests/`.

### 5.2 Commit messages

Use the form `<type>: <summary in the imperative>`, with the types `feat`, `fix`, `test`, `docs`, `build` and `ci`. Explain the reason in the body and name the affected items.

### 5.3 Decisions and evidence

- **Open question:** Add an OD item to the [continuation](docs/06-continuation.md). When it is resolved, record the resolution there and the reason as a design decision or ADR in the [design](docs/03-software-design.md).
- **Experiment:** Write it as an automated test whenever possible. Record the hypothesis, versions, result and limitations in the [feasibility report](docs/05-feasibility/index.md). Keep failed attempts if they explain a decision.
- **Fixture:** Create sources, output and Git repositories in the temporary directory of a test, with the `site` and `project` fixtures. State the exact expected model and warnings, and check that nothing unexpected appears.
- **Status:** Tick an item of the [continuation](docs/06-continuation.md) only with a reference to its evidence.

### 5.4 Safety

- Never run the allocator of a development version on sources that are not committed.
- Never use the real inventory for tests. Create a disposable repository.
- Credentials belong into the Git credential helper, never into settings, URLs, tests or logs.

### 5.5 Rules that protect the design

- Only `allocation.py` writes to authored sources (REQ-012). The integration tests check this in every build.
- Similarity never influences identity, resolution or allocation (REQ-020).
- Keep code that depends on MyST internals in `parser.py` (ADR-006).
- Facts of a document must not depend on other documents. Everything else belongs in `registry.py`, which must not import Sphinx.
- An incremental build must produce the same model, warnings and pages as a clean one (REQ-037). For a new kind of change, add an edit to `EDITS` in `tests/integration/test_incremental.py`.
- Increment `data_version` in `domain.py` when the stored facts change, `ENV_VERSION` in `__init__.py` when attributes in document trees change, and `SCHEMA_VERSION` in `export.py` or `inventory.py` when a consumer has to adapt.
- Validate all data from the inventory before use, and never print credentials.

## 6. Update dependencies

`uv lock --upgrade` updates `uv.lock`; commit the file. To support a new Sphinx version, add it to the matrix in `.github/workflows/ci.yml` and in the [test specification](docs/04-software-test-specification.md#supported-versions). A new major version also needs a higher upper bound in `pyproject.toml`.

## 7. Release

Only maintainers release. The setup in the [continuation](docs/06-continuation.md#6-establish-and-execute-the-release-procedure) must be complete, and CI must have passed on `main`.

```sh
git checkout main
git pull --ff-only --tags
TAG=$(python tools/chronver.py next)
git tag "$TAG"
git push origin "$TAG"
```

The tag has the format `vYYYY.MM.DD.i`, with the UTC date and a counter that never restarts. The release workflow validates the tag, repeats all tests, builds and test-installs the distributions, and publishes them to PyPI.

- Never move, delete or reuse a release tag. A correction needs a new tag.
- If publishing fails for a temporary reason, rerun only the failed jobs. They use the same tested artifacts.

The [design](docs/03-software-design.md#7-infrastructure-versioning-and-publication) specifies the details.
