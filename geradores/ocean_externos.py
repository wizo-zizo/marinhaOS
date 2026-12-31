#!/usr/bin/env python3
"""Programas que não são do KDE: GTK 3 e 4, Firefox e navegadores baseados no Chromium.

GTK desenha a própria barra de título, então aqui ela ganha a tinta por CSS.
Os navegadores passam a usar a moldura do sistema, que já é a nossa.
"""
import json
import subprocess
import sys
from pathlib import Path
from ocean_edition import CONFIG, DATA, HOME, PALETAS, mix, paleta
from ocean_moldura import SIMBOLOS
from tinta import bolha, gotas

INICIO, FIM = "/* ocean-edition: inicio */", "/* ocean-edition: fim */"


def gtk(p, versao):
    a, ab, fu, re_, es = p["a"], p["abismo"], p["fundo"], p["recife"], p["espuma"]
    nomes = {"window_bg_color": fu, "window_fg_color": es, "view_bg_color": ab, "view_fg_color": es, "headerbar_bg_color": fu, "headerbar_fg_color": es,
             "headerbar_backdrop_color": fu, "sidebar_bg_color": fu, "sidebar_fg_color": es, "sidebar_backdrop_color": fu, "secondary_sidebar_bg_color": fu,
             "card_bg_color": p["meio"], "card_fg_color": es, "dialog_bg_color": fu, "dialog_fg_color": es, "popover_bg_color": fu, "popover_fg_color": es,
             "accent_bg_color": a, "accent_fg_color": ab, "accent_color": a, "destructive_bg_color": p["b"], "destructive_fg_color": ab, "destructive_color": p["b"],
             "success_color": p["ok"], "warning_color": p["aviso"], "error_color": p["erro"],
             "theme_bg_color": fu, "theme_fg_color": es, "theme_base_color": ab, "theme_text_color": es, "theme_selected_bg_color": p["molhado"], "theme_selected_fg_color": es}
    css = "".join(f"@define-color {k} {v};\n" for k, v in nomes.items())
    pasta = f"file://{DATA}/ocean-edition/gtk/{p['nome']}"
    raio = "12px 7px 13px 6px"
    css += f"""
* {{ -gtk-icon-shadow: none; text-shadow: none; }}
window.background, .background:not(tooltip):not(popover) {{ background-color: {fu}; color: {es}; }}
textview, textview text, treeview.view, listview, .view, iconview {{ background-color: {ab}; color: {es}; }}
frame > border, frame {{ border-color: {re_}; }}
notebook > header {{ background: {fu}; border-color: {re_}; }}
notebook, notebook > stack {{ background: {fu}; }}
notebook > header tab {{ color: {p["nevoa"]}; font-weight: 800; }}
notebook > header tab:checked {{ color: {es}; box-shadow: inset 0 -3px 0 {a}; }}
selection, text selection, entry selection {{ background-color: {a}; color: {ab}; }}
levelbar block.filled {{ background-color: {a}; border-color: {a}; }}
window, .background, popover > contents, menu, .menu, tooltip {{ font-family: "Nunito"; font-weight: 700; }}
headerbar, .titlebar:not(separator) {{
  background: url("{pasta}/pingos.svg") repeat-x 0 100% / 520px 21px, linear-gradient({a}, {a}) no-repeat 0 0 / 100% calc(100% - 16px), {fu};
  color: {ab}; border: none; box-shadow: none; min-height: 34px; padding: 3px 8px 16px 8px;
}}
headerbar:backdrop, .titlebar:not(separator):backdrop {{ background: {re_}; color: {es}; }}
headerbar .title, headerbar .heading, .titlebar .title {{ font-family: "Titan One"; font-weight: 400; color: {ab}; }}
headerbar:backdrop .title, headerbar:backdrop .heading {{ color: {es}; }}
headerbar button:not(.titlebutton):not(.suggested-action):not(.destructive-action) {{ color: {ab}; background: transparent; border: 2px solid transparent; box-shadow: none; border-radius: {raio}; }}
headerbar:backdrop button {{ color: {es}; }}
headerbar button:not(.titlebutton):hover, headerbar button:checked {{ background: {mix(a, ab, .16)}; border-color: {ab}; }}
headerbar entry, headerbar .linked entry {{ background: {ab}; color: {es}; }}
button.titlebutton, windowcontrols > button {{ background: transparent; border: none; box-shadow: none; padding: 0; margin: 0 2px; min-width: 28px; min-height: 28px; }}
"""
    seletor = ("windowcontrols > button.{0} > image", "headerbar button.titlebutton.{0}, .titlebar button.titlebutton.{0}")[versao == 3]
    for classe, arq in (("close", "close"), ("minimize", "minimize"), ("maximize", "maximize")):
        s = seletor.format(classe)
        css += (f'{s} {{ background: url("{pasta}/{arq}.svg") no-repeat center / 28px 28px; -gtk-icon-size: 28px; -gtk-icon-source: none; min-width: 28px; min-height: 28px; border-radius: 14px; }}\n'
                f'{", ".join(x + ":hover" for x in s.split(", ")) if versao == 3 else "windowcontrols > button." + classe + ":hover > image"} {{ background: url("{pasta}/{arq}-sobre.svg") no-repeat center / 28px 28px; }}\n')
        if versao == 3:
            css += f"headerbar button.titlebutton.{classe} image {{ opacity: 0; }}\n"
    css += f"""
{"decoration" if versao == 3 else "window.csd"} {{ border-radius: 20px 26px 7px 7px; box-shadow: 0 0 0 3px {a}; }}
{"decoration:backdrop" if versao == 3 else "window.csd:backdrop"} {{ box-shadow: 0 0 0 3px {re_}; }}
button:not(.titlebutton):not(.flat):not(.image-button) {{ border: 2px solid {mix(p["meio"], es, .2)}; border-radius: {raio}; background: {p["meio"]}; color: {es}; box-shadow: 0 3px 0 0 {mix(ab, "#000000", .45)}; font-weight: 800; }}
button:not(.titlebutton):not(.flat):not(.image-button):hover {{ background: {a}; border-color: {a}; color: {ab}; }}
button:not(.titlebutton):not(.flat):active {{ box-shadow: none; }}
button.suggested-action {{ background: {a}; border-color: {a}; color: {ab}; }}
entry, spinbutton {{ border: 2px solid {mix(p["meio"], es, .2)}; border-radius: 11px 9px 7px 12px; background: {ab}; color: {es}; box-shadow: none; outline: none; }}
entry:focus-within, entry:focus, spinbutton:focus-within {{ border-color: {a}; }}
scale trough {{ min-height: 8px; border-radius: 6px 5px 6px 4px; background: {ab}; border: 2px solid {mix(p["meio"], es, .2)}; }}
scale highlight {{ background: {a}; border-radius: 6px 5px 6px 4px; }}
scale slider {{ background: {es}; border: 5px solid {a}; border-radius: 13px 11px 14px 12px; min-width: 16px; min-height: 16px; box-shadow: none; }}
switch {{ background: {ab}; border: 2px solid {p["nevoa"]}; border-radius: 13px 12px 14px 11px; }}
switch:checked {{ background: {a}; border-color: {a}; }}
progressbar trough, progressbar progress {{ min-height: 10px; border-radius: 7px 5px 7px 4px; }}
progressbar progress {{ background: {a}; }}
check, radio {{ border: 2px solid {p["nevoa"]}; background: {ab}; }}
check {{ border-radius: 7px 5px 8px 4px; }}
check:checked, radio:checked {{ background: {a}; border-color: {a}; color: {ab}; }}
popover > contents, menu, .context-menu {{ background: {fu}; border: 2.5px solid {mix(re_, a, .6)}; border-radius: 17px 9px 18px 8px; }}
tooltip, tooltip.background {{ background: {a}; color: {ab}; border: 2px solid {ab}; border-radius: 5px 13px 6px 12px; box-shadow: none; }}
tooltip * {{ color: {ab}; background: transparent; font-weight: 800; }}
@keyframes listras {{ to {{ background-position: 28px 0, 0 0; }} }}
progressbar progress, scale highlight, switch:checked {{
  background-image: linear-gradient(-45deg, alpha(white,.26) 25%, transparent 25%, transparent 50%, alpha(white,.26) 50%, alpha(white,.26) 75%, transparent 75%), linear-gradient({a}, {a}); background-size: 28px 28px, auto; }}
progressbar progress {{ animation: listras 1.2s linear infinite; }}
row:selected, treeview:selected, listview > row:selected {{ background: {a}; color: {ab}; }}
"""
    return css


