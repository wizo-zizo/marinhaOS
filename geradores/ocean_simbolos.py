"""Desenhos dos ícones: programas e módulos (48x48) e glifos de uma cor para a bandeja e os botões (22x22)."""
import math
from tinta import bolha, n, respingo, torto


def L(d):
    return f'<path class="t" d="{d}"/>'


def F(d):
    return f'<path class="f" d="{d}"/>'


def C(d):
    return f'<path class="c" d="{d}"/>'


def K(d):
    return f'<path class="k" d="{d}"/>'


def circ(x, y, r):
    return f"M{n(x - r)} {n(y)}a{r} {r} 0 1 1 {2 * r} 0a{r} {r} 0 1 1 {-2 * r} 0Z"


def girar(a, s):
    return f'<g transform="rotate({a} 24 24)">{s}</g>'


# ------------------------------------------------------------------ módulos do sistema
TECLADO = F(torto(9, 15, 30, 18, (6, 3, 7, 4))) + "".join(K(circ(x, y, 1.6)) for y in (20, 25) for x in (14.5, 19.3, 24, 28.7, 33.5)) + C("M17 29.6H31")
MOUSE = F("M24 10C31 10 34 15 34 21V28C34 35 30 39 24 39S14 35 14 28V21C14 15 17 10 24 10Z") + C("M24 14.5V20") + C("M18.5 31.5C20.5 34 27.5 34 29.5 31.5")
TOQUE = F(torto(10, 11, 28, 26, (7, 4, 8, 5))) + C("M10.5 30H37.5M24 30.5V36.5") + K(circ(24, 20.5, 3.4))
MESA = F(torto(9.5, 12, 29, 21, (6, 3, 7, 4))) + L("M34 38.5L25 26") + K(circ(23.6, 24, 2.4))
TELA = F(torto(9, 11, 30, 21, (6, 3, 7, 4))) + K("M12 24C15 20.5 18.5 20.5 21 24S27 27.5 30 24S34.5 21.5 36 23V26A3 3 0 0 1 33 29H14.5A2.5 2.5 0 0 1 12 26.5Z") + L("M24 32V37M17.5 38H30.5")
ESTRELA = F("M24 9C26.5 9 27 15.5 28.7 18S38 18.5 38.8 21S33.5 26 32.6 29S35.5 37.5 33.4 39S27 34.6 24 34.6S16.7 40.5 14.6 39S16.3 32 15.4 29S8.4 23.5 9.2 21S17.6 20.4 19.3 18S21.5 9 24 9Z") + K(circ(20.8, 23.4, 2)) + K(circ(27.2, 23.4, 2)) + C("M20.8 28.4C22.6 30.2 25.4 30.2 27.2 28.4")
RAIOAZUL = L("M17 17.5L31 30.5L24 37.5V10.5L31 17.5L17 30.5")
BARRIL = F("M14.5 12H33.5C36 18 36 30 33.5 36.5H14.5C12 30 12 18 14.5 12Z") + C("M13 19H35M13 29.5H35") + K(circ(24, 24.3, 2.2))
IMPRESSORA = F(torto(10, 18, 28, 14, (5, 3, 5, 4))) + F("M16 10H32V17H16Z") + K("M16.5 27H31.5V38C29 36 26.5 36 24 38S19 40 16.5 38Z") + K(circ(33.4, 22, 1.6))
REDE = L("M10 20.5C16 14 20 14 24 17S32 20 38 13.5") + L("M14 28.5C18 24.5 21 24.8 24 26.6S30 28.6 34 24.6") + F(circ(24, 35, 3.4))
GLOBO = f'<path class="t g" d="{circ(24, 24, 12.6)}"/>' + L("M12 20C17 16 20 23 25 20S31 16 36 19M12.5 29C18 25 21 32 26 29S33 27 35.5 28.5")
QUADRO = F(torto(9.5, 11.5, 29, 25, (6, 3, 7, 4))) + K("M13 31.5C15 26 18 24 20.5 27S25 30 27 26S33.5 22.5 35 28V30A3 3 0 0 1 32 33H14.5Z") + K(circ(30.6, 18.4, 2.6))
SPLASH = F(respingo(24, 23.5, 9.4, 9, 6, 1.5)) + K(circ(21.4, 20.6, 1.9))
PALETA = F("M24 10C33 10 39 16 38.5 23C38 28 33.5 28 30.5 28S27 31 28 33.5S27.5 38.5 24 38.5C15.5 38.5 9.5 32 9.5 24.5S15.5 10 24 10Z") + "".join(K(circ(x, y, 2.3)) for x, y in ((17, 19), (24, 15.8), (31, 19), (16.2, 27)))
GRADE = "".join(F(torto(x, y, 12, 12, r)) for x, y, r in ((10, 10, (5, 3, 4, 3)), (26, 10, (3, 5, 3, 4)), (10, 26, (3, 4, 3, 5)), (26, 26, (4, 3, 5, 3)))) + K(circ(32, 32, 2.6))
SETA = F("M14 9.5L36 25.5L26.4 27.2L31.4 37.2L26.4 39.4L21.8 29.6L14 35.4Z")
LETRAS = L("M9.5 35L17.5 13L25.5 35M12.3 28H22.7") + f'<path class="t" d="{circ(32.5, 29.5, 4.9)}"/>' + L("M38 24V35")
JANELA = F(torto(9, 11, 30, 26, (7, 4, 7, 4))) + K("M12.5 20H35.5V31A3 3 0 0 1 32.5 34H15A2.5 2.5 0 0 1 12.5 31.5Z") + F("M15 19V20.5C15 24.5 19 24.5 19 20.5V19ZM25 19V21.5C25 27 30 27 30 21.5V19Z") + K(circ(34, 15.6, 1.5)) + K(circ(29.6, 15.6, 1.5))
SINO = F("M24 10C31.5 10 33.5 16 33.5 22S36.5 29.5 38 32H10C11.5 29.5 14.5 28 14.5 22S16.5 10 24 10Z") + F("M19.5 34H28.5C28 38 20 38 19.5 34Z") + C("M20 16.5C18.6 18 18.2 20 18.2 22")
ENGUIA = F("M27 8.5L13 26H22.5L19.5 39.5L35 20.5H25.5Z")
RELOGIO = f'<path class="t g" d="{circ(24, 24, 13)}"/>' + L("M24 16.5V24L29.5 27.5")
GENTE = F(circ(19, 18, 5.2)) + F("M9 36C9 28.5 13.5 26 19 26S29 28.5 29 36Z") + F(circ(31.5, 19.5, 4)) + F("M31.5 36C31.8 31 31 28.4 29.4 26.6C35 25.8 39 29 39 36Z")
PESSOA = F(circ(24, 17, 6.4)) + F("M11 37.5C11 29 17 26.5 24 26.5S37 29 37 37.5Z")
ESCUDO = F("M24 9L37 13.5V23C37 31 32 36.5 24 39.5C16 36.5 11 31 11 23V13.5Z") + C("M17 25C19 22 21.5 22 24 25S29 28 31 25")
LUPA = f'<path class="t g" d="{circ(21, 21, 9)}"/>' + L("M28 28L37.5 37.5") + C("M17 20C17.4 18 18.6 17 20.4 16.8")
SOL = F(circ(24, 24, 7.4)) + L("M24 9.5V12M24 36V38.5M9.5 24H12M36 24H38.5M13.8 13.8L15.4 15.4M32.6 32.6L34.2 34.2M34.2 13.8L32.6 15.4M15.4 32.6L13.8 34.2")
BANDEIRA = L("M14 9.5V39") + F("M14 11C19 8 23 14 28 12S35 11 37 12V26C34 25 32 25 28 27S19 23 14 26Z") + K(circ(25.5, 19, 2.6))
CHAVE = f'<path class="t g" d="{circ(17, 24, 6.2)}"/>' + L("M24 24H38.5M33 24V30M38 24V29")
PORTA = F("M15 39V17C15 11.5 19 9 24 9S33 11.5 33 17V39Z") + K(circ(24, 18, 4)) + K(circ(29, 29, 1.7))
ENGRENAGEM = L("M24 9.5V38.5M9.5 24H38.5M13.8 13.8L34.2 34.2M34.2 13.8L13.8 34.2") + F(circ(24, 24, 10.4)) + K(circ(24, 24, 4))
CELULAR = F(torto(15, 8.5, 18, 31, (5, 3, 6, 4))) + K("M17.6 24C19.8 20.6 22 20.8 24 24S28.2 27.4 30.4 24V33H17.6Z") + C("M22.4 36H25.6")
AVISO_I = F(circ(24, 24, 14)) + C("M24 23V31.5M24 16.5V16.6")

