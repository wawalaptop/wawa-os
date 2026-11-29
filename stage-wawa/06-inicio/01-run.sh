#!/bin/bash -e
# Inicio WAWA (pantalla de inicio nativa), Wawabot con tutorial y preguntas frecuentes,
# y el lanzador de EDUCAT IA. Todo en GTK: liviano, sin navegador abierto todo el tiempo.

APP="/opt/wawa/app"
rm -rf "${ROOTFS_DIR}${APP}"
install -d -m 755 "${ROOTFS_DIR}${APP}/assets/iconos"
install -m 644 files/app/*.py "${ROOTFS_DIR}${APP}/"
install -m 644 files/app/assets/*.png "${ROOTFS_DIR}${APP}/assets/"
install -m 644 files/app/assets/iconos/*.svg "${ROOTFS_DIR}${APP}/assets/iconos/"

# Configuración editable por root: tarjetas del inicio, tutorial y preguntas.
install -d -m 755 "${ROOTFS_DIR}/etc/wawa"
for f in inicio.json tutorial.json preguntas.json; do
  install -m 644 "files/config/${f}" "${ROOTFS_DIR}/etc/wawa/${f}"
done

install -m 755 files/bin/* "${ROOTFS_DIR}/usr/local/bin/"

install -m 644 files/desktop/wawa-inicio.desktop "${ROOTFS_DIR}/usr/share/applications/"
install -m 644 files/desktop/wawa-ayuda.desktop "${ROOTFS_DIR}/usr/share/applications/"
install -m 644 files/desktop/educat-ia.desktop "${ROOTFS_DIR}/usr/share/applications/"
install -m 644 files/desktop/educat-ia-local.desktop "${ROOTFS_DIR}/usr/share/applications/"
install -m 644 files/desktop/wawa-apagar.desktop "${ROOTFS_DIR}/usr/share/applications/"

install -d -m 755 "${ROOTFS_DIR}/etc/xdg/autostart"
rm -f "${ROOTFS_DIR}/etc/xdg/autostart/educat-ia.desktop"   # de la v0.2
# v0.5: al entrar se abre la ventana Inicio WAWA (las tarjetas fijas en el escritorio estorbaban).
# wawa-escritorio sigue instalado por si se quiere volver a usar.
rm -f "${ROOTFS_DIR}/etc/xdg/autostart/wawa-escritorio.desktop"
for n in sesion inicio wawabot; do
  install -m 644 "files/desktop/autostart-wawa-${n}.desktop" "${ROOTFS_DIR}/etc/xdg/autostart/wawa-${n}.desktop"
done

# Carpeta "Mis trabajos" como carpeta de documentos del estudiante.
for home in "${ROOTFS_DIR}/etc/skel" "${ROOTFS_DIR}/home/${FIRST_USER_NAME}"; do
  install -d -m 755 "${home}/Mis trabajos" "${home}/.config"
  cat > "${home}/.config/user-dirs.dirs" <<'EOF'
XDG_DESKTOP_DIR="$HOME/Escritorio"
XDG_DOCUMENTS_DIR="$HOME/Mis trabajos"
XDG_DOWNLOAD_DIR="$HOME/Descargas"
XDG_MUSIC_DIR="$HOME/Música"
XDG_PICTURES_DIR="$HOME/Imágenes"
XDG_VIDEOS_DIR="$HOME/Vídeos"
XDG_TEMPLATES_DIR="$HOME/Plantillas"
XDG_PUBLICSHARE_DIR="$HOME/Público"
EOF
done
on_chroot <<EOF
chown -R ${FIRST_USER_NAME}:${FIRST_USER_NAME} "/home/${FIRST_USER_NAME}/Mis trabajos" "/home/${FIRST_USER_NAME}/.config"
python3 -m py_compile ${APP}/*.py
EOF
