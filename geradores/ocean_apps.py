#!/usr/bin/env python3
"""Estilo dos apps Qt (Kvantum): parte de um tema que vem com o pacote, repinta e troca as peças principais."""
import colorsys
import configparser
import re
import shutil
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from ocean_edition import CONFIG, DATA, PALETAS, mix, paleta, rgb
from tinta import bolha

NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", NS)
ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")
RAIZ, BASES = Path("/usr/share/Kvantum"), ["KvArcDark", "KvAdaptaDark", "KvGnomeDark", "KvDark"]


def tema_base():
    for nome in BASES:
        if (RAIZ / nome / f"{nome}.svg").is_file() and (RAIZ / nome / f"{nome}.kvconfig").is_file():
            return RAIZ / nome
    return None


def tradutor(p):
    """Leva cinzas para o mar e cores vivas para as tintas."""
    escala = [(0, p["abismo"]), (.16, p["abismo"]), (.26, p["fundo"]), (.36, p["meio"]),
              (.5, p["recife"]), (.72, p["nevoa"]), (1.01, p["espuma"])]

    def traduz(cor):
        cor = {"white": "#ffffff", "black": "#000000"}.get(cor.lower(), cor)
        if len(cor) == 4:
            cor = "#" + "".join(c * 2 for c in cor[1:])
        alfa = ""
        if len(cor) == 9:
            alfa, cor = cor[1:3], "#" + cor[3:]
        r, g, b = (v / 255 for v in rgb(cor))
        nova = p["espuma"]
        if max(r, g, b) - min(r, g, b) >= .25:
            h = colorsys.rgb_to_hsv(r, g, b)[0] * 360
            nova = (p["erro"] if h < 18 or h >= 335 else p["aviso"] if h < 70 else
                    p["ok"] if h < 165 else p["a"])
        else:
            luz = .299 * r + .587 * g + .114 * b
            for (l0, c0), (l1, c1) in zip(escala, escala[1:]):
                if luz <= l1:
                    nova = mix(c0, c1, (luz - l0) / (l1 - l0))
                    break
        return "#" + alfa + nova[1:]
    return traduz


def canto(w, h, t, raio, cor, anel):
    rx, ry = raio
    s = f'<path fill="{anel if t else cor}" d="M0 {h}V{ry}A{rx} {ry} 0 0 1 {rx} 0H{w}V{h}Z"/>'
    if t:
        s += (f'<path fill="{cor}" d="M{t} {h}V{ry}A{max(rx - t, .1)} {max(ry - t, .1)} 0 0 1 {rx} {t}H{w}V{h}Z"/>')
    return s


def quadro(nome, estado, w, h, t, raios, cor, anel):
    """Interior, quatro lados e quatro cantos diferentes entre si."""
    ident = f"{nome}-{estado}"
    topo = f'<rect width="20" height="{h}" fill="{cor}"/>'
    lado = f'<rect width="{w}" height="20" fill="{cor}"/>'
    if t:
        topo += f'<rect width="20" height="{t}" fill="{anel}"/>'
        lado += f'<rect width="{t}" height="20" fill="{anel}"/>'
    c = [canto(w, h, t, r, cor, anel) for r in raios]
    partes = {
        "": ("", f'<rect width="20" height="20" fill="{cor}"/>'),
        "-top": ("", topo), "-bottom": (f"translate(0 {h}) scale(1 -1)", topo),
        "-left": ("", lado), "-right": (f"translate({w} 0) scale(-1 1)", lado),
        "-topleft": ("", c[0]), "-topright": (f"translate({w} 0) scale(-1 1)", c[1]),
        "-bottomright": (f"translate({w} {h}) scale(-1 -1)", c[2]),
        "-bottomleft": (f"translate(0 {h}) scale(1 -1)", c[3])}
    return "".join(f'<g id="{ident}{suf}"><g transform="{tr or "scale(1)"}">{corpo}</g></g>'
                   for suf, (tr, corpo) in partes.items())


