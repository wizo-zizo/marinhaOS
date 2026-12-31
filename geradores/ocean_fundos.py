#!/usr/bin/env python3
"""Papéis de parede originais, um por paleta: naufrágio no fundo do mar, com tinta caindo da superfície.

Só para quem mexe no tema: os PNG prontos estão em fundos/. Precisa do rsvg-convert.
"""
import json
import math
import random
import subprocess
from pathlib import Path
from ocean_edition import PALETAS, mix, paleta
from tinta import bolha, gotas, n, respingo

W, H = 3840, 2160


def morro(r, y, amp, passo):
    pts, x = [], -200
    while x < W + 1100:
        pts.append((x, y + r.uniform(-amp, amp)))
        x += passo * r.uniform(.7, 1.3)
    d = f"M-200 {H + 50}L{n(pts[0][0])} {n(pts[0][1])}"
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        m = (x0 + x1) / 2
        d += f"C{n(m)} {n(y0)} {n(m)} {n(y1)} {n(x1)} {n(y1)}"
    return d + f"V{H + 50}Z"


def alga(r, x, y, alt, larg):
    """Fita que ondula e afina para cima."""
    f, k, e, d = r.uniform(0, 6), r.uniform(1.3, 2.2), [], []
    for i in range(15):
        t = i / 14
        cx = x + math.sin(f + t * k * 3.1) * larg * (1 + 2.2 * t)
        w = larg * (1 - t) ** .7 * (1 + .25 * math.sin(i * 2.1))
        e.append((cx - w, y - alt * t))
        d.append((cx + w, y - alt * t))
    p = e + d[::-1]
    return "M" + "L".join(f"{n(a)} {n(b)}" for a, b in p) + "Z"


def coral(r, x, y, tam):
    s = []

    def ramo(x, y, ang, comp, w):
        x2, y2 = x + math.cos(ang) * comp, y + math.sin(ang) * comp
        s.append(f"M{n(x)} {n(y)}L{n(x2)} {n(y2)}")
        if comp > tam * .17:
            for da in (-.45, .4):
                ramo(x2, y2, ang + da + r.uniform(-.15, .15), comp * r.uniform(.64, .8), w)
    ramo(x, y, -math.pi / 2 + r.uniform(-.2, .2), tam * .42, 1)
    return "".join(s)


NAVIO = ("M0 0C60 78 190 118 420 118H820C960 118 1030 60 1064 -26L1108 -128L1010 -112L998 -66L870 -52L860 -4L300 4L286 -30L150 -26L140 6L-60 -44Z")


