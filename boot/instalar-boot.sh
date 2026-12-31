#!/usr/bin/env bash
# Boot do Ocean Edition: menu do GRUB, animação de início (Plymouth) e tela de entrada (SDDM).
# Mexe em arquivos do sistema, por isso é separado e pede sudo. Tudo que muda é guardado antes.
#
#   sudo ./boot/instalar-boot.sh                instala as três partes que este computador tiver
#   sudo ./boot/instalar-boot.sh grub           só o menu (ou: plymouth, login)
#   sudo ./boot/instalar-boot.sh --desfazer     devolve o que havia antes
#   sudo ./boot/instalar-boot.sh --diagnostico  junta num arquivo o que ajuda a entender uma falha
#   opções: --sem-windows   não procurar o Windows      --usar-sddm   trocar o Plasma Login pelo SDDM
set -euo pipefail
aqui="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
guarda=/var/lib/ocean-edition
partes=() diagnostico=0 desfazer=0 windows=1 usar_sddm=0
for a in "$@"; do case "$a" in
  grub|plymouth|login) partes+=("$a");; --desfazer) desfazer=1;; --diagnostico) diagnostico=1;; --sem-windows) windows=0;; --usar-sddm) usar_sddm=1;;
  -h|--help|--ajuda) sed -n '2,10p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'; exit 0;;
  *) echo "Opção desconhecida: $a (veja --ajuda)" >&2; exit 2;; esac; done
