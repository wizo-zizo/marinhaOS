// Splatoon Archives: fichas de armas, personagens e lugares. Textos em contents/dados, imagens na pasta da pessoa.
import QtQuick
import QtQuick.Layouts
import QtCore
import Qt.labs.folderlistmodel
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import "Tinta.js" as Tinta
import "Dados.js" as Dados      // gerado a partir de contents/dados/*.json

PlasmoidItem {
    id: raiz
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: Plasmoid.formFactor === PlasmaCore.Types.Planar ? fullRepresentation : compactRepresentation
    property var tudo: []
    property int atual: 0
    property string curiosidade: ""
    property var historia: []
    readonly property var ficha: tudo[atual] ?? null
    readonly property var gostos: favoritos.lista ? favoritos.lista.split(",") : []
    readonly property bool gosta: !!ficha && gostos.includes(ficha.id)
    Settings { id: favoritos; location: StandardPaths.writableLocation(StandardPaths.ConfigLocation) + "/ocean-edition/arquivos.ini"; property string lista: ""; property string ultima: "" }
    FolderListModel { id: pasta; folder: StandardPaths.writableLocation(StandardPaths.PicturesLocation) + "/Splatoon Archives"; showDirs: false; nameFilters: ["*.png", "*.jpg", "*.jpeg", "*.webp", "*.svg"]; caseSensitive: false }
    function imagem(id) {
        for (let i = 0; i < pasta.count; i++)
            if (pasta.get(i, "fileBaseName").toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "") === id) return pasta.get(i, "fileUrl");
        return "";
    }
    function sortear() { const c = ficha?.curiosidades ?? []; const outras = c.filter(x => x !== curiosidade); curiosidade = (outras.length ? outras : c)[Math.floor(Math.random() * Math.max(1, outras.length || c.length))] ?? ""; }
    function ir(n) { if (!tudo.length) return; atual = (n + tudo.length) % tudo.length; curiosidade = ""; sortear(); favoritos.ultima = ficha.id; relogio.restart(); }
    function fila() { const f = tudo.map((x, i) => i).filter(i => !Plasmoid.configuration.soFavoritos || gostos.includes(tudo[i].id)); return f.length ? f : tudo.map((x, i) => i); }
    function andar(p) { const f = fila(), i = f.indexOf(atual); ir(i < 0 ? f[0] : f[(i + p + f.length) % f.length]); }
    function qualquer() { const f = fila().filter(i => i !== atual); if (f.length) ir(f[Math.floor(Math.random() * f.length)]); }
    function gostar() { favoritos.lista = (gosta ? gostos.filter(x => x !== ficha.id) : [...gostos, ficha.id]).join(","); }
    Timer { id: relogio; interval: Math.max(1, Plasmoid.configuration.minutos) * 60000; repeat: true; running: Plasmoid.configuration.minutos > 0; onTriggered: raiz.qualquer() }
    Component.onCompleted: {
        tudo = [...Dados.armas, ...Dados.personagens, ...Dados.lugares];
        const i = tudo.findIndex(x => x.id === favoritos.ultima);
        ir(i >= 0 ? i : Math.floor(Math.random() * tudo.length));
    }

    fullRepresentation: Item {
        Layout.preferredWidth: 340; Layout.preferredHeight: 450; Layout.minimumWidth: 270; Layout.minimumHeight: 380
        implicitWidth: 340; implicitHeight: 450
        Cores { id: tons }
        Cartaz {
            anchors.fill: parent; cores: tons; titulo: "Splatoon Archives"
            HoverHandler { id: dentro }
            Text { anchors { right: parent.right; top: parent.top; topMargin: -20 } text: `${String(raiz.atual + 1).padStart(3, "0")} / ${String(raiz.tudo.length).padStart(3, "0")}`; color: tons.nevoa; font { family: tons.titulo; pixelSize: 12 } }
            Item {                                // imagem
                id: palco; clip: true
                anchors { left: parent.left; right: parent.right; top: parent.top; bottom: texto.top; bottomMargin: 10 }
                Rectangle { anchors.fill: parent; color: tons.abismo; topLeftRadius: 16; topRightRadius: 8; bottomRightRadius: 17; bottomLeftRadius: 7; clip: true
                    Listras { anchors { fill: parent; margins: 6 } cor: tons.a; forca: .09; passo: 34; andando: dentro.hovered && !tons.parado } }
                Mancha { visible: !foto.visible; anchors.centerIn: parent; width: Math.min(parent.width, parent.height) * 1.05; height: width; cor: Qt.tint(tons.abismo, Qt.alpha(tons.a, .34)); desenho: Tinta.respingo(width / 2, height / 2, width * .33, 11, 3 + raiz.atual, 1.5) }
                Desenho { visible: !foto.visible; anchors.centerIn: parent; width: Math.min(parent.width, parent.height) * .62; height: width; cores: tons; qual: raiz.ficha?.desenho ?? ""; rotation: dentro.hovered ? 5 : -5; Behavior on rotation { NumberAnimation { duration: tons.parado ? 0 : 400; easing.type: Easing.OutBack } } }
                Image { id: foto; anchors { fill: parent; margins: 8 } source: pasta.count && raiz.ficha ? raiz.imagem(raiz.ficha.id) : ""; visible: status === Image.Ready; fillMode: Image.PreserveAspectFit; asynchronous: true; sourceSize.width: 900; mipmap: true }
                Botao {
                    anchors { right: parent.right; top: parent.top; margins: 8 } cores: tons; implicitHeight: 32; semente: 5; Accessible.name: raiz.gosta ? "Tirar dos favoritos" : "Guardar nos favoritos"
                    cor: raiz.gosta ? tons.b : tons.meio; corTexto: raiz.gosta ? tons.abismo : tons.espuma; sinal: "M12 19.5C5 14.5 3.4 11 4.4 8C5.6 4.8 10 4.6 12 8C14 4.6 18.4 4.8 19.6 8C20.6 11 19 14.5 12 19.5Z"; onAcionado: raiz.gostar()
                }
            }
            Column {
                id: texto
                anchors { left: parent.left; right: parent.right; bottom: botoes.top; bottomMargin: 10 }
                spacing: 4
                Row {
                    width: parent.width; spacing: 8
                    Text { width: Math.min(implicitWidth, parent.width - selo.width - 8); elide: Text.ElideRight; text: raiz.ficha?.nome ?? ""; color: tons.espuma; font { family: tons.titulo; pixelSize: 21 } }
                    Rectangle { id: selo; anchors.verticalCenter: parent.verticalCenter; width: tipo.implicitWidth + 16; height: 20; color: tons.b; topLeftRadius: 8; topRightRadius: 4; bottomRightRadius: 9; bottomLeftRadius: 4; rotation: -2; Text { id: tipo; renderType: Text.CurveRendering; anchors.centerIn: parent; text: raiz.ficha?.tipo ?? ""; color: tons.abismo; font { family: tons.texto; pixelSize: 11; weight: Font.Black } } }
                }
                Text { width: parent.width; wrapMode: Text.Wrap; maximumLineCount: 3; elide: Text.ElideRight; text: raiz.ficha?.texto ?? ""; color: tons.espuma; font { family: tons.texto; pixelSize: 13; weight: Font.Bold } }
                Rectangle {
                    width: parent.width; height: nota.implicitHeight + 14; color: tons.meio; topLeftRadius: 10; topRightRadius: 5; bottomRightRadius: 11; bottomLeftRadius: 5
                    Text { id: nota; anchors { left: parent.left; right: parent.right; verticalCenter: parent.verticalCenter; margins: 10 } wrapMode: Text.Wrap; maximumLineCount: 3; elide: Text.ElideRight; text: raiz.curiosidade; color: tons.a; font { family: tons.texto; pixelSize: 12; weight: Font.ExtraBold } }
                    HoverHandler { cursorShape: Qt.PointingHandCursor }
                    TapHandler { onTapped: raiz.sortear() }
                }
            }
            RowLayout {
                id: botoes
                anchors { left: parent.left; right: parent.right; bottom: parent.bottom }
                height: 34; spacing: 8
                Botao { cores: tons; implicitHeight: 34; semente: 2; sinal: "M14 6L8 12L14 18"; cor: tons.meio; corTexto: tons.espuma; corMouse: tons.a; Accessible.name: "Anterior"; onAcionado: raiz.andar(-1) }
                Botao { cores: tons; Layout.fillWidth: true; semente: 6; texto: "Outra ao acaso"; cor: tons.a; corTexto: tons.abismo; onAcionado: raiz.qualquer() }
                Botao { cores: tons; implicitHeight: 34; semente: 8; sinal: "M10 6L16 12L10 18"; cor: tons.meio; corTexto: tons.espuma; corMouse: tons.a; Accessible.name: "Próxima"; onAcionado: raiz.andar(1) }
            }
        }
    }
}
