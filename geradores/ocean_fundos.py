#!/usr/bin/env python3
"""Papéis de parede originais, um por tema: recife de corais, criatura do abismo, porto ao entardecer e cidade pintada.

Só para quem mexe no tema: os PNG prontos estão em fundos/. Precisa do rsvg-convert.
"""
import json
import math
import random
import subprocess
import sys
from pathlib import Path
from ocean_edition import PALETAS, mix, paleta
from tinta import bolha, n, respingo, suave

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


def caminho(d, cor, o=1, extra=""):
    return f'<path d="{d}" fill="{cor}"' + (f' fill-opacity="{o}"' if o != 1 else "") + f"{extra}/>"


def traco(d, cor, w, o=1):
    return f'<path d="{d}" fill="none" stroke="{cor}" stroke-width="{n(w)}" stroke-linecap="round" stroke-linejoin="round"' + (f' stroke-opacity="{o}"' if o != 1 else "") + "/>"


def poli(pts):
    return "M" + "L".join(f"{n(x)} {n(y)}" for x, y in pts) + "Z"


def pincelada(r, x0, x1, y, alt, falhas=9):
    """Faixa de pincel seco: miolo cheio e pontas desfiadas."""
    e, d = [], []
    for i in range(falhas + 1):
        yy = y + alt * i / falhas
        e.append((x0 + r.uniform(0, 1) ** 2 * alt * 2.6, yy))
        d.append((x1 - r.uniform(0, 1) ** 2 * alt * 2.6, yy))
    m = [(x0 + (x1 - x0) * k / 6, y + r.uniform(-.06, .06) * alt) for k in range(1, 6)]
    b = [(x1 - (x1 - x0) * k / 6, y + alt + r.uniform(-.06, .06) * alt) for k in range(1, 6)]
    return poli(e[:1] + m + d + b + e[::-1])


def ondas(r, y, amp, passo, fim=H):
    pts, x = [], -200
    while x < W + 1500:
        pts.append((x, y + r.uniform(-amp, amp)))
        x += passo * r.uniform(.7, 1.3)
    d = f"M{n(pts[0][0])} {n(pts[0][1])}"
    for (a, b), (c, e) in zip(pts, pts[1:]):
        m = (a + c) / 2
        d += f"C{n(m)} {n(b)} {n(m)} {n(e)} {n(c)} {n(e)}"
    return d + f"V{fim}H-200Z"


def galhos(r, x, y, tam, grosso, cor, cor2=None, ang=-math.pi / 2, abre=.5):
    """Coral de galhos: cada ramo é mais fino que o anterior e termina em bolinha."""
    s, pontas = [], []

    def ramo(x, y, ang, comp, w, f):
        x2, y2 = x + math.cos(ang) * comp, y + math.sin(ang) * comp
        cx, cy = (x + x2) / 2 + math.cos(ang + 1.57) * comp * r.uniform(-.14, .14), (y + y2) / 2 + math.sin(ang + 1.57) * comp * r.uniform(-.14, .14)
        s.append(traco(f"M{n(x)} {n(y)}Q{n(cx)} {n(cy)} {n(x2)} {n(y2)}", cor, w))
        if f:
            for da in (-abre, abre * .85) + ((0,) if r.random() < .35 else ()):
                ramo(x2, y2, ang + da + r.uniform(-.16, .16), comp * r.uniform(.62, .82), w * .76, f - 1)
        else:
            pontas.append((x2, y2, w * .62))
    ramo(x, y, ang, tam * .34, grosso, 4)
    return "".join(s) + "".join(f'<circle cx="{n(a)}" cy="{n(b)}" r="{n(c)}" fill="{cor2 or cor}"/>' for a, b, c in pontas)


def cerebro(r, x, y, q, cor, sulco):
    """Coral-cérebro: meia bola com sulcos."""
    s = caminho(f"M{n(x - q)} {n(y)}C{n(x - q * 1.05)} {n(y - q * .8)} {n(x - q * .5)} {n(y - q * 1.02)} {n(x)} {n(y - q)}S{n(x + q * 1.06)} {n(y - q * .75)} {n(x + q)} {n(y)}Z", cor)
    for i in range(5):
        k = q * (.86 - i * .17)
        s += traco(f"M{n(x - k)} {n(y - q * .08)}C{n(x - k)} {n(y - k * .9)} {n(x - k * .4)} {n(y - k * r.uniform(.9, 1.12))} {n(x + k * .1)} {n(y - k * r.uniform(.82, 1.02))}S{n(x + k)} {n(y - k * .7)} {n(x + k)} {n(y - q * .08)}", sulco, q * .045)
    return s


def tubos(r, x, y, tam, cor, boca, quantos=5):
    """Esponjas em tubo."""
    s = ""
    for i in sorted(range(quantos), key=lambda i: -abs(i - quantos / 2)):
        w = tam * r.uniform(.11, .16)
        cx, h, t = x + (i - quantos / 2 + .5) * tam * .2, tam * r.uniform(.5, 1.05), (i - quantos / 2 + .5) * tam * .07
        s += caminho(f"M{n(cx - w * .7)} {n(y)}C{n(cx - w * .8)} {n(y - h * .4)} {n(cx + t - w)} {n(y - h * .6)} {n(cx + t - w)} {n(y - h)}H{n(cx + t + w)}C{n(cx + t + w)} {n(y - h * .6)} {n(cx + w * .8)} {n(y - h * .4)} {n(cx + w * .7)} {n(y)}Z", cor)
        s += f'<ellipse cx="{n(cx + t)}" cy="{n(y - h)}" rx="{n(w)}" ry="{n(w * .42)}" fill="{cor}"/><ellipse cx="{n(cx + t)}" cy="{n(y - h)}" rx="{n(w * .68)}" ry="{n(w * .25)}" fill="{boca}"/>'
    return s


def leque(r, x, y, q, cor, veio):
    """Gorgônia: um leque recortado com veios."""
    pts = [(x, y)]
    for i in range(23):
        t = math.pi * (1.08 + .84 * i / 22)
        k = q * (1.02 if i % 2 else .9) * r.uniform(.95, 1.05)
        pts.append((x + math.cos(t) * k * .92, y + math.sin(t) * k))
    s = caminho(suave(pts, .8), cor)
    for i in range(9):
        t = math.pi * (1.14 + .72 * i / 8)
        s += traco(f"M{n(x)} {n(y)}Q{n(x + math.cos(t) * q * .3)} {n(y + math.sin(t) * q * .55)} {n(x + math.cos(t) * q * .76)} {n(y + math.sin(t) * q * .82)}", veio, q * .022)
    return s


def anemona(r, x, y, q, cor, ponta):
    s = ""
    for i in range(15):
        t = (i / 14 - .5) * 2
        x2, y2 = x + t * q * 1.1, y - q * (1.05 - .5 * t * t) * r.uniform(.85, 1.1)
        s += traco(f"M{n(x + t * q * .4)} {n(y)}Q{n(x + t * q * .5)} {n(y - q * .6)} {n(x2)} {n(y2)}", cor, q * .11) + f'<circle cx="{n(x2)}" cy="{n(y2)}" r="{n(q * .085)}" fill="{ponta}"/>'
    return s


