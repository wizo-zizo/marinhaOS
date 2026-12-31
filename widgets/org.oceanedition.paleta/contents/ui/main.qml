// Ícone da bandeja: troca o tema e o papel de parede sem terminal.
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasma5support as P5
import "Tinta.js" as Tinta
import "Paletas.js" as Paletas

PlasmoidItem {
    id: raiz
    Plasmoid.icon: "ocean-paleta-symbolic"
    Plasmoid.status: PlasmaCore.Types.ActiveStatus
    toolTipMainText: "Temas e papel de parede"
    toolTipSubText: "Troque as tintas do computador"
    property string trocando: ""
    property string emUso: ""
    onExpandedChanged: if (raiz.expanded) sistema.rodar("ocean-tema qual"), sistema.rodar("ocean-tema mesa")
    property var naMesa: []
    P5.DataSource {
        id: sistema
        engine: "executable"
        onNewData: (fonte, dados) => {
            disconnectSource(fonte);
            if (fonte.endsWith(" qual")) { raiz.emUso = dados.stdout.trim(); return; }
            if (fonte.includes("ocean-tema mesa")) { raiz.naMesa = dados.stdout.trim().split(/\s+/); return; }
            raiz.trocando = "";
            if (raiz.expanded) rodar("ocean-tema qual");
        }
        function rodar(c) { connectSource("$HOME/.local/bin/" + c); }
    }
    Plasmoid.contextualActions: [
        PlasmaCore.Action { text: "Trocar tema…"; icon.name: "ocean-paleta"; onTriggered: sistema.rodar("ocean-menu temas") },
        PlasmaCore.Action { text: "Trocar papel de parede…"; icon.name: "ocean-fundo"; onTriggered: sistema.rodar("ocean-menu fundos") }
    ]

    fullRepresentation: Item {
        id: folha
        Layout.preferredWidth: 340; Layout.preferredHeight: coluna.implicitHeight + 32
        Layout.minimumWidth: 300; Layout.minimumHeight: Layout.preferredHeight; Layout.maximumHeight: Layout.preferredHeight
        readonly property var tons: cores
        property int aba: 0
        Cores { id: cores }
        ColumnLayout {
            id: coluna
            anchors { left: parent.left; right: parent.right; top: parent.top; margins: 16 }
            spacing: 12
            Abas { cores: folha.tons; Layout.fillWidth: true; nomes: ["Tintas", "Área de trabalho"]; atual: folha.aba; onEscolhida: (q) => folha.aba = q }
            GridLayout {
                visible: folha.aba === 0
                columns: 2; columnSpacing: 10; rowSpacing: 10; Layout.fillWidth: true
                Repeater {
                    model: Paletas.lista
                    delegate: Item {
                        id: opcao
                        required property var modelData
                        readonly property bool emUso: raiz.emUso === modelData.chave
                        readonly property bool dentro: mouse.hovered || activeFocus
                        Layout.fillWidth: true; Layout.preferredHeight: 92
                        activeFocusOnTab: true
                        Accessible.role: Accessible.Button; Accessible.name: "Tema " + modelData.nome
                        Accessible.onPressAction: escolher()
                        Keys.onReturnPressed: escolher()
                        Keys.onSpacePressed: escolher()
                        function escolher() { raiz.trocando = modelData.chave; sistema.rodar("ocean-tema " + modelData.chave); }
                        scale: toque.pressed ? .95 : dentro ? 1.03 : 1
                        Behavior on scale { NumberAnimation { duration: cores.parado ? 0 : 180; easing.type: Easing.OutBack; easing.overshoot: 3 } }
                        Mancha { anchors.fill: parent; cor: opcao.modelData.fundo; contorno: opcao.emUso ? opcao.modelData.a : opcao.dentro ? cores.espuma : cores.meio; grossura: 3; desenho: Tinta.poca(2, 2, width - 4, height - 4, 5, 0, false) }
                        Mancha { x: 12; y: 10; width: 44; height: 40; cor: opcao.modelData.a; desenho: Tinta.respingo(22, 20, 14, 9, 6, 1.5) }
                        Mancha { x: 54; y: 22; width: 30; height: 28; cor: opcao.modelData.b; desenho: Tinta.respingo(14, 13, 9, 8, 9, 1.5) }
                        Text { anchors { right: parent.right; top: parent.top; margins: 12 } text: raiz.trocando === opcao.modelData.chave ? "…" : opcao.emUso ? "em uso" : ""; color: opcao.modelData.a; font { family: cores.texto; pixelSize: 11; weight: Font.ExtraBold } }
                        Text { anchors { left: parent.left; bottom: parent.bottom; leftMargin: 14; bottomMargin: 12 } text: opcao.modelData.nome; color: opcao.modelData.espuma; font { family: cores.titulo; pixelSize: 14 } }
                        HoverHandler { id: mouse; cursorShape: Qt.PointingHandCursor }
                        TapHandler { id: toque; gesturePolicy: TapHandler.ReleaseWithinBounds; onTapped: opcao.escolher() }
                    }
                }
            }
            Botao { visible: folha.aba === 0; cores: cores; Layout.fillWidth: true; texto: "Escolher papel de parede"; semente: 3; cor: cores.a; corTexto: cores.abismo; onAcionado: { raiz.expanded = false; sistema.rodar("ocean-menu fundos"); } }
            Botao { visible: folha.aba === 0; cores: cores; Layout.fillWidth: true; texto: "Voltar ao fundo do tema"; semente: 5; cor: cores.meio; corTexto: cores.espuma; onAcionado: sistema.rodar("ocean-tema fundo --padrao") }
            Text { visible: folha.aba === 1; Layout.fillWidth: true; wrapMode: Text.Wrap; text: "Ligue o que quiser ver na área de trabalho. Segure um deles com o mouse para mudar de lugar."; color: cores.nevoa; font { family: cores.texto; pixelSize: 12; weight: Font.Bold } }
            Repeater {
                model: [["arquivos", "Splatoon Archives", "Armas, personagens e lugares"], ["grizz", "Grizzco Bulletin", "Recados do chefe e missões"], ["roupa", "Fresh Gear", "Uma peça por dia"]]
                RowLayout {
                    required property var modelData
                    visible: folha.aba === 1; Layout.fillWidth: true; Layout.topMargin: 4; spacing: 12
                    Column {
                        Layout.fillWidth: true
                        Text { text: modelData[1]; color: cores.espuma; font { family: cores.texto; pixelSize: 14; weight: Font.Black } }
                        Text { text: modelData[2]; color: cores.nevoa; font { family: cores.texto; pixelSize: 12; weight: Font.Bold } }
                    }
                    Chave { cores: folha.tons; nome: modelData[1]; ligada: raiz.naMesa.includes(modelData[0]); onTrocada: (n) => { raiz.naMesa = n ? [...raiz.naMesa, modelData[0]] : raiz.naMesa.filter(x => x !== modelData[0]); sistema.rodar(`ocean-tema mesa ${modelData[0]} ${n ? "sim" : "nao"}`); } }
                }
            }
        }
    }
}
