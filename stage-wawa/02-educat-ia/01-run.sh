#!/bin/bash -e
# EDUCAT IA offline: llama.cpp (llama-server) + modelo GGUF + servicio systemd.
# El servidor solo escucha en 127.0.0.1: nada sale de la laptop.

IA_DIR="/opt/wawa/ia"
MODELO="${WAWA_MODELO_ARCHIVO:?Falta WAWA_MODELO_ARCHIVO en config}"
CACHE="files/modelos/${MODELO}"

install -d -m 755 "${ROOTFS_DIR}${IA_DIR}/bin" "${ROOTFS_DIR}${IA_DIR}/modelos"

# --- 1. Modelo: se usa la copia local si existe; si no, se descarga (en el host,
#        más rápido que dentro del chroot emulado).
if [ ! -s "${CACHE}" ]; then
  log "Descargando modelo ${MODELO}"
  curl -fL --retry 5 --retry-delay 10 -o "${CACHE}.part" "${WAWA_MODELO_URL:?Falta WAWA_MODELO_URL}"
  mv "${CACHE}.part" "${CACHE}"
fi
if [ -n "${WAWA_MODELO_SHA256:-}" ]; then
  echo "${WAWA_MODELO_SHA256}  ${CACHE}" | sha256sum -c -
fi
log "SHA256 del modelo: $(sha256sum "${CACHE}" | cut -d' ' -f1)"
install -m 644 "${CACHE}" "${ROOTFS_DIR}${IA_DIR}/modelos/${MODELO}"
ln -sf "${MODELO}" "${ROOTFS_DIR}${IA_DIR}/modelos/modelo.gguf"

# --- 2. Compilar llama-server para la CPU de la Pi 4 (Cortex-A72).
#        GGML_NATIVE=OFF es obligatorio: si no, se optimiza para la máquina que
#        construye (p. ej. un servidor ARM moderno) y la Pi 4 fallaría con
#        "Illegal instruction".
on_chroot <<EOF
set -e
rm -rf /tmp/llama.cpp
git clone --depth 1 --branch "${WAWA_LLAMA_REF:-v1.1.0}" "${WAWA_LLAMA_REPO}" /tmp/llama.cpp
cmake -S /tmp/llama.cpp -B /tmp/llama.cpp/build \
  -DCMAKE_BUILD_TYPE=Release \
  -DGGML_NATIVE=OFF \
  -DGGML_CPU_ARM_ARCH="${WAWA_LLAMA_ARCH:-armv8-a}" \
  -DGGML_CCACHE=OFF \
  -DBUILD_SHARED_LIBS=OFF \
  -DLLAMA_BUILD_TESTS=OFF \
  -DLLAMA_BUILD_EXAMPLES=OFF \
  -DLLAMA_OPENSSL=OFF
cmake --build /tmp/llama.cpp/build --target llama-server -j "\$(nproc)"
install -m 755 /tmp/llama.cpp/build/bin/llama-server ${IA_DIR}/bin/llama-server
git -C /tmp/llama.cpp rev-parse HEAD > ${IA_DIR}/LLAMA_CPP_COMMIT
rm -rf /tmp/llama.cpp

# Usuario de sistema sin privilegios para el servicio
if ! id -u educat-ia >/dev/null 2>&1; then
  useradd --system --no-create-home --home-dir ${IA_DIR} --shell /usr/sbin/nologin educat-ia
fi
EOF

# --- 3. Configuración, servicio, lanzador y acceso directo.
install -d -m 755 "${ROOTFS_DIR}/etc/wawa"
install -m 644 files/educat-ia-ui.json "${ROOTFS_DIR}/etc/wawa/educat-ia-ui.json"
cat > "${ROOTFS_DIR}/etc/wawa/educat-ia.env" <<EOF
# Parámetros de EDUCAT IA (editar como root y luego: systemctl restart educat-ia)
IA_MODELO=${IA_DIR}/modelos/modelo.gguf
IA_PUERTO=${WAWA_IA_PUERTO:-8080}
IA_CONTEXTO=${WAWA_IA_CONTEXTO:-4096}
IA_HILOS=${WAWA_IA_HILOS:-4}
EOF

install -m 644 files/educat-ia.service "${ROOTFS_DIR}/etc/systemd/system/educat-ia.service"
install -m 755 files/wawa-educat-ia    "${ROOTFS_DIR}/usr/local/bin/wawa-educat-ia"
install -d -m 755 "${ROOTFS_DIR}/usr/share/wawa"
install -m 644 files/educat-ia.svg     "${ROOTFS_DIR}/usr/share/wawa/educat-ia.svg"
install -m 644 files/educat-ia.desktop "${ROOTFS_DIR}/usr/share/applications/educat-ia.desktop"

if [ "${WAWA_IA_AUTOSTART:-1}" = "1" ]; then
  install -d -m 755 "${ROOTFS_DIR}/etc/xdg/autostart"
  install -m 644 files/educat-ia.desktop "${ROOTFS_DIR}/etc/xdg/autostart/educat-ia.desktop"
fi

on_chroot <<EOF
systemctl enable educat-ia.service
EOF