def peixe(x, y, q, cor, olho, vira=1, giro=0, listra=None):
    s = caminho("M-50 0C-30 -30 14 -34 46 -4C50 0 50 2 46 5C14 34 -30 30 -50 0ZM-44 0L-82 -28C-74 -8 -74 8 -82 28ZM-14 -26C-4 -46 14 -44 22 -24Z", cor)
    if listra:
        s += caminho("M-16 -26C-24 -8 -24 8 -16 26L-4 28C-11 9 -11 -9 -4 -28Z", listra)
    return f'<g transform="translate({n(x)} {n(y)}) scale({n(q * vira)} {n(q)}) rotate({giro})">{s}<circle cx="28" cy="-5" r="5.4" fill="{olho}"/></g>'


def brilho(x, y, q, cor, camadas, semente, o=.1):
    """Luz em manchas chapadas, uma por cima da outra."""
    return "".join(caminho(bolha(x, y, q * k, semente + i, .05), cor, o) for i, k in enumerate(camadas))


def bolhas(r, x, y, sobe, q, cor):
    s = ""
    for i in range(q):
        t = i / q
        c, cx, cy = r.uniform(5, 24), x + r.uniform(-55, 55) * (1 + t), y - t * sobe
        s += f'<circle cx="{n(cx)}" cy="{n(cy)}" r="{n(c)}" fill="none" stroke="{cor}" stroke-opacity="{n(.6 - t * .3)}" stroke-width="5"/>' + traco(f"M{n(cx - c * .5)} {n(cy - c * .1)}A{n(c * .5)} {n(c * .5)} 0 0 1 {n(cx - c * .05)} {n(cy - c * .5)}", cor, 4, .6)
    return s


# ------------------------------------------------------------------ Recife: jardim de corais
def recife(p, sem):
    r = random.Random(sem)
    ab, fu, a, b, ok, av = p["abismo"], p["fundo"], p["a"], p["b"], p["ok"], p["aviso"]
    agua = mix(ab, a, .34)
    s = [f'<rect width="{W}" height="{H}" fill="{mix(ab, a, .12)}"/>']
    for i, (y, f) in enumerate(((-60, .44), (150, .38), (340, .32), (560, .27), (820, .22), (1100, .17))):
        s.append(caminho(ondas(r, y, 30, 520), mix(ab, a, f)))
        for _ in range(3):
            x = r.uniform(-200, W - 700)
            s.append(caminho(pincelada(r, x, x + r.uniform(600, 1500), y + r.uniform(60, 150), r.uniform(16, 34)), mix(ab, a, f + .05), .6))
    for x, w, g in ((900, 170, 380), (1420, 100, 260), (1880, 260, 120), (2500, 130, -90), (2900, 210, -260)):
        s.append(caminho(f"M{x} 0H{x + w}L{x + w * 2.5 - g} 1800H{x - w * 1.3 - g}Z", mix(a, "#ffffff", .4), .05))
    # raia passando por cima
    s.append(f'<g transform="translate(1500 470) rotate(-13) scale(1.25)" fill="{mix(ab, a, .16)}"><path d="M10 10C90 -60 60 -190 -40 -300C120 -270 260 -170 300 -40C330 -20 350 0 352 26C350 52 326 68 300 82C280 210 170 320 10 360C90 250 100 130 10 44C0 34 0 20 10 10Z"/>'
             '<path d="M20 14C-120 6 -260 40 -430 10C-280 66 -120 52 20 40ZM318 -28C350 -48 386 -40 396 -14C376 -18 356 -10 344 4ZM318 82C350 102 386 94 396 68C376 72 356 64 344 50Z"/></g>')
    # paredões do fundo
    for y, f, amp in ((1420, .17, 120), (1600, .12, 90)):
        s.append(caminho(ondas(r, y, amp, 470), mix(ab, a, f)))
    fundo_cores = [mix(ab, c, .3) for c in (a, b, ok, a)]
    for _ in range(15):
        x, y, t = r.uniform(0, W), r.uniform(1560, 1680), r.uniform(120, 260)
        c = r.choice(fundo_cores)
        s.append(r.choice((lambda: galhos(r, x, y, t * 1.5, t * .11, c), lambda: cerebro(r, x, y, t * .7, c, mix(c, ab, .3)), lambda: tubos(r, x, y, t, c, mix(c, ab, .5)), lambda: leque(r, x, y, t, c, mix(c, ab, .3))))())
    # cardume
    for i in range(34):
        t = i / 34
        x, y = 640 + t * 1500 + r.uniform(-90, 90), 1130 - math.sin(t * 3.1) * 300 + r.uniform(-120, 120)
        s.append(peixe(x, y, r.uniform(.42, .72), mix(ab, b if i % 7 == 0 else a, .66 if i % 7 == 0 else .52), ab, 1, r.randint(-16, 6)))
    # recife da frente: laterais altas, clareira no meio
    s.append(caminho(f"M-20 {H}V1240C120 1200 240 1290 330 1400S560 1560 760 1640S1200 1810 1620 1830S2300 1840 2660 1760S3150 1560 3300 1420S3640 1180 3860 1160V{H}Z", mix(ab, fu, .75)))
    s.append(caminho(f"M-20 {H}V1500C160 1500 330 1640 560 1740S1250 1930 1900 1940S2900 1880 3240 1720S3660 1480 3860 1450V{H}Z", mix(ab, fu, .3)))
    vivo = lambda c, k=.74: mix(ab, c, k)
    itens = [(150, 1330, "leque", 330, b), (420, 1500, "galhos", 520, a), (640, 1640, "tubos", 300, av), (880, 1730, "cerebro", 170, ok), (1130, 1800, "anemona", 130, b), (1400, 1850, "galhos", 250, ok),
             (2280, 1870, "anemona", 110, a), (2540, 1840, "cerebro", 140, b), (2790, 1780, "tubos", 260, a), (3040, 1690, "galhos", 440, b), (3300, 1540, "leque", 300, ok), (3580, 1330, "galhos", 560, av), (3740, 1330, "cerebro", 170, a)]
    for x, y, tipo, t, c in itens:
        base, det = vivo(c, .62), vivo(c, .92)
        s.append({"leque": lambda: leque(r, x, y, t, base, vivo(c, .36)), "galhos": lambda: galhos(r, x, y, t, t * .085, base, det), "tubos": lambda: tubos(r, x, y, t, base, vivo(c, .26)),
                  "cerebro": lambda: cerebro(r, x, y + 30, t, base, vivo(c, .4)), "anemona": lambda: anemona(r, x, y + 20, t, base, det)}[tipo]())
    for x, y, q, v, c, g in ((1010, 1420, 1.7, 1, b, -8), (1250, 1530, 1.15, 1, av, 6), (2700, 1330, 1.5, -1, av, -6), (2470, 1470, 1.05, -1, b, 8)):
        s.append(peixe(x, y, q, vivo(c, .84), ab, v, g, mix(c, p["espuma"], .6)))
    s.append(caminho(ondas(r, 2030, 46, 380), ab))
    for _ in range(26):
        x = r.choice((r.uniform(-20, 760), r.uniform(3050, W)))
        s.append(caminho(alga(r, x, 2170, r.uniform(220, 620), r.uniform(15, 30)), ab))
    for x, y, t, c in ((240, 2090, 260, b), (3480, 2080, 300, a), (1780, 2070, 130, b)):
        s.append(galhos(r, x, y, t, t * .1, vivo(c, .36), vivo(c, .5)))
    s += [bolhas(r, 1330, 1760, 1100, 15, p["espuma"]), bolhas(r, 2960, 1500, 800, 11, p["espuma"])]
    return s


