// Botão de tinta com texto ou desenho.
import QtQuick
import "Tinta.js" as Tinta

Item {
    id: botao
    property string texto: ""
    property string sinal: ""
    property string nome: texto
    property color cor: raiz.c.tinta
    property color corTexto: raiz.c.abismo
    property int semente: 1
    property real letra: 17 * raiz.e
    signal acionado
    readonly property bool dentro: mouse.hovered || activeFocus
    activeFocusOnTab: true
    Accessible.role: Accessible.Button
    Accessible.name: nome
    Keys.onReturnPressed: acionado()
    Keys.onEnterPressed: acionado()
    Keys.onSpacePressed: acionado()
    implicitHeight: 46 * raiz.e
    implicitWidth: texto ? rotulo.implicitWidth + 44 * raiz.e : implicitHeight
    Item {
        anchors.fill: parent
        rotation: botao.dentro ? (botao.texto ? -1.5 : -10) : 0
        scale: toque.pressed ? .94 : botao.dentro ? 1.06 : 1
        Behavior on rotation { NumberAnimation { duration: 200; easing.type: Easing.OutBack; easing.overshoot: 3 } }
        Behavior on scale { NumberAnimation { duration: 200; easing.type: Easing.OutBack; easing.overshoot: 3 } }
        Mancha { anchors.fill: parent; cor: botao.dentro ? raiz.c.espuma : botao.cor; desenho: botao.texto ? Tinta.poca(0, 0, width, height, botao.semente, 0, false) : Tinta.bolha(width / 2, height / 2, height / 2, botao.semente) }
        Text { id: rotulo; visible: botao.texto; anchors.centerIn: parent; text: botao.texto; color: botao.dentro ? raiz.c.abismo : botao.corTexto; font { family: raiz.letra; pixelSize: botao.letra; weight: Font.ExtraBold } }
        Mancha { visible: botao.sinal; width: 24; height: 24; anchors.centerIn: parent; scale: botao.height / 40; cor: "transparent"; grossura: 2.8; contorno: botao.dentro ? raiz.c.abismo : botao.corTexto; desenho: botao.sinal }
    }
    HoverHandler { id: mouse; cursorShape: Qt.PointingHandCursor }
    TapHandler { id: toque; onTapped: botao.acionado() }
}
