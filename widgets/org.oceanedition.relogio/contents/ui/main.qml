import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.clock
import "Tinta.js" as Tinta

PlasmoidItem {
    id: raiz
    readonly property bool emPe: Plasmoid.formFactor === PlasmaCore.Types.Vertical
    readonly property bool naMesa: Plasmoid.formFactor === PlasmaCore.Types.Planar
    Clock { id: relogio }
    readonly property date agora: relogio.dateTime
    Plasmoid.backgroundHints: PlasmaCore.Types.DefaultBackground
    toolTipMainText: Qt.formatTime(agora, "hh:mm")
    toolTipSubText: agora.toLocaleDateString(Qt.locale("pt_BR"), Locale.LongFormat)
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
