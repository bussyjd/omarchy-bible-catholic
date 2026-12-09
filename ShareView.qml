pragma ComponentBehavior: Bound

import QtQuick
import qs.Commons

// The share page: the verse card at the size it fits, and the two ways to
// take it. The copy that goes to the clipboard is drawn at full size off to
// the side, so the PNG is not a scaled picture of the preview.
Item {
  id: share

  required property Theme theme
  // { reference, body, translation }
  property var shared: ({})

  signal imageRequested()
  signal textRequested()

  readonly property real fit: {
    var byWidth = (width - Style.space(96)) / preview.width;
    var byHeight = (height - Style.space(96)) / preview.height;
    return Math.max(0.16, Math.min(0.62, Math.min(byWidth, byHeight)));
  }

  // Renders the full-size card and hands the result to `done`.
  function grab(done) { full.grabToImage(done); }

  Item {
    id: frame
    width: Math.round(preview.width * share.fit)
    height: Math.round(preview.height * share.fit)
    anchors.horizontalCenter: parent.horizontalCenter
    y: Math.max(Style.space(12), Math.round((parent.height - height - Style.space(64)) / 2))
    clip: true

    ShareCard {
      id: preview
      scale: share.fit
      transformOrigin: Item.TopLeft
      reference: share.shared.reference || ""
      body: share.shared.body || ""
      translation: share.shared.translation || ""
      serif: share.theme.text
      leading: share.theme.spread
      plain: share.theme.plain
    }
  }

  Row {
    anchors.top: frame.bottom
    anchors.topMargin: Style.space(18)
    anchors.horizontalCenter: parent.horizontalCenter
    spacing: Style.space(8)

    Pill {
      theme: share.theme
      text: "Copy image"
      hint: "↵"
      primary: true
      onClicked: share.imageRequested()
    }

    Pill {
      theme: share.theme
      text: "Copy text"
      hint: "t"
      onClicked: share.textRequested()
    }
  }

  ShareCard {
    id: full
    x: -4000
    reference: share.shared.reference || ""
    body: share.shared.body || ""
    translation: share.shared.translation || ""
    serif: share.theme.text
    leading: share.theme.spread
    plain: share.theme.plain
  }
}
