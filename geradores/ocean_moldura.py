#!/usr/bin/env python3
"""Moldura das janelas (Aurorae). Só a janela ativa tem tinta escorrendo."""
from ocean_edition import DATA, PALETAS, grupo, mix, paleta, rgb
from tinta import bolha, gotas, respingo

E, M, D = 72, 520, 190          # larguras: ponta esquerda, meio que se repete, ponta direita
TOPO, LINHA = 47, 33            # altura da barra e altura onde a tinta acaba
BAIXO, PINGO = 8, 30            # borda de baixo e quanto a tinta escorre para fora da janela

SIMBOLOS = {
    "close": '<circle cx="0" cy="-5.4" r="1.9"/><path d="M0 -3.4V6.4M-5.6 1.8C-5.6 5 -3 6.4 0 6.4S5.6 5 5.6 1.8M-3 -.8H3"/>',
    "minimize": '<path d="M-6.4 .6C-4.4 -3.2 -2.2 -3.2 0 .6S4.4 4.4 6.4 .6"/>',
    "maximize": '<circle cx="0" cy="0" r="5.2"/><path d="M-2 -2.2A3 3 0 0 1 .2 -3"/>',
    "restore": '<circle cx="-1.8" cy="1.8" r="4"/><circle cx="4.2" cy="-4.2" r="2"/>',
    "keepabove": '<path d="M-5 2L0 -4L5 2"/>',
    "keepbelow": '<path d="M-5 -2L0 4L5 -2"/>',
    "alldesktops": '<circle cx="0" cy="0" r="2.4"/><circle cx="0" cy="0" r="6"/>',
    "shade": '<path d="M-5.5 -4H5.5M-5 3L0 -1L5 3"/>',
    "help": '<path d="M-3 -3C-3 -6 3 -6 3 -2.6C3 -.4 0 -.4 0 2M0 5.6V5.7"/>',
}


def path(d, cor, extra=""):
    return f'<path d="{d}" fill="{cor}"{extra}/>'


def ret(w, h, cor, x=0, y=0):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{cor}"/>'


def peca(ident, x, y, w, h, corpo):
    """Cada peça leva um retângulo invisível: assim o tamanho dela é exato."""
    return (f'<g id="{ident}"><g transform="translate({x} {y})">'
            f'<rect width="{w}" height="{h}" fill="#000000" fill-opacity="0"/>{corpo}</g></g>')


def decoracao(p):
    f, a, sombra = p["fundo"], p["a"], mix(p["a"], p["abismo"], .13)
    H = TOPO
    s = []

    def quadro(pre, y, ativo):
        cor = a if ativo else p["recife"]
        manchas = ["", "", ""]
        if ativo:
            tl = f"M0 {LINHA}" + gotas(0, E, LINHA, [(16, 7, 12), (40, 5, 6)]) + f"V0H22A22 22 0 0 0 0 22Z"
            tm = f"M0 {LINHA}" + gotas(0, M, LINHA, [
                (24, 8, 9), (47, 5.5, 13), (112, 6, 5), (176, 9, 12.5), (201, 5, 7),
                (300, 5, 5), (356, 7, 13), (380, 9, 8), (404, 5, 11), (478, 6, 6)]) + "V0H0Z"
            tr = f"M0 {LINHA}" + gotas(0, D, LINHA, [
                (20, 6, 7), (62, 8, 12.5), (86, 5, 8), (134, 6, 6), (160, 9, 13), (179, 4.5, 7)]) \
                + f"V30A30 30 0 0 0 {D - 30} 0H0Z"
            manchas = [
                "",
                path(respingo(250, 17, 7, 8, 5, soltas=False), sombra) + path(bolha(448, 19, 5, 2), sombra)
                + path(bolha(462, 11, 2.6, 3), sombra) + path(bolha(92, 24, 3.4, 5), sombra),
                path(respingo(30, 17, 8, 9, 21, soltas=False), sombra)
                + path(bolha(62, 26, 3.6, 4), sombra) + path(bolha(70, 9, 2.4, 6), sombra)]
        else:
            tl = f"M0 {H}V22A22 22 0 0 1 22 0H{E}V{H}Z"
            tm = f"M0 0H{M}V{H}H0Z"
            tr = f"M0 {H}V0H{D - 30}A30 30 0 0 1 {D} 30V{H}Z"
        base = [path(f"M0 {H}V22A22 22 0 0 1 22 0H{E}V{H}Z", f), ret(M, H, f),
                path(f"M0 {H}V0H{D - 30}A30 30 0 0 1 {D} 30V{H}Z", f)] if ativo else ["", "", ""]
        lado = [ret(4, H - LINHA, cor, 0, LINHA), "", ret(4, H - LINHA, cor, D - 4, LINHA)] if ativo else ["", "", ""]
        B = BAIXO + PINGO
        if ativo:       # a tinta passa da borda e escorre para fora da janela, só nos cantos
            bl = f"M0 0V{BAIXO}" + gotas(0, E, BAIXO, [(20, 5.5, 15), (35, 4, 7)]) + "V0Z"
            br = f"M0 0V{BAIXO}" + gotas(0, D, BAIXO, [(96, 4.5, 9), (117, 7, 27), (133, 4.5, 13), (163, 5.5, 17)]) + "V0Z"
        else:
            bl = f"M0 0V0A8 8 0 0 0 8 {BAIXO}H{E}V0Z"
            br = f"M{D} 0A8 8 0 0 1 {D - 8} {BAIXO}H0V0Z"
        x2, x3 = E + 20, E + M + 40
        return [
            peca(f"{pre}-topleft", 0, y, E, H, base[0] + path(tl, cor) + lado[0] + manchas[0]),
            peca(f"{pre}-top", x2, y, M, H, base[1] + path(tm, cor) + manchas[1]),
            peca(f"{pre}-topright", x3, y, D, H, base[2] + path(tr, cor) + lado[2] + manchas[2]),
            peca(f"{pre}-left", 0, y + 60, E, 40, ret(E, 40, f) + ret(4, 40, cor)),
            peca(f"{pre}-center", x2, y + 60, 40, 40, ret(40, 40, f)),
            peca(f"{pre}-right", x3, y + 60, D, 40, ret(D, 40, f) + ret(4, 40, cor, D - 4)),
            peca(f"{pre}-bottomleft", 0, y + 110, E, B, path(bl, cor)),
            peca(f"{pre}-bottom", x2, y + 110, 40, B, ret(40, BAIXO, cor)),
            peca(f"{pre}-bottomright", x3, y + 110, D, B, path(br, cor))]

    s += quadro("decoration", 0, True) + quadro("decoration-inactive", 170, False)
    s += [peca("decoration-maximized-center", 0, 340, 40, 30, ret(40, 30, a)),
          peca("decoration-maximized-inactive-center", 60, 340, 40, 30, ret(40, 30, p["recife"]))]
    w = E + M + D + 40
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="380" viewBox="0 0 {w} 380">\n'
            + "\n".join(s) + "\n</svg>\n")


