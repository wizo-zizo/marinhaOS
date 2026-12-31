#!/usr/bin/env python3
"""Ícones: um objeto do mar por função, em cor abismo sobre uma mancha de tinta. O resto vem do Breeze."""
import math
import os
import random
from pathlib import Path
from ocean_edition import DATA, PALETAS, grupo, mix, paleta
from tinta import gotas, n, respingo, suave, torto


def roda(cx, cy, r, k, i0=0):
    return [(cx + math.cos(i0 + i * 2 * math.pi / k) * r, cy + math.sin(i0 + i * 2 * math.pi / k) * r) for i in range(k)]


def L(d):       # traço grosso na cor abismo
    return f'<path class="t" d="{d}"/>'


def F(d):       # preenchido na cor abismo
    return f'<path class="f" d="{d}"/>'


def C(d):       # detalhe claro, traço
    return f'<path class="c" d="{d}"/>'


def K(d):       # detalhe claro, preenchido
    return f'<path class="k" d="{d}"/>'


def circ(x, y, r):
    return f"M{n(x - r)} {n(y)}a{r} {r} 0 1 1 {2 * r} 0a{r} {r} 0 1 1 {-2 * r} 0Z"


# Cada símbolo cabe em 48x48, com folga de uns 9 px
BAU = (F("M11 23V20C11 14.5 14 12.5 18 12.5H31C35 12.5 37.5 15 37.5 20V23Z") + F(torto(11, 25, 26.5, 11, (1, 1, 4, 3)))
       + K(torto(21, 21, 6.5, 8, (2, 1.5, 3, 2.4))) + F(circ(24.2, 24.6, 1.4)) + C("M16 15.5V20M32.5 15.5V20"))
TIMAO = (L("M24 9.5V38.5M9.5 24H38.5M13.8 13.8L34.2 34.2M34.2 13.8L13.8 34.2") + f'<path class="t g" d="{circ(24, 24, 8.7)}"/>'
         + K(circ(24, 24, 3.4)))
BUSSOLA = f'<path class="t g" d="{circ(24, 24, 12.6)}"/>' + F("M31.5 16.5L27.2 27.2L20.8 20.8Z") + K("M16.5 31.5L20.8 20.8L27.2 27.2Z")
SONAR = (L("M24 24L33.5 14.5") + L("M12 24A12 12 0 0 1 24 12M36 24A12 12 0 0 1 24 36A12 12 0 0 1 14 30.6") + L("M18.5 24A5.5 5.5 0 0 1 24 18.5")
         + K(circ(31.5, 28.5, 2.5)) + F(circ(24, 24, 2.4)))
ANCORA = L("M24 17V37M17 21.5H31M11.5 28C12 34.5 17.5 37 24 37S36 34.5 36.5 28M11.5 28L9.8 31.5M11.5 28L15 30M36.5 28L38.2 31.5M36.5 28L33 30") + f'<path class="t" d="{circ(24, 13, 3.6)}"/>'
PEIXE = (F("M9.5 24C13 15.5 23 13 30 20.5C32.5 18.5 35.5 16 39 15.5C37 20 37 28 39 32.5C35.5 32 32.5 29.5 30 27.5C23 35 13 32.5 9.5 24Z")
         + K(circ(17, 22, 2.6)) + C("M23.5 19.5C25.5 22 25.5 26 23.5 28.5"))
ESPINHA = (L("M16 24H34M20 24V17.5M20 24V30.5M25 24V18.5M25 24V29.5M30 24V20M30 24V28M34 24L39 18.5M34 24L39 29.5")
           + F("M17.5 16C11 16.5 8.5 20.5 8.5 24S11 31.5 17.5 32Z") + K(circ(13.4, 22, 2)))
BOIA = (f'<path class="f" fill-rule="evenodd" d="{circ(24, 24, 14)}{circ(24, 24, 5.6)}"/>'
        + "".join(f'<path class="k" transform="rotate({a} 24 24)" d="M21 10.4A14 14 0 0 1 27 10.4L25.4 18.6A5.6 5.6 0 0 0 22.6 18.6Z"/>' for a in (45, 135, 225, 315)))
ONDA = L("M9.5 19C13 12.5 17 12.5 20 19S27.5 25.5 31 19S36.5 14.5 39 17") + L("M9.5 30C13 23.5 17 23.5 20 30S27.5 36.5 31 30S36.5 25.5 39 28")
LUNETA = (f'<g transform="rotate(-28 24 24)">' + F(torto(8.5, 20.4, 9, 7.2, (2, 1, 1, 2))) + F(torto(18.6, 18.6, 9, 10.8, (1, 1, 1, 1)))
          + F(torto(28.8, 16, 9.6, 16, (1, 4, 4, 1))) + C("M33.5 19.5V28.5") + "</g>" + L("M23 30L19 38.5M26 30L30 38.5"))
