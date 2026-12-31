import QtQuick
import QtQuick.Controls
import org.kde.kirigami as Kirigami
import org.kde.kcmutils as KCM

KCM.SimpleKCM {
    property string cfg_canto
    property string cfg_cantoDefault
    Kirigami.FormLayout {
        ComboBox {
            Kirigami.FormData.label: "Onde os pingos caem:"
            textRole: "nome"; valueRole: "id"
            model: [{ id: "direita", nome: "No alto, à direita" }, { id: "centro", nome: "No alto, no meio" }, { id: "esquerda", nome: "No alto, à esquerda" },
                    { id: "baixo-direita", nome: "Embaixo, à direita" }, { id: "baixo-esquerda", nome: "Embaixo, à esquerda" }]
            Component.onCompleted: currentIndex = Math.max(0, indexOfValue(cfg_canto))
            onActivated: cfg_canto = currentValue
        }
    }
}
