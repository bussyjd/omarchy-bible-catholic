const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const root = path.join(__dirname, "..");
const context = { console, JSON, Math, String, parseInt, Date, Array, Object };
vm.createContext(context);
vm.runInContext(fs.readFileSync(path.join(root, "Model.js"), "utf8"), context, { filename: "Model.js" });

function load(id) {
  return JSON.parse(fs.readFileSync(path.join(root, "data", `${id}.json`), "utf8"));
}

const drc = load("drc");
const crampon = load("crampon");
const torres = load("torres");
const options = { red: "#c95656", accent: "#e5c07b", redLetters: true };

function plain(value) { return JSON.parse(JSON.stringify(value)); }

function chapter(translation, book, number) {
  return context.chapterItems(translation, book, number, options);
}

test("the canon is the 73-book Catholic canon in Catholic order", () => {
  assert.equal(context.CANON.length, 73);
  const ids = plain(context.CANON.map((book) => book.id));
  assert.deepEqual(ids.slice(15, 22), ["neh", "tob", "jdt", "est", "1ma", "2ma", "job"]);
  assert.deepEqual(ids.slice(25, 32), ["sng", "wis", "sir", "isa", "jer", "lam", "bar"]);
  assert.equal(ids[32], "ezk");
  assert.equal(ids[ids.length - 1], "rev");
  assert.equal(context.canonBook("1en"), null);
  assert.equal(context.canonBook("gth"), null);
  assert.equal(context.canonBook("ps151"), null);
  assert.equal(context.canonBook("lje"), null);
  for (const translation of [drc, crampon, torres]) {
    assert.equal(context.bookList(translation).length, 73, translation.id);
    assert.equal(context.hasBook(translation, "tob"), true, translation.id);
    assert.equal(context.hasBook(translation, "bar"), true, translation.id);
    assert.ok(context.chapterCount(translation, "bar") >= 6, translation.id);
    assert.ok(context.chapterCount(translation, "est") >= 16, translation.id);
    assert.ok(context.chapterCount(translation, "dan") >= 14, translation.id);
  }
  assert.deepEqual(plain(context.languages()).map((language) => language.native), ["English", "Français", "Español"]);
  assert.deepEqual(plain(context.TRANSLATIONS).map((item) => item.id), ["drc", "crampon", "torres"]);
});

test("reference parser accepts the shapes the jump field promises", () => {
  const cases = [
    ["jn 3:16", "jhn", 3, 16],
    ["Rom 8", "rom", 8, 0],
    ["1co13", "1co", 13, 0],
    ["revalation 21", "rev", 21, 0],
    ["ps 23", "psa", 23, 0],
    ["song of solomon 2", "sng", 2, 0],
    ["1 john 4:8", "1jn", 4, 8],
    ["3:16", "jhn", 3, 16],
    ["tobit 6:3", "tob", 6, 3],
    ["ecclesiasticus 2", "sir", 2, 0],
    ["baruch 6:1", "bar", 6, 1],
    ["juan 3:16", "jhn", 3, 16],
  ];
  for (const [input, book, number, verse] of cases) {
    const parsed = context.parseReference(input, input === "3:16" ? "jhn" : "gen", drc);
    assert.ok(parsed, input);
    assert.equal(parsed.book, book, input);
    assert.equal(parsed.chapter, number, input);
    assert.equal(parsed.verse, verse, input);
  }
  assert.equal(context.parseReference("nonsense", "gen", drc), null);
});

test("John 3:16 is the Douay-Rheims wording", () => {
  const items = chapter(drc, "jhn", 3);
  const verse = items.find((item) => item.type === "verse" && item.number === 16);
  assert.match(verse.html, /For God so loved the world, as to give his only begotten Son/);
  assert.doesNotMatch(verse.text, /\\/);
});

test("a verse keeps its words when the markup is typeset", () => {
  const genesis = chapter(drc, "gen", 4);
  const verse = genesis.find((item) => item.type === "verse" && item.number === 9);
  assert.match(verse.text, /my brother’s keeper/);
  assert.doesNotMatch(verse.text, /\\/);
});

test("turning red letters off removes the font wrapper", () => {
  const items = context.chapterItems(drc, "jhn", 3, { ...options, redLetters: false });
  const verse = items.find((item) => item.type === "verse" && item.number === 16);
  assert.doesNotMatch(verse.html, /<font/);
});

