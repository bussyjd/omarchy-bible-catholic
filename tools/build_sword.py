#!/usr/bin/env python3
"""Build a Catholic translation from a CrossWire SWORD module.

pysword (the maintained Python reader of SWORD modules) reads the zText
module. Each verse's OSIS is then parsed by tools/osis.py. Words are not
edited. Preverse milestones that a module record failed to split into index
entries are placed in the following empty verse slots of the versification
the module itself declares (Catholic2 or Vulg). That puts text on the verse
the markup already marked, and leaves every other verse number as the module
indexed it.

Usage:
    python3 tools/build_sword.py .sources/sword/FreCrampon FreCrampon data
    python3 tools/build_sword.py .sources/sword/SpaTorresAmat1884 SpaTorresAmat1884 data

The module directory is the raw zip extracted so that ``mods.d`` and
``modules/`` sit inside it. The second argument is the module's conf key.
"""
from __future__ import annotations

import sys
from pathlib import Path

from catholic import BOOKS, write_translation
from osis import book_title, content_segments, heading_marks, merge_segments

# id, module key, abbreviation, English name, language, native language name,
# psalm numbering ("vulgate" or ""), licence, copyright, source line.
# Library names for a module that does not publish its own book titles.
NAV_NAMES = {
    "es": {
        "gen": ("Génesis", "Gn"), "exo": ("Éxodo", "Ex"), "lev": ("Levítico", "Lv"),
        "num": ("Números", "Nm"), "deu": ("Deuteronomio", "Dt"), "jos": ("Josué", "Jos"),
        "jdg": ("Jueces", "Jue"), "rut": ("Rut", "Rut"), "1sa": ("1 Samuel", "1 Sam"),
        "2sa": ("2 Samuel", "2 Sam"), "1ki": ("1 Reyes", "1 Re"), "2ki": ("2 Reyes", "2 Re"),
        "1ch": ("1 Crónicas", "1 Cr"), "2ch": ("2 Crónicas", "2 Cr"), "ezr": ("Esdras", "Esd"),
        "neh": ("Nehemías", "Ne"), "tob": ("Tobías", "Tob"), "jdt": ("Judit", "Jdt"),
        "est": ("Ester", "Est"), "1ma": ("1 Macabeos", "1 Mac"), "2ma": ("2 Macabeos", "2 Mac"),
        "job": ("Job", "Job"), "psa": ("Salmos", "Sal"), "pro": ("Proverbios", "Pr"),
        "ecc": ("Eclesiastés", "Ecl"), "sng": ("Cantar de los Cantares", "Cant"),
        "wis": ("Sabiduría", "Sab"), "sir": ("Eclesiástico", "Eclo"), "isa": ("Isaías", "Is"),
        "jer": ("Jeremías", "Jr"), "lam": ("Lamentaciones", "Lam"), "bar": ("Baruc", "Bar"),
        "ezk": ("Ezequiel", "Ez"), "dan": ("Daniel", "Dn"), "hos": ("Oseas", "Os"),
        "jol": ("Joel", "Jl"), "amo": ("Amós", "Am"), "oba": ("Abdías", "Abd"),
        "jon": ("Jonás", "Jon"), "mic": ("Miqueas", "Mi"), "nam": ("Nahúm", "Na"),
        "hab": ("Habacuc", "Hab"), "zep": ("Sofonías", "Sof"), "hag": ("Ageo", "Ag"),
        "zec": ("Zacarías", "Zac"), "mal": ("Malaquías", "Mal"), "mat": ("Mateo", "Mt"),
        "mrk": ("Marcos", "Mc"), "luk": ("Lucas", "Lc"), "jhn": ("Juan", "Jn"),
        "act": ("Hechos", "Hch"), "rom": ("Romanos", "Rom"), "1co": ("1 Corintios", "1 Cor"),
        "2co": ("2 Corintios", "2 Cor"), "gal": ("Gálatas", "Gál"), "eph": ("Efesios", "Ef"),
        "php": ("Filipenses", "Flp"), "col": ("Colosenses", "Col"),
        "1th": ("1 Tesalonicenses", "1 Tes"), "2th": ("2 Tesalonicenses", "2 Tes"),
        "1ti": ("1 Timoteo", "1 Tim"), "2ti": ("2 Timoteo", "2 Tim"), "tit": ("Tito", "Tit"),
        "phm": ("Filemón", "Flm"), "heb": ("Hebreos", "Heb"), "jas": ("Santiago", "Sant"),
        "1pe": ("1 Pedro", "1 Pe"), "2pe": ("2 Pedro", "2 Pe"), "1jn": ("1 Juan", "1 Jn"),
        "2jn": ("2 Juan", "2 Jn"), "3jn": ("3 Juan", "3 Jn"), "jud": ("Judas", "Jud"),
        "rev": ("Apocalipsis", "Ap"),
    },
}