VELEIRO = F("M22.5 10V28H10.5C13 22 18 15 22.5 10Z") + K("M26 13C31 17 34.5 22 35.5 28H26Z") + F("M9.5 31.5H38.5C37 35.5 34 38 30 38H18C14 38 11 35.5 9.5 31.5Z")
GARRAFA = (f'<g transform="rotate(38 24 24)">' + F("M20.5 9H27.5V15.5C31.5 17.5 33 20.5 33 24V35.5A3.5 3.5 0 0 1 29.5 39H18.5A3.5 3.5 0 0 1 15 35.5V24C15 20.5 16.5 17.5 20.5 15.5Z")
           + K(torto(19, 22.5, 10, 12, (2, 3, 2, 3))) + L("M22 26.5H26M22 30.5H25.5") + "</g>")
FOLHA = (F("M14 12.5A3.5 3.5 0 0 1 17.5 9H29L35.5 15.5V36A3 3 0 0 1 32.5 39H17A3 3 0 0 1 14 36Z") + K("M29 9L35.5 15.5H31A2 2 0 0 1 29 13.5Z")
         + C("M18.5 21C20.5 18.5 22.5 18.5 24.5 21S28.5 23.5 31 21M18.5 27.5C20.5 25 22.5 25 24.5 27.5S28.5 30 31 27.5M18.5 34H25"))
PERISCOPIO = (F("M18 38V22C18 15 22 11 29 11H32V21H29C27.5 21 27 22 27 23.5V38Z") + F(torto(31, 8.6, 6.4, 14.8, (1.5, 4, 4, 1.5))) + K(circ(34.4, 16, 3))
              + L("M9.5 36C12 33 14.5 33 16 35.5M30 36C32.5 33 36 33 38.5 36"))
CONCHA = (F("M24 37.5C14 37.5 9 30 9.5 22C10 14.5 16.5 10.5 24 10.5S38 14.5 38.5 22C39 30 34 37.5 24 37.5Z") + K("M20.5 17.5L31 24L20.5 30.5Z"))
FAROL = (F("M20 20H28L30.5 38H17.5Z") + F(torto(19, 13, 10, 6, (1, 1, 1, 1))) + F("M18.5 12.5L24 8.5L29.5 12.5Z") + C("M20.4 26.5H27.8M19.6 32H28.8")
         + L("M32.5 13.5L38 11M32.5 18L38 20M15.5 13.5L10 11M15.5 18L10 20"))
MARE = (F(torto(10.5, 12, 27, 26, (6, 3, 6, 4))) + L("M17 9V14.5M31 9V14.5") + K("M10.5 27C13.5 23.5 17 23.5 19.8 27S26 30.5 28.6 27S35 23.5 37.5 27V32A6 6 0 0 1 31.5 38H14.5A4 4 0 0 1 10.5 34Z") + C("M15.5 19.5H16M24 19.5H24.5M32 19.5H32.5"))
CALCULO = F(torto(13, 9, 22, 30, (6, 3, 6, 4))) + K(torto(17, 13, 14, 6.5, (2, 1.5, 2, 1.5))) + "".join(K(circ(x, y, 1.9)) for x in (18.8, 24, 29.2) for y in (25, 31.5))
CADEADO = L("M17 23V18.5C17 9.5 31 9.5 31 18.5V23") + F(torto(13, 22, 22, 16.5, (4, 3, 7, 5))) + K(circ(24, 28.8, 2.6)) + C("M24 30V33.5")

