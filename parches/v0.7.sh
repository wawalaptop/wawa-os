#!/bin/bash
# WAWA OS — parche v0.7 (se aplica sobre una laptop con la v0.5, sin volver a grabar la microSD)
#
#   curl -fsSL https://raw.githubusercontent.com/wawalaptop/wawa-os/main/parches/v0.7.sh | sudo bash
#
# Pide la contraseña de root (la del personal de WAWA). Necesita internet (~700 MB la primera
# vez: modelo, voces y lector de la Wikipedia). Al final, reinicia.
#
# Qué cambia:
#  1. EDUCAT IA local usa Qwen 3.5 0.8B (ganador de la prueba en la Pi de 4 GB).
#     Si ya corriste el kit de prueba, reutiliza el modelo descargado (no baja nada).
#  2. Modo automático: con internet usa EDUCAT IA en línea; sin internet, el modelo
#     de la laptop. Antes, en las laptops de 4 GB solo funcionaba en línea.
#  3. Instrucción del tutor más corta: la primera respuesta empieza antes.
#  4. Se borran los modelos que perdieron la prueba (Qwen 2.5 1.5B, Gemma 3, MiniCPM5).
#  5. Nuevo:  su -c 'wawa-contenido descargar mini'  baja la Wikipedia en español.
#  6. EDUCAT IA sin conexión: chat educativo con fuentes de la Wikipedia local y calculadora,
#     traductor de inglés, buscador de la Wikipedia y voz (Piper). Con internet, EDUCAT IA
#     abre NOVA (nova.iaeducat.com). En el menú: "EDUCAT IA sin conexión" para usarla siempre.
#  7. Conversaciones y palabras guardadas en SQLite (/var/lib/wawa/educat): no se pierden al
#     reiniciar, ni con la protección de la microSD activa (servicio wawa-datos).
#  8. Wawabot: "Ocultar por hoy" y "No mostrar más"; la parte transparente ya no tapa clics.
#     Se vuelve a mostrar desde Ayuda de WAWA.
set -euo pipefail

if [ "$(id -u)" != 0 ]; then
  echo "Este parche se ejecuta con sudo (pide la contraseña de root)."
  exit 1
fi
if grep -q " / overlay" /proc/mounts; then
  echo "La protección de la microSD está activa y los cambios se perderían al reiniciar."
  echo "Primero: su -c 'wawa-proteger off', reinicia y vuelve a correr el parche."
  exit 1
fi

RAW="${WAWA_RAW:-https://raw.githubusercontent.com/wawalaptop/wawa-os/main/stage-wawa}"
EST="estudiante"
IA=/opt/wawa/ia
NUEVO="qwen3.5-0.8b-q4_k_m.gguf"
URL="https://huggingface.co/unsloth/Qwen3.5-0.8B-GGUF/resolve/main/Qwen3.5-0.8B-Q4_K_M.gguf"
PRUEBA="/home/$EST/prueba-ia/modelos"
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

paso() { printf '\n\033[1;35m==> %s\033[0m\n' "$*"; }
bajar() { curl -fsSL "$RAW/$1" -o "$TMP/$(basename "$1")" || { echo "No se pudo descargar $1 (¿hay internet?)"; exit 1; }; }

[ -x "$IA/bin/llama-server" ] || { echo "No está EDUCAT IA local ($IA/bin/llama-server)."; exit 1; }

paso "Descargando archivos del parche"
bajar 06-inicio/files/app/wawa_educat.py
bajar 02-educat-ia/files/educat-ia.service
bajar 02-educat-ia/files/educat-ia-ui.json
bajar 03-biblioteca/files/wawa-contenido
bajar 02-educat-ia/files/educat/servidor.py
bajar 02-educat-ia/files/educat/web/index.html
bajar 02-educat-ia/files/wawa-datos
bajar 02-educat-ia/files/wawa-datos.service
bajar 06-inicio/files/app/wawa_wawabot.py
bajar 06-inicio/files/desktop/educat-ia-local.desktop