# ------------------------------------------------------------------ programas
SUBMARINO = (F("M8.5 27C8.5 21 14 18.5 22 18.5H27C34.5 18.5 39.5 22 39.5 27S34.5 35.5 27 35.5H22C14 35.5 8.5 33 8.5 27Z") + F("M20 19V13.5H27.5V19Z") + L("M24 13V9.5H29")
             + "".join(K(circ(x, 27, 2.5)) for x in (16.5, 24, 31.5)))
CONTROLE = F("M16.5 15.5H31.5C37 15.5 39 21 39.5 28S37 36 33.5 34.5S30 30 28 30H20C18 30 18 33 14.5 34.5S8 35 8.5 28S11 15.5 16.5 15.5Z") + C("M17 19.8V25.8M14 22.8H20") + K(circ(30, 25.4, 1.9)) + K(circ(33.6, 21, 1.9))
CUBO = F("M24 9L37.5 16V31.5L24 39L10.5 31.5V16Z") + C("M12.5 17.5L24 23.5L35.5 17.5M24 23.5V36") + K(circ(17.5, 27.5, 1.7)) + K(circ(30.5, 27.5, 1.7))
POLVO = (F("M24 9C31.5 9 35.5 14 35.5 20.5C35.5 24 34 26 34 28.5S37 32 39 31C38.5 36 32.5 36.5 30.5 33C30 37.5 26 39.5 24 36.5C22 39.5 18 37.5 17.5 33C15.5 36.5 9.5 36 9 31C11 32 14 31 14 28.5S12.5 24 12.5 20.5C12.5 14 16.5 9 24 9Z")
         + K(circ(19.4, 20.8, 2.7)) + K(circ(28.6, 20.8, 2.7)))