# função: (símbolo, tinta, nomes de ícone)
APPS = {
    "arquivos": (BAU, "a", "system-file-manager org.kde.dolphin file-manager"),
    "navegador": (BUSSOLA, "a", "internet-web-browser web-browser"),
    "ajustes": (TIMAO, "a", "preferences-system systemsettings org.kde.systemsettings preferences-desktop"),
    "jogos": (PEIXE, "b", "applications-games input-gaming preferences-desktop-gaming"),
    "terminal": (SONAR, "a", "utilities-terminal org.kde.konsole konsole"),
    "ajuda": (BOIA, "b", "help-browser system-help khelpcenter org.kde.khelpcenter"),
    "musica": (ONDA, "a", "multimedia-audio-player elisa org.kde.elisa applications-multimedia"),
    "imagens": (LUNETA, "a", "image-viewer gwenview org.kde.gwenview"),
    "loja": (VELEIRO, "a", "system-software-install plasmadiscover org.kde.discover"),
    "mensagens": (GARRAFA, "b", "internet-mail mail-client kmail org.kde.kmail2 internet-chat"),
    "texto": (FOLHA, "a", "accessories-text-editor kate org.kde.kate kwrite org.kde.kwrite"),
    "captura": (PERISCOPIO, "a", "spectacle org.kde.spectacle applets-screenshooter"),
    "video": (CONCHA, "b", "multimedia-video-player haruna org.kde.haruna"),
    "monitor": (FAROL, "a", "utilities-system-monitor org.kde.plasma-systemmonitor ksysguardd"),
    "calendario": (MARE, "a", "office-calendar korganizer org.kde.merkuro.calendar preferences-system-time"),
    "calculadora": (CALCULO, "a", "accessories-calculator kcalc org.kde.kcalc"),
    "senhas": (CADEADO, "a", "kwalletmanager org.kde.kwalletmanager5 preferences-desktop-cryptography"),
    "tema": (None, "a", "ocean-edition"),
}
PASTAS = {
    "pasta": ("", "folder inode-directory folder-blue"),
    "aberta": ("", "folder-open"),
    "inicio": (L("M15 31.5V24.5L24 17.5L33 24.5V31.5"), "user-home folder-home"),
    "area": (L("M14 21H34V31H14ZM21 35H27"), "user-desktop"),
    "documentos": (L("M15.5 22.5C18 19.5 21 19.5 24 22.5S30 25.5 32.5 22.5M15.5 30C18 27 21 27 24 30S30 33 32.5 30"), "folder-documents folder-text"),
    "downloads": (f'<g transform="translate(7.2 10.4) scale(.7)">{ANCORA}</g>', "folder-download folder-downloads"),
    "musicas": (L("M20.5 32V20.5L31 18.5V29.5") + F(circ(18.2, 32, 2.9)) + F(circ(28.7, 30, 2.9)), "folder-music folder-sound"),
    "fotos": (f'<g transform="translate(7.6 9.6) scale(.68)">{LUNETA}</g>', "folder-pictures folder-image folder-images"),
    "videos": (F("M19.5 18.5L32.5 26L19.5 33.5Z"), "folder-videos folder-video"),
    "publico": (F(circ(19, 22, 3.4)) + F(circ(29.5, 22, 3.4)) + F("M12.5 33C13 28 16 26.5 19 26.5S24 28 24.3 30C25 28 27 26.5 29.5 26.5S35.5 28 36 33Z"), "folder-publicshare folder-public"),
    "modelos": (L("M17 19.5H31V33H17ZM17 24.5H31M22.5 24.5V33"), "folder-templates"),
    "jogos": (f'<g transform="translate(6.8 9.4) scale(.71)">{PEIXE}</g>', "folder-games"),
}


def folha(corpo, p):
    ab, es = p["abismo"], p["espuma"]
    traco = 'fill="none" stroke-linecap="round" stroke-linejoin="round"'
    for classe, atributos in (("t g", f'{traco} stroke="{ab}" stroke-width="4"'), ("t", f'{traco} stroke="{ab}" stroke-width="3.2"'),
                              ("f", f'fill="{ab}"'), ("k", f'fill="{es}"'), ("c", f'{traco} stroke="{es}" stroke-width="2.4"')):
        corpo = corpo.replace(f'class="{classe}"', atributos)
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 48 48">{corpo}</svg>\n'


def mancha(cor, semente):
    """Poça de tinta torta, com uma gota escorrendo e uma solta."""
    r = random.Random(semente)
    g = r.random()
    corpo = suave([(24 + math.cos(g + i * math.pi / 4) * 20.8 * r.uniform(.94, 1.05),
                    22.4 + math.sin(g + i * math.pi / 4) * 19.6 * r.uniform(.94, 1.05)) for i in range(8)])
    x = r.choice((13.5, 16, 32, 34.5))
    if x < 20:
        pingo = f"M{x - 5} 33C{x - 4} 37 {x - 3} 38 {x - 2.6} 42.4A2.7 2.7 0 0 0 {x + 2.6} 42.4C{x + 2.6} 40 {x + 5} 40 {x + 8} 38V33Z"
    else:
        pingo = f"M{x + 5} 33C{x + 4} 37 {x + 3} 38 {x + 2.6} 42.4A2.7 2.7 0 0 1 {x - 2.6} 42.4C{x - 2.6} 40 {x - 5} 40 {x - 8} 38V33Z"
    q = 43.4 if x < 24 else 4.6
    return (f'<path fill="{cor}" d="{corpo}"/><path fill="{cor}" d="{pingo}"/><path fill="{cor}" d="{circ(q, 41.4, 2.1)}"/>')


