#!/usr/bin/env python3
"""Validate the committed translation files.

Catches the mistakes a USFM conversion makes: a book list that disagrees with
the chapter array, a chapter count that is off, a verse number that goes
backwards, an offset that points past the text, a span that is inverted.

Usage: python3 tools/check_data.py [data]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

# The Catholic canon. Chapter counts that differ by versification (Joel,
# Malachi, a few verse maxima) are not forced; the file's own count stands.
# Esther, Daniel and Baruch must still carry the Greek parts and the Letter.
REQUIRED = {
    "gen", "exo", "lev", "num", "deu", "jos", "jdg", "rut", "1sa", "2sa",
    "1ki", "2ki", "1ch", "2ch", "ezr", "neh", "tob", "jdt", "est", "1ma", "2ma",
    "job", "psa", "pro", "ecc", "sng", "wis", "sir", "isa", "jer", "lam", "bar",
    "ezk", "dan", "hos", "jol", "amo", "oba", "jon", "mic", "nam", "hab", "zep",
    "hag", "zec", "mal", "mat", "mrk", "luk", "jhn", "act", "rom", "1co", "2co",
    "gal", "eph", "php", "col", "1th", "2th", "1ti", "2ti", "tit", "phm", "heb",
    "jas", "1pe", "2pe", "1jn", "2jn", "3jn", "jud", "rev",
}
# Books this edition does not ship.
FORBIDDEN = {
    "1es", "2es", "estg", "lje", "s3y", "sus", "bel", "man", "3ma", "4ma",
    "ps151", "1en", "jub", "gth", "gmary", "gtruth", "apocjn", "gphil", "gjudas",
    "hyparch", "origin", "thunder", "dialsav", "gemypt",
}
# Minimum chapter counts, so a build that dropped the Greek parts fails.
AT_LEAST = {"tob": 14, "jdt": 16, "est": 16, "wis": 19, "sir": 51, "bar": 6,
            "1ma": 16, "2ma": 15, "dan": 14, "psa": 150}


def check(path: Path) -> list[str]:
    problems: list[str] = []
    data = json.loads(path.read_text(encoding="utf-8"))
    books = data.get("books") or []
    chapters = data.get("chapters") or []
    if data.get("schema") != 2:
        problems.append(f"{path.name}: schema is {data.get('schema')}, want 2")
    if not books:
        problems.append(f"{path.name}: no book list")
        return problems

    total = sum(book[3] for book in books)
    if total != len(chapters):
        problems.append(f"{path.name}: books claim {total} chapters, file has {len(chapters)}")

    chapter_at = 0
    for book in books:
        book_id, name, abbr, count, first, source = (list(book) + [""] * 6)[:6]
        if book_id in FORBIDDEN:
            problems.append(f"{path.name}: {book_id} is not in the Catholic canon")
        if book_id in AT_LEAST and count < AT_LEAST[book_id]:
            problems.append(f"{path.name}: {book_id} has {count} chapters, want at least {AT_LEAST[book_id]}")
        if not name or not abbr:
            problems.append(f"{path.name}: {book_id} has no name or abbreviation")
        for index in range(count):
            chapter = chapters[chapter_at + index]
            if not chapter:
                problems.append(f"{path.name}: {book_id} {first + index} is empty")
                continue
            expected = first + index
            numbers = [verse[0] for verse in chapter]
            if any(b <= a for a, b in zip(numbers, numbers[1:])):
                problems.append(f"{path.name}: {book_id} {expected} verse numbers repeat or go backwards")
            for verse in chapter:
                number, end, text, marks, spans = (list(verse) + [[], []])[:5]
                if not str(text).strip():
                    problems.append(f"{path.name}: {book_id} {expected}:{number} has no text")
                    continue
                if end < number:
                    problems.append(f"{path.name}: {book_id} {expected}:{number} ends at {end}")
                for mark in marks:
                    if not (0 <= mark[0] <= len(text)):
                        problems.append(f"{path.name}: {book_id} {expected}:{number} mark offset {mark[0]} outside text")
                for span in spans:
                    start, stop, style = span[:3]
                    if not (0 <= start <= stop <= len(text)):
                        problems.append(f"{path.name}: {book_id} {expected}:{number} span {start}-{stop} outside text")
                    if style > 6:
                        problems.append(f"{path.name}: {book_id} {expected}:{number} unknown style {style}")
                if "\\" in str(text) or "<" in str(text):
                    problems.append(f"{path.name}: {book_id} {expected}:{number} still contains markup")
        chapter_at += count

    if chapter_at != len(chapters):
        problems.append(f"{path.name}: book list walks {chapter_at} chapters, file has {len(chapters)}")
    ids = [book[0] for book in books]
    missing = sorted(REQUIRED - set(ids))
    if missing:
        problems.append(f"{path.name}: missing {', '.join(missing)}")
    if len(ids) != len(set(ids)):
        problems.append(f"{path.name}: duplicate book ids")
    return problems


def main() -> int:
    data_dir = Path(sys.argv[1] if len(sys.argv) > 1 else "data")
    failures = 0
    for path in sorted(data_dir.glob("*.json")):
        if path.name == "index.json":
            continue
        problems = check(path)
        if problems:
            failures += 1
            print(f"FAIL {path.name}")
            for problem in problems[:20]:
                print("  ", problem)
        else:
            data = json.loads(path.read_text(encoding="utf-8"))
            print(f"ok   {path.name:16} {len(data['books']):>3} books  "
                  f"{len(data['chapters']):>4} chapters  "
                  f"{sum(len(c) for c in data['chapters']):>5} verses")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