systemctl stop educat-ia.service 2>/dev/null || true

paso "1. Modelo Qwen 3.5 0.8B"
install -d -m 755 "$IA/modelos"
if [ -s "$IA/modelos/$NUEVO" ]; then
  echo "Ya está instalado."
elif [ -s "$PRUEBA/$NUEVO" ]; then
  echo "Se reutiliza el del kit de prueba."
  mv "$PRUEBA/$NUEVO" "$IA/modelos/$NUEVO"
else
  echo "Descargando (~510 MB; si se corta, vuelve a correr el parche y sigue donde quedó)..."
  curl -fL --retry 5 --retry-delay 10 -C - -o "$IA/modelos/$NUEVO.part" "$URL"
  mv "$IA/modelos/$NUEVO.part" "$IA/modelos/$NUEVO"
fi
chown root:root "$IA/modelos/$NUEVO"
chmod 644 "$IA/modelos/$NUEVO"
ln -sfn "$NUEVO" "$IA/modelos/modelo.gguf"

paso "2. Servicio y modo automático"
install -m 644 "$TMP/educat-ia.service" /etc/systemd/system/educat-ia.service
AYUDA=$("$IA/bin/llama-server" --help 2>&1 || true)
if ! grep -q -- '--chat-template-kwargs' <<<"$AYUDA"; then
  sed -i '/--chat-template-kwargs/d' /etc/systemd/system/educat-ia.service
  echo "(este llama.cpp no tiene --chat-template-kwargs; se omite)"
fi
systemctl daemon-reload
install -m 644 "$TMP/wawa_educat.py" /opt/wawa/app/wawa_educat.py
sed -i 's/^IA_MODO=.*/IA_MODO=auto/' /etc/wawa/educat-ia.env

paso "3. Instrucción del tutor"
install -m 644 "$TMP/educat-ia-ui.json" /etc/wawa/educat-ia-ui.json

paso "4. Probando que el modelo arranca"
systemctl start educat-ia.service
PUERTO=$(sed -n 's/^IA_PUERTO=//p' /etc/wawa/educat-ia.env); PUERTO=${PUERTO:-8080}
ok=0
for _ in $(seq 1 60); do
  if curl -fs "http://127.0.0.1:$PUERTO/health" >/dev/null 2>&1; then ok=1; break; fi
  sleep 2
done
systemctl stop educat-ia.service
if [ "$ok" = 1 ]; then
  echo "✔ EDUCAT IA local arranca con Qwen 3.5 0.8B."
