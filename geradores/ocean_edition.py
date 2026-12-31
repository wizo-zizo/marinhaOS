#!/usr/bin/env python3
"""Paletas (definidas só aqui), esquemas de cores e Temas Globais."""
import json
import os
from pathlib import Path

HOME = Path.home()
DATA = Path(os.environ.get("XDG_DATA_HOME") or HOME / ".local/share")
CONFIG = Path(os.environ.get("XDG_CONFIG_HOME") or HOME / ".config")
MARE = CONFIG / "ocean-edition/mare.json"

# abismo, fundo, recife, espuma, névoa, tinta A, tinta B, sucesso, aviso, erro
PALETAS = {
    "Recife": ("Recife neon",
        "0b1118 131c26 2c3d4d dde8ee 8ea3b1 3ec6d6 f07f70 63c9a2 e2bf70 e5677f"),
    "Abissal": ("Abissal",
        "0c0b12 161522 34304c e5e1ef 9c96b0 a48be0 a3cf6a 6fcaa3 dfc474 e2708e"),
    "Porto": ("Porto pirata",
        "0b1213 131e1f 2e4344 ece5d6 9caba5 dcab4c e2765a 74c29a e39a5c e47780"),
    "Cidade": ("Maré urbana",
        "0e0e12 19191f 3a3a46 ecebe4 a4a3af d2da52 9484f0 74cc98 e6a850 ea6d7a"),
}
NOMES = "abismo fundo recife espuma nevoa a b ok aviso erro".split()

# Palavras que identificam a variante do pacote "Splatoon 3" para cada paleta, em ordem de preferência
CURSOR = {"Recife": ("cyan", "ciano", "yellow", "amarelo"),
          "Abissal": ("yellow", "amarelo", "cyan", "ciano"),
          "Porto": ("cyan", "ciano", "blue", "azul"),
          "Cidade": ("yellow", "amarelo", "blue", "azul")}


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(c1, c2, f=.5):
    return "#" + "".join(f"{round(x + (y - x) * f):02x}" for x, y in zip(rgb(c1), rgb(c2)))


def paleta(chave):
    p = dict(zip(NOMES, ("#" + c for c in PALETAS[chave][1].split())))
    try:        # tintas ajustadas ao papel de parede (ver ocean_mare.py); os neutros nunca mudam
        p.update({k: v for k, v in json.loads(MARE.read_text())[chave].items() if k in ("a", "b")})
    except (OSError, ValueError, KeyError):
        pass
    p["meio"] = mix(p["fundo"], p["recife"])
    p["molhado"] = mix(p["fundo"], p["a"], .27)      # seleção: tinta diluída, para texto claro
    return p


def grupo(nome, chaves):
    linhas = [f"[{nome}]"]
    for k, v in chaves.items():
        if isinstance(v, tuple):
            v = ",".join(map(str, v))
        linhas.append(f"{k}={v}")
    return "\n".join(linhas) + "\n"


def esquema(ident, nome, p):
    c = {k: rgb(v) for k, v in p.items()}

    def area(bg, alt):
        return {
            "BackgroundNormal": bg, "BackgroundAlternate": alt,
            "DecorationFocus": c["a"], "DecorationHover": c["a"],
            "ForegroundNormal": c["espuma"], "ForegroundInactive": c["nevoa"],
            "ForegroundActive": c["b"], "ForegroundLink": c["a"],
            "ForegroundVisited": c["nevoa"], "ForegroundPositive": c["ok"],
            "ForegroundNeutral": c["aviso"], "ForegroundNegative": c["erro"]}

    selecao = {k: c["abismo"] for k in area(c["a"], c["a"])}
    selecao.update(BackgroundNormal=c["a"], BackgroundAlternate=c["a"],
                   DecorationFocus=c["b"], DecorationHover=c["b"], ForegroundInactive=c["fundo"])
    ab, fu = c["abismo"], c["fundo"]
    return "\n".join([
        grupo("ColorEffects:Disabled", {
            "Color": ab, "ColorAmount": 0, "ColorEffect": 0, "ContrastAmount": 0.65,
            "ContrastEffect": 1, "IntensityAmount": 0.1, "IntensityEffect": 2}),
        grupo("ColorEffects:Inactive", {
            "ChangeSelectionColor": "true", "Color": ab, "ColorAmount": 0.025, "ColorEffect": 2,
            "ContrastAmount": 0.1, "ContrastEffect": 2, "Enable": "false",
            "IntensityAmount": 0, "IntensityEffect": 0}),
        grupo("Colors:Window", area(fu, ab)),
        grupo("Colors:View", area(ab, fu)),
        grupo("Colors:Button", area(c["meio"], fu)),
        # igual à janela: as gotas da moldura caem sobre a mesma cor, sem degrau
        grupo("Colors:Header", area(fu, ab)),
        grupo("Colors:Header][Inactive", area(fu, ab)),
        grupo("Colors:Complementary", area(ab, fu)),
        grupo("Colors:Tooltip", area(ab, fu)),
        grupo("Colors:Selection", selecao),
        grupo("General", {"ColorScheme": ident, "Name": f"Ocean Edition - {nome}"}),
        grupo("KDE", {"contrast": 4}),
        grupo("WM", {
            "activeBackground": c["a"], "activeForeground": ab, "activeBlend": c["a"],
            "inactiveBackground": c["recife"], "inactiveForeground": c["nevoa"],
            "inactiveBlend": c["recife"]}),
    ])


