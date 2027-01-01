// Grizzco Bulletin: recados do chefe, missões de mentirinha e dicas de turno.
import QtQuick
import QtQuick.Layouts
import QtCore
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import "Tinta.js" as Tinta
import "Dados.js" as Dados      // gerado a partir de contents/dados/*.json

PlasmoidItem {
    id: raiz
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: Plasmoid.formFactor === PlasmaCore.Types.Planar ? fullRepresentation : compactRepresentation
    property var avisos: []
    property int atual: -1
    property var saco: []               // embaralha todos antes de repetir
    readonly property var aviso: avisos[atual] ?? null
    readonly property var nomes: ({ aviso: "Aviso", missao: "Missão do dia", dica: "Dica de turno", mare: "Boletim da maré" })
    property bool feita: false
    Settings { id: ficha; location: StandardPaths.writableLocation(StandardPaths.ConfigLocation) + "/ocean-edition/grizz.ini"; property int cumpridas: 0 }
    Fotos { id: fotos_ }
    // qualquer imagem com grizz ou salmon no nome entra no mural, uma por aviso
    readonly property var mural: fotos_.lista.filter(x => /grizz|salmon/.test(x[0])).map(x => x[1])
    property int volta: 0
    function proximo(l) { let n = 1; while (l.some(x => x[0] === "grizz-" + n)) n++; return n; }
    function virar() {
        if (!saco.length) { saco = avisos.map((x, i) => i).filter(i => i !== atual); for (let i = saco.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [saco[i], saco[j]] = [saco[j], saco[i]]; } }
        const s = saco.slice(); atual = s.pop(); saco = s; feita = false; volta++; relogio.restart();
    }
    function cumprir() { if (feita) return; feita = true; ficha.cumpridas += 1; }
    Timer { id: relogio; interval: Math.max(1, Plasmoid.configuration.minutos) * 60000; repeat: true; running: true; onTriggered: raiz.virar() }
    Component.onCompleted: { avisos = Dados.avisos; virar(); }

    fullRepresentation: Item {
        Layout.preferredWidth: 330; Layout.preferredHeight: 290; Layout.minimumWidth: 270; Layout.minimumHeight: 250
        implicitWidth: 330; implicitHeight: 290
        Cores { id: tons }
        Cartaz {
            anchors.fill: parent; cores: tons; titulo: "Grizzco Bulletin"; tom: tons.aviso
            HoverHandler { id: dentro }
            Rectangle {                          // fita de obra
                id: fita
                anchors { left: parent.left; right: parent.right; top: parent.top } height: 14; color: tons.aviso; radius: 3
                Listras { anchors.fill: parent; cor: "#0a0e14"; forca: .85; passo: 26; andando: false }
            }
            Rectangle {                          // papel
                id: papel
                anchors { left: parent.left; right: parent.right; top: fita.bottom; bottom: base.top; topMargin: 10; bottomMargin: 10 }
                color: tons.espuma; rotation: -.8; topLeftRadius: 5; topRightRadius: 9; bottomRightRadius: 4; bottomLeftRadius: 12
                Rectangle { width: 13; height: 13; radius: 7; color: tons.b; border { width: 2.5; color: "#0a0e14" } anchors { horizontalCenter: parent.horizontalCenter; top: parent.top; topMargin: -4 } }
                Text { id: cabeca; renderType: Text.CurveRendering; anchors { left: parent.left; top: parent.top; leftMargin: 14; topMargin: 12 } text: raiz.nomes[raiz.aviso?.tipo] ?? ""; color: tons.fundo; font { family: tons.titulo; pixelSize: 17 } }
                Text { anchors { left: parent.left; right: retrato.visible ? retrato.left : parent.right; top: cabeca.bottom; bottom: parent.bottom; leftMargin: 14; rightMargin: retrato.visible ? 8 : 14; topMargin: 4; bottomMargin: 8 } renderType: Text.CurveRendering; wrapMode: Text.Wrap; elide: Text.ElideRight; text: raiz.aviso?.texto ?? ""; color: tons.fundo; font { family: tons.texto; pixelSize: 17; weight: Font.Bold } }
                Rectangle {                      // foto presa no papel
                    id: retrato
                    visible: raiz.mural.length > 0 || dentro.hovered
                    width: 108; anchors { right: parent.right; top: parent.top; bottom: parent.bottom; margins: 10 } color: tons.fundo; radius: 6; border { width: 2.5; color: "#0a0e14" } clip: true
                    Moldura { anchors.fill: parent; compacta: true; cores: tons; fotos: fotos_; ficha: "grizz-" + raiz.proximo(fotos_.lista); nome: "Salmon Run"; foto: raiz.mural.length ? raiz.mural[raiz.volta % raiz.mural.length] : ""; aceso: dentro.hovered }
                }
                Item {                           // carimbo
                    visible: raiz.feita; z: 2; anchors { right: parent.right; bottom: parent.bottom; margins: 10 } width: carimbo.implicitWidth + 18; height: 30; rotation: -9
                    Rectangle { anchors.fill: parent; color: "transparent"; radius: 5; border { width: 3; color: "#c2453f" } }
                    Text { id: carimbo; renderType: Text.CurveRendering; anchors.centerIn: parent; text: "CUMPRIDA"; color: "#c2453f"; font { family: tons.titulo; pixelSize: 15 } }
                    NumberAnimation on scale { running: raiz.feita && !tons.parado; from: 2; to: 1; duration: 220; easing.type: Easing.OutBack }
                }
            }
            RowLayout {
                id: base
                anchors { left: parent.left; right: parent.right; bottom: parent.bottom } height: 32; spacing: 8
                Text { Layout.fillWidth: true; elide: Text.ElideRight; text: ficha.cumpridas === 1 ? "1 missão cumprida" : `${ficha.cumpridas} missões cumpridas`; color: tons.nevoa; font { family: tons.texto; pixelSize: 12; weight: Font.ExtraBold } }
                Botao { cores: tons; visible: raiz.aviso?.tipo === "missao" && !raiz.feita; texto: "Cumpri"; semente: 4; cor: tons.meio; corTexto: tons.aviso; onAcionado: raiz.cumprir() }
                Botao { cores: tons; texto: "Próximo"; semente: 7; cor: tons.aviso; corTexto: tons.abismo; onAcionado: raiz.virar() }
            }
        }
    }
}