def criatura(p, r, preto, ix, iy):
    """Peixe-lanterna enorme, de perfil, olhando para a própria isca em (ix, iy)."""
    ab, a, b, s = p["abismo"], p["a"], p["b"], []
    # corpo da criatura
    corpo = mix(ab, a, .2)
    sombra, dorso, luzb = mix(ab, a, .1), mix(ab, a, .3), mix(ab, b, .52)
    s.append(caminho("M3180 1000C3420 900 3640 760 3900 640V1760C3640 1700 3440 1560 3200 1440Z", sombra))
    s.append(caminho("M2360 560C2420 400 2560 300 2700 250C2690 330 2750 380 2820 420C2850 330 2960 260 3060 240C3040 330 3090 420 3160 470C3220 400 3300 370 3390 370C3340 450 3370 560 3430 640L3300 900H2400Z", sombra))
    s.append(caminho("M1640 1010C1700 800 1880 620 2160 540C2520 440 2920 520 3180 720C3400 880 3440 1140 3340 1370C3220 1630 2920 1770 2580 1790C2260 1810 1960 1760 1790 1640C1720 1590 1690 1540 1700 1490C1950 1500 2200 1440 2330 1290C2150 1220 1840 1200 1660 1150C1620 1110 1620 1060 1640 1010Z", corpo))
    # luz da isca batendo no focinho e no queixo
    s.append(caminho("M1640 1010C1700 800 1880 620 2160 540C2240 518 2320 506 2400 503C2150 600 1930 760 1850 1000C1830 1060 1840 1110 1880 1172C1780 1180 1710 1166 1660 1150C1620 1110 1620 1060 1640 1010Z", mix(corpo, luzb, .5)))
    s.append(caminho("M1700 1490C1950 1500 2200 1440 2330 1290C2300 1420 2200 1560 1990 1600C1880 1620 1790 1600 1740 1580C1700 1550 1690 1520 1700 1490Z", mix(corpo, luzb, .32)))
    # boca
    s.append(caminho("M1660 1150C1840 1200 2150 1220 2330 1290C2200 1440 1950 1500 1700 1490C1850 1440 1930 1390 1950 1330C1930 1260 1810 1200 1660 1150Z", mix(preto, p["erro"], .1)))
    dente = mix(p["espuma"], b, .22)
    for x, y, h, k in ((1700, 1160, 150, 24), (1790, 1180, 210, 28), (1885, 1200, 130, 23), (1970, 1213, 190, 27), (2065, 1228, 120, 22), (2145, 1243, 92, 18), (2215, 1258, 62, 14)):
        s.append(caminho(f"M{x - k} {y}Q{x - k * .2} {y + h * .6} {x + 12} {y + h}Q{x + k * .8} {y + h * .5} {x + k} {y + 8}Z", dente))
    for x, y, h, k in ((1745, 1494, 170, 25), (1842, 1491, 110, 22), (1930, 1478, 185, 26), (2025, 1455, 120, 22), (2110, 1425, 100, 19), (2185, 1388, 66, 15)):
        s.append(caminho(f"M{x - k} {y}Q{x - k * .1} {y - h * .6} {x + 16} {y - h}Q{x + k * .8} {y - h * .5} {x + k} {y - 8}Z", mix(dente, corpo, .18)))
    # olho
    s.append(caminho(bolha(2085, 860, 150, 3), sombra) + caminho(bolha(2075, 858, 112, 5), mix(b, p["espuma"], .2)) + caminho(bolha(2042, 862, 56, 8), preto) + caminho(bolha(2020, 828, 20, 2), p["espuma"]))
    s.append(traco("M1930 760C2010 680 2130 670 2230 740", sombra, 34))
    # pinceladas de escama, guelra, nadadeira e pontos de luz
    for x, y, w in ((2420, 640, 420), (2560, 760, 520), (2660, 900, 430), (2500, 1540, 520), (2700, 1420, 380), (2350, 1660, 420)):
        s.append(caminho(pincelada(r, x, x + w, y, 34), dorso, .75))
    s.append(traco("M2500 960C2580 1100 2570 1290 2460 1420M2600 990C2670 1110 2665 1270 2580 1380", sombra, 26))
    s.append(caminho("M2740 1230C2900 1190 3060 1260 3190 1390C3100 1390 3080 1430 3110 1490C3030 1460 2980 1490 2990 1560C2910 1500 2860 1490 2830 1520C2830 1420 2790 1310 2740 1230Z", dorso))
    s.append(traco("M2800 1270L3060 1420M2810 1320L2960 1480", corpo, 16))
    for i in range(13):
        x, y = 2300 + i * 88, 1120 + math.sin(i * .55) * 60 - i * 9
        s.append(caminho(bolha(x, y, 34, i), b, .12) + caminho(bolha(x, y, 13 - i * .35, i + 3), b, .85))
    # haste e isca
    s.append(traco("M2210 540C2120 300 1880 190 1620 250C1420 300 1320 460 1296 690", mix(corpo, luzb, .35), 26) + traco("M2210 540C2120 300 1880 190 1620 250C1420 300 1320 460 1296 690", luzb, 9))
    for i in range(6):
        t = -1.2 + i * .48
        s.append(traco(f"M{ix} {iy}Q{n(ix + math.sin(t) * 90)} {n(iy + 90)} {n(ix + math.sin(t) * 150)} {n(iy + 150 + math.cos(t) * 60)}", mix(b, ab, .35), 9))
    s.append(caminho(respingo(ix, iy, 92, 10, 14, 1.55), b) + caminho(bolha(ix, iy, 62, 4), mix(b, "#ffffff", .5)) + caminho(bolha(ix - 16, iy - 18, 24, 6), "#ffffff", .85))
    return s


def agua_viva(p, r, x, y, q, c, o):
    ab, s = p["abismo"], []
    a = p["a"]
    cor = mix(ab, c, o)
    s.append(brilho(x, y, q, c, (2.6, 1.9), int(x), .035))
    for i in range(6):
        dx = (i - 2.5) * q * .29
        s.append(traco(f"M{n(x + dx)} {n(y)}C{n(x + dx - q * .3)} {n(y + q * .8)} {n(x + dx + q * .35)} {n(y + q * 1.5)} {n(x + dx * .7)} {n(y + q * r.uniform(2, 3))}", mix(ab, c, o * .7), q * .07))
    s.append(caminho(f"M{x - q} {y}C{x - q} {n(y - q * 1.3)} {x + q} {n(y - q * 1.3)} {x + q} {y}Q{n(x + q * .8)} {n(y + q * .26)} {n(x + q * .6)} {n(y + q * .02)}T{n(x + q * .2)} {n(y + q * .02)}T{n(x - q * .2)} {n(y + q * .02)}T{n(x - q * .6)} {n(y + q * .02)}T{x - q} {y}Z", cor))
    s.append(traco(f"M{n(x - q * .62)} {n(y - q * .3)}C{n(x - q * .55)} {n(y - q * .7)} {n(x - q * .25)} {n(y - q * .82)} {x} {n(y - q * .84)}", mix(cor, "#ffffff", .3), q * .09))
    return "".join(s)