def cursores():
    """Temas de cursor de Splatoon instalados: {pasta: texto para busca}."""
    achados = {}
    for base in (DATA / "icons", HOME / ".icons", Path("/usr/share/icons")):
        if not base.is_dir():
            continue
        for pasta in sorted(base.iterdir()):
            if not (pasta / "cursors").is_dir():
                continue
            indice = pasta / "index.theme"
            texto = pasta.name + (indice.read_text(errors="ignore") if indice.is_file() else "")
            if "splat" in texto.lower():
                achados.setdefault(pasta.name, texto.lower())
    return achados


def cursor_de(chave):
    achados = cursores()
    for palavra in CURSOR[chave]:
        for pasta, texto in achados.items():
            if palavra in texto:
                return pasta
    return next(iter(achados), "")


def biblioteca_aurorae():
    """O Plasma 6.6+ traz o motor novo com nome próprio; usa o mais novo que existir."""
    for raiz in ("/usr/lib/qt6/plugins", "/usr/lib64/qt6/plugins", "/usr/lib/x86_64-linux-gnu/qt6/plugins"):
        if list(Path(raiz).glob("org.kde.kdecoration*/org.kde.kwin.aurorae.v2.so")):
            return "org.kde.kwin.aurorae.v2"
    return "org.kde.kwin.aurorae"


def gerar():
    pasta = DATA / "color-schemes"
    pasta.mkdir(parents=True, exist_ok=True)
    for chave, (nome, _) in PALETAS.items():
        ident, pacote = f"OceanEdition{chave}", f"org.oceanedition.{chave.lower()}"
        (pasta / f"{ident}.colors").write_text(esquema(ident, nome, paleta(chave)))
        raiz = DATA / "plasma/look-and-feel" / pacote
        (raiz / "contents").mkdir(parents=True, exist_ok=True)
        (raiz / "metadata.json").write_text(json.dumps({
            "KPackageStructure": "Plasma/LookAndFeel",
            "KPlugin": {"Id": pacote, "Name": f"Ocean Edition - {nome}", "Version": "0.2",
                        "Description": "Tema marítimo com tinta", "License": "MIT"},
            "X-Plasma-APIVersion": "2"}, indent=2, ensure_ascii=False))
        partes = [
            grupo("kdeglobals][General", {"ColorScheme": ident}),
            grupo("kdeglobals][KDE", {"widgetStyle": "union"}),
            grupo("kdeglobals][Icons", {"Theme": ident}),
            grupo("plasmarc][Theme", {"name": "OceanEdition"}),
            grupo("kwinrc][org.kde.kdecoration2", {
                "library": biblioteca_aurorae(), "theme": f"__aurorae__svg__{ident}"}),
        ]
        if cursor_de(chave):
            partes.append(grupo("kcminputrc][Mouse", {"cursorTheme": cursor_de(chave)}))
        (raiz / "contents/defaults").write_text("\n".join(partes))
    print("Cores e Temas Globais prontos. Cursores de Splatoon:", ", ".join(cursores()) or "nenhum ainda")


if __name__ == "__main__":
    gerar()
