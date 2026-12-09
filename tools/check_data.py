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

# Chapter counts of the deuterocanon and pseudepigrapha, from the editions the
# panel ships. The 66-book counts are already asserted by the original build.
EXPECTED_CHAPTERS = {
    "1es": 9, "2es": 16, "tob": 14, "jdt": 16, "estg": 7, "wis": 19,
    "sir": 51, "bar": 6, "lje": 1, "s3y": 1, "sus": 1, "bel": 1,
    "man": 1, "1ma": 16, "2ma": 15, "3ma": 7, "4ma": 18, "ps151": 1,
    "1en": 108, "jub": 50,
}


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
        if EXPECTED_CHAPTERS.get(book_id, count) != count:
            problems.append(f"{path.name}: {book_id} has {count} chapters, want {EXPECTED_CHAPTERS[book_id]}")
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
                if "\\" in str(text):
                    problems.append(f"{path.name}: {book_id} {expected}:{number} still contains a USFM marker")
        chapter_at += count

    if chapter_at != len(chapters):
        problems.append(f"{path.name}: book list walks {chapter_at} chapters, file has {len(chapters)}")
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
