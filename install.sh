#!/usr/bin/env bash
# Instala o Ocean Edition no KDE Plasma 6. Só escreve na sua pasta pessoal; não precisa de sudo.
#
#   ./install.sh                     instala os arquivos, sem mudar nada na tela
#   ./install.sh --aplicar           instala e liga o tema (paleta Recife neon)
#   ./install.sh --aplicar abissal   o mesmo, já na paleta Abissal (ou porto, ou cidade)
#   ./install.sh --atualizar         baixa as novidades do repositório e reaplica, sem trocar sua paleta nem seu fundo
#   ./install.sh --desinstalar       remove tudo e devolve o visual anterior
set -euo pipefail
aqui="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
dados="${XDG_DATA_HOME:-$HOME/.local/share}"; conf="${XDG_CONFIG_HOME:-$HOME/.config}"; bin="$HOME/.local/bin"
estado="${XDG_STATE_HOME:-$HOME/.local/state}/ocean-edition"
aplicar=0 remover=0 atualizar=0 paleta="$(cat "$estado/paleta" 2>/dev/null || echo recife)"
for a in "$@"; do case "$a" in
  --aplicar) aplicar=1;; --desinstalar) remover=1;; --atualizar) atualizar=1;; recife|abissal|porto|cidade) paleta="$a";;
  -h|--help|--ajuda) sed -n '2,9p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'; exit 0;;
  *) echo "Opção desconhecida: $a (veja --ajuda)" >&2; exit 2;; esac; done
[ "$(id -u)" -ne 0 ] || { echo "Rode sem sudo." >&2; exit 1; }
tem() { command -v "$1" >/dev/null 2>&1; }
diz() { printf '  %s\n' "$*"; }
ler() { kreadconfig6 --file "$1" --group "$2" --key "$3" --default "${4:-}"; }
gravar() { if [ -n "$4" ]; then kwriteconfig6 --file "$1" --group "$2" --key "$3" "$4"; else kwriteconfig6 --file "$1" --group "$2" --key "$3" --delete ""; fi; }
# o que é guardado antes de aplicar e devolvido ao desinstalar: arquivo|grupo|chave
CHAVES="kdeglobals|WM|activeFont
kdeglobals|General|font
kdeglobals|General|menuFont
kdeglobals|General|toolBarFont
kdeglobals|General|smallestReadableFont
kdeglobals|KDE|widgetStyle
kdeglobals|KDE|unionStyle
kdeglobals|General|AccentColor
kdeglobals|General|LastUsedCustomAccentColor
kwinrc|org.kde.kdecoration2|BorderSize
kwinrc|org.kde.kdecoration2|BorderSizeAuto
kwinrc|Plugins|scaleEnabled
kwinrc|Plugins|fadeEnabled
kwinrc|Plugins|glideEnabled
kwinrc|Plugins|ocean-splatEnabled
konsolerc|Desktop Entry|DefaultProfile"

no_plasma() {   # roda o script de widgets dentro do Plasma e reinicia o painel
  python3 - "$1" "$2" "$([ -f "$estado/clima" ] && echo true || echo false)" <<'P' || return 1
import subprocess, sys
codigo = f"var LIGAR = {sys.argv[1]}, CLIMA = {sys.argv[3]};\n" + open(sys.argv[2]).read()
for q in ("qdbus6", "qdbus-qt6", "qdbus"):
    try:
        r = subprocess.run([q, "org.kde.plasmashell", "/PlasmaShell", "org.kde.PlasmaShell.evaluateScript", codigo], capture_output=True, text=True)
        sys.exit(r.returncode)
    except FileNotFoundError:
        continue
sys.exit(1)
P
}
reiniciar_painel() {
  if tem systemctl && systemctl --user is-active --quiet plasma-plasmashell.service 2>/dev/null; then systemctl --user restart plasma-plasmashell.service || true
  else diz "Saia da sessão e entre de novo para o painel atualizar."; fi
}

