#!/usr/bin/env python3
"""Imagens do boot: uma cena só, de quatro telas de altura, do abismo à superfície.

O GRUB mostra a tela mais funda, o Plymouth sobe pela cena e o login fica na mais rasa.
Só para quem mexe no tema: tudo sai pronto em boot/. Precisa de rsvg-convert e grub-mkfont.
"""
import math
import random
import subprocess
from pathlib import Path
import ocean_simbolos as S
from ocean_edition import mix, paleta
from ocean_fundos import agua_viva, alga, anemona, bolhas, caminho, cerebro, criatura, galhos, leque, ondas, peixe, pincelada, traco, tubos
from tinta import bolha, gotas, n, respingo, torto

W, TELA, H = 3840, 2160, 8640
RAIZ = Path(__file__).resolve().parent.parent
BOOT = RAIZ / "boot"
FUNDO, RASO = "#050409", "#1d5f6a"
AB, RE = paleta("Abissal"), paleta("Recife")


def agua(y):
    """Cor da água: quase preta e roxa no fundo, azul no meio, verde-água em cima."""
    t = 1 - y / H
    pontos = ((0, FUNDO), (.25, "#0b0b1c"), (.5, "#0c1a30"), (.75, "#103a4c"), (1, RASO))
    for (t0, c0), (t1, c1) in zip(pontos, pontos[1:]):
        if t <= t1:
            return mix(c0, c1, (t - t0) / (t1 - t0))
    return RASO