BARQUINHO = F("M8.5 25L39 10L31.5 36.5L23 30L19 37.5L17.5 28Z") + C("M18.5 27.6L33 16")
BALAO = F("M24 10C33 10 39 15 39 22.5S33 35 24 35C22 35 20.4 34.8 18.8 34.4L11 38.5L12.6 31C10.3 28.8 9 26 9 22.5C9 15 15 10 24 10Z") + C("M16.5 21C18.5 18.4 20.6 18.4 22.6 21S26.8 23.6 28.8 21S31.4 19.6 32 20.2")
BUZIO = (F("M11 31C8 22 14 11 25 11C35 11 40 18.5 38.5 26.5C37 34 29 38 21.5 36C16 34.6 14 29 17.5 25.5S27 23 27.5 27.5C24 26.5 21.5 28 22 30.5C27 32 32.5 29.5 33 24.5C33.5 19 29.5 16.5 25 16.5C17.5 16.5 14 23.5 15.5 30Z"))
ESCAFANDRO = F(circ(24, 22.5, 13)) + F(torto(12, 32, 24, 7, (2, 2, 4, 4))) + K(circ(24, 22, 7)) + L("M24 15.6V28.4M17.6 22H30.4")
PINCEL = F("M35 9.5C38 9 39.5 11 38.5 13.5L25.5 28.5L20.5 23.5Z") + F("M18.5 25.5L23.5 30.5C23 36 17 39 9.5 38C13 36 11.5 33 12.5 30C13.5 27 16 25.6 18.5 25.5Z")
CODIGO = L("M17.5 14L8.5 24L17.5 34M30.5 14L39.5 24L30.5 34M27 11.5L21 36.5")
PLANILHA = F(torto(11, 10, 26, 28, (6, 3, 7, 4))) + C("M11.5 19H36.5M11.5 28H36.5M20 10.5V37.5")
GRAFICO = L("M11 10V37.5H38.5") + F("M16 34V25H21V34ZM24 34V18H29V34ZM32 34V22H37V34Z") + K(circ(26.5, 13, 2.4))
LIVRO = F("M9.5 12.5C15 10 20 11 24 14.5C28 11 33 10 38.5 12.5V35C33 32.8 28 33.6 24 37C20 33.6 15 32.8 9.5 35Z") + C("M24 15V35") + C("M14 19C16 17.8 18 18 19.6 19M14 25C16 23.8 18 24 19.6 25M28.4 19C30 18 32 17.8 34 19M28.4 25C30 24 32 23.8 34 25")
REDEPESCA = L("M10 13C15 18 33 18 38 13M10 13C10 28 16 38.5 24 38.5S38 28 38 13M12 24.5C18 28 30 28 36 24.5M24 17V38M17 16.2C17 26 19 33 24 38.5M31 16.2C31 26 29 33 24 38.5")
AMPULHETA = F("M14 9H34V13C34 19 27 21 27 24S34 29 34 35V39H14V35C14 29 21 27 21 24S14 19 14 13Z") + K("M18 35.6C20 32 22 34.6 24 32.6S28 32.6 30 35.6Z") + K("M19 14H29C28 17.5 25 18 24 20C23 18 20 17.5 19 14Z")
MICROFONE = F(torto(18, 8.5, 12, 19, (6, 6, 6, 6))) + L("M12.5 22.5C12.5 30 17.5 33 24 33S35.5 30 35.5 22.5M24 33V38.5M18.5 39H29.5") + C("M21.6 14H26.4M21.6 19H26.4")
CAMERA = F(torto(9, 15, 30, 21, (6, 3, 7, 4))) + F("M18 15L20.5 10.5H28L30.5 15Z") + K(circ(24, 25.4, 6)) + F(circ(24, 25.4, 2.6))
MALETA = F(torto(9.5, 16, 29, 21, (5, 3, 6, 4))) + L("M18.5 15.5V11.5H29.5V15.5") + C("M10 25.5H20M28 25.5H38") + K(torto(21, 22.6, 6, 6, (2, 1.4, 2.4, 1.6)))
TESOURA = L("M15 10.5L31 31M33 10.5L17 31") + f'<path class="t" d="{circ(14.6, 34, 4)}{circ(33.4, 34, 4)}"/>'
RADAR = L("M10 36C10 22 18 12.5 38 11") + L("M17.5 36C17.5 27 23 20.5 37 19") + F(circ(27.5, 33.5, 5))

