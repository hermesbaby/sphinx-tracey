#!/usr/bin/env bash
# Install Ubuntu packages with a time limit for each attempt. An installation
# without a limit once blocked a job for 28 minutes before any test started.
# The limits allow slow package servers: 122 MB have arrived at 200 to 800 kB/s.
# A stalled connection is dropped early; complete downloads are kept.
set -euo pipefail
test "$#" -gt 0

network=(-o Acquire::Retries=3 -o Acquire::http::Timeout=20 -o Acquire::https::Timeout=20)

install() {
  timeout --kill-after=10 120 sudo apt-get "${network[@]}" update \
    && timeout --kill-after=10 360 sudo apt-get "${network[@]}" install -y --no-install-recommends "$@"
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