MODULES = {
    "FreCrampon": (
        "crampon", "CRAMPON", "Bible Crampon 1923", "fr", "French", "Français", "",
        "Public domain",
        "La Bible Augustin Crampon 1923. Traduction catholique du chanoine Augustin Crampon. Public domain.",
        "CrossWire SWORD module FreCrampon (Catholic2 versification)",
    ),
    "SpaTorresAmat1884": (
        "torres", "TORRES", "Torres Amat", "es", "Spanish", "Español", "vulgate",
        "Public domain",
        "La Sagrada Biblia, traducida por Félix Torres Amat. Edición de Barcelona, Montaner y Simón, 1883–1884. Public domain.",
        "CrossWire SWORD module SpaTorresAmat1884 (Vulg versification)",
    ),
}


def load_bible(module_dir: Path, key: str):
    try:
        from pysword.modules import SwordModules
    except ImportError as error:
        raise SystemExit(
            "pysword is required to read SWORD modules. "
            "Install the pinned build dependency: python3 -m pip install --user pysword==0.2.8"
        ) from error
    modules = SwordModules(str(module_dir))
    found = modules.parse_modules()
    if key not in found:
        raise SystemExit(f"{module_dir}: module {key} not found (have {', '.join(found)})")
    bible = modules.get_bible_from_module(key)
    # Touch a testament so the files are open for heading reads.
    bible.get(books="Gen", chapters=1, verses=1, clean=False)
    return bible


def heading_index(bible, osis: str, chapter: int) -> int:
    """Index of the chapter-heading slot, which sits just before verse 1."""
    structure = bible.get_structure()
    _testament, book = structure.find_book(osis)
    offset = structure._book_offset(book.name)
    return offset + book.chapter_offset(chapter - 1) - 1


def book_heading_index(bible, osis: str) -> int:
    structure = bible.get_structure()
    _testament, book = structure.find_book(osis)
    return structure._book_offset(book.name)


def read_index(bible, osis: str, index: int) -> str:
    testament, _book = bible.get_structure().find_book(osis)
    return bible._text_for_index(testament, index) or ""


def layout(rows: list[list[list[str]]]) -> list[list[list[str] | None]]:
    """Place milestone segments onto the versification grid.

    ``rows[chapter][verse]`` is the list of content segments in that indexed
    verse (empty when the module left the slot blank). The first segment stays
    on that verse. Further segments fill the following blank slots. When a
    chapter's last verse holds exactly as many extra segments as the next
    chapter has verses, and the chapter after that is blank, the next
    chapter's indexed text belongs one chapter later: that is how FreCrampon's
    Baruch keeps the nine verses of Baruch 5 inside Baruch 4:37 and the Letter
    of Jeremiah in the chapter the Catholic2 versification calls Baruch 6.
    """
    placed: list[list[list[str] | None]] = [[None for _verse in row] for row in rows]
    shifts = []
    for chapter, row in enumerate(rows):
        for verse, segments in enumerate(row):
            if placed[chapter][verse] is not None or not segments:
                continue
            placed[chapter][verse] = [segments[0]]
            extras = segments[1:]
            if not extras:
                continue
            slots = []
            for pos in _following(rows, chapter, verse):
                later_chapter, later_verse = pos
                if placed[later_chapter][later_verse] is not None or rows[later_chapter][later_verse]:
                    break
                slots.append(pos)
            if len(slots) >= len(extras):
                for extra, pos in zip(extras, slots):
                    placed[pos[0]][pos[1]] = [extra]
                continue
            if _shift_letter(rows, placed, chapter, verse, extras):
                shifts.append((chapter + 1, len(extras)))
                continue
            placed[chapter][verse] = segments
    return placed, shifts


