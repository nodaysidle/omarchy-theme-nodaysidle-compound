import QtQuick
import qs.Ui

BarWidget {
  id: root
  moduleName: "nodaysidle.compound-menu"

  implicitWidth: button.implicitWidth
  implicitHeight: button.implicitHeight

  WidgetButton {
    id: button
    anchors.fill: parent
    bar: root.bar
    text: ""
    hasVisualContent: true
    fixedWidth: 30
    fixedHeight: root.barSize
    horizontalMargin: 2
    verticalPadding: 2
    tooltipText: "Menu"

    onPressed: function() {
      if (root.bar) root.bar.run("omarchy-menu toggle")
    }

    Text {
      anchors.centerIn: parent
      textFormat: Text.PlainText
      text: "N"
      color: "#FFB000"
      font.family: "JetBrainsMono Nerd Font"
      font.pixelSize: 16
      font.bold: true
      renderType: Text.NativeRendering
    }
  }
}
