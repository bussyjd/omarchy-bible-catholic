#!/usr/bin/env python3
"""Turn the gnostic-gospels reading edition into the panel's data format.

Source: https://github.com/sybil-solutions/gnostic-gospels (wiki text, which is
the same text as the PDFs). Each text becomes one book of one chapter:

  - Thomas and Philip keep their numbered sayings as verses.
  - The Apocryphon of John keeps its numbered sections as verses; the
    paragraphs inside a section stay paragraphs (a paragraph mark inside the
    verse), so a citation matches the usual section numbers.
  - Mary and Judas keep their manuscript page numbers as headings, with a
    paragraph to a verse.
  - The continuous texts (Truth, Hypostasis, Origin, Dialogue, Egyptians) use
    a paragraph to a verse, as the sources have no internal numbering.
  - Thunder keeps its stanza to a verse and its line breaks as poetry marks.

Usage:
    python3 tools/build_gnostic.py .sources/gnostic-wiki data
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

# Reading order, and the label shown as the book's source in the library.
TEXTS = [
    ("Gospel of Thomas.md", "gth", "Gospel of Thomas", "Thom", "sayings",
     "Thomas O. Lambdin (1959) · Nag Hammadi II,2"),
    ("Gospel of Mary.md", "gmary", "Gospel of Mary", "Mary", "pages",
     "Mark M. Mattison (public domain) · Berlin Codex 8502"),
    ("Gospel of Truth.md", "gtruth", "Gospel of Truth", "Truth", "flow",
     "Harold W. Attridge & George W. MacRae · Nag Hammadi I,3"),
    ("Apocryphon of John.md", "apocjn", "Apocryphon of John", "Ap. John", "sections",
     "Michael Waldstein & Frederik Wisse (long recension) · Nag Hammadi II,1"),
    ("Gospel of Philip.md", "gphil", "Gospel of Philip", "G.Phil", "sayings",
     "Wesley W. Isenberg · Nag Hammadi II,3"),
    ("Gospel of Judas.md", "gjudas", "Gospel of Judas", "Judas", "pages",
     "Mark M. Mattison (public domain) · Codex Tchacos"),
    ("Hypostasis of the Archons.md", "hyparch", "Hypostasis of the Archons", "Hyp. Arch.", "flow",
     "Bentley Layton · Nag Hammadi II,4"),
    ("On the Origin of the World.md", "origin", "On the Origin of the World", "Origin", "flow",
     "Hans-Gebhard Bethge & Bentley Layton · Nag Hammadi II,5"),
    ("Thunder Perfect Mind.md", "thunder", "The Thunder, Perfect Mind", "Thunder", "stanzas",
     "George W. MacRae · Nag Hammadi VI,2"),
    ("Dialogue of the Savior.md", "dialsav", "Dialogue of the Savior", "Dialogue", "flow",
     "Stephen Emmel · Nag Hammadi III,5"),
    ("Gospel of the Egyptians.md", "gemypt", "Gospel of the Egyptians", "Egyptians", "flow",
     "Alexander Böhlig & Frederik Wisse · Nag Hammadi III,2"),
]

ESCAPES = [("\\<", "<"), ("\\>", ">"), ("\\`", "`"), ("\\*", "*"), ("\\_", "_"),
           ("\\[", "["), ("\\]", "]"), ("\\ ", " "), ("\\\\", "\\")]


def body(text: str) -> str:
    """The reading text: after the front matter, before the PDF footer."""
    parts = text.split("\n---\n")
    if len(parts) >= 3:
        return parts[1].strip()
    if len(parts) == 2:
        return parts[1].strip()
    return text.strip()


def paragraphs(text: str) -> list[str]:
    out = []
    for block in re.split(r"\n\s*\n", text):
        block = block.strip()
        if not block or block == "---":
            continue
        if block.startswith("PDF:") or block.startswith("*Text:"):
            continue
        out.append(block)
    return out


def clean(text: str) -> str:
    # Two lacunae written back to back: one ellipsis reads better than "][".
    text = text.replace("[...\\]\\[...]", "[...]")
    for old, new in ESCAPES:
        text = text.replace(old, new)
    text = re.sub(r"[ \t]+$", "", text, flags=re.M)
    return re.sub(r"\s+", " ", text).strip()


def inline(text: str) -> tuple[str, list[list[int]]]:
    """Strip markdown emphasis, returning the text and style spans."""
    out: list[str] = []
    spans: list[list[int]] = []
    open_span: dict[int, int] = {}
    i = 0
    while i < len(text):
        if text.startswith("**", i):
            end = text.find("**", i + 2)
            if end > 0:
                spans.append([len(out), len(out), 5])
                segment = text[i + 2:end]
                start = len(out)
                out.extend(segment)
                spans[-1][1] = len(out)
                i = end + 2
                continue
        if text[i] == "*":
            end = text.find("*", i + 1)
            if end > 0:
                spans.append([len(out), len(out), 3])
                out.extend(text[i + 1:end])
                spans[-1][1] = len(out)
                i = end + 1
                continue
        out.append(text[i])
        i += 1
    plain = "".join(out)
    # Trim after marker removal and keep spans inside the text.
    lead = len(plain) - len(plain.lstrip())
    plain = plain.strip()
    fixed = []
    for start, stop, style in spans:
        start = min(max(0, start - lead), len(plain))
        stop = min(max(start, stop - lead), len(plain))
        if stop > start:
            fixed.append([start, stop, style])
    return plain, fixed


def verse(number: int, text: str, marks: list | None = None) -> list:
    plain, spans = inline(clean(text))
    return [number, number, plain, marks or [], spans]


def parse_sayings(text: str) -> list[list]:
    verses = []
    expected = 1
    for block in paragraphs(body(text)):
        match = re.match(r"^\*\*(\d+)\*\*\s*(.*)$", block, re.S)
        if not match:
            continue
        number = int(match.group(1))
        if number < expected:
            number = expected
        expected = number + 1
        verses.append(verse(number, match.group(2)))
    return verses


def parse_sections(text: str) -> list[list]:
    """Numbered sections whose internal paragraphs stay paragraphs."""
    sections: list[tuple[int, list[str]]] = []
    for block in paragraphs(body(text)):
        match = re.match(r"^\*\*(\d+)\*\*\s*(.*)$", block, re.S)
        if match:
            sections.append((int(match.group(1)), [match.group(2)]))
        elif sections:
            sections[-1][1].append(block)
        else:
            sections.append((len(sections) + 1, [block]))
    verses = []
    for number, blocks in sections:
        marks: list[list] = []
        joined = ""
        for index, block in enumerate(blocks):
            plain, _ = inline(clean(block))
            if index:
                marks.append([len(joined), 0, 0, ""])
                joined += " "
            joined += plain
        plain, spans = inline(joined)
        verses.append([number, number, plain, marks, spans])
    return verses


def parse_pages(text: str) -> list[list]:
    verses = []
    pending: list[list] = []
    number = 0
    for block in paragraphs(body(text)):
        match = re.match(r"^\*\*PAGE\s+(\d+)\*\*$", block)
        if match:
            pending.append([0, 7, 2, "PAGE " + match.group(1)])
            continue
        if block.startswith("*Pages 1 through 6 are missing.*"):
            pending.append([0, 7, 3, "Pages 1 through 6 are missing"])
            continue
        number += 1
        verses.append(verse(number, block, list(pending)))
        pending = []
    return verses


def parse_flow(text: str) -> list[list]:
    verses = []
    for index, block in enumerate(paragraphs(body(text))):
        verses.append(verse(index + 1, block))
    return verses


def parse_stanzas(text: str) -> list[list]:
    verses = []
    for index, block in enumerate(paragraphs(body(text))):
        lines = [clean(line) for line in block.splitlines() if clean(line)]
        marks: list[list] = []
        joined = ""
        for line_index, line in enumerate(lines):
            plain, _ = inline(line)
            if line_index:
                marks.append([len(joined), 2, 1, ""])
                joined += " "
            joined += plain
        plain, spans = inline(joined)
        verses.append([index + 1, index + 1, plain, marks, spans])
    return verses


PARSERS = {"sayings": parse_sayings, "sections": parse_sections,
           "pages": parse_pages, "flow": parse_flow, "stanzas": parse_stanzas}


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    src = Path(sys.argv[1])
    out_dir = Path(sys.argv[2])
    books = []
    chapters = []
    for filename, book_id, name, abbr, kind, source in TEXTS:
        path = src / filename
        if not path.exists():
            raise SystemExit(f"missing {path}; run tools/fetch_gnostic.sh")
        verses = PARSERS[kind](path.read_text(encoding="utf-8"))
        if not verses:
            raise SystemExit(f"no verses parsed from {path}")
        books.append([book_id, name, abbr, 1, 1, source])
        chapters.append(verses)
        print(f"{book_id:8} {len(verses):>4} verses  {sum(len(v[2].split()) for v in verses):>5} words  {name}")

    data = {
        "schema": 2,
        "id": "gnostic",
        "abbrev": "GNOS",
        "name": "Gnostic Gospels",
        "language": "en",
        "license": "Mixed; see LICENSES.md",
        "copyright": "Translations attributed in LICENSES.md",
        "books": books,
        "chapters": chapters,
    }
    out = out_dir / "gnostic.json"
    out.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"{out.name}: {len(books)} books, {sum(len(c) for c in chapters)} verses, "
          f"{out.stat().st_size / 1000:.0f} KB")

    index_path = out_dir / "index.json"
    index = {"schema": 2, "translations": []}
    if index_path.exists():
        try:
            index = json.loads(index_path.read_text(encoding="utf-8"))
        except ValueError:
            pass
    rows = [row for row in index.get("translations", []) if row.get("id") != "gnostic"]
    rows.append({"id": "gnostic", "abbrev": "GNOS", "name": data["name"], "books": len(books)})
    index = {"schema": 2, "translations": rows}
    index_path.write_text(json.dumps(index, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
