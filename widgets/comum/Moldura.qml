// Lugar da foto: mostra a imagem da pessoa, aceita outra arrastada do navegador ou da pasta.
import QtQuick
import QtQuick.Dialogs

Item {
    id: moldura
    required property var cores
    required property var fotos
    property string ficha: ""               // com que nome guardar
    property string nome: ""                // o que procurar na Inkipedia
    property string foto: ""
    property bool aceso: false              // o mouse está no widget
    property bool compacta: false
    readonly property bool pronta: imagem.status === Image.Ready && foto !== ""
    Image {
        id: imagem
        anchors { fill: parent; margins: 6 } asynchronous: true; cache: false; fillMode: Image.PreserveAspectFit; mipmap: true
        source: moldura.foto ? moldura.foto + "?" + moldura.fotos.vez : ""; sourceSize { width: 900; height: 900 } visible: moldura.pronta
        scale: moldura.aceso && !moldura.cores.parado ? 1.04 : 1; Behavior on scale { NumberAnimation { duration: 300; easing.type: Easing.OutBack } }
    }
    Rectangle {
        anchors { left: parent.left; right: parent.right; bottom: parent.bottom; margins: 6 } height: recado.implicitHeight + 10; radius: 7; color: moldura.cores.meio
        visible: !!moldura.fotos.aviso || solta.containsDrag || (moldura.aceso && !moldura.pronta)
        Text { id: recado; anchors { left: parent.left; right: parent.right; verticalCenter: parent.verticalCenter; margins: 6 } horizontalAlignment: Text.AlignHCenter; wrapMode: Text.Wrap; color: moldura.cores.espuma; font { family: moldura.cores.texto; pixelSize: 11; weight: Font.ExtraBold }
            text: moldura.fotos.aviso || (solta.containsDrag ? "Solte aqui" : "Arraste uma imagem para cá") }
    }
    Rectangle { anchors.fill: parent; visible: solta.containsDrag; color: "transparent"; radius: 12; border { width: 4; color: moldura.cores.a } }
    Row {
        anchors { left: parent.left; top: parent.top; margins: moldura.compacta ? 4 : 8 } spacing: 5; visible: moldura.aceso
        Botao { cores: moldura.cores; implicitHeight: moldura.compacta ? 26 : 32; semente: 4; cor: moldura.cores.meio; corTexto: moldura.cores.espuma; corMouse: moldura.cores.a; Accessible.name: "Escolher imagem"; sinal: "M12 4V20M4 12H20"; onAcionado: escolher.open() }
        Botao { visible: moldura.nome !== ""; cores: moldura.cores; implicitHeight: moldura.compacta ? 26 : 32; semente: 9; cor: moldura.cores.meio; corTexto: moldura.cores.espuma; corMouse: moldura.cores.a; Accessible.name: "Ver na Inkipedia"; sinal: "M15.5 15.5L20 20M4 10.5A6.5 6.5 0 1 1 17 10.5A6.5 6.5 0 1 1 4 10.5Z"; onAcionado: moldura.fotos.inkipedia(moldura.nome) }
    }
    FileDialog { id: escolher; title: "Escolher imagem"; nameFilters: ["Imagens (*.png *.jpg *.jpeg *.webp)"]; onAccepted: moldura.fotos.guardar(moldura.ficha, selectedFile) }
    DropArea {
        id: solta
        anchors.fill: parent
        onDropped: (d) => {
            // no site a figura costuma ser um link: o endereço dela está no html que vem junto
            const achada = d.hasHtml ? /<img[^>]*?\ssrc="([^"]+)"/i.exec(d.html) : null;
            let urls = d.urls.map(String);
            for (const f of ["text/uri-list", "application/x-kde4-urilist"])      // o Dolphin às vezes só entrega por aqui
                if (!urls.length && d.formats.includes(f)) urls = d.getDataAsString(f).split(/[\r\n\0]+/).filter(x => x && !x.startsWith("#"));
            const local = urls.find(u => u.startsWith("file://"));
            const u = local ?? (achada ? achada[1].replace(/&amp;/g, "&").replace(/^\/\//, "https://") : urls[0] ?? "");
            if (u) { d.accept(Qt.CopyAction); moldura.fotos.guardar(moldura.ficha, u); }
            else moldura.fotos.avisar("Não consegui pegar. Use o botão +");
        }
    }
}
