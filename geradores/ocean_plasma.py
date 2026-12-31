#!/usr/bin/env python3
"""Estilo do Plasma: painel, menus, notificações e widgets.

Um estilo só para as três paletas: as cores vêm do esquema em uso (classes ColorScheme-*).
"""
import json
from ocean_edition import DATA, PALETAS, paleta
from tinta import bolha, gotas, n

FUNDO, CLARO, TINTA, ABISMO, BOTAO = "Background", "Text", "Highlight", "ViewBackground", "ButtonBackground"
CONTRA, OK, AVISO, ERRO = "HighlightedText", "PositiveText", "NeutralText", "NegativeText"


class Folha:
    """Junta peças num SVG, cada uma no seu lugar, com as cores do esquema."""

    def __init__(self):
        self.pecas, self.y = [], 0

    def peca(self, ident, w, h, corpo):
        caixa = f'<rect width="{n(w)}" height="{n(h)}" fill="#000000" fill-opacity="0"/>'
        self.pecas.append(f'<g id="{ident}" transform="translate(0 {n(self.y)})">{caixa}{corpo}</g>')
        self.y += h + 6

    def dica(self, ident, w=4, h=4):
        self.pecas.append(f'<rect id="{ident}" x="-20" y="{n(self.y)}" width="{n(max(w, .001))}" '
                          f'height="{n(h) if h >= .01 else ".001"}" fill="#ff00ff" fill-opacity="0"/>')
        self.y += h + 6

    def margens(self, pre, t, d, b, e):
        for lado, v in (("top", t), ("right", d), ("bottom", b), ("left", e)):
            self.dica(f"{pre}hint-{lado}-margin", *((v, 4) if lado in ("left", "right") else (4, v)))

    def texto(self):
        p = paleta("Recife")
        classes = {"Text": p["espuma"], "Background": p["fundo"], "Highlight": p["a"], "HighlightedText": p["abismo"],
                   "ViewText": p["espuma"], "ViewBackground": p["abismo"], "ButtonText": p["espuma"],
                   "ButtonBackground": p["meio"], "PositiveText": p["ok"], "NeutralText": p["aviso"], "NegativeText": p["erro"]}
        css = "".join(f".ColorScheme-{k}{{color:{v};}}" for k, v in classes.items())
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="600" height="{n(self.y)}" viewBox="0 0 600 {n(self.y)}">'
                f'<style id="current-color-scheme" type="text/css">{css}</style>\n' + "\n".join(self.pecas) + "\n</svg>\n")


def forma(d, cor, op=1, extra=""):
    o = f' fill-opacity="{op}"' if op != 1 else ""
    return f'<path class="ColorScheme-{cor}" fill="currentColor"{o} d="{d}"{extra}/>'