def navegador_css(p):
    a, ab, fu, es = p["a"], p["abismo"], p["fundo"], p["espuma"]
    return f"""{INICIO}
:root {{
  --toolbox-bgcolor: {fu} !important; --toolbox-bgcolor-inactive: {fu} !important; --toolbox-textcolor: {es} !important;
  --lwt-accent-color: {fu} !important; --lwt-text-color: {es} !important;
  --toolbar-bgcolor: {fu} !important; --toolbar-color: {es} !important; --toolbar-field-background-color: {ab} !important; --toolbar-field-color: {es} !important;
  --toolbar-field-focus-background-color: {ab} !important; --toolbar-field-focus-border-color: {a} !important; --focus-outline-color: {a} !important;
  --tab-selected-bgcolor: {p["molhado"]} !important; --tab-selected-textcolor: {es} !important; --color-accent-primary: {a} !important;
  --arrowpanel-background: {fu} !important; --arrowpanel-color: {es} !important; --arrowpanel-border-color: {a} !important;
  --chrome-content-separator-color: {p["recife"]} !important; --toolbarbutton-border-radius: 9px !important;
}}
#navigator-toolbox, #TabsToolbar, #titlebar {{ background-color: {fu} !important; color: {es} !important; }}
#nav-bar, #PersonalToolbar, #sidebar-box, #sidebar-main {{ background-color: {fu} !important; color: {es} !important; }}
.tabbrowser-tab[selected] .tab-background {{ background: {p["molhado"]} !important; }}
#urlbar-background, .urlbar-background {{ background-color: {ab} !important; }}
#navigator-toolbox, menupopup, panel, tooltip {{ font-family: "Nunito" !important; font-weight: 700 !important; }}
.tab-background {{ border-radius: 14px 8px 3px 3px !important; }}
.tabbrowser-tab[selected] .tab-background {{ box-shadow: inset 0 -3px 0 {a} !important; outline: none !important; }}
#urlbar-background, .urlbar-background {{ border-radius: 11px 9px 7px 12px !important; border: 2px solid {mix(p["meio"], es, .2)} !important; }}
#urlbar[focused] #urlbar-background, #urlbar[focused] .urlbar-background {{ border-color: {a} !important; }}
{FIM}
"""


