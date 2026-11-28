#!/bin/bash
# WAWA OS — parche v0.5 (se aplica sobre una laptop con la v0.4.3, sin volver a grabar la microSD)
#
#   curl -fsSL https://raw.githubusercontent.com/wawalaptop/wawa-os/main/parches/v0.5.sh | sudo bash
#
# Pide la contraseña de root (la del personal de WAWA). Necesita internet. Al final, reinicia.
#
# Qué cambia:
#  1. Íconos WAWA también en la bandeja de la barra (Wi-Fi, volumen, Bluetooth, micrófono,
#     actualizaciones) y en el árbol de carpetas del explorador.
#  2. Menú: el submenú abierto ya no se pinta todo de magenta.
#  3. Sin tarjetas fijas en el escritorio: al entrar se abre la ventana Inicio WAWA.
#  4. Botón "Inicio WAWA" como primer acceso directo de la barra.
set -euo pipefail

if [ "$(id -u)" != 0 ]; then
  echo "Este parche se ejecuta con sudo (pide la contraseña de root)."
  exit 1
fi

RAW="${WAWA_RAW:-https://raw.githubusercontent.com/wawalaptop/wawa-os/main/stage-wawa}"
EST="estudiante"
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

paso() { printf '\n\033[1;35m==> %s\033[0m\n' "$*"; }
bajar() { curl -fsSL "$RAW/$1" -o "$TMP/$(basename "$1")" || { echo "No se pudo descargar $1 (¿hay internet?)"; exit 1; }; }

paso "Descargando archivos del parche"
bajar 07-tema/files/iconos/wawa_iconos.py
bajar 07-tema/files/iconos/generar_iconos.py
bajar 07-tema/files/gtk/wawa-gtk3.css
bajar 07-tema/files/barra-inicio.py
bajar 06-inicio/files/desktop/autostart-wawa-inicio.desktop

paso "1. Íconos WAWA (incluye la bandeja de la barra)"
rm -rf /usr/share/icons/WAWA.nuevo
python3 "$TMP/generar_iconos.py" /usr/share/icons/WAWA.nuevo /
rm -rf /usr/share/icons/WAWA
mv /usr/share/icons/WAWA.nuevo /usr/share/icons/WAWA
command -v gtk-update-icon-cache >/dev/null && gtk-update-icon-cache -f -q /usr/share/icons/WAWA || true

paso "2. Colores de los controles y del menú"
CSS=/usr/share/themes/WAWA/gtk-3.0/gtk.css
if [ -f "$CSS" ]; then
  IMPORT=$(grep -m1 '^@import' "$CSS" || echo '@import url("../../PiXtrix/gtk-3.0/gtk.css");')
  { echo "$IMPORT"; cat "$TMP/wawa-gtk3.css"; } > "$CSS.nuevo" && mv "$CSS.nuevo" "$CSS"
  CSS4=/usr/share/themes/WAWA/gtk-4.0/gtk.css
  if [ -f "$CSS4" ]; then
    IMPORT4=$(grep -m1 '^@import' "$CSS4")
    { echo "$IMPORT4"; cat "$TMP/wawa-gtk3.css"; } > "$CSS4.nuevo" && mv "$CSS4.nuevo" "$CSS4"
  fi
else
  echo "AVISO: no está el tema GTK WAWA (¿es una v0.4.3?). Se omite este paso."
fi

paso "3. Inicio WAWA en ventana al entrar (sin tarjetas fijas en el escritorio)"
rm -f /etc/xdg/autostart/wawa-escritorio.desktop
install -m 644 "$TMP/autostart-wawa-inicio.desktop" /etc/xdg/autostart/wawa-inicio.desktop
pkill -f "wawa_inicio.py --escritorio" 2>/dev/null || true

paso "4. Botón Inicio WAWA en la barra"
install -m 755 "$TMP/barra-inicio.py" /opt/wawa/app/barra_inicio.py
python3 /opt/wawa/app/barra_inicio.py /etc/xdg/wf-panel-pi/wf-panel-pi.ini "/home/$EST/.config/wf-panel-pi/wf-panel-pi.ini"
[ -d "/home/$EST/.config/wf-panel-pi" ] && chown -R "$EST:$EST" "/home/$EST/.config/wf-panel-pi" || true

if [ -f /etc/wawa/version ]; then
  sed -i 's/^WAWA_OS_VERSION=.*/WAWA_OS_VERSION=0.5/' /etc/wawa/version
fi

paso "Listo: WAWA OS 0.5. Reinicia para ver los cambios:  sudo reboot"
