# `WP-2`: native links and allocation mechanisms

**DR;TL:** Native pending cross-references resolve the selected exact-case links in both HTML and compiled PDF; deterministic edits from prevalidated byte ranges work on disposable mixed-format files. EXP-03 and EXP-04 are still open.

## EXP-03

Inputs: [fixture and probe](_listings/wp2/links/link_probe.py), two MyST documents, four manually selected targets (paragraphs with case-distinct identifiers, table cell, heading). This does not implement identifier recognition or scope discovery.

Use an independent case-preserving anchor namespace (UTF-8 hexadecimal). Insert explicit native target nodes, use pending cross-references with the original document identity and resolve through Sphinx's native reference factory. The initial attempt to inject links at doctree-resolved produced three undefined LaTeX cross-document labels because the assembled document was already being traversed. The corrected mechanism produced eight working semantic links in the PDF, four distinct destinations, and a valid plain heading bookmark. HTML anchors and hrefs resolve exactly, including cross-document references. The PDF assertions compare actual GoTo annotations to named PDF destinations using the generated LaTeX label map, rather than accepting a successful compilation alone.

Remaining: native label registration and collision negatives, native numbered figures/tables, links *within* heading titles and bookmark-safe rendering, inventory export, generalized registry/source adapter integration and supported dependency/platform matrix. These are not verified here.

## EXP-04

The isolated allocation probe accepts trusted physical source observations, externally supplied occupied slots and a complete snapshot of the fixture. The tests cover deterministic ordering, case/delimiter preservation, width growth to the existing request width, unresolved occupied slots, UTF-8/CRLF and exact CSV bytes, dry-run, unchanged graphical resources, no-op modification times, changed read-only resource rejection and injected second-file replacement failure with completed-path reporting.

The probe uses a cooperating file lock, preflight byte comparison, recheck and same-directory atomic file replacement. It cannot guarantee atomic multi-file writes, prevent noncooperating editor races, or handle unsaved buffers. It does not derive authorized observations, distinguish completed widths from unresolved-reference widths, validate duplicate slots or reparse CSV after editing. Full native source recognition, corpus validation, Windows locking and replacement behavior, CLI/pre-build/watch convergence, retry after partial failure, filesystem race hardening and integrated tests remain open. Never invoke it on real documentation.

## Reproduction and evidence

Run from the repository root with Python 3.12, uv and the committed lock:

```bash
uv sync --locked
uv run --locked pytest
uv run --locked sphinx-build -W -b html docs/04-verification-and-assurance/03-technical-feasibility/_listings/wp2/links /tmp/wp2-html
uv run --locked sphinx-build -M latexpdf docs/04-verification-and-assurance/03-technical-feasibility/_listings/wp2/links /tmp/wp2-pdf -W
uv run --locked python docs/04-verification-and-assurance/03-technical-feasibility/_listings/wp2/check_links.py /tmp/wp2-html /tmp/wp2-pdf/latex
```

Use the pinned TinyTeX distribution from the documentation workflow on PATH. Local execution: Linux x86-64, Python 3.12.16, Sphinx 9.1.1, MyST 5.2.0, Docutils 0.22.4, markdown-it-py 4.4.0, pypdf 6.21.4; TinyTeX v2026.12.04. A one-page actual article-style PDF compiled without unresolved link warnings after the correction. The actual links mapped to four distinct named destinations (`REQ-001: section*.3`; `req-001: section*.6`; `REQ-002: section*.5`; `REQ-003: section*.2`). The reproducible checker prints these results. The temporary PDF is not committed.

The Python package bootstrap builds wheel and sdist from an untagged commit; no release or production semantics claimed. CI covers locked tests and package builds on Linux and Windows; the production compatibility matrix, release gate and full dogfood verification remain open.
