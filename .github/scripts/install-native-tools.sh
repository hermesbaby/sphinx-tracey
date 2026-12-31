#!/usr/bin/env bash
# Install Ubuntu packages with a time limit for each attempt. An installation
# without a limit once blocked a job for 28 minutes before any test started.
set -euo pipefail
test "$#" -gt 0

install() {
  timeout --kill-after=10 60 sudo apt-get -o Acquire::Retries=2 update \
    && timeout --kill-after=10 150 sudo apt-get install -y --no-install-recommends "$@"
}

for attempt in 1 2 3; do
  if install "$@"; then
    dpkg-query -W "$@"
    exit 0
  fi
  echo "::warning::Installation attempt $attempt failed: $*"
  # A stopped attempt can leave packages unpacked but not configured.
  timeout --kill-after=10 60 sudo dpkg --configure -a || true
done
echo "::error::Installation failed: $*"
exit 1