def familias(p):
    ab, fu, me, re_, es = (p[k] for k in ("abismo", "fundo", "meio", "recife", "espuma"))
    a, b, borda, mo = p["a"], p["b"], mix(p["recife"], p["a"], .12), p["molhado"]
    apagado = mix(fu, re_, .35)
    # nome: (largura, altura, contorno, cantos se/sd/id/ie, {estado: (cor, contorno)})
    return {
        "oebotao": (17, 13, 3, [(17, 13), (9, 8), (15, 13), (7, 6)], {
            "normal": (me, borda), "focused": (mix(me, a, .16), a), "pressed": (a, a), "toggled": (mo, a),
            "disabled": (fu, apagado)}),
        "oeferramenta": (9, 7, 2, [(9, 7), (5, 5), (8, 6), (5, 7)], {
            "normal": (me, borda), "focused": (mix(me, a, .16), a), "pressed": (a, a), "toggled": (mo, a),
            "disabled": (fu, apagado)}),
        "oecampo": (11, 8, 3, [(9, 8), (11, 8), (7, 7), (11, 8)], {
            "normal": (ab, re_), "focused": (ab, a), "disabled": (fu, apagado)}),
        "oelista": (11, 9, 3, [(11, 9), (7, 6), (11, 9), (8, 8)], {
            "normal": (me, borda), "focused": (re_, a), "pressed": (re_, a), "toggled": (re_, a),
            "disabled": (fu, apagado)}),
        "oeitem": (8, 5, 0, [(8, 5), (4, 4), (8, 5), (5, 4)], {
            "normal": (fu, fu), "focused": (me, me), "pressed": (mo, mo), "toggled": (mo, mo)}),
        "oemenuitem": (8, 5, 0, [(8, 5), (4, 4), (8, 5), (5, 4)], {
            "normal": (fu, fu), "focused": (mo, mo), "pressed": (mo, mo), "toggled": (mo, mo)}),
        "oeaba": (13, 9, 0, [(13, 9), (7, 7), (2, 2), (2, 2)], {
            "normal": (mix(fu, me, .5), fu), "focused": (me, me), "pressed": (mo, mo), "toggled": (mo, mo)}),
        "oetrilho": (9, 8, 3, [(9, 8), (6, 7), (9, 7), (6, 8)], {"normal": (ab, re_)}),
        "oetinta": (6, 5, 0, [(6, 5), (3, 4), (6, 5), (4, 3)], {"normal": (a, a), "disabled": (re_, re_)}),
        "oerolagem": (5, 5, 0, [(5, 5), (4, 5), (5, 4), (4, 4)], {
            "normal": (re_, re_), "focused": (a, a), "pressed": (es, es)}),
        "oemenu": (14, 11, 3, [(14, 11), (8, 8), (14, 11), (9, 7)], {"normal": (fu, mix(re_, a, .55))}),
        "oedica": (10, 10, 2, [(10, 9), (5, 5), (9, 10), (6, 6)], {"normal": (ab, mix(re_, a, .4))}),
        "oegrupo": (12, 10, 2, [(12, 10), (7, 7), (12, 9), (8, 8)], {"normal": (fu, re_)}),
        "oecabecalho": (6, 5, 0, [(1, 1)] * 4, {
            "normal": (me, me), "focused": (re_, re_), "pressed": (mo, mo), "toggled": (mo, mo)}),
        "oeranhura": (4, 4, 0, [(4, 4), (3, 4), (4, 3), (3, 3)], {"normal": (re_, re_), "toggled": (a, a)}),
    }


