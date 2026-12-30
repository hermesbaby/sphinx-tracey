# TinyTeX bootstrap build evidence

2026-12-26. Linux x86_64, Python 3.12.16, Sphinx 9.1.1, MyST 5.2.0, Docutils 0.22.4 using the pinned EXP-09–EXP-11 Python dependencies. Native Sphinx/MyST with the interim toctree fallback; production sphinx-tracey and sphinx-filetree were not enabled. This is bootstrap evidence, not the final EXP-08/TST-29 dogfood acceptance gate.

TinyTeX release v2026.12.04, Linux x86_64 archive TinyTeX-linux-x86_64-v2026.12.04.tar.xz obtained from <https://github.com/rstudio/tinytex-releases/releases/tag/v2026.12.04> (SHA-256 4623bb08cc7f7e591005d057f926d88b037bc8693222eb577140122a5a6058ea), extracted into an isolated scratch directory. TeX Live 2026, pdfTeX 3.141592653-2.6-1.40.29, latexmk 4.90; TinyTeX bin/x86_64-linux was first on PATH. The initial TinyTeX PDF compile correctly selected sphinxmanual but failed on missing cmap.sty. tlmgr required a self-update (texlive.infra 80721 → 81710); installed additional packages capt-of, cmap, eqparbox, fncychap, footnotehyper, hypcap, tabulary, ellipse, pict2e and txfonts. No system TeX fallback. The tested local package revisions are retained in package-revisions.txt.

Commands (paths adapted from isolated scratch, same Sphinx make mode):

```sh
# PATH includes pinned TinyTeX bin directory first.
# With the pinned Python dependencies available:
python -m sphinx -M html docs docs/_build -W --keep-going
python -m sphinx -M latexpdf docs docs/_build -W --keep-going
```

Both final commands exited 0 on the updated active specification binder. Sphinx selected `\documentclass[letterpaper,10pt,english]{sphinxmanual}`. The actual PDF opened successfully: 54 pages, 314271 bytes, SHA-256 b91df07a11cc5ea39bca272bc76401228b2a7a2034048f7a286c67213a2c8e20. Native PDF inspection found 73 bookmarks with pages in range, including the user guide, software requirements, software design, test specification, feasibility, new experimental report and continuation. All 32 internal links had valid target page indices; four external URI links were present (their remote availability was not tested). The final compiler log still reports a longtable footnote compatibility warning and overfull/underfull boxes (136 overfull hbox messages, largely table layout). Full visual inspection and Tracey-generated links remain outstanding. Build logs below record native evidence only; binary build outputs are not committed as source. CI implementation shall archive both actual outputs.

The previous report's PDF failures refer to the earlier system TeX/Tectonic environment, not this subsequent TinyTeX bootstrap. EXP-08/TST-29 remains open pending both production extensions and full acceptance.
