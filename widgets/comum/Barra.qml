// Barra de ajuste: tinta enchendo o trilho, com faixas correndo e ponta respingada.
import QtQuick

Item {
    id: barra
    required property var cores
    property real valor: 0          // de 0 a 1
    property bool ajustavel: true
    property bool apagada: false
    property string nome: ""
    property color cor: cores.a
    signal movido(real novo)
    signal solto
    implicitHeight: 24; implicitWidth: 160
    activeFocusOnTab: ajustavel
    Accessible.role: ajustavel ? Accessible.Slider : Accessible.ProgressBar
    Accessible.name: nome
    Keys.onLeftPressed: movido(Math.max(0, valor - .05))
    Keys.onRightPressed: movido(Math.min(1, valor + .05))
    readonly property color tom: apagada ? cores.nevoa : cor

    Rectangle {                      // trilho
        id: trilho
        anchors { left: parent.left; right: parent.right; verticalCenter: parent.verticalCenter }
        height: 16; color: barra.cores.abismo
        topLeftRadius: 8; topRightRadius: 5; bottomRightRadius: 9; bottomLeftRadius: 5
        border { width: 2.5; color: barra.activeFocus ? barra.cores.espuma : barra.cores.meio }
        Item {
            anchors { left: parent.left; top: parent.top; bottom: parent.bottom; margins: 2.5 }
            width: Math.max(0, (parent.width - 5) * Math.min(1, barra.valor)); clip: true
            Rectangle { anchors.fill: parent; color: barra.tom; topLeftRadius: 6; bottomLeftRadius: 4; topRightRadius: barra.valor > .98 ? 4 : 0; bottomRightRadius: barra.valor > .98 ? 7 : 0 }
            Listras { anchors.fill: parent; andando: !barra.apagada && !barra.cores.parado; forca: .24; passo: 16 }
        }
        Repeater {                    // respingo na frente da tinta
            model: barra.valor > .02 && barra.valor < .97 ? [[3, 3, 3], [7, 8, 2.2], [2, 10.5, 2.4]] : []
            Rectangle { required property var modelData; x: 2.5 + (trilho.width - 5) * barra.valor + modelData[0] - 4; y: modelData[1] - .5; width: modelData[2] * 2; height: width; radius: width / 2; color: barra.tom }
        }
    }
    Mancha {
        visible: barra.ajustavel
        width: 24; height: 24; anchors.verticalCenter: parent.verticalCenter
        x: Math.min(1, barra.valor) * (barra.width - 24)
        cor: barra.cores.espuma; contorno: "#000000"; grossura: 3
        desenho: "M12 2C18 1.6 22 6 22 12S18 22.4 11.6 22S2 18 2.2 11.6S6 2.4 12 2Z"
        scale: toque.pressed ? .9 : mouse.hovered ? 1.14 : 1; rotation: barra.valor * 180
        Behavior on scale { NumberAnimation { duration: barra.cores.parado ? 0 : 160; easing.type: Easing.OutBack } }
    }
    HoverHandler { id: mouse; enabled: barra.ajustavel; cursorShape: Qt.PointingHandCursor }
    MouseArea {
        id: toque
        anchors.fill: parent; enabled: barra.ajustavel; preventStealing: true
        function mover(x) { barra.movido(Math.max(0, Math.min(1, (x - 12) / (width - 24)))); }
        onPressed: (m) => mover(m.x)
        onPositionChanged: (m) => { if (pressed) mover(m.x); }
        onReleased: barra.solto()
        onWheel: (r) => { barra.movido(Math.max(0, Math.min(1, barra.valor + (r.angleDelta.y > 0 ? .05 : -.05)))); barra.solto(); }
    }
}
