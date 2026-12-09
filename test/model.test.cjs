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

const kjv = load("kjv");
const kjva = load("kjva");
const apocrypha = load("apocrypha");
const options = { red: "#c95656", accent: "#e5c07b", redLetters: true };

function plain(value) { return JSON.parse(JSON.stringify(value)); }

function chapter(translation, book, number) {
  return context.chapterItems(translation, book, number, options);
}

test("the canon carries the deuterocanon and the pseudepigrapha", () => {
  assert.equal(context.CANON.length, 86);
  assert.ok(context.canonBook("tob"));
  assert.ok(context.canonBook("sir"));
  assert.ok(context.canonBook("1en"));
  assert.equal(context.bookList(kjv).length, 66);
  assert.equal(context.bookList(kjva).length, 80);
  assert.equal(context.bookList(apocrypha).length, 6);
  assert.equal(context.hasBook(kjva, "tob"), true);
  assert.equal(context.hasBook(kjv, "tob"), false);
  assert.equal(context.hasBook(apocrypha, "1en"), true);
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
    ["enoch 2", "1en", 2, 0],
    ["jubilees 50:1", "jub", 50, 1],
  ];
  for (const [input, book, number, verse] of cases) {
    const parsed = context.parseReference(input, input === "3:16" ? "jhn" : "gen", kjva);
    assert.ok(parsed, input);
    assert.equal(parsed.book, book, input);
    assert.equal(parsed.chapter, number, input);
    assert.equal(parsed.verse, verse, input);
  }
  assert.equal(context.parseReference("nonsense", "gen", kjva), null);
});

test("John 3:16 is typeset with words of Christ in the chosen red", () => {
  const items = chapter(kjv, "jhn", 3);
  const verse = items.find((item) => item.type === "verse" && item.number === 16);
  assert.match(verse.html, /^<font color="#c95656">/);
  assert.match(verse.html, /For God so loved the world/);
});

test("span offsets survive curly quotes (byte offsets were converted)", () => {
  const genesis = chapter(kjv, "gen", 4);
  const verse = genesis.find((item) => item.type === "verse" && item.number === 9);
  assert.match(verse.html, /<i>is<\/i> Abel/);
  assert.match(verse.html, /<i>Am<\/i> I my brother’s keeper/);
});

test("turning red letters off removes the font wrapper", () => {
  const items = context.chapterItems(kjv, "jhn", 3, { ...options, redLetters: false });
  const verse = items.find((item) => item.type === "verse" && item.number === 16);
  assert.doesNotMatch(verse.html, /<font/);
});

test("chapter data keeps poetry marks and headings out of the verse body", () => {
  const psalm = chapter(kjv, "psa", 23);
  assert.equal(psalm.filter((item) => item.type === "verse").length, 6);
  assert.equal(psalm[0].html, "The <span style=\"font-variant:small-caps\">LORD</span> <i>is</i> my shepherd; I shall not want.");
});

test("deuterocanon is typeset from the KJV Apocrypha", () => {
  const tobit = chapter(kjva, "tob", 1);
  assert.ok(tobit[0].text.startsWith("The book of the words of Tobit"));
  assert.equal(context.referenceLabel(kjva, "tob", 1, 2), "Tobit 1:2");
  // The Rest of Esther keeps its KJV chapter numbers.
  assert.equal(context.chapterCount(kjva, "estg"), 7);
  assert.equal(context.firstChapter(kjva, "estg"), 10);
  assert.equal(context.referenceLabel(kjva, "estg", 12, 1), "The Rest of Esther 12:1");
  assert.ok(context.chapterVerses(kjva, "estg", 12).length > 0);
  // KJVA carries the whole Bible, so the psalm-picker special case still works.
  assert.equal(context.chapterLabel(kjva, "psa", 23), "Psalm 23");
});

test("the extra collection has Maccabees, Psalm 151, Enoch and Jubilees", () => {
  assert.equal(context.chapterCount(apocrypha, "1en"), 108);
  assert.equal(context.chapterCount(apocrypha, "jub"), 50);
  assert.equal(context.chapterCount(apocrypha, "3ma"), 7);
  assert.equal(context.chapterCount(apocrypha, "4ma"), 18);
  assert.equal(context.chapterCount(apocrypha, "ps151"), 1);
  const psalm = chapter(apocrypha, "ps151", 1);
  assert.equal(psalm.filter((item) => item.type === "verse").length, 7);
  assert.match(psalm[0].text, /small among my brethren/);
  assert.match(chapter(apocrypha, "1en", 1)[0].text, /^The words of the blessing of Enoch/);
});

test("library groups only the books the translation carries", () => {
  const groups = context.libraryGroups(kjva);
  assert.deepEqual(Array.from(groups, (group) => group.title), ["Old Testament", "Deuterocanon", "New Testament"]);
  assert.equal(groups[1].books.length, 14);
  const apocGroups = context.libraryGroups(apocrypha);
  assert.deepEqual(Array.from(apocGroups, (group) => group.title), ["Deuterocanon", "Pseudepigrapha"]);
  const missing = context.missingGroups(kjv);
  assert.ok(missing.find((group) => group.title === "Deuterocanon").books.length > 0);
});

test("sequential navigation walks into the apocrypha", () => {
  assert.deepEqual(plain(context.nextChapter(kjva, "mal", 4, 1)), { book: "1es", chapter: 1 });
  assert.deepEqual(plain(context.nextChapter(kjv, "mal", 4, 1)), { book: "mat", chapter: 1 });
  assert.equal(context.nextBook(kjva, "mal", 1), "1es");
  assert.equal(context.nextBook(kjv, "mal", 1), "mat");
  assert.equal(context.nextChapter(kjva, "gen", 1, -1), null);
});

test("search requires every token and supports quoted phrases", () => {
  const index = context.buildSearchIndex(kjv);
  const phrase = Array.from(context.search(index, '"still waters"', options, 10, kjv), (hit) => hit.reference);
  assert.deepEqual(phrase, ["Psalm 23:2"]);
  const every = context.search(index, "God so loved", options, 5, kjv);
  assert.ok(every.some((hit) => hit.reference === "John 3:16"));
  assert.equal(context.search(index, "God so loved -world", options, 50, kjv).some((hit) => hit.reference === "John 3:16"), false);
});

test("search reaches the deuterocanon in a translation that carries it", () => {
  const index = context.buildSearchIndex(kjva);
  const hits = context.search(index, "Tobit", options, 5, kjva);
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
  for (const translation of [kjv, kjva, apocrypha]) {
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
  const reading = context.dailyReading(kjva, new Date(2026, 11, 9));
  assert.equal(reading.date, "2026-12-09");
  assert.ok(reading.text.length > 0);
  assert.ok(reading.reference.length > 0);
  assert.equal(reading.translation, "KJVA");
});

test("a new local date gives a new passage", () => {
  const a = context.dailyReference(kjv, new Date(2026, 11, 5));
  const b = context.dailyReference(kjv, new Date(2026, 11, 6));
  assert.notEqual(`${a.book}:${a.chapter}:${a.verse}`, `${b.book}:${b.chapter}:${b.verse}`);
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
