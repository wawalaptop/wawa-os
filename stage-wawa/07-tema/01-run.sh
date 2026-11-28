#!/bin/bash -e
# Tema WAWA para todo el sistema: íconos propios, ventanas (labwc), controles (GTK),
# diálogo de apagado propio y sudo con la contraseña de root.

EST_USER="${FIRST_USER_NAME}"
TEMA="${ROOTFS_DIR}/usr/share/themes/WAWA"

# --- 1. Papirus: base para los íconos que WAWA no dibuja (tolerante si no existe) ---
on_chroot <<'EOF'
apt-get install -y --no-install-recommends papirus-icon-theme || echo "AVISO: papirus-icon-theme no disponible; se usarán los íconos de Raspberry Pi como respaldo"
EOF

# --- 2. Tema de íconos WAWA (se genera según los programas instalados) ---
install -d -m 755 "${ROOTFS_DIR}/var/tmp/wawa-iconos"
install -m 644 files/iconos/*.py "${ROOTFS_DIR}/var/tmp/wawa-iconos/"
rm -rf "${ROOTFS_DIR}/usr/share/icons/WAWA"
on_chroot <<'EOF'
python3 /var/tmp/wawa-iconos/generar_iconos.py /usr/share/icons/WAWA /
if command -v gtk-update-icon-cache >/dev/null; then gtk-update-icon-cache -f -q /usr/share/icons/WAWA || true; fi
rm -rf /var/tmp/wawa-iconos
EOF

# --- 3. Tema GTK WAWA: se monta encima del tema de Raspberry Pi OS ---
BASE=""
for cand in PiXtrix PiXflat; do
  if [ -f "${ROOTFS_DIR}/usr/share/themes/${cand}/gtk-3.0/gtk.css" ]; then BASE="${cand}"; break; fi
done
if [ -z "${BASE}" ]; then
  cand=$(ls -d "${ROOTFS_DIR}"/usr/share/themes/PiX*/gtk-3.0 2>/dev/null | head -n1 || true)
  [ -n "${cand}" ] && BASE=$(basename "$(dirname "${cand}")")
fi
rm -rf "${TEMA}"
install -d -m 755 "${TEMA}/gtk-3.0" "${TEMA}/labwc"
{
  if [ -n "${BASE}" ]; then
    echo "@import url(\"../../${BASE}/gtk-3.0/gtk.css\");"
  else
    echo '@import url("resource:///org/gtk/libgtk/theme/Adwaita/gtk-contained.css");'
  fi
  cat files/gtk/wawa-gtk3.css
} > "${TEMA}/gtk-3.0/gtk.css"
if [ -n "${BASE}" ] && [ -f "${ROOTFS_DIR}/usr/share/themes/${BASE}/gtk-4.0/gtk.css" ]; then
  install -d -m 755 "${TEMA}/gtk-4.0"
  { echo "@import url(\"../../${BASE}/gtk-4.0/gtk.css\");"; cat files/gtk/wawa-gtk3.css; } > "${TEMA}/gtk-4.0/gtk.css"
fi
cat > "${TEMA}/index.theme" <<'EOF'
[Desktop Entry]
Type=X-GNOME-Metatheme
Name=WAWA
Comment=Tema de WAWA Laptop
Encoding=UTF-8

[X-GNOME-Metatheme]
GtkTheme=WAWA
IconTheme=WAWA
EOF
log "Tema GTK WAWA sobre: ${BASE:-Adwaita}"

