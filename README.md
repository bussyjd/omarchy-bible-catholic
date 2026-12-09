# Catholic Bible

![The Bible panel on John 1](preview.png)

A Catholic Bible reader in the Omarchy bar. It is a Catholic edition of [Omarchy Bible](https://github.com/sybil-solutions/omarchy-bible) by 0xSero. Click the book mark for a typeset reader that turns pages instead of scrolling. The panel holds three public-domain Catholic translations — Douay-Rheims (the default), Bible Crampon 1923 and Torres Amat — and the 73-book Catholic canon, with Tobit, Judith, the Greek Esther, 1 and 2 Maccabees, Wisdom, Sirach and Baruch (the Letter of Jeremiah is Baruch 6) in Catholic order. It has a library, a verse of the day, live search, highlights, notes and bookmarks, opens full screen as a two-page spread, and turns the verse you are on into a shareable card. No network, no account.

## On the web

The same reader builds as a browser app from [`web/`](web/). `python3 tools/build_web.py` writes the site to `web/dist/` (the translation files split per book). This fork does not deploy that site. Nothing you read, mark or write leaves the device.

Its source is [`web/`](web/); it loads this plugin's own `Model.js` and `Emergence.js`. `python3 tools/build_web.py` writes the deployable site to `web/dist/` (the translation files split per book), which is served from the root of its own domain by Cloudflare Pages. Two tools draw what is committed under `web/` and are run again only when their sources change: `tools/subset_fonts.py` (Literata in unicode-range slices; needs `fonttools` and `brotli`) and `tools/build_pwa_assets.py` (icons, shortcut icons and iOS startup images; needs `rsvg-convert`).

## Install

```bash
omarchy plugin add https://github.com/bussyjd/omarchy-bible-catholic.git
omarchy plugin enable catholic.bible --section right
```

For development, drop the checkout into `~/.config/omarchy/plugins/catholic.bible`, run `omarchy-shell shell rescanPlugins`, then enable it. Saving any file reloads the plugin.

### Hotkey

The panel toggles from the bar widget. Add a key in `~/.config/hypr/bindings.lua` if you want one:

```lua
o.bind("SUPER + CTRL + ALT + B", nil, "omarchy-shell shell toggle catholic.bible")
```

The plugin registers the IPC target `catholic.bible`, so `omarchy-shell shell toggle catholic.bible` (and `summon` / `hide`) works. The id is not `sero.bible`, so it can sit beside the upstream plugin.

## What it does

- **Pages** — a chapter is set as pages, not a scroll. Each verse starts on its own row with its number hung in the margin, a little air between verses, section headings, poetry indents with turnover lines, and the words of Christ in red when the source marks them and you press `r`. Scripture is set a step dimmer than the titles, numbers and controls around it, at a 1.6 line height. A page never breaks inside a verse. The folio under the text says where you are (`3 / 6`), and the last page turn carries on into the next chapter. Literata is bundled for Scripture; everything else follows the bar font and the theme's colours.
- **Library** — `c`, or a click on the title. The 73 books under Old Testament and New Testament, in Catholic order, with a chapter grid beside it and a *Continue reading* list of the places you were last on top. Type to filter (`tob`, `1 cor`), or type a reference (`jn 3:16`) and press Enter.
- **Translations** — Douay-Rheims (DRC, the default), Bible Crampon 1923 and Torres Amat, all public domain. `t` goes to the next one in the language being read, `T` or the header pill lists them. Switching keeps the book, chapter and verse.
- **Languages** — English, Français and Español, one translation each. The header pill, or `L`, opens the list; choosing one opens it at the same book, chapter and verse. Douay-Rheims and Torres Amat keep Vulgate psalm numbers (Psalm 22 is the shepherd psalm, labelled with the Hebrew number in parentheses). Crampon’s Catholic2 text uses the Hebrew psalm numbers.
- **Verse of the day** — the first time the panel opens on a new local date it opens on a splash: the verse set large with its reference, the translation and the date, a slow simulation (fireflies, a flock, or motes of dust; `←` `→` or `1`–`3` change it) in the theme's colours behind, and **Enter** (`↵`), **Read in context** (`c`) and **Another verse** (`a`). The simulation only runs while the splash is on show, and is a single still frame when animations are turned off. It never moves your place: dismissing it leaves you where you stopped reading, and only *Read in context* goes to the passage (Backspace comes back). The same day always gives the same verse; *Another verse* draws a new one and that choice is kept for the day. The star in the header, or `d`, shows it again at any time.
- **Search** — `/` searches the whole translation as you type, or only the open book (Tab). Every word must appear; `"exact phrase"` and `-excluded` work. Results show a snippet and jump to the verse.
- **Jump** — `g` accepts references with fuzzy book names: `jn 3:16`, `Rom 8`, `1co13`, even `revalation 21`. Backspace returns to where you were.
- **Study** — six highlight colours, bookmarks, and a note per verse. Copy puts the verse and reference on the clipboard.
- **Activity** — a twenty-week reading grid with chapters, active days, streak and this week. Private: dates, chapter references and counts stay in a local file, with no network calls.
- **Share** — `i` opens a verse card: the passage typeset on a 900×1200 card with its reference and translation. Enter (or **Copy image**) puts the PNG on the clipboard to paste anywhere; `t` (or **Copy text**) copies the verse with its reference. Cards are drawn locally in `~/.cache/omarchy-catholic-bible/`, and nothing is uploaded.
- **Full screen** — `f` or the header button fills the screen (up to the bar) and, when it is wide enough, opens the chapter as a two-page spread. The reader remembers which size you left it in.
- **Never in the way** — the top right of the header always has a minimize button that hides the panel at once; the bar mark brings it back as you left it. In full screen there are two more: back to the card, and close (which also comes back as the card). Esc steps back one thing at a time and then closes.
- **Remembered** — translation, place, highlights, bookmarks, notes, red-letter choice, text size, recent books and card-or-full-screen live in `~/.local/state/omarchy/catholic.bible/bible.json`; the day's verse in `bible-daily.json` beside it. Nothing is written until the panel has been opened.

## Scope

This is the Catholic edition of 0xSero’s reader. It keeps the pages, library, search, verse of the day, highlights, notes, bookmarks, share cards and full screen, for the three translations above.

## Keys

`?` shows these in the panel.

| Key | Action |
| --- | --- |
| `Space`, `→`, `l`, `PgDn` | Next page; from the last page, the next chapter |
| `Shift+Space`, `←`, `h`, `PgUp` | Previous page; from the first page, the end of the previous chapter |
| `Home` / `End` | First / last page of the chapter |
| `[` / `]` | Previous / next chapter |
| `{` / `}` | Previous / next book |
| `j` / `k`, `↓` / `↑` | Next / previous verse (the page follows) |
| `1`–`6` | Highlight the selected verse |
| `0` | Clear its highlight |
| `b` | Bookmark / unbookmark |
| `n` | Write a note |
| `y`, `Enter` | Copy verse with reference |
| `i` | Share the selected verse as a card |
| `c` | Library: books and chapters |
| `g` | Go to a reference |
| `/` | Search |
| `d` | Verse of the day |
| `Backspace` | Back to where you were before a jump |
| `t` / `T` | Next translation / list of translations |
| `L` | Language |
| `r` | Toggle red letters |
| `+` / `-` | Larger / smaller text |
| `s` | Reading activity |
| `f` | Full screen / back to the card |
| `?` | Keys |
| `Esc` | Back one step: a note, a menu, a view, full screen to the card, then close |

On the verse-of-the-day card, Enter reads the verse in context, `a` draws another and Esc dismisses it. In the share view, Enter copies the card image and `t` its text.

With the mouse: the wheel and the page edges turn pages, a click selects a verse (and brings up the highlighters, bookmark, note, copy and share), a double click copies it, and the links in the footer go to the previous and next chapter. Middle-clicking the bar mark copies the current reference.

## Privacy

Reading activity is local only. `~/.local/state/omarchy/bible-activity.json` holds:

- local dates (`YYYY-MM-DD`)
- chapter references (`book:chapter`, no names or text)
- per-day counts and all-time chapter/book counts

It never records verse text, notes, searches, translation choices, account IDs, machine identifiers or IP addresses, and the plugin makes no network requests. Turn tracking off in the activity view, or set `DO_NOT_TRACK=1` in the shell environment. Existing history is kept.

## Remove

```bash
omarchy plugin remove catholic.bible
```

The plugin writes only `bible.json`, `bible-activity.json` and `bible-daily.json` in `~/.local/state/omarchy/catholic.bible/`, and share cards in `~/.cache/omarchy-catholic-bible/`. Both directories are private to you (mode 0700, files 0600). On first start, if this directory is empty, state is copied from the upstream plugin at `~/.local/state/omarchy/sero.bible/` (or from the loose files an older build left in `~/.local/state/omarchy/`). A saved translation or book this edition does not carry — KJV, 1 Enoch, a Gnostic text — opens Douay-Rheims instead, at the same Catholic book when that book exists, and at John 3 otherwise. Remove those directories too if you want to forget highlights, notes, bookmarks and reading history.

## Dependencies

None at runtime. Everything the panel reads is committed: the three translation JSON files, Literata, and the QML. `curl`, `python3` and `pysword==0.2.8` are only needed to rebuild the text.

## Data

`data/<id>.json` holds one translation: a `books` list (`[id, name, abbr, chapters, firstChapter, source]`) and a flat `chapters` array in that book order. The words are not edited by hand. Footnotes and cross references are dropped; verse text is whatever the source published.

- **DRC** — eBible.org `engDRA` USFM (Douay-Rheims 1899), read by `tools/usfm.py` and assembled in Catholic order by `tools/build_drc.py`. Greek Esther and Greek Daniel stay inside Esther and Daniel. Baruch 6 is the Letter of Jeremiah.
- **CRAMPON** — CrossWire SWORD module `FreCrampon` (Catholic2), exported with pysword and parsed as OSIS by `tools/build_sword.py`.
- **TORRES** — CrossWire SWORD module `SpaTorresAmat1884` (Vulg), the same way.

Each download is pinned by URL and SHA-256 in `tools/fetch_catholic.sh`. To refresh:

```bash
python3 -m pip install --user pysword==0.2.8
tools/fetch_catholic.sh
```

The generated files are committed so installing the plugin needs no Python or network. See [LICENSES.md](LICENSES.md) for every translation notice and the Literata OFL.

## Canon

The panel knows the 73 books of the Catholic canon, in Catholic order. Book ids are stable across the three translations (`tob`, `sir`, `bar`), which is what highlights, notes, bookmarks and reading history are keyed on, so switching translations keeps your place and your marks. Each source keeps its own chapter and verse numbers, including Vulgate psalm numbers in Douay-Rheims and Torres Amat. The Hebrew number is shown in parentheses on those psalms; the stored text is not renumbered.

## Layout

```
manifest.json        plugin manifest (bar-widget)
ReaderPanel.qml      bar mark, panel, state files, keys: the one reader
Pages.qml            a chapter set as pages: rows, page breaks, spread, selection
Library.qml          books by canon section, filter, chapter grid, recents
Splash.qml           verse of the day: the words, the veil, the way in
Emergence.qml        the field behind it, one item a point
Emergence.js         its simulations: fireflies, flocking, motes
Daystar.qml          the mark of the verse of the day
SearchView.qml       search
ActivityView.qml     reading activity and the tracking switch
ShareView.qml        verse card preview; ShareCard.qml is the card that is saved
KeysView.qml         the key table
TranslationMenu.qml  translation list
Theme.qml            tones mixed from the bar's theme
Caps.qml, Pill.qml   small-caps label and header pill
Model.js             canon, reference parser, chapter flow and pagination, library rows, search, state migration
spacer.png           one transparent pixel that pads the verse-number column
data/*.json          DRC, Crampon and Torres Amat, all public domain
fonts/               Literata (OFL)
test/                node --test test/
tools/               pinned fetch, USFM and SWORD/OSIS → JSON
```

## License

MIT for the plugin code. Scripture is public domain as stated in [LICENSES.md](LICENSES.md); Literata is OFL.
