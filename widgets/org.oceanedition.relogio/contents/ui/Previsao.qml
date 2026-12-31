// Faixa da previsão do tempo, dentro do calendário. Só usa a internet depois que a pessoa escolhe a cidade.
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import "Tinta.js" as Tinta
import "Mar.js" as Mar
import "Tempo.js" as Tempo

Item {
    id: faixa
    required property var cores
    required property var ceu           // dados do Open-Meteo (ou null)
    property string estado: ""          // "", "buscando", "erro"
    property int escolhido: 0           // dia marcado no calendário
    property bool vivo: false
    property bool procurando: false
    property var achados: []
    property string aviso: ""
    readonly property bool temCidade: Plasmoid.configuration.cidade !== ""
    signal escolher(date dia)
    signal cidadeNova
    implicitHeight: 104

    function procurar() {
        const t = campo.texto.trim(); if (t.length < 2) { achados = []; aviso = ""; return; }
        aviso = "Procurando…";
        Tempo.buscar(raiz.endereco[0] + "?count=5&language=pt&format=json&name=" + encodeURIComponent(t),
            d => { achados = d.results ?? []; aviso = achados.length ? "" : "Não achei essa cidade"; }, () => { achados = []; aviso = "Sem internet agora"; });
    }
    Timer { id: espera; interval: 450; onTriggered: faixa.procurar() }

    Rectangle { anchors { fill: cartao; leftMargin: 4; topMargin: 4; rightMargin: -4; bottomMargin: -4 } color: "#000000"; opacity: .5; topLeftRadius: 18; topRightRadius: 9; bottomRightRadius: 19; bottomLeftRadius: 8 }
    Rectangle {
        id: cartao
        anchors.fill: parent; color: faixa.cores.meio; border { width: 2.5; color: faixa.cores.a }
        topLeftRadius: 18; topRightRadius: 9; bottomRightRadius: 19; bottomLeftRadius: 8
    }

    // ---- escolher a cidade
    ColumnLayout {
        anchors { fill: parent; margins: 12 }
        visible: faixa.procurando; spacing: 8
        RowLayout {
            spacing: 10
            Campo { id: campo; cores: faixa.cores; Layout.fillWidth: true; dica: "Nome da cidade"; onDigitado: espera.restart(); onPronto: faixa.procurar() }
            Botao { cores: faixa.cores; implicitHeight: 32; sinal: "M6 6L18 18M18 6L6 18"; semente: 4; Accessible.name: "Fechar"; cor: faixa.cores.abismo; corTexto: faixa.cores.espuma; onAcionado: faixa.procurando = false }
        }
        ListView {
            id: fila
            Layout.fillWidth: true; Layout.fillHeight: true; orientation: ListView.Horizontal; spacing: 8; clip: true; model: faixa.achados
            delegate: Botao {
                required property var modelData
                required property int index
                cores: faixa.cores; letra: 12; semente: index + 2; cor: faixa.cores.abismo; corTexto: faixa.cores.espuma
                texto: [modelData.name, modelData.admin1 && modelData.admin1 !== modelData.name ? modelData.admin1 : "", modelData.country_code].filter(Boolean).join(", ")
                onAcionado: {
                    Plasmoid.configuration.cidade = modelData.name; Plasmoid.configuration.latitude = modelData.latitude; Plasmoid.configuration.longitude = modelData.longitude;
                    faixa.procurando = false; faixa.cidadeNova();
                }
            }
            Text { anchors.verticalCenter: parent.verticalCenter; visible: !fila.count; text: faixa.aviso || "A previsão vem do Open-Meteo, pela internet"; color: faixa.cores.nevoa; font { family: faixa.cores.texto; pixelSize: 12; weight: Font.Bold } }
        }
    }

    // ---- sem cidade, sem resposta
    RowLayout {
        anchors { fill: parent; margins: 14 }
        visible: !faixa.procurando && !faixa.ceu; spacing: 12
        Ceu { cores: faixa.cores; codigo: 2; implicitWidth: 56; implicitHeight: 56; vivo: faixa.vivo }
        Text { Layout.fillWidth: true; wrapMode: Text.Wrap; color: faixa.cores.espuma; font { family: faixa.cores.titulo; pixelSize: 16 }
            text: !faixa.temCidade ? "Como está o céu aí?" : faixa.estado === "erro" ? "Sem sinal do céu agora" : "Olhando o céu…" }
        Botao { visible: !faixa.temCidade || faixa.estado === "erro"; cores: faixa.cores; texto: faixa.temCidade ? "Tentar de novo" : "Escolher cidade"; cor: faixa.cores.a; corTexto: faixa.cores.abismo; semente: 6
            onAcionado: if (faixa.temCidade) faixa.cidadeNova(); else { faixa.procurando = true; campo.focar(); } }
    }

    // ---- agora e próximos dias
    RowLayout {
        anchors { fill: parent; leftMargin: 10; rightMargin: 8; topMargin: 8; bottomMargin: 8 }
        visible: !faixa.procurando && !!faixa.ceu; spacing: 8
        Item {
            Layout.preferredWidth: 156; Layout.fillHeight: true
            Accessible.role: Accessible.Button; Accessible.name: "Trocar de cidade"
            Ceu { id: grande; y: 2; width: 58; height: 58; cores: faixa.cores; codigo: faixa.ceu?.current.weather_code ?? 0; claro: !!(faixa.ceu?.current.is_day ?? 1); vivo: faixa.vivo }
            Text { anchors { left: grande.right; leftMargin: 6; verticalCenter: grande.verticalCenter } text: Math.round(faixa.ceu?.current.temperature_2m ?? 0) + "°"; color: faixa.cores.espuma; font { family: faixa.cores.titulo; pixelSize: 38 } }
            Text { id: como; anchors { bottom: onde.top } x: 4; width: parent.width - 4; elide: Text.ElideRight; text: Tempo.nome(faixa.ceu?.current.weather_code ?? 0, !!(faixa.ceu?.current.is_day ?? 1)); color: faixa.cores.a; font { family: faixa.cores.texto; pixelSize: 12; weight: Font.Black } }
            Text { id: onde; anchors.bottom: parent.bottom; x: 4; width: parent.width - 4; elide: Text.ElideRight; textFormat: Text.PlainText; text: Plasmoid.configuration.cidade; color: lugar.hovered ? faixa.cores.a : faixa.cores.nevoa; font { family: faixa.cores.texto; pixelSize: 11; weight: Font.ExtraBold; underline: lugar.hovered } }
            HoverHandler { id: lugar; cursorShape: Qt.PointingHandCursor }
            TapHandler { onTapped: { faixa.procurando = true; campo.focar(); } }
        }
        Repeater {
            model: 5
            Item {
                id: coluna
                required property int index
                readonly property var d: faixa.ceu?.daily
                readonly property date quando: d ? new Date(d.time[index] + "T12:00") : new Date()
                readonly property bool marcado: Mar.chave(quando) === faixa.escolhido
                readonly property int chance: d?.precipitation_probability_max?.[index] ?? 0
                Layout.fillWidth: true; Layout.fillHeight: true
                Accessible.name: quando.toLocaleDateString(Qt.locale("pt_BR"))
                Rectangle {
                    anchors { fill: parent; margins: -1 }
                    color: coluna.marcado ? faixa.cores.a : cima.hovered ? faixa.cores.recife : "transparent"; border { width: coluna.marcado ? 2.5 : 0; color: "#000000" }
                    topLeftRadius: 11; topRightRadius: 6; bottomRightRadius: 12; bottomLeftRadius: 6
                    Listras { anchors { fill: parent; margins: 4 } visible: coluna.marcado; andando: faixa.vivo && !faixa.cores.parado; forca: .2; passo: 16 }
                }
                readonly property color letra: marcado ? faixa.cores.abismo : faixa.cores.espuma
                Text { y: 3; anchors.horizontalCenter: parent.horizontalCenter; text: coluna.index === 0 ? "HOJE" : Qt.locale("pt_BR").dayName(coluna.quando.getDay(), Locale.ShortFormat).replace(".", "").slice(0, 3).toUpperCase(); color: coluna.marcado ? faixa.cores.abismo : faixa.cores.a; font { family: faixa.cores.texto; pixelSize: 10; weight: Font.Black } }
                Ceu { y: 17; anchors.horizontalCenter: parent.horizontalCenter; width: 28; height: 28; codigo: coluna.d?.weather_code[coluna.index] ?? 0; cores: coluna.marcado ? faixa.escuras : faixa.cores }
                Text { y: 46; anchors.horizontalCenter: parent.horizontalCenter; text: Math.round(coluna.d?.temperature_2m_max[coluna.index] ?? 0) + "°"; color: coluna.letra; font { family: faixa.cores.titulo; pixelSize: 14 } }
                Text { y: 62; anchors.horizontalCenter: parent.horizontalCenter; text: Math.round(coluna.d?.temperature_2m_min[coluna.index] ?? 0) + "°"; color: coluna.letra; opacity: .75; font { family: faixa.cores.texto; pixelSize: 11; weight: Font.Black } }
                Text { y: 75; anchors.horizontalCenter: parent.horizontalCenter; visible: coluna.chance >= 20; text: coluna.chance + "%"; color: coluna.marcado ? faixa.cores.abismo : faixa.cores.a; font { family: faixa.cores.texto; pixelSize: 9; weight: Font.Black } }
                HoverHandler { id: cima; cursorShape: Qt.PointingHandCursor }
                TapHandler { onTapped: faixa.escolher(coluna.quando) }
            }
        }
    }
    // sobre a coluna escolhida (tinta cheia) as gotas e nuvens precisam ser escuras
    readonly property var escuras: ({ a: cores.abismo, b: cores.abismo, aviso: cores.abismo, espuma: cores.abismo, nevoa: cores.fundo, parado: cores.parado })
}