test("chapter data keeps the Vulgate psalm text", () => {
  const psalm = chapter(drc, "psa", 22);
  assert.equal(psalm.filter((item) => item.type === "verse").length, 6);
  assert.match(psalm[0].text, /^A psalm for David\. The Lord ruleth me/);
  assert.equal(context.chapterLabel(drc, "psa", 22), "Psalm 22 (23)");
  assert.equal(context.chapterLabel(crampon, "psa", 23), "LES PSAUMES 23");
  assert.equal(context.chapterLabel(torres, "psa", 22), "Salmos 22 (23)");
});

test("the deuterocanon is part of each Catholic translation", () => {
  assert.match(context.plainText(context.verseData(drc, "tob", 1, 1)), /^Tobias of the tribe and city of Nephtali/);
  assert.match(context.plainText(context.verseData(drc, "sir", 1, 1)), /^All wisdom is from the Lord God/);
  assert.match(context.plainText(context.verseData(drc, "bar", 6, 1)), /^For the sins that you have committed before God/);
  assert.match(context.plainText(context.verseData(crampon, "bar", 6, 1)), /^À cause des péchés/);
  assert.match(context.plainText(context.verseData(torres, "bar", 6, 1)), /^Por los pecados/);
  assert.equal(context.chapterCount(drc, "est"), 16);
  assert.equal(context.chapterCount(drc, "dan"), 14);
  assert.equal(context.referenceLabel(drc, "jhn", 3, 16), "John 3:16");
});

test("books outside the Catholic canon are not registered", () => {
  for (const id of ["1en", "jub", "3ma", "4ma", "ps151", "gth", "estg", "lje"]) {
    assert.equal(context.canonBook(id), null, id);
  }
});

test("library groups are the Old and New Testaments", () => {
  const groups = context.libraryGroups(drc);
  assert.deepEqual(Array.from(groups, (group) => group.title), ["Old Testament", "New Testament"]);
  assert.equal(groups[0].books.length, 46);
  assert.equal(groups[1].books.length, 27);
  assert.equal(context.missingGroups(drc).length, 0);
  assert.equal(context.missingGroups(crampon).length, 0);
});

test("sequential navigation follows Catholic order", () => {
  assert.deepEqual(plain(context.nextChapter(drc, "neh", 13, 1)), { book: "tob", chapter: 1 });
  assert.deepEqual(plain(context.nextChapter(drc, "mal", 4, 1)), { book: "mat", chapter: 1 });
  assert.equal(context.nextBook(drc, "sng", 1), "wis");
  assert.equal(context.nextBook(drc, "lam", 1), "bar");
  assert.equal(context.nextBook(drc, "2ma", 1), "job");
  assert.equal(context.nextChapter(drc, "gen", 1, -1), null);
});

test("search requires every token and supports quoted phrases", () => {
  const index = context.buildSearchIndex(drc);
  const phrase = Array.from(context.search(index, '"The Lord ruleth me"', options, 10, drc), (hit) => hit.reference);
  assert.deepEqual(phrase, ["Psalm 22 (23):1"]);
  const every = context.search(index, "God so loved", options, 5, drc);
  assert.ok(every.some((hit) => hit.reference === "John 3:16"));
  assert.equal(context.search(index, "God so loved -world", options, 50, drc).some((hit) => hit.reference === "John 3:16"), false);
});

test("search reaches the deuterocanon", () => {
  const index = context.buildSearchIndex(drc);
  const hits = context.search(index, '"tribe and city of Nephtali"', options, 5, drc);
  assert.ok(hits.length > 0);
  assert.ok(hits.every((hit) => hit.reference.startsWith("Tobit")));
});

test("activity grid ends today, stays private and counts chapters per day", () => {
  const now = new Date(2026, 9, 20); // Tuesday
  const yesterday = new Date(2026, 9, 19);
  const activity = {
    days: {
      [context.dateKey(now)]: { c: 3, k: ["jhn:3", "jhn:4", "jhn:5"] },
      [context.dateKey(yesterday)]: { c: 1, k: ["psa:23"] }
    },
    seen: ["jhn:3", "jhn:4", "jhn:5", "psa:23"],
    books: ["jhn", "psa"]
  };
  const view = context.activityView(activity, now);
  assert.equal(view.cells.length, 135); // 19 full weeks + Monday + Tuesday
  assert.equal(view.cells[view.cells.length - 1], 4);
  assert.equal(view.labels[view.labels.length - 1], "Tue Oct 20  3 chapters");
  assert.equal(view.streak, 2);
  assert.equal(view.week, 4);
  assert.equal(view.chapters, 4);
  assert.equal(view.books, 2);
  assert.equal(view.activeDays, 2);
  assert.equal(view.since, "since Oct 19");
  assert.equal(view.empty, false);
});

