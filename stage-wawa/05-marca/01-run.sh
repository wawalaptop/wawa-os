#!/bin/bash -e
# Identidad visual WAWA: fondos, fuentes del manual de marca y pantalla de arranque.

# --- Fondos (1920x1200; se recortan solos a 16:9 o 16:10) ---
install -d -m 755 "${ROOTFS_DIR}/usr/share/wawa/fondos"
install -m 644 files/fondos/*.png "${ROOTFS_DIR}/usr/share/wawa/fondos/"

# --- Fuentes: Century Gothic -> URW Gothic, Arial -> Liberation Sans ---
install -m 644 files/60-wawa-fuentes.conf "${ROOTFS_DIR}/etc/fonts/conf.d/60-wawa-fuentes.conf"

# --- Pantalla de arranque (Plymouth), solo si el sistema la usa ---
install -d -m 755 "${ROOTFS_DIR}/usr/share/plymouth/themes/wawa"
install -m 644 files/plymouth/* "${ROOTFS_DIR}/usr/share/plymouth/themes/wawa/"
on_chroot <<'EOF'
set +e
if command -v plymouth-set-default-theme >/dev/null; then
  plymouth-set-default-theme wawa
  if [ -x /usr/sbin/update-initramfs ] && ls /boot/initrd.img-* >/dev/null 2>&1; then
    update-initramfs -u -k all
  fi
  echo "Tema de arranque WAWA activado"
else
  echo "AVISO: plymouth no está instalado; se mantiene el arranque estándar"
fi
exit 0
EOF
