#!/usr/bin/env bash
# Bootstrap TinyTeX for the Linux documentation CI job. No system TeX fallback.
set -euo pipefail

release=v2026.12.04
archive="TinyTeX-linux-x86_64-${release}.tar.xz"
sha256=4623bb08cc7f7e591005d057f926d88b037bc8693222eb577140122a5a6058ea
install_dir="${RUNNER_TEMP:?RUNNER_TEMP must be set}/tracey-tinytex"
evidence=docs/_build/ci
mkdir -p "$install_dir" "$evidence"

curl --fail --location --retry 3 --connect-timeout 20 \
  --max-time 240 \
  --output "$install_dir/$archive" \
  "https://github.com/rstudio/tinytex-releases/releases/download/$release/$archive"
printf '%s  %s\n' "$sha256" "$install_dir/$archive" | sha256sum --check
tar -xJf "$install_dir/$archive" -C "$install_dir"

bin="$install_dir/.TinyTeX/bin/x86_64-linux"
test -x "$bin/pdflatex"
test -x "$bin/latexmk"
test -x "$bin/tlmgr"
export PATH="$bin:$PATH"
echo "$bin" >> "${GITHUB_PATH:?GITHUB_PATH must be set}"

# The pinned archive is the baseline. For packages not included in the archive,
# use the tested CTAN repository and retain the actual installed revision list.
repo=https://ftp.gwdg.de/pub/ctan/systems/texlive/tlnet
tlmgr --repository "$repo" update --self
tlmgr --repository "$repo" install \
  capt-of cmap eqparbox fncychap footnotehyper hypcap tabulary ellipse pict2e txfonts lastpage

{
  printf 'TinyTeX release: %s\nArchive SHA-256: %s\nRepository: %s\n' "$release" "$sha256" "$repo"
  command -v pdflatex
  pdflatex --version
  command -v latexmk
  latexmk --version
  tlmgr --version
} > "$evidence/tinytex-version.txt"

# Read installed package revisions from the local database, without another network request.
python - "$install_dir/.TinyTeX/tlpkg/texlive.tlpdb" <<'PY' > "$evidence/tinytex-package-revisions.txt"
import sys
from pathlib import Path

for block in Path(sys.argv[1]).read_text(encoding="utf-8").split("\n\n"):
    fields = dict(
        line.split(" ", 1)
        for line in block.splitlines()
        if line.startswith(("name ", "revision "))
    )
    if "name" in fields and "revision" in fields:
        print(fields["name"], fields["revision"], sep="\t")
PY
