/*
    Ocean Edition: tela de bloqueio.
    A lógica de autenticação segue a do Plasma (LockScreenUi.qml, de Aleix Pol Gonzalez e outros).
    SPDX-License-Identifier: GPL-2.0-or-later
*/
import QtQuick
import QtQuick.Layouts
import QtQuick.Window
import org.kde.kscreenlocker as ScreenLocker
import org.kde.plasma.private.sessions
import org.kde.plasma.private.keyboardindicator as KeyboardIndicator
import org.kde.plasma.workspace.components as PW
import "Tinta.js" as Tinta
import "."

Item {
    id: raiz
    // nomes que o kscreenlocker procura
    property bool debug: false
    property string notification
    property bool viewVisible: false
    signal clearPassword()
    implicitWidth: 800; implicitHeight: 600

    property bool aberta: false             // o cartão de senha está à vista
    property bool viuMouse: false
    property bool entrando: false
    property bool semSenha: false           // o sistema liberou sem pedir senha: falta só o clique
    property string guardada: ""            // senha digitada enquanto o sistema ainda faz a pausa de erro
    readonly property bool ocupada: senha.texto !== "" || entrando

    Cores { id: tons }
    SessionManagement { id: sessao; onAboutToSuspend: raiz.limpar() }
    KeyboardIndicator.KeyState { id: caps; key: Qt.Key_CapsLock }

    function limpar() { Partilha.senha = ""; senha.texto = ""; entrando = false; }
    function abrir() { aberta = true; dormir.restart(); }
    function dizer(texto) { if (texto) { notification = texto; aberta = true; } }
    function entrar() {
        if (semSenha) { Qt.quit(); return; }
        if (entrando) return;
        entrando = true; notification = "";
        if (authenticator.pamTimeout) guardada = senha.texto; else authenticator.respond(senha.texto);
    }
    onClearPassword: limpar()
    onAbertaChanged: {
        if (aberta) { Window.window?.requestActivate(); authenticator.startAuthenticating(); senha.focar(); }
        else { authenticator.stopAuthenticating(); limpar(); notification = ""; }
    }
    Connections {
        target: authenticator
        function onFailed(tipo) {
            if (tipo !== 0) return;         // digital e cartão avisam por conta própria
            raiz.limpar(); raiz.dizer("Senha errada. Tente de novo."); tremor.restart();
            authenticator.startAuthenticating(); senha.focar();
        }
        function onSucceeded() {
            authenticator.stopAuthenticating();
            if (authenticator.hadPrompt) Qt.quit(); else { raiz.entrando = false; raiz.semSenha = true; raiz.aberta = true; }
        }
        function onInfoMessageChanged() { raiz.dizer(authenticator.infoMessage); }
        function onErrorMessageChanged() { raiz.dizer(authenticator.errorMessage); }
        function onPromptForSecretChanged() { senha.focar(); }
        function onPamTimeoutChanged() { if (!authenticator.pamTimeout && raiz.guardada) { authenticator.respond(raiz.guardada); raiz.guardada = ""; } }
    }
    Timer { interval: 1000; repeat: true; running: raiz.aberta && !authenticator.unlocked; onTriggered: authenticator.startAuthenticating() }
    Timer { id: dormir; interval: 12000; onTriggered: if (raiz.ocupada || raiz.semSenha) restart(); else raiz.aberta = false }
    ScreenLocker.ActiveScreenMonitor { lockscreenState: ScreenLocker.LockscreenState; window: raiz.Window.window; onActiveChanged: if (!active) raiz.aberta = false }

    FocusScope {
        id: tela
        anchors.fill: parent; focus: true
        Keys.priority: Keys.BeforeItem
        Keys.onPressed: (t) => {
            if (t.key === Qt.Key_Escape) { raiz.aberta = false; t.accepted = false; return; }      // Esc apaga a tela
            raiz.abrir(); t.accepted = false;
        }
        MouseArea {
            anchors.fill: parent; hoverEnabled: true; cursorShape: raiz.aberta ? Qt.ArrowCursor : Qt.BlankCursor
            onPressed: raiz.abrir()
            onPositionChanged: { if (raiz.viuMouse) raiz.abrir(); raiz.viuMouse = true; }
        }
        Rectangle { anchors.fill: parent; color: tons.abismo; opacity: raiz.aberta ? .45 : .12; Behavior on opacity { NumberAnimation { duration: tons.parado ? 0 : 400 } } }

        Repeater {                           // bolhas, só enquanto alguém está olhando
            model: raiz.aberta && !tons.parado ? 12 : 0
            Rectangle {
                required property int index
                property real t: 0
                width: 8 + (index * 37) % 23; height: width; radius: width / 2; color: "transparent"; border { width: 2; color: tons.espuma }
                opacity: .4 * Math.min(1, 4 * (1 - t))
                x: raiz.width * (.06 + ((index * 61) % 89) / 100) + Math.sin(t * 9 + index) * 22; y: raiz.height * (1.05 - t * 1.12)
                NumberAnimation on t { from: 0; to: 1; duration: 9000 + (index * 1300) % 8000; loops: Animation.Infinite }
            }
        }

        Column {                             // relógio
            anchors.horizontalCenter: parent.horizontalCenter
            y: raiz.aberta ? Math.max(24, cartao.y - height - 30) : raiz.height * .36 - height / 2
            Behavior on y { NumberAnimation { duration: tons.parado ? 0 : 420; easing.type: Easing.OutBack; easing.overshoot: .8 } }
            spacing: -6
            Text { id: hora; anchors.horizontalCenter: parent.horizontalCenter; color: tons.espuma; style: Text.Raised; styleColor: tons.abismo; font { family: tons.titulo; pixelSize: raiz.aberta ? 104 : 150 } Behavior on font.pixelSize { NumberAnimation { duration: tons.parado ? 0 : 300 } } }
            Text { id: dia; anchors.horizontalCenter: parent.horizontalCenter; color: tons.espuma; style: Text.Raised; styleColor: tons.abismo; font { family: tons.texto; pixelSize: 24; weight: Font.Black } }
            Timer {
                interval: 1000; running: true; repeat: true; triggeredOnStart: true
                onTriggered: { const a = new Date(); hora.text = Qt.formatTime(a, "hh:mm"); dia.text = a.toLocaleDateString(Qt.locale("pt_BR"), "dddd, d 'de' MMMM"); }
            }
        }

        Item {
            id: cartao
            width: Math.min(460, raiz.width - 60); height: miolo.implicitHeight + 66
            x: (raiz.width - width) / 2; y: (raiz.height - height) / 2 + 90
            opacity: raiz.aberta ? 1 : 0; scale: raiz.aberta ? 1 : .86; enabled: raiz.aberta
            Behavior on opacity { NumberAnimation { duration: tons.parado ? 0 : 220 } }
            Behavior on scale { NumberAnimation { duration: tons.parado ? 0 : 320; easing.type: Easing.OutBack } }
            transform: Translate { id: empurra }
            SequentialAnimation {
                id: tremor; loops: 2
                NumberAnimation { target: empurra; property: "x"; to: 14; duration: 50 }
                NumberAnimation { target: empurra; property: "x"; to: -14; duration: 90 }
                NumberAnimation { target: empurra; property: "x"; to: 0; duration: 50 }
            }
            Mancha { anchors.fill: parent; cor: tons.fundo; contorno: tons.a; grossura: 4; desenho: Tinta.poca(2, 2, width - 4, height - 4, 12, 0, false) }
            Mancha { y: parent.height - 3; width: parent.width; height: 40; cor: tons.a
                desenho: "M60 0" + "C66 0 69 4 69 12C69 16 66 18 66 24A8 8 0 0 0 82 24C82 18 79 16 79 12C79 4 82 0 88 0ZM96 0C100 0 102 3 102 7A5 5 0 0 0 112 7C112 3 114 0 118 0ZM352 0C358 0 361 5 361 14C361 20 357 22 357 28A9 9 0 0 0 375 28C375 22 371 20 371 14C371 5 374 0 380 0Z" }
            ColumnLayout {
                id: miolo
                anchors { left: parent.left; right: parent.right; top: parent.top; margins: 34; topMargin: 28 }
                spacing: 14
                Item {
                    Layout.alignment: Qt.AlignHCenter; implicitWidth: 108; implicitHeight: 108
                    Mancha { anchors.fill: parent; cor: tons.a; desenho: Tinta.respingo(54, 54, 41, 11, 6, 1.45) }
                    Rectangle { anchors.centerIn: parent; width: 68; height: 68; radius: 34; color: tons.abismo
                        Text { anchors.centerIn: parent; text: kscreenlocker_userName.charAt(0).toUpperCase(); color: tons.a; font { family: tons.titulo; pixelSize: 38 } } }
                }
                Text { Layout.alignment: Qt.AlignHCenter; Layout.maximumWidth: miolo.width; elide: Text.ElideRight; textFormat: Text.PlainText; text: kscreenlocker_userName; color: tons.espuma; font { family: tons.titulo; pixelSize: 26 } }
                Campo {
                    id: senha
                    visible: !raiz.semSenha; enabled: !raiz.entrando; cores: tons; Layout.fillWidth: true; Layout.rightMargin: 3; implicitHeight: 46; dica: "Senha"; segredo: true
                    onTextoChanged: if (Partilha.senha !== texto) Partilha.senha = texto
                    onDigitado: raiz.notification = ""
                    onPronto: if (raiz.aberta) raiz.entrar()
                }
                Connections { target: Partilha; function onSenhaChanged() { if (senha.texto !== Partilha.senha) senha.texto = Partilha.senha; } }
                Item {
                    Layout.fillWidth: true; Layout.topMargin: 4; implicitHeight: 46
                    Botao { anchors.fill: parent; visible: !raiz.entrando; cores: tons; letra: 18; texto: raiz.semSenha ? "Voltar ao mar" : "Mergulhar"; semente: 5; cor: tons.a; corTexto: tons.abismo; onAcionado: raiz.entrar() }
                    Rectangle {                // conferindo: barra de tinta correndo
                        anchors.fill: parent; visible: raiz.entrando; color: tons.a; border { width: 3; color: tons.abismo } topLeftRadius: 16; topRightRadius: 9; bottomRightRadius: 17; bottomLeftRadius: 8
                        Listras { anchors { fill: parent; margins: 5 } andando: !tons.parado; forca: .24 }
                        Text { anchors.centerIn: parent; text: "Conferindo…"; color: tons.abismo; font { family: tons.texto; pixelSize: 18; weight: Font.Black } }
                    }
                }
                Text {
                    Layout.fillWidth: true; horizontalAlignment: Text.AlignHCenter; wrapMode: Text.Wrap; textFormat: Text.PlainText
                    text: raiz.notification || (caps.locked ? "A tecla Caps Lock está ligada" : " ")
                    color: raiz.notification ? tons.erro : tons.nevoa; font { family: tons.texto; pixelSize: 14; weight: Font.ExtraBold }
                }
            }
        }

        Row {
            anchors { left: parent.left; bottom: parent.bottom; margins: 36 }
            opacity: raiz.aberta ? 1 : 0; enabled: raiz.aberta; Behavior on opacity { NumberAnimation { duration: 200 } }
            Botao {
                visible: teclado.hasMultipleKeyboardLayouts; cores: tons; letra: 15; semente: 9; texto: "Teclado " + (teclado.layoutNames?.shortName ?? "").toUpperCase(); cor: tons.fundo; corTexto: tons.espuma
                onAcionado: { teclado.keyboardLayout.switchToNextLayout(); senha.focar(); }
                PW.KeyboardLayoutSwitcher { id: teclado; acceptedButtons: Qt.NoButton }
            }
        }
        Row {
            anchors { right: parent.right; bottom: parent.bottom; margins: 36 }
            spacing: 12; opacity: raiz.aberta ? 1 : 0; enabled: raiz.aberta; Behavior on opacity { NumberAnimation { duration: 200 } }
            Botao { visible: sessao.canSwitchUser; cores: tons; letra: 15; semente: 3; texto: "Trocar de pessoa"; cor: tons.fundo; corTexto: tons.espuma; onAcionado: sessao.switchUser() }
            Botao { visible: sessao.canSuspend; cores: tons; letra: 15; semente: 7; texto: "Suspender"; cor: tons.fundo; corTexto: tons.espuma; onAcionado: sessao.suspend() }
        }
    }
    Component.onCompleted: senha.focar()
}
