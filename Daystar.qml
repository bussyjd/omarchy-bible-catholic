import QtQuick
import QtQuick.Shapes

// The mark of the verse of the day: a four-pointed morning star, taller than
// it is wide. In the header it stands alone at the size of the other tools;
// on the splash it sits inside two faint rings.
Item {
  id: star

  property color color: "white"
  property real size: 16
  property bool rings: false

  readonly property real box: rings ? 40 : 16
  readonly property real unit: size / box
  readonly property real mid: box / 2

  width: size
  height: size

  Shape {
    width: star.box
    height: star.box
    scale: star.unit
    transformOrigin: Item.TopLeft
    preferredRendererType: Shape.CurveRenderer

    ShapePath {
      strokeWidth: -1
      fillColor: star.color
      startX: star.mid; startY: star.mid - 8
      PathQuad { x: star.mid + 6.4; y: star.mid; controlX: star.mid + 1.5; controlY: star.mid - 1.5 }
      PathQuad { x: star.mid; y: star.mid + 8; controlX: star.mid + 1.5; controlY: star.mid + 1.5 }
      PathQuad { x: star.mid - 6.4; y: star.mid; controlX: star.mid - 1.5; controlY: star.mid + 1.5 }
      PathQuad { x: star.mid; y: star.mid - 8; controlX: star.mid - 1.5; controlY: star.mid - 1.5 }
    }

    ShapePath {
      strokeWidth: star.rings ? 1 : -1
      strokeColor: Qt.rgba(star.color.r, star.color.g, star.color.b, 0.5)
      fillColor: "transparent"
      PathAngleArc { centerX: star.mid; centerY: star.mid; radiusX: 13; radiusY: 13; startAngle: 0; sweepAngle: 360 }
    }

    ShapePath {
      strokeWidth: star.rings ? 1 : -1
      strokeColor: Qt.rgba(star.color.r, star.color.g, star.color.b, 0.26)
      fillColor: "transparent"
      PathAngleArc { centerX: star.mid; centerY: star.mid; radiusX: 19; radiusY: 19; startAngle: 0; sweepAngle: 360 }
    }
  }
}
