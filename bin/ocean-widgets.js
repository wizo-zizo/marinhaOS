// Roda dentro do Plasma: troca o relógio e as notificações pelos do tema (LIGAR = true) ou desfaz.
// Não mexe em mais nada do painel.
function trocar(lista, tira, poe) {
    var l = lista.filter(function (x) { return x && x !== tira && x !== poe; });
    if (poe) l.push(poe);
    return l;
}
function lerLista(w, chave) {
    var v = w.readConfig(chave, "");
    return (v === undefined || v === null) ? [] : (typeof v === "string" ? v.split(",") : v);
}
var RELOGIOS = ["org.kde.plasma.digitalclock"], MEU = "org.oceanedition.relogio";
panels().forEach(function (p) {
    (LIGAR ? RELOGIOS : [MEU]).forEach(function (tipo) {
        p.widgets(tipo).forEach(function (velho) {
            var i = velho.index, novo = p.addWidget(LIGAR ? MEU : RELOGIOS[0]);
            novo.index = i;
            velho.remove();
        });
    });
    p.widgets("org.kde.plasma.systemtray").forEach(function (t) {
        // até o Plasma 6.7 a bandeja era um contêiner à parte; no 6.8 a configuração fica nela mesma
        var id = t.readConfig("SystrayContainmentId", -1), c = id > 0 ? desktopById(id) || t : t;
        c.currentConfigGroup = ["General"];
        // cada par: widget do KDE que sai, o nosso que entra
        [["org.kde.plasma.notifications", "org.oceanedition.tinta"], ["org.kde.plasma.volume", "org.oceanedition.som"],
         ["org.kde.plasma.networkmanagement", "org.oceanedition.rede"]].forEach(function (par) {
            var tira = LIGAR ? par[0] : par[1], poe = LIGAR ? par[1] : par[0];
            c.writeConfig("extraItems", trocar(lerLista(c, "extraItems"), tira, poe));
            c.writeConfig("shownItems", trocar(lerLista(c, "shownItems"), tira, LIGAR ? poe : ""));
        });
        // a previsão do tempo mora no calendário
        if (LIGAR) ["extraItems", "shownItems"].forEach(function (k) { c.writeConfig(k, trocar(lerLista(c, k), "org.kde.plasma.weather", "")); });
        else if (CLIMA) c.writeConfig("extraItems", trocar(lerLista(c, "extraItems"), "", "org.kde.plasma.weather"));
        // o ícone de temas fica sempre à vista
        var paleta = "org.oceanedition.paleta";
        ["extraItems", "shownItems"].forEach(function (k) { c.writeConfig(k, trocar(lerLista(c, k), paleta, LIGAR ? paleta : "")); });
        c.reloadConfig();
    });
});
