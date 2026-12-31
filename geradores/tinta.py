"""Formas de tinta usadas por todos os geradores. Tudo aqui é desenho original."""
import math
import random


def n(v):
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def gotas(x0, x1, y, lista):
    """Borda de baixo da tinta, da esquerda para a direita, sempre na altura y nas pontas.

    lista: (centro, meia largura, comprimento). Devolve comandos de path a partir de (x0, y).
    """
    d = []
    for c, h, l in sorted(lista):
        r = min(h * .78, l * .62)            # raio da ponta
        p = r * .74                          # pescoço, mais fino que a ponta
        g = h * 1.5                          # onde a curva sai da linha reta
        d.append(f"L{n(c - g)} {n(y)}"
                 f"C{n(c - h * .85)} {n(y)} {n(c - p)} {n(y + l * .12)} {n(c - p)} {n(y + (l - r) * .5)}"
                 f"C{n(c - p)} {n(y + (l - r) * .75)} {n(c - r)} {n(y + (l - r) * .8)} {n(c - r)} {n(y + l - r)}"
                 f"A{n(r)} {n(r)} 0 0 0 {n(c + r)} {n(y + l - r)}"
                 f"C{n(c + r)} {n(y + (l - r) * .8)} {n(c + p)} {n(y + (l - r) * .75)} {n(c + p)} {n(y + (l - r) * .5)}"
                 f"C{n(c + p)} {n(y + l * .12)} {n(c + h * .85)} {n(y)} {n(c + g)} {n(y)}")
    d.append(f"L{n(x1)} {n(y)}")
    return "".join(d)


def suave(pontos, tensao=1.0):
    """Curva fechada que passa por todos os pontos (Catmull-Rom)."""
    m = len(pontos)
    d = [f"M{n(pontos[0][0])} {n(pontos[0][1])}"]
    for i in range(m):
        a, b, c, e = (pontos[(i + k) % m] for k in (-1, 0, 1, 2))
        k = tensao / 6
        d.append(f"C{n(b[0] + (c[0] - a[0]) * k)} {n(b[1] + (c[1] - a[1]) * k)} "
                 f"{n(c[0] - (e[0] - b[0]) * k)} {n(c[1] - (e[1] - b[1]) * k)} {n(c[0])} {n(c[1])}")
    return "".join(d) + "Z"


def respingo(cx, cy, raio, bracos=9, semente=1, alcance=1.75, achata=1.0, soltas=True):
    """Mancha de tinta: corpo torto, braços que afinam e acabam em bolinha, e gotas soltas."""
    rnd = random.Random(semente)
    giro = rnd.random() * 6.28
    d = bolha(cx, cy, raio, semente + 7, .06) if achata == 1 else suave(
        [(cx + math.cos(i * math.pi / 4) * raio, cy + math.sin(i * math.pi / 4) * raio * achata) for i in range(8)])
    for i in range(bracos):
        t = giro + (i + rnd.uniform(-.24, .24)) * 2 * math.pi / bracos
        l = raio * rnd.choice((1.16, 1.25, 1.4, alcance * .92, alcance))
        ponta = raio * rnd.uniform(.1, .17) * (1 if l > raio * 1.3 else 1.25)
        fino = ponta * rnd.uniform(.5, .72)
        base = ponta * rnd.uniform(2.1, 2.7)

        def pt(u, v):
            return (f"{n(cx + math.cos(t) * u - math.sin(t) * v)} "
                    f"{n(cy + (math.sin(t) * u + math.cos(t) * v) * achata)}")
        r0, m = raio * .9, (raio + l) / 2
        pe = l - ponta - math.sqrt(max(ponta ** 2 - fino ** 2, 0))
        d += (f"M{pt(r0, -base)}C{pt(raio * 1.03, -base * .55)} {pt(m, -fino * 1.2)} {pt(pe, -fino)}"
              f"A{n(ponta)} {n(ponta * achata)} 0 1 1 {pt(pe, fino)}"
              f"C{pt(m, fino * 1.2)} {pt(raio * 1.03, base * .55)} {pt(r0, base)}Z")
        if soltas and rnd.random() < .6:
            r = raio * rnd.uniform(.045, .1)
            u, v = l + raio * rnd.uniform(.16, .4), raio * rnd.uniform(-.1, .1)
            x, y = (float(k) for k in pt(u, v).split())
            d += f"M{n(x - r)} {n(y)}a{n(r)} {n(r)} 0 1 1 {n(2 * r)} 0a{n(r)} {n(r)} 0 1 1 {n(-2 * r)} 0Z"
    return d


def bolha(cx, cy, r, semente=1, torto=.07):
    """Círculo torto, como as bolhas dos botões."""
    rnd = random.Random(semente)
    g = rnd.random() * 6.28
    return suave([(cx + math.cos(g + i * math.pi / 3) * r * rnd.uniform(1 - torto, 1 + torto * .6),
                   cy + math.sin(g + i * math.pi / 3) * r * rnd.uniform(1 - torto, 1 + torto * .6))
                  for i in range(6)])


def torto(x, y, w, h, r):
    """Retângulo com quatro cantos diferentes. r: se, sd, id, ie (raio ou par rx, ry)."""
    a, b, c, d = [(k, k) if isinstance(k, (int, float)) else k for k in r]
    return (f"M{n(x)} {n(y + a[1])}A{n(a[0])} {n(a[1])} 0 0 1 {n(x + a[0])} {n(y)}H{n(x + w - b[0])}"
            f"A{n(b[0])} {n(b[1])} 0 0 1 {n(x + w)} {n(y + b[1])}V{n(y + h - c[1])}"
            f"A{n(c[0])} {n(c[1])} 0 0 1 {n(x + w - c[0])} {n(y + h)}H{n(x + d[0])}"
            f"A{n(d[0])} {n(d[1])} 0 0 1 {n(x)} {n(y + h - d[1])}Z")
