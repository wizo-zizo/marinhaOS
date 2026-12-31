// Uma notificação: a gota cai, bate, espalha e escorre. Ao sair, vira gota de novo.
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.notificationmanager as NM
import "Tinta.js" as Tinta

Item {
    id: pingo
    required property int index
    required property var model
    required property var cores
    required property var modelo            // o modelo de notificações
    required property int prazoPadrao
    property bool historico: false          // na lista do widget: sem queda e sem prazo

    readonly property int linha: index
    readonly property bool tarefa: model.type === NM.Notifications.JobType
    readonly property bool urgente: !tarefa && model.urgency === NM.Notifications.CriticalUrgency
    readonly property bool discreta: tarefa || (!urgente && model.urgency === NM.Notifications.LowUrgency)
    readonly property color cor: urgente ? cores.b : discreta ? cores.recife : cores.a       // a tinta
    readonly property color letra: cores.espuma
    readonly property int semente: { let s = 7; const t = String(model.notificationId ?? model.summary ?? index); for (let i = 0; i < t.length; i++) s = (s * 33 + t.charCodeAt(i)) % 9973; return s + 1; }
    readonly property int prazo: model.timeout === -1 || model.timeout === undefined ? prazoPadrao + (model.urls?.length > 0 ? 5000 : 0) : model.timeout
    readonly property bool terminou: tarefa && model.jobState === NM.Notifications.JobStateStopped
    readonly property bool contando: !historico && !mouse.hovered && !resposta.activeFocus && (tarefa ? terminou : prazo > 0)
    readonly property var acoes: (model.actionNames ?? []).map((id, i) => ({ id: id, nome: (model.actionLabels ?? [])[i] ?? id }))
    property real escorre: historico || cores.parado ? .55 : 0
    property real resta: 1
    signal querDigitar(bool sim)

    function idx() { return modelo.index(index, 0); }
    function depois() { return model.resident ? NM.Notifications.None : NM.Notifications.Close; }
    function fechar() { modelo.close(idx()); }
    function vencer() {
        if (tarefa || model.resident || acoes.length > 0 || model.hasDefaultAction) model.expired = true;
        else modelo.expire(idx());
    }
    function abrir() {
        if (model.hasDefaultAction) modelo.invokeDefaultAction(idx(), depois());
        else if (model.urls?.length > 0) Qt.openUrlExternally(model.urls[0]);
    }

    implicitHeight: conteudo.implicitHeight + 30 + 26      // folga embaixo para a tinta escorrer
    height: implicitHeight
    Accessible.role: Accessible.Notification
    Accessible.name: `${model.applicationName ?? ""}: ${model.summary ?? ""}`

    Item {
        id: mancha
        anchors.fill: parent
        transformOrigin: Item.Center
        // camada de tinta: contorna, junta embaixo e escorre
        Mancha {
            anchors.fill: parent; cor: pingo.cor
            desenho: Tinta.poca(12, 3, pingo.width - 24, pingo.height - 29, pingo.semente, pingo.escorre, false)
        }
        // corpo escuro por cima
        Mancha {
            anchors.fill: parent; cor: pingo.cores.abismo
            desenho: Tinta.poca(15, 6, pingo.width - 30, pingo.height - 39, pingo.semente, 0, false)
        }
        ColumnLayout {
            id: conteudo
            opacity: pingo.historico || pingo.cores.parado ? 1 : 0
            x: 28; y: 15; width: parent.width - 56; spacing: 7
            RowLayout {
                Layout.fillWidth: true; spacing: 12
                Item {
                    Layout.alignment: Qt.AlignTop; Layout.preferredWidth: 46; Layout.preferredHeight: 46
                    Mancha { anchors.fill: parent; cor: pingo.cores.meio; desenho: Tinta.bolha(23, 23, 23, pingo.semente) }
                    Kirigami.Icon {
                        anchors.centerIn: parent; width: 30; height: 30
                        source: pingo.model.image || pingo.model.iconName || pingo.model.applicationIconName || (pingo.tarefa ? "folder-download" : "ocean-edition")
                    }
                }
                ColumnLayout {
                    Layout.fillWidth: true; spacing: 1
                    Text {
                        Layout.fillWidth: true; Layout.rightMargin: 30
                        text: pingo.model.summary || pingo.model.applicationName || "Aviso"; textFormat: Text.PlainText
                        color: pingo.letra; wrapMode: Text.Wrap; maximumLineCount: 2; elide: Text.ElideRight
                        font { family: pingo.cores.titulo; pixelSize: 17 }
                    }
                    Text {
                        Layout.fillWidth: true; visible: text !== ""
                        text: pingo.tarefa ? (pingo.terminou ? (pingo.model.jobError ? "Não deu certo" : "Pronto") : (pingo.model.body || "")) : (pingo.model.body || "")
                        textFormat: Text.StyledText; linkColor: pingo.letra
                        color: pingo.letra; wrapMode: Text.Wrap; maximumLineCount: 5; elide: Text.ElideRight
                        font { family: pingo.cores.texto; pixelSize: 14; weight: Font.Bold }
                        onLinkActivated: link => Qt.openUrlExternally(link)
                    }
                    Text {
                        Layout.fillWidth: true
                        readonly property date quando: pingo.model.updated && !isNaN(pingo.model.updated) ? pingo.model.updated : pingo.model.created
                        text: [pingo.model.summary ? pingo.model.applicationName : "", pingo.model.originName, pingo.historico ? Qt.formatTime(quando, "hh:mm") : ""].filter(t => t).join("  ·  ")
                        visible: text !== ""; textFormat: Text.PlainText
                        color: pingo.letra; opacity: .78; elide: Text.ElideRight
                        font { family: pingo.cores.texto; pixelSize: 12; weight: Font.Bold }
                    }
                }
            }
            // tarefa: o tanque enche de tinta
            Item {
                visible: pingo.tarefa && !pingo.terminou
                Layout.fillWidth: true; Layout.preferredHeight: 22
                readonly property real parte: Math.max(0, Math.min(100, pingo.model.percentage || 0)) / 100
                Mancha { anchors.fill: parent; cor: pingo.cores.fundo; desenho: Tinta.poca(0, 0, width, 22, 5, 0, false) }
                Item {
                    clip: true; height: 22; width: parent.width * parent.parte
                    Behavior on width { NumberAnimation { duration: 250; easing.type: Easing.OutBack } }
                    Mancha { width: parent.parent.width; height: 22; cor: pingo.cores.a; desenho: Tinta.poca(0, 0, width, 22, 5, 0, false) }
                }
                Text { anchors.centerIn: parent; text: Math.round(parent.parte * 100) + "%"; color: parent.parte > .53 ? pingo.cores.abismo : pingo.cores.espuma; font { family: pingo.cores.titulo; pixelSize: 13 } }
            }
            Flow {
                Layout.fillWidth: true; spacing: 8
                visible: children.length > 1 && (pingo.acoes.length > 0 || (pingo.tarefa && !pingo.terminou) || pingo.model.hasReplyAction)
                Repeater {
                    model: pingo.acoes
                    Botao {
                        required property var modelData
                        required property int index
                        cores: pingo.cores; texto: modelData.nome; semente: index + 2
                        cor: index === 0 ? pingo.cor : pingo.cores.meio; corTexto: index === 0 && !pingo.discreta ? pingo.cores.abismo : pingo.cores.espuma
                        onAcionado: pingo.modelo.invokeAction(pingo.idx(), modelData.id, pingo.depois())
                    }
                }
                Botao {
                    visible: pingo.tarefa && !pingo.terminou && !!pingo.model.suspendable; cores: pingo.cores; semente: 3; cor: pingo.cores.meio; corTexto: pingo.cores.espuma
                    texto: pingo.model.jobState === NM.Notifications.JobStateSuspended ? "Continuar" : "Pausar"
                    onAcionado: pingo.model.jobState === NM.Notifications.JobStateSuspended ? pingo.modelo.resumeJob(pingo.idx()) : pingo.modelo.suspendJob(pingo.idx())
                }
                Botao {
                    visible: pingo.tarefa && !pingo.terminou && !!pingo.model.killable; cores: pingo.cores; semente: 6; texto: "Cancelar"; cor: pingo.cores.b; corTexto: pingo.cores.abismo
                    onAcionado: pingo.modelo.killJob(pingo.idx())
                }
            }
            RowLayout {
                visible: !!pingo.model.hasReplyAction && !pingo.historico; Layout.fillWidth: true; spacing: 8
                Item {
                    Layout.fillWidth: true; Layout.preferredHeight: 34
                    Mancha { anchors.fill: parent; cor: pingo.cores.fundo; desenho: Tinta.poca(0, 0, width, 34, 9, 0, false) }
                    TextInput {
                        id: resposta
                        anchors { fill: parent; leftMargin: 14; rightMargin: 14 }
                        verticalAlignment: TextInput.AlignVCenter; clip: true; color: pingo.cores.espuma
                        font { family: pingo.cores.texto; pixelSize: 14; weight: Font.Bold }
                        onAccepted: if (text) pingo.modelo.reply(pingo.idx(), text, pingo.depois())
                        Text { visible: !parent.text; anchors.verticalCenter: parent.verticalCenter; text: pingo.model.replyPlaceholderText || "Responder…"; color: pingo.cores.espuma; opacity: .6; font: parent.font }
                    }
                }
                Botao { cores: pingo.cores; texto: pingo.model.replySubmitButtonText || "Enviar"; cor: pingo.cor; corTexto: pingo.cores.abismo; onAcionado: resposta.accepted() }
            }
        }
        // fechar, com o prazo contado em volta
        Item {
            width: 30; height: 30; x: parent.width - 54; y: 12
            opacity: conteudo.opacity
            Botao {
                anchors.centerIn: parent; implicitHeight: 26; width: 26; height: 26
                cores: pingo.cores; sinal: "M8 8L16 16M16 8L8 16"; semente: 4
                Accessible.name: "Fechar"
                cor: pingo.cores.meio; corTexto: pingo.cores.espuma
                onAcionado: pingo.tarefa && !pingo.terminou ? pingo.model.dismissed = true : pingo.fechar()
            }
            Mancha {
                anchors.fill: parent; visible: pingo.contando && pingo.resta < 1 && pingo.resta > .01
                cor: "transparent"; grossura: 2.5; contorno: pingo.cor
                readonly property real t: 6.2831 * pingo.resta - 1.5708
                desenho: `M15 .5A14.5 14.5 0 ${pingo.resta > .5 ? 1 : 0} 1 ${15 + Math.cos(t) * 14.5} ${15 + Math.sin(t) * 14.5}`
            }
        }
    }

    // a gota que cai
    Mancha {
        id: gota
        visible: false; width: 40; height: 60
        x: pingo.width / 2 - 20; y: -90
        cor: pingo.cor
        desenho: "M20 3C22 20 35 28 35 42A15 15 0 0 1 5 42C5 28 18 20 20 3Z"
    }
    // respingos da batida
    Repeater {
        id: respingos
        model: pingo.historico || pingo.cores.parado ? 0 : 10
        Mancha {
            id: solta
            required property int index
            property real vai: 0
            readonly property real ang: index * .628 + pingo.semente
            readonly property real tam: 4 + (index * 7 % 5) * 1.4
            width: tam * 2; height: tam * 2; opacity: vai > 0 && vai < 1 ? 1 : 0; scale: 1 - vai * .75
            x: pingo.width / 2 - tam + Math.cos(ang) * vai * pingo.width * .62
            y: (pingo.height - 26) / 2 - tam + Math.sin(ang) * vai * 72 + vai * vai * 34
            cor: pingo.cor; desenho: Tinta.bolha(tam, tam, tam, index + 1)
            NumberAnimation on vai { id: voa; running: false; from: .02; to: 1; duration: 420 + solta.index * 16; easing.type: Easing.OutQuad }
            function voar() { voa.start(); }
        }
    }

    SequentialAnimation {
        id: cair
        ScriptAction { script: { mancha.opacity = 0; gota.visible = true; } }
        ParallelAnimation {
            NumberAnimation { target: gota; property: "y"; from: -90; to: (pingo.height - 26) / 2 - 40; duration: 260; easing.type: Easing.InQuad }
            NumberAnimation { target: gota; property: "scale"; from: .7; to: 1.1; duration: 260 }
        }
        ScriptAction { script: { gota.visible = false; mancha.opacity = 1; for (let i = 0; i < respingos.count; i++) respingos.itemAt(i).voar(); } }
        ParallelAnimation {
            NumberAnimation { target: abre; property: "xScale"; from: .1; to: 1; duration: 430; easing.type: Easing.OutBack; easing.overshoot: 1.5 }
            NumberAnimation { target: abre; property: "yScale"; from: .35; to: 1; duration: 520; easing.type: Easing.OutElastic; easing.amplitude: 1; easing.period: .55 }
            NumberAnimation { target: pingo; property: "escorre"; from: 0; to: 1; duration: 1500; easing.type: Easing.OutCubic }
            SequentialAnimation { PauseAnimation { duration: 130 } NumberAnimation { target: conteudo; property: "opacity"; to: 1; duration: 160 } }
        }
    }
    transform: Scale { id: abre; origin.x: pingo.width / 2; origin.y: (pingo.height - 26) / 2 }

    ListView.onRemove: SequentialAnimation {
        PropertyAction { target: pingo; property: "ListView.delayRemove"; value: true }
        NumberAnimation { target: conteudo; property: "opacity"; to: 0; duration: pingo.cores.parado ? 1 : 90 }
        ParallelAnimation {
            NumberAnimation { target: abre; property: "xScale"; to: .05; duration: pingo.cores.parado ? 1 : 230; easing.type: Easing.InBack }
            NumberAnimation { target: abre; property: "yScale"; to: .3; duration: pingo.cores.parado ? 1 : 230; easing.type: Easing.InQuad }
        }
        NumberAnimation { target: mancha; property: "opacity"; to: 0; duration: 60 }
        PropertyAction { target: pingo; property: "ListView.delayRemove"; value: false }
    }

    HoverHandler { id: mouse; onHoveredChanged: { if (hovered) pingo.model.read = true; if (pingo.model.hasReplyAction && !pingo.historico) pingo.querDigitar(hovered || resposta.activeFocus); } }
    TapHandler { acceptedButtons: Qt.MiddleButton; onTapped: pingo.fechar() }
    TapHandler { enabled: !!pingo.model.hasDefaultAction || pingo.model.urls?.length > 0; onTapped: pingo.abrir() }

    NumberAnimation on resta { id: relogio; running: false; from: 1; to: 0; duration: pingo.tarefa ? pingo.prazoPadrao : Math.max(pingo.prazo, 1); onFinished: if (pingo.contando) pingo.vencer() }
    onContandoChanged: contando ? relogio.restart() : (relogio.stop(), resta = 1)

    Component.onCompleted: {
        if (historico) return;
        modelo.stopTimeout(idx());          // quem conta o prazo agora é o pingo
        modelo.playSoundHint(idx());
        if (!cores.parado) cair.start();
        if (contando) relogio.restart();
    }
}
