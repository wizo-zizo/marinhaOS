#!/usr/bin/env python3
"""Lançador (Rofi): um tema por paleta, com a mesma barra de tinta das janelas, e os cartões da troca de tema."""
from ocean_edition import DATA, PALETAS, mix, paleta
from tinta import bolha, gotas, respingo

LARG = 820


def rasi(p, pasta):
    a, ab, fu, es = p["a"], p["abismo"], p["fundo"], p["espuma"]
    linha = mix(p["meio"], es, .2)
    return f"""/* Ocean Edition: gerado por ocean_rofi.py */
* {{ background-color: transparent; text-color: {es}; font: "Nunito Bold 11"; margin: 0; padding: 0; spacing: 0; border: 0;
     abismo: {ab}; fundo: {fu}; meio: {p["meio"]}; molhado: {p["molhado"]}; espuma: {es}; nevoa: {p["nevoa"]}; tinta: {a}; tinta2: {p["b"]}; linha: {linha}; }}
window {{ width: {LARG}px; height: 614px; location: center; anchor: center; transparency: "real"; border-radius: 22px 28px 12px 9px; }}
mainbox {{ background-color: @fundo; border: 3px; border-color: @tinta; border-radius: 22px 28px 12px 9px; children: [ topo, miolo, message, textbox-dica ]; }}
topo {{ expand: false; orientation: vertical; children: [ inputbar, abas ]; padding: 14px 18px 30px 18px; spacing: 12px; background-image: url("{pasta}/topo.svg", none); }}
inputbar {{ children: [ textbox-lupa, entry ]; background-color: @abismo; border-radius: 15px 10px 16px 9px; padding: 11px 16px; spacing: 10px; }}
textbox-lupa {{ expand: false; str: "Procurar"; text-color: @tinta; font: "Titan One 13"; vertical-align: 0.5; }}
entry {{ placeholder: "digite o nome…"; placeholder-color: @nevoa; vertical-align: 0.5; font: "Nunito Bold 13"; cursor: text; cursor-color: @tinta; cursor-width: 3px; }}
abas {{ orientation: horizontal; expand: false; spacing: 8px; children: [ button-programas, button-temas, button-fundos ]; }}
button-programas, button-temas, button-fundos {{ expand: true; padding: 8px 12px; border: 2px; border-color: @abismo; border-radius: 13px 7px 14px 6px; text-color: @abismo; font: "Nunito Black 11"; horizontal-align: 0.5; cursor: pointer; }}
button-programas {{ content: "Programas"; action: "kb-custom-1"; }}
button-temas {{ content: "Temas"; action: "kb-custom-2"; }}
button-fundos {{ content: "Papel de parede"; action: "kb-custom-3"; }}
listview {{ lines: 7; columns: 2; fixed-height: true; fixed-columns: true; cycle: false; scrollbar: true; spacing: 6px; flow: horizontal; }}
miolo {{ orientation: vertical; children: [ listview ]; padding: 4px 14px 8px 18px; }}
scrollbar {{ handle-width: 9px; handle-color: @linha; background-color: @abismo; border-radius: 6px; margin: 0 0 0 8px; }}
element {{ orientation: horizontal; spacing: 12px; padding: 7px 12px; border: 2px; border-color: transparent; border-radius: 14px 7px 15px 6px; cursor: pointer; }}
element selected {{ background-color: @tinta; background-image: url("{pasta}/listras.svg", none); text-color: @abismo; border-color: @abismo; border-radius: 7px 15px 6px 14px; }}
element-icon {{ size: 34px; background-color: transparent; vertical-align: 0.5; cursor: inherit; }}
element-text {{ vertical-align: 0.5; text-color: inherit; highlight: bold underline; cursor: inherit; }}
message {{ padding: 0 20px 10px 20px; }}
textbox {{ text-color: @nevoa; }}
textbox-dica {{ expand: false; padding: 8px 20px 12px 20px; text-color: @nevoa; font: "Nunito Bold 9"; str: "Setas para andar  ·  Enter para abrir  ·  Esc para fechar"; }}
error-message {{ padding: 18px; }}
"""


