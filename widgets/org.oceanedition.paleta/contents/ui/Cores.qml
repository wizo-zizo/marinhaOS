// As cores da paleta em uso, lidas do esquema de cores do Plasma.
import QtQuick
import org.kde.kirigami as Kirigami
import "Paletas.js" as Paletas

Item {
    id: cores
    width: 1; height: 1     // precisa estar numa janela para receber as cores
    Kirigami.Theme.inherit: false
    Kirigami.Theme.colorSet: Kirigami.Theme.Window
    readonly property color fundo: Kirigami.Theme.backgroundColor
    readonly property color espuma: Kirigami.Theme.textColor
    readonly property color nevoa: Kirigami.Theme.disabledTextColor
    readonly property color a: Kirigami.Theme.highlightColor
    // o Plasma só repassa uma cor de destaque; a segunda tinta vem da paleta de matiz mais próximo
    readonly property color b: Paletas.segunda(a)
    readonly property color ok: Kirigami.Theme.positiveTextColor
    readonly property color aviso: Kirigami.Theme.neutralTextColor
    readonly property color erro: Kirigami.Theme.negativeTextColor
    readonly property color abismo: escuro.Kirigami.Theme.backgroundColor
    readonly property color meio: claro.Kirigami.Theme.backgroundColor
    readonly property color recife: Qt.tint(fundo, Qt.alpha(a, .22))
    readonly property bool parado: Kirigami.Units.longDuration < 2      // animações desligadas no sistema
    readonly property string titulo: "Titan One"
    readonly property string texto: "Nunito"
    Item { id: escuro; Kirigami.Theme.inherit: false; Kirigami.Theme.colorSet: Kirigami.Theme.View }
    Item { id: claro; Kirigami.Theme.inherit: false; Kirigami.Theme.colorSet: Kirigami.Theme.Button }
}
