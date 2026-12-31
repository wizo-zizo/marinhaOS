// Redes: Wi-Fi, cabo e VPN. Usa os mesmos modelos do widget de redes do KDE.
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.kirigami as Kirigami
import org.kde.kcmutils as KCMUtils
import org.kde.coreaddons as KCoreAddons
import org.kde.plasma.networkmanagement as PlasmaNM
import org.kde.networkmanager as NMQt
import "Tinta.js" as Tinta

PlasmoidItem {
    id: raiz
    Plasmoid.icon: icone.connectionIcon + "-symbolic"
    Plasmoid.busy: icone.connecting
    Plasmoid.status: PlasmaCore.Types.ActiveStatus
    toolTipMainText: "Redes"
    toolTipSubText: situacao.activeConnections
    switchWidth: 260; switchHeight: 260
    PlasmaNM.EnabledConnections { id: ligadas }
    PlasmaNM.AvailableDevices { id: aparelhos }
    PlasmaNM.NetworkStatus { id: situacao }
    PlasmaNM.ConnectionIcon { id: icone; connectivity: situacao.connectivity }
    PlasmaNM.Handler { id: mao }
    readonly property bool aviao: PlasmaNM.Configuration.airplaneModeEnabled
    function porAviao(sim) { mao.enableAirplaneMode(sim); PlasmaNM.Configuration.airplaneModeEnabled = sim; }
    Timer { interval: 10200; repeat: true; triggeredOnStart: true; running: raiz.expanded && !raiz.aviao; onTriggered: mao.requestScan() }
    PlasmaCore.Action { id: configurar; text: "Configurar redes…"; icon.name: "configure"; onTriggered: KCMUtils.KCMLauncher.openSystemSettings("kcm_networkmanagement") }
    Component.onCompleted: Plasmoid.setInternalAction("configure", configurar)

    fullRepresentation: Item {
        id: folha
        Layout.preferredWidth: 390; Layout.minimumWidth: 320
        Layout.preferredHeight: 460; Layout.minimumHeight: 320
        property string aberta: ""              // rede com o painel de baixo aberto
        Cores { id: tons }
        PlasmaNM.NetworkModel { id: rede }
        PlasmaNM.AppletProxyModel { id: vista; sourceModel: rede }
        Connections { target: raiz; function onExpandedChanged() { if (!raiz.expanded) { folha.aberta = ""; busca.texto = ""; vista.setFilterFixedString(""); } } }

        component Bloco: RowLayout {
            property alias rotulo: nome.text
            property alias ligada: chave.ligada
            signal trocada(bool nova)
            spacing: 8
            Chave { id: chave; cores: tons; nome: nome.text; onTrocada: (n) => parent.trocada(n) }
            Text { id: nome; color: tons.espuma; font { family: tons.texto; pixelSize: 13; weight: Font.ExtraBold } }
        }

        ColumnLayout {
            anchors { fill: parent; margins: 12 }
            spacing: 10
            Flow {
                Layout.fillWidth: true; spacing: 16
                Bloco { visible: aparelhos.wirelessDeviceAvailable; rotulo: "Wi-Fi"; ligada: !raiz.aviao && ligadas.wirelessEnabled; enabled: !raiz.aviao && ligadas.wirelessHwEnabled; onTrocada: (n) => mao.enableWireless(n) }
                Bloco { visible: aparelhos.modemDeviceAvailable; rotulo: "Dados móveis"; ligada: !raiz.aviao && ligadas.wwanEnabled; enabled: !raiz.aviao && ligadas.wwanHwEnabled; onTrocada: (n) => mao.enableWwan(n) }
                Bloco { visible: aparelhos.wirelessDeviceAvailable || aparelhos.modemDeviceAvailable; rotulo: "Modo avião"; ligada: raiz.aviao; onTrocada: (n) => raiz.porAviao(n) }
            }
            Rectangle {                          // wi-fi de hotel e aeroporto
                visible: situacao.connectivity === NMQt.NetworkManager.Portal
                Layout.fillWidth: true; Layout.preferredHeight: 44; color: tons.aviso; topLeftRadius: 13; topRightRadius: 7; bottomRightRadius: 14; bottomLeftRadius: 6
                Text { anchors { left: parent.left; leftMargin: 14; verticalCenter: parent.verticalCenter } text: "Esta rede pede uma entrada"; color: tons.abismo; font { family: tons.texto; pixelSize: 13; weight: Font.Black } }
                Botao { anchors { right: parent.right; rightMargin: 8; verticalCenter: parent.verticalCenter } cores: tons; texto: "Entrar"; onAcionado: Qt.openUrlExternally(situacao.networkCheckUrl) }
            }
            Campo { id: busca; cores: tons; Layout.fillWidth: true; Layout.rightMargin: 3; visible: lista.count > 6 || texto; dica: "Procurar rede"; onDigitado: vista.setFilterFixedString(texto) }
            ListView {
                id: lista
                Layout.fillWidth: true; Layout.fillHeight: true; clip: true; spacing: 6
                model: vista; boundsBehavior: Flickable.StopAtBounds
                section.property: "Section"
                section.delegate: Text { required property string section; text: section; color: tons.nevoa; topPadding: 6; bottomPadding: 4; leftPadding: 4; font { family: tons.titulo; pixelSize: 14 } }
                delegate: Item {
                    id: item
                    required property var model
                    required property int index
                    readonly property bool conectada: model.ConnectionState === PlasmaNM.Enums.Activated
                    readonly property bool mudando: model.ConnectionState === PlasmaNM.Enums.Activating || model.ConnectionState === PlasmaNM.Enums.Deactivating
                    readonly property bool desligada: model.ConnectionState === PlasmaNM.Enums.Deactivated
                    readonly property bool semFio: model.Type === PlasmaNM.Enums.Wireless
                    readonly property bool senhaSimples: [PlasmaNM.Enums.StaticWep, PlasmaNM.Enums.WpaPsk, PlasmaNM.Enums.Wpa2Psk, PlasmaNM.Enums.SAE].includes(model.SecurityType)
                    readonly property bool pedeSenha: !model.Uuid && semFio && senhaSimples
                    readonly property string chave: (model.ConnectionPath || "") + "|" + model.ItemUniqueName
                    readonly property bool aberto: folha.aberta === chave
                    property real baixa: 0
                    property real sobe: 0
                    width: ListView.view.width; implicitHeight: corpo.implicitHeight + 20
                    onAbertoChanged: { vista.setData(vista.index(index, 0), aberto && pedeSenha, PlasmaNM.NetworkModel.DelayModelUpdatesRole); if (aberto && pedeSenha) senha.focar(); }
                    function agir() {
                        if (!desligada) { mao.deactivateConnection(model.ConnectionPath, model.DevicePath); return; }
                        if (model.Uuid) { mao.activateConnection(model.ConnectionPath, model.DevicePath, model.SpecificPath); return; }
                        if (!pedeSenha) { mao.addAndActivateConnection(model.DevicePath, model.SpecificPath); return; }
                        if (aberto && senha.valido) { mao.addAndActivateConnection(model.DevicePath, model.SpecificPath, senha.texto); senha.texto = ""; folha.aberta = ""; }
                        else folha.aberta = chave;
                    }
                    Timer {
                        property double r: 0
                        property double t: 0
                        interval: 2000; repeat: true; triggeredOnStart: true; running: raiz.expanded && item.conectada
                        onRunningChanged: rede.setDeviceStatisticsRefreshRateMs(item.model.DevicePath, running ? 2000 : 0)
                        onTriggered: { if (r) { item.baixa = (item.model.RxBytes - r) / 2; item.sobe = (item.model.TxBytes - t) / 2; } r = item.model.RxBytes; t = item.model.TxBytes; }
                    }
                    Rectangle {
                        anchors.fill: parent
                        color: item.conectada ? tons.a : item.aberto || passando.hovered ? tons.meio : "transparent"
                        border { width: 2.5; color: item.conectada ? "#000000" : item.aberto ? tons.a : "transparent" }
                        topLeftRadius: 14; topRightRadius: 7; bottomRightRadius: 15; bottomLeftRadius: 6
                        Listras { anchors { fill: parent; margins: 5 } visible: item.conectada || item.mudando; andando: !tons.parado && (item.mudando || raiz.expanded); cor: item.conectada ? "#ffffff" : tons.a; forca: .17 }
                    }
                    HoverHandler { id: passando }
                    readonly property color letra: conectada ? tons.abismo : tons.espuma
                    ColumnLayout {
                        id: corpo
                        anchors { left: parent.left; right: parent.right; top: parent.top; margins: 10 }
                        spacing: 8
                        RowLayout {
                            spacing: 10
                            Kirigami.Icon { implicitWidth: 28; implicitHeight: 28; source: item.model.ConnectionIcon; isMask: item.conectada; color: item.conectada ? tons.abismo : "transparent" }
                            ColumnLayout {
                                spacing: 0; Layout.fillWidth: true
                                Text { Layout.fillWidth: true; text: item.model.ItemUniqueName; textFormat: Text.PlainText; elide: Text.ElideRight; color: item.letra; font { family: tons.texto; pixelSize: 14; weight: Font.Black } }
                                Text {
                                    Layout.fillWidth: true; visible: text; elide: Text.ElideRight; color: item.conectada ? tons.abismo : tons.nevoa; font { family: tons.texto; pixelSize: 11; weight: Font.Bold }
                                    text: item.mudando ? (item.model.Type === PlasmaNM.Enums.Vpn ? item.model.VpnState : item.model.DeviceState)
                                        : item.conectada ? `↓ ${KCoreAddons.Format.formatByteSize(item.baixa)}/s   ↑ ${KCoreAddons.Format.formatByteSize(item.sobe)}/s`
                                        : item.model.Uuid ? item.model.LastUsed : item.semFio && item.model.SecurityType === PlasmaNM.Enums.NoneSecurity ? "Rede aberta" : ""
                                }
                            }
                            Botao { visible: item.model.Uuid || item.conectada; cores: tons; implicitHeight: 26; semente: item.index + 3; cor: "transparent"; corTexto: item.letra; corMouse: item.conectada ? tons.abismo : tons.a; corTextoMouse: item.conectada ? tons.a : tons.abismo; Accessible.name: "Detalhes"; sinal: item.aberto ? "M5 15L12 8L19 15" : "M5 9L12 16L19 9"; onAcionado: folha.aberta = item.aberto ? "" : item.chave }
                            Botao { cores: tons; letra: 12; semente: item.index + 1; texto: item.desligada ? "Conectar" : item.mudando ? "Cancelar" : "Desligar"; cor: tons.abismo; corTexto: tons.a; onAcionado: item.agir() }
                        }
                        RowLayout {
                            visible: item.aberto && item.pedeSenha; spacing: 8
                            Campo { id: senha; cores: tons; Layout.fillWidth: true; Layout.rightMargin: 3; segredo: true; dica: "Senha da rede"; validador: RegularExpressionValidator { regularExpression: item.model.SecurityType === PlasmaNM.Enums.StaticWep ? /^(?:.{5}|[0-9a-fA-F]{10}|.{13}|[0-9a-fA-F]{26})$/ : /^(?:.{8,64})$/ } onPronto: item.agir() }
                            Botao { cores: tons; texto: "Mergulhar"; enabled: senha.valido; opacity: enabled ? 1 : .4; cor: tons.a; corTexto: tons.abismo; onAcionado: item.agir() }
                        }
                        GridLayout {
                            visible: item.aberto && !item.pedeSenha; Layout.fillWidth: true; columns: 2; columnSpacing: 14; rowSpacing: 2
                            Repeater {
                                model: item.aberto && !item.pedeSenha ? item.model.ConnectionDetailsModel : null
                                Text {
                                    required property var model
                                    readonly property string nome: model.detailLabel ?? model.DetailLabel ?? model.label ?? ""
                                    readonly property string valor: model.detailValue ?? model.DetailValue ?? model.value ?? ""
                                    Layout.columnSpan: 2; Layout.fillWidth: true; visible: valor !== ""; wrapMode: Text.Wrap; textFormat: Text.PlainText
                                    text: nome ? `${nome}: ${valor}` : valor; color: item.letra; font { family: tons.texto; pixelSize: 12; weight: Font.Bold }
                                }
                            }
                        }
                        RowLayout {
                            visible: item.aberto && item.model.Uuid !== ""; spacing: 8
                            Botao { cores: tons; letra: 12; semente: 4; texto: "Editar"; cor: tons.abismo; corTexto: tons.espuma; onAcionado: { raiz.expanded = false; KCMUtils.KCMLauncher.openSystemSettings("kcm_networkmanagement", ["--args", "Uuid=" + item.model.Uuid]); } }
                            Botao {
                                property bool certeza: false
                                visible: item.semFio; cores: tons; letra: 12; semente: 8; texto: certeza ? "Esquecer mesmo?" : "Esquecer"; cor: certeza ? tons.erro : tons.abismo; corTexto: certeza ? tons.abismo : tons.espuma
                                onAcionado: { if (certeza) mao.removeConnection(item.model.ConnectionPath); else certeza = true; }
                                Timer { running: parent.certeza; interval: 3000; onTriggered: parent.certeza = false }
                            }
                        }
                    }
                }
                Text {
                    anchors.centerIn: parent; width: parent.width - 40; visible: lista.count === 0; horizontalAlignment: Text.AlignHCenter; wrapMode: Text.Wrap
                    text: raiz.aviao ? "Modo avião ligado" : aparelhos.wirelessDeviceAvailable && !ligadas.wirelessEnabled ? "O Wi-Fi está desligado" : busca.texto ? "Nenhuma rede com esse nome" : "Procurando redes…"
                    color: tons.nevoa; font { family: tons.texto; pixelSize: 14; weight: Font.Bold }
                }
            }
            Botao { cores: tons; Layout.fillWidth: true; texto: "Mais ajustes de rede"; semente: 6; cor: tons.meio; corTexto: tons.espuma; onAcionado: { raiz.expanded = false; configurar.trigger(); } }
        }
    }
}