[ ${#partes[@]} -gt 0 ] || partes=(grub plymouth login)
[ "$(id -u)" = 0 ] || { echo "Esta parte precisa de sudo: sudo $0 $*" >&2; exit 1; }
tem() { command -v "$1" >/dev/null 2>&1; }
diz() { printf '  %s\n' "$*"; }
quer() { [[ " ${partes[*]} " == *" $1 "* ]]; }
guardar() {       # guardar ARQUIVO NOME: só na primeira vez, para nunca guardar a nossa própria versão
  local nome="${2:?}"; mkdir -p "$guarda"
  if [ -e "$guarda/$nome" ] || [ -e "$guarda/$nome.nao-havia" ]; then return 0; fi
  if [ -e "$1" ]; then cp -a "$1" "$guarda/$nome"; else touch "$guarda/$nome.nao-havia"; fi
}
devolver() {      # devolver ARQUIVO NOME
  local alvo="${1:?}" nome="${2:?}"
  if [ -e "$guarda/$nome" ]; then mv -f "$guarda/$nome" "$alvo"
  elif [ -e "$guarda/$nome.nao-havia" ]; then rm -f "${alvo:?}" "${guarda:?}/${nome:?}.nao-havia"; fi
}
# troca CHAVE=valor num arquivo, ou acrescenta no fim
por() { if grep -q "^$2=" "$1"; then sed -i "s|^$2=.*|$2=$3|" "$1"; else printf '%s=%s\n' "$2" "$3" >> "$1"; fi; }

if [ $diagnostico = 1 ]; then
  dono="$(getent passwd "${SUDO_USER:-root}" | cut -d: -f6)"; saida="$dono/marinhaos-diagnostico.txt"
  {
    ver() { echo; echo "### $*"; "$@" 2>&1 || true; }
    [ -d /sys/firmware/efi ] && echo "Firmware: UEFI" || echo "Firmware: BIOS"
    ver uname -r; ver grub-install --version; ver cat /sys/class/graphics/fb0/virtual_size; ver cat /proc/cmdline
    ver ls -la /boot /boot/grub /boot/grub/themes/ocean-edition /etc/grub.d; ver df -h /boot; ver grep -v "^#" /etc/default/grub
    ver grep "^HOOKS" /etc/mkinitcpio.conf; ver tail -30 "$guarda/imagem.log"; ver cat /boot/grub/grub.cfg; ver journalctl -b -1 -p 3 --no-pager -n 40
  } > "$saida"
  if [ -n "${SUDO_USER:-}" ]; then chown "$SUDO_USER" "$saida"; fi
  echo "Pronto: $saida"; exit 0
fi

menu_novo() {     # gera o grub.cfg ao lado, confere e só então troca
  local cfg=/boot/grub/grub.cfg novo=/boot/grub/grub.cfg.ocean
  if grub-mkconfig -o "$novo" >/dev/null 2>&1 && grub-script-check "$novo" && grep -q "^menuentry " "$novo"; then mv -f "$novo" "$cfg"
  else rm -f /boot/grub/grub.cfg.ocean /boot/grub/grub.cfg.ocean.new; return 1; fi
}
imagem_de_inicio() {
  if tem mkinitcpio && [ -f /etc/mkinitcpio.conf ]; then mkinitcpio -P; elif tem dracut-rebuild; then dracut-rebuild; elif tem dracut; then dracut --regenerate-all --force
  else return 1; fi
}

desfazer_grub() {
  if [ ! -e "$guarda/grub-default" ]; then return 0; fi
  devolver /etc/default/grub grub-default
  devolver /etc/xdg/kcm-about-distrorc sobre
  rm -rf /boot/grub/themes/ocean-edition
  rm -f /etc/grub.d/10_ocean /etc/grub.d/31_ocean /etc/grub.d/ocean-comum
  if [ -f "$guarda/grub-scripts" ]; then while read -r x; do chmod +x "/etc/grub.d/$x" 2>/dev/null || true; done < "$guarda/grub-scripts"; rm -f /var/lib/ocean-edition/grub-scripts; fi
  if menu_novo; then diz "Menu do GRUB devolvido."; else diz "Atenção: rode sudo grub-mkconfig -o /boot/grub/grub.cfg"; fi
}
desfazer_plymouth() {
  if [ ! -e "$guarda/plymouth-tema" ]; then return 0; fi
  plymouth-set-default-theme "$(cat "$guarda/plymouth-tema")" 2>/dev/null || true
  rm -f /var/lib/ocean-edition/plymouth-tema
  rm -rf /usr/share/plymouth/themes/ocean-edition /usr/share/fonts/ocean-edition
  devolver /etc/mkinitcpio.conf mkinitcpio
  if imagem_de_inicio >/dev/null 2>&1; then diz "Animação de início devolvida."; else diz "Atenção: refaça a imagem de início (sudo mkinitcpio -P)."; fi
}
desfazer_login() {
  if [ ! -e "$guarda/login" ]; then return 0; fi
  rm -f /etc/sddm.conf.d/zz-ocean-edition.conf
  rm -rf /usr/share/sddm/themes/ocean-edition /usr/share/wallpapers/OceanEditionEntrada
  devolver /etc/plasmalogin.conf plasmalogin
  if [ "$(cat "$guarda/login")" = plasmalogin-trocado ]; then systemctl disable sddm.service >/dev/null 2>&1 || true; systemctl enable --force plasmalogin.service >/dev/null 2>&1 || true; fi
  rm -f /var/lib/ocean-edition/login; diz "Tela de entrada devolvida."
}
if [ $desfazer = 1 ]; then
  echo "Desfazendo o boot do Ocean Edition"
  if quer plymouth; then desfazer_plymouth; fi
  if quer grub; then desfazer_grub; fi
  if quer login; then desfazer_login; fi
  exit 0
fi

echo "Boot do Ocean Edition"
# ------------------------------------------------------------------ 1. o abismo: menu do GRUB
if quer grub; then
  if [ -f /etc/default/grub ] && [ -d /boot/grub ] && tem grub-mkconfig; then
    guardar /etc/default/grub grub-default
    mkdir -p /boot/grub/themes; rm -rf /boot/grub/themes/ocean-edition; cp -r "$aqui/grub/ocean-edition" /boot/grub/themes/
    por /etc/default/grub GRUB_THEME '"/boot/grub/themes/ocean-edition/theme.txt"'
    por /etc/default/grub GRUB_TERMINAL_OUTPUT '"gfxterm"'
    por /etc/default/grub GRUB_TIMEOUT_STYLE menu
    grep -q '^GRUB_GFXMODE=' /etc/default/grub || por /etc/default/grub GRUB_GFXMODE auto
    por /etc/default/grub GRUB_GFXPAYLOAD_LINUX keep
    if [ $windows = 1 ]; then
      if tem os-prober; then por /etc/default/grub GRUB_DISABLE_OS_PROBER false
      else diz "Para o Windows aparecer no menu: sudo pacman -S os-prober, e rode isto de novo."; fi
    fi
    install -m644 "$aqui/grub.d/ocean-comum" /etc/grub.d/; install -m755 "$aqui/grub.d/10_ocean" "$aqui/grub.d/31_ocean" /etc/grub.d/
    [ -f "$guarda/grub-scripts" ] || for x in 10_linux 30_os-prober 30_uefi-firmware; do if [ -x "/etc/grub.d/$x" ]; then echo "$x"; fi; done > "$guarda/grub-scripts"
    for x in 10_linux 30_os-prober 30_uefi-firmware; do chmod -x "/etc/grub.d/$x" 2>/dev/null || true; done
    # o mesmo nome em Configurações, Sobre o sistema; os arquivos do CachyOS não são tocados
    guardar /etc/xdg/kcm-about-distrorc sobre
    mkdir -p /etc/xdg; printf '[General]\nName=MarinhaOS\nVariant=sobre CachyOS\n' > /etc/xdg/kcm-about-distrorc
    if menu_novo; then diz "Menu do GRUB pronto:"; grep -E "^(menuentry|submenu) " /boot/grub/grub.cfg | sed "s/^[a-z]* '\([^']*\)'.*/    \1/"
    else diz "O menu novo não passou na conferência. Voltando ao que era."; desfazer_grub; fi
  else diz "Este computador não usa o GRUB (o CachyOS também oferece systemd-boot, Limine e rEFInd). Menu mantido como está."; fi
fi
# ------------------------------------------------------------------ 2. a subida: Plymouth
if quer plymouth; then
  if tem plymouth-set-default-theme; then
    if [ ! -e "$guarda/plymouth-tema" ]; then mkdir -p "$guarda"; plymouth-set-default-theme > "$guarda/plymouth-tema"; fi
    # a fonte precisa estar no sistema para entrar na imagem de início
    install -Dm644 "$aqui/../fontes/TitanOne-Regular.ttf" /usr/share/fonts/ocean-edition/TitanOne-Regular.ttf; tem fc-cache && fc-cache /usr/share/fonts >/dev/null 2>&1 || true
    rm -rf /usr/share/plymouth/themes/ocean-edition; cp -r "$aqui/plymouth/ocean-edition" /usr/share/plymouth/themes/
    plymouth-set-default-theme ocean-edition
    if [ -f /etc/mkinitcpio.conf ]; then
      guardar /etc/mkinitcpio.conf mkinitcpio
      # o plymouth entra logo depois do udev ou do systemd, antes de quem pede senha do disco
      grep -Eq '^HOOKS=.*\bplymouth\b' /etc/mkinitcpio.conf || sed -i -E '/^HOOKS=/ s/([( ])(systemd|udev)([ )])/\1\2 plymouth\3/' /etc/mkinitcpio.conf
    fi
    if [ -f /etc/default/grub ] && ! grep -Eq '^GRUB_CMDLINE_LINUX(_DEFAULT)?=.*\bsplash\b' /etc/default/grub; then
      guardar /etc/default/grub grub-default
      sed -i -E "s/^(GRUB_CMDLINE_LINUX_DEFAULT=)([\"'])(.*)\2/\1\2\3 splash\2/" /etc/default/grub
      if tem grub-mkconfig; then menu_novo || diz "Atenção: rode sudo grub-mkconfig -o /boot/grub/grub.cfg"; fi
    elif [ ! -f /etc/default/grub ] && ! grep -qw splash /proc/cmdline; then diz "Falta acrescentar \"quiet splash\" às opções do kernel no seu carregador de boot."; fi
    diz "Refazendo a imagem de início (leva um minuto)…"
    if imagem_de_inicio > "$guarda/imagem.log" 2>&1; then diz "Animação de início pronta."; else diz "A imagem de início reclamou de algo: veja $guarda/imagem.log"; fi
  else diz "Para a animação de início: sudo pacman -S plymouth, e rode isto de novo."; fi
fi
# ------------------------------------------------------------------ 3. a superfície: tela de entrada
if quer login; then
  mkdir -p "$guarda"
  em_uso="$(basename "$(readlink -f /etc/systemd/system/display-manager.service 2>/dev/null || true)" .service)"
  if [ "$em_uso" = plasmalogin ] && [ $usar_sddm = 1 ]; then
    tem sddm || { echo "Falta instalar: sudo pacman -S sddm" >&2; exit 1; }
    systemctl disable plasmalogin.service >/dev/null 2>&1 || true; systemctl enable --force sddm.service >/dev/null 2>&1
    echo plasmalogin-trocado > "$guarda/login"; em_uso=sddm
  fi
  if [ "$em_uso" = sddm ] || { [ -z "$em_uso" ] && tem sddm; }; then
    [ -e "$guarda/login" ] || echo sddm > "$guarda/login"
    rm -rf /usr/share/sddm/themes/ocean-edition; cp -r "$aqui/sddm/ocean-edition" /usr/share/sddm/themes/
    install -Dm644 "$aqui/../fontes/TitanOne-Regular.ttf" "$aqui/../fontes/Nunito.ttf" -t /usr/share/sddm/themes/ocean-edition/fontes/
    mkdir -p /etc/sddm.conf.d; printf '[Theme]\nCurrent=ocean-edition\n' > /etc/sddm.conf.d/zz-ocean-edition.conf
    diz "Tela de entrada pronta (SDDM)."
  elif [ "$em_uso" = plasmalogin ]; then
    # o Plasma Login não aceita temas; dá para pôr o nosso fundo
    [ -e "$guarda/login" ] || echo plasmalogin > "$guarda/login"
    guardar /etc/plasmalogin.conf plasmalogin
    install -Dm644 "$aqui/sddm/ocean-edition/fundo.png" /usr/share/wallpapers/OceanEditionEntrada/contents/images/3840x2160.png
    printf '{"KPlugin":{"Id":"OceanEditionEntrada","Name":"Ocean Edition - Superfície","License":"CC-BY-4.0"}}\n' > /usr/share/wallpapers/OceanEditionEntrada/metadata.json
    kwriteconfig6 --file /etc/plasmalogin.conf --group Greeter --key WallpaperPluginId org.kde.image
    kwriteconfig6 --file /etc/plasmalogin.conf --group Greeter --group Wallpaper --group org.kde.image --group General --key Image file:///usr/share/wallpapers/OceanEditionEntrada/
    diz "Este computador usa o Plasma Login, que não aceita temas: pus o fundo do mar nele."
    diz "Para a tela de tinta completa: sudo pacman -S sddm && sudo $0 login --usar-sddm"
  else diz "Tela de entrada não reconhecida (${em_uso:-nenhuma}). Mantida como está."; fi
fi
diz "Para desfazer: sudo $0 --desfazer"
