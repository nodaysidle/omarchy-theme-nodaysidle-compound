import QtQuick
import qs.Ui

BarWidget {
  id: root
  moduleName: "nodaysidle.compound-seconds"

  implicitWidth: 26
  implicitHeight: bar ? bar.barSize : 26

  Canvas {
    id: ring
    anchors.centerIn: parent
    width: 24
    height: 24

    onPaint: {
      var ctx = getContext("2d")
      var center = width / 2
      var radius = center - 4
      var top = -Math.PI / 2
      var sweep = new Date().getSeconds() / 60 * Math.PI * 2

      ctx.reset()
      ctx.lineWidth = 2
      ctx.strokeStyle = "#2A2D38"
      ctx.beginPath()
      ctx.arc(center, center, radius, 0, Math.PI * 2)
      ctx.stroke()

      ctx.strokeStyle = "#F0F0F0"
      ctx.beginPath()
      ctx.arc(center, center, radius, top, top + sweep)
      ctx.stroke()

      ctx.fillStyle = "#F0F0F0"
      ctx.beginPath()
      ctx.arc(center, center - radius, 2.6, 0, Math.PI * 2)
      ctx.fill()
    }
  }

  Timer {
    interval: 1000
    running: true
    repeat: true
    triggeredOnStart: true
    onTriggered: ring.requestPaint()
  }
}
