#!/usr/bin/env bash
# Fetch the non-English translations from eBible.org as USFM and build them.
# The generated JSON in data/ is committed, so this is only needed when
# refreshing the text. The eBible ids are listed in tools/build_world.py.
set -euo pipefail

cd "$(dirname "$0")/.."
mkdir -p .sources/world

ids=$(python3 -c 'import sys; sys.path.insert(0, "tools"); import build_world; print(" ".join([row[1] for row in build_world.WORLD] + list(build_world.FILLS.values())))')
for id in $ids; do
  echo "fetching $id"
  curl -fsSL -o ".sources/world/$id.zip" "https://ebible.org/Scriptures/${id}_usfm.zip"
  rm -rf ".sources/world/$id"
  unzip -qo ".sources/world/$id.zip" -d ".sources/world/$id"
done

(cd tools && python3 build_world.py ../.sources/world ../data)