test("an empty activity file produces a blank grid, not a broken one", () => {
  const view = context.activityView({ days: {}, seen: [], books: [] }, new Date(2026, 9, 20));
  assert.ok(view.cells.length > 0);
  assert.equal(view.chapters, 0);
  assert.equal(view.streak, 0);
  assert.equal(view.empty, true);
  assert.ok(view.cells.every((level) => level === 0));
});

test("the passage of the day is stable within a day and inside the translation", () => {
  for (const translation of [drc, crampon, torres]) {
    const first = context.dailyReference(translation, new Date(2026, 11, 5, 0, 5));
    const last = context.dailyReference(translation, new Date(2026, 11, 5, 23, 55));
    assert.deepEqual(plain(first), plain(last));
    const picks = new Set();
    for (let day = 1; day <= 31; day++) {
      const pick = context.dailyReference(translation, new Date(2026, 11, day));
      assert.ok(context.hasBook(translation, pick.book), `${translation.id}: ${pick.book}`);
      assert.ok(pick.chapter >= context.firstChapter(translation, pick.book));
      assert.ok(pick.chapter < context.firstChapter(translation, pick.book) + context.chapterCount(translation, pick.book));
      const verses = context.chapterVerses(translation, pick.book, pick.chapter);
      assert.ok(verses.some((verse) => verse[0] === pick.verse), `verse ${pick.verse} is not in the chapter`);
      picks.add(`${pick.book}:${pick.chapter}:${pick.verse}`);
    }
    assert.ok(picks.size > 24, `a month should not repeat: ${picks.size} distinct picks`);
  }
});

test("the daily reading names the passage and gives its text", () => {
  const reading = context.dailyReading(crampon, new Date(2026, 11, 9));
  assert.equal(reading.date, "2026-12-09");
  assert.ok(reading.text.length > 0);
  assert.ok(reading.reference.length > 0);
  assert.equal(reading.translation, "CRAMPON");
});

test("a new local date gives a new passage", () => {
  const a = context.dailyReference(drc, new Date(2026, 11, 5));
  const b = context.dailyReference(drc, new Date(2026, 11, 6));
  assert.notEqual(`${a.book}:${a.chapter}:${a.verse}`, `${b.book}:${b.chapter}:${b.verse}`);
});

test("saved state for a removed translation or book falls back to Douay-Rheims", () => {
  const kept = context.settleState({
    version: 2,
    translation: "kjv",
    last: { book: "jhn", chapter: 3, verse: 16 },
    highlights: { "jhn:3:16": 1, "1en:1:1": 2, "gth:1:1": 3 },
    bookmarks: { "tob:1:1": 1 },
    notes: { "ps151:1:1": "gone" },
    recent: [{ book: "1en", chapter: 1, verse: 1 }, { book: "mat", chapter: 1, verse: 1 }]
  });
  assert.equal(kept.translation, "drc");
  assert.equal(kept.last.book, "jhn");
  assert.equal(kept.last.verse, 16);
  assert.deepEqual(plain(kept.highlights), { "jhn:3:16": 1 });
  assert.deepEqual(plain(kept.bookmarks), { "tob:1:1": 1 });
  assert.deepEqual(plain(kept.notes), {});
  assert.deepEqual(plain(kept.recent.map((place) => place.book)), ["mat"]);

  const removedBook = context.settleState({
    version: 2,
    translation: "kjva",
    last: { book: "1en", chapter: 2, verse: 1 }
  });
  assert.equal(removedBook.translation, "drc");
  assert.deepEqual(plain(removedBook.last), { book: "jhn", chapter: 3, verse: 0 });

  const tobit = context.settleState({
    version: 2,
    translation: "apocrypha",
    last: { book: "tob", chapter: 1, verse: 1 }
  });
  assert.equal(tobit.translation, "drc");
  assert.equal(tobit.last.book, "tob");
});

