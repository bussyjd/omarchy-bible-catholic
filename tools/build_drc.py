#!/usr/bin/env python3
"""Build the Douay-Rheims Challoner text from eBible engDRA USFM.

The edition is the 73-book Douay-Rheims 1899 American edition. Deuterocanonical
books are kept, in Catholic order, with the same ids the rest of the panel
uses. Greek Esther and Greek Daniel stay inside Esther and Daniel, and the
Letter of Jeremiah stays Baruch 6, because that is how this USFM prints them.
Verse text is whatever tools/usfm.py reads; this script does not edit it.

Usage:
    python3 tools/build_drc.py .sources/engDRA data
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from catholic import BOOKS, write_translation
from usfm import parse_book

MARKER = re.compile(r"^\\(h|toc1|toc2|toc3)\s+(.+?)\s*$", re.M)

SOURCE = "Douay-Rheims Challoner (1899 American edition), eBible.org engDRA"


def find_book(root: Path, code: str) -> Path:
    matches = sorted(path for path in root.glob("*.usfm") if re.match(rf"^\d+-{code}eng", path.name))
    if len(matches) != 1:
        raise SystemExit(f"engDRA: want one USFM file for {code}, found {len(matches)}")
    return matches[0]


def titles(text: str, fallback_name: str, fallback_abbr: str) -> tuple[str, str]:
    found = {key: value.strip() for key, value in MARKER.findall(text)}
    name = found.get("toc2") or found.get("h") or found.get("toc1") or fallback_name
    abbr = found.get("toc3") or fallback_abbr
    if not abbr or len(abbr) > len(name):
        abbr = fallback_abbr
    return name, abbr


def build(root: Path) -> dict:
    books = []
    chapters = []
    for book_id, name, abbr, code, _osis, _group, _count in BOOKS:
        text = find_book(root, code).read_text(encoding="utf-8-sig")
        own_name, own_abbr = titles(text, name, abbr)
        parsed, first = parse_book(text)
        if not any(parsed):
            raise SystemExit(f"engDRA: no verses parsed for {code}")
        books.append([book_id, own_name, own_abbr, len(parsed), first, ""])
        chapters.extend(parsed)
    return {
        "schema": 2,
        "id": "drc",
        "abbrev": "DRC",
        "name": "Douay-Rheims",
        "language": "en",
        "languageName": "English",
        "languageNative": "English",
        "direction": "ltr",
        "psalms": "vulgate",
        "license": "Public domain",
        "copyright": "The Holy Bible, Douay-Rheims American Edition of 1899 (Challoner revision), translated from the Latin Vulgate. Public domain.",
        "source": SOURCE,
        "books": books,
        "chapters": chapters,
    }


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    root, out_dir = Path(sys.argv[1]), Path(sys.argv[2])
    data = build(root)
    out = out_dir / "drc.json"
    write_translation(out, data)
    verses = sum(len(chapter) for chapter in data["chapters"])
    print(f"{out.name:12} {len(data['books']):>3} books  {len(data['chapters']):>4} chapters  {verses:>6} verses")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
