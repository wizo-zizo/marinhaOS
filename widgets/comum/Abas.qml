// Abas inclinadas: a escolhida vira um bloco de tinta com faixas.
import QtQuick
import QtQuick.Layouts

RowLayout {
    id: abas
    required property var cores
    property var nomes: []
    property int atual: 0
    signal escolhida(int qual)
    spacing: 6
    Repeater {
        model: abas.nomes
        Item {
            id: aba
            required property string modelData
            required property int index
            readonly property bool ligada: abas.atual === index
            Layout.fillWidth: true; Layout.preferredHeight: 32
            activeFocusOnTab: true
            Accessible.role: Accessible.PageTab; Accessible.name: modelData
            Keys.onReturnPressed: abas.escolhida(index)
            Keys.onSpacePressed: abas.escolhida(index)
            Rectangle {
                id: bloco
                anchors { fill: parent; leftMargin: 4; rightMargin: 4 }
                color: aba.ligada ? abas.cores.a : mouse.hovered ? abas.cores.recife : abas.cores.meio
                topLeftRadius: 9; topRightRadius: 5; bottomRightRadius: 9; bottomLeftRadius: 5
                border { width: 2.5; color: aba.activeFocus ? abas.cores.espuma : "#000000" }
                transform: Matrix4x4 { matrix: Qt.matrix4x4(1, -.18, 0, 3, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1) }
                Listras { anchors { fill: parent; margins: 2.5 } visible: aba.ligada; andando: !abas.cores.parado; forca: .2 }
            }
            Text { anchors.centerIn: parent; width: parent.width - 20; horizontalAlignment: Text.AlignHCenter; elide: Text.ElideRight; text: aba.modelData; color: aba.ligada ? abas.cores.abismo : abas.cores.espuma; font { family: abas.cores.texto; pixelSize: 13; weight: Font.Black } }
            HoverHandler { id: mouse; cursorShape: Qt.PointingHandCursor }
            TapHandler { onTapped: abas.escolhida(aba.index) }
        }
    }
}