test("a one-chapter book is cited by name and a number after it is a verse", () => {
  assert.equal(context.chapterLabel(drc, "jud", 1), "Jude");
  assert.equal(context.referenceLabel(drc, "jud", 1, 5), "Jude 5");
  const jude = context.parseReference("jude 5", "gen", drc);
  assert.deepEqual(plain(jude), { book: "jud", chapter: 1, verse: 5, end: 5 });
  const verseOnly = context.parseReference("12", "jud", drc);
  assert.deepEqual(plain(verseOnly), { book: "jud", chapter: 1, verse: 12, end: 12 });
  assert.equal(context.canonReference("jud", 1, 5), "Jude 5");
});

test("numbered state files migrate to book ids", () => {
  const saved = {
    version: 1,
    last: { book: 42, chapter: 3, verse: 16 },
    highlights: { "42:3:16": 2, "0:1:1": 1 },
    bookmarks: { "18:23:1": 1 },
    notes: { "65:21:4": "new heaven" }
  };
  const migrated = context.migrateState(saved);
  assert.equal(migrated.version, 2);
  assert.equal(migrated.last.book, "jhn");
  assert.deepEqual(plain(migrated.highlights), { "jhn:3:16": 2, "gen:1:1": 1 });
  assert.deepEqual(plain(migrated.bookmarks), { "psa:23:1": 1 });
  assert.deepEqual(plain(migrated.notes), { "rev:21:4": "new heaven" });
});

test("numbered reading history migrates too", () => {
  const activity = context.migrateActivity({
    version: 1,
    days: { "2026-12-09": { c: 2, k: ["42:3", "39:1"] } },
    seen: ["42:3", "39:1"],
    books: [42, 39]
  });
  assert.equal(activity.version, 2);
  assert.deepEqual(plain(activity.days["2026-12-09"].k), ["jhn:3", "mat:1"]);
  assert.deepEqual(plain(activity.seen), ["jhn:3", "mat:1"]);
  assert.deepEqual(plain(activity.books), ["jhn", "mat"]);
});

test("the daily file migrates a numeric book", () => {
  const daily = context.migrateDaily({ date: "2026-12-09", book: 42, chapter: 3, verse: 16 });
  assert.equal(daily.book, "jhn");
  assert.equal(daily.chapter, 3);
  assert.equal(daily.verse, 16);
  assert.deepEqual(plain(context.migrateDaily(null)), { date: "", book: "", chapter: 0, verse: 0 });
});

test("schema-2 state is not migrated twice", () => {
  const state = { version: 2, last: { book: "tob", chapter: 1 }, highlights: { "tob:1:1": 1 } };
  assert.equal(context.migrateState(state), state);
});

test("a chapter flows as the translators' blocks, a run for each verse in one", () => {
  const flow = context.chapterFlow(drc, "gen", 1, options);
  assert.equal(flow.verses, 31);
  assert.equal(flow.first, 1);
  assert.ok(flow.blocks.every((block) => block.type === "p"));
  const numbers = flow.blocks.flatMap((block) => block.runs.filter((run) => run.lead).map((run) => run.verse));
  assert.deepEqual(plain(numbers), Array.from({ length: 31 }, (_, index) => index + 1));
  assert.match(flow.blocks[0].runs[0].html, /In the beginning/);
});

test("poetry keeps its lines in the flow", () => {
  const flow = context.chapterFlow(drc, "psa", 22, options);
  assert.equal(flow.blocks[0].type, "q");
  assert.match(flow.blocks[0].runs[0].html, /The Lord ruleth me/);
});

test("the flow never changes the text", () => {
  const flow = context.chapterFlow(drc, "tob", 1, options);
  const text = flow.blocks.map((block) => block.runs.map((run) => run.html).join(" ")).join(" ");
  const source = context.chapterVerses(drc, "tob", 1).map((verse) => context.esc(verse[2].trim())).join(" ");
  assert.equal(text, source);
});

function flowStyle(extra) {
  return Object.assign({
    line: 32, gap: 10, gutter: 46, indent: 22, numberSize: 14, labelSize: 13, digit: 8, dash: 7, pixel: "data:,",
    number: "#999999", soft: "#aaaaaa", strong: "#ffffff", accent: "#ffcc00",
    iconFont: "Icons", bookmarkGlyph: "B", noteGlyph: "N", chapterHead: ""
  }, extra || {});
}

