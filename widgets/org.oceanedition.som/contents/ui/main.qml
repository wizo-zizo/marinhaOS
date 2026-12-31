// Som: escolha de saída e entrada, volumes e programas. Usa os mesmos modelos do widget de volume do KDE.
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.kirigami as Kirigami
import org.kde.kcmutils as KCMUtils
import org.kde.plasma.private.volume
import "Tinta.js" as Tinta

PlasmoidItem {
    id: raiz
    readonly property var saida: PreferredDevice.sink
    readonly property int cheio: 65536      // 100% no PulseAudio
    readonly property bool temSaida: !!saida && saida.name !== "auto_null"
    function pct(v) { return Math.round(v / raiz.cheio * 100); }
    Plasmoid.icon: (temSaida ? AudioIcon.forVolume(pct(saida.volume), saida.muted, "") : AudioIcon.forVolume(0, true, ""))
    Plasmoid.status: PlasmaCore.Types.ActiveStatus
    toolTipMainText: !temSaida ? "Sem saída de som" : saida.muted ? "Som desligado" : `Volume em ${pct(saida.volume)}%`
    toolTipSubText: temSaida ? `${saida.description || saida.name}\nRole para ajustar, clique do meio para silenciar` : ""
    switchWidth: 260; switchHeight: 220
    GlobalConfig { id: ajustes }
    VolumeFeedback { id: bipe }
    SinkModel { id: todasSaidas }
    SourceModel { id: todasEntradas }
    SinkInputModel { id: tocando }
    SourceOutputModel { id: gravando }
    Filtro { id: saidas; sourceModel: todasSaidas }
    Filtro { id: entradas; sourceModel: todasEntradas }
    Filtro { id: programas; sourceModel: tocando; aparelhos: false }
    Filtro { id: gravadores; sourceModel: gravando; aparelhos: false }
    PlasmaCore.Action { id: configurar; text: "Configurar som…"; icon.name: "configure"; onTriggered: KCMUtils.KCMLauncher.openSystemSettings("kcm_pulseaudio") }
    Component.onCompleted: Plasmoid.setInternalAction("configure", configurar)

    compactRepresentation: MouseArea {
        property bool aberto: false
        property int roda: 0
        hoverEnabled: true; acceptedButtons: Qt.LeftButton | Qt.MiddleButton
        onPressed: aberto = raiz.expanded
        onClicked: (m) => { if (m.button === Qt.MiddleButton) GlobalService.globalMuteSinks(); else raiz.expanded = !aberto; }
        onWheel: (r) => {
            roda += (r.inverted ? -1 : 1) * r.angleDelta.y;
            while (roda >= 120) { roda -= 120; GlobalService.volumeUp(); }
            while (roda <= -120) { roda += 120; GlobalService.volumeDown(); }
        }
        Kirigami.Icon { anchors.fill: parent; source: Plasmoid.icon; active: parent.containsMouse }
    }

    fullRepresentation: Item {
        id: folha
        Layout.preferredWidth: 390; Layout.minimumWidth: 320
        Layout.preferredHeight: 430; Layout.minimumHeight: 300
        property int aba: 0
        Cores { id: tons }

        component Linha: Item {                 // um aparelho ou programa
            id: linha
            required property var model
            property bool aparelho: true
            property bool entrada: false
            property var irmaos: null
            property bool escolhendo: false
            readonly property var obj: model.PulseObject
            readonly property bool padrao: aparelho && (obj?.default ?? false)
            readonly property string nome: aparelho ? (obj?.description || obj?.name || "Aparelho") : (model.Client?.name || model.Name || "Programa")
            readonly property var portas: aparelho ? (model.Ports ?? []) : []
            readonly property bool temMais: aparelho ? portas.length > 1 : (irmaos?.count ?? 0) > 1
            width: ListView.view ? ListView.view.width : (parent ? parent.width : 0)
            implicitHeight: corpo.implicitHeight + 22
            Rectangle {
                anchors.fill: parent
                color: linha.padrao ? tons.meio : "transparent"
                border { width: 2.5; color: linha.padrao ? tons.a : passando.hovered ? tons.recife : "transparent" }
                topLeftRadius: 14; topRightRadius: 7; bottomRightRadius: 15; bottomLeftRadius: 6
            }
            HoverHandler { id: passando }
            ColumnLayout {
                id: corpo
                anchors { left: parent.left; right: parent.right; top: parent.top; margins: 11 }
                spacing: 7
                RowLayout {
                    spacing: 9
                    Mancha {                    // bolinha de escolha
                        visible: linha.aparelho; implicitWidth: 22; implicitHeight: 22
                        cor: linha.padrao ? tons.a : tons.abismo; contorno: linha.padrao ? tons.a : tons.nevoa; grossura: 2.5
                        desenho: Tinta.bolha(11, 11, 8.6, 4)
                        Mancha { visible: linha.padrao; anchors.fill: parent; cor: tons.abismo; desenho: Tinta.bolha(11, 11, 3.8, 6) }
                    }
                    Kirigami.Icon { visible: !linha.aparelho; implicitWidth: 26; implicitHeight: 26; source: linha.model.IconName || (linha.entrada ? "audio-input-microphone" : "audio-volume-high") }
                    Text { Layout.fillWidth: true; text: linha.nome; textFormat: Text.PlainText; elide: Text.ElideRight; color: tons.espuma; font { family: tons.texto; pixelSize: 14; weight: linha.padrao ? Font.Black : Font.Bold } }
                    Botao { visible: linha.temMais; cores: tons; implicitHeight: 24; semente: 7; cor: "transparent"; corTexto: tons.nevoa; corMouse: tons.a; sinal: linha.escolhendo ? "M5 15L12 8L19 15" : "M5 9L12 16L19 9"; Accessible.name: linha.aparelho ? "Escolher conector" : "Escolher aparelho"; onAcionado: linha.escolhendo = !linha.escolhendo }
                }
                RowLayout {
                    visible: linha.model.HasVolume !== false
                    spacing: 9
                    Botao {
                        cores: tons; implicitHeight: 28; semente: 3
                        cor: linha.model.Muted ? tons.b : tons.abismo; corTexto: linha.model.Muted ? tons.abismo : tons.espuma
                        Accessible.name: linha.model.Muted ? "Ligar o som" : "Silenciar"
                        sinal: linha.entrada ? "M12 3C9.8 3 8.6 4.6 8.6 6.6V11.4C8.6 13.6 9.8 15 12 15S15.4 13.6 15.4 11.4V6.6C15.4 4.6 14.2 3 12 3ZM5 11.4C5 15.6 8 18 12 18S19 15.6 19 11.4M12 18V21.4" + (linha.model.Muted ? "M4 20.5L20 3.5" : "")
                                             : "M3 9.6V14.4H7L12 19V5L7 9.6Z" + (linha.model.Muted ? "M16 9L21 15M21 9L16 15" : "M15.6 9C17 10.6 17 13.4 15.6 15M18.6 6.4C21.6 9.4 21.6 14.6 18.6 17.6")
                        onAcionado: linha.model.Muted = !linha.model.Muted
                    }
                    Barra {
                        id: barra
                        cores: tons; Layout.fillWidth: true; nome: "Volume de " + linha.nome
                        readonly property real teto: linha.model.Volume > raiz.cheio * 1.01 ? raiz.cheio * 1.5 : raiz.cheio
                        valor: linha.model.Volume / teto; apagada: linha.model.Muted; ajustavel: linha.model.VolumeWritable !== false
                        cor: raiz.pct(linha.model.Volume) > 100 ? tons.aviso : linha.aparelho ? tons.a : tons.b
                        onMovido: (v) => { linha.model.Volume = Math.round(v * teto); linha.model.Muted = v === 0; }
                        onSolto: if (linha.aparelho && !linha.entrada && ajustes.audioFeedback) bipe.play(linha.model.Index)
                    }
                    Text { Layout.preferredWidth: 42; horizontalAlignment: Text.AlignRight; text: raiz.pct(linha.model.Volume) + "%"; color: barra.apagada ? tons.nevoa : tons.espuma; font { family: tons.titulo; pixelSize: 14 } }
                }
                Flow {                          // conectores do aparelho, ou para onde o programa manda o som
                    visible: linha.escolhendo; Layout.fillWidth: true; spacing: 6
                    Repeater {
                        model: !linha.escolhendo ? 0 : linha.aparelho ? linha.portas : linha.irmaos
                        Botao {
                            required property int index
                            required property var model
                            readonly property var item: linha.aparelho ? linha.portas[index] : model
                            readonly property bool usado: linha.aparelho ? linha.model.ActivePortIndex === index : linha.model.DeviceIndex === item.Index
                            visible: !linha.aparelho || item.availability !== 1
                            cores: tons; letra: 12; semente: index + 2; texto: (linha.aparelho ? item.description : item.Description) || "?"
                            width: Math.min(implicitWidth, corpo.width)
                            cor: usado ? tons.a : tons.abismo; corTexto: usado ? tons.abismo : tons.espuma
                            onAcionado: { if (linha.aparelho) linha.model.ActivePortIndex = index; else linha.obj.deviceIndex = item.Index; linha.escolhendo = false; }
                        }
                    }
                }
            }
            TapHandler { enabled: linha.aparelho && !linha.padrao; gesturePolicy: TapHandler.DragThreshold; onTapped: (p) => { if (p.position.y < 38) linha.obj.default = true; } }
        }
        component Secao: Text { color: tons.nevoa; topPadding: 6; bottomPadding: 2; leftPadding: 4; font { family: tons.titulo; pixelSize: 14 } }
        component Vazio: Text { width: parent ? parent.width : 0; horizontalAlignment: Text.AlignHCenter; topPadding: 26; bottomPadding: 20; wrapMode: Text.Wrap; color: tons.nevoa; font { family: tons.texto; pixelSize: 14; weight: Font.Bold } }

        ColumnLayout {
            anchors { fill: parent; margins: 12 }
            spacing: 10
            Abas { cores: tons; Layout.fillWidth: true; nomes: ["Saídas", "Entradas", "Programas"]; atual: folha.aba; onEscolhida: (q) => folha.aba = q }
            Flickable {
                Layout.fillWidth: true; Layout.fillHeight: true; clip: true
                contentHeight: lista.implicitHeight; boundsBehavior: Flickable.StopAtBounds
                Column {
                    id: lista
                    width: parent.width; spacing: 6
                    Repeater { model: folha.aba === 0 ? saidas : null; Linha { width: lista.width } }
                    Vazio { visible: folha.aba === 0 && saidas.count === 0; text: "Nenhuma saída de som por aqui" }
                    Repeater { model: folha.aba === 1 ? entradas : null; Linha { width: lista.width; entrada: true } }
                    Vazio { visible: folha.aba === 1 && entradas.count === 0; text: "Nenhum microfone por aqui" }
                    Secao { visible: folha.aba === 2 && programas.count > 0; text: "Tocando" }
                    Repeater { model: folha.aba === 2 ? programas : null; Linha { width: lista.width; aparelho: false; irmaos: saidas } }
                    Secao { visible: folha.aba === 2 && gravadores.count > 0; text: "Gravando" }
                    Repeater { model: folha.aba === 2 ? gravadores : null; Linha { width: lista.width; aparelho: false; entrada: true; irmaos: entradas } }
                    Vazio { visible: folha.aba === 2 && programas.count + gravadores.count === 0; text: "Mar em silêncio: nenhum programa tocando" }
                }
            }
            Botao { cores: tons; Layout.fillWidth: true; texto: "Mais ajustes de som"; semente: 6; cor: tons.meio; corTexto: tons.espuma; onAcionado: { raiz.expanded = false; configurar.trigger(); } }
        }
    }
}