def coluna():
    r = random.Random(77)
    s = [f'<rect width="{W}" height="{H}" fill="{FUNDO}"/>']
    y = -80
    while y < H - 500:                       # faixas chapadas de água, com pinceladas
        s.append(caminho(ondas(r, y, 34, 620, H), agua(max(y, 0) + 120)))
        for _ in range(3):
            x = r.uniform(-300, W - 700)
            s.append(caminho(pincelada(r, x, x + r.uniform(600, 1700), y + r.uniform(50, 200), r.uniform(14, 36)), mix(agua(max(y, 0) + 120), agua(max(y - 700, 0)), .5), .7))
        y += r.uniform(200, 270)
    # ---- 1ª tela, a superfície: raios de luz, casco de barco e corais altos
    for x, w, g in ((700, 190, 420), (1300, 110, 260), (1880, 280, 90), (2560, 140, -120), (3050, 220, -330)):
        s.append(caminho(f"M{x} 0H{x + w}L{x + w * 2.8 - g} 3000H{x - w * 1.5 - g}Z", "url(#raio)"))
    s.append(f'<g fill="{mix(agua(300), "#000000", .42)}"><path d="M2380 -40C2420 130 2560 210 2760 214H3080C3260 210 3390 130 3440 -40Z"/><path d="M2820 200H2990L2960 330H2870Z"/></g>')
    s.append(traco("M3330 60C3370 700 3290 1500 3340 2500", mix(agua(900), "#000000", .3), 9))
    viva = lambda c, k: mix(agua(1700), c, k)
    s.append(caminho(f"M-20 2700V1250C160 1220 300 1330 420 1480S640 1760 700 2000S560 2560 -20 2840ZM3860 2800V1500C3700 1480 3560 1600 3480 1760S3300 2050 3330 2300S3520 2640 3860 2800Z", mix(agua(2000), "#000000", .5)))
    for x, y, tipo, t, c in ((130, 1330, "leque", 330, RE["b"]), (380, 1500, "galhos", 520, RE["a"]), (560, 1700, "cerebro", 120, RE["ok"]), (640, 1900, "anemona", 110, RE["b"]),
                             (3720, 1550, "galhos", 520, RE["aviso"]), (3560, 1690, "tubos", 260, RE["a"]), (3400, 2000, "leque", 200, RE["ok"])):
        base, det = viva(c, .5), viva(c, .74)
        s.append({"leque": lambda: leque(r, x, y, t, base, viva(c, .28)), "galhos": lambda: galhos(r, x, y, t, t * .085, base, det), "tubos": lambda: tubos(r, x, y, t, base, viva(c, .2)),
                  "cerebro": lambda: cerebro(r, x, y + 30, t, base, viva(c, .3)), "anemona": lambda: anemona(r, x, y + 20, t, base, det)}[tipo]())
    for i in range(30):
        t = i / 30
        s.append(peixe(900 + t * 1300 + r.uniform(-90, 90), 1500 + math.sin(t * 3.1) * 260 + r.uniform(-120, 120), r.uniform(.45, .75), mix(agua(1500), RE["b"] if i % 6 == 0 else RE["a"], .5), agua(2600), 1, r.randint(-10, 12)))
    # ---- 2ª tela, o azul: baleia passando
    s.append(f'<g transform="translate(1250 2950) rotate(8) scale(2)" fill="{mix(agua(3000), "#000000", .42)}"><path d="M0 60C40 -40 190 -100 380 -96C560 -92 700 -40 800 10C860 38 920 40 970 20C1000 -10 1010 -60 1060 -86C1070 -40 1050 0 1030 30C1070 40 1100 70 1110 120C1060 120 1020 90 985 62C900 100 800 110 700 130C560 160 330 190 170 160C70 140 10 110 0 60Z"/><path d="M330 150C300 230 330 300 420 340C430 270 440 210 430 150Z"/></g>')
    s.append(traco("M1262 3105C1360 3170 1480 3190 1600 3180", mix(agua(3000), RASO, .2), 9))
    s.append(peixe(3000, 3600, 1.5, mix(agua(3500), RE["a"], .3), agua(4300), -1, 6) + peixe(3180, 3710, 1.1, mix(agua(3500), RE["a"], .26), agua(4300), -1, 3))
    # ---- 3ª tela, a penumbra: águas-vivas
    for x, y, q, c, o in ((720, 4700, 170, AB["a"], .5), (1240, 5250, 100, AB["a"], .42), (2950, 5050, 200, AB["a"], .44), (3380, 5700, 100, AB["b"], .34), (460, 5650, 80, AB["b"], .3), (2250, 4550, 80, AB["a"], .36)):
        s.append(agua_viva(AB, r, x, y, q, c, o))
    # ---- 4ª tela, o abismo: a criatura no escuro, à direita; o menu do GRUB fica à esquerda
    preto = FUNDO
    s.append('<g transform="translate(1900 6480) scale(.62)" opacity=".62">' + "".join(caminho(bolha(1290, 800, k, 5 + i, .05), AB["b"], .035) for i, k in enumerate((1150, 860, 620, 430, 280)))
             + "".join(criatura(AB, r, preto, 1290, 800)) + "</g>")
    s.append(caminho(ondas(r, 8270, 60, 520, H), mix(FUNDO, AB["a"], .055)))
    for x, h, w in ((150, 560, 90), (400, 340, 66), (2050, 230, 52), (3650, 260, 70)):
        s.append(caminho(f"M{x - w} 8400C{x - w * .5} {8400 - h * .5} {x - w * .7} {8400 - h * .8} {x - w * .45} {8400 - h}H{x + w * .4}C{x + w * .7} {8400 - h * .7} {x + w * .4} {8400 - h * .4} {x + w} 8400Z", mix(FUNDO, AB["a"], .075)))
        for i in range(4):
            s.append(caminho(bolha(x + i * 18, 8370 - h - i * 90, 40 + i * 22, i + x), AB["a"], .06 - i * .012))
    for _ in range(16):
        s.append(caminho(alga(r, r.choice((r.uniform(0, 700), r.uniform(1700, W))), 8640, r.uniform(120, 330), r.uniform(12, 22)), mix(FUNDO, "#000000", .5)))
    s.append(caminho(ondas(r, 8500, 34, 420, H), mix(FUNDO, "#000000", .55)))
    # neve marinha, mais densa no fundo
    for _ in range(330):
        y = H * (1 - r.random() ** 1.7)
        s.append(f'<circle cx="{n(r.uniform(0, W))}" cy="{n(y)}" r="{n(r.uniform(2, 6))}" fill="{r.choice((AB["a"], AB["b"], "#dde8ee"))}" fill-opacity="{n(r.uniform(.1, .38))}"/>')
    for x, y, h, q in ((1330, 8100, 1500, 14), (2650, 5900, 1300, 14), (980, 4200, 1200, 13), (2450, 2500, 1300, 14)):
        s.append(bolhas(r, x, y, h, q, mix(agua(y - h / 2), "#dde8ee", .55)))
    # tinta escorrendo da superfície
    pingos = [(120, 34, 150), (270, 22, 70), (520, 26, 96), (960, 20, 54), (1240, 30, 120), (1330, 20, 60), (1840, 24, 70), (2160, 32, 150), (2600, 22, 60), (3010, 28, 110), (3480, 34, 210), (3600, 24, 120), (3730, 30, 260)]
    s.append(caminho("M0 -20V40" + gotas(0, W, 40, pingos) + "V-20Z", mix(RASO, RE["a"], .5)))
    return (f'<defs><linearGradient id="raio" x2="0" y2="1"><stop stop-color="#bff3f6" stop-opacity=".13"/><stop offset="1" stop-color="#bff3f6" stop-opacity="0"/></linearGradient></defs>' + "\n".join(s))