def marca(ident, p):
    """Caixa de seleção ou opção, no estado indicado pelo nome."""
    ativo = "focused" in ident or "pressed" in ident
    marcado = "checked" in ident or "tristate" in ident
    cor = p["a"] if marcado else p["abismo"]
    anel = (p["espuma"] if marcado else p["a"]) if ativo else (p["a"] if marcado else p["nevoa"])
    if "disabled" in ident:
        cor, anel = (p["recife"], p["recife"]) if marcado else (p["fundo"], p["recife"])
    t = p["abismo"]
    if "radio" in ident:
        s = f'<path d="{bolha(10, 10, 10.2, 3, .05)}" fill="{anel}"/><path d="{bolha(10, 10, 7.6, 3, .05)}" fill="{cor}"/>'
        return s + (f'<path d="{bolha(10, 10, 3.9, 5)}" fill="{t}"/>' if marcado else "")
    s = (f'<path fill="{anel}" d="M0 8A8 8 0 0 1 8 0H14A6 6 0 0 1 20 6V12A8 8 0 0 1 12 20H5A5 5 0 0 1 0 15Z"/>'
         f'<path fill="{cor}" d="M2.5 8A5.5 5.5 0 0 1 8 2.5H14A3.5 3.5 0 0 1 17.5 6V12'
         f'A5.5 5.5 0 0 1 12 17.5H5A2.5 2.5 0 0 1 2.5 15Z"/>')
    if marcado:
        d = "M5 10C7 7 8 7 10 10S13 13 15 10" if "tristate" in ident else "M5.2 10.4L8.8 14L14.8 6.4"
        s += (f'<path d="{d}" fill="none" stroke="{t}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')
    return s


def seta(lado):
    return {"down": 0, "up": 180, "left": 90, "right": -90}[lado]


def fazer_svg(base, p):
    traduz = tradutor(p)
    texto = (base / f"{base.name}.svg").read_text(encoding="utf-8")
    texto = re.sub(
        r'((?:fill|stroke|stop-color|flood-color|color)\s*[:=]\s*["\']?)(#[0-9a-fA-F]{6}|#[0-9a-fA-F]{3}|white|black)\b',
        lambda m: m[1] + traduz(m[2]), texto)
    raiz = ET.fromstring(texto)
    for el in list(raiz.iter()):
        ident = el.get("id") or ""
        if re.search(r"checkbox|radio", ident) and re.search(r"normal|focused|pressed|disabled", ident):
            el.clear()
            el.tag = f"{{{NS}}}g"
            el.set("id", ident)
            el.extend(ET.fromstring(f'<g xmlns="{NS}">{marca(ident, p)}</g>'))
    novos = "".join(quadro(nome, estado, w, h, t, raios, cor, anel)
                    for nome, (w, h, t, raios, estados) in familias(p).items()
                    for estado, (cor, anel) in estados.items())
    for estado, cor, anel in (("normal", p["a"], p["abismo"]), ("focused", p["b"], p["espuma"]),
                              ("pressed", p["espuma"], p["a"]), ("disabled", p["recife"], p["fundo"])):
        novos += (f'<g id="oecursor-{estado}"><path d="{bolha(12, 12, 12, 4)}" fill="{anel}"/>'
                  f'<path d="{bolha(12, 12, 9.2, 4)}" fill="{cor}"/></g>')
    # setas gordinhas, na cor do texto de cada estado
    for estado, cor in (("normal", p["espuma"]), ("focused", p["a"]), ("pressed", p["abismo"]),
                        ("toggled", p["a"]), ("disabled", p["recife"])):
        for lado in ("down", "up", "left", "right"):
            for pre, c in (("oeseta", cor), ("flat-oeseta", p["a"] if estado != "disabled" else p["recife"]),
                           ("oesetaclara", p["espuma"] if estado == "normal" else p["a"] if estado != "disabled" else p["recife"])):
                novos += (f'<g id="{pre}-{lado}-{estado}"><rect width="12" height="12" fill="#000000" fill-opacity="0"/>'
                          f'<path transform="rotate({seta(lado)} 6 6)" d="M2.6 4.4L6 7.9L9.4 4.4" fill="none" stroke="{c}" '
                          f'stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></g>')
        for lado, d in (("plus", "M6 2.4V9.6M2.4 6H9.6"), ("minus", "M2.4 6H9.6")):
            c = p["espuma"] if estado == "normal" else p["a"] if estado != "disabled" else p["recife"]
            novos += (f'<g id="oesetaclara-{lado}-{estado}"><rect width="12" height="12" fill="#000000" fill-opacity="0"/>'
                      f'<path d="{d}" fill="none" stroke="{c}" stroke-width="2.6" stroke-linecap="round"/></g>')
    raiz.extend(ET.fromstring(f'<g xmlns="{NS}">{novos}</g>'))
    return ET.tostring(raiz, encoding="unicode")


