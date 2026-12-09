import QtQuick
import qs.Commons
import qs.Commons as Commons

// The reader's tones, all drawn from the bar's theme: one paper, one ink and
// three quieter inks that are mixed until they clear a contrast floor, so a
// caption is as readable on a light theme as on a dark one. Nothing here names
// a colour of its own except where a meaning needs one (red letters and the
// six highlighters keep their hue on a monochrome theme).
QtObject {
  id: theme

  property QtObject bar: null

  readonly property color paper: Commons.Color.popups.background
  readonly property color themeInk: bar && bar.foreground !== undefined && bar.foreground.a > 0
    ? bar.foreground : Commons.Color.popups.text
  readonly property bool dark: Util.luminance(paper) < 0.4

  // Titles and anything that must stand out.
  readonly property color strong: themeInk
  // Scripture: a step under full strength, so the page reads as a calm grey
  // and the headings, numbers and controls around it as the brighter layer.
  // Never so far under that it stops being easy to read.
  readonly property color ink: {
    var dimmed = Util.mix(themeInk, paper, 0.14);
    return contrast(dimmed, paper) >= 9 ? dimmed : (contrast(Util.mix(themeInk, paper, 0.07), paper) >= 7 ? Util.mix(themeInk, paper, 0.07) : themeInk);
  }
  // Secondary text, captions, and the faintest text that still has to be read.
  readonly property color soft: tone(8.0)
  readonly property color muted: tone(5.4)
  readonly property color faint: tone(4.6)
  // Rules, washes and fills.
  readonly property color rule: Util.alpha(themeInk, dark ? 0.16 : 0.2)
  readonly property color wash: Util.alpha(themeInk, 0.055)
  readonly property color hover: Util.alpha(themeInk, 0.09)
  readonly property color selection: Util.mix(paper, themeInk, dark ? 0.15 : 0.1)

  // The one accent. A monochrome theme has none to give, so emphasis falls
  // back to full-strength ink and the layout carries the rest.
  readonly property color accent: hasChroma(Commons.Color.accent) && contrast(Commons.Color.accent, paper) >= 3
    ? Commons.Color.accent : themeInk
  readonly property color accentWash: Util.alpha(accent, dark ? 0.16 : 0.12)
  readonly property color wordsOfChrist: hasChroma(Commons.Color.urgent) && contrast(Commons.Color.urgent, paper) >= 3
    ? Commons.Color.urgent : (dark ? "#e0766f" : "#a82a22")
  readonly property color searchHit: hasChroma(Commons.Color.accent) ? accent : (dark ? "#e5c07b" : "#8a5a00")

  readonly property string ui: bar && bar.fontFamily ? bar.fontFamily : Style.font.family
  // A family name rich text can ask for by name (the bar font is an alias).
  readonly property string icons: Style.font.resolvedFamily
  property string serif: ui

  // ---- The script of the translation being read -----------------------
  // Literata sets Latin and Cyrillic. Every other script gets a serif of its
  // own from the fonts the system carries, with the size and leading that
  // script needs: Devanagari and Bengali hang from a headline and stack
  // marks above and below it, Arabic carries its vowels over and under the
  // line, and Nastaliq runs downhill and wants the most room of all. `serif`
  // stays the face of the reader's own words; `text` is the face of
  // Scripture, book names and references.
  property string language: "en"
  readonly property var scripts: ({
    zh: { families: ["Noto Serif CJK SC", "Noto Serif CJK TC", "Source Han Serif SC"], scale: 1.0, leading: 1.1, spread: 1.0, plain: true },
    hi: { families: ["Noto Serif Devanagari", "Noto Sans Devanagari"], scale: 1.02, leading: 1.14, spread: 0.96, plain: true },
    bn: { families: ["Noto Serif Bengali", "Noto Sans Bengali"], scale: 1.02, leading: 1.14, spread: 0.96, plain: true },
    ar: { families: ["Noto Naskh Arabic", "Amiri", "Noto Sans Arabic"], scale: 1.2, leading: 1.16, spread: 0.8, plain: true, rtl: true },
    ur: { families: ["Noto Nastaliq Urdu", "Noto Naskh Arabic", "Noto Sans Arabic"], labels: ["Noto Naskh Arabic", "Noto Sans Arabic"],
      scale: 1.04, leading: 1.5, spread: 0.92, plain: true, rtl: true }
  })
  readonly property var script: scripts[language] || null
  readonly property var installed: Qt.fontFamilies()
  // The first of a script's faces that is installed; with none, the reader's
  // serif, and the system finds the glyphs where it can.
  readonly property string text: {
    var wanted = script ? script.families : [];
    for (var i = 0; i < wanted.length; i++) if (installed.indexOf(wanted[i]) >= 0) return wanted[i];
    return serif;
  }
  // Book names and references in the chrome, where a line has only the room
  // of a line: Nastaliq is too tall for that, so Urdu's labels are in Naskh.
  readonly property string label: {
    var wanted = script && script.labels ? script.labels : [];
    for (var i = 0; i < wanted.length; i++) if (installed.indexOf(wanted[i]) >= 0) return wanted[i];
    return text;
  }
  // Scripture's size and leading against Literata's.
  readonly property real scale: script ? script.scale : 1
  readonly property real leading: script ? script.leading : 1
  // The same for a line whose height is a share of the font's own, as in
  // the splash and the share card: these faces already carry tall lines,
  // so most want less added than Literata, not more.
  readonly property real spread: script && script.spread ? script.spread : 1
  // A script with no italic and no capitals is never slanted or letterspaced:
  // a slant is not its emphasis, and spacing pulls joined letters apart.
  readonly property bool plain: script ? script.plain === true : false
  readonly property bool rtl: script ? script.rtl === true : false

  readonly property var highlighters: ["#e5c07b", "#98c379", "#61afef", "#c678dd", "#e06c75", "#d19a66"]

  function hasChroma(color) {
    return Math.max(color.r, color.g, color.b) - Math.min(color.r, color.g, color.b) > 0.08;
  }

  function contrast(a, b) {
    var la = Util.luminance(a), lb = Util.luminance(b);
    return (Math.max(la, lb) + 0.05) / (Math.min(la, lb) + 0.05);
  }

  // The quietest mix of ink into paper that still reaches `ratio`.
  function tone(ratio) {
    var low = 0, high = 1;
    for (var i = 0; i < 12; i++) {
      var middle = (low + high) / 2;
      if (contrast(Util.mix(themeInk, paper, middle), paper) >= ratio) low = middle;
      else high = middle;
    }
    return Util.mix(themeInk, paper, low);
  }

  function highlighter(index) {
    return highlighters[index - 1] || accent;
  }

  // A highlighter laid on the paper: solid, so rich text can paint it.
  function highlightFill(index) {
    return Util.mix(paper, Qt.color(highlighter(index)), dark ? 0.3 : 0.38);
  }

  function hex(color) {
    function part(value) {
      var text = Math.round(Math.max(0, Math.min(1, value)) * 255).toString(16);
      return text.length < 2 ? "0" + text : text;
    }
    return "#" + part(color.r) + part(color.g) + part(color.b);
  }
}