# ------------------------------------------------------------------ Abissal: a criatura e a isca
def abissal(p, sem):
    r = random.Random(sem)
    ab, fu, a, b = p["abismo"], p["fundo"], p["a"], p["b"]
    preto = mix(ab, "#000000", .45)
    s = [f'<rect width="{W}" height="{H}" fill="{preto}"/>']
    for y, f in ((-60, .15), (260, .11), (560, .075), (900, .04)):
        s.append(caminho(ondas(r, y, 40, 600), mix(preto, a, f)))
        for _ in range(3):
            x = r.uniform(-200, W - 900)
            s.append(caminho(pincelada(r, x, x + r.uniform(700, 1700), y + r.uniform(60, 220), r.uniform(18, 40)), mix(preto, a, f + .03), .7))
    ix, iy = 1290, 800                      # a isca
    s.append(brilho(ix, iy, 1, b, (1080, 820, 600, 420, 280, 180), 5, .042))
    s.append(caminho(ondas(r, 1760, 90, 520), mix(preto, a, .07)))
    s += criatura(p, r, preto, ix, iy)
    for x, y, q, c, o in ((470, 520, 150, a, .62), (820, 1210, 92, a, .5), (300, 1190, 62, b, .42), (1010, 330, 60, a, .4)):
        s.append(agua_viva(p, r, x, y, q, c, o))
    # chaminés do fundo e o pequeno submarino, para dar o tamanho
    s.append(caminho(ondas(r, 1930, 60, 430), mix(preto, a, .035)))
    for x, h, w in ((180, 520, 84), (420, 330, 64), (640, 210, 50), (3560, 300, 70)):
        s.append(caminho(f"M{x - w} 2010C{x - w * .5} {2010 - h * .5} {x - w * .7} {2010 - h * .8} {x - w * .45} {2010 - h}H{x + w * .4}C{x + w * .7} {2010 - h * .7} {x + w * .4} {2010 - h * .4} {x + w} 2010Z", mix(preto, a, .055)))
        for i in range(4):
            s.append(caminho(bolha(x + r.uniform(-20, 20) + i * 16, 1990 - h - i * 84, 40 + i * 20, i + x), a, .07 - i * .013))
    s.append(brilho(900, 1640, 1, p["aviso"], (150, 95), 2, .07) + caminho("M890 1636V1654L420 1790V1500Z", "url(#feixe)"))
    s.append(f'<g transform="translate(960 1645)" fill="{mix(ab, a, .5)}"><path d="M-84 0C-84 -36 -48 -48 0 -48H34C80 -48 104 -28 104 0S80 46 34 46H0C-48 46 -84 36 -84 0Z"/><path d="M-14 -44V-78H36V-44ZM100 -26L138 -44V44L100 26Z"/><circle cx="-50" cy="0" r="19" fill="{p["aviso"]}"/><circle cx="6" cy="0" r="13" fill="{preto}"/><circle cx="48" cy="0" r="13" fill="{preto}"/></g>')
    s.append(caminho(ondas(r, 2070, 34, 400), preto))
    for _ in range(90):
        x, y = r.uniform(0, W), r.uniform(60, 2000)
        s.append(f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r.uniform(2, 6))}" fill="{r.choice((a, b, p["espuma"]))}" fill-opacity="{n(r.uniform(.1, .4))}"/>')
    return s