def trocar_bloco(arq, bloco):
    """Põe ou tira o nosso trecho de um arquivo que pode ser da pessoa, sem mexer no resto."""
    texto = arq.read_text(encoding="utf-8") if arq.is_file() else ""
    while INICIO in texto and FIM in texto:
        i, f = texto.index(INICIO), texto.index(FIM) + len(FIM)
        texto = texto[:i].rstrip("\n") + texto[f:]
    texto = (texto.strip("\n") + "\n" if texto.strip() else "") + bloco
    if texto.strip():
        arq.parent.mkdir(parents=True, exist_ok=True)
        arq.write_text(texto, encoding="utf-8")
    elif arq.is_file():
        arq.unlink()


def perfis_firefox():
    for base in (HOME / ".mozilla/firefox", CONFIG / "mozilla/firefox", HOME / ".librewolf", HOME / ".var/app/org.mozilla.firefox/.mozilla/firefox", HOME / ".zen", CONFIG / "zen"):
        if base.is_dir():
            yield from (x.parent for x in base.glob("*/prefs.js"))


def cromos():
    for base in ("google-chrome", "chromium", "BraveSoftware/Brave-Browser", "vivaldi", "microsoft-edge", "opera"):
        yield from (CONFIG / base).glob("*/Preferences")


def aplicar(chave):
    """Liga nos programas que existem neste computador. chave=None desliga."""
    p = paleta(chave) if chave else None
    for v in (3, 4):
        pasta = CONFIG / f"gtk-{v}.0"
        if chave:
            pasta.mkdir(parents=True, exist_ok=True)
            (pasta / "ocean.css").write_text((DATA / f"ocean-edition/gtk/{chave.lower()}/gtk{v}.css").read_text())
        else:
            (pasta / "ocean.css").unlink(missing_ok=True)
        # @import só vale no começo do arquivo
        arq = pasta / "gtk.css"
        linhas = [x for x in (arq.read_text().splitlines() if arq.is_file() else []) if "ocean.css" not in x]
        if chave:
            i = max((k + 1 for k, x in enumerate(linhas) if x.strip().startswith("@import")), default=0)
            linhas.insert(i, "@import 'ocean.css';")
        if linhas:
            arq.write_text("\n".join(linhas) + "\n")
        elif arq.is_file():
            arq.unlink()
    for perfil in perfis_firefox():
        trocar_bloco(perfil / "user.js", f'{INICIO}\nuser_pref("browser.tabs.inTitlebar", 0);\nuser_pref("toolkit.legacyUserProfileCustomizations.stylesheets", true);\n{FIM}\n' if chave else "")
        trocar_bloco(perfil / "chrome/userChrome.css", navegador_css(p) if chave else "")
    for arq in cromos():
        # com o navegador aberto ele regravaria o arquivo por cima
        programa = arq.parent.parent.name.lower().split("-")[0].replace("bravesoftware", "brave")
        if subprocess.run(["pgrep", "-f", programa], capture_output=True).returncode == 0:
            continue
        try:
            d = json.loads(arq.read_text(encoding="utf-8"))
            d.setdefault("browser", {})["custom_chrome_frame"] = not chave
            arq.write_text(json.dumps(d, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")
        except (OSError, ValueError):
            continue


def gerar():
    for chave in PALETAS:
        p = paleta(chave)
        p["nome"] = chave.lower()
        pasta = DATA / "ocean-edition/gtk" / chave.lower()
        pasta.mkdir(parents=True, exist_ok=True)
        for v in (3, 4):
            (pasta / f"gtk{v}.css").write_text(gtk(p, v))
        borda = "M0 0V8.6" + gotas(0, 520, 8.6, [(24, 8, 8), (47, 5.5, 11.5), (112, 6, 5), (176, 8, 11), (201, 5, 6), (300, 5, 5), (356, 7, 12), (380, 8, 7), (404, 5, 9.5), (478, 6, 6)]) + "V0Z"
        (pasta / "pingos.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="520" height="21" viewBox="0 0 520 21"><path fill="{p["a"]}" d="{borda}"/></svg>')
        for tipo in ("close", "minimize", "maximize"):
            cor = p["b"] if tipo == "close" else p["espuma"]
            for suf, g, e in (("", 0, 1), ("-sobre", -12, 1.12)):
                (pasta / f"{tipo}{suf}.svg").write_text(
                    f'<svg xmlns="http://www.w3.org/2000/svg" width="28" height="28" viewBox="0 0 28 28"><g transform="translate(14 14) rotate({g}) scale({e})"><path d="{bolha(0, 0, 11.6, sum(map(ord, tipo)), .09)}" fill="{cor}"/>'
                    f'<g fill="none" stroke="{p["abismo"]}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">{SIMBOLOS[tipo]}</g></g></svg>')
    print("GTK e navegadores prontos")


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--aplicar":
        aplicar(sys.argv[2].capitalize())
    elif sys.argv[1:] == ["--desligar"]:
        aplicar(None)
    else:
        gerar()
