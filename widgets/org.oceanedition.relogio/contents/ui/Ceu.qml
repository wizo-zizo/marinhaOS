// Desenho do tempo em tinta: sol respingado, nuvem de espuma, gotas.
import QtQuick
import "Tinta.js" as Tinta
import "Tempo.js" as Tempo

Item {
    id: ceu
    required property var cores
    property int codigo: 0
    property bool claro: true
    property bool vivo: false
    readonly property string tipo: Tempo.tipo(codigo)
    readonly property bool astro: tipo === "limpo" || tipo === "entre"
    implicitWidth: 48; implicitHeight: 48
    Item {
        width: 48; height: 48; scale: ceu.width / 48; transformOrigin: Item.TopLeft
        Mancha {
            visible: ceu.astro && ceu.claro; width: 48; height: 48
            x: ceu.tipo === "entre" ? 7 : 0; y: ceu.tipo === "entre" ? -6 : 0; scale: ceu.tipo === "entre" ? .8 : 1
            cor: ceu.cores.aviso; desenho: Tinta.respingo(24, 24, 15, 10, 6, 1.4)
            NumberAnimation on rotation { from: 0; to: 360; duration: 40000; loops: Animation.Infinite; running: ceu.vivo && !ceu.cores.parado }
        }
        Mancha { visible: ceu.astro && !ceu.claro; x: ceu.tipo === "entre" ? 8 : 0; y: ceu.tipo === "entre" ? -6 : 0; width: 48; height: 48; cor: ceu.cores.espuma; desenho: "M30 7C18 7 9 15 9 26S18 43 29 42C35 41.4 39 38 40.6 34C30 36 23 30 23 21.6C23 15 26 10 30 7Z" }
        Mancha { visible: ceu.tipo !== "limpo"; width: 48; height: 48; y: ceu.tipo === "entre" ? 6 : ceu.tipo === "nublado" || ceu.tipo === "neblina" ? 2 : -5; cor: ceu.tipo === "entre" ? ceu.cores.espuma : ceu.cores.nevoa
            desenho: "M13 36C7 36 3 32.4 3 27.6C3 23 6.6 19.8 11 19.6C12 13.4 17 10 23 10C29 10 33.4 13.6 34.8 18.6C40.8 18.4 45 22 45 27.4C45 32.6 41 36 35.4 36Z" }
        Repeater {      // gotas de tinta
            model: ceu.tipo === "garoa" ? [[14, 0], [30, 3]] : ceu.tipo === "chuva" ? [[9, 1], [20, 4], [31, 1]] : ceu.tipo === "trovoada" ? [[8, 2], [34, 2]] : []
            Mancha { required property var modelData; x: modelData[0]; y: 31 + modelData[1]; width: 9; height: 13; cor: ceu.cores.a; desenho: "M5 0C5.8 4 9 5.6 9 8.6A4.4 4.4 0 0 1 .2 8.6C.2 5.6 4 4 5 0Z" }
        }
        Repeater { model: ceu.tipo === "neve" ? [[11, 34], [22, 38], [33, 34]] : []; Rectangle { required property var modelData; x: modelData[0]; y: modelData[1]; width: 7; height: 7; radius: 3.5; color: ceu.cores.espuma } }
        Mancha { visible: ceu.tipo === "trovoada"; width: 48; height: 48; cor: ceu.cores.b; desenho: "M25 24L16 36.5H22.5L19.5 47L32 32.6H25.4L30 24Z" }
        Repeater { model: ceu.tipo === "neblina" ? 2 : 0; Rectangle { required property int index; x: 6 + index * 6; y: 40 + index * 0 - index * -5; width: 30; height: 3; radius: 1.5; color: ceu.cores.nevoa } }
    }
}