# ------------------------------------------------------------------ Porto: fim de tarde escuro, sem azul
def porto(p, sem):
    r = random.Random(sem)
    noite, brasa, ambar = "#17100e", p["b"], p["a"]
    hor = 1290
    s = [f'<rect width="{W}" height="{H}" fill="{mix(noite, "#5a2a1c", .25)}"/>']
    ceu = [(-60, .06), (170, .13), (340, .21), (510, .30), (680, .40), (840, .51), (990, .62), (1120, .73)]
    for y, f in ceu:
        cor = mix(mix(noite, "#8f3d28", min(1, f * 1.15)), ambar, max(0, f - .42) * .75)
        s.append(caminho(ondas(r, y, 24, 640), cor))
        for _ in range(5):
            x = r.uniform(-300, W - 500)
            s.append(caminho(pincelada(r, x, x + r.uniform(500, 1500), y + r.uniform(30, 130), r.uniform(12, 30)), mix(cor, r.choice((ambar, noite)), .12), .8))
    sx = 2320
    s.append(brilho(sx, hor - 60, 1, ambar, (820, 640, 480, 360), 3, .07))
    s.append(caminho(bolha(sx, hor - 60, 250, 6, .025), mix(ambar, "#fff0c0", .3)))
    # nuvens de tinta, longas, com barriga iluminada
    for x, y, w, c in ((420, 420, 1150, .3), (2500, 330, 1250, .26), (1500, 640, 900, .42), (3020, 760, 900, .5), (120, 860, 760, .5)):
        cor = mix(noite, "#7a3426", c)
        pts = [(x, y)] + [(x + w * k / 6, y - r.uniform(30, 95)) for k in range(1, 6)] + [(x + w, y)] + [(x + w * k / 6, y + r.uniform(14, 34)) for k in range(5, 0, -1)]
        s.append(caminho(suave(pts, 1), cor) + caminho(pincelada(r, x + w * .12, x + w * .85, y + 12, 16), mix(cor, ambar, .4), .8))
    # morros e cidade do outro lado
    s.append(caminho(f"M-20 {hor}V1130C200 1060 380 1090 560 1130S900 1200 1180 1180S1600 1230 1800 {hor}ZM2700 {hor}C2900 1220 3100 1200 3300 1160S3700 1060 3880 1090V{hor}Z", mix(noite, "#7a3426", .42)))
    # mar
    s.append(f'<rect y="{hor}" width="{W}" height="{H - hor}" fill="{mix(noite, "#7d3826", .5)}"/>')
    for i, (y, f) in enumerate(((1350, .42), (1440, .34), (1550, .26), (1690, .18), (1860, .1))):
        s.append(caminho(ondas(r, y, 9 + i * 4, 300 + i * 60), mix(noite, "#7d3826", f)))
    y = hor + 12
    i = 0
    while y < 2050:                            # caminho do sol na água
        t = (y - hor) / 760
        w = 250 * (1 - t * .35) * r.uniform(.55, 1.15)
        x = sx + r.uniform(-70, 70) * (1 + t)
        s.append(caminho(pincelada(r, x - w, x + w, y, 9 + 15 * t, 4), mix(mix(ambar, brasa, t), noite, t * .45), .92 - t * .35))
        y += 22 + 34 * t + r.uniform(0, 12)
        i += 1
    for _ in range(60):
        y = r.uniform(hor + 20, 2000)
        t = (y - hor) / 760
        x, w = r.uniform(0, W), r.uniform(40, 170) * (.6 + t)
        s.append(caminho(pincelada(r, x, x + w, y, 6 + 8 * t, 3), mix(noite, "#b05a35", .55 - t * .25), .7))
    # guindastes ao fundo
    g = mix(noite, "#6b2e22", .34)
    for x, e in ((760, 1), (1210, .78)):
        s.append(f'<g transform="translate({x} {hor}) scale({e})" fill="none" stroke="{g}" stroke-width="20" stroke-linecap="round" stroke-linejoin="round"><path d="M-90 0L-60 -430M90 0L60 -430M-80 -150H80M-70 -290H70M-84 -90L72 -250M84 -90L-72 -250M-300 -430H420M0 -430V-620M0 -610L-290 -440M0 -610L410 -440" /><path stroke-width="7" d="M330 -430V-240"/><path fill="{g}" d="M290 -240H370V-180H290ZM-60 -430H50V-370H-60Z"/></g>')
    # farol
    fx = 3330
    e1, e2 = mix(noite, "#5a261d", .3), mix(noite, "#6b2e22", .12)
    s.append(caminho(f"M{fx} 606V636L1700 700V400Z", "url(#feixe)"))
    s.append(caminho(f"M2960 1420C3040 1290 3160 1250 3330 1240S3640 1290 3860 1260V1560H2860Z", e2))
    s.append(caminho(f"M{fx - 92} 1260L{fx - 54} 690H{fx + 54}L{fx + 92} 1260Z", e1) + caminho(f"M{fx - 80} 1080L{fx - 68} 900H{fx + 68}L{fx + 80} 1080Z", mix(e1, brasa, .42)) + caminho(f"M{fx - 60} 790L{fx - 56} 720H{fx + 56}L{fx + 60} 790Z", mix(e1, brasa, .42)))
    s.append(caminho(f"M{fx - 84} 690H{fx + 84}V664H{fx - 84}ZM{fx - 56} 580H{fx + 56}L{fx} 520Z", e2) + f'<rect x="{fx - 42}" y="580" width="84" height="84" fill="{mix(ambar, "#fff0c0", .5)}"/>' + brilho(fx, 622, 1, ambar, (190, 120), 4, .16))
    # navio ancorado, em contraluz
    nav, vela = mix(noite, "#000000", .15), mix(noite, "#5a261d", .32)
    s.append(f'<g transform="translate(1180 1490) scale(1.12)"><g fill="none" stroke="{nav}" stroke-linecap="round"><path stroke-width="17" d="M190 0V-640M470 0V-760M730 0V-560M910 -60L1130 -190"/><path stroke-width="12" d="M70 -470H310M90 -300H290M320 -590H620M340 -400H600M630 -420H830"/><path stroke-width="4" d="M190 -636L10 -60M190 -636L470 -754L730 -556L1120 -190M470 -754L300 0M470 -754L640 0M730 -556L640 -20M730 -556L880 -40M190 -636L60 -20"/></g>'
             f'<g fill="{vela}"><path d="M326 -582H614C594 -520 604 -470 596 -412H346C338 -470 344 -520 326 -582Z"/><path d="M78 -462H302C286 -410 292 -360 284 -310H98C90 -360 94 -410 78 -462Z"/><path d="M640 -412H820C806 -350 812 -290 800 -220L668 -200C660 -280 660 -350 640 -412Z"/></g>'
             f'<path fill="{nav}" d="M-60 -110L70 -90V-40H820L930 -90L960 -70C930 30 860 130 760 160H150C40 150 -30 40 -60 -110Z"/><path fill="{brasa}" d="M470 -760C520 -800 560 -740 620 -776V-720C560 -690 520 -742 470 -712Z"/>'
             + "".join(f'<path fill="{ambar}" d="{bolha(k, 40, 15, k)}"/>' for k in (150, 270, 390, 510, 630, 750)) + "</g>")
    s.append(caminho(pincelada(r, 1160, 2220, 1672, 34), nav, .8) + caminho(pincelada(r, 1290, 2080, 1722, 20), nav, .5))
    for x in (1350, 1484, 1618, 1753, 1888, 2020):
        s.append(caminho(pincelada(r, x - 26, x + 26, 1740, 11, 3), ambar, .55))
    # gaivotas
    for x, y, q in ((1010, 640, 1.2), (1160, 560, .8), (2860, 560, 1), (2720, 640, .7), (640, 760, .7)):
        s.append(traco(f"M{n(x - 60 * q)} {n(y - 14 * q)}Q{n(x - 26 * q)} {n(y - 40 * q)} {x} {y}Q{n(x + 26 * q)} {n(y - 40 * q)} {n(x + 60 * q)} {n(y - 14 * q)}", noite, 9 * q))
    # cais na frente: estacas, caixas, cordas, lampião
    pr = mix(noite, "#000000", .42)
    s.append(caminho(f"M-20 1880L1120 1930V1990L-20 1960ZM2500 1960L3860 1860V1950L2500 2020Z", pr) + f'<rect y="1960" width="1080" height="220" fill="{pr}" fill-opacity=".55"/>')
    for x, y in ((90, 1770), (430, 1800), (760, 1830), (1070, 1850), (2560, 1890), (2900, 1860), (3260, 1830), (3640, 1790)):
        s.append(caminho(f"M{x - 38} {H}L{x - 32} {y}C{x - 24} {y - 24} {x + 24} {y - 24} {x + 32} {y}L{x + 38} {H}Z", pr) + caminho(f"M{x - 32} {y + 4}C{x - 24} {y - 18} {x + 24} {y - 18} {x + 32} {y + 4}L{x + 14} {y + 10}H{x - 14}Z", mix(pr, ambar, .3)))
    s.append(traco("M90 1830C200 1930 330 1930 430 1850C540 1940 660 1950 760 1880C870 1960 980 1960 1070 1900M2560 1950C2680 2010 2800 2000 2900 1920C3020 1990 3150 1980 3260 1890C3390 1960 3520 1950 3640 1850", pr, 17))
    s.append(caminho("M130 1890L120 1620H380L390 1900ZM400 1905V1700H600L606 1915ZM190 1630L200 1450H340L346 1630Z", pr) + traco("M130 1700H380M126 1800H384M410 1780H600M200 1540H340", mix(pr, ambar, .17), 9))
    s.append(traco("M3430 1870V1420C3430 1370 3390 1350 3350 1360V1400", pr, 24) + brilho(3350, 1470, 1, ambar, (240, 160, 100), 9, .1) + caminho("M3310 1420H3390L3404 1520H3296ZM3322 1420L3350 1386L3378 1420Z", pr) + caminho(bolha(3350, 1472, 29, 4), mix(ambar, "#fff0c0", .45)))
    return s


