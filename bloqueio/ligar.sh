#!/usr/bin/env bash
# Liga a tela de bloqueio do Ocean Edition só para esta conta, sem mexer no sistema.
#   ligar.sh [PASTA_OU_IMAGEM]   liga (ou refaz os atalhos) e usa a imagem como fundo
#   ligar.sh --desligar          volta à tela de bloqueio do Plasma
# O Plasma só aceita trocar a tela de bloqueio junto com o pacote do shell. Por isso a cópia do usuário aponta
# para o que é do sistema e troca apenas a pasta lockscreen. Em uma versão do Plasma que não foi testada,
# ela sai de cena sozinha: melhor a tela padrão do que ficar preso do lado de fora.
set -u
TESTADAS="6.8"
sistema=/usr/share/plasma/shells/org.kde.plasma.desktop
meu="${XDG_DATA_HOME:-$HOME/.local/share}/plasma/shells/org.kde.plasma.desktop"
estado="${XDG_STATE_HOME:-$HOME/.local/state}/ocean-edition"; aqui="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
marca="$meu/.ocean-edition"
imagem() { kwriteconfig6 --file kscreenlockerrc --group Greeter --group Wallpaper --group org.kde.image --group General --key Image "$@" >/dev/null 2>&1 || true; }
tirar() { if [ -f "$marca" ]; then rm -rf "$meu"; fi; }
if [ "${1:-}" = --desligar ]; then
  tirar
  if [ -f "$estado/bloqueio-antes" ]; then antes="$(cat "$estado/bloqueio-antes")"; if [ -n "$antes" ]; then imagem "$antes"; else imagem --delete ""; fi; rm -f "$estado/bloqueio-antes"; fi
  exit 0
fi
if [ -n "${1:-}" ]; then
  mkdir -p "$estado"
  [ -f "$estado/bloqueio-antes" ] || kreadconfig6 --file kscreenlockerrc --group Greeter --group Wallpaper --group org.kde.image --group General --key Image > "$estado/bloqueio-antes" 2>/dev/null || true
  imagem "file://$1"
fi
versao="$(plasmashell --version 2>/dev/null | grep -oE '[0-9]+\.[0-9]+' | head -1)"
case " $TESTADAS " in *" $versao "*) ;; *) tirar; exit 0;; esac
[ -f "$sistema/contents/lockscreen/LockScreen.qml" ] || { tirar; exit 0; }
if [ -e "$meu" ] && [ ! -f "$marca" ]; then exit 0; fi      # a pessoa tem um shell próprio: não tocar
novo="$meu.novo"; rm -rf "$novo"; mkdir -p "$novo/contents"
cp "$sistema/metadata.json" "$novo/"
# só o painel aceita atalhos para fora do pacote; a tela de sair e desligar precisa de cópia de verdade
for p in "$sistema"/contents/*; do
  case "$(basename "$p")" in lockscreen) ;; logout|defaults) cp -r "$p" "$novo/contents/";; *) ln -s "$p" "$novo/contents/";; esac
done
cp -r "$aqui/lockscreen" "$novo/contents/lockscreen"
cp "$sistema"/contents/lockscreen/config.{qml,xml} "$novo/contents/lockscreen/" 2>/dev/null || true
: > "$novo/.ocean-edition"
rm -rf "$meu"; mv "$novo" "$meu"