def pasta(p, simbolo, aberta=False):
    a, fundo = mix(p["recife"], p["nevoa"], .42), p["recife"]
    simbolo = simbolo.replace('class="t"', f'fill="none" stroke-linecap="round" stroke-linejoin="round" stroke="{p["a"]}" stroke-width="3.2"').replace('class="f"', f'fill="{p["a"]}"')
    y, x0 = (19, 1.5) if aberta else (15.5, 4)
    x1 = 48 - x0
    aba = f'<path fill="{fundo}" d="M4 13.5A5 5 0 0 1 9 8.5H17.5C20 8.5 20.8 13 23.5 13H39A5 5 0 0 1 44 18V34H4Z"/>'
    frente = f"M{x0} {y + 7}A7 7 0 0 1 {x0 + 7} {y}H{x1 - 4}A4 4 0 0 1 {x1} {y + 4}V37A3 3 0 0 1 {x1 - 3} 40H{x0 + 5}A5 5 0 0 1 {x0} 35Z"
    pingos = f"M{x0 + 6} 38V39.6" + gotas(x0 + 6, x1 - 4, 39.6, [(13.5, 2.5, 5), (33, 3.2, 7.4), (38, 1.9, 4)]) + "V38Z"
    return aba + f'<path fill="{a}" d="{frente}"/><path fill="{p["a"]}" d="{pingos}"/><path fill="{p["a"]}" d="M{x0} 35.4H{x1}V37A3 3 0 0 1 {x1 - 3} 40H{x0 + 5}A5 5 0 0 1 {x0} 35.4Z"/>' + simbolo


def lixeira(p, cheia):
    return mancha(p["b"] if cheia else mix(p["recife"], p["nevoa"], .35), 11) + ESPINHA


def logo(cor):
    return f'<path fill="{cor}" d="{respingo(24, 24, 13, 9, 4, 1.62)}"/>'


def gerar():
    for chave, (nome, _) in PALETAS.items():
        p = paleta(chave)
        raiz = DATA / "icons" / f"OceanEdition{chave}"
        for sub in ("apps", "places", "simbolos"):
            (raiz / sub).mkdir(parents=True, exist_ok=True)

        def por(sub, nomes, svg):
            principal, *outros = nomes.split()
            (raiz / sub / f"{principal}.svg").write_text(svg)
            for o in outros:
                alvo = raiz / sub / f"{o}.svg"
                if alvo.is_symlink() or alvo.exists():
                    alvo.unlink()
                os.symlink(f"{principal}.svg", alvo)

        for i, (funcao, (simbolo, tinta, nomes)) in enumerate(APPS.items()):
            corpo = mancha(p[tinta], i + 3) + simbolo if simbolo else \
                logo(p["a"]) + f'<path fill="{p["b"]}" d="{respingo(30, 31, 5.5, 7, 9, 1.6)}"/>'
            por("apps", nomes, folha(corpo, p))
        for funcao, (simbolo, nomes) in PASTAS.items():
            por("places", nomes, folha(pasta(p, simbolo, funcao == "aberta"), p))
        por("places", "user-trash", folha(lixeira(p, False), p))
        por("places", "user-trash-full", folha(lixeira(p, True), p))
        por("places", "start-here start-here-kde start-here-kde-plasma distributor-logo", folha(logo(p["a"]), p))
        por("simbolos", "start-here-symbolic start-here-kde-symbolic start-here-kde-plasma-symbolic",
            '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 48 48"><style type="text/css" '
            f'id="current-color-scheme">.ColorScheme-Text{{color:{p["espuma"]};}}</style><path class="ColorScheme-Text" '
            f'fill="currentColor" d="{respingo(24, 24, 13, 9, 4, 1.62)}"/></svg>\n')
        # os símbolos de uma cor só (painel, menus) continuam os do Breeze, e não uma versão colorida
        breeze = Path("/usr/share/icons/breeze-dark/places/16")
        for arq in (raiz / "places").glob("*.svg"):
            alvo, simb = breeze / f"{arq.stem}-symbolic.svg", raiz / "simbolos" / f"{arq.stem}-symbolic.svg"
            if alvo.is_file() and not simb.exists():
                os.symlink(alvo, simb)
        base = {"Type": "Scalable", "Size": 48, "MinSize": 16, "MaxSize": 512}
        (raiz / "index.theme").write_text("\n".join([
            grupo("Icon Theme", {"Name": f"Ocean Edition - {nome}", "Comment": "Objetos do mar sobre tinta",
                                 "Inherits": "breeze-dark,breeze,hicolor", "Example": "folder", "FollowsColorScheme": "true",
                                 "Directories": "apps,places,simbolos"}),
            grupo("apps", {**base, "Context": "Applications"}), grupo("places", {**base, "Context": "Places"}),
            grupo("simbolos", {**base, "Size": 16, "MinSize": 8, "Context": "Places"})]))
    print("Ícones prontos")


if __name__ == "__main__":
    gerar()