# ------------------------------------------------------------------ Cidade: duas tintas brigando pela rua
def cidade(p, sem):
    r = random.Random(sem)
    ab, a, b, es = p["abismo"], p["a"], p["b"], p["espuma"]
    s = [f'<rect width="{W}" height="{H}" fill="{mix(ab, b, .13)}"/>']
    for y, f in ((240, .17), (520, .22), (780, .27), (1000, .33)):
        cor = mix(ab, b, f)
        s.append(caminho(ondas(r, y, 34, 560), cor))
        for _ in range(4):
            x = r.uniform(-200, W - 600)
            s.append(caminho(pincelada(r, x, x + r.uniform(600, 1500), y + r.uniform(30, 160), r.uniform(16, 36)), mix(cor, a, .06), .8))
    s.append(caminho(bolha(1980, 520, 190, 4, .02), mix(b, es, .5), .5) + caminho(respingo(1930, 470, 46, 9, 3, 1.5), mix(ab, b, .4), .6))
    # skyline
    for base, f, hs in ((1330, .23, (260, 620)), (1400, .15, (200, 470))):
        x = -40
        while x < W:
            w, h = r.uniform(130, 300), r.uniform(*hs)
            cor = mix(ab, b, f)
            s.append(f'<rect x="{n(x)}" y="{n(base - h)}" width="{n(w)}" height="{n(h + 400)}" fill="{cor}"/>')
            if r.random() < .4:
                s.append(traco(f"M{n(x + w / 2)} {n(base - h)}V{n(base - h - 110)}M{n(x + w / 2 - 26)} {n(base - h - 70)}H{n(x + w / 2 + 26)}", cor, 11))
            for _ in range(9):
                s.append(f'<rect x="{n(x + r.randrange(16, max(18, int(w) - 34), 26))}" y="{n(base - h + r.randrange(26, max(28, int(h)), 40))}" width="14" height="20" fill="{r.choice((a, b, es))}" fill-opacity=".38"/>')
            x += w + r.uniform(-14, 24)
    # viaduto com trem
    vi = mix(ab, b, .1)
    s.append(f'<rect y="1180" width="{W}" height="54" fill="{vi}"/>' + "".join(f'<path d="M{x} 1230H{x + 96}L{x + 74} 1290V1660H{x + 22}V1290Z" fill="{vi}"/>' for x in range(1180, 2800, 420)))
    s.append(f'<g transform="translate(1330 1068)"><path d="M0 112V26A26 26 0 0 1 26 0H1060C1120 0 1160 50 1176 112Z" fill="{mix(ab, a, .55)}"/><path d="M0 78H1168L1176 112H0Z" fill="{mix(ab, a, .3)}"/>' + "".join(f'<rect x="{40 + i * 128}" y="24" width="94" height="38" rx="9" fill="{mix(es, a, .3)}" fill-opacity=".85"/>' for i in range(8)) + "</g>")
    # rua em perspectiva
    s.append(caminho(f"M-20 {H}V1640L1500 1450H2340L3860 1640V{H}Z", mix(ab, b, .07)))
    s.append(caminho(f"M900 {H}L1700 1460H2140L2940 {H}Z", mix(ab, "#000000", .2)))
    for i in range(7):
        y = 1480 + i * i * 15 + i * 12
        k = (y - 1450) / 700
        s.append(caminho(poli([(1912 - 10 - 40 * k, y), (1928 + 10 + 40 * k, y), (1928 + 12 + 48 * k, y + 12 + 58 * k), (1912 - 12 - 48 * k, y + 12 + 58 * k)]), es, .32))

    def glifos(x, y, tam, cor, q, em_pe=True):
        """Letreiro com escrita inventada."""
        o = ""
        for i in range(q):
            gx, gy = (x, y + i * tam * 1.3) if em_pe else (x + i * tam * 1.2, y)
            k = r.randrange(5)
            o += traco([f"M{gx} {gy}h{tam}v{tam * .5}h{-tam}v{tam * .5}h{tam}", f"M{gx} {gy + tam}V{gy}H{gx + tam}M{gx + tam * .5} {gy + tam * .4}V{gy + tam}", f"M{gx} {gy}L{gx + tam} {gy + tam}M{gx + tam} {gy}L{gx + tam * .5} {gy + tam * .5}",
                        f"M{gx} {gy + tam * .5}a{tam * .5} {tam * .5} 0 1 1 {tam} 0M{gx + tam * .5} {gy + tam * .3}V{gy + tam}", f"M{gx + tam * .1} {gy}V{gy + tam}M{gx + tam * .5} {gy + tam * .2}V{gy + tam * .8}M{gx + tam * .9} {gy}V{gy + tam}"][k], cor, tam * .16)
        return o

    # prédios da frente (faces de lado, fugindo para o centro)
    def predio(lado, x0, x1, topo0, topo1, chao0, chao1, tom, janela, linhas, cols):
        X = (lambda v: v) if lado == 0 else (lambda v: W - v)
        q = lambda u, v: (X(x0 + (x1 - x0) * u), (topo0 + (topo1 - topo0) * u) * (1 - v) + (chao0 + (chao1 - chao0) * u) * v)
        o = caminho(poli([q(0, 0), q(1, 0), q(1, 1), q(0, 1)]), tom)
        for i in range(linhas):
            for j in range(cols):
                u, v = .08 + j * .88 / cols, .07 + i * .66 / linhas
                du, dv = .6 / cols, .4 / linhas
                acesa = r.random()
                cor = mix(tom, janela, .62) if acesa < .3 else mix(tom, es, .07)
                o += caminho(poli([q(u, v), q(u + du, v), q(u + du, v + dv), q(u, v + dv)]), cor)
        o += caminho(poli([q(0, -.02), q(1.02, -.02), q(1.02, .015), q(0, .015)]), mix(tom, "#000000", .35))
        return o, q
    esc = lambda f: mix(ab, b, f)
    for lado, jan in ((1, b), (0, a)):
        for args in ((1130, 1530, 700, 860, 1585, 1470, esc(.12), jan, 7, 4), (560, 1180, 330, 560, 1700, 1575, esc(.085), jan, 8, 5), (-40, 640, -120, 150, 1860, 1690, esc(.05), jan, 8, 4)):
            o, q = predio(lado, *args)
            s.append(o)
    # letreiros, toldos, caixa d'água, fios
    for x, y, w, h, c, k in ((700, 640, 120, 560, a, 5), (1210, 860, 76, 340, b, 5), (3010, 600, 120, 560, b, 5), (2556, 850, 76, 340, a, 5)):
        s.append(f'<path d="{bolha(x + w / 2, y + h / 2, h * .62, 3)}" fill="{c}" fill-opacity=".07"/>' + f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="{mix(ab, "#000000", .2)}" stroke="{c}" stroke-width="9"/>' + glifos(x + w * .27, y + h * .07, w * .46, c, int(h * .9 / (w * .46 * 1.3))))
    for x, y, w, c in ((90, 1440, 470, a), (3290, 1440, 470, b)):
        s.append("".join(caminho(f"M{x + i * w / 6} {y}H{x + (i + 1) * w / 6}V{y + 80}A{w / 12} 34 0 0 1 {x + i * w / 6} {y + 80}Z", c if i % 2 == 0 else es, .82) for i in range(6)))
        s.append(f'<rect x="{x + 30}" y="{y - 116}" width="{w - 60}" height="96" rx="14" fill="{mix(ab, "#000000", .25)}"/>' + glifos(x + 80, y - 94, 50, c, 6, False))
    s.append(f'<g transform="translate(870 300)" fill="{esc(.04)}"><path d="M-110 -150H110V20H-110ZM-124 -150L0 -230L124 -150Z"/><path fill="none" stroke="{esc(.04)}" stroke-width="16" d="M-90 20L-110 170M90 20L110 190M-100 96H100"/></g>')
    s.append(traco("M-20 210C500 420 900 470 1400 640M-20 330C500 520 960 560 1480 760M3860 190C3300 430 2900 480 2420 660M3860 300C3300 520 2900 570 2380 770", mix(ab, "#000000", .3), 8))

    # ---- as tintas
    def escorrido(x, y, q, cor, semente, pingos=4, achata=1):
        o = caminho(respingo(x, y, q, 13, semente, 1.6, achata=achata) if achata != 1 else respingo(x, y, q, 13, semente, 1.6), cor)
        if achata == 1:
            for i in range(pingos):
                px, w, l = x + (i - pingos / 2 + .5) * q * .42, q * r.uniform(.05, .1), q * r.uniform(1.1, 2.3)
                o += caminho(f"M{n(px - w * 1.6)} {n(y + q * .4)}C{n(px - w)} {n(y + q)} {n(px - w * .7)} {n(y + l)} {n(px - w)} {n(y + l)}A{n(w)} {n(w)} 0 0 0 {n(px + w)} {n(y + l)}C{n(px + w * .7)} {n(y + l)} {n(px + w)} {n(y + q)} {n(px + w * 1.6)} {n(y + q * .4)}Z", cor)
        claro = mix(cor, "#ffffff", .45)
        return o + traco(f"M{n(x - q * .56)} {n(y - q * .14 * achata)}C{n(x - q * .5)} {n(y - q * .46 * achata)} {n(x - q * .26)} {n(y - q * .6 * achata)} {n(x - q * .04)} {n(y - q * .62 * achata)}", claro, q * .06, .8)
    A, B = mix(a, ab, .2), mix(b, ab, .16)
    chaoA, chaoB = mix(a, ab, .52), mix(b, ab, .46)
    for x, y, q, c, k, g in ((330, 700, 230, A, 4, 4), (940, 900, 150, A, 9, 4), (1330, 1180, 84, A, 6, 3), (140, 1240, 130, B, 5, 3), (3480, 640, 250, B, 7, 4), (2880, 960, 140, B, 11, 4), (2500, 1210, 80, B, 3, 3), (3700, 1200, 120, A, 12, 3)):
        s.append(escorrido(x, y, q, c, k, g))
    # poças no chão, com a linha de choque no meio
    s.append(caminho("M-20 1800C300 1700 700 1660 1050 1640C1300 1600 1500 1540 1700 1530C1810 1530 1850 1570 1810 1620C1780 1670 1880 1700 1860 1760C1830 1830 1700 1830 1730 1900C1770 1970 1900 1960 1880 2050C1870 2110 1790 2130 1780 2200H-20Z", chaoA))
    s.append(caminho("M3860 1780C3500 1690 3140 1650 2800 1630C2560 1600 2340 1530 2160 1530C2020 1530 1960 1570 1990 1630C2010 1680 1920 1710 1930 1770C1950 1840 2090 1840 2060 1910C2020 1970 1950 1980 1970 2060C1990 2110 2060 2130 2070 2200H3860Z", chaoB))
    for x, y, w, c in ((300, 1880, 620, chaoA), (900, 1760, 460, chaoA), (1100, 2010, 420, chaoA), (2560, 1740, 420, chaoB), (2900, 1900, 640, chaoB), (2500, 2050, 360, chaoB)):
        s.append(caminho(pincelada(r, x, x + w, y, 24, 5), mix(c, a if c == chaoA else b, .5), .6) + caminho(pincelada(r, x + 90, x + w * .8, y + 56, 13, 4), mix(c, ab, .22), .6))
    # o choque: duas ondas de tinta que se encontram
    s.append(caminho("M1180 1720C1260 1500 1380 1330 1560 1270C1720 1220 1840 1290 1850 1390C1856 1450 1810 1480 1770 1460C1800 1400 1740 1360 1680 1400C1620 1440 1640 1530 1700 1580C1770 1640 1790 1700 1760 1780C1600 1830 1330 1800 1180 1720Z", A))
    s.append(caminho("M2700 1700C2620 1470 2500 1290 2310 1230C2140 1180 2010 1250 2000 1360C1996 1420 2044 1452 2084 1430C2050 1370 2112 1326 2176 1366C2240 1410 2216 1510 2150 1566C2080 1626 2060 1690 2090 1770C2260 1830 2550 1790 2700 1700Z", B))
    s.append(traco("M1300 1590C1370 1440 1450 1370 1570 1330", mix(a, "#ffffff", .5), 24, .85) + traco("M2580 1560C2510 1400 2430 1330 2310 1290", mix(b, "#ffffff", .5), 24, .85))
    s.append(caminho(respingo(1925, 1270, 104, 15, 8, 2.1), es) + caminho(respingo(1890, 1290, 74, 11, 21, 1.8), A) + caminho(respingo(1968, 1260, 68, 11, 5, 1.8), B))
    for i in range(70):
        t, k = r.uniform(-3.05, -.1), r.uniform(150, 780)
        x, y, q = 1925 + math.cos(t) * k * 1.15, 1290 + math.sin(t) * k * .82, r.uniform(7, 34) * (1.15 - k / 1000)
        c = A if x < 1925 + r.uniform(-140, 140) else B
        g = math.degrees(t)
        s.append(f'<g transform="translate({n(x)} {n(y)}) rotate({n(g)})"><path d="M{n(-q * 2.5)} 0C{n(-q)} {n(-q * .3)} {n(-q * .5)} {n(-q)} {n(q * .2)} {n(-q)}A{n(q)} {n(q)} 0 1 1 {n(q * .2)} {n(q)}C{n(-q * .5)} {n(q)} {n(-q)} {n(q * .3)} {n(-q * 2.5)} 0Z" fill="{c}"/></g>')
    # moldura escura: parapeito com cones e latas
    fr = mix(ab, "#000000", .35)
    s.append(caminho(f"M-20 {H + 10}V2060C300 2040 600 2070 900 2090S2900 2090 3200 2064S3700 2040 3860 2056V{H + 10}Z", fr))
    for x, c in ((420, b), (3330, a)):
        s.append(caminho(f"M{x - 110} 2080H{x + 110}V2050H{x + 62}L{x + 18} 1830H{x - 18}L{x - 62} 2050H{x - 110}Z", mix(c, ab, .3)) + caminho(f"M{x - 38} 1930H{x + 38}L{x + 49} 1985H{x - 49}Z", es, .85))
    for x, c in ((700, a), (3060, b)):
        s.append(f'<rect x="{x - 62}" y="1920" width="124" height="160" rx="10" fill="{mix(ab, es, .3)}"/><rect x="{x - 62}" y="1960" width="124" height="72" fill="{c}"/><ellipse cx="{x}" cy="1922" rx="62" ry="18" fill="{c}"/>' + caminho(f"M{x - 40} 1922V1990A13 13 0 0 0 {x - 14} 1990V1922Z", c))
    return s


def duelo(p, sem):
    """Disputa de território vista de cima: duas tintas, chão riscado, setas e adesivos."""
    r = random.Random(sem)
    ab, fu, a, b, es, av = p["abismo"], p["fundo"], p["a"], p["b"], p["espuma"], p["aviso"]
    A, B = mix(a, ab, .17), mix(b, ab, .17)
    s = [f'<defs><pattern id="risco" width="120" height="120" patternUnits="userSpaceOnUse" patternTransform="rotate(-32)"><rect width="60" height="120" fill="{es}"/></pattern></defs>',
         f'<rect width="{W}" height="{H}" fill="{fu}"/>']
    # chão: placas de concreto, faixas largas e pontos de retícula
    giro = '<g transform="rotate(-32 1920 1080)">'
    s.append(giro + "".join(f'<rect x="{x}" y="-1400" width="190" height="5000" fill="{ab}" fill-opacity=".34"/>' for x in range(-900, 4900, 640))
             + "".join(f'<rect x="-1200" y="{y}" width="6400" height="7" fill="{ab}" fill-opacity=".7"/>' for y in range(-900, 3200, 560)) + "</g>")
    for i in range(26):
        for j in range(17):
            q = 25 - 1.25 * (i + j * .9)
            if q > 2:
                s.append(f'<circle cx="{60 + i * 66 + (j % 2) * 33}" cy="{50 + j * 58}" r="{n(q)}" fill="{mix(fu, a, .3)}"/><circle cx="{W - 60 - i * 66 - (j % 2) * 33}" cy="{H - 50 - j * 58}" r="{n(q)}" fill="{mix(fu, b, .3)}"/>')
    # setas pintadas no chão, no rumo da disputa
    for k in range(4):
        s.append(f'<g transform="translate({1420 + k * 270} {760 + k * 168}) rotate(32)">' + caminho("M-70 -170H34L150 0L34 170H-70L46 0Z", es, .1 + .035 * k) + "</g>")

    def massa(cor, pts, semente, luz):
        rr = random.Random(semente)
        clara, escura = mix(cor, "#ffffff", .3), mix(cor, ab, .2)
        borda = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            k = max(2, int(math.hypot(x1 - x0, y1 - y0) / 190))
            for i in range(k):
                t, fora = i / k, rr.uniform(70, 210) * (1 if len(borda) % 2 else -.45)
                nx, ny = (y1 - y0), -(x1 - x0)
                m = math.hypot(nx, ny)
                borda.append((x0 + (x1 - x0) * t + nx / m * fora * luz, y0 + (y1 - y0) * t + ny / m * fora * luz))
        canto = [(-500, H + 500), (-500, pts[0][1])] if luz > 0 else [(W + 500, -500), (W + 500, pts[0][1])]
        forma = suave(canto + borda, .9)
        ident = f"m{semente}"
        o = f'<clipPath id="{ident}"><path d="{forma}"/></clipPath>' + f'<g transform="translate(16 20)">{caminho(forma, "#000000", .3)}</g>' + caminho(forma, cor)
        dentro = "".join(caminho(respingo(rr.uniform(0, W), rr.uniform(0, H), rr.uniform(110, 300), rr.randint(9, 13), semente * 7 + i, 1.6), escura, .55) for i in range(16))
        o += f'<g clip-path="url(#{ident})"><rect width="{W}" height="{H}" fill="url(#risco)" fill-opacity=".06"/>{dentro}</g>'
        for i, (x, y) in enumerate(borda[1:-1]):
            if i % 3 == 1:
                o += caminho(respingo(x, y, rr.uniform(80, 150), rr.randint(9, 12), semente * 31 + i, 1.8), cor)
            if i % 2:       # brilho molhado perto da beirada
                g = math.degrees(math.atan2(pts[-1][1] - pts[0][1], pts[-1][0] - pts[0][0]))
                o += f'<g transform="translate({n(x - 95 * luz)} {n(y + 95 * luz)}) rotate({n(g)})">' + traco("M-46 0C-18 -16 18 -16 46 0", clara, 19, .8) + f'<circle cx="88" cy="12" r="10" fill="{clara}" fill-opacity=".8"/></g>'
        return o

    s.append(massa(B, [(W + 200, 1500), (3180, 1240), (2660, 700), (2050, 480), (1720, -300)], 5 + sem, -1))
    s.append(massa(A, [(-300, 720), (560, 900), (1140, 1420), (1700, 1660), (2120, H + 300)], 9 + sem, 1))
    # salpicos atravessando o meio
    for i in range(64):
        t = r.uniform(0, 1)
        x, y = 900 + t * 2100 + r.uniform(-420, 420), 1750 - t * 1300 + r.uniform(-420, 420)
        c = A if y > 1300 - (x - 1920) * -.62 - 220 + r.uniform(-160, 160) else B
        s.append(caminho(bolha(x, y, r.choice((8, 12, 18, 26, 40)) * r.uniform(.8, 1.2), i, .12), c))
    for x, y, q, c, k in ((1560, 1130, 118, A, 3), (2360, 1010, 124, B, 8), (1980, 1380, 74, A, 14), (2030, 760, 70, B, 19)):
        s.append(caminho(respingo(x + 10, y + 13, q, 12, k, 1.9), "#000000", .3) + caminho(respingo(x, y, q, 12, k, 1.9), c) + traco(f"M{x - q * .5} {y - q * .1}C{x - q * .45} {y - q * .4} {x - q * .2} {y - q * .55} {x} {y - q * .55}", mix(c, "#ffffff", .4), q * .13, .85))

    def adesivo(x, y, g, q, forma, tinta, desenho):
        base = f'<path d="{forma}" fill="{es}" stroke="{es}" stroke-width="22" stroke-linejoin="round"/>'
        return (f'<g transform="translate({x + 9} {y + 12}) rotate({g}) scale({q})"><path d="{forma}" stroke="#000" stroke-width="22" stroke-linejoin="round" opacity=".35"/></g>'
                f'<g transform="translate({x} {y}) rotate({g}) scale({q})">{base}<path d="{forma}" fill="{tinta}"/>{desenho}</g>')
    estrela = poli([(math.sin(i * math.pi / 8) * (130 if i % 2 else 98), -math.cos(i * math.pi / 8) * (130 if i % 2 else 98)) for i in range(16)])
    s.append(adesivo(470, 1660, -14, 1.5, estrela, ab, traco("M0 -52V56M-46 10C-46 46 -20 58 0 58S46 46 46 10M-24 -22H24", b, 17) + f'<circle cy="-62" r="15" fill="none" stroke="{b}" stroke-width="13"/>'))
    s.append(adesivo(820, 1940, 9, 1.35, "M-150 -52L154 -64L146 58L-158 50Z", b, traco("M-110 8C-84 -34 -62 -34 -38 0S8 34 34 0S82 -34 108 -2", ab, 21)))
    s.append(adesivo(3330, 420, 12, 1.5, bolha(0, 0, 116, 4, .05), ab, caminho("M20 -78L-46 14H-6L-22 80L48 -16H8Z", a)))
    s.append(adesivo(2960, 190, -8, 1.3, "M-128 -60L136 -52L124 62L-140 54Z", a, "".join(caminho(f"M{x} 34L{x + 34} -32H{x + 66}L{x + 32} 34Z", ab) for x in (-112, -46, 20))))
    s.append(adesivo(230, 1960, 20, 1.15, "M0 -112L104 74H-104Z", av, traco("M0 -44V14", ab, 22) + f'<circle cy="46" r="13" fill="{ab}"/>'))
    s.append(adesivo(3610, 760, -16, 1.2, "M-118 0C-70 -78 40 -84 96 -8L142 -48V54L96 12C40 84 -70 78 -118 0Z", es, traco("M-70 -4H86M-30 -34V30M8 -38V34M46 -30V26", ab, 13) + f'<circle cx="-84" cy="-4" r="10" fill="{ab}"/>'))
    return s


CENAS = {"Recife": recife, "Abissal": abissal, "Porto": porto, "Cidade": cidade}


def main():
    raiz = Path(__file__).resolve().parent.parent / "fundos"
    pedido = [x.lower() for x in sys.argv[1:]]
    for i, (chave, (nome, _)) in enumerate(PALETAS.items()):
        for ident, titulo, cena in ((f"OceanEdition{chave}", nome, CENAS[chave]), (f"OceanEdition{chave}Duelo", f"{nome}: duelo de tinta", duelo)):
            if pedido and ident[12:].lower() not in pedido and not (cena is duelo and "duelo" in pedido):
                continue
            pasta = raiz / ident
            (pasta / "contents/images").mkdir(parents=True, exist_ok=True)
            (pasta / "metadata.json").write_text(json.dumps({"KPlugin": {"Id": ident, "Name": f"Ocean Edition - {titulo}", "License": "CC-BY-4.0",
                                                                        "Authors": [{"Name": "Ocean Edition"}]}}, indent=2, ensure_ascii=False))
            p = paleta(chave)
            svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><defs><linearGradient id="feixe" x1="1" x2="0"><stop stop-color="{p["aviso"]}" stop-opacity=".34"/><stop offset="1" stop-color="{p["aviso"]}" stop-opacity="0"/></linearGradient></defs>' + "\n".join(cena(p, 21 + i)) + "</svg>"
            subprocess.run(["rsvg-convert", "-o", str(pasta / f"contents/images/{W}x{H}.png")], input=svg.encode(), check=True)
            print("Papel de parede:", titulo)


if __name__ == "__main__":
    main()
