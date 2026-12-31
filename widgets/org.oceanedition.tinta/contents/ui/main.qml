import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.kirigami as Kirigami
import org.kde.kcmutils as KCMUtils
import org.kde.notificationmanager as NM
import "Tinta.js" as Tinta

PlasmoidItem {
    id: raiz
    readonly property int novas: Math.min(99, guardadas.unreadNotificationsCount)
    readonly property bool naoPerturbe: {
        agora.vez;
        const ate = ajustes.notificationsInhibitedUntil;
        return (ate && !isNaN(ate.getTime()) && ate.getTime() > Date.now()) || ajustes.notificationsInhibitedByApplication
            || (ajustes.inhibitNotificationsWhenFullscreen && ajustes.fullscreenFocused)
            || (ajustes.inhibitNotificationsWhenScreensMirrored && ajustes.screensMirrored);
    }
    onNaoPerturbeChanged: {
        NM.Server.inhibited = naoPerturbe;
        if (!naoPerturbe) avisos.showInhibitionSummary(NM.Notifications.NormalUrgency, ajustes.historyBlacklistedApplications, ajustes.historyBlacklistedServices);
    }
    function alternar() {
        if (naoPerturbe) {
            ajustes.notificationsInhibitedUntil = undefined;
            ajustes.revokeApplicationInhibitions();
            ajustes.fullscreenFocused = false; ajustes.screensMirrored = false;
        } else {
            const d = new Date(); d.setFullYear(d.getFullYear() + 1);
            ajustes.notificationsInhibitedUntil = d;
        }
        ajustes.save(); agora.vez++;
    }

    Timer { id: agora; property int vez: 0; interval: 60000; running: true; repeat: true; onTriggered: vez++ }
    NM.Settings { id: ajustes; onNotificationsInhibitedUntilChanged: agora.vez++ }

    NM.Notifications {          // os que estão na tela
        id: avisos
        limit: 6
        showExpired: false; showDismissed: false; showAddedDuringInhibition: false
        showJobs: ajustes.jobsInNotifications
        blacklistedDesktopEntries: ajustes.popupBlacklistedApplications
        blacklistedNotifyRcNames: ajustes.popupBlacklistedServices
        whitelistedDesktopEntries: raiz.naoPerturbe ? ajustes.doNotDisturbPopupWhitelistedApplications : []
        whitelistedNotifyRcNames: raiz.naoPerturbe ? ajustes.doNotDisturbPopupWhitelistedServices : []
        sortMode: NM.Notifications.SortByTypeAndUrgency; sortOrder: Qt.AscendingOrder
        groupMode: NM.Notifications.GroupDisabled
        urgencies: (!raiz.naoPerturbe || ajustes.criticalPopupsInDoNotDisturbMode ? NM.Notifications.CriticalUrgency : 0)
                 | (raiz.naoPerturbe ? 0 : NM.Notifications.NormalUrgency)
                 | (!raiz.naoPerturbe && ajustes.lowPriorityPopups ? NM.Notifications.LowUrgency : 0)
    }
    NM.Notifications {          // o diário: tudo que já caiu
        id: guardadas
        showExpired: true; showDismissed: true
        showJobs: ajustes.jobsInNotifications
        sortMode: NM.Notifications.SortByDate; sortOrder: Qt.DescendingOrder
        groupMode: NM.Notifications.GroupDisabled
        blacklistedDesktopEntries: ajustes.historyBlacklistedApplications
        blacklistedNotifyRcNames: ajustes.historyBlacklistedServices
        urgencies: NM.Notifications.CriticalUrgency | NM.Notifications.NormalUrgency | (ajustes.lowPriorityHistory ? NM.Notifications.LowUrgency : 0)
    }
    Pingos { modelo: avisos; canto: Plasmoid.configuration.canto; prazo: ajustes.popupTimeout }

    Plasmoid.status: novas > 0 || guardadas.activeJobsCount > 0 || naoPerturbe ? PlasmaCore.Types.ActiveStatus : PlasmaCore.Types.PassiveStatus
    Plasmoid.icon: naoPerturbe ? "notifications-disabled-symbolic" : "notification-active-symbolic"
    toolTipMainText: "Avisos"
    toolTipSubText: !NM.Server.valid ? "Outro programa está cuidando dos avisos" : naoPerturbe ? "Não perturbe ligado" : novas > 0 ? `${novas} ${novas === 1 ? "aviso novo" : "avisos novos"}` : "Mar calmo"
    onExpandedChanged: if (!raiz.expanded) { guardadas.lastRead = undefined; }
    switchWidth: 260; switchHeight: 200

    Plasmoid.contextualActions: [
        PlasmaCore.Action { text: "Não perturbe"; icon.name: "notifications-disabled"; checkable: true; checked: raiz.naoPerturbe; onTriggered: raiz.alternar() },
        PlasmaCore.Action { text: "Apagar tudo"; icon.name: "edit-clear-history"; onTriggered: guardadas.clear(NM.Notifications.ClearExpired) }
    ]

    compactRepresentation: MouseArea {
        id: gotinha
        acceptedButtons: Qt.LeftButton | Qt.MiddleButton
        Cores { id: cores }
        onClicked: m => m.button === Qt.MiddleButton ? raiz.alternar() : raiz.expanded = !raiz.expanded
        Item {
            readonly property real lado: Math.min(gotinha.width, gotinha.height)
            width: 24; height: 24; anchors.centerIn: parent; scale: lado / 24
            Mancha {
                anchors.fill: parent
                cor: raiz.novas > 0 ? cores.a : "transparent"; contorno: raiz.novas > 0 ? cores.a : cores.espuma; grossura: 2
                desenho: "M12 2.5C13.5 8.5 19 11 19 16A7 7 0 0 1 5 16C5 11 10.5 8.5 12 2.5Z"
            }
            Mancha { visible: raiz.naoPerturbe; anchors.fill: parent; cor: "transparent"; contorno: cores.b; grossura: 2.6; desenho: "M4.5 21L20 5.5" }
            Text { visible: raiz.novas > 0 && !raiz.naoPerturbe; x: 12 - width / 2; y: 15.6 - height / 2; text: raiz.novas; color: cores.abismo; font { family: cores.titulo; pixelSize: raiz.novas > 9 ? 8 : 10 } }
        }
    }

    fullRepresentation: Item {
        id: diario
        Cores { id: cores }
        readonly property var tintas: cores
        Layout.minimumWidth: 400; Layout.preferredWidth: 430; Layout.minimumHeight: 360; Layout.preferredHeight: 540
        RowLayout {
            id: topo
            width: parent.width; height: 58; spacing: 8
            Item {
                Layout.preferredWidth: nome.implicitWidth + 44; Layout.preferredHeight: 40; Layout.leftMargin: 8; rotation: -2.5
                Mancha { anchors.fill: parent; cor: cores.a; desenho: Tinta.faixa(width, height, 3) }
                Text { id: nome; anchors.centerIn: parent; text: "Diário de bordo"; color: cores.abismo; font { family: cores.titulo; pixelSize: 20 } }
            }
            Item { Layout.fillWidth: true }
            Botao { cores: diario.tintas; texto: raiz.naoPerturbe ? "Voltar a avisar" : "Não perturbe"; letra: 12; cor: raiz.naoPerturbe ? cores.b : cores.meio; corTexto: raiz.naoPerturbe ? cores.abismo : cores.espuma; onAcionado: raiz.alternar() }
            Botao { visible: guardadas.count > 0; cores: diario.tintas; texto: "Limpar"; letra: 12; semente: 5; cor: cores.meio; corTexto: cores.espuma; Layout.rightMargin: 6; onAcionado: guardadas.clear(NM.Notifications.ClearExpired) }
        }
        ListView {
            id: lista
            anchors { fill: parent; topMargin: 64 }
            clip: true; spacing: -10; model: guardadas; boundsBehavior: Flickable.StopAtBounds
            delegate: Pingo { width: lista.width; cores: diario.tintas; modelo: guardadas; prazoPadrao: 5000; historico: true }
        }
        ColumnLayout {
            anchors.centerIn: parent; visible: guardadas.count === 0; spacing: 10
            Mancha { Layout.alignment: Qt.AlignHCenter; Layout.preferredWidth: 90; Layout.preferredHeight: 60; cor: "transparent"; contorno: cores.a; grossura: 6; desenho: "M8 22C20 6 32 6 44 22S70 38 82 22M8 44C20 28 32 28 44 44S70 60 82 44" }
            Text { Layout.alignment: Qt.AlignHCenter; text: "Mar calmo"; color: cores.espuma; font { family: cores.titulo; pixelSize: 22 } }
            Text { Layout.alignment: Qt.AlignHCenter; text: "Nenhum aviso por aqui."; color: cores.nevoa; font { family: cores.texto; pixelSize: 14; weight: Font.Bold } }
        }
    }
}
