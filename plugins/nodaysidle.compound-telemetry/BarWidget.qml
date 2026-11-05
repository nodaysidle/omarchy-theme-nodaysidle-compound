import QtQuick
import Quickshell
import Quickshell.Io
import qs.Commons
import qs.Ui

BarWidget {
  id: root
  moduleName: "nodaysidle.compound-telemetry"

  readonly property string usagePath: (Quickshell.env("XDG_STATE_HOME") || Quickshell.env("HOME") + "/.local/state") + "/omarchy/agents/usage/claude.json"

  property int uptimeSeconds: 0
  property int cpuTemp: -1
  property real fuel: -1

  function pad(n) { return n < 10 ? "0" + n : String(n) }

  readonly property string uptimeString: pad(Math.floor(uptimeSeconds / 3600)) + ":" + pad(Math.floor((uptimeSeconds % 3600) / 60))

  function parseUsage(content) {
    var fullest = -1
    try {
      var limits = JSON.parse(String(content || "")).limits
      for (var i = 0; limits && i < limits.length; i++) {
        var percent = Number(limits[i] && limits[i].percent)
        if (percent >= 0 && percent > fullest) fullest = percent
      }
    } catch (e) {
      fullest = -1
    }
    root.fuel = fullest < 0 ? -1 : Math.max(0, Math.min(1, 1 - fullest))
  }

  implicitWidth: row.implicitWidth
  implicitHeight: row.implicitHeight

  FileView {
    path: root.usagePath
    watchChanges: true
    printErrors: false
    onFileChanged: reload()
    onLoaded: root.parseUsage(text())
    onLoadFailed: root.fuel = -1
  }

  Process {
    id: probe
    command: ["sh", "-c", "cut -d. -f1 /proc/uptime; for z in /sys/class/thermal/thermal_zone*; do [ \"$(cat $z/type)\" = x86_pkg_temp ] && cat $z/temp && break; done"]
    stdout: StdioCollector {
      waitForEnd: true
      onStreamFinished: {
        var lines = String(text || "").trim().split("\n")
        if (lines.length > 0) root.uptimeSeconds = parseInt(lines[0]) || 0
        if (lines.length > 1) root.cpuTemp = Math.round((parseInt(lines[1]) || 0) / 1000)
      }
    }
  }

  Timer {
    interval: 30000
    running: true
    repeat: true
    triggeredOnStart: true
    onTriggered: if (!probe.running) probe.running = true
  }

  Row {
    id: row
    anchors.verticalCenter: parent.verticalCenter
    spacing: 4

    WidgetButton {
      bar: root.bar
      text: "TEMP " + (root.cpuTemp >= 0 ? root.cpuTemp + "°" : "--")
      foreground: root.cpuTemp >= 85 ? "#FF3333" : "#9A9EAB"
      horizontalMargin: 4
      tooltipText: "CPU package temperature"
      pressable: false
    }

    WidgetButton {
      bar: root.bar
      text: "UP " + root.uptimeString
      foreground: "#9A9EAB"
      horizontalMargin: 4
      tooltipText: "Uptime"
      pressable: false
    }

    WidgetButton {
      bar: root.bar
      visible: root.fuel >= 0
      text: ""
      hasVisualContent: true
      fixedWidth: 118
      horizontalMargin: 4
      tooltipText: "Claude usage left: " + Math.round(root.fuel * 100) + "%"
      pressable: false

      Text {
        id: fuelLabel
        anchors.left: parent.left
        anchors.leftMargin: 4
        anchors.verticalCenter: parent.verticalCenter
        textFormat: Text.PlainText
        text: "FUEL"
        color: "#9A9EAB"
        font.family: "JetBrainsMono Nerd Font"
        font.pixelSize: Style.font.body
        renderType: Text.NativeRendering
      }

      Rectangle {
        anchors.left: fuelLabel.right
        anchors.leftMargin: 8
        anchors.right: parent.right
        anchors.rightMargin: 4
        anchors.verticalCenter: parent.verticalCenter
        height: 10
        color: "#1C1F27"

        Rectangle {
          anchors.left: parent.left
          anchors.top: parent.top
          anchors.bottom: parent.bottom
          width: parent.width * Math.max(0, root.fuel)
          color: root.fuel <= 0.2 ? "#FF3333" : "#4781D7"
        }
      }
    }
  }
}
