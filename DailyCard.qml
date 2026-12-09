pragma ComponentBehavior: Bound

import QtQuick
import qs.Commons

// The verse of the day, set like the epigraph page of a book: the passage,
// where it is from, and three things to do with it. It is laid over the
// reader's own place rather than moving it; "Read in context" is the only
// thing here that turns the page, and the panel keeps the way back.
Item {
  id: card

  required property Theme theme
  // { reference, text, translation, date }
  property var reading: null
  property string dateLabel: ""
  // Which action the keyboard is on: 0 read, 1 another, 2 dismiss.
  property int cursor: 0

  signal readRequested()
  signal anotherRequested()
  signal dismissed()

  function move(delta) { card.cursor = (card.cursor + delta + 3) % 3; }
  function activate() {
    if (card.cursor === 0) card.readRequested();
    else if (card.cursor === 1) card.anotherRequested();
    else card.dismissed();
  }

  readonly property string body: reading && reading.text ? reading.text : ""
  readonly property int column: Math.min(Style.space(600), width - Style.space(96))

  // A new verse settles in rather than swapping under the eye.
  property real settle: 1
  onBodyChanged: { settling.stop(); card.settle = 0; settling.start(); }
  NumberAnimation { id: settling; target: card; property: "settle"; to: 1; duration: Style.duration(220); easing.type: Easing.OutCubic }

  Column {
    id: content
    width: card.column
    anchors.horizontalCenter: parent.horizontalCenter
    anchors.verticalCenter: parent.verticalCenter
    anchors.verticalCenterOffset: -Style.space(6)
    spacing: 0

    Caps {
      width: parent.width
      horizontalAlignment: Text.AlignHCenter
      text: "Verse of the day"
      color: card.theme.strong
      font.family: card.theme.ui
      font.letterSpacing: Style.font.caption * 0.22
    }

    Item { width: 1; height: Style.space(5) }

    Text {
      width: parent.width
      horizontalAlignment: Text.AlignHCenter
      textFormat: Text.PlainText
      text: card.dateLabel
      color: card.theme.muted
      font.family: card.theme.ui
      font.pixelSize: Style.font.caption
    }

    Item { width: 1; height: Style.space(20) }

    Rectangle {
      anchors.horizontalCenter: parent.horizontalCenter
      width: Style.space(36)
      height: Math.max(1, Style.spacing.hairline)
      color: card.theme.accent
      opacity: 0.7
    }

    Item { width: 1; height: Style.space(22) }

    Text {
      id: passage
      width: parent.width
      height: Math.min(implicitHeight, Math.max(Style.space(90), card.height - Style.space(250)))
      horizontalAlignment: Text.AlignHCenter
      verticalAlignment: Text.AlignVCenter
      textFormat: Text.PlainText
      text: card.body
      color: card.theme.strong
      font.family: card.theme.serif
      font.pixelSize: card.body.length > 420 ? Style.font.heading + 1 : (card.body.length > 240 ? Style.font.heading + 3 : Style.font.heading + 6)
      // Literata carries its own leading; this brings it to about 1.5.
      lineHeight: 1.2
      wrapMode: Text.WordWrap
      fontSizeMode: Text.VerticalFit
      minimumPixelSize: Style.font.body
      elide: Text.ElideRight
      opacity: card.settle
    }

    Item { width: 1; height: Style.space(20) }

    Text {
      width: parent.width
      horizontalAlignment: Text.AlignHCenter
      textFormat: Text.PlainText
      text: card.reading ? card.reading.reference : ""
      color: card.theme.strong
      font.family: card.theme.serif
      font.italic: true
      font.pixelSize: Style.font.heading
      opacity: card.settle
    }

    Item { width: 1; height: Style.space(4) }

    Caps {
      width: parent.width
      horizontalAlignment: Text.AlignHCenter
      text: card.reading ? card.reading.translation : ""
      color: card.theme.muted
      font.family: card.theme.ui
    }

    Item { width: 1; height: Style.space(28) }

    Row {
      anchors.horizontalCenter: parent.horizontalCenter
      spacing: Style.space(8)

      Pill {
        theme: card.theme
        text: "Read in context"
        hint: "↵"
        primary: true
        cursor: card.cursor === 0
        onClicked: card.readRequested()
      }

      Pill {
        theme: card.theme
        text: "Another verse"
        hint: "a"
        cursor: card.cursor === 1
        onClicked: card.anotherRequested()
      }

      Pill {
        theme: card.theme
        text: "Dismiss"
        hint: "esc"
        cursor: card.cursor === 2
        onClicked: card.dismissed()
      }
    }
  }
}
