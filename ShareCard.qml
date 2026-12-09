import QtQuick

// The image the reader shares: one passage, typeset, with its reference and
// translation. Laid out at the size the PNG is saved at (900x1200), so the
// text is drawn at that size and stays crisp; the panel shows a scaled copy of
// this same component beside it.
Rectangle {
  id: card

  property string reference: ""
  property string body: ""
  property string translation: ""
  property string serif: "Georgia"
  // The translation's script: more leading where it needs it, and no
  // letterspacing or quotation marks of another script's where it has its own.
  property real leading: 1
  property bool plain: false

  readonly property int pad: 84

  width: 900
  height: 1200
  color: "#0f0e0d"

  Rectangle {
    anchors.fill: parent
    anchors.margins: 1
    color: "transparent"
    border.width: 1
    border.color: "#2a2520"
  }

  Text {
    id: referenceText
    x: card.pad
    y: card.pad
    width: card.width - card.pad * 2
    text: card.reference.toUpperCase()
    color: "#d9b56b"
    font.family: card.plain ? card.serif : "Inter"
    font.pixelSize: card.plain ? 26 : 22
    font.letterSpacing: card.plain ? 0 : 3
    elide: Text.ElideRight
  }

  Rectangle {
    x: card.pad
    y: referenceText.y + referenceText.height + 26
    width: 64
    height: 2
    color: "#d9b56b"
  }

  Text {
    x: card.pad
    y: 214
    width: card.width - card.pad * 2
    height: 780
    text: card.body === "" || card.plain ? card.body : "\u201C" + card.body + "\u201D"
    color: "#f1ece4"
    font.family: card.serif
    font.pixelSize: 46
    lineHeight: 1.42 * card.leading
    wrapMode: Text.WordWrap
    verticalAlignment: Text.AlignVCenter
    fontSizeMode: Text.Fit
    minimumPixelSize: 20
  }

  Rectangle {
    x: card.pad
    y: 1044
    width: card.width - card.pad * 2
    height: 1
    color: "#3a332c"
  }

  Text {
    x: card.pad
    y: 1074
    text: card.translation
    color: "#8f877c"
    font.family: "Inter"
    font.pixelSize: 20
    font.letterSpacing: 2
  }

  Text {
    anchors.right: parent.right
    anchors.rightMargin: card.pad
    y: 1078
    text: "OMARCHY BIBLE"
    color: "#8f877c"
    font.family: "Inter"
    font.pixelSize: 16
    font.letterSpacing: 3
  }
}