# ------------------------------------------------------------------ glifos 22x22, uma cor (T) e destaque (H)


def T(d, w=2.2, o=1):
    return f'<path class="ColorScheme-Text" d="{d}" fill="none" stroke="currentColor" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"' + (f' stroke-opacity="{o}"' if o != 1 else "") + "/>"


def P(d, o=1):
    return f'<path class="ColorScheme-Text" d="{d}" fill="currentColor"' + (f' fill-opacity="{o}"' if o != 1 else "") + "/>"


def H(d, w=2.2):
    return f'<path class="ColorScheme-Highlight" d="{d}" fill="none" stroke="currentColor" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def HP(d):
    return f'<path class="ColorScheme-Highlight" d="{d}" fill="currentColor"/>'


def N(d, w=2.4):
    return f'<path class="ColorScheme-NegativeText" d="{d}" fill="none" stroke="currentColor" stroke-width="{w}" stroke-linecap="round"/>'


XIS = N("M14.4 14.4L19 19M19 14.4L14.4 19")
CORNETA = P("M3 8.6C3 7.8 3.6 7.4 4.4 7.4H6.8L10.6 4C11.4 3.3 12.4 3.8 12.4 4.9V17.1C12.4 18.2 11.4 18.7 10.6 18L6.8 14.6H4.2C3.5 14.6 3 14 3 13.2Z")


def som(q):
    return CORNETA + (H("M15 8.4C16.2 9.8 16.2 12.2 15 13.6") if q > 0 else "") + (H("M17.8 5.8C20.3 8.6 20.3 13.4 17.8 16.2") if q > 1 else "")


def ondas(q):
    """Sinal do wi-fi: quatro marolas, da menor para a maior."""
    s = HP(circ(11, 18, 1.7)) if q > 0 else P(circ(11, 18, 1.7), .3)
    for i, d in enumerate(("M7.6 14.4C9.2 12.4 10 12.8 11 13.6S13.2 14.8 14.4 13.2", "M4.8 10.8C7.4 7.8 9 8.4 11 9.8S15.2 11.4 17.2 8.8", "M2 7C5.6 3 8.4 3.8 11 5.6S17 7.6 20 4")):
        s += T(d) if q > i + 1 else T(d, 2.2, .28)
    return s


def pilha(q, raio):
    """Bateria: um tanque de tinta; a onda mostra o nível."""
    x0, x1, larg = 3.6, 16.4, 12.8 * q / 100
    s = T("M4.4 5.6H15.4A3.4 3.4 0 0 1 18.6 9V13.6A2.8 2.8 0 0 1 15.8 16.4H5A3 3 0 0 1 2 13.4V8.2A2.6 2.6 0 0 1 4.4 5.6Z", 1.9) + P("M19.6 9H20.4A.9 .9 0 0 1 21.3 9.9V12.1A.9 .9 0 0 1 20.4 13H19.6Z")
    if q:
        x = x0 + .6 + max(larg - 1.6, 1.2)
        cor = "NegativeText" if q <= 10 else "NeutralText" if q <= 20 else "Highlight"
        s += f'<path class="ColorScheme-{cor}" fill="currentColor" d="M4.2 8.6A1.2 1.2 0 0 1 5.4 7.6H{n(x)}C{n(x + 1.1)} 9 {n(x - .8)} 10.4 {n(x + .2)} 12S{n(x + .4)} 14 {n(x - .4)} 14.4H5.2A1.2 1.2 0 0 1 4.2 13.4Z"/>'
    if raio:
        s += '<path class="ColorScheme-Background" d="M11.6 3L6.6 11.6H10L8.8 19L14.8 9.8H11.2Z" fill="currentColor" stroke="currentColor" stroke-width="2.4" stroke-linejoin="round"/>' + P("M11.6 3L6.6 11.6H10L8.8 19L14.8 9.8H11.2Z")
    return s


