#!/usr/bin/env bash
# Fetch the Gnostic Gospels reading edition's wiki (the same text as its PDFs)
# and turn it into data/gnostic.json. The generated JSON is committed, so this
# is only needed when refreshing the text.
#
# The wiki is read at one fixed commit, so a rebuild reads exactly the text
# that was reviewed. To take newer text, look at the change and set WIKI_COMMIT
# to the new full SHA.
set -euo pipefail

WIKI_URL=https://github.com/sybil-solutions/gnostic-gospels.wiki.git
WIKI_COMMIT=935375dbac9e43fff129a2a58da8fae06a2a4be6

cd "$(dirname "$0")/.."
mkdir -p .sources
wiki=.sources/gnostic-wiki

if [[ ! -d $wiki/.git ]]; then
  rm -rf "$wiki"
  git init -q "$wiki"
fi
git -C "$wiki" fetch -q --depth 1 "$WIKI_URL" "$WIKI_COMMIT"
git -C "$wiki" checkout -q --detach "$WIKI_COMMIT"
[[ $(git -C "$wiki" rev-parse HEAD) == "$WIKI_COMMIT" ]]

python3 tools/build_gnostic.py "$wiki" data
