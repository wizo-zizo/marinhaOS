import QtQuick
import QtQuick.Controls
import org.kde.kirigami as Kirigami
import org.kde.kcmutils as KCM

KCM.SimpleKCM {
    property string cfg_feriados
    property string cfg_feriadosDefault
    property alias cfg_segunda: segunda.checked
    property bool cfg_segundaDefault
    property alias cfg_data: data.checked
    property bool cfg_dataDefault
    property alias cfg_cidade: cidade.text
    property string cfg_cidadeDefault
    property double cfg_latitude
    property double cfg_latitudeDefault
    property double cfg_longitude
    property double cfg_longitudeDefault
    Kirigami.FormLayout {
        ComboBox {
            Kirigami.FormData.label: "Feriados:"
            textRole: "nome"; valueRole: "id"
            model: [{ id: "br", nome: "Brasil" }, { id: "pt", nome: "Portugal" }, { id: "", nome: "Nenhum" }]
            Component.onCompleted: currentIndex = Math.max(0, indexOfValue(cfg_feriados))
            onActivated: cfg_feriados = currentValue
        }
        CheckBox { id: segunda; text: "A semana começa na segunda" }
        CheckBox { id: data; text: "Mostrar a data no painel" }
        TextField { id: cidade; visible: false }
        Label { Kirigami.FormData.label: "Previsão do tempo:"; text: cidade.text || "Escolha a cidade abrindo o calendário" }
        Button { visible: cidade.text !== ""; text: "Desligar a previsão"; onClicked: cidade.text = "" }
        Label { text: "Dados do Open-Meteo.com (CC BY 4.0)"; font: Kirigami.Theme.smallFont }
    }
}
