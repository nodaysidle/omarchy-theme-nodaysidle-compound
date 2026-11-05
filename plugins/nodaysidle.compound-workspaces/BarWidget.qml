import QtQuick
import QtQuick.Layouts
import Quickshell.Hyprland
import qs.Commons
import qs.Ui

BarWidget {
  id: root
  moduleName: "nodaysidle.compound-workspaces"

  readonly property var tyres: [
    { label: "S", color: "#FF3333" },
    { label: "M", color: "#FFD12E" },
    { label: "H", color: "#F0F0F0" },
    { label: "I", color: "#43B02A" },
    { label: "W", color: "#3D9BE0" }
  ]

  function workspaceById(id) {
    var values = Hyprland.workspaces.values
    for (var i = 0; i < values.length; i++) {
      if (values[i].id === id) return values[i]
    }
    return null
  }

  function workspaceIds() {
    var ids = [1, 2, 3, 4, 5]
    var values = Hyprland.workspaces.values
    for (var i = 0; i < values.length; i++) {
      var id = values[i].id
      if (id > 0 && id <= 10 && ids.indexOf(id) === -1) ids.push(id)
    }
    ids.sort(function(left, right) { return left - right })
    return ids
  }

  function focusWorkspace(id) {
    if (!root.bar) return
    root.bar.run("hyprctl dispatch " + Util.shellQuote("hl.dsp.focus({ workspace = \"" + id + "\" })"))
  }

  readonly property real trailingGap: root.vertical ? 0 : Style.spaceReal(1.5)

  implicitWidth: grid.implicitWidth + trailingGap
  implicitHeight: grid.implicitHeight

  GridLayout {
    id: grid
    anchors.fill: parent
    anchors.rightMargin: root.trailingGap
    columns: root.vertical ? 1 : root.workspaceIds().length
    columnSpacing: root.vertical ? 0 : Style.space(1)
    rowSpacing: root.vertical ? Style.space(2) : 0

    Repeater {
      model: root.workspaceIds()

      WidgetButton {
        id: wsButton
        required property int modelData

        readonly property var tyre: modelData <= root.tyres.length ? root.tyres[modelData - 1] : null
        readonly property color tyreColor: tyre ? tyre.color : "#FFB000"
        readonly property var workspace: root.workspaceById(modelData)
        readonly property bool occupied: workspace !== null && workspace.toplevels.values.length > 0
        readonly property bool focused: Hyprland.focusedWorkspace !== null && Hyprland.focusedWorkspace.id === modelData

        bar: root.bar
        text: ""
        hasVisualContent: true
        tooltipText: "Workspace " + modelData

        fixedWidth: root.vertical ? root.barSize : 26
        fixedHeight: root.barSize
        horizontalMargin: 2
        verticalPadding: 2

        onPressed: function() { root.focusWorkspace(modelData) }

        Rectangle {
          anchors.centerIn: parent
          width: 22
          height: 22
          radius: 11
          color: wsButton.focused ? wsButton.tyreColor : "transparent"
          border.color: wsButton.focused || wsButton.occupied || wsButton.tooltipHovered ? wsButton.tyreColor : "#5D6170"
          border.width: 2

          Text {
            anchors.centerIn: parent
            textFormat: Text.PlainText
            text: wsButton.tyre ? wsButton.tyre.label : (wsButton.modelData === 10 ? "0" : String(wsButton.modelData))
            font.family: "JetBrainsMono Nerd Font"
            font.pixelSize: 11
            font.bold: true
            color: wsButton.focused ? "#0D0E12" : (wsButton.occupied ? wsButton.tyreColor : "#5D6170")
            renderType: Text.NativeRendering
          }
        }
      }
    }
  }
}