def png(svg, larg, alt, destino, caixa=None, fundo=False):
    x, y, w, h = caixa or (0, 0, larg, alt)
    doc = f'<svg xmlns="http://www.w3.org/2000/svg" width="{larg}" height="{alt}" viewBox="{x} {y} {w} {h}">{svg}</svg>'
    destino.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["rsvg-convert", "-o", str(destino)], input=doc.encode(), check=True)
    if fundo:                               # o GRUB só lê PNG de 8 bits sem paleta; sem canal alfa fica menor
        subprocess.run(["convert", str(destino), "-alpha", "off", "-define", "png:color-type=2", "-define", "png:bit-depth=8", str(destino)], check=False)


def grub(cena):
    d = BOOT / "grub/ocean-edition"
    a, b, es = AB["a"], AB["b"], AB["espuma"]
    png(cena, 1920, 1080, d / "fundo.png", (0, 3 * TELA, W, TELA), True)
    # caixas dos itens: nove pedaços; os pingos ficam no canto de baixo para não esticar
    for nome, cor, borda, pinga in (("item", "#12101c", mix("#12101c", a, .45), False), ("sel", b, b, True)):
        c, m, p_ = 26, 8, 26 if pinga else 26
        corpo = f'<path d="{torto(2, 2, 116, 72, (22, 12, 24, 10))}" fill="{cor}" stroke="{borda}" stroke-width="3"/>'
        if pinga:
            corpo += f'<path d="M4 70{gotas(4, 26, 70, [(15, 5, 12)])}V60H4Z" fill="{b}"/><path d="M80 70{gotas(80, 110, 70, [(92, 5.5, 15), (106, 4, 9)])}V60H80Z" fill="{b}"/>'
        cortes = {"nw": (0, 0, 26, 26), "n": (26, 0, 20, 26), "ne": (80, 0, 40, 26), "w": (0, 26, 26, 20), "c": (30, 30, 20, 16), "e": (80, 26, 40, 20), "sw": (0, 46, 26, 54), "s": (30, 46, 20, 54), "se": (80, 46, 40, 54)}
        for lado, (x, y, w, h) in cortes.items():
            png(corpo, w, h, d / f"{nome}_{lado}.png", (x, y, w, h))
    # ícones: desenho próprio, sem logotipo de ninguém
    janela = S.F(S.circ(24, 24, 15)) + S.K("M15.5 17.5Q19 15.6 22.4 15.4V22.6H14.2Q14.4 19.6 15.5 17.5ZM25.6 15.4Q29 15.6 32.5 17.5Q33.6 19.6 33.8 22.6H25.6ZM14.2 25.4H22.4V32.6Q19 32.4 15.5 30.5Q14.4 28.4 14.2 25.4ZM25.6 25.4H33.8Q33.6 28.4 32.5 30.5Q29 32.4 25.6 32.6Z")
    from ocean_icones import ANCORA, TIMAO, VELEIRO, mancha
    for nomes, corpo, cor, sem in (("cachyos marinhaos arch linux gnu-linux", VELEIRO, a, 3), ("windows windows11", janela, RE["a"], 6), ("ferramentas", TIMAO, AB["nevoa"], 8), ("placa efi", ANCORA, AB["nevoa"], 11)):
        for nome in nomes.split():
            corpo_ = corpo.replace('class="f"', f'fill="{AB["abismo"]}"').replace('class="k"', f'fill="{es}"').replace('class="t g"', f'fill="none" stroke="{AB["abismo"]}" stroke-width="3.4"').replace('class="t"', f'fill="none" stroke="{AB["abismo"]}" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"').replace('class="c"', f'fill="none" stroke="{es}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"')
            png(mancha(cor, sem) + corpo_, 56, 56, d / f"icons/{nome}.png", (0, 0, 48, 48))
    for nome, cor in (("barra", "#17141f"), ("cheia", a)):
        corpo = f'<path d="{torto(0, 0, 60, 16, (8, 6, 8, 5))}" fill="{cor}"/>'
        for lado, (x, w) in {"w": (0, 12), "c": (24, 12), "e": (48, 12)}.items():
            png(corpo, w, 16, d / f"{nome}_{lado}.png", (x, 0, w, 16))
    fontes = {"titulo": ("TitanOne", 58), "item": ("Nunito", 25), "dica": ("Nunito", 17)}
    ordem = {"titulo": 1, "item": 2, "dica": 3}      # o terminal do GRUB usa a última fonte carregada: precisa ser a menor
    for apelido, (arq, tam) in fontes.items():
        origem = next(x for x in (RAIZ / "fontes").rglob("*.ttf") if x.stem.replace("-", "").replace("[wght]", "").lower().startswith(arq.lower()))
        if arq == "Nunito":                  # a fonte é variável; o GRUB pegaria o peso mais fino
            from fontTools.ttLib import TTFont
            from fontTools.varLib.instancer import instantiateVariableFont
            origem = Path("/tmp/Nunito-negrito.ttf") if instantiateVariableFont(TTFont(origem), {"wght": 800}).save("/tmp/Nunito-negrito.ttf") is None else origem
        subprocess.run(["grub-mkfont", "-s", str(tam), "-n", f"Ocean {apelido}", "-r", "0x20-0x17f,0x2010-0x2026,0x2190-0x2193", "-o", str(d / f"{ordem[apelido]}-{apelido}.pf2"), str(origem)], check=False)
    (d / "theme.txt").write_text(f"""# Ocean Edition: o abismo. Gerado por geradores/ocean_boot.py
title-text: ""
desktop-image: "fundo.png"
desktop-image-scale-method: "crop"
desktop-color: "{FUNDO}"
# Fonte fixa do próprio GRUB e tela inteira. Uma fonte larga aqui deixa o GRUB sem terminal em telas
# pequenas, e aí ele reinicia ou trava no Enter (o erro só aparece ao sair do menu).
terminal-font: "Unifont Regular 16"
terminal-left: "0"
terminal-top: "0"
terminal-width: "100%"
terminal-height: "100%"
terminal-border: "0"

+ label {{ left = 8% top = 17% width = 46% align = "left" font = "Ocean titulo Regular 58" color = "{es}" text = "Escolha o rumo" }}
+ label {{ left = 8% top = 25% width = 46% align = "left" font = "Ocean item Regular 25" color = "{AB["nevoa"]}" text = "4000 metros abaixo da superfície" }}

+ boot_menu {{
  left = 8%-10
  top = 32%
  width = 42%
  height = 52%
  item_font = "Ocean item Regular 25"
  item_color = "{es}"
  selected_item_color = "{AB["abismo"]}"
  icon_width = 48
  icon_height = 48
  item_height = 40
  item_padding = 10
  item_icon_space = 20
  item_spacing = 68
  item_pixmap_style = "item_*.png"
  selected_item_pixmap_style = "sel_*.png"
  scrollbar = false
}}

+ progress_bar {{
  id = "__timeout__"
  left = 8%
  top = 85%
  width = 34%
  height = 16
  show_text = false
  bar_style = "barra_*.png"
  highlight_style = "cheia_*.png"
}}
+ label {{ id = "__timeout__" left = 8% top = 90% width = 46% align = "left" font = "Ocean dica Regular 17" color = "{es}" text = "Subindo em %d segundos" }}
+ label {{ left = 8% top = 93% width = 60% align = "left" font = "Ocean dica Regular 17" color = "{AB["nevoa"]}" text = "Setas para escolher, Enter para subir" }}
""")


