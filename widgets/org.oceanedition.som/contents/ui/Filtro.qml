// Esconde saídas falsas, conectores vazios e sons internos do sistema.
import QtQuick
import org.kde.kitemmodels as KItemModels

KItemModels.KSortFilterProxyModel {
    id: filtro
    property bool aparelhos: true
    filterRowCallback: function (linha, pai) {
        const papel = sourceModel.KItemModels.KRoleNames.role("PulseObject");
        const o = sourceModel.data(sourceModel.index(linha, 0, pai), papel);
        if (!o) return false;
        if (aparelhos) {
            if (o.name === "auto_null" || o.virtualDevice) return false;
            return !(o.ports && o.ports.length === 1 && o.ports[0].availability === 1);   // 1: desconectado
        }
        return !o.virtualStream && o.client?.name !== "libcanberra";
    }
}
