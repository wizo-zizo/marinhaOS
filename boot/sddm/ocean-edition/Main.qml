// Ocean Edition: a superfície. Tela de entrada do SDDM (Qt 6).
import QtQuick
import QtQuick.Layouts
import "Tinta.js" as Tinta

Rectangle {
    id: raiz
    width: 1920; height: 1080
    readonly property real e: Math.max(.7, Math.min(width / 1920, height / 1080))      // tamanho relativo a 1080p
    readonly property var c: config
    readonly property string titulo: titan.name
    readonly property string letra: nunito.name
    property int sessao: sessionModel.lastIndex >= 0 ? sessionModel.lastIndex : 0
    property string conta: userModel.lastUser
    property string contaNome: ""
    property url contaFoto: ""
    property bool entrando: false
    property string recado: ""
    readonly property bool lista: userModel.count > 0 && userModel.count <= 6
    color: c.fundo
    LayoutMirroring.enabled: Qt.application.layoutDirection === Qt.RightToLeft
    LayoutMirroring.childrenInherit: true

    FontLoader { id: titan; source: "fontes/TitanOne-Regular.ttf" }
    FontLoader { id: nunito; source: "fontes/Nunito.ttf" }

    function entrar() {
        const quem = raiz.lista ? raiz.conta : quemCampo.texto;
        if (!quem || raiz.entrando) return;
        raiz.recado = ""; raiz.entrando = true;
        sddm.login(quem, senha.texto, raiz.sessao);
    }
    Connections {
        target: sddm
        function onLoginFailed() { raiz.entrando = false; raiz.recado = "Senha errada. Tente de novo."; senha.texto = ""; senha.focar(); tremor.restart(); }
        function onLoginSucceeded() { raiz.entrando = true; }
        function onInformationMessage(mensagem) { raiz.recado = mensagem; }
    }

    Image { anchors.fill: parent; source: raiz.c.background; fillMode: Image.PreserveAspectCrop; asynchronous: true }

    // bolhas subindo
    Repeater {
        model: 14
        Rectangle {
            id: bolha
            required property int index
            readonly property real q: (8 + (index * 37) % 23) * raiz.e
            property real t: 0
            width: q; height: q; radius: q / 2; color: "transparent"
            border { width: 2 * raiz.e; color: raiz.c.espuma }
            opacity: .42 * Math.min(1, 4 * (1 - t))
            x: raiz.width * (.06 + ((index * 61) % 89) / 100) + Math.sin(t * 9 + index) * 22 * raiz.e
            y: raiz.height * (1.05 - t * 1.12)
            NumberAnimation on t { from: ((bolha.index * 29) % 100) / 100; to: 1; duration: 9000 + (bolha.index * 1300) % 8000; onFinished: volta.start() }
            NumberAnimation { id: volta; target: bolha; property: "t"; from: 0; to: 1; duration: 11000 + (bolha.index * 1700) % 9000; loops: Animation.Infinite }
        }
    }

    // ---- relógio
    Column {
        anchors { horizontalCenter: parent.horizontalCenter; top: parent.top; topMargin: 128 * raiz.e }
        spacing: -6 * raiz.e
        Text { id: hora; anchors.horizontalCenter: parent.horizontalCenter; color: raiz.c.espuma; font { family: raiz.titulo; pixelSize: 118 * raiz.e } }
        Text { id: dia; anchors.horizontalCenter: parent.horizontalCenter; color: raiz.c.espuma; font { family: raiz.letra; pixelSize: 24 * raiz.e; weight: Font.ExtraBold } }
        Timer {
            interval: 1000; running: true; repeat: true; triggeredOnStart: true
            onTriggered: { const a = new Date(); hora.text = Qt.formatTime(a, "hh:mm"); dia.text = a.toLocaleDateString(Qt.locale("pt_BR"), "dddd, d 'de' MMMM"); }
        }
    }

    component Campo: Item {
        id: campo
        property alias texto: linha.text
        property string dica: ""
        property bool segredo: false
        signal pronto
        function focar() { linha.forceActiveFocus(); }
        implicitHeight: 54 * raiz.e
        Mancha { anchors.fill: parent; cor: raiz.c.abismo; contorno: linha.activeFocus ? raiz.c.tinta : raiz.c.recife; grossura: 3 * raiz.e; desenho: Tinta.poca(1.5, 1.5, width - 3, height - 3, 7, 0, false) }
        Text { anchors { left: parent.left; leftMargin: 22 * raiz.e; verticalCenter: parent.verticalCenter } visible: !linha.text; text: campo.dica; color: raiz.c.nevoa; font { family: raiz.letra; pixelSize: 19 * raiz.e; weight: Font.Bold } }
        TextInput {
            id: linha
            anchors { fill: parent; leftMargin: 22 * raiz.e; rightMargin: 60 * raiz.e }
            verticalAlignment: TextInput.AlignVCenter; clip: true
            color: raiz.c.espuma; selectionColor: raiz.c.tinta; selectedTextColor: raiz.c.abismo
            echoMode: campo.segredo && !olho.vendo ? TextInput.Password : TextInput.Normal; passwordCharacter: "●"
            enabled: !raiz.entrando; activeFocusOnTab: true
            font { family: raiz.letra; pixelSize: 20 * raiz.e; weight: Font.Bold }
            Accessible.name: campo.dica
            onAccepted: campo.pronto()
            onTextEdited: raiz.recado = ""
        }
        Mancha {
            id: olho
            property bool vendo: false
            visible: campo.segredo && linha.text; width: 24; height: 24; scale: raiz.e
            anchors { right: parent.right; rightMargin: 20 * raiz.e; verticalCenter: parent.verticalCenter }
            cor: "transparent"; contorno: vendo ? raiz.c.tinta : raiz.c.nevoa; grossura: 2.4
            desenho: "M2 12C5 6.5 8.5 4.8 12 4.8S19 6.5 22 12C19 17.5 15.5 19.2 12 19.2S5 17.5 2 12ZM9 12a3 3 0 1 1 6 0a3 3 0 1 1 -6 0Z"
            TapHandler { onTapped: olho.vendo = !olho.vendo }
            HoverHandler { cursorShape: Qt.PointingHandCursor }
        }
    }

    // ---- cartão
    Item {
        id: cartao
        width: 500 * raiz.e; height: miolo.implicitHeight + 74 * raiz.e
        anchors { horizontalCenter: parent.horizontalCenter; verticalCenter: parent.verticalCenter; verticalCenterOffset: 92 * raiz.e }
        transform: Translate { id: empurra }
        SequentialAnimation {
            id: tremor
            loops: 2
            NumberAnimation { target: empurra; property: "x"; to: 14 * raiz.e; duration: 50 }
            NumberAnimation { target: empurra; property: "x"; to: -14 * raiz.e; duration: 90 }
            NumberAnimation { target: empurra; property: "x"; to: 0; duration: 50 }
        }
        NumberAnimation on opacity { from: 0; to: 1; duration: 500 }
        Mancha { anchors.fill: parent; cor: raiz.c.fundo; contorno: raiz.c.tinta; grossura: 4 * raiz.e; desenho: Tinta.poca(2, 2, width - 4, height - 4, 12, 0, false) }
        Mancha { x: 0; y: parent.height - 3 * raiz.e; width: parent.width; height: 40; cor: raiz.c.tinta; scale: raiz.e; transformOrigin: Item.TopLeft
            desenho: "M60 0" + "C66 0 69 4 69 12C69 16 66 18 66 24A8 8 0 0 0 82 24C82 18 79 16 79 12C79 4 82 0 88 0ZM96 0C100 0 102 3 102 7A5 5 0 0 0 112 7C112 3 114 0 118 0ZM392 0C398 0 401 5 401 14C401 20 397 22 397 28A9 9 0 0 0 415 28C415 22 411 20 411 14C411 5 414 0 420 0ZM426 0C430 0 432 4 432 9A5 5 0 0 0 442 9C442 4 444 0 448 0Z" }
        ColumnLayout {
            id: miolo
            anchors { left: parent.left; right: parent.right; top: parent.top; margins: 38 * raiz.e; topMargin: 34 * raiz.e }
            spacing: 16 * raiz.e

            RowLayout {
                Layout.alignment: Qt.AlignHCenter
                visible: raiz.lista
                spacing: 18 * raiz.e
                Repeater {
                    model: userModel
                    Item {
                        id: pessoa
                        required property string name
                        required property string realName
                        required property string icon
                        required property int index
                        readonly property bool escolhida: raiz.conta === name
                        implicitWidth: (escolhida ? 116 : 74) * raiz.e; implicitHeight: implicitWidth
                        Layout.alignment: Qt.AlignVCenter
                        Behavior on implicitWidth { NumberAnimation { duration: 220; easing.type: Easing.OutBack } }
                        function escolher() { raiz.conta = name; raiz.contaNome = realName || name; raiz.recado = ""; senha.texto = ""; senha.focar(); }
                        Component.onCompleted: if (escolhida || (index === 0 && !raiz.conta)) escolher()
                        activeFocusOnTab: userModel.count > 1
                        Accessible.role: Accessible.Button; Accessible.name: realName || name
                        Keys.onReturnPressed: escolher()
                        Keys.onSpacePressed: escolher()
                        Mancha { anchors.fill: parent; cor: pessoa.escolhida ? raiz.c.tinta : raiz.c.recife; desenho: Tinta.respingo(width / 2, height / 2, width * .38, 11, pessoa.index + 6, 1.45) }
                        Rectangle {
                            anchors.centerIn: parent; width: parent.width * .62; height: width; radius: width / 2; color: raiz.c.abismo; clip: true
                            Text { anchors.centerIn: parent; text: (pessoa.realName || pessoa.name).charAt(0).toUpperCase(); color: pessoa.escolhida ? raiz.c.tinta : raiz.c.nevoa; font { family: raiz.titulo; pixelSize: parent.width * .56 } }
                        }
                        TapHandler { onTapped: pessoa.escolher() }
                        HoverHandler { cursorShape: Qt.PointingHandCursor }
                    }
                }
            }
            Text { Layout.alignment: Qt.AlignHCenter; Layout.maximumWidth: miolo.width; elide: Text.ElideRight; text: raiz.lista ? raiz.contaNome : "Quem é você?"; color: raiz.c.espuma; font { family: raiz.titulo; pixelSize: 30 * raiz.e } }
            Campo { id: quemCampo; visible: !raiz.lista; Layout.fillWidth: true; dica: "Nome de usuário"; texto: userModel.lastUser; onPronto: senha.focar() }
            Campo { id: senha; Layout.fillWidth: true; dica: "Senha"; segredo: true; onPronto: raiz.entrar() }
            Botao { Layout.fillWidth: true; implicitHeight: 54 * raiz.e; letra: 20 * raiz.e; texto: raiz.entrando ? "Entrando…" : "Entrar"; semente: 5; enabled: !raiz.entrando; onAcionado: raiz.entrar() }
            Text {
                Layout.fillWidth: true; horizontalAlignment: Text.AlignHCenter; wrapMode: Text.Wrap
                text: raiz.recado || (keyboard.capsLock ? "A tecla Caps Lock está ligada" : " ")
                color: raiz.recado ? raiz.c.erro : raiz.c.nevoa; font { family: raiz.letra; pixelSize: 16 * raiz.e; weight: Font.ExtraBold }
            }
        }
    }

    // ---- embaixo: ambiente, teclado e energia
    Row {
        anchors { left: parent.left; bottom: parent.bottom; margins: 40 * raiz.e }
        spacing: 14 * raiz.e
        Repeater {
            model: sessionModel
            Item {
                required property string name
                required property int index
                visible: index === raiz.sessao
                width: visible ? s.implicitWidth : 0; height: s.implicitHeight
                Botao { id: s; texto: parent.name.replace("Plasma (Wayland)", "Plasma").replace("Plasma (X11)", "Plasma no X11"); nome: "Ambiente: " + parent.name; cor: raiz.c.fundo; corTexto: raiz.c.espuma; semente: 3
                    onAcionado: if (sessionModel.rowCount() > 1) raiz.sessao = (raiz.sessao + 1) % sessionModel.rowCount() }
            }
        }
        Botao {
            visible: keyboard.layouts.length > 1
            texto: visible ? "Teclado " + keyboard.layouts[keyboard.currentLayout].shortName.toUpperCase() : ""
            cor: raiz.c.fundo; corTexto: raiz.c.espuma; semente: 9
            onAcionado: keyboard.currentLayout = (keyboard.currentLayout + 1) % keyboard.layouts.length
        }
    }
    Row {
        anchors { right: parent.right; bottom: parent.bottom; margins: 40 * raiz.e }
        spacing: 14 * raiz.e
        Botao { visible: sddm.canSuspend; nome: "Suspender"; semente: 2; cor: raiz.c.fundo; corTexto: raiz.c.espuma; sinal: "M14.5 3.5C10 5 8 9.6 9.6 13.6S16 19 20 17.4C18 20.6 14 22 10.2 20.8C5.4 19.2 2.8 14 4.4 9.2C5.8 5.2 10 2.8 14.5 3.5Z"; onAcionado: sddm.suspend() }
        Botao { visible: sddm.canReboot; nome: "Reiniciar"; semente: 6; cor: raiz.c.fundo; corTexto: raiz.c.espuma; sinal: "M19 9.5C17 5.2 12 3.6 8 5.6S3 12.6 5 16.4S12.4 21.4 16.4 19.4S20 15 20 14M19.6 4V9.8H13.8"; onAcionado: sddm.reboot() }
        Botao { visible: sddm.canPowerOff; nome: "Desligar"; semente: 4; cor: raiz.c.tinta2; corTexto: raiz.c.abismo; sinal: "M12 3V11.5M6.6 6.6C3.6 9.6 3.4 14.6 6.4 17.8S14.8 21 17.8 17.6S20.4 9.6 17.4 6.6"; onAcionado: sddm.powerOff() }
    }
    Component.onCompleted: senha.focar()
}
