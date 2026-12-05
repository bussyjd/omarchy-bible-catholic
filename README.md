# Omarchy Bible

![The Bible panel on John 3](preview.png)

A Bible reader in the Omarchy bar, ported from [bible-rs](https://github.com/michaelshimeles/bible-rs). Click the book mark for a typeset reader; the panel holds seven public-domain translations, live search, highlights, notes and bookmarks, opens full screen when you want the whole page, and turns the verse you are on into a shareable card. No network, no account, no copyrighted text.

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
- **Translations** — KJV, WEB, BSB, ASV, YLT, DBY and WBS, all public domain. Switching keeps your place.
- **Search** — `/` searches the whole Bible as you type. Every word must appear; `"exact phrase"` and `-excluded` work. Results show a snippet and jump to the verse.
- **Jump** — `g` accepts references with fuzzy book names: `jn 3:16`, `Rom 8`, `1co13`, even `revalation 21`.
- **Study** — six highlight colours, bookmarks, and a note per verse. Copy puts the verse and reference on the clipboard.
- **Activity** — a twenty-week reading grid with chapters, active days, streak and this week. Private: dates, chapter references and counts stay in a local file, with no network calls.
- **Share** — `i` opens a verse card: the passage typeset on a 900×1200 card with its reference and translation. Enter (or **Copy image**) puts the PNG on the clipboard to paste anywhere; `t` (or **Copy text**) copies the verse with its reference. Cards are drawn locally in `~/.cache/omarchy-bible/`, and nothing is uploaded.
- **Fullscreen** — `f` or the header button fills the screen (up to the bar); the reader remembers which size you left it in, and Esc returns to the card.
- **Passage of the day** — the first time the panel opens on a new local date it lands on a passage drawn for that date from the whole canon. The same day always gives the same passage, midnight gives a new one, and later opens that day go back to your own place.
- **Book picker** — click the chapter title for all 66 books and their chapters.
- **Remembered** — translation, place, highlights, bookmarks, notes, red-letter choice, text size, card-or-fullscreen and the date of the day's passage live in `~/.local/state/omarchy/bible.json`.

## Scope

This is a companion panel, not a replacement for bible-rs. It keeps the reader, all seven bundled translations, search and the study marks. Parallel columns, compare view, licensed/online translation import, and JSON/Markdown export stay in the native app.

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

None at runtime. Everything the panel reads is committed: the seven translation JSON files, Literata, and the QML. `python3` with `zstandard` plus `curl` are only needed to rebuild the text from bible-rs's `.bbl` sources.

## Data

`data/<id>.json` is generated from bible-rs's pinned `.bbl` files by `tools/build_data.py`. The converter keeps the `.bbl` structural marks and character spans, and rewrites byte offsets to QML string indices. To refresh:

```bash
tools/fetch_sources.sh
```

The generated files are committed so installing the plugin needs no Python, Rust or network. See [LICENSES.md](LICENSES.md) for every translation notice and the Literata OFL.

## Layout

```
manifest.json      plugin manifest (bar-widget)
Panel.qml          bar mark + keyboard panel + reader/search/book picker
Model.js           canon table, reference parser, verse HTML, search
data/*.json        seven public-domain translations
fonts/             Literata (OFL)
tools/             source fetch and .bbl → JSON converter
```

## License

MIT for the plugin code. Scripture is public domain as stated in [LICENSES.md](LICENSES.md); Literata is OFL.