def plymouth(cena):
    d = BOOT / "plymouth/ocean-edition"
    for i in range(4):
        png(cena, 1920, 1080, d / f"mar{i}.png", (0, i * TELA, W, TELA), True)
    a, es, ab = RE["a"], RE["espuma"], RE["abismo"]
    sub = (f'<path d="M16 62C16 34 48 24 96 24H124C170 24 196 40 196 62S170 98 124 98H96C48 98 16 88 16 62Z" fill="{AB["aviso"]}"/><path d="M84 26V6H128V26ZM192 62L226 38V86Z" fill="{AB["aviso"]}"/><path d="M106 6V-8H124" fill="none" stroke="{AB["aviso"]}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>'
           f'<path d="M22 74C40 92 66 98 96 98H124C160 98 184 88 193 74C160 84 60 86 22 74Z" fill="{mix(AB["aviso"], ab, .3)}"/><path d="M40 40C54 32 74 30 96 30" fill="none" stroke="#fff" stroke-opacity=".6" stroke-width="5" stroke-linecap="round"/>'
           + "".join(f'<circle cx="{x}" cy="60" r="13" fill="{ab}"/><circle cx="{x}" cy="60" r="9" fill="{mix(a, "#ffffff", .35)}"/>' for x in (64, 106, 148)))
    png(sub, 244, 132, d / "submarino.png", (4, -16, 230, 124))
    for i, q in enumerate((26, 17, 11)):
        png(f'<circle cx="{q}" cy="{q}" r="{q - 2.5}" fill="none" stroke="#dde8ee" stroke-opacity=".7" stroke-width="3"/><path d="M{q * .5} {q * .9}A{q * .5} {q * .5} 0 0 1 {q} {q * .5}" fill="none" stroke="#dde8ee" stroke-opacity=".8" stroke-width="2.4" stroke-linecap="round"/>', 2 * q, 2 * q, d / f"bolha{i}.png")
    png(f'<path d="{torto(3, 3, 514, 74, (24, 14, 26, 11))}" fill="#0b1118" fill-opacity=".92" stroke="{a}" stroke-width="4"/><path d="M60 76{gotas(60, 460, 76, [(90, 6, 20), (112, 4, 11), (410, 7, 26), (436, 5, 13)])}Z" fill="{a}"/>', 520, 110, d / "caixa.png")
    png(f'<path d="{respingo(20, 20, 11, 8, 4, 1.5)}" fill="{RE["b"]}"/>', 40, 40, d / "pingo.png")
    (d / "ocean-edition.plymouth").write_text("""[Plymouth Theme]
Name=Ocean Edition
Description=Do abismo à superfície
ModuleName=script
Font=Titan One 20
MonospaceFont=Titan One 20

[script]
ImageDir=/usr/share/plymouth/themes/ocean-edition
ScriptFile=/usr/share/plymouth/themes/ocean-edition/ocean-edition.script
""")
    (d / "ocean-edition.script").write_text(r"""// Ocean Edition: sobe do abismo à superfície enquanto o computador liga; ao desligar, desce.
largura = Window.GetWidth(0);
altura = Window.GetHeight(0);
if (largura <= 0) { largura = Window.GetWidth(); altura = Window.GetHeight(); }
Window.SetBackgroundTopColor(0.02, 0.016, 0.035);
Window.SetBackgroundBottomColor(0.02, 0.016, 0.035);
modo = Plymouth.GetMode();
descer = 0;
if (modo == "shutdown" || modo == "reboot") descer = 1;

// Uma tela do mar tem 16:9; em monitores de outro formato ela cresce até cobrir tudo.
telaL = largura; telaA = Math.Int(largura * 9 / 16);
if (telaA < altura) { telaA = altura; telaL = Math.Int(altura * 16 / 9); }
curso = 4 * telaA - altura;             // quanto a câmera anda
escala = altura / 1080;

for (i = 0; i < 4; i++) {
  parte[i].pronta = 0;
  parte[i].sprite = Sprite();
  parte[i].sprite.SetZ(-100);
}
// Só as telas à vista ficam na memória
fun mostrar(topo) {
  for (i = 0; i < 4; i++) {
    y = Math.Int(i * telaA - topo);
    if (y < altura + 40 && y > 0 - telaA - 40) {
      if (parte[i].pronta == 0) {
        im = Image("mar" + i + ".png");
        if (im.GetWidth() != telaL || im.GetHeight() != telaA) im = im.Scale(telaL, telaA + 1);
        parte[i].sprite.SetImage(im);
        parte[i].pronta = 1;
        im = 0;
      }
      parte[i].sprite.SetPosition(Math.Int((largura - telaL) / 2), y, -100);
      parte[i].sprite.SetOpacity(1);
    } else {
      if (parte[i].pronta == 1) { parte[i].sprite.SetOpacity(0); }
    }
  }
}

sub.imagem = Image("submarino.png");
sub.imagem = sub.imagem.Scale(sub.imagem.GetWidth() * escala, sub.imagem.GetHeight() * escala);
sub.sprite = Sprite(sub.imagem);
sub.sprite.SetZ(20);

for (i = 0; i < 3; i++) {
  bolhas[i] = Image("bolha" + i + ".png");
  bolhas[i] = bolhas[i].Scale(bolhas[i].GetWidth() * escala, bolhas[i].GetHeight() * escala);
}
QUANTAS = 12;
for (i = 0; i < QUANTAS; i++) {
  b[i].sprite = Sprite(bolhas[i % 3]);
  b[i].x = 0.12 + Math.Random() * 0.76;
  b[i].y = Math.Random();
  b[i].v = 0.0016 + Math.Random() * 0.0026;
  b[i].fase = Math.Random() * 6.28;
  b[i].sprite.SetZ(10);
}

metros.sprite = Sprite(); metros.sprite.SetZ(30); metros.valor = -1;
legenda.sprite = Sprite(); legenda.sprite.SetZ(30);
fun fonte(t) { return "Titan One " + Math.Int(t * escala); }
fun texto_legenda(t) {
  im = Image.Text(t, 0.87, 0.91, 0.93, 1, fonte(15));
  legenda.sprite.SetImage(im);
  legenda.sprite.SetPosition(Math.Int(largura / 2 - im.GetWidth() / 2), Math.Int(altura * 0.905), 30);
}
if (descer) texto_legenda("Voltando para o fundo"); else texto_legenda("Subindo");

quadro = 0; falta = 1; andar = 0; alvo = 0; progresso = 0; pedindo = 0; fim = 0;
fun passo() {
  quadro++;
  t = quadro / 50;
  // a subida anda sozinha e nunca fica atrás do progresso real; perto do topo espera o sistema
  if (descer) falta *= 0.991; else falta *= 0.9964;
  if (descer) alvo = 1 - falta; else alvo = 0.94 * (1 - falta);
  if (progresso > alvo) alvo = progresso;
  if (fim) alvo = 1;
  if (pedindo && descer == 0) alvo = andar;       // senha do disco: para e espera
  andar += (alvo - andar) * 0.05;
  if (fim) andar += (1 - andar) * 0.09;
  p = andar;
  if (descer) p = 1 - andar;
  mostrar(curso * (1 - p));

  sx = largura / 2 - sub.imagem.GetWidth() / 2 + Math.Sin(t * 0.9) * 16 * escala;
  sy = altura * 0.52 + Math.Sin(t * 1.7) * 11 * escala;
  sub.sprite.SetPosition(Math.Int(sx), Math.Int(sy), 20);

  for (i = 0; i < QUANTAS; i++) {
    b[i].y -= b[i].v;
    if (b[i].y < -0.06) { b[i].y = 1.05; b[i].x = 0.12 + Math.Random() * 0.76; }
    b[i].sprite.SetPosition(Math.Int(b[i].x * largura + Math.Sin(t * 1.6 + b[i].fase) * 14 * escala), Math.Int(b[i].y * altura), 10);
  }
  if (quadro % 3 == 1) {
    v = Math.Int((1 - p) * 400) * 10;
    if (v != metros.valor) {
      metros.valor = v;
      im = Image.Text(v + " m", 0.87, 0.91, 0.93, 1, fonte(38));
      metros.sprite.SetImage(im);
      metros.sprite.SetPosition(Math.Int(largura / 2 - im.GetWidth() / 2), Math.Int(altura * 0.835), 30);
    }
  }
}
Plymouth.SetRefreshFunction(passo);

fun ao_progredir(tempo, quanto) { if (descer == 0) progresso = quanto * 0.96; }
Plymouth.SetBootProgressFunction(ao_progredir);

// ---- senha do disco e perguntas
caixa.imagem = Image("caixa.png");
caixa.imagem = caixa.imagem.Scale(caixa.imagem.GetWidth() * escala, caixa.imagem.GetHeight() * escala);
caixa.sprite = Sprite(caixa.imagem); caixa.sprite.SetOpacity(0);
caixa.sprite.SetPosition(Math.Int(largura / 2 - caixa.imagem.GetWidth() / 2), Math.Int(altura * 0.36), 50);
pingo = Image("pingo.png"); pingo = pingo.Scale(pingo.GetWidth() * escala, pingo.GetHeight() * escala);
pergunta.sprite = Sprite(); pergunta.sprite.SetZ(51);
resposta.sprite = Sprite(); resposta.sprite.SetZ(52);
MAX = 14;
for (i = 0; i < MAX; i++) {
  pontos[i] = Sprite(pingo); pontos[i].SetOpacity(0);
  pontos[i].SetPosition(Math.Int(caixa.sprite.GetX() + (22 + i * 34) * escala), Math.Int(altura * 0.36 + 20 * escala), 52);
}
fun perguntar(t) {
  pedindo = 1;
  caixa.sprite.SetOpacity(1);
  im = Image.Text(t, 0.87, 0.91, 0.93, 1, fonte(17));
  pergunta.sprite.SetImage(im); pergunta.sprite.SetOpacity(1);
  pergunta.sprite.SetPosition(Math.Int(largura / 2 - im.GetWidth() / 2), Math.Int(altura * 0.36 - im.GetHeight() - 16 * escala), 51);
}
fun ao_pedir_senha(t, letras) {
  perguntar("Senha para abrir o disco");
  resposta.sprite.SetOpacity(0);
  for (i = 0; i < MAX; i++) { if (i < letras) pontos[i].SetOpacity(1); else pontos[i].SetOpacity(0); }
}
fun ao_perguntar(t, dito) {
  perguntar(t);
  im = Image.Text(dito, 0.87, 0.91, 0.93, 1, fonte(17));
  resposta.sprite.SetImage(im); resposta.sprite.SetOpacity(1);
  resposta.sprite.SetPosition(Math.Int(caixa.sprite.GetX() + 26 * escala), Math.Int(altura * 0.36 + 24 * escala), 52);
}
fun ao_normalizar() {
  pedindo = 0;
  caixa.sprite.SetOpacity(0); pergunta.sprite.SetOpacity(0); resposta.sprite.SetOpacity(0);
  for (i = 0; i < MAX; i++) pontos[i].SetOpacity(0);
}
Plymouth.SetDisplayPasswordFunction(ao_pedir_senha);
Plymouth.SetDisplayQuestionFunction(ao_perguntar);
Plymouth.SetDisplayNormalFunction(ao_normalizar);
fun ao_avisar(t) { texto_legenda(t); }
Plymouth.SetMessageFunction(ao_avisar);
fun ao_sair() { fim = 1; if (descer == 0) { andar = 1; mostrar(0); } }
Plymouth.SetQuitFunction(ao_sair);
""")


def sddm(cena):
    png(cena, 3840, 2160, BOOT / "sddm/ocean-edition/fundo.png", (0, 0, W, TELA), True)


if __name__ == "__main__":
    c = coluna()
    grub(c)
    plymouth(c)
    sddm(c)
    print("Boot pronto em", BOOT)