if [ $atualizar = 1 ]; then
  tem git || { echo "Falta o git: sudo pacman -S git" >&2; exit 1; }
  git -C "$aqui" rev-parse --git-dir >/dev/null 2>&1 || { echo "Esta pasta não veio do git clone, então não há de onde atualizar: $aqui" >&2; exit 1; }
  antes="$(git -C "$aqui" rev-parse HEAD)"
  echo "Procurando novidades…"
  git -C "$aqui" pull --ff-only --quiet || { echo "Não deu para baixar. Se você mudou arquivos aqui, guarde com: git -C \"$aqui\" stash" >&2; exit 1; }
  if [ "$antes" = "$(git -C "$aqui" rev-parse HEAD)" ] && [ "$antes" = "$(cat "$estado/versao" 2>/dev/null)" ]; then echo "Já está na última versão."; exit 0; fi
  git -C "$aqui" log --format='  - %s' "$antes..HEAD"
  exec "$aqui/install.sh" --aplicar      # já com o instalador novo
fi

if [ $remover = 1 ]; then
  for w in arquivos grizz roupa; do [ -f "$dados/ocean-edition/ocean-mesa.js" ] && "$bin/ocean-tema" mesa $w nao >/dev/null 2>&1 || true; done
  [ -f "$dados/ocean-edition/ocean-widgets.js" ] && no_plasma false "$dados/ocean-edition/ocean-widgets.js" >/dev/null 2>&1 || true
  if [ -f "$estado/antes" ]; then
    while IFS='|' read -r f g k v; do gravar "$f" "$g" "$k" "$v"; done < "$estado/antes"
    tem plasma-apply-lookandfeel && plasma-apply-lookandfeel -a "$(cat "$estado/tema-antes")" >/dev/null 2>&1 || true
    fundo="$(cat "$estado/fundo-antes" 2>/dev/null || true)"; [ -e "$fundo" ] || fundo=/usr/share/wallpapers/Next      # sem registro, o padrão do Plasma
    if [ -e "$fundo" ] && tem plasma-apply-wallpaperimage; then plasma-apply-wallpaperimage "$fundo" >/dev/null 2>&1 || true; fi
  fi
  [ -f "$dados/ocean-edition/geradores/ocean_atalhos.py" ] && python3 -B "$dados/ocean-edition/geradores/ocean_atalhos.py" --desfazer || true
  [ -f "$dados/ocean-edition/bloqueio/ligar.sh" ] && bash "$dados/ocean-edition/bloqueio/ligar.sh" --desligar || true
  rm -f "$conf/autostart/ocean-bloqueio.desktop"
  if [ -f "$estado/icone-mesa" ]; then mesa="$(cat "$estado/icone-mesa")"; rm -f "$mesa/Trocar tema.desktop" "$mesa/Trocar papel de parede.desktop"; fi
  rm -f "$dados/applications/ocean-"{menu,temas,fundos}.desktop "$bin/ocean-menu" "$bin/ocean-foto"; rm -rf "$dados/plasma/plasmoids/org.oceanedition.paleta"
  [ -f "$dados/ocean-edition/geradores/ocean_externos.py" ] && python3 -B "$dados/ocean-edition/geradores/ocean_externos.py" --desligar || true
  for p in Recife Abissal Porto Cidade; do
    rm -rf "$dados/color-schemes/OceanEdition$p.colors" "$dados/plasma/look-and-feel/org.oceanedition.${p,,}" "$dados/aurorae/themes/OceanEdition$p" \
           "$conf/Kvantum/OceanEdition$p" "$dados/icons/OceanEdition$p" "$dados/wallpapers/OceanEdition$p" "$dados/wallpapers/OceanEdition${p}Duelo" "$dados/applications/ocean-${p,,}.desktop"
  done
  rm -rf "$dados/plasma/desktoptheme/OceanEdition" "$dados/plasma/plasmoids/org.oceanedition."{tinta,relogio,som,rede,arquivos,grizz,roupa} \
         "$dados/kwin/effects/ocean-splat" "$dados/union/styles/ocean-edition" "$dados/konsole/OceanEdition.colorscheme" "$dados/konsole/OceanEdition.profile" \
         "$dados/fonts/ocean-edition" "$dados/ocean-edition" "$conf/ocean-edition" "$bin/ocean-tema" "$estado"
  tem fc-cache && fc-cache "$dados/fonts" >/dev/null 2>&1 || true
  reiniciar_painel
  echo "Ocean Edition removido."; exit 0
fi

