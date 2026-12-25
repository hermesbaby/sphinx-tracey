# Feasibility probes

**Historical syntax:** these probes and their recorded results use the superseded hash-based definition/reference grammar. They are retained for reproducibility, not as implementation or verification of the current strict exclamation-delimited definitions and bare references. See [the current syntax decision](../docs/03-software-architecture/09-architecture-decisions/21-exclamation-delimiters.md) and [follow-up procedure](../docs/05-feasibility-experiments/01-parser-integration.md).

Run from the repository root on Linux with Python 3.12, uv, Vim, Chromium,
latexmk and a Sphinx-capable TeX Live installation. Allow loopback sockets.
The recorded run used Debian 13 Chromium 156.0.8078.79, Vim 9.1 (vi, Debian tiny build),
latexmk 4.86 and pdfTeX 1.40.26. See requirements.txt for the Python environment.

    uv venv --python 3.12
    . .venv/bin/activate
    uv pip install -r experiments/requirements.txt
    cd experiments
    python -u run.py

Keep assertions enabled. The runner prints its temporary directory. Inspect
serial/{index,target}.tree, serial/model.json, includes/*.includes.json, serial/objects.inv, serial/*.html,
pdf.log, pdf/latex/probe.pdf and watch.log there. The numbered directories
hold independent clean builds. Paths, PDF coordinates and watcher counts
can vary. Compare the assertions and results.txt. Inputs are in fixture/
and generated in positions.py, scopes.py, builds.py and live.py.

These are isolated experiments. Never run allocate.py on project files.
It assumes a flat disposable directory of plain Markdown with requests at
column zero. It has no context filtering or Sphinx corpus discovery and
could edit examples in code blocks. It uses a cooperating lock, mode checks,
snapshot comparison and per-file replacement. No rollback or protection
against edits between the final check and rename is implied.
