import QtQuick
import QtQuick.Controls
import QtCore
import org.kde.kirigami as Kirigami
import org.kde.kcmutils as KCM

KCM.SimpleKCM {
    property alias cfg_minutos: minutos.value
    property int cfg_minutosDefault
    property alias cfg_soFavoritos: favoritos.checked
    property bool cfg_soFavoritosDefault
    Kirigami.FormLayout {
        SpinBox { id: minutos; Kirigami.FormData.label: "Trocar sozinho a cada:"; from: 0; to: 720; textFromValue: v => v === 0 ? "nunca" : v + " min"; valueFromText: t => parseInt(t) || 0 }
        CheckBox { id: favoritos; text: "Mostrar só os favoritos" }
        Button { text: "Abrir a pasta de imagens"; icon.name: "folder-pictures"; onClicked: Qt.openUrlExternally(StandardPaths.writableLocation(StandardPaths.PicturesLocation) + "/Splatoon Archives") }
        Label { text: "Guarde ali imagens com o nome da ficha, como splattershot.png ou big-man.jpg."; wrapMode: Text.Wrap; font: Kirigami.Theme.smallFont }
    }
}