echo "Ocean Edition"
falta=(); tem rofi || falta+=(rofi); [ -d /usr/share/union/styles/breeze ] || falta+=(union); tem python3 || falta+=(python); tem kwriteconfig6 || falta+=(kconfig)
[ ${#falta[@]} = 0 ] || { echo "Falta instalar antes: sudo pacman -S --needed ${falta[*]}" >&2; exit 1; }
tem matugen || diz "Opcional, para as tintas seguirem seu papel de parede: sudo pacman -S matugen"

troca() { rm -rf "$2"; mkdir -p "$(dirname "$2")"; cp -r "$1" "$2"; }
mkdir -p "$bin" "$estado" "$dados/applications" "$dados/konsole"
troca "$aqui/fontes" "$dados/fonts/ocean-edition"; tem fc-cache && fc-cache "$dados/fonts" >/dev/null 2>&1 || true
for w in "$aqui"/widgets/org.oceanedition.*; do
  w="$(basename "$w")"; troca "$aqui/widgets/$w" "$dados/plasma/plasmoids/$w"
  cp -n "$aqui"/widgets/comum/* "$dados/plasma/plasmoids/$w/contents/ui/" 2>/dev/null || true      # peças que todos usam
done
troca "$aqui/bloqueio" "$dados/ocean-edition/bloqueio"      # tela de bloqueio: usa as mesmas peças
cp "$aqui"/widgets/comum/{Cores,Mancha,Botao,Campo,Listras}.qml "$aqui"/widgets/comum/*.js "$dados/ocean-edition/bloqueio/lockscreen/"
troca "$aqui/estilo/ocean-edition" "$dados/union/styles/ocean-edition"
rm -rf "$conf"/Kvantum/OceanEdition{Recife,Abissal,Porto}      # a versão antiga usava o Kvantum
if grep -qs '^theme=OceanEdition' "$conf/Kvantum/kvantum.kvconfig"; then sed -i '/^theme=OceanEdition/d' "$conf/Kvantum/kvantum.kvconfig"; fi
troca "$aqui/efeitos/ocean-splat" "$dados/kwin/effects/ocean-splat"
for p in Recife Abissal Porto Cidade; do for t in "" Duelo; do troca "$aqui/fundos/OceanEdition$p$t" "$dados/wallpapers/OceanEdition$p$t"; done; done
troca "$aqui/geradores" "$dados/ocean-edition/geradores"; rm -rf "$dados/ocean-edition/geradores/__pycache__"
cp "$aqui"/bin/ocean-{widgets,mesa}.js "$dados/ocean-edition/"; install -m755 "$aqui/bin/ocean-tema" "$aqui/bin/ocean-menu" "$aqui/bin/ocean-foto" "$bin/"
# até a versão 0.2 havia uma foto só para todos os temas; agora cada tema guarda a sua
if [ -f "$estado/foto" ]; then
  foto="$(cat "$estado/foto")"; mv "$estado/foto" "$estado/foto-$paleta"
  python3 -B "$dados/ocean-edition/geradores/ocean_mare.py" --desligar
  if tem matugen && [ -f "$foto" ]; then python3 -B "$dados/ocean-edition/geradores/ocean_mare.py" "$foto" "$paleta" >/dev/null || true; fi
fi
python3 "$dados/ocean-edition/geradores/gerar.py" | sed 's/^/  /'
nome() { case $1 in recife) echo "Recife neon";; abissal) echo "Abissal";; porto) echo "Porto pirata";; cidade) echo "Maré urbana";; esac; }
for p in recife abissal porto cidade; do
  printf '[Desktop Entry]\nType=Application\nName=Ocean Edition - %s\nComment=Mudar as cores do computador\nExec="%s" %s\nIcon=ocean-paleta\nKeywords=tema;cor;tinta;\nCategories=Settings;\n' "$(nome $p)" "$bin/ocean-tema" $p > "$dados/applications/ocean-$p.desktop"
done
atalho() { printf '[Desktop Entry]\nType=Application\nName=%s\nComment=%s\nExec="%s" %s\nIcon=%s\nKeywords=%s\nCategories=Settings;\n' "$2" "$3" "$bin/ocean-menu" "$4" "$5" "$6" > "$1"; }
atalho "$dados/applications/ocean-menu.desktop" "Lançador" "Abrir programas, temas e papéis de parede" programas ocean-lancador "abrir;buscar;"
atalho "$dados/applications/ocean-temas.desktop" "Trocar tema" "Mudar as cores do computador inteiro" temas ocean-paleta "tema;cor;tinta;aparência;"
atalho "$dados/applications/ocean-fundos.desktop" "Trocar papel de parede" "Escolher uma imagem para a área de trabalho" fundos ocean-fundo "wallpaper;fundo;imagem;aparência;"
printf '[Appearance]\nColorScheme=OceanEdition\n\n[General]\nName=Ocean Edition\nParent=FALLBACK/\n' > "$dados/konsole/OceanEdition.profile"
echo "$aqui" > "$estado/repositorio"
git -C "$aqui" rev-parse HEAD > "$estado/versao" 2>/dev/null || rm -f "$estado/versao"
diz "Arquivos instalados. Trocar de paleta: ocean-tema recife | abissal | porto | cidade"

if [ $aplicar = 1 ]; then
  if [ ! -f "$estado/antes" ]; then
    while IFS='|' read -r f g k; do printf '%s|%s|%s|%s\n' "$f" "$g" "$k" "$(ler "$f" "$g" "$k")"; done <<< "$CHAVES" > "$estado/antes"
    ler kdeglobals KDE LookAndFeelPackage org.kde.breezedark.desktop > "$estado/tema-antes"
    sed -n 's/^Image=\(file:\/\/\)\{0,1\}//p' "$conf/plasma-org.kde.plasma.desktop-appletsrc" 2>/dev/null | head -1 > "$estado/fundo-antes" || true
  fi
  gravar kdeglobals WM activeFont "Titan One,12,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
  for f in font menuFont toolBarFont; do gravar kdeglobals General $f "Nunito,10,-1,5,700,0,0,0,0,0,0,0,0,0,0,1"; done
  gravar kdeglobals General smallestReadableFont "Nunito,8,-1,5,700,0,0,0,0,0,0,0,0,0,0,1"
  gravar konsolerc "Desktop Entry" DefaultProfile OceanEdition.profile
  for k in scale fade glide; do gravar kwinrc Plugins ${k}Enabled false; done
  gravar kwinrc Plugins ocean-splatEnabled true
  "$bin/ocean-tema" "$paleta"
  mkdir -p "$conf/autostart"      # a cada entrada, confere se a tela de bloqueio ainda serve para a versão do Plasma
  printf '[Desktop Entry]\nType=Application\nName=Ocean Edition: tela de bloqueio\nExec="%s"\nNoDisplay=true\nOnlyShowIn=KDE;\n' "$dados/ocean-edition/bloqueio/ligar.sh" > "$conf/autostart/ocean-bloqueio.desktop"
  python3 -B "$dados/ocean-edition/geradores/ocean_atalhos.py" || true
  imagens="$(xdg-user-dir PICTURES 2>/dev/null || true)"      # figuras que a pessoa quiser pôr nas fichas do Splatoon Archives
  if [ -d "$imagens" ] && [ "$imagens" != "$HOME" ]; then mkdir -p "$imagens/Splatoon Archives"; cp "$aqui/docs/imagens-do-splatoon.txt" "$imagens/Splatoon Archives/LEIA-ME.txt"; fi
  mesa="$(xdg-user-dir DESKTOP 2>/dev/null || true)"
  # só na primeira vez: se a pessoa apagar o ícone, ele não volta sozinho
  if [ -d "$mesa" ] && [ "$mesa" != "$HOME" ] && [ ! -f "$estado/icone-mesa" ]; then
    install -m755 "$dados/applications/ocean-temas.desktop" "$mesa/Trocar tema.desktop"; install -m755 "$dados/applications/ocean-fundos.desktop" "$mesa/Trocar papel de parede.desktop"
    echo "$mesa" > "$estado/icone-mesa"
  fi
  # o tempo passa a morar no calendário; anota se havia o widget do KDE, para devolver ao desinstalar
  if grep -qs 'org\.kde\.plasma\.weather' "$conf/plasma-org.kde.plasma.desktop-appletsrc"; then : > "$estado/clima"; fi
  if no_plasma true "$dados/ocean-edition/ocean-widgets.js" >/dev/null 2>&1; then sleep 1; reiniciar_painel; diz "Relógio e notificações trocados no painel."
  else diz "Não achei o Plasma aberto. Entre na sessão e rode de novo: ./install.sh --aplicar"; fi
  diz "Tema ligado. Firefox, Chrome e programas GTK mudam quando forem reabertos."
fi