def _following(rows, chapter, verse):
    verse += 1
    while chapter < len(rows):
        while verse < len(rows[chapter]):
            yield chapter, verse
            verse += 1
        chapter += 1
        verse = 0


def _shift_letter(rows, placed, chapter, verse, extras) -> bool:
    """Move a whole following chapter forward when this verse holds it."""
    if verse != len(rows[chapter]) - 1:
        return False
    nxt = chapter + 1
    dest = chapter + 2
    if nxt >= len(rows) or dest >= len(rows):
        return False
    if len(extras) != len(rows[nxt]) or not all(rows[nxt]):
        return False
    if len(rows[dest]) < len(rows[nxt]):
        return False
    if any(rows[dest][index] or placed[dest][index] is not None for index in range(len(rows[nxt]))):
        return False
    for index, segments in enumerate(rows[nxt]):
        placed[dest][index] = list(segments)
    for index, extra in enumerate(extras):
        placed[nxt][index] = [extra]
    return True


def build(module_dir: Path, key: str) -> dict:
    meta = MODULES[key]
    tid, abbrev, name, lang, lang_en, lang_own, psalms, licence, copyright_line, source = meta
    bible = load_bible(module_dir, key)
    structure = bible.get_structure()
    books = []
    chapters = []
    for book_id, english, english_abbr, _usfm, osis, _group, _count in BOOKS:
        try:
            _testament, sword_book = structure.find_book(osis)
        except ValueError as error:
            raise SystemExit(f"{key}: {error}") from error
        lengths = list(sword_book.chapter_lengths)
        name_raw = read_index(bible, osis, book_heading_index(bible, osis))
        own_name, own_abbr = book_title(name_raw)
        if not own_name:
            # This module's headings carry no book titles. The names below are
            # the ordinary names of the Catholic books in that language, for
            # the library and the jump field. They are not verse text.
            own_name, own_abbr = NAV_NAMES.get(lang, {}).get(book_id, (english, english_abbr))
        rows = []
        for number, count in enumerate(lengths, start=1):
            verse_row = []
            for verse in range(1, count + 1):
                raw = bible.get(books=osis, chapters=number, verses=verse, clean=False) or ""
                verse_row.append(content_segments(raw))
            rows.append(verse_row)
        placed, shifts = layout(rows)
        for chapter_no, count in shifts:
            print(f"  {tid}: {book_id} chapter {chapter_no} kept {count} milestone verses on the module's versification grid")
        last = 0
        for number, row in enumerate(placed, start=1):
            if any(row):
                last = number
        if not last:
            raise SystemExit(f"{key}: no verses for {osis}")
        built_chapters = []
        for number, row in enumerate(placed[:last], start=1):
            verses = []
            headings = heading_marks(read_index(bible, osis, heading_index(bible, osis, number)))
            heading_done = False
            for verse_index, segments in enumerate(row, start=1):
                if not segments:
                    continue
                text, marks, spans = merge_segments(segments)
                if not text:
                    continue
                if headings and not heading_done:
                    marks = headings + marks
                    heading_done = True
                verses.append([verse_index, verse_index, text, marks, spans])
            if not verses:
                raise SystemExit(f"{key}: {osis} chapter {number} has no verses")
            built_chapters.append(verses)
        books.append([book_id, own_name, own_abbr, len(built_chapters), 1, ""])
        chapters.extend(built_chapters)
    data = {
        "schema": 2,
        "id": tid,
        "abbrev": abbrev,
        "name": name,
        "language": lang,
        "languageName": lang_en,
        "languageNative": lang_own,
        "direction": "ltr",
        "license": licence,
        "copyright": copyright_line,
        "source": source,
        "books": books,
        "chapters": chapters,
    }
    if psalms:
        data["psalms"] = psalms
    return data


def main() -> int:
    if len(sys.argv) != 4:
        print(__doc__)
        return 2
    module_dir, key, out_dir = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
    if key not in MODULES:
        raise SystemExit(f"unknown module {key}; expected one of {', '.join(MODULES)}")
    data = build(module_dir, key)
    out = out_dir / f"{data['id']}.json"
    write_translation(out, data)
    verses = sum(len(chapter) for chapter in data["chapters"])
    print(f"{out.name:12} {len(data['books']):>3} books  {len(data['chapters']):>4} chapters  {verses:>6} verses")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
