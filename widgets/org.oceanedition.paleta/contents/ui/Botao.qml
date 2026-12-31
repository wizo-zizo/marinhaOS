// Botão de tinta: gira 2°, cresce e troca os cantos com o mouse; achata no clique.
import QtQuick
import "Tinta.js" as Tinta

Item {
    id: botao
    required property var cores
    property string texto: ""
    property string sinal: ""           // desenho de 24x24, em traço
    property color cor: cores.abismo
    property color corTexto: cores.a
    property color corMouse: cores.espuma
    property color corTextoMouse: cores.abismo
    property int semente: 1
    property int letra: 13
    property bool redondo: texto === ""
    signal acionado
    readonly property bool dentro: mouse.hovered || activeFocus
    activeFocusOnTab: true
    Accessible.role: Accessible.Button
    Accessible.name: texto
    Accessible.onPressAction: acionado()
    Keys.onReturnPressed: acionado()
    Keys.onSpacePressed: acionado()
    implicitHeight: redondo ? 30 : letra + 17
    implicitWidth: redondo ? implicitHeight : rotulo.implicitWidth + 28

    Item {
        id: corpo
        anchors.fill: parent
        rotation: botao.dentro ? (botao.redondo ? -10 : -2) : 0
        scale: botao.dentro ? 1.06 : 1
        transform: Scale { id: aperto; origin.x: corpo.width / 2; origin.y: corpo.height; yScale: toque.pressed ? .82 : 1; xScale: toque.pressed ? 1.05 : 1 }
        Behavior on rotation { NumberAnimation { duration: botao.cores.parado ? 0 : 200; easing.type: Easing.OutBack; easing.overshoot: 3 } }
        Behavior on scale { NumberAnimation { duration: botao.cores.parado ? 0 : 200; easing.type: Easing.OutBack; easing.overshoot: 3 } }
        Mancha {
            anchors.fill: parent
            cor: toque.pressed ? botao.cores.espuma : botao.dentro ? botao.corMouse : botao.cor
            desenho: botao.redondo ? Tinta.bolha(width / 2, height / 2, height / 2, botao.semente)
                                   : Tinta.poca(0, 0, width, height, botao.semente + (botao.dentro ? 4 : 0), 0, false)
        }
        Text {
            id: rotulo
            visible: !botao.redondo
            anchors.centerIn: parent
            width: Math.min(implicitWidth, parent.width - 20)
            text: botao.texto; elide: Text.ElideRight
            color: botao.dentro ? botao.corTextoMouse : botao.corTexto
            font { family: botao.cores.texto; pixelSize: botao.letra; weight: Font.ExtraBold }
        }
        Mancha {
            visible: botao.sinal !== ""
            width: 24; height: 24; anchors.centerIn: parent; scale: botao.height / 30
            cor: "transparent"; grossura: 3; desenho: botao.sinal
            contorno: botao.dentro ? botao.corTextoMouse : botao.corTexto
        }
    }
    HoverHandler { id: mouse; cursorShape: Qt.PointingHandCursor }
    TapHandler { id: toque; gesturePolicy: TapHandler.ReleaseWithinBounds; onTapped: botao.acionado() }
}
