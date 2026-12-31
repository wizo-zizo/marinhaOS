// Roda dentro do Plasma: põe ou tira um widget da área de trabalho (TIPO, LIGAR), e diz quais estão lá.
var TODOS = ["arquivos", "grizz", "roupa"], TAMANHO = { arquivos: [340, 450], grizz: [330, 290], roupa: [330, 230] };
var mesas = desktops().filter(function (d) { return d.screen >= 0; });
var minhas = function (t) { return mesas.reduce(function (l, d) { return l.concat(d.widgets("org.oceanedition." + t)); }, []); };
if (TIPO && !LIGAR) minhas(TIPO).forEach(function (w) { w.remove(); });
if (TIPO && LIGAR && !minhas(TIPO).length && mesas.length) {
    // coluna da direita, de cima para baixo; a pessoa arrasta depois para onde quiser
    var g = screenGeometry(mesas[0].screen), t = TAMANHO[TIPO], x = g.width - 350 - 40, y = 40;
    if (TIPO === "grizz") y = 40 + 450 + 24;
    if (TIPO === "roupa") { x -= 350; }
    if (y + t[1] > g.height - 70) { x -= 350; y = 40 + 230 + 24; }
    mesas[0].addWidget("org.oceanedition." + TIPO, x, y, t[0], t[1]);
}
print(TODOS.filter(function (t) { return (TIPO === t) ? LIGAR : minhas(t).length > 0; }).join(" "));
