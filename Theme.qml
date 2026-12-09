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
