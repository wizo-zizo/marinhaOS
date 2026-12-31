import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.clock
import "Tinta.js" as Tinta
import "Tempo.js" as Tempo

PlasmoidItem {
    id: raiz
    readonly property bool emPe: Plasmoid.formFactor === PlasmaCore.Types.Vertical
    readonly property bool naMesa: Plasmoid.formFactor === PlasmaCore.Types.Planar
    Clock { id: relogio }
    readonly property date agora: relogio.dateTime
    Plasmoid.backgroundHints: PlasmaCore.Types.DefaultBackground
    toolTipMainText: Qt.formatTime(agora, "hh:mm")
    toolTipSubText: agora.toLocaleDateString(Qt.locale("pt_BR"), Locale.LongFormat) + (ceu ? `\n${Plasmoid.configuration.cidade}: ${Math.round(ceu.current.temperature_2m)}°, ${Tempo.nome(ceu.current.weather_code, !!ceu.current.is_day).toLowerCase()}` : "")
    // ---- previsão do tempo: Open-Meteo, sem cadastro; nada é pedido enquanto não houver cidade
    readonly property var endereco: ["https://geocoding-api.open-meteo.com/v1/search", "https://api.open-meteo.com/v1/forecast"]
    property var ceu: null
    property string ceuEstado: ""
    property double ceuQuando: 0
    function olharCeu(jaMudou) {
        const c = Plasmoid.configuration;
        if (!c.cidade) return;
        if (jaMudou) ceu = null;
        ceuEstado = "buscando"; const pedido = c.cidade;
        Tempo.buscar(`${endereco[1]}?latitude=${c.latitude}&longitude=${c.longitude}&current=temperature_2m,is_day,weather_code&daily=weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max&timezone=auto&forecast_days=5`,
            d => { if (pedido !== c.cidade || !d.current || !d.daily) return; ceu = d; ceuEstado = ""; ceuQuando = Date.now(); },
            () => { ceuEstado = "erro"; if (Date.now() - ceuQuando > 6 * 3600e3) ceu = null; });
    }
    Timer { interval: raiz.ceuEstado === "erro" ? 120000 : 1800000; repeat: true; running: Plasmoid.configuration.cidade !== ""; onTriggered: raiz.olharCeu() }
    onExpandedChanged: if (raiz.expanded && Date.now() - ceuQuando > 1200000) olharCeu()
    Component.onCompleted: olharCeu()
    preferredRepresentation: naMesa ? fullRepresentation : compactRepresentation
    switchWidth: 300; switchHeight: 300

    compactRepresentation: MouseArea {
        id: placa
        Cores { id: cores }
        hoverEnabled: true
        onClicked: raiz.expanded = !raiz.expanded
        readonly property bool ativo: containsMouse || raiz.expanded
        readonly property bool alto: height >= 34
        Layout.minimumWidth: raiz.emPe ? 0 : textos.implicitWidth + 26
        Layout.preferredWidth: Layout.minimumWidth
        Layout.minimumHeight: raiz.emPe ? textos.implicitHeight + 16 : 0
        Mancha {
            anchors { fill: parent; topMargin: 4; bottomMargin: 4; leftMargin: 3; rightMargin: 3 }
            cor: placa.ativo ? cores.a : cores.meio
            desenho: Tinta.poca(0, 0, width, height, 4, 0, false)
            scale: placa.pressed ? .94 : placa.containsMouse ? 1.04 : 1
            Behavior on scale { NumberAnimation { duration: cores.parado ? 0 : 200; easing.type: Easing.OutBack; easing.overshoot: 3 } }
        }
        ColumnLayout {
            id: textos
            anchors.centerIn: parent; spacing: -2
            Text {
                Layout.alignment: Qt.AlignHCenter
                text: raiz.emPe ? Qt.formatTime(raiz.agora, "hh\nmm") : Qt.formatTime(raiz.agora, "hh:mm")
                horizontalAlignment: Text.AlignHCenter; lineHeight: .85
                color: placa.ativo ? cores.abismo : cores.espuma
                font { family: cores.titulo; pixelSize: raiz.emPe ? 17 : dataCurta.visible ? 17 : 19 }
            }
            Text {
                id: dataCurta
                Layout.alignment: Qt.AlignHCenter
                visible: Plasmoid.configuration.data && (raiz.emPe || placa.alto)
                text: raiz.agora.toLocaleDateString(Qt.locale("pt_BR"), raiz.emPe ? "dd/MM" : "ddd d MMM").replace(/\./g, "")
                color: placa.ativo ? cores.abismo : cores.nevoa
                font { family: cores.texto; pixelSize: 11; weight: Font.ExtraBold }
            }
        }
    }
    fullRepresentation: Calendario {
        agora: raiz.agora
        vivo: raiz.expanded || raiz.naMesa && passando.hovered
        HoverHandler { id: passando }
    }
}
