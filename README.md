# Omarchy Bible

![The Bible panel on John 3](preview.png)

A Bible reader in the Omarchy bar, ported from [bible-rs](https://github.com/michaelshimeles/bible-rs). Click the book mark for a typeset reader; the panel holds nine public-domain translations and 80 books — the Protestant canon plus the deuterocanon and pseudepigrapha read in other traditions — live search, highlights, notes and bookmarks, opens full screen when you want the whole page, and turns the verse you are on into a shareable card. No network, no account, no copyrighted text.

## Install

```bash
omarchy plugin add https://github.com/sybil-solutions/omarchy-bible.git
omarchy plugin enable sero.bible --section right
```

For development, drop the checkout into `~/.config/omarchy/plugins/sero.bible`, run `omarchy-shell shell rescanPlugins`, then enable it. Saving any file reloads the plugin.

### Hotkey

The panel toggles from the bar widget. Add a key in `~/.config/hypr/bindings.lua` if you want one:

```lua
o.bind("SUPER + CTRL + ALT + B", nil, "omarchy-shell shell toggle sero.bible")
```

The plugin registers the IPC target `sero.bible`, so `omarchy-shell shell toggle sero.bible` (and `summon` / `hide`) works.

## What it does

- **Reader** — verse-per-line typesetting with the verse number in the margin, section headings, poetry indents, words of Christ in white (press `r` for red letters), and the KJV's translator italics. Literata is bundled for Scripture; everything else follows the bar font.
- **Translations** — KJV, WEB, BSB, ASV, YLT, DBY and WBS, all public domain. KJVA carries the KJV with the 1611 Apocrypha; APOC adds 3 and 4 Maccabees, the Letter of Jeremiah, Psalm 151, 1 Enoch and Jubilees. Switching keeps your place.
- **Search** — `/` searches the whole Bible as you type. Every word must appear; `"exact phrase"` and `-excluded` work. Results show a snippet and jump to the verse.
- **Jump** — `g` accepts references with fuzzy book names: `jn 3:16`, `Rom 8`, `1co13`, even `revalation 21`.
- **Study** — six highlight colours, bookmarks, and a note per verse. Copy puts the verse and reference on the clipboard.
- **Activity** — a twenty-week reading grid with chapters, active days, streak and this week. Private: dates, chapter references and counts stay in a local file, with no network calls.
- **Share** — `i` opens a verse card: the passage typeset on a 900×1200 card with its reference and translation. Enter (or **Copy image**) puts the PNG on the clipboard to paste anywhere; `t` (or **Copy text**) copies the verse with its reference. Cards are drawn locally in `~/.cache/omarchy-bible/`, and nothing is uploaded.
- **Fullscreen** — `f` or the header button fills the screen (up to the bar); the reader remembers which size you left it in, and Esc returns to the card.
- **Passage of the day** — the first time the panel opens on a new local date it lands on a passage drawn for that date from the whole canon, and shows the verse in a card with its reference. The same day always gives the same passage, midnight gives a new one, and later opens that day go back to your own place.
- **Library** — every book the current translation carries, grouped as Old Testament, Deuterocanon, New Testament and Pseudepigrapha, with the books it does not carry shown as available in another translation.
- **Remembered** — translation, place, highlights, bookmarks, notes, red-letter choice, text size, card-or-fullscreen and the date of the day's passage live in `~/.local/state/omarchy/bible.json`.

## Scope

This is a companion panel, not a replacement for bible-rs. It keeps the reader, all nine bundled translations, search and the study marks. Parallel columns, compare view, licensed/online translation import, and JSON/Markdown export stay in the native app.

## Keys

| Key | Action |
| --- | --- |
| `j` / `k`, `↓` / `↑` | Next / previous verse |
| `h` / `l`, `←` / `→` | Previous / next chapter |
| `1`–`6` | Highlight the selected verse |
| `0` | Clear its highlight |
| `b` | Bookmark / unbookmark |
| `n` | Write a note |
| `y` | Copy verse with reference |
| `t` | Cycle translation |
| `s` | Reading activity dashboard |
| `f` | Fullscreen / back to the card |
| `i` | Share the selected verse as a card |
| `r` | Toggle red letters |
| `+` / `-` | Larger / smaller text |
| `g` | Jump to a reference |
| `c` | Book and chapter picker |
| `/` | Search |
| `Esc` | Back: fullscreen to the card, a mode to the reader, then close |
| `Enter` | In the share view, copy the card image |

Enter in the reader copies the selected verse. Middle-clicking the bar mark copies the current reference.

## Privacy

Reading activity is local only. `~/.local/state/omarchy/bible-activity.json` holds:

- local dates (`YYYY-MM-DD`)
- chapter references (`book:chapter`, no names or text)
- per-day counts and all-time chapter/book counts

It never records verse text, notes, searches, translation choices, account IDs, machine identifiers or IP addresses, and the plugin makes no network requests. Turn tracking off in the activity view, or set `DO_NOT_TRACK=1` in the shell environment. Existing history is kept.

## Remove

```bash
omarchy plugin remove sero.bible
```

The plugin writes only `~/.local/state/omarchy/bible.json`; remove that file too if you want to forget highlights, notes and bookmarks.

## Dependencies

None at runtime. Everything the panel reads is committed: the nine translation JSON files, Literata, and the QML. `python3` with `zstandard` plus `curl` are only needed to rebuild the text from bible-rs's `.bbl` sources.

## Data

`data/<id>.json` holds one translation: a `books` list (`[id, name, abbr, chapters, firstChapter, source]`) and a flat `chapters` array in that book order. The original seven 66-book translations come from bible-rs's pinned `.bbl` files via `tools/build_data.py`, which keeps the paragraph, poetry and character-span marks and rewrites byte offsets to QML string indices. The two extended translations come from `tools/build_extras.py`:

- **KJVA** — the eBible.org King James Version + Apocrypha USFM, with the bundled KJV text for the 66 shared books.
- **APOC** — 3 and 4 Maccabees, the Letter of Jeremiah and Psalm 151 from Brenton's Septuagint, plus 1 Enoch and Jubilees in R. H. Charles's 1913 translation. `tools/usfm.py` converts the USFM.

To refresh everything:

```bash
tools/fetch_sources.sh   # the seven bible-rs translations
tools/fetch_extras.sh    # KJVA, Brenton and Charles
```

The generated files are committed so installing the plugin needs no Python, Rust or network. See [LICENSES.md](LICENSES.md) for every translation notice and the Literata OFL.

## Canon

The panel knows 86 books. A translation carries only the books it actually prints, so the library is per-translation: 66 in the seven classic translations, 80 in KJVA, and 6 in APOC. Book ids are stable across translations (`tob`, `sir`, `1en`), which is what highlights, notes, bookmarks and reading history are keyed on, so switching translations keeps your place and your marks. Books a translation does not carry stay visible in the library with the translation that can open them.

## Layout

```
manifest.json      plugin manifest (bar-widget)
Panel.qml          bar mark + keyboard panel + reader/search/book picker
Model.js           canon table, reference parser, verse HTML, search
data/*.json        nine public-domain translations
fonts/             Literata (OFL)
tools/             source fetch and .bbl → JSON converter
```

## License

MIT for the plugin code. Scripture is public domain as stated in [LICENSES.md](LICENSES.md); Literata is OFL.
