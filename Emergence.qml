pragma ComponentBehavior: Bound

import QtQuick
import qs.Commons
import "Emergence.js" as Sims

// The field behind the verse of the day: one of the simulations in
// Emergence.js, drawn as one small item a point so the compositor moves them
// and nothing is painted by hand. It steps at most thirty times a second
// while `running`, and not at all otherwise; with motion turned off it shows one
// still frame of the same simulation.
Item {
  id: field

  required property Theme theme
  // Which simulation, as an index into Sims.SIMS.
  property int index: 0
  // Tick only while this is true: the splash is up and the panel is open.
  property bool running: false
  // Any text: the same seed gives the same still frame.
  property string seed: ""

  readonly property real unit: Math.max(0.5, Style.spaceReal(1))
  readonly property bool still: Style.reduceMotion
  readonly property int count: sim ? sim.count : 0

  property var sim: null
  property real last: 0
  // What each item was last told, so a point at rest costs nothing.
  property var shownAlpha: []
  property var shownGlow: []

  clip: true

  function build() {
    if (field.width < 8 || field.height < 8) return;
    var next = Sims.create(field.index, field.width, field.height, field.unit,
      Sims.seedOf(field.seed + ":" + field.index + ":" + Math.round(field.width) + "x" + Math.round(field.height)));
    field.sim = null;
    dots.model = next.count;
    field.sim = next;
    field.shownAlpha = new Array(next.count);
    field.shownGlow = new Array(next.count);
    for (var i = 0; i < next.count; i++) {
      var dot = dots.itemAt(i);
      if (!dot) continue;
      dot.size = next.size[i];
      dot.length = next.length[i];
      dot.accented = next.tint[i] > 0.5;
    }
    field.last = 0;
    field.place();
  }

  function place() {
    var sim = field.sim;
    if (!sim) return;
    var turns = sim.turns;
    for (var i = 0; i < sim.count; i++) {
      var dot = dots.itemAt(i);
      if (!dot) continue;
      dot.x = sim.x[i];
      dot.y = sim.y[i];
      if (turns) dot.rotation = sim.angle[i];
      var alpha = sim.alpha[i], glow = sim.glow[i];
      if (!(Math.abs(alpha - field.shownAlpha[i]) < 0.03)) { field.shownAlpha[i] = alpha; dot.core.opacity = alpha; }
      if (!(Math.abs(glow - field.shownGlow[i]) < 0.015)) {
        field.shownGlow[i] = glow;
        // The halo is one size and only scaled, so a flash moves no geometry.
        dot.halo.visible = glow > 0.05;
        dot.halo.opacity = 0.13 * glow;
        dot.halo.scale = 0.3 + 0.7 * glow;
      }
    }
  }

  onIndexChanged: build()
  onSeedChanged: rebuild.restart()
  onStillChanged: build()
  // The panel grows into place; wait for it to stop before laying out.
  onWidthChanged: rebuild.restart()
  onHeightChanged: rebuild.restart()
  Component.onCompleted: build()

  Timer { id: rebuild; interval: 140; onTriggered: field.build() }

  Timer {
    interval: field.sim ? Math.max(33, field.sim.interval) : 33
    repeat: true
    running: field.running && !field.still && field.sim !== null
    onRunningChanged: field.last = 0
    onTriggered: {
      var now = Date.now();
      var gap = field.last > 0 ? now - field.last : interval;
      field.last = now;
      field.sim.step(Math.max(1, Math.min(100, gap)));
      field.place();
    }
  }

  Repeater {
    id: dots
    model: 0

    Item {
      id: dot

      property alias core: core
      property alias halo: halo
      property real size: 1
      property real length: 0
      property bool accented: true
      readonly property color tone: accented ? field.theme.accent : field.theme.themeInk

      // The halo of a flash.
      Rectangle {
        id: halo
        visible: false
        width: 31 * field.unit
        height: width
        radius: width / 2
        x: -width / 2
        y: -height / 2
        color: dot.tone
        opacity: 0
      }

      Rectangle {
        id: core
        width: dot.length > 0 ? dot.length : height
        height: dot.size * 2
        radius: height / 2
        x: dot.length > 0 ? -width : -width / 2
        y: -height / 2
        color: dot.tone
        opacity: 0
        antialiasing: true
      }
    }
  }
}