def listras(w, h, passo=20, op=.22):
    """Faixas inclinadas de barra de carregamento; a peça se repete sem emenda (largura múltipla do passo)."""
    d = "".join(f"M{x} {h}L{x + h} 0H{x + h + passo / 2}L{x + passo / 2} {h}Z" for x in range(-2 * passo - h // passo * passo, w + passo, passo))
    return f'<svg x="0" y="0" width="{w}" height="{h}" viewBox="0 0 {w} {h}">' + forma(d, CLARO, op) + "</svg>"


def quadro(f, pre, raios, fundo, op=1, t=0, anel=TINTA, opa=1, topo=None, so_topo=False, listra=0):
    """Moldura em nove peças. raios: se, sd, id, ie. Interior e contorno não se sobrepõem.

    topo: (largura, gotas) faz a tinta do contorno pingar para dentro do quadro.
    """
    R = max(raios)
    M = topo[0] if topo else 20
    pre = pre and pre + "-"

    def canto(r, giro):
        """Canto superior esquerdo, girado para as outras posições."""
        i = max(r - t, .1)
        s = forma(f"M{t} {R}V{r}A{n(i)} {n(i)} 0 0 1 {r} {t}H{R}V{R}Z", fundo, op) if fundo else ""
        if t:
            s += forma(f"M0 {R}V{r}A{r} {r} 0 0 1 {r} 0H{R}V{t}H{r}A{n(i)} {n(i)} 0 0 0 {t} {r}V{R}Z", anel, opa)
        return f'<g transform="rotate({giro} {R / 2} {R / 2})">{s}</g>'

    def lado(giro, comp=20, pingos=None):
        s = forma(f"M0 {t}H{comp}V{R}H0Z", fundo, op) if fundo else ""
        if t:
            s += forma(f"M0 0H{comp}V{t}H0Z", anel, opa)
        if pingos:
            s += forma(f"M0 {t - .2}" + gotas(0, comp, t - .2, pingos) + "Z", anel, opa)
        return s if not giro else f'<g transform="{giro}">{s}</g>'

    for nome, r, g in zip(("topleft", "topright", "bottomright", "bottomleft"), raios, (0, 90, 180, 270)):
        f.peca(pre + nome, R, R, canto(r, g))
    f.peca(pre + "top", M, R, lado("", M, topo and topo[1]))
    f.peca(pre + "bottom", 20, R, lado(f"translate(0 {R}) scale(1 -1)"))
    f.peca(pre + "left", R, 20, lado(f"matrix(0 1 1 0 0 0)"))
    f.peca(pre + "right", R, 20, lado(f"matrix(0 1 -1 0 {R} 0)"))
    f.peca(pre + "center", 20, 20, (forma("M0 0H20V20H0Z", fundo, op) if fundo else "") + (listras(20, 20, 20, listra) if listra else ""))


PINGOS_PAINEL = (560, [(30, 5, 5), (47, 3.4, 8), (133, 4, 3), (210, 5.5, 7), (227, 3.4, 4), (318, 3, 3),
                       (391, 4.4, 8.5), (408, 5, 5), (425, 3.2, 6.5), (520, 4, 3)])


def painel(op):
    f = Folha()
    f.dica("hint-tile-center")
    quadro(f, "", (22, 13, 20, 11), ABISMO, op, 3, topo=PINGOS_PAINEL)
    f.margens("", 5, 6, 4, 6)
    f.margens("thick-", 8, 8, 8, 8)
    f.dica("thick-center")
    return f


def caixa(op, raios=(24, 13, 21, 11), m=(9, 8, 8, 8), fundo=FUNDO, t=3, topo=None, opa=.7):
    f = Folha()
    f.dica("hint-tile-center")
    quadro(f, "", raios, fundo, op, t, TINTA, opa, topo=topo)
    f.margens("", *m)
    return f


def cabecalho():
    f = Folha()
    for pre in ("header", "footer"):
        r = (20, 10, 1, 1) if pre == "header" else (1, 1, 17, 8)
        quadro(f, pre, r, ABISMO, .55, 3, ABISMO, 0)      # deixa livre o contorno da caixa
    f.margens("", 6, 6, 6, 6)
    return f


def botao():
    f = Folha()
    r, rf = (13, 7, 12, 6), (10, 6, 9, 5)
    quadro(f, "shadow", r, None)
    f.margens("shadow-", 0, 0, 0, 0)
    quadro(f, "normal", r, BOTAO, 1, 2.5, TINTA, .22)
    quadro(f, "hover", r, TINTA, .16, 2.5)
    quadro(f, "focus", r, None, 1, 2.5)
    quadro(f, "pressed", r, TINTA, .55, 2.5, CLARO)
    quadro(f, "toolbutton-hover", rf, TINTA, .28, 2)
    quadro(f, "toolbutton-focus", rf, None, 1, 2)
    quadro(f, "toolbutton-pressed", rf, TINTA, .5, 2)
    for pre in ("normal", "hover", "focus", "pressed", "toolbutton-hover", "toolbutton-focus", "toolbutton-pressed"):
        f.margens(pre + "-", 6, 7, 6, 7)
    return f


def item():
    f = Folha()
    f.dica("hint-tile-center")
    r = (13, 7, 12, 6)
    quadro(f, "normal", r, None)
    quadro(f, "hover", r, TINTA, .16, 2, TINTA, .45)
    quadro(f, "selected", r, TINTA, .3, 2.5, TINTA, 1, listra=.1)
    quadro(f, "selected+hover", r, TINTA, .38, 2.5, listra=.12)
    for pre in ("normal", "hover", "selected", "selected+hover"):
        f.margens(pre + "-", 6, 6, 6, 6)
    return f


def tarefas():
    """Botões do gerenciador de tarefas: a janela ativa fica numa poça de tinta."""
    f = Folha()
    f.dica("hint-tile-center")
    r = (12, 7, 11, 6)
    for pre, op, t, opa in (("normal", .1, 0, 1), ("minimized", .04, 0, 1), ("hover", .22, 0, 1), ("focus", .34, 2.5, 1)):
        quadro(f, pre, r, TINTA if pre != "minimized" else CLARO, op, t, TINTA, opa, listra=.13 if pre == "focus" else 0)
    quadro(f, "attention", r, AVISO, .55, 2.5, AVISO)
    quadro(f, "progress", r, OK, .55, listra=.2)
    for pre in ("normal", "minimized", "hover", "focus", "attention", "progress"):
        f.margens(pre + "-", 4, 5, 4, 5)
    for lado, g in (("bottom", 0), ("top", 180), ("left", 90), ("right", 270)):
        f.peca(f"group-expander-{lado}", 12, 12, f'<g transform="rotate({g} 6 6)">' + forma(bolha(6, 9, 2.6, 3), TINTA) + "</g>")
    return f


def campo():
    f = Folha()
    f.dica("hint-tile-center")
    f.dica("hint-focus-over-base")
    r = (10, 8, 6, 9)
    quadro(f, "base", r, ABISMO, 1, 2.5, TINTA, .35)
    quadro(f, "hover", r, None, 1, 2.5, TINTA, .7)
    quadro(f, "focus", r, None, 1, 2.5)
    quadro(f, "focusframe", r, None, 1, 2.5)
    f.margens("base-", 6, 7, 6, 7)
    for pre in ("hover", "focus", "focusframe"):
        f.margens(pre + "-", 0, 0, 0, 0)
    return f


def medidor():
    f = Folha()
    f.dica("hint-tile-center")
    f.dica("hint-bar-size", 10, 10)
    quadro(f, "bar-inactive", (5, 4, 5, 3), CLARO, .18)
    quadro(f, "bar-active", (5, 4, 5, 3), TINTA, listra=.26)
    return f


def deslizante():
    f = Folha()
    f.dica("hint-tile-center")
    f.dica("hint-handle-size", 22, 22)
    quadro(f, "groove", (4, 3, 4, 3), CLARO, .2)
    quadro(f, "groove-highlight", (4, 3, 4, 3), TINTA, listra=.26)
    for o in ("horizontal", "vertical"):
        f.peca(f"{o}-slider-handle", 22, 22, forma(bolha(11, 11, 11, 4), ABISMO) + forma(bolha(11, 11, 8.4, 4), TINTA))
        f.peca(f"{o}-slider-hover", 22, 22, forma(bolha(11, 11, 8.4, 4), CLARO, .45))
        f.peca(f"{o}-slider-focus", 26, 26, forma(bolha(13, 13, 13, 4) + bolha(13, 13, 10.6, 4), CLARO, 1, ' fill-rule="evenodd"'))
        f.peca(f"{o}-slider-shadow", 22, 22, "")
    return f


def chave():
    f = Folha()
    f.dica("hint-stretch-borders")
    f.dica("hint-bar-size", 42, 20)
    quadro(f, "inactive", (8, 6, 9, 5), ABISMO, 1, 2.5, CLARO, .5)
    quadro(f, "active", (8, 6, 9, 5), TINTA, listra=.26)
    f.peca("handle", 20, 20, forma(bolha(10, 10, 10, 6), ABISMO) + forma(bolha(10, 10, 7, 6), CLARO))
    f.peca("handle-hover", 20, 20, forma(bolha(10, 10, 10, 6), ABISMO) + forma(bolha(10, 10, 7.6, 6), CLARO))
    f.peca("handle-pressed", 20, 20, forma(bolha(10, 10, 10, 6), ABISMO) + forma(bolha(10, 10, 6, 6), CLARO))
    f.peca("handle-focus", 24, 24, forma(bolha(12, 12, 12, 6) + bolha(12, 12, 10, 6), CLARO, 1, ' fill-rule="evenodd"'))
    f.peca("handle-shadow", 20, 20, "")
    return f


def rolagem():
    f = Folha()
    f.dica("hint-tile-center")
    f.dica("hint-scrollbar-size", 10, 10)
    quadro(f, "slider", (5, 4, 5, 4), TINTA, .5)
    quadro(f, "mouseover-slider", (5, 4, 5, 4), TINTA)
    quadro(f, "sunken-slider", (5, 4, 5, 4), CLARO)
    for o in ("vertical", "horizontal"):
        quadro(f, f"background-{o}", (5, 4, 5, 4), CLARO, .1)
    return f


def abas():
    f = Folha()
    f.dica("hint-tile-center")
    for lado, r in (("north", (13, 8, 1, 1)), ("south", (1, 1, 12, 7)), ("west", (12, 1, 1, 7)), ("east", (1, 11, 8, 1))):
        quadro(f, f"{lado}-active-tab", r, TINTA, .34, 2.5)
        f.margens(f"{lado}-active-tab-", 7, 7, 7, 7)
    return f


def espera():
    """Indicador de espera: três bolhas girando."""
    f = Folha()
    f.dica("hint-rotation-angle", 6, 6)
    for pre, s in (("", 48), ("22-22-", 22), ("16-16-", 16)):
        k = s / 48
        f.peca(f"{pre}busywidget", s, s, f'<g transform="scale({n(k)})">' + forma(bolha(24, 10, 9, 1), TINTA)
               + forma(bolha(37, 31, 6.5, 2), TINTA, .75) + forma(bolha(13, 33, 4.5, 3), TINTA, .5) + "</g>")
    return f


def opcao():
    f = Folha()
    f.dica("hint-size", 18, 18)
    f.peca("normal", 18, 18, forma(bolha(9, 9, 9, 3) + bolha(9, 9, 6.6, 3), CLARO, .7, ' fill-rule="evenodd"') + forma(bolha(9, 9, 6.6, 3), ABISMO))
    f.peca("checked", 18, 18, forma(bolha(9, 9, 9, 3), TINTA))
    for e in ("hover", "focus"):
        f.peca(e, 18, 18, forma(bolha(9, 9, 9, 3) + bolha(9, 9, 6.6, 3), TINTA, 1, ' fill-rule="evenodd"'))
    f.peca("symbol", 18, 18, forma(bolha(9, 9, 3.6, 5), CONTRA))
    return f


def paletas_js():
    """As duas tintas de cada paleta, para os widgets."""
    pares = ", ".join(f'["{p["a"]}", "{p["b"]}"]' for p in map(paleta, PALETAS))
    lista = ", ".join(json.dumps({"chave": k.lower(), "nome": PALETAS[k][0], **{x: paleta(k)[x] for x in ("a", "b", "fundo", "espuma")}}, ensure_ascii=False) for k in PALETAS)
    return (f"""// Gerado por ocean_plasma.py: [tinta A, tinta B] de cada paleta.
.pragma library
var pares = [{pares}];
var lista = [{lista}];
function segunda(a) {{
    var melhor = pares[0][1], menor = 9;
    pares.forEach(function (p) {{
        var c = Qt.color(p[0]), d = Math.abs(c.r - a.r) + Math.abs(c.g - a.g) + Math.abs(c.b - a.b);
        if (d < menor) {{ menor = d; melhor = p[1]; }}
    }});
    return melhor;
}}
""")


def gerar():
    for ui in [*(DATA / "plasma/plasmoids").glob("org.oceanedition.*/contents/ui"), DATA / "ocean-edition/bloqueio/lockscreen"]:
        if ui.is_dir():
            (ui / "Paletas.js").write_text(paletas_js())
            dados = sorted((ui.parent / "dados").glob("*.json"))      # o QML não lê JSON do disco; vira um módulo
            if dados:
                (ui / "Dados.js").write_text(".pragma library\n" + "".join(f"var {d.stem} = {json.dumps(json.loads(d.read_text()), ensure_ascii=False)};\n" for d in dados))
    raiz = DATA / "plasma/desktoptheme/OceanEdition"
    for sub in ("widgets", "dialogs", "solid/widgets", "solid/dialogs", "translucent/widgets", "translucent/dialogs",
                "opaque/widgets", "opaque/dialogs"):
        (raiz / sub).mkdir(parents=True, exist_ok=True)
    (raiz / "metadata.json").write_text(json.dumps({
        "KPlugin": {"Id": "OceanEdition", "Name": "Ocean Edition", "Version": "0.2", "License": "MIT",
                    "Description": "Painel e widgets com tinta. Segue as cores do esquema em uso.",
                    "Authors": [{"Name": "Ocean Edition"}]},
        "X-Plasma-API": "5.0"}, indent=2, ensure_ascii=False))
    (raiz / "plasmarc").write_text("[ContrastEffect]\nenabled=false\n\n[BlurBehindEffect]\nenabled=false\n")
    dica = dict(raios=(13, 7, 12, 6), m=(6, 7, 6, 7), fundo=ABISMO, t=2.5)
    for pasta, op in (("", 1), ("solid/", 1), ("translucent/", .93), ("opaque/", 1)):
        (raiz / pasta / "widgets/panel-background.svg").write_text(painel(op).texto())
        (raiz / pasta / "dialogs/background.svg").write_text(caixa(op).texto())
        (raiz / pasta / "widgets/background.svg").write_text(caixa(op, m=(10, 10, 10, 10)).texto())
        (raiz / pasta / "widgets/tooltip.svg").write_text(caixa(op, **dica).texto())
    (raiz / "widgets/translucentbackground.svg").write_text(caixa(.8, m=(10, 10, 10, 10)).texto())
    for nome, fazer in {
        "plasmoidheading": cabecalho, "button": botao, "viewitem": item, "tasks": tarefas, "lineedit": campo,
        "bar_meter_horizontal": medidor, "bar_meter_vertical": medidor, "slider": deslizante, "switch": chave,
        "scrollbar": rolagem, "tabbar": abas, "busywidget": espera, "radiobutton": opcao}.items():
        (raiz / f"widgets/{nome}.svg").write_text(fazer().texto())
    print("Estilo do Plasma pronto")


if __name__ == "__main__":
    gerar()
