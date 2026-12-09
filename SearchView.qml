pragma ComponentBehavior: Bound

import QtQuick
import qs.Commons
import qs.Ui
import "Model.js" as Model

// Search as you type, across the open translation or only the book being
// read (Tab trades one for the other). Every word must appear; "a phrase" in
// quotes is matched whole and -word leaves verses out.
Item {
  id: search

  required property Theme theme
  property var translation: null
  property string bookId: ""
  // Returns the search index for the open translation, built once.
  property var indexProvider: null
  property var options: ({})

  readonly property bool editing: field.activeFocus
  readonly property string abbrev: translation ? Model.translationAbbrev(translation.id) : ""
  readonly property string bookName: translation ? Model.bookName(translation, bookId) : ""
  readonly property int limit: 120
  property string query: ""
  // Where book names are long ("Евангелие от Иоанна 8:12"), the reference
  // gets a line of its own over the words instead of a column that cuts it.
  readonly property bool stacked: {
    for (var i = 0; i < search.results.length; i++) if (String(search.results[i].reference).length > 18) return true;
    return false;
  }
  property bool bookOnly: false
  property var results: []
  property int cursor: 0
  property var bookIndex: null
  property string bookIndexKey: ""

  signal opened(string book, int chapter, int verse)
  signal dismissed()

  readonly property int inset: Math.max(Style.space(24), Math.round((width - Style.space(820)) / 2))

  function show() {
    field.text = "";
    search.query = "";
    search.results = [];
    search.cursor = 0;
    field.forceActiveFocus();
  }

  function run() {
    var text = search.query.trim();
    if (!search.translation || text === "" || !search.indexProvider) { search.results = []; search.cursor = 0; return; }
    var index = search.indexProvider();
    if (search.bookOnly) {
      var key = search.translation.id + ":" + search.bookId;
      if (search.bookIndexKey !== key) {
        var only = [];
        for (var i = 0; i < index.length; i++) if (index[i].book === search.bookId) only.push(index[i]);
        search.bookIndex = only;
        search.bookIndexKey = key;
      }
      index = search.bookIndex;
    }
    search.results = Model.search(index, text, search.options, search.limit, search.translation);
    search.cursor = 0;
    list.positionViewAtBeginning();
  }

  function move(delta) {
    if (!search.results.length) return;
    search.cursor = Math.max(0, Math.min(search.results.length - 1, search.cursor + delta));
    list.positionViewAtIndex(search.cursor, ListView.Contain);
  }

  function open(index) {
    if (index < 0 || index >= search.results.length) return;
    var hit = search.results[index];
    search.opened(hit.book, hit.chapter, hit.number);
  }

  function toggleScope() {
    search.bookOnly = !search.bookOnly;
    search.run();
  }

  onTranslationChanged: { bookIndexKey = ""; if (visible) run(); }

  Timer { id: debounce; interval: 120; onTriggered: search.run() }

  TextField {
    id: field
    anchors { left: parent.left; right: scope.left; top: parent.top }
    anchors.leftMargin: search.inset
    anchors.rightMargin: Style.space(10)
    anchors.topMargin: Style.space(14)
    placeholderText: search.bookOnly ? "Search " + search.bookName : "Search all of " + search.abbrev
    foreground: search.theme.strong
    accent: search.theme.accent
    font.family: search.theme.ui
    onTextChanged: { search.query = text; debounce.restart(); }
    Keys.onPressed: function(event) {
      if (event.key === Qt.Key_Escape) {
        if (field.text !== "") field.text = "";
        else search.dismissed();
        event.accepted = true;
      } else if (event.key === Qt.Key_Down) { search.move(1); event.accepted = true; }
      else if (event.key === Qt.Key_Up) { search.move(-1); event.accepted = true; }
      else if (event.key === Qt.Key_PageDown) { search.move(6); event.accepted = true; }
      else if (event.key === Qt.Key_PageUp) { search.move(-6); event.accepted = true; }
      else if (event.key === Qt.Key_Tab || event.key === Qt.Key_Backtab) { search.toggleScope(); event.accepted = true; }
      else if (event.key === Qt.Key_Return || event.key === Qt.Key_Enter) { debounce.stop(); if (!search.results.length) search.run(); search.open(search.cursor); event.accepted = true; }
    }
  }

  Row {
    id: scope
    anchors.right: parent.right
    anchors.rightMargin: search.inset
    anchors.verticalCenter: field.verticalCenter
    spacing: Style.space(4)

    Pill {
      theme: search.theme
      quiet: true
      text: "All of " + search.abbrev
      current: !search.bookOnly
      onClicked: { search.bookOnly = false; search.run(); field.forceActiveFocus(); }
    }

    Pill {
      theme: search.theme
      quiet: true
      text: search.bookName
      current: search.bookOnly
      onClicked: { search.bookOnly = true; search.run(); field.forceActiveFocus(); }
    }
  }

  Text {
    id: status
    anchors.left: parent.left
    anchors.leftMargin: search.inset + Style.space(2)
    anchors.right: parent.right
    anchors.rightMargin: search.inset
    anchors.top: field.bottom
    anchors.topMargin: Style.space(10)
    textFormat: Text.PlainText
    elide: Text.ElideRight
    text: {
      var where = search.bookOnly ? search.bookName : search.abbrev;
      if (search.query.trim() === "") return "Tab searches " + (search.bookOnly ? "all of " + search.abbrev : "only " + search.bookName);
      var count = search.results.length;
      if (count === 0) return "";
      return (count >= search.limit ? "The first " + count + " verses" : (count === 1 ? "1 verse" : count + " verses")) + " in " + where + "  ·  ↑↓ move  ·  ↵ open";
    }
    color: search.theme.faint
    font.family: search.theme.ui
    font.pixelSize: Style.font.caption
  }

  ListView {
    id: list
    anchors { left: parent.left; right: parent.right; top: status.bottom; bottom: parent.bottom }
    anchors.leftMargin: search.inset
    anchors.rightMargin: search.inset
    anchors.topMargin: Style.space(8)
    anchors.bottomMargin: Style.space(8)
    clip: true
    model: search.results
    boundsBehavior: Flickable.StopAtBounds

    delegate: Item {
      id: hit

      required property var modelData
      required property int index
      readonly property bool atCursor: index === search.cursor

      width: list.width
      height: snippet.y + snippet.height + Style.space(11)

      Rectangle {
        anchors.fill: parent
        anchors.topMargin: 1
        anchors.bottomMargin: 1
        radius: Style.cornerRadius
        color: hit.atCursor ? search.theme.hover : (hitMouse.containsMouse ? search.theme.wash : "transparent")
        border.width: hit.atCursor ? Math.max(1, Style.space(1)) : 0
        border.color: search.theme.accent
      }

      Text {
        id: reference
        x: Style.space(12)
        y: Style.space(11)
        width: search.stacked ? parent.width - Style.space(24) : Style.space(132)
        textFormat: Text.PlainText
        text: hit.modelData.reference
        color: hit.atCursor ? search.theme.strong : search.theme.soft
        font.family: search.stacked ? search.theme.label : search.theme.ui
        font.pixelSize: search.stacked ? Style.font.body : Style.font.bodySmall
        elide: Text.ElideRight
      }

      Text {
        id: snippet
        x: search.stacked ? Style.space(12) : reference.x + reference.width + Style.space(12)
        width: parent.width - x - Style.space(12)
        y: search.stacked ? reference.y + reference.height + Style.space(4) : Style.space(9)
        textFormat: Text.RichText
        text: hit.modelData.snippet
        color: search.theme.ink
        font.family: search.theme.text
        font.pixelSize: Math.round((Style.font.subtitle + 1) * search.theme.scale)
        lineHeight: 1.12 * search.theme.spread
        // The words run from their own side, whatever the snippet opens with.
        horizontalAlignment: search.theme.rtl ? Text.AlignRight : Text.AlignLeft
        wrapMode: Text.WordWrap
      }

      MouseArea {
        id: hitMouse
        anchors.fill: parent
        hoverEnabled: true
        cursorShape: Qt.PointingHandCursor
        onClicked: { search.cursor = hit.index; search.open(hit.index); }
      }
    }
  }

  // Before anything is typed, and when nothing answers.
  Column {
    visible: search.results.length === 0
    anchors.horizontalCenter: parent.horizontalCenter
    anchors.top: status.bottom
    anchors.topMargin: Math.max(Style.space(30), Math.round(parent.height * 0.16))
    width: Math.min(Style.space(440), parent.width - search.inset * 2)
    spacing: Style.space(10)

    Text {
      width: parent.width
      horizontalAlignment: Text.AlignHCenter
      wrapMode: Text.WordWrap
      textFormat: Text.PlainText
      text: search.query.trim() === ""
        ? "Find a verse by the words in it."
        : "Nothing in " + (search.bookOnly ? search.bookName : search.abbrev) + " has “" + search.query.trim() + "”."
      color: search.theme.strong
      font.family: search.theme.serif
      font.italic: true
      font.pixelSize: Style.font.heading + 2
    }

    Text {
      width: parent.width
      horizontalAlignment: Text.AlignHCenter
      wrapMode: Text.WordWrap
      textFormat: Text.PlainText
      lineHeight: 1.4
      text: search.query.trim() === ""
        ? "Every word you type must be in the verse.\n“green pastures” in quotes is matched whole,\nand -word leaves verses out."
        : (search.bookOnly ? "Press Tab to look through all of " + search.abbrev + "."
          : "Try fewer words, or another translation: each has its own wording.")
      color: search.theme.muted
      font.family: search.theme.ui
      font.pixelSize: Style.font.bodySmall
    }
  }
}