test("every chapter of every bundled canon sets each verse on a row of its own", () => {
  for (const translation of [drc, crampon, torres]) {
    for (const book of context.bookList(translation)) {
      for (let number = book.first; number < book.first + book.chapters; number++) {
        const flow = context.chapterFlow(translation, book.id, number, options);
        const page = context.flowHtml(flow, flowStyle());
        const verses = context.chapterVerses(translation, book.id, number);
        const where = `${translation.id} ${book.id} ${number}`;
        assert.deepEqual(plain(page.verses), verses.map((verse) => verse[0]), where);
        assert.equal(page.blocks.filter((block) => block.lead).length, verses.length, where);
        assert.equal(page.html.split(context.MARK_BLOCK).length - 1, page.blocks.length, where);
        assert.equal((page.html.match(/<p /g) || []).length, page.blocks.length, where);
      }
    }
  }
});

test("a verse is a block with its number hung in the gutter", () => {
  const flow = context.chapterFlow(drc, "jhn", 3, options);
  const page = context.flowHtml(flow, flowStyle({ highlights: { 16: "#333311" }, bookmarks: { 16: true }, notes: { 17: true } }));
  assert.equal(page.blocks.length, 36);
  assert.ok(page.blocks.every((block) => block.lead && !block.heading));
  assert.equal(page.blocks[0].margin, 0, "nothing above the first block");
  assert.ok(page.blocks.slice(1).every((block) => block.margin === 10), "the gap between two verses");
  assert.equal((page.html.match(/line-height:32px;-qt-line-height-type:fixed;/g) || []).length, 36);
  // The row starts at the gutter's left edge and the words 46px in: 46 - 9 (the
  // gap) - 16 (two figures) of padding, the number, and 9 more.
  assert.match(page.html, /margin-left:46px;text-indent:-46px;[^>]*">⁣<img [^>]*width="21"[^>]*\/><span style="font-size:14px;color:#ffcc00;">16<\/span><img [^>]*width="9"[^>]*\/><span style="background-color:#333311;">/);
  assert.match(page.html, /<img [^>]*width="29"[^>]*\/><span style="font-size:14px;color:#999999;">3<\/span>/);
  // A bookmark or a note is a small mark after the verse's last word.
  assert.match(page.html, /life everlasting\.(<\/font>)?<\/span><span style="font-family:'Icons';[^>]*>&nbsp;&nbsp;B<\/span><\/p>/);
  assert.match(page.html, /&nbsp;&nbsp;N<\/span><\/p>/);
  assert.ok(!page.html.includes("<br"), "rows are blocks, not line breaks");
});

test("a chapter heading is its own block above the verses", () => {
  const flow = context.chapterFlow(drc, "psa", 22, options);
  const page = context.flowHtml(flow, flowStyle({ chapterHead: "Psalm 22 (23)" }));
  assert.match(page.html, /^<p style="margin:0;margin-left:46px;[^>]*">⁣<span [^>]*>PSALM 22 \(23\)<\/span><\/p>/);
  assert.deepEqual(plain(page.blocks[0]), { margin: 0, heading: true, verse: 0, lead: false });
  assert.match(page.html, /The Lord ruleth me/);
});

test("pages break between verses, and a heading goes over with its verse", () => {
  const verse = (number, lead = true) => ({ margin: 10, heading: false, verse: number, lead });
  const heading = { margin: 20, heading: true, verse: 0, lead: false };
  // Three two-line verses of 32px lines: 64 + 10 + 64 + 10 + 64.
  let result = context.paginate([verse(1), verse(2), verse(3)], [2, 2, 2], 32, 150);
  assert.deepEqual(plain(result.tops), [0, 74, 148]);
  assert.deepEqual(plain(result.pages), [{ top: 0, bottom: 138, first: 0, last: 1 }, { top: 148, bottom: 212, first: 2, last: 2 }]);
  assert.deepEqual(plain(result.spans), { 1: [0, 0], 2: [1, 1], 3: [2, 2] });
  // The space above the verse that opens a page stays behind.
  assert.equal(result.pages[1].top, result.tops[2]);

  // A heading that would end a page is carried to the next with its verse.
  result = context.paginate([verse(1), heading, verse(2)], [3, 1, 2], 32, 160);
  assert.deepEqual(plain(result.pages.map((page) => [page.first, page.last])), [[0, 0], [1, 2]]);

  // The lines of one verse stay together, poetry included.
  result = context.paginate([verse(1), verse(2), verse(2, false), verse(2, false)], [2, 1, 1, 1], 32, 140);
  assert.deepEqual(plain(result.pages.map((page) => [page.first, page.last])), [[0, 0], [1, 3]]);
  assert.deepEqual(plain(result.spans[2]), [1, 3]);

  // A book's title takes room on the first page only.
  result = context.paginate([verse(1), verse(2), verse(3)], [2, 2, 2], 32, 300, 100);
  assert.deepEqual(plain(result.pages.map((page) => [page.first, page.last])), [[0, 0], [1, 2]]);

  // Only a verse taller than a page is broken, and then between two lines.
  result = context.paginate([verse(1), verse(2)], [9, 1], 32, 128);
  assert.deepEqual(plain(result.pages.map((page) => [page.top, page.bottom])), [[0, 128], [128, 256], [256, 330]]);
  assert.equal(result.pages[2].last, 1, "the next verse follows on the page the long one ends on");

  // A single short verse is one page.
  result = context.paginate([verse(1)], [1], 32, 500);
  assert.deepEqual(plain(result.pages), [{ top: 0, bottom: 32, first: 0, last: 0 }]);
});

test("the long psalm pages without splitting a verse", () => {
  const flow = context.chapterFlow(drc, "psa", 118, options);
  const page = context.flowHtml(flow, flowStyle({ chapterHead: "Psalm 118" }));
  assert.equal(page.verses.length, 176);
  const counts = page.blocks.map((block) => (block.heading ? 1 : 2));
  const result = context.paginate(page.blocks, counts, 32, 560, 420);
  assert.ok(result.pages.length > 10);
  for (const leaf of result.pages) {
    assert.ok(leaf.bottom - leaf.top <= 560);
    assert.ok(!page.blocks[leaf.last].heading, "no page ends on a heading");
    const next = page.blocks[leaf.last + 1];
    assert.ok(!next || next.lead || next.heading, "a page ends where a verse does");
  }
  assert.equal(result.pages[result.pages.length - 1].last, page.blocks.length - 1);
});

test("the library lists the whole canon", () => {
  const rows = context.libraryRows(drc, "");
  const groups = rows.filter((row) => row.type === "group");
  assert.deepEqual(plain(groups.map((row) => [row.title, row.count, row.total])), [
    ["Old Testament", 46, 46], ["New Testament", 27, 27],
  ]);
  assert.equal(rows.filter((row) => row.type === "book").length, 73);
  const tobit = rows.find((row) => row.id === "tob");
  assert.equal(tobit.available, true);
  assert.equal(rows.find((row) => row.id === "1en"), undefined);
  assert.equal(rows.find((row) => row.id === "jhn").available, true);
  const sections = rows.filter((row) => row.type === "section").map((row) => row.title);
  assert.deepEqual(plain(sections), ["Law", "History", "Wisdom", "Major prophets", "Minor prophets", "Gospels & Acts", "Letters", "Revelation"]);
});

test("the library filter narrows as it is typed and forgives a typo", () => {
  const ids = (query) => plain(context.libraryRows(drc, query).filter((row) => row.type === "book").map((row) => row.id));
  assert.deepEqual(ids("tob"), ["tob"]);
  assert.deepEqual(ids("cor"), ["1co", "2co"]);
  assert.deepEqual(ids("1co13"), ["1co"]);
  assert.deepEqual(ids("revalation 21"), ["rev"]);
  assert.deepEqual(ids("baruch"), ["bar"]);
  const john = context.libraryRows(drc, "jn 3:16").filter((row) => row.type === "book");
  assert.equal(john.slice().sort((a, b) => b.rank - a.rank)[0].id, "jhn");
  assert.deepEqual(ids("zzzzzz"), []);
  assert.ok(context.libraryRows(drc, "mac").every((row) => row.type !== "section"), "no section labels while filtering");
});

test("a book says where it sits in the canon", () => {
  assert.equal(context.bookContext("gen").label, "Old Testament · Law");
  assert.equal(context.bookContext("tob").label, "Old Testament · History");
  assert.equal(context.bookContext("wis").label, "Old Testament · Wisdom");
  assert.equal(context.bookContext("bar").label, "Old Testament · Major prophets");
  assert.equal(context.bookContext("act").label, "New Testament · Gospels & Acts");
  assert.equal(context.bookContext("1en").label, "");
  assert.equal(context.canonReference("psa", 23, 4), "Psalm 23:4");
  assert.equal(context.canonReference("tob", 6, 0), "Tobit 6");
});

test("cycling translations stays inside the three Catholic texts", () => {
  assert.equal(context.nextTranslationFor("drc", "jhn", 1), "crampon");
  assert.equal(context.nextTranslationFor("crampon", "jhn", 1), "torres");
  assert.equal(context.nextTranslationFor("torres", "jhn", 1), "drc");
  assert.equal(context.nextTranslationFor("drc", "jhn", -1), "torres");
  assert.equal(context.nextTranslationFor("drc", "tob", 1), "crampon");
  assert.equal(context.nextTranslationFor("drc", "1en", 1), "drc");
});

test("Psalm 150 stays the last psalm", () => {
  assert.equal(context.parseReference("ps 150", "gen", drc).book, "psa");
  assert.equal(context.parseReference("ps 150", "gen", drc).chapter, 150);
  assert.equal(context.parseReference("psalm 151", "gen", drc).chapter, 150);
});

test("another verse is a different passage, the same for every bar that rolls it", () => {
  const day = "2026-12-09";
  const today = context.dailyReference(drc, new Date(2026, 11, 9));
  const next = context.anotherReference(drc, day, 0, today);
  assert.ok(next);
  assert.equal(next.roll, 1);
  assert.notDeepEqual([next.book, next.chapter, next.verse], [today.book, today.chapter, today.verse]);
  assert.deepEqual(plain(context.rolledReference(drc, day, next.roll)), plain({ book: next.book, chapter: next.chapter, verse: next.verse, end: next.end }));
  assert.deepEqual(plain(context.rolledReference(drc, day, 0)), plain(today));
  const again = context.anotherReference(drc, day, next.roll, next);
  assert.equal(again.roll, 2);
  const reading = context.readingAt(drc, next, day);
  assert.equal(reading.date, day);
  assert.ok(reading.text.length > 20);
  assert.ok(reading.reference.startsWith(context.chapterLabel(drc, next.book, next.chapter) + ":" + next.verse));
  assert.ok(context.readingAt(drc, { book: "tob", chapter: 1, verse: 1 }, day).text.length > 10);
  assert.deepEqual(plain(context.dailyReading(drc, new Date(2026, 11, 9))), plain(context.readingAt(drc, today, day)));
});

test("French and Spanish names resolve, and English names still do", () => {
  assert.equal(context.translationLanguage("drc"), "en");
  assert.equal(context.translationLanguage("crampon"), "fr");
  assert.equal(context.translationLanguage("torres"), "es");
  assert.equal(context.isRtl("drc"), false);
  assert.deepEqual(plain(context.translationsIn("fr")).map((item) => item.id), ["crampon"]);
  assert.equal(context.bookName(torres, "jhn"), "Juan");
  assert.equal(context.referenceLabel(torres, "jhn", 3, 16), "Juan 3:16");
  assert.deepEqual(plain(context.parseReference("juan 3:16", "gen", torres)), { book: "jhn", chapter: 3, verse: 16, end: 16 });
  assert.deepEqual(plain(context.parseReference("jean 3:16", "gen", crampon)), { book: "jhn", chapter: 3, verse: 16, end: 16 });
  assert.deepEqual(plain(context.parseReference("john 3:16", "gen", crampon)), { book: "jhn", chapter: 3, verse: 16, end: 16 });
  assert.deepEqual(plain(context.parseReference("salmo 22:1", "gen", torres)), { book: "psa", chapter: 22, verse: 1, end: 1 });
  for (const data of [drc, crampon, torres]) {
    const verse = context.verseData(data, "jhn", 3, 16);
    assert.ok(verse && context.plainText(verse).length > 25, data.id);
  }
  const french = context.chapterItems(crampon, "jhn", 3, options);
  assert.ok(JSON.stringify(french).includes("Dieu a tellement aimé le monde"));
});