def fazer_config(base, p, nome):
    cfg = configparser.ConfigParser(interpolation=None, strict=False, allow_no_value=True, delimiters=("=",))
    cfg.optionxform = str
    cfg.read(base / f"{base.name}.kvconfig", encoding="utf-8")

    def completar(sec, vistos=()):      # copia as heranças, para mudar o botão sem afetar o resto
        pai = cfg[sec].get("inherits")
        if pai and pai in cfg and pai not in vistos:
            completar(pai, vistos + (sec,))
            for k, v in cfg[pai].items():
                if k not in cfg[sec]:
                    cfg[sec][k] = v
    for sec in cfg.sections():
        completar(sec)

    traduz = tradutor(p)
    cor = re.compile(r"#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3})|white|black")
    for sec in cfg.sections():
        for k, v in cfg[sec].items():
            if v and cor.fullmatch(v.strip()):
                cfg[sec][k] = traduz(v.strip())

    def ajustar(sec, valores):
        if sec not in cfg:
            cfg.add_section(sec)
        for k, v in valores.items():
            cfg[sec][k] = str(v)

    ajustar("%General", {
        "author": "Ocean Edition", "comment": f"Ocean Edition - {nome}",
        "check_size": 20, "scroll_width": 14, "scroll_min_extent": 40, "scroll_arrows": "false",
        "slider_width": 8, "slider_handle_width": 24, "slider_handle_length": 24, "tickless_slider_handle_size": 24,
        "translucent_windows": "false", "blurring": "false", "popup_blurring": "false", "composite": "true",
        "menu_shadow_depth": 0, "tooltip_shadow_depth": 0, "menu_blur_radius": 0, "tooltip_blur_radius": 0,
        "inline_spin_indicators": "true", "vertical_spin_indicators": "false", "spread_progressbar": "false",
        "progressbar_thickness": 20, "left_tabs": "true", "joined_inactive_tabs": "false", "attach_active_tab": "false",
        "group_toolbar_buttons": "false", "toolbar_item_spacing": 2, "spread_menuitems": "false",
        "layout_spacing": 6, "layout_margin": 9, "transient_scrollbar": "false", "groupbox_top_label": "true",
        "scrollable_menu": "true", "fill_rubberband": "false", "bold_active_tab": "true"})
    claro, escuro = p["espuma"], p["abismo"]
    ajustar("GeneralColors", {
        "window.color": p["fundo"], "base.color": escuro, "alt.base.color": mix(escuro, p["fundo"], .45),
        "button.color": p["meio"], "light.color": p["recife"], "mid.light.color": p["meio"],
        "dark.color": escuro, "mid.color": mix(escuro, p["fundo"]),
        "highlight.color": p["molhado"], "inactive.highlight.color": p["meio"],
        "text.color": claro, "window.text.color": claro, "button.text.color": claro, "tooltip.text.color": claro,
        "disabled.text.color": mix(p["recife"], p["nevoa"], .45), "highlight.text.color": claro,
        "progress.indicator.text.color": escuro, "link.color": p["a"], "link.visited.color": p["nevoa"]})

    medidas = familias(p)
    # seção: (peça, texto normal, com mouse, clicado, ativo, seta)
    for sec, (peca, *textos, ind) in {
        "PanelButtonCommand": ("oebotao", claro, claro, escuro, claro, "oeseta"),
        "PanelButtonTool": ("oeferramenta", claro, claro, escuro, claro, "oeseta"),
        "LineEdit": ("oecampo", claro, claro, claro, claro, None),
        "ComboBox": ("oelista", claro, claro, claro, claro, "oesetaclara-down"),
        "Menu": ("oemenu", claro, claro, claro, claro, None),
        "ToolTip": ("oedica", claro, claro, claro, claro, None),
        "GroupBox": ("oegrupo", claro, claro, claro, claro, None),
        "MenuItem": ("oemenuitem", claro, claro, claro, claro, None),
        "MenuBarItem": ("oemenuitem", claro, claro, claro, claro, None),
        "ItemView": ("oeitem", claro, claro, claro, claro, None),
        "HeaderSection": ("oecabecalho", claro, claro, claro, claro, "oesetaclara"),
        "Tab": ("oeaba", p["nevoa"], claro, claro, claro, None),
        "Progressbar": ("oetrilho", claro, claro, claro, claro, None),
        "ProgressbarContents": ("oetinta", escuro, escuro, escuro, escuro, None),
        "ScrollbarSlider": ("oerolagem", claro, claro, claro, claro, None),
        "Slider": ("oeranhura", claro, claro, claro, claro, None),
    }.items():
        w, h, *_ = medidas[peca]
        ajustar(sec, {"frame": "true", "interior": "true", "frame.element": peca, "interior.element": peca,
                      "frame.left": w, "frame.right": w, "frame.top": h, "frame.bottom": h, "frame.expansion": 0})
        for k in list(cfg[sec]):
            if "expandedElement" in k or "patternsize" in k or k.endswith("inactive.color") or k.startswith("text.shadow"):
                cfg.remove_option(sec, k)
        for estado, c in zip(("normal", "focus", "press", "toggle"), textos):
            cfg[sec][f"text.{estado}.color"] = c
        if ind:
            ajustar(sec, {"indicator.element": ind, "indicator.size": 12})
    for sec in cfg.sections():      # nenhum texto fica com cor herdada do tema de origem
        if sec not in ("%General", "GeneralColors", "Hacks", "ProgressbarContents") and "text.normal.color" in cfg[sec]:
            cfg[sec]["text.normal.color"] = claro
    for sec in ("CheckBox", "RadioButton"):
        ajustar(sec, {"text.normal.color": claro, "text.focus.color": p["a"], "text.press.color": claro,
                      "text.toggle.color": claro, "text.bold": "false"})
    ajustar("PanelButtonCommand", {"text.margin.left": 4, "text.margin.right": 4, "text.margin.top": 0,
                                   "text.margin.bottom": 0, "text.bold": "true", "min_height": "+0.4font"})
    ajustar("Tab", {"text.margin.left": 4, "text.margin.right": 4, "text.margin.top": 1, "text.margin.bottom": 1})
    ajustar("MenuItem", {"text.margin.left": 4, "text.margin.right": 4, "text.margin.top": 2, "text.margin.bottom": 2,
                         "indicator.element": "oeseta"})
    ajustar("ItemView", {"text.margin.left": 2, "text.margin.right": 2})
    ajustar("GroupBox", {"text.bold": "true"})
    ajustar("ToolTip", {"text.margin.left": 4, "text.margin.right": 4, "text.margin.top": 2, "text.margin.bottom": 2})
    ajustar("IndicatorSpinBox", {"indicator.element": "oesetaclara", "indicator.size": 12})
    ajustar("DropDownButton", {"indicator.element": "oesetaclara-down", "indicator.size": 12})
    ajustar("ScrollbarGroove", {"frame": "false", "interior": "false"})
    ajustar("SliderCursor", {"frame": "false", "interior": "true", "interior.element": "oecursor"})
    for sec in ("Toolbar", "MenuBar"):
        ajustar(sec, {"frame": "false", "interior": "false", "text.normal.color": claro, "text.focus.color": p["a"],
                      "text.press.color": claro, "text.toggle.color": claro})
    return cfg


def gerar():
    base = tema_base()
    if base is None:
        sys.exit("O pacote kvantum não está instalado. Rode: sudo pacman -S --needed kvantum")
    for chave, (nome, _) in PALETAS.items():
        p, ident = paleta(chave), f"OceanEdition{chave}"
        pasta = CONFIG / "Kvantum" / ident
        pasta.mkdir(parents=True, exist_ok=True)
        (pasta / f"{ident}.svg").write_text(fazer_svg(base, p), encoding="utf-8")
        with (pasta / f"{ident}.kvconfig").open("w", encoding="utf-8") as f:
            fazer_config(base, p, nome).write(f, space_around_delimiters=False)
        cores = DATA / "color-schemes" / f"{ident}.colors"
        if cores.is_file():
            shutil.copy(cores, pasta)
    print("Estilo dos apps pronto (base:", base.name + ")")


if __name__ == "__main__":
    gerar()
