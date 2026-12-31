.pragma library
// Códigos do tempo da OMM (usados pelo Open-Meteo) em palavras e em desenhos.
function tipo(c) {
    if (c === 0) return "limpo";
    if (c <= 2) return "entre";
    if (c === 3) return "nublado";
    if (c <= 48) return "neblina";
    if (c <= 57) return "garoa";
    if (c <= 67 || (c >= 80 && c <= 82)) return "chuva";
    if (c <= 77 || c === 85 || c === 86) return "neve";
    return "trovoada";
}
function nome(c, dia) {
    return { limpo: dia ? "Céu aberto" : "Noite aberta", entre: "Nuvens passando", nublado: "Céu fechado", neblina: "Neblina", garoa: "Garoa",
             chuva: c === 65 || c === 82 ? "Chuva forte" : "Chuva", neve: "Neve", trovoada: "Trovoada" }[tipo(c)];
}
function buscar(url, certo, errado) {
    const x = new XMLHttpRequest();
    x.onreadystatechange = function () {
        if (x.readyState !== 4) return;
        if (x.status !== 200) { errado(); return; }
        let d; try { d = JSON.parse(x.responseText); } catch (e) { errado(); return; }
        certo(d);
    };
    x.open("GET", url); x.send();
}
