// Gerado por ocean_plasma.py: [tinta A, tinta B] de cada paleta.
.pragma library
var pares = [["#3ec6d6", "#f07f70"], ["#a48be0", "#a3cf6a"], ["#dcab4c", "#e2765a"]];
function segunda(a) {
    var melhor = pares[0][1], menor = 9;
    pares.forEach(function (p) {
        var c = Qt.color(p[0]), d = Math.abs(c.r - a.r) + Math.abs(c.g - a.g) + Math.abs(c.b - a.b);
        if (d < menor) { menor = d; melhor = p[1]; }
    });
    return melhor;
}
