# Getting started and concepts

## Getting started

This tutorial takes an existing Python installation to a small, navigable documentation project. Tracey requires Python 3.12 or newer. Prefer Python 3.13 or newer, because only these versions can use the [corrected Docutils release](#trust-boundaries). The development baseline uses Python 3.14, Sphinx 9.2 and MyST 5.2. Install the released package in a dedicated virtual environment.

~~~bash
python -m venv .venv
# POSIX shells:
source .venv/bin/activate
# Windows PowerShell (instead of source): .venv\Scripts\Activate.ps1
python -m pip install sphinx-tracey
mkdir my-project
cd my-project
~~~

With [uv](https://docs.astral.sh/uv/), use these commands instead:

~~~bash
uv init --bare my-project
cd my-project
uv add sphinx-tracey
~~~

With [Poetry](https://python-poetry.org/), use these commands instead:

~~~bash
mkdir my-project
cd my-project
poetry init --no-interaction
poetry add "sphinx-tracey>=2026.12.31.1"
~~~

In an existing uv or Poetry project, you only need the `add` command. Put `uv run` or `poetry run` in front of the commands in this guide, for example `uv run sphinx-build`. The explicit lower bound for Poetry matters: Tracey versions start with the year, and a plain `poetry add sphinx-tracey` would exclude all versions of the following years.

To evaluate the current development source instead, clone the [repository](https://github.com/hermesbaby/sphinx-tracey) and install the checkout with `python -m pip install ./sphinx-tracey`.

Create `conf.py`:

~~~python
project = "My first Tracey project"
extensions = ["sphinx_tracey"]
exclude_patterns = ["_build", ".venv"]
~~~

The exclusion keeps Sphinx from reading the documentation of installed packages when the virtual environment is inside the project, as with uv.

Create `index.md`:

~~~markdown
# My system

## Authentication ^DEMO-REQ-001

The system shall authenticate its users.

## Authentication test ^DEMO-TC-001

Verifies DEMO-REQ-001.
~~~

Add a matrix at the end of `index.md`:

~~~markdown
```{tracey-matrix}
:rows: DEMO-REQ
:columns: DEMO-TC
:type: verifies
:direction: incoming
```
~~~

Build the project:

~~~bash
sphinx-build -b html -W . _build/html
~~~

Open `_build/html/index.html` in a browser. The definition caret is replaced by the visible identifier (by default in square brackets). Follow the link in the test to the requirement. The matrix contains one marked intersection and a total of one. No Tracey-specific configuration was needed.

~~~{figure} ../../_figures/guide-source-output.drawio.svg
:alt: Markdown source with a caret definition and bare reference, and corresponding rendered linked identifiers and matrix.

Illustrative source and rendered result. The exact typography depends on the Sphinx theme.
~~~

To inspect the underlying model, run `sphinx-build -b tracey -W . _build/tracey` and open `_build/tracey/index.tracey.json` (the canonical interchange index). It records the two items, the verification relationship, its authored evidence and any diagnostics. The matrix and hyperlinks are generated output, not additional evidence.

This tutorial uses implemented functionality. For reproducible development of Tracey itself, follow the locked setup in [CONTRIBUTING.md](https://github.com/hermesbaby/sphinx-tracey/blob/main/CONTRIBUTING.md). The [continuation](../../05-development-and-maintenance/08-evidence-ledger/index.md) records acceptance evidence and outstanding release gates.

## Purpose and workflow

Tracey supports requirements, decisions, risks, test cases, work orders and arbitrary engineering items. It does not interpret prose as engineering evidence or certify regulatory compliance. Authors continue to use Markdown, Git, Sphinx and their usual editors. Foam and Obsidian share the trailing-anchor convention for some blocks; Tracey's leading anchors, section scope, table rows, wider grammar and bare references deliberately extend that convention. No full wikilink interoperability is promised.

Tracey enables MyST itself. If your project already explicitly enables MyST, keep it before Tracey:

~~~python
extensions = ["myst_parser", "sphinx_tracey"]
~~~

Most projects need no Tracey-specific configuration. To participate in distributed traceability, configure the Git inventory URL (configuration key `tracey_inventory`). Project identity is derived from standard Sphinx project metadata; no separately configured project or branch is required.

### Traceable from the start or later

Tracey uses the structure that a document already has. You decide when to make it traceable. Set identifiers while you write if you know your items, or write first and add them when the text has settled. The same approach makes existing Markdown documentation traceable step by step.

~~~{figure} ../../_figures/auditor-from_the_start_or_later.drawio.svg
:alt: Three steps. Write the text, add identifiers behind the headings, then add a sentence that connects the test with the requirement.

Write, identify and connect. The existing text stays as it is. Identifiers are fictional.
~~~

Start with ordinary text:

~~~markdown
# Blocked infusion line

## Alarm on a blocked line

The pump shall raise an audible alarm within 10 seconds.

## Test with a clamped line

Clamp the line and measure the time until the alarm sounds.
~~~

Later, add an identifier to each relevant element and one sentence for the relationship:

~~~markdown
# Blocked infusion line

## Alarm on a blocked line ^ALM-001

The pump shall raise an audible alarm within 10 seconds.

## Test with a clamped line ^CHK-001

Verifies ALM-001.

Clamp the line and measure the time until the alarm sounds.
~~~

Text without identifiers is valid and produces no items, so a document can be partly traceable during the transition. A coverage check only considers items that already exist. It does not report a requirement that nobody has identified yet.

### Trust boundaries

Build only documentation projects and sources you trust. Sphinx executes Python configuration and extensions, and native markup may read local resources or generate active output. Tracey is not a sandbox for Sphinx, native renderers, data modules or TeX. Run builds of unreviewed sources in a disposable, isolated environment with no secrets, private mounts, production publication credentials or unrestricted network access. Review actual rendered outputs before publishing them. The standalone interchange validator consumes untrusted JSON as data without executing it or following embedded destinations; that guarantee does not make an arbitrary Sphinx build safe. On Python 3.12, Sphinx requires a Docutils release with two known vulnerabilities in the processing of untrusted reStructuredText images ([CVE-2026-144963](https://github.com/advisories/GHSA-c3cf-rq9c-2hg9) and [CVE-2026-144966](https://github.com/advisories/GHSA-v94f-35v7-v735)). Use Python 3.13 or newer with Docutils 0.23.1 or newer to receive the corrections. Consult the current dependency security disposition in the [continuation](../../05-development-and-maintenance/08-evidence-ledger/index.md).

For native DBM data templates, use a stable database snapshot. Python's SQLite DBM backend may use WAL journaling by default, where a nominally read-only open can create journal files and the main file alone is not a complete source witness. Prepare a checkpointed rollback-journal copy or a stable traditional DBM backend outside Tracey. The explicit native DBM directive rejects a SQLite WAL-mode or active-journal source rather than modifying or certifying it.

### AI-assisted authoring and independent checks

Use the same Git-controlled documentation for human and AI authors. Ask an AI assistant or agent to explain or propose relationships using the project's explicit vocabulary, then review the authored claims. Tracey does not infer a typed link from plausible natural language. A generic identifier link may resolve even when the intended typed predicate is absent.

For example, the following snippets are literal alternatives in a fictional project:

~~~markdown
Verifies DEMO-REQ-001.

Confirms the intent of DEMO-REQ-001.
~~~

The second sentence, if its phrase is not configured in the vocabulary, is not a verification claim. Configure a separate coverage criterion, and deliberately replace a recognized declaration with an unrecognized phrase to confirm that the gate fails. Do not treat a green build or an AI's assessment as proof of test execution, completeness or engineering approval.

~~~bash
sphinx-tracey check index.tracey.json --source DEMO-REQ --target DEMO-TC --relationship verifies --direction backward --min-coverage 100
~~~

Use the canonical index for this example and the actual family names in your own project. See the [tool assurance](../../05-development-and-maintenance/01-engineering-tailoring.md#tool-assurance) guidance and [stakeholder requirements](../../03-specification/01-stakeholder-requirements.md).
