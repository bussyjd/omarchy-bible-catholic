pragma ComponentBehavior: Bound

import QtQuick
import qs.Commons

// Reading activity: four counts, twenty weeks of days, and what is and is not
// kept. `view` is Model.activityView(); nothing here reads or writes a file.
Item {
  id: activity

  required property Theme theme
  property var view: ({})
  property bool trackingEnabled: true
  property bool forcedOff: false
  property int hover: -1

  signal trackingToggled()

  readonly property var cells: view.cells || []
  readonly property int cols: Math.max(1, Math.ceil(cells.length / 7))
  readonly property int column: Math.min(Style.space(640), width - Style.space(64))
  readonly property int gap: Style.space(4)
  readonly property real cell: Math.max(6, Math.min(Style.space(20), (column - (cols - 1) * gap) / cols))

  function scroll(delta) {
    flick.contentY = Math.max(0, Math.min(Math.max(0, flick.contentHeight - flick.height), flick.contentY + delta * Style.space(48)));
  }

  Flickable {
    id: flick
    anchors.fill: parent
    clip: true
    contentWidth: width
    contentHeight: content.implicitHeight + Style.space(40)
    boundsBehavior: Flickable.StopAtBounds

    Column {
      id: content
      x: Math.round((parent.width - activity.column) / 2)
      y: Style.space(22)
      width: activity.column
      spacing: 0

      Row {
        spacing: Style.space(10)

        Caps {
          text: "Reading activity"
          color: activity.theme.strong
          font.family: activity.theme.ui
        }

        Text {
          textFormat: Text.PlainText
          text: activity.view.since || ""
          color: activity.theme.muted
          font.family: activity.theme.ui
          font.pixelSize: Style.font.caption
        }
      }

      Item { width: 1; height: Style.space(16) }

      Row {
        width: parent.width

        Repeater {
          model: [
            { value: activity.view.chapters || 0, label: "chapters" },
            { value: activity.view.activeDays || 0, label: "active days" },
            { value: activity.view.streak || 0, label: "day streak" },
            { value: activity.view.week || 0, label: "this week" }
          ]

          Column {
            required property var modelData
            width: Math.floor(content.width / 4)
            spacing: Style.space(2)

            Text {
              textFormat: Text.PlainText
              text: String(parent.modelData.value)
              color: activity.theme.strong
              font.family: activity.theme.serif
              font.pixelSize: Style.font.displayLarge
              font.features: ({ "lnum": 1 })
            }

            Text {
              textFormat: Text.PlainText
              text: parent.modelData.label
              color: activity.theme.muted
              font.family: activity.theme.ui
              font.pixelSize: Style.font.caption
            }
          }
        }
      }

      Item { width: 1; height: Style.space(22) }

      Rectangle { width: parent.width; height: Math.max(1, Style.spacing.hairline); color: activity.theme.rule }

      Item { width: 1; height: Style.space(20) }

      Grid {
        id: days
        rows: 7
        flow: Grid.TopToBottom
        spacing: activity.gap

        Repeater {
          model: activity.cells.length

          Rectangle {
            id: day

            required property int index
            readonly property int level: activity.cells[index] || 0

            width: activity.cell
            height: activity.cell
            radius: Math.max(1, Style.space(2))
            color: Util.alpha(activity.theme.accent, [0.08, 0.3, 0.5, 0.72, 0.95][Math.max(0, Math.min(4, level))])
            border.width: activity.hover === index ? 1 : 0
            border.color: activity.theme.strong

            MouseArea {
              anchors.fill: parent
              hoverEnabled: true
              onEntered: activity.hover = day.index
              onExited: if (activity.hover === day.index) activity.hover = -1
            }
          }
        }
      }

      Item {
        width: parent.width
        height: Style.space(22)

        Repeater {
          model: activity.view.months || []

          Text {
            required property var modelData
            x: modelData.col * (activity.cell + activity.gap)
            y: Style.space(6)
            textFormat: Text.PlainText
            text: modelData.label
            color: activity.theme.faint
            font.family: activity.theme.ui
            font.pixelSize: Style.font.caption
          }
        }
      }

      Item { width: 1; height: Style.space(8) }

      Text {
        width: parent.width
        textFormat: Text.PlainText
        elide: Text.ElideRight
        text: {
          var labels = activity.view.labels || [];
          if (!labels.length) return "Open a chapter to start the grid.";
          if (activity.hover >= 0 && labels[activity.hover]) return labels[activity.hover];
          return "today · " + labels[labels.length - 1];
        }
        color: activity.theme.soft
        font.family: activity.theme.ui
        font.pixelSize: Style.font.bodySmall
      }

      Item { width: 1; height: Style.space(22) }

      Rectangle { width: parent.width; height: Math.max(1, Style.spacing.hairline); color: activity.theme.rule }

      Item { width: 1; height: Style.space(16) }

      Item {
        width: parent.width
        height: privacy.height

        Column {
          id: privacy
          width: parent.width - toggle.width - Style.space(24)
          spacing: Style.space(5)

          Caps {
            text: "Private tracking"
            color: activity.theme.strong
            font.family: activity.theme.ui
          }

          Text {
            width: parent.width
            textFormat: Text.PlainText
            text: "Dates, chapter references and counts only. No verse text, notes, account or network."
            color: activity.theme.soft
            font.family: activity.theme.ui
            font.pixelSize: Style.font.bodySmall
            wrapMode: Text.WordWrap
            lineHeight: 1.3
          }

          Text {
            width: parent.width
            textFormat: Text.PlainText
            text: "~/.local/state/omarchy/catholic.bible/bible-activity.json"
            color: activity.theme.faint
            font.family: activity.theme.ui
            font.pixelSize: Style.font.caption
            elide: Text.ElideMiddle
          }
        }

        Item {
          id: toggle
          width: Style.space(64)
          height: privacy.height
          anchors.right: parent.right

          Rectangle {
            id: track
            width: Style.space(36)
            height: Style.space(20)
            anchors.right: parent.right
            radius: height / 2
            color: activity.trackingEnabled ? Util.alpha(activity.theme.accent, 0.8) : activity.theme.hover
            border.width: activity.trackingEnabled ? 0 : 1
            border.color: activity.theme.rule

            Behavior on color { ColorAnimation { duration: Style.duration(120) } }

            Rectangle {
              width: parent.height - Style.space(6)
              height: width
              anchors.verticalCenter: parent.verticalCenter
              x: activity.trackingEnabled ? parent.width - width - Style.space(3) : Style.space(3)
              radius: width / 2
              color: activity.trackingEnabled ? activity.theme.paper : activity.theme.soft

              Behavior on x { NumberAnimation { duration: Style.duration(120); easing.type: Easing.OutCubic } }
            }

            MouseArea {
              anchors.fill: parent
              anchors.margins: -Style.space(6)
              cursorShape: Qt.PointingHandCursor
              onClicked: activity.trackingToggled()
            }
          }

          Text {
            anchors.right: parent.right
            anchors.top: track.bottom
            anchors.topMargin: Style.space(5)
            textFormat: Text.PlainText
            text: activity.forcedOff ? "forced off" : (activity.trackingEnabled ? "on" : "off")
            color: activity.theme.muted
            font.family: activity.theme.ui
            font.pixelSize: Style.font.caption
          }
        }
      }
    }
  }
}
