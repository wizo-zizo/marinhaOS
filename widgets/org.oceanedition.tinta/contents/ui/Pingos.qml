// A janela transparente onde os pingos caem. Só existe enquanto há avisos.
import QtQuick
import org.kde.layershell as LayerShell
import org.kde.notificationmanager as NM

Window {
    id: janela
    readonly property var cores: tintas
    required property var modelo
    required property string canto
    required property int prazo
    readonly property bool embaixo: canto.startsWith("baixo")
    property bool digitando: false      // só pega o teclado para responder uma mensagem
    property int folga: 0       // segura o tamanho enquanto o último pingo some
    width: 430
    height: Math.max(80, Math.min(lista.contentHeight, Screen.height * .8), folga)
    visible: modelo.count > 0 || saindo.running
    color: "transparent"
    flags: Qt.FramelessWindowHint
    title: "Pingos de tinta"

    LayerShell.Window.layer: LayerShell.Window.LayerOverlay
    LayerShell.Window.scope: "notification"
    LayerShell.Window.keyboardInteractivity: digitando ? LayerShell.Window.KeyboardInteractivityOnDemand : LayerShell.Window.KeyboardInteractivityNone
    LayerShell.Window.activateOnShow: false      // um aviso nunca tira o foco da janela em uso
    LayerShell.Window.anchors: (embaixo ? LayerShell.Window.AnchorBottom : LayerShell.Window.AnchorTop)
        | (canto === "centro" ? 0 : canto.endsWith("esquerda") ? LayerShell.Window.AnchorLeft : LayerShell.Window.AnchorRight)
    LayerShell.Window.margins.top: 10
    LayerShell.Window.margins.bottom: 6
    LayerShell.Window.margins.right: 6
    LayerShell.Window.margins.left: 6

    Cores { id: tintas }
    ListView {
        id: lista
        anchors.fill: parent
        interactive: false; spacing: -8
        verticalLayoutDirection: janela.embaixo ? ListView.BottomToTop : ListView.TopToBottom
        model: janela.modelo
        delegate: Pingo { width: lista.width; cores: janela.cores; modelo: janela.modelo; prazoPadrao: janela.prazo; onQuerDigitar: sim => janela.digitando = sim }
        displaced: Transition { NumberAnimation { property: "y"; duration: janela.cores.parado ? 0 : 260; easing.type: Easing.OutBack } }
    }
    Connections {
        target: janela.modelo
        function onRowsAboutToBeRemoved() { janela.folga = janela.height; saindo.restart(); }
    }
    Timer { id: saindo; interval: 480; onTriggered: janela.folga = 0 }
}
