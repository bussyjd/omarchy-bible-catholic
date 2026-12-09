#!/usr/bin/env python3
"""The 73-book Catholic canon, in Catholic order.

Book ids for the deuterocanon are ``tob``, ``jdt``, ``wis``, ``sir``, ``bar``,
``1ma`` and ``2ma``. Greek Esther
and Greek Daniel stay inside ``est`` and ``dan``, because that is how the
Douay-Rheims, Crampon and Torres Amat sources print them. The Letter of
Jeremiah is Baruch 6, not a separate book.

``usfm`` is the eBible book code. ``osis`` is the SWORD / OSIS book code.
``chapters`` is the Douay-Rheims count, used when a translation does not
carry the book. A translation's own header wins for what it actually prints.
"""
from __future__ import annotations

import json
from pathlib import Path

# id, English name, English abbreviation, USFM code, OSIS code, library group, chapter count
BOOKS = [
    ("gen", "Genesis", "Gen", "GEN", "Gen", "Law", 50),
    ("exo", "Exodus", "Exod", "EXO", "Exod", "Law", 40),
    ("lev", "Leviticus", "Lev", "LEV", "Lev", "Law", 27),
    ("num", "Numbers", "Num", "NUM", "Num", "Law", 36),
    ("deu", "Deuteronomy", "Deut", "DEU", "Deut", "Law", 34),
    ("jos", "Joshua", "Josh", "JOS", "Josh", "History", 24),
    ("jdg", "Judges", "Judg", "JDG", "Judg", "History", 21),
    ("rut", "Ruth", "Ruth", "RUT", "Ruth", "History", 4),
    ("1sa", "1 Samuel", "1 Sam", "1SA", "1Sam", "History", 31),
    ("2sa", "2 Samuel", "2 Sam", "2SA", "2Sam", "History", 24),
    ("1ki", "1 Kings", "1 Kgs", "1KI", "1Kgs", "History", 22),
    ("2ki", "2 Kings", "2 Kgs", "2KI", "2Kgs", "History", 25),
    ("1ch", "1 Chronicles", "1 Chr", "1CH", "1Chr", "History", 29),
    ("2ch", "2 Chronicles", "2 Chr", "2CH", "2Chr", "History", 36),
    ("ezr", "Ezra", "Ezra", "EZR", "Ezra", "History", 10),
    ("neh", "Nehemiah", "Neh", "NEH", "Neh", "History", 13),
    ("tob", "Tobit", "Tob", "TOB", "Tob", "History", 14),
    ("jdt", "Judith", "Jdt", "JDT", "Jdt", "History", 16),
    ("est", "Esther", "Esth", "EST", "Esth", "History", 16),
    ("1ma", "1 Maccabees", "1 Ma", "1MA", "1Macc", "History", 16),
    ("2ma", "2 Maccabees", "2 Ma", "2MA", "2Macc", "History", 15),
    ("job", "Job", "Job", "JOB", "Job", "Wisdom", 42),
    ("psa", "Psalms", "Ps", "PSA", "Ps", "Wisdom", 150),
    ("pro", "Proverbs", "Prov", "PRO", "Prov", "Wisdom", 31),
    ("ecc", "Ecclesiastes", "Eccl", "ECC", "Eccl", "Wisdom", 12),
    ("sng", "Song of Solomon", "Song", "SNG", "Song", "Wisdom", 8),
    ("wis", "Wisdom", "Wis", "WIS", "Wis", "Wisdom", 19),
    ("sir", "Sirach", "Sir", "SIR", "Sir", "Wisdom", 51),
    ("isa", "Isaiah", "Isa", "ISA", "Isa", "Major prophets", 66),
    ("jer", "Jeremiah", "Jer", "JER", "Jer", "Major prophets", 52),
    ("lam", "Lamentations", "Lam", "LAM", "Lam", "Major prophets", 5),
    ("bar", "Baruch", "Bar", "BAR", "Bar", "Major prophets", 6),
    ("ezk", "Ezekiel", "Ezek", "EZK", "Ezek", "Major prophets", 48),
    ("dan", "Daniel", "Dan", "DAN", "Dan", "Major prophets", 14),
    ("hos", "Hosea", "Hos", "HOS", "Hos", "Minor prophets", 14),
    ("jol", "Joel", "Joel", "JOL", "Joel", "Minor prophets", 3),
    ("amo", "Amos", "Amos", "AMO", "Amos", "Minor prophets", 9),
    ("oba", "Obadiah", "Obad", "OBA", "Obad", "Minor prophets", 1),
    ("jon", "Jonah", "Jonah", "JON", "Jonah", "Minor prophets", 4),
    ("mic", "Micah", "Mic", "MIC", "Mic", "Minor prophets", 7),
    ("nam", "Nahum", "Nah", "NAM", "Nah", "Minor prophets", 3),
    ("hab", "Habakkuk", "Hab", "HAB", "Hab", "Minor prophets", 3),
    ("zep", "Zephaniah", "Zeph", "ZEP", "Zeph", "Minor prophets", 3),
    ("hag", "Haggai", "Hag", "HAG", "Hag", "Minor prophets", 2),
    ("zec", "Zechariah", "Zech", "ZEC", "Zech", "Minor prophets", 14),
    ("mal", "Malachi", "Mal", "MAL", "Mal", "Minor prophets", 4),
    ("mat", "Matthew", "Matt", "MAT", "Matt", "Gospels", 28),
    ("mrk", "Mark", "Mark", "MRK", "Mark", "Gospels", 16),
    ("luk", "Luke", "Luke", "LUK", "Luke", "Gospels", 24),
    ("jhn", "John", "John", "JHN", "John", "Gospels", 21),
    ("act", "Acts", "Acts", "ACT", "Acts", "Gospels", 28),
    ("rom", "Romans", "Rom", "ROM", "Rom", "Letters", 16),
    ("1co", "1 Corinthians", "1 Cor", "1CO", "1Cor", "Letters", 16),
    ("2co", "2 Corinthians", "2 Cor", "2CO", "2Cor", "Letters", 13),
    ("gal", "Galatians", "Gal", "GAL", "Gal", "Letters", 6),
    ("eph", "Ephesians", "Eph", "EPH", "Eph", "Letters", 6),
    ("php", "Philippians", "Phil", "PHP", "Phil", "Letters", 4),
    ("col", "Colossians", "Col", "COL", "Col", "Letters", 4),
    ("1th", "1 Thessalonians", "1 Thess", "1TH", "1Thess", "Letters", 5),
    ("2th", "2 Thessalonians", "2 Thess", "2TH", "2Thess", "Letters", 3),
    ("1ti", "1 Timothy", "1 Tim", "1TI", "1Tim", "Letters", 6),
    ("2ti", "2 Timothy", "2 Tim", "2TI", "2Tim", "Letters", 4),
    ("tit", "Titus", "Titus", "TIT", "Titus", "Letters", 3),
    ("phm", "Philemon", "Phlm", "PHM", "Phlm", "Letters", 1),
    ("heb", "Hebrews", "Heb", "HEB", "Heb", "Letters", 13),
    ("jas", "James", "Jas", "JAS", "Jas", "Letters", 5),
    ("1pe", "1 Peter", "1 Pet", "1PE", "1Pet", "Letters", 5),
    ("2pe", "2 Peter", "2 Pet", "2PE", "2Pet", "Letters", 3),
    ("1jn", "1 John", "1 John", "1JN", "1John", "Letters", 5),
    ("2jn", "2 John", "2 John", "2JN", "2John", "Letters", 1),
    ("3jn", "3 John", "3 John", "3JN", "3John", "Letters", 1),
    ("jud", "Jude", "Jude", "JUD", "Jude", "Letters", 1),
    ("rev", "Revelation", "Rev", "REV", "Rev", "Apocalypse", 22),
]

