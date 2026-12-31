// Moldura dos widgets da área de trabalho: adesivo com sombra dura e título em tinta.
import QtQuick
import "Tinta.js" as Tinta

Item {
    id: cartaz
    required property var cores
    property string titulo: ""
    property color tom: cores.a
    default property alias dentro: miolo.data
    Rectangle { anchors { fill: base; leftMargin: 6; topMargin: 6; rightMargin: -6; bottomMargin: -6 } color: "#000000"; opacity: .45; topLeftRadius: 24; topRightRadius: 12; bottomRightRadius: 26; bottomLeftRadius: 10 }
    Rectangle { id: base; anchors { fill: parent; topMargin: 16; rightMargin: 6; bottomMargin: 6 } color: cartaz.cores.fundo; border { width: 4; color: cartaz.tom } topLeftRadius: 24; topRightRadius: 12; bottomRightRadius: 26; bottomLeftRadius: 10 }
    Item { id: miolo; anchors { fill: base; margins: 14; topMargin: 32 } }
    Item {
        x: 14; y: 0; width: Math.min(letra.implicitWidth + 44, parent.width - 40); height: 38; rotation: -2
        Mancha { anchors.fill: parent; cor: cartaz.tom; contorno: "#0a0e14"; grossura: 3; desenho: Tinta.faixa(width, height, 5) }
        Text { id: letra; renderType: Text.CurveRendering; anchors.centerIn: parent; width: Math.min(implicitWidth, parent.width - 30); elide: Text.ElideRight; text: cartaz.titulo; color: cartaz.cores.abismo; font { family: cartaz.cores.titulo; pixelSize: 18 } }
    }
}
