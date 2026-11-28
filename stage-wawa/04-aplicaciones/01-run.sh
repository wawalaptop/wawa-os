#!/bin/bash -e
# Aplicaciones educativas, de programación y utilitarios.
# Para agregar o quitar aplicaciones edita files/paquetes-wawa.txt.

install -d -m 755 "${ROOTFS_DIR}/etc/wawa"
grep -vE '^\s*(#|$)' files/paquetes-wawa.txt > "${ROOTFS_DIR}/var/tmp/paquetes-wawa.txt"

# --- 1. Instalación tolerante: un paquete que falte no detiene la construcción.
on_chroot <<'EOF'
set +e
apt-get update
: > /etc/wawa/paquetes-faltantes.txt
while read -r pkg; do
  echo ">>> Instalando ${pkg}"
  if ! DEBIAN_FRONTEND=noninteractive apt-get install -y "${pkg}"; then
    echo "${pkg}" >> /etc/wawa/paquetes-faltantes.txt
    echo "!!! AVISO: no se pudo instalar ${pkg}"
  fi
done < /var/tmp/paquetes-wawa.txt
rm -f /var/tmp/paquetes-wawa.txt
echo "=== Paquetes que faltaron ==="
cat /etc/wawa/paquetes-faltantes.txt
exit 0
EOF
log "Paquetes faltantes: $(tr '\n' ' ' < "${ROOTFS_DIR}/etc/wawa/paquetes-faltantes.txt")"

# --- 2. Grabador de pantalla (Botspot Screen Recorder, GPL-3.0), versión fija.
on_chroot <<EOF
set -e
rm -rf /opt/botspot-screen-recorder
git clone "${WAWA_BSR_REPO}" /opt/botspot-screen-recorder
git -C /opt/botspot-screen-recorder checkout -q "${WAWA_BSR_COMMIT}"
# Sin install.sh no intenta actualizarse ni pedir sudo (las WAWA trabajan sin internet).
rm -f /opt/botspot-screen-recorder/install.sh
chmod 755 /opt/botspot-screen-recorder/screen-recorder.sh
EOF

# BSR necesita wf-recorder 0.5.0 o superior. Si Debian trae una versión anterior,
# se compila aquí (en la construcción, no en la laptop del estudiante).
on_chroot <<'EOF'
set +e
v="$(wf-recorder -v 2>/dev/null | awk '{print $2}')"
if [ -z "$v" ] || dpkg --compare-versions "$v" lt 0.5.0; then
  echo ">>> Compilando wf-recorder (versión instalada: ${v:-ninguna})"
  apt-get install -y libwayland-dev wayland-protocols libavutil-dev libavfilter-dev \
    libavdevice-dev libavcodec-dev libavformat-dev libswscale-dev libpulse-dev \
    libgbm-dev libpipewire-0.3-dev libdrm-dev &&
  rm -rf /tmp/wf-recorder &&
  git clone --depth 1 --branch v0.5.0 https://github.com/ammen99/wf-recorder /tmp/wf-recorder &&
  cd /tmp/wf-recorder && meson setup build --prefix=/usr/local --buildtype=release &&
  ninja -C build && ninja -C build install || echo "wf-recorder" >> /etc/wawa/paquetes-faltantes.txt
  rm -rf /tmp/wf-recorder
fi
exit 0
EOF

install -m 755 files/wawa-captura "${ROOTFS_DIR}/usr/local/bin/wawa-captura"
install -m 644 files/wawa-captura.desktop "${ROOTFS_DIR}/usr/share/applications/wawa-captura.desktop"
install -m 644 files/wawa-grabador.desktop "${ROOTFS_DIR}/usr/share/applications/wawa-grabador.desktop"

# --- 3. VS Code: sin aceleración gráfica (en la Pi 4 va más fluido) y sin telemetría.
for home in "${ROOTFS_DIR}/etc/skel" "${ROOTFS_DIR}/home/${FIRST_USER_NAME}"; do
  install -d -m 755 "${home}/.vscode" "${home}/.config/Code/User"
  install -m 644 files/vscode-argv.json "${home}/.vscode/argv.json"
  install -m 644 files/vscode-settings.json "${home}/.config/Code/User/settings.json"
done
on_chroot <<EOF
chown -R ${FIRST_USER_NAME}:${FIRST_USER_NAME} /home/${FIRST_USER_NAME}/.vscode /home/${FIRST_USER_NAME}/.config
EOF

# --- 4. Chromium: privacidad básica (las ventanas de EDUCAT IA y Biblioteca lo usan).
install -d -m 755 "${ROOTFS_DIR}/etc/chromium/policies/managed"
cat > "${ROOTFS_DIR}/etc/chromium/policies/managed/wawa.json" <<'EOF'
{
  "DefaultBrowserSettingEnabled": false,
  "MetricsReportingEnabled": false,
  "PasswordManagerEnabled": false
}
EOF

# --- 5. Limpieza para reducir el tamaño de la imagen.
on_chroot <<'EOF'
apt-get -y autoremove --purge
apt-get clean
rm -rf /tmp/*
EOF
