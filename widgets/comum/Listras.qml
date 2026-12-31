// Faixas de barra de carregamento que correm devagar por cima de uma cor.
import QtQuick

Item {
    id: listras
    property color cor: "#ffffff"
    property real forca: .2
    property bool andando: true
    property int passo: 22
    clip: true
    Item {
        id: esteira
        height: parent.height; width: parent.width + 2 * listras.passo; x: -listras.passo
        Repeater {
            model: Math.ceil((esteira.width + listras.height) / listras.passo) + 1
            Rectangle {
                required property int index
                width: listras.passo / 2; height: listras.height * 1.5 + 8
                y: -listras.height * .25 - 4; x: index * listras.passo - listras.height * .5
                color: listras.cor; opacity: listras.forca; antialiasing: true
                transform: Matrix4x4 { matrix: Qt.matrix4x4(1, -1, 0, listras.height, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1) }
            }
        }
        NumberAnimation on x { running: listras.andando && listras.visible; from: -listras.passo; to: 0; duration: 1200; loops: Animation.Infinite }
    }
}
