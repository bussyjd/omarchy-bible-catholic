#!/usr/bin/env python3
"""Add the deuterocanon and pseudepigrapha to the reader's data.

The panel's original seven translations are 66-book Protestant Bibles from
bible-rs. This script adds what the wider canons contain, without touching the
text of those translations:

    data/kjva.json     the KJV plus the 1611 Apocrypha (81 books)
    data/apocrypha.json 3 and 4 Maccabees, the Letter of Jeremiah, Psalm 151
                        (Brenton's Septuagint) and 1 Enoch and Jubilees
                        (R. H. Charles)

It also rewrites every translation's ``books`` header to schema 2, where a
book carries a stable id instead of being identified by its position.

Deuterocanon and pseudepigrapha are documents, not translations, so a book id
is the same in every file that carries it. A translation's own book list is
authoritative for what it contains and for chapter numbers (Brenton's Greek
Esther is chapters 10-16 rather than 1-7, which is recorded as ``firstChapter``).

Usage: python3 tools/build_extras.py .sources data
    .sources/eng-kjv/          unzipped eBible King James Version + Apocrypha
    .sources/brenton/          unzipped eBible Brenton Septuagint
    .sources/1-enoch.json      Charles 1913, verse-aligned JSON
    .sources/jubilees.json     Charles 1913, verse-aligned JSON

tools/fetch_extras.sh downloads all four.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from usfm import parse_book

# The 66-book order, with the ids the panel stores in highlights, notes and
# reading history. The ids are stable across translations and across releases.
CANON = [
    ("gen", "Genesis", "Gen", 50), ("exo", "Exodus", "Exod", 40),
    ("lev", "Leviticus", "Lev", 27), ("num", "Numbers", "Num", 36),
    ("deu", "Deuteronomy", "Deut", 34), ("jos", "Joshua", "Josh", 24),
    ("jdg", "Judges", "Judg", 21), ("rut", "Ruth", "Ruth", 4),
    ("1sa", "1 Samuel", "1 Sam", 31), ("2sa", "2 Samuel", "2 Sam", 24),
    ("1ki", "1 Kings", "1 Kgs", 22), ("2ki", "2 Kings", "2 Kgs", 25),
    ("1ch", "1 Chronicles", "1 Chr", 29), ("2ch", "2 Chronicles", "2 Chr", 36),
    ("ezr", "Ezra", "Ezra", 10), ("neh", "Nehemiah", "Neh", 13),
    ("est", "Esther", "Esth", 10), ("job", "Job", "Job", 42),
    ("psa", "Psalms", "Ps", 150), ("pro", "Proverbs", "Prov", 31),
    ("ecc", "Ecclesiastes", "Eccl", 12), ("sng", "Song of Solomon", "Song", 8),
    ("isa", "Isaiah", "Isa", 66), ("jer", "Jeremiah", "Jer", 52),
    ("lam", "Lamentations", "Lam", 5), ("ezk", "Ezekiel", "Ezek", 48),
    ("dan", "Daniel", "Dan", 12), ("hos", "Hosea", "Hos", 14),
    ("jol", "Joel", "Joel", 3), ("amo", "Amos", "Amos", 9),
    ("oba", "Obadiah", "Obad", 1), ("jon", "Jonah", "Jonah", 4),
    ("mic", "Micah", "Mic", 7), ("nam", "Nahum", "Nah", 3),
    ("hab", "Habakkuk", "Hab", 3), ("zep", "Zephaniah", "Zeph", 3),
    ("hag", "Haggai", "Hag", 2), ("zec", "Zechariah", "Zech", 14),
    ("mal", "Malachi", "Mal", 4),
    ("mat", "Matthew", "Matt", 28), ("mrk", "Mark", "Mark", 16),
    ("luk", "Luke", "Luke", 24), ("jhn", "John", "John", 21),
    ("act", "Acts", "Acts", 28), ("rom", "Romans", "Rom", 16),
    ("1co", "1 Corinthians", "1 Cor", 16), ("2co", "2 Corinthians", "2 Cor", 13),
    ("gal", "Galatians", "Gal", 6), ("eph", "Ephesians", "Eph", 6),
    ("php", "Philippians", "Phil", 4), ("col", "Colossians", "Col", 4),
    ("1th", "1 Thessalonians", "1 Thess", 5), ("2th", "2 Thessalonians", "2 Thess", 3),
    ("1ti", "1 Timothy", "1 Tim", 6), ("2ti", "2 Timothy", "2 Tim", 4),
    ("tit", "Titus", "Titus", 3), ("phm", "Philemon", "Phlm", 1),
    ("heb", "Hebrews", "Heb", 13), ("jas", "James", "Jas", 5),
    ("1pe", "1 Peter", "1 Pet", 5), ("2pe", "2 Peter", "2 Pet", 3),
    ("1jn", "1 John", "1 John", 5), ("2jn", "2 John", "2 John", 1),
    ("3jn", "3 John", "3 John", 1), ("jud", "Jude", "Jude", 1),
    ("rev", "Revelation", "Rev", 22),
]
CANON_IDS = [book[0] for book in CANON]
OLD_TESTAMENT = CANON_IDS[:39]
NEW_TESTAMENT = CANON_IDS[39:]

# KJV 1611 order of the Apocrypha, with its own short titles and the USFM code
# eBible uses for it.
KJV_APOCRYPHA = [
    ("1es", "1 Esdras", "1 Es", "1ES"),
    ("2es", "2 Esdras", "2 Es", "2ES"),
    ("tob", "Tobit", "Tob", "TOB"),
    ("jdt", "Judith", "Jdt", "JDT"),
    ("estg", "The Rest of Esther", "Rest Esth", "ESG"),
    ("wis", "The Wisdom of Solomon", "Wis", "WIS"),
    ("sir", "Ecclesiasticus", "Sir", "SIR"),
    ("bar", "Baruch", "Bar", "BAR"),
    ("s3y", "The Song of the Three Holy Children", "S3Y", "S3Y"),
    ("sus", "The History of Susanna", "Sus", "SUS"),
    ("bel", "Bel and the Dragon", "Bel", "BEL"),
    ("man", "The Prayer of Manasseh", "Man", "MAN"),
    ("1ma", "1 Maccabees", "1 Ma", "1MA"),
    ("2ma", "2 Maccabees", "2 Ma", "2MA"),
]

BRENTON_SOURCE = "Brenton, Greek Septuagint in English (1851)"
CHARLES_SOURCE = "R. H. Charles (1913)"

BRENTON_EXTRAS = [
    ("3ma", "3 Maccabees", "3 Ma", "3MA", BRENTON_SOURCE),
    ("4ma", "4 Maccabees", "4 Ma", "4MA", BRENTON_SOURCE),
    ("lje", "The Letter of Jeremiah", "Lje", "LJE", BRENTON_SOURCE),
]

TRANSLATIONS = {
    "kjv": ("KJV", "King James Version"),
    "web": ("WEB", "World English Bible"),
    "bsb": ("BSB", "Berean Standard Bible"),
    "asv": ("ASV", "American Standard Version"),
    "ylt": ("YLT", "Young's Literal Translation"),
    "dby": ("DBY", "Darby Translation"),
    "wbs": ("WBS", "Webster Bible"),
}


def find_usfm(root: Path, code: str) -> Path:
    matches = sorted(root.glob(f"*{code}*.usfm"))
    if not matches:
        raise SystemExit(f"missing USFM for {code} under {root}")
    return matches[0]


def load_usfm(root: Path, code: str):
    text = find_usfm(root, code).read_text(encoding="utf-8-sig")
    return parse_book(text)


def flatten(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def plain_chapter(verses: list[str]) -> list[list]:
    """A chapter of plain strings (Enoch, Jubilees) in the panel's shape."""
    out = []
    for index, text in enumerate(verses, start=1):
        out.append([index, index, flatten(text), [], []])
    return out