else
  echo "✘ No arrancó. Se vuelve al modelo anterior si sigue en la laptop."
  ANTERIOR=$(ls "$IA/modelos"/*.gguf 2>/dev/null | grep -v -e "$NUEVO" -e modelo.gguf | head -1 || true)
  [ -n "$ANTERIOR" ] && ln -sfn "$(basename "$ANTERIOR")" "$IA/modelos/modelo.gguf"
  echo "Revisa: journalctl -u educat-ia -n 40"
  exit 1
fi

paso "5. Borrando los modelos que perdieron la prueba"
for f in "$IA"/modelos/*.gguf; do
  case "$(basename "$f")" in "$NUEVO"|modelo.gguf) ;; *) echo "  - $(basename "$f")"; rm -f "$f" ;; esac
done
rm -f "$PRUEBA"/gemma-3-1b-it-q4_k_m.gguf* "$PRUEBA"/minicpm5-1b-q4_k_m.gguf* "$PRUEBA"/qwen2.5-*.gguf*

paso "6. Biblioteca: comando para bajar la Wikipedia"
install -m 755 "$TMP/wawa-contenido" /usr/local/bin/wawa-contenido

paso "7. EDUCAT IA sin conexión"
EDU=/opt/wawa/educat
install -d -m 755 "$EDU/web"
install -m 644 "$TMP/servidor.py" "$EDU/servidor.py"
install -m 644 "$TMP/index.html" "$EDU/web/index.html"
install -m 644 "$TMP/educat-ia-local.desktop" /usr/share/applications/educat-ia-local.desktop
if ! python3 -c "import sys; sys.path.insert(0, '$EDU/lib'); import libzim.reader" 2>/dev/null; then
  python3 -m pip --version >/dev/null 2>&1 || { apt-get update -qq && apt-get install -y -qq python3-pip; }
  rm -rf "${EDU:?}/lib"
  python3 -m pip install --quiet --no-cache-dir --break-system-packages --target "$EDU/lib" "libzim==4.1.0"
fi
python3 -c "import sys; sys.path.insert(0, '$EDU/lib'); import libzim.reader; print('  lector de la Wikipedia: listo')"
# Con internet, EDUCAT IA abre NOVA
if ! grep -q '^IA_URL=..*' /etc/wawa/educat-ia.env; then
  if grep -q '^IA_URL=' /etc/wawa/educat-ia.env; then
    sed -i 's|^IA_URL=.*|IA_URL=https://nova.iaeducat.com|' /etc/wawa/educat-ia.env
  else
    echo 'IA_URL=https://nova.iaeducat.com' >> /etc/wawa/educat-ia.env
  fi
fi

paso "8. Voz (Piper)"
VOZ=/opt/wawa/voz
HF=https://huggingface.co/rhasspy/piper-voices/resolve/main
install -d -m 755 "$VOZ/voces"
if [ ! -x "$VOZ/piper/piper" ]; then
  curl -fL --retry 5 -o "$TMP/piper.tgz" https://github.com/rhasspy/piper/releases/download/2023.11.14-2/piper_linux_aarch64.tar.gz
  tar -xzf "$TMP/piper.tgz" -C "$VOZ"
fi
for v in es/es_MX/ald/medium/es_MX-ald-medium en/en_US/lessac/medium/en_US-lessac-medium; do
  n=$(basename "$v")
  for ext in onnx onnx.json; do
    [ -s "$VOZ/voces/$n.$ext" ] && continue
    curl -fL --retry 5 -C - -o "$VOZ/voces/$n.$ext.part" "$HF/$v.$ext"
    mv "$VOZ/voces/$n.$ext.part" "$VOZ/voces/$n.$ext"
  done
done
chmod -R a+rX "$VOZ"
if echo "Hola, soy EDUCAT." | "$VOZ/piper/piper" --model "$VOZ/voces/es_MX-ald-medium.onnx" --output_file "$TMP/prueba.wav" --quiet 2>/dev/null; then
  echo "  ✔ La voz funciona."
else
  echo "  AVISO: la voz no respondió en la prueba (EDUCAT funciona igual, sin el botón Escuchar)."
fi

paso "9. Conversaciones que no se pierden"
install -m 755 "$TMP/wawa-datos" /usr/local/sbin/wawa-datos
install -m 644 "$TMP/wawa-datos.service" /etc/systemd/system/wawa-datos.service
systemctl daemon-reload
systemctl enable --now wawa-datos.service || true
[ -d /var/lib/wawa/educat ] || /usr/local/sbin/wawa-datos
echo "  Las conversaciones se guardan en /var/lib/wawa/educat/educat.db"

paso "10. Wawabot"
install -m 644 "$TMP/wawa_wawabot.py" /opt/wawa/app/wawa_wawabot.py

if [ -f /etc/wawa/version ]; then
  sed -i 's/^WAWA_OS_VERSION=.*/WAWA_OS_VERSION=0.7/' /etc/wawa/version
fi

paso "Listo: WAWA OS 0.7. Reinicia:  sudo reboot"
echo "Para probar EDUCAT IA sin conexión con internet encendido: menú → Educación → EDUCAT IA sin conexión."
echo "Wikipedia en español (~3 GB):  su -c 'wawa-contenido descargar mini'   o desde una USB:"
echo "  su -c 'wawa-contenido /media/estudiante/USB/wikipedia_es_all_mini_….zim'"