# --- 4. Ventanas (labwc): barra de título blanca, borde magenta, botones de colores ---
install -m 644 files/labwc/themerc files/labwc/*.svg "${TEMA}/labwc/"

# --- 5. Activar el tema por defecto (sistema y usuario estudiante) ---
FUENTE="URW Gothic 11"
for d in gtk-3.0 gtk-4.0; do
  install -d -m 755 "${ROOTFS_DIR}/etc/${d}"
  cat > "${ROOTFS_DIR}/etc/${d}/settings.ini" <<EOF
[Settings]
gtk-theme-name=WAWA
gtk-icon-theme-name=WAWA
gtk-font-name=${FUENTE}
EOF
done

install -d -m 755 "${ROOTFS_DIR}/etc/dconf/profile" "${ROOTFS_DIR}/etc/dconf/db/local.d"
printf 'user-db:user\nsystem-db:local\n' > "${ROOTFS_DIR}/etc/dconf/profile/user"
cat > "${ROOTFS_DIR}/etc/dconf/db/local.d/00-wawa" <<EOF
[org/gnome/desktop/interface]
gtk-theme='WAWA'
icon-theme='WAWA'
font-name='${FUENTE}'
EOF
on_chroot <<'EOF'
if command -v dconf >/dev/null; then dconf update || true; fi
EOF

# labwc: el nombre del tema va en rc.xml (sistema y, si existe, el del usuario)
install -m 644 files/poner-tema-labwc.py "${ROOTFS_DIR}/opt/wawa/app/poner_tema_labwc.py"   # lo usa wawa-sesion
install -d -m 755 "${ROOTFS_DIR}/var/tmp/wawa-labwc"
install -m 755 files/poner-tema-labwc.py "${ROOTFS_DIR}/var/tmp/wawa-labwc/"
on_chroot <<EOF
python3 /var/tmp/wawa-labwc/poner-tema-labwc.py WAWA /etc/xdg/labwc/rc.xml /etc/skel/.config/labwc/rc.xml /home/${EST_USER}/.config/labwc/rc.xml
rm -rf /var/tmp/wawa-labwc
EOF

for home in "${ROOTFS_DIR}/etc/skel" "${ROOTFS_DIR}/home/${EST_USER}"; do
  install -d -m 755 "${home}/.config/gtk-3.0" "${home}/.config/gtk-4.0" "${home}/.config/labwc" "${home}/.config/xsettingsd"
  cp "${ROOTFS_DIR}/etc/gtk-3.0/settings.ini" "${home}/.config/gtk-3.0/settings.ini"
  cp "${ROOTFS_DIR}/etc/gtk-4.0/settings.ini" "${home}/.config/gtk-4.0/settings.ini"
  install -m 644 files/labwc/themerc "${home}/.config/labwc/themerc-override"
  cat > "${home}/.config/xsettingsd/xsettingsd.conf" <<EOF
Net/ThemeName "WAWA"
Net/IconThemeName "WAWA"
Gtk/FontName "${FUENTE}"
EOF
done
on_chroot <<EOF
chown -R ${EST_USER}:${EST_USER} /home/${EST_USER}/.config
EOF

# --- 5b. Botón "Inicio WAWA" en la barra, delante de los demás accesos directos ---
install -m 755 files/barra-inicio.py "${ROOTFS_DIR}/opt/wawa/app/barra_inicio.py"
on_chroot <<EOF
python3 /opt/wawa/app/barra_inicio.py /etc/xdg/wf-panel-pi/wf-panel-pi.ini /home/${EST_USER}/.config/wf-panel-pi/wf-panel-pi.ini
EOF

# --- 6. Diálogo de apagado propio en lugar de "Opciones de apagado" de Raspberry Pi ---
for viejo in /usr/bin/pishutdown /usr/bin/lxde-pi-shutdown-helper; do
  if [ -x "${ROOTFS_DIR}${viejo}" ] && ! [ -e "${ROOTFS_DIR}${viejo}.raspberrypi" ]; then
    on_chroot <<EOF
dpkg-divert --local --rename --divert ${viejo}.raspberrypi --add ${viejo}
EOF
    printf '#!/bin/sh\n# WAWA: reemplaza el diálogo de apagado de Raspberry Pi (el original quedó en %s.raspberrypi)\nexec /usr/local/bin/wawa-apagar "$@"\n' "${viejo}" > "${ROOTFS_DIR}${viejo}"
    chmod 755 "${ROOTFS_DIR}${viejo}"
    log "Apagado: ${viejo} ahora abre wawa-apagar"
  fi
done

# --- 7. sudo para el estudiante, pero pidiendo la contraseña de ROOT ---
# Así funciona la costumbre de escribir "sudo apt install ...", y solo el personal
# de WAWA (que conoce la contraseña de root) puede instalar o cambiar el sistema.
cat > "${ROOTFS_DIR}/etc/sudoers.d/50-wawa-estudiante" <<EOF
# WAWA OS: el estudiante puede usar sudo, pero se le pide la contraseña de root.
Defaults:${EST_USER} rootpw
Defaults:${EST_USER} passprompt="Contraseña de administrador (root): "
Defaults:${EST_USER} badpass_message="Esa no es la contraseña de administrador. Pide ayuda al personal de WAWA."
${EST_USER} ALL=(ALL:ALL) ALL
EOF
chmod 440 "${ROOTFS_DIR}/etc/sudoers.d/50-wawa-estudiante"
on_chroot <<'EOF'
visudo -cf /etc/sudoers.d/50-wawa-estudiante || { echo "ERROR en sudoers; se elimina"; rm -f /etc/sudoers.d/50-wawa-estudiante; }
EOF
