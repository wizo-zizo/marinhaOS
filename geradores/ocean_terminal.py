#!/usr/bin/env python3
"""As mesmas cores para o terminal e outros programas: Konsole, kitty, Alacritty, Ghostty, foot, btop e um JSON."""
import json
from ocean_edition import DATA, PALETAS, grupo, mix, paleta, rgb

# azul e lilás só existem no terminal; as outras cores vêm da paleta
EXTRA = {"Recife": ("#6b9fd8", "#a894d8"), "Abissal": ("#7f98e0", "#c792d6"), "Porto": ("#78a9bd", "#bd93ab"), "Cidade": ("#7fa3e8", "#b59af0")}


def dezesseis(chave, p):
    azul, lilas = EXTRA[chave]
    ciano = p["a"] if chave == "Recife" else "#6cc0c4"
    base = [p["recife"], p["erro"], p["ok"], p["aviso"], azul, lilas, ciano, p["nevoa"]]
    return base + [mix(p["recife"], p["nevoa"], .5)] + [mix(c, p["espuma"], .3) for c in base[1:7]] + [p["espuma"]]


def konsole(nome, p, c):
    def cor(v):
        return {"Color": rgb(v)}
    s = [grupo("General", {"Description": f"Ocean Edition - {nome}", "Opacity": 1, "Wallpaper": ""}),
         grupo("Background", cor(p["abismo"])), grupo("BackgroundIntense", cor(p["fundo"])), grupo("BackgroundFaint", cor(p["abismo"])),
         grupo("Foreground", cor(p["espuma"])), grupo("ForegroundIntense", cor(p["espuma"])), grupo("ForegroundFaint", cor(p["nevoa"]))]
    for i in range(8):
        s += [grupo(f"Color{i}", cor(c[i])), grupo(f"Color{i}Intense", cor(c[i + 8])), grupo(f"Color{i}Faint", cor(mix(c[i], p["abismo"], .35)))]
    return "\n".join(s)


def arquivos(chave):
    nome, p = PALETAS[chave][0], paleta(chave)
    c = dezesseis(chave, p)
    sel = p["molhado"]
    toml = ("[colors.primary]\n" f'background = "{p["abismo"]}"\nforeground = "{p["espuma"]}"\n\n[colors.cursor]\n'
            f'text = "{p["abismo"]}"\ncursor = "{p["a"]}"\n\n[colors.selection]\ntext = "{p["espuma"]}"\nbackground = "{sel}"\n')
    ordem = "black red green yellow blue magenta cyan white".split()
    for bloco, i0 in (("normal", 0), ("bright", 8)):
        toml += f"\n[colors.{bloco}]\n" + "".join(f'{o} = "{c[i0 + i]}"\n' for i, o in enumerate(ordem))
    h = lambda v: v[1:]
    btop = {"main_bg": p["abismo"], "main_fg": p["espuma"], "title": p["espuma"], "hi_fg": p["a"], "selected_bg": sel, "selected_fg": p["espuma"],
            "inactive_fg": c[8], "proc_misc": p["ok"], "cpu_box": p["recife"], "mem_box": p["recife"], "net_box": p["recife"], "proc_box": p["recife"],
            "div_line": p["recife"], "temp_start": p["ok"], "temp_mid": p["aviso"], "temp_end": p["erro"], "cpu_start": p["a"], "cpu_mid": p["aviso"], "cpu_end": p["b"]}
    return {
        "OceanEdition.colorscheme": konsole(nome, p, c),
        "kitty.conf": (f'# Ocean Edition - {nome}\nbackground {p["abismo"]}\nforeground {p["espuma"]}\ncursor {p["a"]}\ncursor_text_color {p["abismo"]}\n'
                       f'selection_background {sel}\nselection_foreground {p["espuma"]}\nurl_color {p["a"]}\nactive_border_color {p["a"]}\ninactive_border_color {p["recife"]}\n'
                       f'active_tab_background {sel}\nactive_tab_foreground {p["espuma"]}\ninactive_tab_background {p["fundo"]}\ninactive_tab_foreground {p["nevoa"]}\n'
                       + "".join(f"color{i} {v}\n" for i, v in enumerate(c))),
        "alacritty.toml": toml,
        "ghostty": (f'background = {h(p["abismo"])}\nforeground = {h(p["espuma"])}\ncursor-color = {h(p["a"])}\nselection-background = {h(sel)}\nselection-foreground = {h(p["espuma"])}\n'
                    + "".join(f"palette = {i}={v}\n" for i, v in enumerate(c))),
        "foot.ini": (f'[colors]\nbackground={h(p["abismo"])}\nforeground={h(p["espuma"])}\nselection-background={h(sel)}\nselection-foreground={h(p["espuma"])}\n'
                     + "".join(f"{'regular' if i < 8 else 'bright'}{i % 8}={h(v)}\n" for i, v in enumerate(c))),
        "btop.theme": "".join(f'theme[{k}]="{v}"\n' for k, v in btop.items()),
        "cores.json": json.dumps({"paleta": nome, **p, "terminal": c}, indent=2, ensure_ascii=False),
    }


def gerar():
    for chave in PALETAS:
        pasta = DATA / "ocean-edition/cores" / chave.lower()
        pasta.mkdir(parents=True, exist_ok=True)
        for nome, texto in arquivos(chave).items():
            (pasta / nome).write_text(texto)
    print("Cores do terminal prontas")


if __name__ == "__main__":
    gerar()
