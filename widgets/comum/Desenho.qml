// Mostra um desenho de Desenhos.js no tamanho pedido.
import QtQuick
import "Desenhos.js" as Desenhos

Item {
    id: peca
    required property var cores
    property string qual: ""
    Item {
        width: 100; height: 100; scale: Math.min(peca.width, peca.height) / 100; transformOrigin: Item.TopLeft
        x: (peca.width - 100 * scale) / 2; y: (peca.height - 100 * scale) / 2
        Repeater {
            model: Desenhos.todos[peca.qual] ?? []
            Mancha {
                required property var modelData
                readonly property string tom: modelData[0]
                width: 100; height: 100; desenho: modelData[1]; grossura: 4.5; contorno: "#0a0e14"
                cor: ({ a: peca.cores.a, b: peca.cores.b, n: peca.cores.espuma, e: peca.cores.recife, aviso: peca.cores.aviso })[tom] ?? "transparent"
            }
        }
    }
}