def cena(p, semente):
    r = random.Random(semente)
    ab, fu, re_, a = p["abismo"], p["fundo"], p["recife"], p["a"]
    luz = mix(re_, a, .2)
    s = [f'<rect width="{W}" height="{H}" fill="{fu}"/>']
    # a luz some com a profundidade, em faixas chapadas
    for i, (y, f) in enumerate(((0, .42), (190, .33), (420, .25), (700, .17), (1020, .09), (1380, .03))):
        s.append(f'<path fill="{mix(fu, luz, f)}" d="M0 {y}' + "".join(
            f"C{n(x + 160)} {n(y - 34)} {n(x + 320)} {n(y + 34)} {x + 480} {n(y + (r.random() - .5) * 26)}" for x in range(0, W, 480)) + f'V{H}H0Z"/>')
    for x, w, g in ((620, 150, 420), (1050, 90, 330), (1720, 230, 260), (2380, 120, 60), (2820, 200, -80)):
        s.append(f'<path fill="{a}" fill-opacity=".028" d="M{x} 0H{x + w}L{x + w * 2.3 - g} 1750H{x - w * 1.2 - g}Z"/>')
    # respingos grandes e apagados, como tinta se diluindo na água
    for x, y, q, k, o in ((3150, 640, 250, 13, .10), (820, 960, 150, 11, .07), (2360, 1080, 90, 9, .08)):
        s.append(f'<path fill="{a}" fill-opacity="{o}" d="{respingo(x, y, q, k, semente + x, 1.7)}"/>')
    s.append(f'<path fill="{mix(fu, luz, .12)}" d="{morro(r, 1560, 90, 520)}"/>')
    # naufrágio: casco tombado, mastros e cordas
    nav = mix(fu, ab, .35)
    s.append(f'<g transform="translate(2120 1560) rotate(-9) scale(1.02)" fill="{nav}" stroke="{nav}" stroke-linecap="round">'
             f'<path d="{NAVIO}"/><path fill="none" stroke-width="17" d="M330 0L300 -600M620 0L640 -500M860 -20L890 -350M-60 -44L-270 -150"/>'
             '<path fill="none" stroke-width="11" d="M170 -400L440 -430M195 -250L455 -278M530 -350L760 -335"/>'
             '<path fill="none" stroke-width="3.4" d="M302 -590L-260 -146M302 -590L636 -496M640 -496L886 -346M890 -346L1100 -126M170 -400L300 -596L440 -430"/>'
             '<path stroke="none" d="M184 -394L426 -424C400 -360 420 -330 436 -284L330 -262C310 -300 250 -290 206 -262C200 -310 196 -350 184 -394Z"/></g>')
    s.append(f'<g fill="{mix(fu, a, .3)}">' + "".join(f'<path d="{bolha(2520 + i * 118, 1546 - i * 19, 17, i + 2)}"/>' for i in range(4)) + "</g>")
    s.append(f'<path fill="{mix(fu, ab, .55)}" d="{morro(r, 1730, 80, 430)}"/>')
    for _ in range(26):
        x = r.choice((r.uniform(0, 900), r.uniform(1300, 1900), r.uniform(3000, W)))
        s.append(f'<path fill="{mix(fu, ab, .6)}" d="{alga(r, x, 1850, r.uniform(180, 520), r.uniform(12, 24))}"/>')
    cor2 = mix(ab, fu, .25)
    s.append(f'<path fill="{cor2}" d="{morro(r, 1930, 70, 380)}"/>')
    for x, t, c in ((330, 420, mix(ab, a, .42)), (560, 260, mix(ab, p["b"], .38)), (3390, 460, mix(ab, a, .34)), (3640, 280, mix(ab, p["b"], .42)), (1620, 210, mix(ab, a, .28))):
        s.append(f'<path fill="none" stroke="{c}" stroke-width="{n(t / 15)}" stroke-linecap="round" stroke-linejoin="round" d="{coral(r, x, 1975, t)}"/>')
    for _ in range(20):
        s.append(f'<path fill="{ab}" d="{alga(r, r.choice((r.uniform(-20, 620), r.uniform(3150, W))), 2170, r.uniform(240, 760), r.uniform(16, 34))}"/>')
    s.append(f'<path fill="{ab}" d="{morro(r, 2080, 40, 420)}"/>')
    # bolhas
    for cx, y0, q in ((1330, 1700, 15), (2760, 1180, 12), (420, 1300, 10)):
        for i in range(q):
            t = i / q
            s.append(f'<circle cx="{n(cx + r.uniform(-60, 60) * (1 + t))}" cy="{n(y0 - t * 900)}" r="{n(r.uniform(5, 26))}" fill="none" stroke="{mix(re_, p["nevoa"], .5)}" stroke-opacity="{n(.55 - t * .3)}" stroke-width="5"/>')
    # tinta entrando pela superfície, mais carregada à direita
    lista, x = [], 90
    while x < W - 60:
        peso = .35 + .65 * (x / W) ** 2
        l = r.choice((40, 70, 120, 190, 330)) * peso * r.uniform(.8, 1.3)
        h = r.uniform(17, 34)
        lista.append((x, h, max(l, 26)))
        x += h * 3.1 + r.choice((60, 130, 260, 420)) * r.uniform(.7, 1.2) * (1.25 - peso * .5)
    s.append(f'<path fill="{mix(fu, a, .36)}" d="M0 0V34' + gotas(0, W, 34, lista) + 'V0Z"/>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">' + "\n".join(s) + "</svg>"


def main():
    raiz = Path(__file__).resolve().parent.parent / "fundos"
    for i, (chave, (nome, _)) in enumerate(PALETAS.items()):
        pasta = raiz / f"OceanEdition{chave}"
        (pasta / "contents/images").mkdir(parents=True, exist_ok=True)
        (pasta / "metadata.json").write_text(json.dumps({"KPlugin": {"Id": pasta.name, "Name": f"Ocean Edition - {nome}", "License": "CC-BY-4.0",
                                                                    "Authors": [{"Name": "Ocean Edition"}]}}, indent=2, ensure_ascii=False))
        subprocess.run(["rsvg-convert", "-o", str(pasta / f"contents/images/{W}x{H}.png")], input=cena(paleta(chave), 21 + i).encode(), check=True)
        print("Papel de parede:", nome)


if __name__ == "__main__":
    main()