def topo(p):
    """A tinta do alto da janela, com pingos e dois respingos apagados."""
    alt = 190      # sobra transparente, para a imagem não repetir se a fonte for maior
    y = 122
    d = f"M0 0V{y}" + gotas(0, LARG, y, [(34, 9, 12), (62, 6, 17), (150, 7, 7), (238, 10, 16), (268, 6, 8), (396, 6, 7), (470, 9, 18), (500, 8, 10), (528, 5, 14), (640, 7, 8), (742, 9, 17), (772, 6, 9)]) + "V0Z"
    marca = "".join(f'<path d="{respingo(x, yy, r, 9, s, 1.6)}"/>' for x, yy, r, s in ((716, 26, 13, 4), (96, 92, 11, 8), (430, 66, 9, 12)))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{LARG}" height="{alt}" viewBox="0 0 {LARG} {alt}"><path d="{d}" fill="{p["a"]}"/>'
            f'<g fill="{mix(p["a"], p["abismo"], .14)}">{marca}</g></svg>')


def listras(p, w=820, h=230, passo=44):
    """Bloco de tinta com faixas de barra de carregamento, atrás do item escolhido."""
    d = "".join(f"M{x} {h}L{x + h} 0H{x + h + passo / 2}L{x + passo / 2} {h}Z" for x in range(-h - passo, w + passo, passo))
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}"><path fill="{p["a"]}" d="M0 0H{w}V{h}H0Z"/><path fill="{mix(p["a"], "#ffffff", .22)}" d="{d}"/></svg>'


def cartao(p):
    """Miniatura da paleta: um mar, uma janela e as duas tintas."""
    a, b, ab, fu, es = p["a"], p["b"], p["abismo"], p["fundo"], p["espuma"]
    barra = "M96 52a12 12 0 0 1 12 -12H288a16 16 0 0 1 16 16V72" + "L304 72L96 72Z"
    pingos = "M96 71" + gotas(96, 304, 71, [(116, 6, 9), (134, 4, 14), (190, 5, 6), (236, 7, 13), (282, 5, 8)]) + "Z"
    linhas = "".join(f'<rect x="116" y="{y}" width="{w}" height="8" rx="4" fill="{c}"/>' for y, w, c in ((100, 92, es), (116, 132, p["nevoa"]), (132, 74, p["nevoa"])))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="800" height="450" viewBox="0 0 400 225"><defs><clipPath id="c"><rect width="400" height="225" rx="18"/></clipPath></defs>'
            f'<g clip-path="url(#c)"><rect width="400" height="225" fill="{mix(ab, a, .12)}"/><path d="M0 128C60 104 110 150 180 126S320 100 400 130V225H0Z" fill="{mix(ab, a, .3)}"/>'
            f'<path d="M0 168C70 146 130 188 210 164S340 150 400 172V225H0Z" fill="{mix(ab, a, .5)}"/><path d="{respingo(62, 66, 27, 9, 6, 1.6)}" fill="{b}"/>'
            f'<rect x="96" y="40" width="208" height="124" rx="13" fill="{fu}" stroke="{a}" stroke-width="4"/><path d="{barra}" fill="{a}"/><path d="{pingos}" fill="{a}"/>{linhas}'
            f'<path d="{bolha(284, 55, 8, 3)}" fill="{b}"/><path d="{bolha(262, 55, 8, 5)}" fill="{es}"/>'
            f'<rect x="222" y="134" width="64" height="20" rx="9" fill="{a}"/><path d="{respingo(338, 170, 23, 9, 9, 1.6)}" fill="{a}"/><rect y="207" width="400" height="18" fill="{ab}"/><rect y="205" width="400" height="3" fill="{a}"/></g></svg>')


def gerar():
    for chave in PALETAS:
        p = paleta(chave)
        pasta = DATA / "ocean-edition/rofi" / chave.lower()
        pasta.mkdir(parents=True, exist_ok=True)
        (pasta / "tema.rasi").write_text(rasi(p, pasta).replace("; ", ";\n  ").replace("{ ", "{\n  "))      # o Rofi só aceita um texto entre aspas por linha
        (pasta / "topo.svg").write_text(topo(p))
        (pasta / "cartao.svg").write_text(cartao(p))
        (pasta / "listras.svg").write_text(listras(p))
    print("Lançador pronto")


if __name__ == "__main__":
    gerar()
