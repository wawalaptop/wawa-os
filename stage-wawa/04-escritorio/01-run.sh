#!/bin/bash -e
# Ajustes finales del escritorio y limpieza para reducir el tamaño de la imagen.
# Para quitar aplicaciones, edita 00-packages de esta carpeta.

# Página de inicio local para Chromium (sin internet no hay nada que cargar fuera)
install -d -m 755 "${ROOTFS_DIR}/etc/chromium/policies/managed"
cat > "${ROOTFS_DIR}/etc/chromium/policies/managed/wawa.json" <<'EOF'
{
  "HomepageLocation": "http://127.0.0.1:8080",
  "RestoreOnStartup": 4,
  "RestoreOnStartupURLs": ["http://127.0.0.1:8080"],
  "DefaultBrowserSettingEnabled": false,
  "MetricsReportingEnabled": false,
  "PasswordManagerEnabled": false
}
EOF

on_chroot <<'EOF'
apt-get -y autoremove --purge
apt-get clean
rm -rf /tmp/*
EOF
