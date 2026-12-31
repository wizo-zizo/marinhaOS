#!/usr/bin/env python3
"""Maré: aproxima de leve as duas tintas da cor do papel de parede, usando o Matugen.

Só o matiz muda, e pouco. Claridade, saturação e todos os neutros ficam como no tema,
para o contraste do texto não depender da foto.  Uso: ocean_mare.py FOTO | --desligar  [PALETA]
Cada paleta guarda o próprio ajuste; sem PALETA, vale para todas.
"""
import colorsys
import json
import subprocess
import sys
from ocean_edition import MARE, NOMES, PALETAS, rgb

LIMITE = {"a": 15, "b": 8}     # graus que cada tinta pode andar


def cor_da_foto(foto):
    saida = subprocess.run(["matugen", "image", foto, "--mode", "dark", "--json", "hex", "--dry-run", "--quiet", "--source-color-index", "0"],
                           capture_output=True, text=True)
    try:
        d = json.loads(saida.stdout[saida.stdout.index("{"):])["colors"]["source_color"]
    except (ValueError, KeyError):
        sys.exit("O Matugen não conseguiu ler a imagem: " + (saida.stderr.strip() or foto))
    d = d.get("default", d.get("dark", d)) if isinstance(d, dict) else d
    return d["color"] if isinstance(d, dict) else d


def puxar(cor, alvo, limite):
    h, l, s = colorsys.rgb_to_hls(*(v / 255 for v in rgb(cor)))
    ha, _, sa = colorsys.rgb_to_hls(*(v / 255 for v in rgb(alvo)))
    dif = ((ha - h) * 360 + 180) % 360 - 180
    if sa < .08:            # foto cinza: não há matiz para seguir
        dif = 0
    h = (h + max(-limite, min(limite, dif * .5)) / 360) % 1
    return "#" + "".join(f"{round(v * 255):02x}" for v in colorsys.hls_to_rgb(h, l, s))


def main():
    if len(sys.argv) not in (2, 3):
        sys.exit("Uso: ocean_mare.py FOTO | --desligar  [recife|abissal|porto|cidade]")
    chaves = [sys.argv[2].capitalize()] if len(sys.argv) == 3 else list(PALETAS)
    try:
        ajuste = json.loads(MARE.read_text())
    except (OSError, ValueError):
        ajuste = {}
    if sys.argv[1] == "--desligar":
        for chave in chaves:
            ajuste.pop(chave, None)
    else:
        alvo = cor_da_foto(sys.argv[1])
        for chave in chaves:
            p = dict(zip(NOMES, PALETAS[chave][1].split()))
            ajuste[chave] = {k: puxar(p[k], alvo, LIMITE[k]) for k in LIMITE}
        print("Cor da foto:", alvo)
    MARE.unlink(missing_ok=True)
    if ajuste:
        MARE.parent.mkdir(parents=True, exist_ok=True)
        MARE.write_text(json.dumps(ajuste, indent=2))


if __name__ == "__main__":
    main()