ANCORINHA = T("M11 7.6V19M7.6 10H14.4M3.4 13.4C3.8 17 6.8 19 11 19S18.2 17 18.6 13.4") + T(circ(11, 5, 2.2))
CADEADINHO = HP("M14 15.4H20.4V20.6H14Z") + H("M15.2 15V13.8A2 2 0 0 1 19.2 13.8V15", 1.6)
RUNA = T("M6 7L16 15.6L11 19.6V2.4L16 6.4L6 15")
MICRO = P(torto(8, 2.4, 6, 10, (3, 3, 3, 3))) + T("M4.8 10.4C4.8 14 7.4 15.8 11 15.8S17.2 14 17.2 10.4M11 15.8V19.4")
VEU = P("M10 3V13H4C5 9.6 7.4 5.6 10 3Z") + P("M12.4 5C15 7.2 16.8 10 17.4 13H12.4Z", .75) + P("M2.8 14.8H19.2C18.4 17.4 16.6 19 14.2 19H7.8C5.4 19 3.6 17.4 2.8 14.8Z")
PENDRIVE = P(torto(5.6, 8.6, 10.8, 11, (3.4, 2, 4, 2.6))) + T("M8 7.6V3.2H14V7.6") + '<path class="ColorScheme-Background" d="M11 11.4C11.5 13.3 13.2 13.9 13.2 15.4A2.2 2.2 0 0 1 8.8 15.4C8.8 13.9 10.5 13.3 11 11.4Z" fill="currentColor"/>'
PRANCHETA = T("M6.4 4.4H5.8A2.4 2.4 0 0 0 3.6 6.8V17A2.4 2.4 0 0 0 6 19.4H15.6A2.8 2.8 0 0 0 18.4 16.6V7A2.6 2.6 0 0 0 15.8 4.4") + P(torto(7.6, 2.4, 6.8, 4.4, (2, 1.4, 2, 1.4))) + H("M7.2 11.6C8.6 9.8 9.8 9.8 11 11.6S13.6 13.4 14.8 11.6") + H("M7.4 15.8H12")
TECLAS = T("M5 5.6H17.4A2.8 2.8 0 0 1 20 8.4V14A2.6 2.6 0 0 1 17.4 16.6H4.6A2.6 2.6 0 0 1 2 14V8.2A2.6 2.6 0 0 1 5 5.6Z") + P("".join(circ(x, 9.2, 1) for x in (6, 9.4, 12.8, 16.2))) + H("M7.4 13.2H14.6")
LUAZINHA = P("M13.4 2.8C9.6 4.6 8.4 9.4 10.6 12.8S17 16.6 19 14.8C17.6 18.4 13.6 20.2 9.8 19.2C4.8 17.8 2.4 12.8 4 8.4C5.4 4.4 9.4 2.2 13.4 2.8Z") + HP(circ(16.6, 6.6, 1.6))
SOLZINHO = HP(circ(11, 11, 4.2)) + T("M11 2.4V3.8M11 18.2V19.6M2.4 11H3.8M18.2 11H19.6M4.9 4.9L5.9 5.9M16.1 16.1L17.1 17.1M17.1 4.9L16.1 5.9M5.9 16.1L4.9 17.1")
TELINHA = T("M4.6 4H17A3 3 0 0 1 20 7V12.6A2.6 2.6 0 0 1 17.4 15.2H4.8A2.8 2.8 0 0 1 2 12.4V6.6A2.6 2.6 0 0 1 4.6 4ZM8 19H14") + H("M6 10.6C7.6 8.6 9.4 8.6 11 10.6S14.4 12.6 16 10.6")
FONE = T("M7 2.4H14.4A2 2 0 0 1 16.4 4.4V17.2A2.4 2.4 0 0 1 14 19.6H7.8A2.2 2.2 0 0 1 5.6 17.4V4A1.6 1.6 0 0 1 7 2.4Z") + H("M9.6 16.2H12.4")
CAMERINHA = P(torto(2, 6, 12, 10.4, (3.4, 2, 4, 2.4))) + P("M15.4 10L20 7V15.4L15.4 12.6Z")
IMPRESSORINHA = P(torto(2.6, 8, 16.8, 8, (3, 2, 3, 2.4))) + T("M6.4 7V3H15.6V7") + H("M6.8 18.8C8.4 17.4 9.6 17.4 11 18.8S13.8 20.2 15.2 18.8")
RAIOZINHO = P("M12.6 2L4.4 12.4H10L8.4 20L17.6 9.2H11.8Z")
SININHO = T("M11 3C15 3 16.2 6 16.2 9.4S17.6 13.8 18.8 15.4H3.2C4.4 13.8 5.8 12.8 5.8 9.4S7 3 11 3Z") + HP("M8.6 17.4H13.4C13 19.8 9 19.8 8.6 17.4Z")


