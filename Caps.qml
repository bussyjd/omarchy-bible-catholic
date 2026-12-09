import QtQuick
import qs.Commons

// A small letterspaced label in the bar font: section names, eyebrows, keys.
Text {
  textFormat: Text.PlainText
  font.pixelSize: Style.font.caption
  font.letterSpacing: Math.max(1, Style.font.caption * 0.12)
  font.capitalization: Font.AllUppercase
  elide: Text.ElideRight
}
