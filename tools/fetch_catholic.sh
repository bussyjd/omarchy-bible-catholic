#!/usr/bin/env bash
# Fetch the three Catholic texts and rebuild data/.
#
#   English   eBible.org engDRA USFM (Douay-Rheims 1899, Challoner, 73 books)
#   French    CrossWire SWORD module FreCrampon (Bible Crampon 1923, Catholic2)
#   Spanish   CrossWire SWORD module SpaTorresAmat1884 (Torres Amat 1884, Vulg)
#
# Each download is checked against the SHA-256 pinned below. The generated
# JSON in data/ is committed, so this is only needed when refreshing the text.
# Reading the SWORD modules needs pysword 0.2.8:
#   python3 -m pip install --user pysword==0.2.8
set -euo pipefail

cd "$(dirname "$0")/.."

# file  sha256  url
SOURCES=(
  "engDRA_usfm.zip 4c9ae59cb9a7a606e574f407fda828089b2fa779b1d4c8fa0d6d9d7d057c7411 https://ebible.org/Scriptures/engDRA_usfm.zip"
  "FreCrampon.zip b0c9914ea1229a84f5614a84657db9b70214164507b0034872258c344f2a00a7 https://crosswire.org/ftpmirror/pub/sword/packages/rawzip/FreCrampon.zip"
  "SpaTorresAmat1884.zip b506573f35764599bd257063f3c4da3e6d1df8b596b99440528da11fe6d8a750 https://crosswire.org/ftpmirror/pub/sword/packages/rawzip/SpaTorresAmat1884.zip"
)

mkdir -p .sources
fetch() {
  local file digest url actual
  read -r file digest url <<<"$1"
  echo "fetching $file"
  curl -fsSL --proto '=https' --retry 3 -o ".sources/$file" "$url"
  actual=$(sha256sum ".sources/$file" | cut -d' ' -f1)
  if [[ $actual != "$digest" ]]; then
    echo "fetch_catholic: $url changed (sha256 $actual, expected $digest)." >&2
    echo "Review the new file, then update its digest here." >&2
    exit 1
  fi
}
for row in "${SOURCES[@]}"; do fetch "$row"; done

python3 -c 'import pysword' 2>/dev/null || {
  echo "fetch_catholic: install pysword==0.2.8 to read the SWORD modules." >&2
  exit 1
}

rm -rf .sources/engDRA .sources/sword
mkdir -p .sources/engDRA .sources/sword
unzip -qo .sources/engDRA_usfm.zip -d .sources/engDRA
unzip -qo .sources/FreCrampon.zip -d .sources/sword/FreCrampon
unzip -qo .sources/SpaTorresAmat1884.zip -d .sources/sword/SpaTorresAmat1884

python3 tools/build_drc.py .sources/engDRA data
python3 tools/build_sword.py .sources/sword/FreCrampon FreCrampon data
python3 tools/build_sword.py .sources/sword/SpaTorresAmat1884 SpaTorresAmat1884 data

python3 - <<'PY'
import json
from pathlib import Path
order = ["drc", "crampon", "torres"]
rows = []
for tid in order:
    data = json.loads(Path(f"data/{tid}.json").read_text(encoding="utf-8"))
    rows.append({
        "id": data["id"], "abbrev": data["abbrev"], "name": data["name"],
        "language": data["language"], "books": len(data["books"]),
    })
Path("data/index.json").write_text(
    json.dumps({"schema": 2, "translations": rows}, ensure_ascii=False, separators=(",", ":")),
    encoding="utf-8")
keep = {f"{tid}.json" for tid in order} | {"index.json"}
for path in Path("data").glob("*.json"):
    if path.name not in keep:
        path.unlink()
        print(f"removed {path.name}")
print("index.json", len(rows), "translations")
PY
