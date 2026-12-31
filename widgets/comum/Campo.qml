// Campo de texto: contorno grosso e sombra dura.
import QtQuick

Item {
    id: campo
    required property var cores
    property alias texto: linha.text
    property alias validador: linha.validator
    property alias valido: linha.acceptableInput
    property string dica: ""
    property bool segredo: false
    signal pronto
    signal digitado
    function focar() { linha.forceActiveFocus(); }
    implicitHeight: 38; implicitWidth: 180
    Rectangle { anchors { fill: caixa; leftMargin: 3; topMargin: 3; rightMargin: -3; bottomMargin: -3 } color: "#000000"; opacity: .55; topLeftRadius: 11; topRightRadius: 8; bottomRightRadius: 12; bottomLeftRadius: 7 }
    Rectangle { id: caixa; anchors.fill: parent; color: campo.cores.abismo; border { width: 2.5; color: linha.activeFocus ? campo.cores.a : campo.cores.recife } topLeftRadius: 11; topRightRadius: 8; bottomRightRadius: 12; bottomLeftRadius: 7 }
    Text { anchors { left: parent.left; leftMargin: 14; verticalCenter: parent.verticalCenter } visible: !linha.text; text: campo.dica; color: campo.cores.nevoa; font { family: campo.cores.texto; pixelSize: 14; weight: Font.Bold } }
    TextInput {
        id: linha
        anchors { fill: parent; leftMargin: 14; rightMargin: campo.segredo ? 40 : 12 }
        verticalAlignment: TextInput.AlignVCenter; clip: true; activeFocusOnTab: true
        color: campo.cores.espuma; selectionColor: campo.cores.a; selectedTextColor: campo.cores.abismo
        echoMode: campo.segredo && !olho.vendo ? TextInput.Password : TextInput.Normal; passwordCharacter: "●"
        font { family: campo.cores.texto; pixelSize: 14; weight: Font.Bold }
        Accessible.name: campo.dica
        onAccepted: campo.pronto()
        onTextEdited: campo.digitado()
    }
    Mancha {
        id: olho
        property bool vendo: false
        visible: campo.segredo && linha.text; width: 24; height: 24; anchors { right: parent.right; rightMargin: 10; verticalCenter: parent.verticalCenter }
        cor: "transparent"; contorno: vendo ? campo.cores.a : campo.cores.nevoa; grossura: 2.4; scale: .85
        desenho: "M2 12C5 6.5 8.5 4.8 12 4.8S19 6.5 22 12C19 17.5 15.5 19.2 12 19.2S5 17.5 2 12ZM9 12a3 3 0 1 1 6 0a3 3 0 1 1 -6 0Z"
        TapHandler { onTapped: olho.vendo = !olho.vendo }
        HoverHandler { cursorShape: Qt.PointingHandCursor }
    }
}
