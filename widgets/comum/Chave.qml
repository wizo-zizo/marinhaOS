// Chave liga/desliga com faixas de tinta quando ligada.
import QtQuick

Item {
    id: chave
    required property var cores
    property bool ligada: false
    property string nome: ""
    signal trocada(bool nova)
    implicitWidth: 56; implicitHeight: 28
    opacity: enabled ? 1 : .45
    activeFocusOnTab: true
    Accessible.role: Accessible.CheckBox; Accessible.name: nome; Accessible.checkable: true; Accessible.checked: ligada
    Accessible.onPressAction: trocada(!ligada)
    Keys.onSpacePressed: trocada(!ligada)
    Keys.onReturnPressed: trocada(!ligada)
    Rectangle {
        anchors.fill: parent
        color: chave.ligada ? chave.cores.a : chave.cores.abismo
        topLeftRadius: 10; topRightRadius: 7; bottomRightRadius: 11; bottomLeftRadius: 6
        border { width: 2.5; color: mouse.hovered || chave.activeFocus ? chave.cores.espuma : chave.ligada ? "#000000" : chave.cores.recife }
        Listras { anchors { fill: parent; margins: 3 } visible: chave.ligada; andando: !chave.cores.parado; forca: .26; passo: 14 }
        Rectangle {
            width: 24; height: 24; anchors.verticalCenter: parent.verticalCenter
            x: chave.ligada ? parent.width - width - 2 : 2
            color: chave.ligada ? chave.cores.espuma : chave.cores.nevoa
            topLeftRadius: 9; topRightRadius: 6; bottomRightRadius: 10; bottomLeftRadius: 5
            border { width: 3; color: "#000000" }
            rotation: chave.ligada ? 8 : -4
            Behavior on x { NumberAnimation { duration: chave.cores.parado ? 0 : 180; easing.type: Easing.OutBack } }
            Behavior on rotation { NumberAnimation { duration: chave.cores.parado ? 0 : 180 } }
        }
    }
    HoverHandler { id: mouse; cursorShape: Qt.PointingHandCursor }
    TapHandler { onTapped: chave.trocada(!chave.ligada) }
}
