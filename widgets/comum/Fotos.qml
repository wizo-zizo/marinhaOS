// Imagens que a pessoa guardou em Imagens/Splatoon Archives, achadas pelo nome do arquivo.
import QtQuick
import QtCore
import Qt.labs.folderlistmodel
import org.kde.plasma.plasma5support as P5

Item {
    id: fotos
    property var ids: []                    // fichas que este widget conhece
    property bool roupas: false
    property var mapa: ({})
    property var lista: []                  // [nome normalizado, endereço]
    property string aviso: ""
    property int vez: 0                     // muda quando um arquivo é trocado, para a imagem recarregar
    readonly property url pasta: StandardPaths.writableLocation(StandardPaths.PicturesLocation) + "/Splatoon Archives"
    function limpo(t) { return t.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, ""); }
    // o arquivo pode manter o nome com que foi baixado, como "S3 Weapon Main Splattershot Jr..png":
    // vale a ficha de nome mais comprido que aparece inteira nele, e o nome exato ganha de todos
    function ver() {
        const m = {}, l = [], ordem = [...ids].sort((a, b) => b.length - a.length);
        for (let i = 0; i < arquivos.count; i++) {
            const n = limpo(arquivos.get(i, "fileBaseName")), u = String(arquivos.get(i, "fileUrl"));
            l.push([n, u]);
            const id = ids.includes(n) ? n : !roupas && n.includes("-gear-") ? undefined : ordem.find(x => ("-" + n + "-").includes("-" + x + "-"));
            if (id && (n === id || !m[id])) m[id] = u;
        }
        mapa = m; lista = l;
    }
    function avisar(t) { aviso = t; some.restart(); }
    function guardar(id, origem) {
        aviso = "Guardando…";
        programa.connectSource(`"$HOME/.local/bin/ocean-foto" '${id}' '${String(origem).replace(/'/g, "'\\''")}'`);
    }
    function inkipedia(nome) { Qt.openUrlExternally("https://splatoonwiki.org/wiki/Special:Search?go=Go&search=" + encodeURIComponent(nome)); }
    onIdsChanged: ver()
    FolderListModel { id: arquivos; folder: fotos.pasta; showDirs: false; nameFilters: ["*.png", "*.jpg", "*.jpeg", "*.webp", "*.svg"]; caseSensitive: false; onCountChanged: espera.restart(); onStatusChanged: espera.restart() }
    Timer { id: espera; interval: 150; onTriggered: fotos.ver() }
    Timer { id: some; interval: 5000; onTriggered: fotos.aviso = "" }
    P5.DataSource {
        id: programa
        engine: "executable"
        onNewData: (fonte, r) => { disconnectSource(fonte); fotos.aviso = r["exit code"] ? (r.stderr.trim().split("\n").pop() || "Não deu certo") : ""; fotos.vez++; espera.restart(); some.restart(); }
    }
}
