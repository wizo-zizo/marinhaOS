import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import "Tinta.js" as Tinta
import "Mar.js" as Mar

Item {
    id: cal
    readonly property var cores: tintas
    Cores { id: tintas }
    required property date agora
    property bool vivo: true            // ondas em movimento só com a janela aberta
    property int mes: agora.getMonth()
    property int ano: agora.getFullYear()
    property date dia: agora
    readonly property string pais: Plasmoid.configuration.feriados
    readonly property int primeiro: Plasmoid.configuration.segunda ? 1 : 0
    readonly property var festas: Object.assign({}, Mar.feriados(ano - 1, pais), Mar.feriados(ano, pais), Mar.feriados(ano + 1, pais))
    readonly property var lingua: Qt.locale("pt_BR")
    readonly property real fase: Mar.lua(new Date(dia.getFullYear(), dia.getMonth(), dia.getDate(), 12))
    readonly property int hoje: Mar.chave(agora)

    implicitWidth: 400; implicitHeight: 646
    Layout.minimumWidth: 340; Layout.minimumHeight: 566; Layout.preferredWidth: 400; Layout.preferredHeight: 646

    function andar(n) { const d = new Date(ano, mes + n, 1); mes = d.getMonth(); ano = d.getFullYear(); }
    function voltar() { mes = agora.getMonth(); ano = agora.getFullYear(); dia = agora; }
    function maiuscula(t) { return t.charAt(0).toUpperCase() + t.slice(1); }
    focus: true
    Keys.onPressed: e => {
        const passo = { [Qt.Key_Left]: -1, [Qt.Key_Right]: 1, [Qt.Key_Up]: -7, [Qt.Key_Down]: 7 }[e.key];
        if (passo) { dia = Mar.mais(dia, passo); mes = dia.getMonth(); ano = dia.getFullYear(); }
        else if (e.key === Qt.Key_PageUp) andar(-1);
        else if (e.key === Qt.Key_PageDown) andar(1);
        else if (e.key === Qt.Key_Home) voltar();
        else return;
        e.accepted = true;
    }
    WheelHandler { onWheel: e => cal.andar(e.angleDelta.y > 0 ? -1 : 1) }

    // hora, grande
    Item {
        id: alto
        width: parent.width; height: 92
        Text {
            id: hora
            x: 14; y: 4; text: Qt.formatTime(cal.agora, "hh:mm"); color: cal.cores.espuma
            font { family: cal.cores.titulo; pixelSize: 62 }
        }
        Column {
            anchors { left: hora.right; leftMargin: 14; verticalCenter: hora.verticalCenter; right: parent.right; rightMargin: 8 }
            Text { width: parent.width; text: cal.maiuscula(cal.lingua.dayName(cal.agora.getDay())); color: cal.cores.a; elide: Text.ElideRight; font { family: cal.cores.titulo; pixelSize: 19 } }
            Text { width: parent.width; text: `${cal.agora.getDate()} de ${cal.lingua.monthName(cal.agora.getMonth())}`; color: cal.cores.espuma; elide: Text.ElideRight; font { family: cal.cores.texto; pixelSize: 15; weight: Font.Bold } }
        }
    }
    Previsao {
        id: previsao
        anchors { top: alto.bottom; left: parent.left; right: parent.right; leftMargin: 8; rightMargin: 12 }
        height: implicitHeight; cores: cal.cores; ceu: raiz.ceu; estado: raiz.ceuEstado; vivo: cal.vivo; escolhido: Mar.chave(cal.dia)
        onEscolher: d => { cal.dia = d; cal.mes = d.getMonth(); cal.ano = d.getFullYear(); }
        onCidadeNova: raiz.olharCeu(true)
    }
    // mês numa faixa torta
    RowLayout {
        id: barra
        anchors { top: previsao.bottom; topMargin: 14; left: parent.left; right: parent.right; leftMargin: 8; rightMargin: 8 }
        height: 50; spacing: 6
        Botao { cores: cal.cores; implicitHeight: 34; sinal: "M14 6L8 12L14 18"; semente: 2; Accessible.name: "Mês anterior"; cor: cal.cores.meio; corTexto: cal.cores.espuma; corMouse: cal.cores.a; onAcionado: cal.andar(-1) }
        Item {
            Layout.fillWidth: true; Layout.fillHeight: true
            Item {
                anchors.centerIn: parent; width: Math.min(parent.width - 4, titulo.implicitWidth + 56); height: 40
                rotation: sobre.hovered ? -1 : -3
                Behavior on rotation { NumberAnimation { duration: cal.cores.parado ? 0 : 220; easing.type: Easing.OutBack; easing.overshoot: 3 } }
                Mancha { anchors.fill: parent; cor: cal.cores.a; desenho: Tinta.faixa(width, height, 3 + cal.mes) }
                Text { id: titulo; anchors.centerIn: parent; text: cal.maiuscula(cal.lingua.standaloneMonthName(cal.mes)); color: cal.cores.abismo; font { family: cal.cores.titulo; pixelSize: 24 } }
                Item {
                    x: parent.width - 26; y: -7; rotation: 9; width: selo.implicitWidth + 16; height: 21
                    Mancha { anchors.fill: parent; cor: cal.cores.b; desenho: Tinta.faixa(width, height, 8) }
                    Text { id: selo; anchors.centerIn: parent; text: cal.ano; color: cal.cores.abismo; font { family: cal.cores.titulo; pixelSize: 13 } }
                }
                HoverHandler { id: sobre; cursorShape: Qt.PointingHandCursor }
                TapHandler { onTapped: cal.voltar() }
            }
        }
        Botao { cores: cal.cores; implicitHeight: 34; sinal: "M10 6L16 12L10 18"; semente: 7; Accessible.name: "Próximo mês"; cor: cal.cores.meio; corTexto: cal.cores.espuma; corMouse: cal.cores.a; onAcionado: cal.andar(1) }
    }
    Grid {
        id: grade
        anchors { top: barra.bottom; topMargin: 10; left: parent.left; right: parent.right; leftMargin: 10; rightMargin: 10; bottom: rodape.top; bottomMargin: 4 }
        columns: 7
        readonly property real cw: width / 7
        readonly property real ch: (height - 22) / 6
        Repeater {
            model: 7
            Text {
                required property int index
                width: grade.cw; height: 22; horizontalAlignment: Text.AlignHCenter
                text: cal.lingua.dayName((index + cal.primeiro) % 7, Locale.ShortFormat).replace(".", "").slice(0, 3).toUpperCase()
                color: cal.cores.a; opacity: .85; font { family: cal.cores.texto; pixelSize: 12; weight: Font.Black }
            }
        }
        Repeater {
            model: 42
            Item {
                id: casa
                required property int index
                readonly property date quando: new Date(cal.ano, cal.mes, 1 + index - (new Date(cal.ano, cal.mes, 1).getDay() - cal.primeiro + 7) % 7, 12)
                readonly property int id: Mar.chave(quando)
                readonly property bool deste: quando.getMonth() === cal.mes
                readonly property bool eHoje: id === cal.hoje
                readonly property bool escolhido: id === Mar.chave(cal.dia)
                readonly property var festa: cal.festas[id]
                width: grade.cw; height: grade.ch
                Accessible.name: quando.toLocaleDateString(cal.lingua) + (festa ? ", " + festa.nome : "")
                readonly property real r: Math.min(width, height) / 2
                Mancha {
                    anchors.centerIn: parent; width: casa.r * 2; height: casa.r * 2
                    visible: casa.eHoje || casa.escolhido || toca.hovered
                    rotation: toca.hovered ? 14 : 0; scale: aperta.pressed ? .85 : toca.hovered ? 1.08 : 1
                    Behavior on scale { NumberAnimation { duration: cal.cores.parado ? 0 : 200; easing.type: Easing.OutBack; easing.overshoot: 3 } }
                    Behavior on rotation { NumberAnimation { duration: cal.cores.parado ? 0 : 200; easing.type: Easing.OutBack } }
                    cor: casa.eHoje ? cal.cores.b : casa.escolhido ? "transparent" : cal.cores.meio
                    contorno: casa.escolhido && !casa.eHoje ? cal.cores.a : "transparent"; grossura: casa.escolhido && !casa.eHoje ? 3 : -1
                    desenho: casa.eHoje ? Tinta.respingo(casa.r, casa.r, casa.r * .74, 9, 6, 1.5) : Tinta.bolha(casa.r, casa.r, casa.r * .84, casa.index)
                }
                Text {
                    anchors.centerIn: parent; text: casa.quando.getDate()
                    color: casa.eHoje ? cal.cores.abismo : casa.festa && casa.festa.folga ? cal.cores.b : [0, 6].includes(casa.quando.getDay()) ? cal.cores.a : cal.cores.espuma
                    opacity: casa.deste || casa.eHoje ? 1 : .32
                    font { family: cal.cores.texto; pixelSize: 16; weight: casa.eHoje || casa.festa ? Font.Black : Font.Bold }
                }
                Mancha {        // pingo embaixo do dia de festa
                    visible: !!casa.festa && !casa.eHoje; opacity: casa.deste ? 1 : .32
                    width: 8; height: 9; x: parent.width / 2 - 4; y: parent.height / 2 + 9
                    cor: casa.festa && casa.festa.folga ? cal.cores.b : cal.cores.nevoa; desenho: "M4 0C4.6 3 7 4 7 6A3 3 0 0 1 1 6C1 4 3.4 3 4 0Z"
                }
                HoverHandler { id: toca; cursorShape: Qt.PointingHandCursor }
                TapHandler { id: aperta; onTapped: { const m = casa.quando; cal.dia = m; cal.mes = m.getMonth(); cal.ano = m.getFullYear(); } }
            }
        }
    }
    // o mar do dia escolhido: mais alto e agitado na maré viva
    Item {
        id: rodape
        anchors { left: parent.left; right: parent.right; bottom: parent.bottom }
        height: 104; clip: true
        property real vai: 0
        NumberAnimation on vai { from: 0; to: 1; duration: 9000; loops: Animation.Infinite; running: cal.vivo && !cal.cores.parado && cal.visible }
        property real agito: (Mar.forca(cal.fase) + 1) / 2
        Behavior on agito { NumberAnimation { duration: cal.cores.parado ? 0 : 600; easing.type: Easing.OutBack } }
        Mancha { anchors.fill: parent; cor: cal.cores.recife; desenho: Mar.onda(rodape.width, rodape.height, 24 - rodape.agito * 9, 3 + rodape.agito * 5, 170, rodape.vai) }
        Mancha { anchors.fill: parent; cor: Qt.tint(cal.cores.fundo, Qt.alpha(cal.cores.a, .42)); desenho: Mar.onda(rodape.width, rodape.height, 34 - rodape.agito * 9, 3 + rodape.agito * 4, 230, .4 - rodape.vai) }
        Item {
            id: astro
            x: 16; y: 48; width: 44; height: 44
            Mancha { anchors.fill: parent; cor: cal.cores.abismo; desenho: Tinta.circulo(22, 22, 22) }
            Mancha { x: 4; y: 4; width: 36; height: 36; cor: cal.cores.espuma; desenho: Mar.desenhoLua(cal.fase, 18, cal.pais !== "pt") }
        }
        Column {
            anchors { left: astro.right; leftMargin: 12; right: parent.right; rightMargin: 12; verticalCenter: astro.verticalCenter }
            Text {
                readonly property var festa: cal.festas[Mar.chave(cal.dia)]
                width: parent.width; elide: Text.ElideRight; color: cal.cores.espuma
                text: festa ? festa.nome : Mar.chave(cal.dia) === cal.hoje ? "Hoje" : `${cal.dia.getDate()} de ${cal.lingua.monthName(cal.dia.getMonth())}`
                font { family: cal.cores.titulo; pixelSize: 18 }
            }
            Text {
                width: parent.width; elide: Text.ElideRight; color: cal.cores.espuma
                text: `${Mar.nomeLua(cal.fase)}, ${Mar.nomeMare(cal.fase)}`
                font { family: cal.cores.texto; pixelSize: 14; weight: Font.ExtraBold }
            }
        }
    }
}
