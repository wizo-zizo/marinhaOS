// Fresh Gear: a peça do dia. A mesma o dia inteiro, outra amanhã.
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.clock
import "Tinta.js" as Tinta
import "Dados.js" as Dados      // gerado a partir de contents/dados/*.json

PlasmoidItem {
    id: raiz
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: Plasmoid.formFactor === PlasmaCore.Types.Planar ? fullRepresentation : compactRepresentation
    readonly property var pecas: Dados.pecas
    Clock { id: relogio }
    Fotos { id: fotos_; roupas: true; ids: raiz.pecas.map(x => x.id) }
    readonly property int dia: { const d = relogio.dateTime; return Math.floor(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) / 864e5); }
    // passo 7 passa por todas as 16 peças antes de repetir
    readonly property var peca: pecas.length ? pecas[(dia * 7) % pecas.length] : null

    fullRepresentation: Item {
        Layout.preferredWidth: 330; Layout.preferredHeight: 230; Layout.minimumWidth: 290; Layout.minimumHeight: 210
        implicitWidth: 330; implicitHeight: 230
        Cores { id: tons }
        Cartaz {
            anchors.fill: parent; cores: tons; titulo: "Fresh Gear"; tom: tons.b
            HoverHandler { id: dentro }
            Item {
                id: vitrine
                width: 112; anchors { left: parent.left; top: parent.top; bottom: parent.bottom }
                Rectangle { anchors.fill: parent; color: tons.abismo; topLeftRadius: 14; topRightRadius: 7; bottomRightRadius: 15; bottomLeftRadius: 6
                    Listras { anchors { fill: parent; margins: 6 } cor: tons.b; forca: .1; passo: 30; andando: dentro.hovered && !tons.parado } }
                clip: true
                Mancha { anchors.centerIn: parent; width: 124; height: 124; cor: Qt.tint(tons.abismo, Qt.alpha(tons.b, .4)); desenho: Tinta.respingo(62, 62, 39, 10, 4 + raiz.dia % 9, 1.4) }
                Desenho { visible: !moldura.pronta; anchors.centerIn: parent; width: 78; height: 78; cores: tons; qual: raiz.peca?.desenho ?? ""; rotation: dentro.hovered ? 7 : -4; Behavior on rotation { NumberAnimation { duration: tons.parado ? 0 : 400; easing.type: Easing.OutBack } } }
                Moldura { id: moldura; compacta: true; anchors.fill: parent; cores: tons; fotos: fotos_; ficha: raiz.peca?.id ?? ""; nome: raiz.peca?.nome ?? ""; foto: fotos_.mapa[ficha] ?? ""; aceso: dentro.hovered }
            }
            Column {
                anchors { left: vitrine.right; leftMargin: 12; right: parent.right; verticalCenter: parent.verticalCenter }
                spacing: 4
                Text { width: parent.width; text: "Peça do dia"; color: tons.b; font { family: tons.texto; pixelSize: 11; weight: Font.Black } }
                Text { width: parent.width; wrapMode: Text.Wrap; maximumLineCount: 2; elide: Text.ElideRight; text: raiz.peca?.nome ?? ""; color: tons.espuma; lineHeight: .9; font { family: tons.titulo; pixelSize: 18 } }
                Text { width: parent.width; elide: Text.ElideRight; text: raiz.peca ? `${raiz.peca.marca}, ${raiz.peca.tipo.toLowerCase()}` : ""; color: tons.nevoa; font { family: tons.texto; pixelSize: 12; weight: Font.ExtraBold } }
                Text { width: parent.width; wrapMode: Text.Wrap; textFormat: Text.StyledText; text: raiz.peca ? `<b>${raiz.peca.habilidade}</b><br>${raiz.peca.explica}` : ""; color: tons.a; font { family: tons.texto; pixelSize: 12; weight: Font.Bold } }
            }
        }
        PlasmaCore.ToolTipArea { anchors { fill: parent; leftMargin: 130 } mainText: raiz.peca?.marca ?? ""; subText: raiz.peca?.marcaDiz ?? "" }
    }
}