def glifos():
    """nomes (sem -symbolic): desenho. Cada um sai com e sem o sufixo."""
    g = {}
    for q, nomes in ((0, "audio-volume-muted audio-volume-off"), (1, "audio-volume-low audio-volume-medium"),
                     (2, "audio-volume-high audio-volume-high-warning audio-volume-high-danger audio-ready audio-on")):
        g[nomes] = CORNETA + N("M15.4 8.4L20 13.4M20 8.4L15.4 13.4") if q == 0 else som(q)
    g["microphone-sensitivity-high microphone-sensitivity-medium microphone-sensitivity-low audio-input-microphone mic-on audio-input-microphone-high"] = MICRO
    g["microphone-sensitivity-muted mic-off audio-input-microphone-muted"] = MICRO + N("M4 18.6L18 3.6")
    for q, sinais in ((0, ("0", "00", "none", "")), (1, ("20", "25", "weak")), (2, ("40", "50", "ok")), (3, ("60", "75", "good")), (4, ("80", "100", "excellent"))):
        nomes = []
        for s in sinais:
            if s.isdigit():
                nomes += [f"network-wireless-{s}", f"network-wireless-connected-{s}"]
            elif s:
                nomes.append(f"network-wireless-signal-{s}")
        g[" ".join(nomes)] = ondas(q)
        travados = [f"network-wireless-{s}-locked" for s in sinais if s.isdigit()]
        g[" ".join(travados)] = ondas(q) + CADEADINHO
        limitados = [f"network-wireless-{s}-limited" for s in sinais if s.isdigit()]
        g[" ".join(limitados)] = ondas(q) + '<path class="ColorScheme-NeutralText" d="M18 13.4V16.6M18 19.6V19.7" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/>'
    g["network-wireless network-wireless-on network-wireless-available network-wireless-acquiring network-wireless-hotspot"] = ondas(4)
    g["network-wireless-off network-wireless-disconnected network-disconnect network-offline network-flightmode-off"] = ondas(0) + XIS
    g["network-wired network-wired-activated network-wired-available network-connect network-idle"] = ANCORINHA
    g["network-wired-disconnected network-wired-unavailable network-unavailable"] = ANCORINHA + XIS
    g["network-wired-activated-locked network-vpn"] = ANCORINHA + CADEADINHO
    g["network-wired-activated-limited"] = ANCORINHA + '<path class="ColorScheme-NeutralText" d="M18.6 3V6.4M18.6 9.4V9.5" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/>'
    g["network-flightmode-on"] = P("M20 4.4C19 2.4 16.4 2.6 14.8 4.2L12.4 6.6L4.6 4.6L3.4 6L9 10L6.4 12.8L3.8 12.6L2.8 13.8L6.4 15.6L8.2 19.2L9.4 18.2L9.2 15.6L12 13L16 18.6L17.4 17.4L15.4 9.6L17.8 7.2C19 6 20.4 5.6 20 4.4Z")
    barras = "".join(P(torto(x, 18 - h, 3.2, h, (1.4, 1, 1, 1))) for x, h in ((2.6, 4), (7.2, 7.4), (11.8, 11), (16.4, 15)))
    g["network-mobile-on network-mobile-100 network-mobile-80 network-mobile-60 network-mobile-40 network-mobile-20 network-mobile-0"] = barras
    g["network-mobile-off"] = barras + N("M3 3.4L19 19.6")
    g["network-bluetooth preferences-system-bluetooth bluetooth-active network-bluetooth-activated bluetooth"] = RUNA
    g["network-bluetooth-inactive preferences-system-bluetooth-inactive bluetooth-disabled network-bluetooth-inactive"] = RUNA.replace("/>", ' stroke-opacity=".4"/>')
    for q in range(0, 101, 10):
        ap = {0: "battery-empty battery-000", 10: "battery-caution battery-010", 20: "battery-low battery-020", 50: "battery-050 battery-medium", 80: "battery-good battery-080", 100: "battery-full battery-100 battery"}
        g[ap.get(q, f"battery-{q:03d}")] = pilha(q, False)
        g[" ".join(f"{x}-charging" for x in ap.get(q, f"battery-{q:03d}").split())] = pilha(q, True)
    g["battery-missing"] = pilha(0, False) + XIS
    g["battery-profile-performance speedometer battery-ups"] = RAIOZINHO
    g["battery-profile-powersave"] = P("M18.6 3C8 3 3.6 7.6 4.4 14.6L3 19H5.6L6.4 16.6C14.6 17.4 19 12.6 18.6 3Z")
    g["display-brightness video-display-brightness brightness-high high-brightness brightness-low low-brightness brightness-medium"] = SOLZINHO
    g["redshift-status-on redshift-status-off redshift-status-day night-light lighttable"] = LUAZINHA
    # tempo: cada céu tem o seu desenho, para não se confundir com a luz noturna
    nuvem = "M6.4 {b}C3.6 {b} 1.8 {c} 1.8 {d}C1.8 {e} 3.6 {f} 5.6 {f}C6.2 {g} 8.4 {h} 11 {h}S15.8 {g} 16.4 {f}C18.8 {f} 20.4 {e} 20.4 {d}S18.6 {b} 16 {b}Z"
    def nuv(y, f=P):
        return f(nuvem.format(b=y + 12, c=y + 10.4, d=y + 8.4, e=y + 6.2, f=y + 4.6, g=y + 1.8, h=y))
    sol = HP(circ(11, 11, 4.4)) + H("M11 2.4V3.6M11 18.4V19.6M2.4 11H3.6M18.4 11H19.6M5 5L5.8 5.8M16.2 16.2L17 17M17 5L16.2 5.8M5.8 16.2L5 17", 2.2)
    solzim, lua = HP(circ(15.6, 6.4, 3.8)), HP("M16.4 1.8C12.8 2.4 11 5 11.4 8S15 12.6 18.4 11.4C16 10.6 14.8 8.8 14.8 6.4C14.8 4.4 15.4 3 16.4 1.8Z")
    g["weather-clear weather-clear-wind"] = sol
    g["weather-clear-night weather-clear-wind-night"] = P("M13.6 2.6C8 3 4 6.8 4 11.6S8 19.8 13 19.6C15.8 19.4 17.8 18 18.8 16.2C13.8 17 10.4 14.2 10.4 9.8C10.4 6.6 11.6 4.4 13.6 2.6Z") + HP(circ(17.4, 6, 1.5))
    g["weather-few-clouds weather-clouds weather-few-clouds-wind weather-clouds-wind"] = solzim + nuv(7.4)
    g["weather-few-clouds-night weather-clouds-night weather-few-clouds-wind-night weather-clouds-wind-night"] = lua + nuv(7.4)
    g["weather-overcast weather-many-clouds weather-many-clouds-wind weather-overcast-wind"] = nuv(5)
    g["weather-fog weather-mist"] = nuv(1.6) + H("M4 17H15M7.4 20.2H18")
    gota = "M{x} {y}C{x} {y} {l} {m} {l} {o}A1.7 1.7 0 0 0 {r} {o}C{r} {m} {x} {y} {x} {y}Z"
    pingos = "".join(HP(gota.format(x=x, y=15.4, l=x - 1.7, r=x + 1.7, m=17.6, o=19)) for x in (6, 11, 16))
    chuva = "weather-showers weather-showers-scattered weather-rain weather-freezing-rain"
    g[" ".join(f"{c}{s}" for c in chuva.split() for s in ("", "-day", "-night"))] = nuv(1.6) + pingos
    g["weather-snow weather-snow-scattered weather-snow-rain weather-hail weather-snow-day weather-snow-night weather-snow-scattered-day weather-snow-scattered-night"] = nuv(1.6) + "".join(HP(circ(x, 18, 1.6)) for x in (6, 11, 16))
    raios = "weather-storm weather-showers-scattered-storm weather-snow-storm"
    g[" ".join(f"{c}{s}" for c in raios.split() for s in ("", "-day", "-night"))] = nuv(1.6) + HP("M12 11.6L7.4 17.2H10.6L9.4 21.4L15 15.4H11.8L13.8 11.6Z")
    g["weather-none-available weather-none"] = nuv(5) + N("M4 20L18 3")
    g["klipper edit-paste clipboard"] = PRANCHETA
    g["update-none update-low update-medium update-high system-software-update software-update-available software-update-urgent"] = VEU
    g["device-notifier drive-removable-media drive-removable-media-usb media-removable drive-harddisk-usb media-flash"] = PENDRIVE
    g["input-keyboard keyboard-layout input-keyboard-virtual input-keyboard-virtual-on input-keyboard-virtual-off input-caps-on"] = TECLAS
    g["video-display monitor preferences-desktop-display-randr computer"] = TELINHA
    g["kdeconnect-tray kdeconnect-tray-on kdeconnect-tray-off smartphone kdeconnect"] = FONE
    g["camera-on camera-web camera-video camera-ready"] = CAMERINHA
    g["camera-off"] = CAMERINHA + N("M3.6 19L18.4 3")
    g["printer"] = IMPRESSORINHA
    g["notification-active notifications preferences-desktop-notification-bell notification-inactive bell"] = SININHO
    g["notifications-disabled notification-disabled"] = SININHO + N("M3.4 19.4L18.6 2.8")
    furos = "".join(circ(x, y, 1.5) for x, y in ((7, 8.6), (11.4, 6.6), (15.4, 9)))
    g["ocean-paleta"] = f'<path class="ColorScheme-Text" fill="currentColor" fill-rule="evenodd" d="M11.4 2.4C16.8 2.4 20.2 6 20 10.4C19.8 13.4 17.4 13.6 15.4 13.4S12.8 15 13.4 16.6S13 19.8 11 19.8C5.8 19.8 2 15.8 2 11S6 2.4 11.4 2.4Z{furos}"/>' + HP(circ(7.4, 13.8, 1.9))
    # botões comuns
    g["arrow-down go-down pan-down"] = T("M5 8.4L11 14.2L17 8.4", 2.9)
    g["arrow-up go-up pan-up collapse"] = T("M5 13.6L11 7.8L17 13.6", 2.9)
    g["arrow-left go-previous pan-start go-previous-view"] = T("M13.6 5L7.8 11L13.6 17", 2.9)
    g["arrow-right go-next pan-end go-next-view"] = T("M8.4 5L14.2 11L8.4 17", 2.9)
    g["window-close dialog-close tab-close"] = T("M5.6 5.6L16.4 16.4M16.4 5.6L5.6 16.4", 2.9)
    g["list-add"] = T("M11 4.6V17.4M4.6 11H17.4", 2.9)
    g["list-remove"] = T("M4.6 11H17.4", 2.9)
    g["spinbox-increase"] = g["list-add"]
    g["spinbox-decrease"] = g["list-remove"]
    g["search edit-find system-search plasma-search"] = T(circ(9.6, 9.6, 5.6), 2.6) + T("M14 14L18.8 18.8", 2.9)
    g["application-menu open-menu"] = T("M4 6C6 4.6 8 4.6 11 6S16 7.4 18 6M4 11.4C6 10 8 10 11 11.4S16 12.8 18 11.4M4 16.8C6 15.4 8 15.4 11 16.8S16 18.2 18 16.8", 2.5)
    g["window-pin pin"] = P("M8 2.6H15L14 8.4L17.6 12V13.4H4.4V12L8.4 8.4Z") + T("M11 13.4V19.6")
    g["window-unpin"] = T("M8 3.4H15L14 8.8L17.4 12.4H4.6L8.6 8.8ZM11 13.4V19.6", 1.9)
    g["configure settings-configure adjustlevels"] = T("M3 6.6H19M3 15.4H19", 2.5) + HP(circ(7.6, 6.6, 3)) + HP(circ(14.4, 15.4, 3))
    g["media-playback-start"] = P("M6.4 4C6.4 3 7.4 2.6 8.2 3.2L18 9.8C18.8 10.4 18.8 11.6 18 12.2L8.2 18.8C7.4 19.4 6.4 19 6.4 18Z")
    g["media-playback-pause media-playback-paused"] = P(torto(4.8, 3.4, 4.6, 15.2, (2.2, 1.4, 2.2, 1.6))) + P(torto(12.6, 3.4, 4.6, 15.2, (1.4, 2.2, 1.6, 2.2)))
    g["media-playback-stop"] = P(torto(4.2, 4.2, 13.6, 13.6, (4, 2.4, 4.4, 3)))
    g["media-skip-forward"] = P("M4 5C4 4 5 3.6 5.8 4.2L13.4 9.8C14.2 10.4 14.2 11.6 13.4 12.2L5.8 17.8C5 18.4 4 18 4 17Z") + T("M17 4.8V17.2", 2.8)
    g["media-skip-backward"] = P("M18 5C18 4 17 3.6 16.2 4.2L8.6 9.8C7.8 10.4 7.8 11.6 8.6 12.2L16.2 17.8C17 18.4 18 18 18 17Z") + T("M5 4.8V17.2", 2.8)
    g["edit-clear edit-clear-locationbar-rtl edit-clear-locationbar-ltr"] = T("M8 5H17.4A2.4 2.4 0 0 1 19.8 7.4V14.6A2.4 2.4 0 0 1 17.4 17H8L2.4 11Z", 2) + T("M10.6 8.8L15 13.2M15 8.8L10.6 13.2", 2.2)
    g["checkmark dialog-ok dialog-ok-apply object-select emblem-ok"] = T("M4.4 11.6L9 16.2L17.8 6.2", 3)
    g["view-refresh"] = T("M17.6 8.6C15.8 4.4 10.6 3.4 7 6.2S3.6 14 7.2 17S15.6 18 17.6 14", 2.5) + P("M19.4 3.8V10.4H12.8Z")
    return g
