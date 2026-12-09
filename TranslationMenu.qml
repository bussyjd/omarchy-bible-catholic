pragma ComponentBehavior: Bound

import QtQuick
import qs.Commons
import "Model.js" as Model

// The translations, by name, with the two wider canons set apart and a note
// on each one that does not print the book being read.
Rectangle {
  id: menu

  required property Theme theme
  property string currentId: ""
  property string bookId: ""
  property string bookName: ""
  property int cursor: 0

  signal picked(string id)

  readonly property var entries: {
    var out = [], wider = false;
    for (var i = 0; i < Model.TRANSLATIONS.length; i++) {
      var item = Model.TRANSLATIONS[i];
      if (item.extended && !wider) { wider = true; out.push({ divider: true, title: "With the wider canon" }); }
      out.push({ divider: false, id: item.id, abbrev: item.abbrev, name: item.name, carries: Model.translationCarries(item.id, menu.bookId) });
    }
    return out;
  }
  readonly property var ids: Model.TRANSLATIONS.map(function(item) { return item.id; })

  function show() { menu.cursor = Math.max(0, menu.ids.indexOf(menu.currentId)); }
  function move(delta) { menu.cursor = (menu.cursor + delta + menu.ids.length) % menu.ids.length; }
  function activate() { menu.picked(menu.ids[menu.cursor]); }

  width: Style.space(330)
  height: column.implicitHeight + Style.space(16)
  radius: Style.cornerRadius
  color: theme.paper
  border.width: Math.max(1, Style.spacing.hairline)
  border.color: theme.rule

  // Clicks on the menu itself go no further.
  MouseArea { anchors.fill: parent }

  Column {
    id: column
    x: Style.space(8)
    y: Style.space(8)
    width: parent.width - Style.space(16)

    Repeater {
      model: menu.entries

      Item {
        id: entry

        required property var modelData
        readonly property bool atCursor: !modelData.divider && menu.ids[menu.cursor] === modelData.id
        readonly property bool chosen: !modelData.divider && modelData.id === menu.currentId

        width: column.width
        height: modelData.divider ? Style.space(34) : Style.space(30)

        Caps {
          visible: entry.modelData.divider
          anchors.left: parent.left
          anchors.leftMargin: Style.space(10)
          anchors.bottom: parent.bottom
          anchors.bottomMargin: Style.space(6)
          text: entry.modelData.title || ""
          color: menu.theme.muted
          font.family: menu.theme.ui
        }

        Rectangle {
          visible: !entry.modelData.divider
          anchors.fill: parent
          anchors.topMargin: 1
          anchors.bottomMargin: 1
          radius: Style.cornerRadius
          color: entry.atCursor || entryMouse.containsMouse ? menu.theme.hover : "transparent"
          border.width: entry.atCursor ? Math.max(1, Style.space(1)) : 0
          border.color: menu.theme.accent

          Text {
            id: abbrevText
            x: Style.space(10)
            width: Style.space(44)
            anchors.verticalCenter: parent.verticalCenter
            textFormat: Text.PlainText
            text: entry.modelData.abbrev || ""
            color: entry.chosen ? menu.theme.accent : menu.theme.strong
            font.family: menu.theme.ui
            font.pixelSize: Style.font.bodySmall
            font.bold: entry.chosen
          }

          Text {
            anchors.left: abbrevText.right
            anchors.leftMargin: Style.space(6)
            anchors.right: trail.left
            anchors.rightMargin: Style.space(6)
            anchors.verticalCenter: parent.verticalCenter
            textFormat: Text.PlainText
            text: entry.modelData.name || ""
            color: entry.modelData.carries === false ? menu.theme.muted : menu.theme.ink
            font.family: menu.theme.serif
            font.pixelSize: Style.font.subtitle
            elide: Text.ElideRight
          }

          Text {
            id: trail
            anchors.right: parent.right
            anchors.rightMargin: Style.space(10)
            anchors.verticalCenter: parent.verticalCenter
            textFormat: Text.PlainText
            text: entry.chosen ? "" : (entry.modelData.carries === false ? "no " + menu.bookName : "")
            color: entry.chosen ? menu.theme.accent : menu.theme.faint
            font.family: menu.theme.ui
            font.pixelSize: Style.font.caption
          }

          MouseArea {
            id: entryMouse
            anchors.fill: parent
            hoverEnabled: true
            cursorShape: Qt.PointingHandCursor
            onClicked: menu.picked(entry.modelData.id)
          }
        }
      }
    }
  }
}
