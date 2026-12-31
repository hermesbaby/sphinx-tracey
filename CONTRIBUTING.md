# Contributing to sphinx-tracey

Start with the [development methodology](https://github.com/hermesbaby/engineering-handbook/blob/2bdfe525d0de7e096bd5459f3bec23cef6c7333d/docs/02-methodology.md),
including Initial Assessment, Definition of Ready, the common workflow and Definition of Done for human and AI contributors.
Read the [open issues](https://github.com/hermesbaby/sphinx-tracey/issues) and the [specification binder](docs/index.md).
The [Tracey engineering tailoring](docs/05-development-and-maintenance/01-engineering-tailoring.md) records supplementary obligations. The [standards framework](docs/05-development-and-maintenance/01-engineering-tailoring.md#standards-and-conformance), [quality objectives](docs/05-development-and-maintenance/01-engineering-tailoring.md#quality-management) and [tool assurance](docs/05-development-and-maintenance/01-engineering-tailoring.md#tool-assurance) complement the methodology.
AI contributors shall also follow [AGENTS.md](AGENTS.md).

## Development workflow

The project is in the maintenance phase. Use small coherent commits on a branch and open a pull request.
Integrate with a merge commit only after review and when the applicable checks pass.
Do not delete branches without authorization; verify commit reachability from main before any authorized cleanup.
Keep requirements, design, ADRs, test scenarios, user-facing documentation and tests consistent.
Ask the product owner before changing approved observable behavior or scope.
Record progress in issues and reproducible evidence in the pull request, not in the binder; see [progress and records](docs/05-development-and-maintenance/01-engineering-tailoring.md#progress-and-records). Never claim an unverified gate has passed.
Link changes to their requirement, test scenario and issue or decision when applicable; record why a change is needed.

## Setup and checks

Use Python 3.14 and uv, plus Node.js 24 and npm for the Markdown development tool.
The committed `uv.lock` and `package-lock.json` define the tool versions.
The lock contains two stacks: Python 3.13 and newer use Sphinx 9.2 with the corrected Docutils, Python 3.12 uses the last Sphinx series that supports it. To check a compatibility problem, run the tests with the affected version, for example after `uv sync --locked --python 3.12`.
Update locks explicitly when changing dependencies.

```bash
uv sync --locked --python 3.14
npm ci
```

Run the applicable non-mutating checks before integration. The traceability completeness assertions in tests/unit/test_traceability.py require every release-allocated requirement and scenario to be traced. The exact-gap regression records any not-yet-traced items until their implementation and test traces exist. The ordinary CI and release gate run the full suite with `--runxfail` to prevent masked failures. The installed-distribution matrix exercises each candidate wheel and source distribution without a release tag, across the documented runtime versions. Do not remove or suppress other failing checks.

```bash
npm run lint:markdown
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked pytest --runxfail -n auto --dist worksteal
uv build
python tools/check_installed_distributions.py dist
```

Build strict HTML and article-style PDF using PlantUML and Graphviz on PATH for UML rendering, plus the pinned TinyTeX distribution and Inkscape
on PATH for build-time SVG-to-PDF conversion. See the documentation workflow for setup.

The binder uses icons from a pinned Lucide distribution. Provide it once and again after a change of the pin; the builds do not download it.

```bash
uv run --locked python docs/_extensions/sphinx_icons/provider.py
```

```bash
uv run --locked sphinx-build -M html docs docs/_build -W --keep-going
uv run --locked sphinx-build -M latexpdf docs docs/_build -W --keep-going
```

The documentation CI uses the locked environment and both Tracey and Filetree. Since Filetree is not yet available from the package registry, install the exact revision in requirements-dogfood.txt after `uv sync --locked` with `uv pip install --no-deps -r requirements-dogfood.txt`. Run the full tests using `uv run --no-sync pytest` and documentation builds with `TRACEY_DOCS_DOGFOOD=1` (set the equivalent environment variable in PowerShell). An intermediate local native toctree fallback is not full dogfood acceptance.
The local icon extension has its own [specification](docs/_extensions/sphinx_icons/docs/index.md) and tests, which are not part of the Tracey test suite. Run them after a change of the extension: `uv run --locked pytest docs/_extensions/sphinx_icons -n auto`.

For every new or materially changed Tracey directive, add a meaningful, live invocation to the project documentation in the same increment. Verify the actual rendered result in HTML and PDF, including specified omission for builder-specific directives, and keep independent fixtures. A fenced example is not dogfooding. See the [directive dogfooding gate](docs/05-development-and-maintenance/01-engineering-tailoring.md#directive-dogfooding).

CI checks are non-mutating and must pass for the affected change. They run for pull requests and for main, not for other branch pushes; open a draft pull request to run them early. A nightly run on main covers the remaining Python versions and platforms. The [selection of CI checks](docs/03-specification/03-software-design/05-infrastructure-and-release.md#selection-of-ci-checks) describes what each kind of change runs. The reusable Documentation workflow verifies both rendered formats and assembles a preview site artifact. The Documentation Pages workflow invokes it for relevant main-branch pushes and manual main runs, then publishes the verified site; it does not authorize software releases.

The HTML publication uses the HermesBaby Material presentation (the pinned theme, table stylesheet, navigation and PDF header template). The files in `docs/_theme/` are derived from the exact upstream revision recorded in their attribution comments. This is documentation-only infrastructure; the existing PDF format, Tracey runtime and inventory policy are unchanged. The documentation workflow checks the actual rendered navigation and relative PDF links. The website uses the exact [HermesBaby visual identity palette](https://github.com/hermesbaby/.github/blob/7970ed08663f67b9431c232e7ff73340747ffdcb/branding/README.md); the project artwork is not recolored. The HTML landing page carries the organization affiliation and links to the HermesBaby ecosystem. Specify column alignment in Markdown tables: left for prose and identifiers, center for compact categorical values, right for comparable quantities. Preserve literal examples and historical fixtures.

## Markdown source conventions

Write sane, readable Markdown, not merely correctly rendered output.
Use consistent heading hierarchy, list markers and indentation, blank lines around
structural blocks, language identifiers on fenced code, and a final newline.
Avoid needless trailing whitespace; preserve intentional Markdown hard breaks.
Use MyST-supported syntax and keep inline/fenced code and literal fixture text intact.
Do not introduce a hard line-length limit for long prose, links, or table cells.

For pipe tables, align **all column-separator pipes vertically**, including the delimiter row.
Use sensible padding, normally a single space before the first character in a cell,
and preserve column alignment markers and escaped pipes.
Use definition lists for item-ID/definition-only collections as specified in the binder.

```markdown
| ID      | Description    | Priority |
| ------- | -------------- | -------- |
| REQ-001 | Authentication | High     |
| REQ-002 | Encryption     | Medium   |
```

The root `.markdownlint-cli2.yaml` is the authoritative Markdown lint configuration.
To apply available corrections locally, run `npm run lint:markdown -- --fix`;
review the diff, especially MyST constructs, literal examples and table contents.
The aligned-table rule detects but does not automatically repair misalignment;
realign the table without changing its content.

## Python source conventions

Use the shared Ruff configuration in the root `pyproject.toml` for linting,
import sorting and formatting. Use clear names, coherent modules and focused tests.
Keep production code and test code readable. Apply safe corrections and formatting locally:

```bash
uv run --locked ruff check --fix .
uv run --locked ruff format .
```

Review all changes and rerun the checks. Do not enable unsafe automatic fixes by default.

## Exclusion policy

Fix violations rather than suppress them by default.
Use the narrowest justified exclusion and document the reason alongside it or in the central configuration.
Disable individual rules rather than all rules. Never add maintained files to `.gitignore`
merely to bypass checks. Use inline Markdown comments such as
`<!-- markdownlint-disable-next-line MD060 -->` or Ruff rule-specific `# noqa: F401`
only when justified. Reserve formatter suppression (`# fmt: off`, `# fmt: on`) for intentional cases.
Respect `.gitignore` for generated and local files.

Preserve former-repository historical evidence and the recorded EXP-09–11 and WP-1
prototype source snapshots, including their logs and exact fixture syntax; the original
experiment code corresponds to the recorded evidence and is not maintained production code.
The central configurations exclude these paths as appropriate.
Natively parsed WP-2 sample Markdown files are fixed experiment inputs and are excluded
from Markdown formatting checks; the actively tested WP-2 Python probes remain linted.
If additional intentionally malformed fixtures are needed, scope each exclusion narrowly.

## VS Code

The committed `.vscode/extensions.json` recommends markdownlint, Ruff and Markdown Table
Prettifier. The workspace settings enable available formatting and safe fixes on explicit saves.
Use the dedicated table prettifier command for aligned tables and inspect the resulting diff.
Other editors and AI agents remain subject to the same repository rules and CI gates.
Use the CLI versions for authoritative checks; editor extension versions may differ.

## VS Code extension of Tracey

The sources of the extension are in `editors/vscode/`, with their own npm lock. Run its checks there:

```bash
npm ci
npm run check
npm test
npm run test:editor
npm run package
```

`npm run test:editor` downloads VS Code and needs a display; on Linux without one, use `xvfb-run -a`.
The grammar of the extension is a port (ADR-027). After a change of the identifier or declaration grammar,
the vocabulary or the source adapters, `tests/integration/test_vscode_extension.py` fails. Update its expectations
with `TRACEY_UPDATE_VSCODE=1`, review the difference and adapt the extension until `npm test` passes.

The extension has its own releases with the same ChronVer convention as the package. The sources always contain the
version `0.0.0`; the tag `vscode-vYYYY.MM.DD.i` determines the actual one, for example `2027.105.2` for
`vscode-v2027.01.05.2`. Write commit subjects that users understand, because the release notes list them.
`python tools/chronver.py --prefix vscode- next` prints the next tag. An authorized person creates it on main and
approves the deployment. Run the public preflight before with
`python tools/check_release_controls.py hermesbaby/sphinx-tracey --environment vscode-marketplace --tags "vscode-v*"`.
See the [release of the VS Code extension](docs/03-specification/03-software-design/05-infrastructure-and-release.md#release-of-the-vs-code-extension).

## Feasibility, source safety and release

Keep fixture experiments isolated from authored documentation, and record exact platform/dependency
versions, commands and observed results. Never run experimental allocators against repository documentation.
Keep editable Draw.io SVG figures as source; do not commit generated PDF variants.
Preserve graphical resources as read-only reference sources and avoid invented source positions.
Validate source changes before writing; never modify graphical resources or generated inputs through allocation.
Use disposable repositories for inventory experiments; never force-push inventory history.
Do not commit credentials, private tokens, or credential-bearing logs.
Release tags follow the immutable ChronVer convention `vYYYY.MM.DD.i` (UTC date, globally increasing counter).
See [software design section 7](docs/03-specification/03-software-design/05-infrastructure-and-release.md#7-infrastructure-versioning-and-publication).
Release tags and publication require the separately documented release gates;
do not publish development artifacts. Ordinary CI verifies the synthetic tagged-build dry run without a remote tag.
Before a release, verify the tag rulesets, the protected PyPI deployment environment and the trusted publisher
as specified in the design. Run `python tools/check_release_controls.py hermesbaby/sphinx-tracey` for the public preflight, or start the read-only Release Controls workflow manually.
An administrator must also verify private authority and publisher binding. A failed preflight or missing authorization blocks release.