def botao(tipo, p):
    cor = p["b"] if tipo == "close" else p["espuma"]
    ab, fu, re_, ne = p["abismo"], p["fundo"], p["recife"], p["nevoa"]
    # estado: (bolha, símbolo, giro, escala x, escala y)
    estados = {
        "active": (cor, ab, 0, 1, 1),
        "hover": (cor, ab, -12, 1.14, 1.14),
        "pressed": (ab, p["a"] if tipo != "close" else p["b"], 0, 1.12, .84),
        "deactivated": (ne, re_, 0, 1, 1),
        "inactive": (fu, ne, 0, 1, 1),
        "hover-inactive": (cor, ab, -12, 1.14, 1.14),
        "pressed-inactive": (ab, p["a"], 0, 1.12, .84),
        "deactivated-inactive": (re_, ne, 0, 1, 1)}
    forma = bolha(0, 0, 11.6, sum(map(ord, tipo)), .09)
    s = [peca(f"{nome}-center", i * 40, 0, 28, 28,
              f'<g transform="translate(14 14) rotate({g}) scale({sx} {sy})">{path(forma, b)}'
              f'<g fill="none" stroke="{t}" stroke-width="2.4" stroke-linecap="round" '
              f'stroke-linejoin="round">{SIMBOLOS[tipo]}</g></g>')
         for i, (nome, (b, t, g, sx, sy)) in enumerate(estados.items())]
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="320" height="28" viewBox="0 0 320 28">\n' + "\n".join(s) + "\n</svg>\n"


def gerar():
    for chave, (nome, _) in PALETAS.items():
        p, ident = paleta(chave), f"OceanEdition{chave}"
        pasta = DATA / "aurorae/themes" / ident
        pasta.mkdir(parents=True, exist_ok=True)
        (pasta / "decoration.svg").write_text(decoracao(p))
        for tipo in SIMBOLOS:
            (pasta / f"{tipo}.svg").write_text(botao(tipo, p))
        (pasta / f"{ident}rc").write_text(
            grupo("General", {
                "TitleAlignment": "Left", "TitleVerticalAlignment": "Center",
                "ActiveTextColor": rgb(p["abismo"]) + (255,), "InactiveTextColor": rgb(p["espuma"]) + (255,),
                "UseTextShadow": "false", "Shadow": "true", "Animation": 150,
                "LeftButtons": "M", "RightButtons": "IAX"})
            + "\n" + grupo("Layout", {
                "BorderLeft": 4, "BorderRight": 4, "BorderBottom": BAIXO, "PaddingBottom": PINGO,
                "TitleEdgeTop": 3, "TitleEdgeBottom": TOPO - 3 - 28,
                "TitleEdgeLeft": 14, "TitleEdgeRight": 13,
                "TitleEdgeTopMaximized": 2, "TitleEdgeBottomMaximized": 2,
                "TitleEdgeLeftMaximized": 8, "TitleEdgeRightMaximized": 8,
                "TitleBorderLeft": 9, "TitleBorderRight": 9, "TitleHeight": 28,
                "ButtonWidth": 28, "ButtonHeight": 28, "ButtonSpacing": 4, "ButtonMarginTop": 0}))
        (pasta / "metadata.desktop").write_text(grupo("Desktop Entry", {
            "Name": f"Ocean Edition - {nome}", "Comment": "Moldura com tinta escorrendo",
            "X-KDE-PluginInfo-Name": ident, "X-KDE-PluginInfo-Version": "0.2"}))
    print("Molduras prontas")


if __name__ == "__main__":
    gerar()