IDS = [book[0] for book in BOOKS]
BY_ID = {book[0]: book for book in BOOKS}
BY_OSIS = {book[4]: book for book in BOOKS}

# The order schema-1 state files numbered books, before any deuterocanon.
# Saved highlights from the upstream plugin are rewritten from this order.
LEGACY_IDS = [
    "gen", "exo", "lev", "num", "deu", "jos", "jdg", "rut", "1sa", "2sa",
    "1ki", "2ki", "1ch", "2ch", "ezr", "neh", "est", "job", "psa", "pro",
    "ecc", "sng", "isa", "jer", "lam", "ezk", "dan", "hos", "jol", "amo",
    "oba", "jon", "mic", "nam", "hab", "zep", "hag", "zec", "mal",
    "mat", "mrk", "luk", "jhn", "act", "rom", "1co", "2co", "gal", "eph",
    "php", "col", "1th", "2th", "1ti", "2ti", "tit", "phm", "heb", "jas",
    "1pe", "2pe", "1jn", "2jn", "3jn", "jud", "rev",
]


def write_translation(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def write_index(path: Path, translations: list[dict]) -> None:
    rows = [
        {
            "id": item["id"],
            "abbrev": item["abbrev"],
            "name": item["name"],
            "language": item["language"],
            "books": len(item["books"]),
        }
        for item in translations
    ]
    path.write_text(
        json.dumps({"schema": 2, "translations": rows}, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
