#!/usr/bin/env bash
# Fetch the Gnostic Gospels reading edition's wiki (the same text as its PDFs)
# and turn it into data/gnostic.json. The generated JSON is committed, so this
# is only needed when refreshing the text.
set -euo pipefail

cd "$(dirname "$0")/.."
mkdir -p .sources

if [[ -d .sources/gnostic-wiki/.git ]]; then
  git -C .sources/gnostic-wiki pull --ff-only
else
  git clone --depth 1 https://github.com/sybil-solutions/gnostic-gospels.wiki.git .sources/gnostic-wiki
fi

python3 tools/build_gnostic.py .sources/gnostic-wiki data