def book_header(book_id, name, abbr, chapters, first=1, source=""):
    return [book_id, name, abbr, chapters, first, source]


def is_text(chapters) -> bool:
    return any(chapter for chapter in chapters)


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    src = Path(sys.argv[1])
    out_dir = Path(sys.argv[2])
    out_dir.mkdir(parents=True, exist_ok=True)

    kjv = json.loads((out_dir / "kjv.json").read_text(encoding="utf-8"))
    if len(kjv["chapters"]) != 1189:
        raise SystemExit("data/kjv.json is not the 66-book KJV")

    # ---- KJV + Apocrypha -------------------------------------------------
    kjv_chapters = {}
    offset = 0
    for book, chapter_count in zip(CANON, [b[3] for b in CANON]):
        kjv_chapters[book[0]] = kjv["chapters"][offset:offset + chapter_count]
        offset += chapter_count

    kjv_root = src / "eng-kjv"
    kjva_books = CANON[:39]
    kjva_books = [[b[0], b[1], b[2], b[3], 1, ""] for b in kjva_books]
    kjva_chapters = []
    for book in CANON[:39]:
        kjva_chapters.extend(kjv_chapters[book[0]])
    for book_id, name, abbr, code in KJV_APOCRYPHA:
        chapters, first = load_usfm(kjv_root, code)
        if not is_text(chapters):
            raise SystemExit(f"no verses parsed for {code}")
        kjva_books.append(book_header(book_id, name, abbr, len(chapters), first))
        kjva_chapters.extend(chapters)
    kjva_books += [[b[0], b[1], b[2], b[3], 1, ""] for b in CANON[39:]]
    for book in CANON[39:]:
        kjva_chapters.extend(kjv_chapters[book[0]])

    kjva = {
        "schema": 2,
        "id": "kjva",
        "abbrev": "KJVA",
        "name": "King James Version with Apocrypha",
        "language": "en",
        "license": "Public domain",
        "copyright": "",
        "books": kjva_books,
        "chapters": kjva_chapters,
    }
    (out_dir / "kjva.json").write_text(
        json.dumps(kjva, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"kjva.json      {len(kjva_books):>3} books  "
          f"{len(kjva_chapters):>4} chapters  {sum(len(c) for c in kjva_chapters):>5} verses")

    # ---- Additional apocrypha and pseudepigrapha -------------------------
    brenton = src / "brenton"
    apoc_books = []
    apoc_chapters = []
    for book_id, name, abbr, code, source in BRENTON_EXTRAS:
        chapters, first = load_usfm(brenton, code)
        if not is_text(chapters):
            raise SystemExit(f"no verses parsed for {code}")
        apoc_books.append(book_header(book_id, name, abbr, len(chapters), first, source))
        apoc_chapters.extend(chapters)

    psalm_chapters, _ = load_usfm(brenton, "PSA")
    if len(psalm_chapters) < 151:
        raise SystemExit("Brenton Psalms has no Psalm 151")
    apoc_books.append(book_header("ps151", "Psalm 151", "Ps 151", 1, 1, BRENTON_SOURCE))
    apoc_chapters.append(psalm_chapters[150])

    for slug, book_id, name, abbr in (
        ("1-enoch.json", "1en", "1 Enoch", "1 En"),
        ("jubilees.json", "jub", "Jubilees", "Jub"),
    ):
        data = json.loads((src / slug).read_text(encoding="utf-8"))
        chapters = [plain_chapter(chapter) for chapter in data["chapters"]]
        if not is_text(chapters):
            raise SystemExit(f"{slug} has no chapters")
        apoc_books.append(book_header(book_id, name, abbr, len(chapters), 1, CHARLES_SOURCE))
        apoc_chapters.extend(chapters)

    apoc = {
        "schema": 2,
        "id": "apocrypha",
        "abbrev": "APOC",
        "name": "Apocrypha & Pseudepigrapha",
        "language": "en",
        "license": "Public domain",
        "copyright": "",
        "books": apoc_books,
        "chapters": apoc_chapters,
    }
    (out_dir / "apocrypha.json").write_text(
        json.dumps(apoc, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"apocrypha.json {len(apoc_books):>3} books  "
          f"{len(apoc_chapters):>4} chapters  {sum(len(c) for c in apoc_chapters):>5} verses")

    # ---- Schema 2 headers for the original seven ------------------------
    for translation_id, (abbrev, name) in TRANSLATIONS.items():
        path = out_dir / f"{translation_id}.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        if len(data["chapters"]) != 1189 or len(data["books"]) != 66:
            raise SystemExit(f"{path} is not a 66-book translation")
        data["schema"] = 2
        data["books"] = [[b[0], b[1], b[2], b[3], 1, ""] for b in CANON]
        path.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        print(f"{path.name:12} {data['name']}")

    index = {
        "schema": 2,
        "translations": [
            {"id": key, "abbrev": value[0], "name": value[1], "books": 66}
            for key, value in TRANSLATIONS.items()
        ] + [
            {"id": "kjva", "abbrev": "KJVA", "name": kjva["name"], "books": len(kjva_books)},
            {"id": "apocrypha", "abbrev": "APOC", "name": apoc["name"], "books": len(apoc_books)},
        ],
    }
    (out_dir / "index.json").write_text(
        json.dumps(index, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
