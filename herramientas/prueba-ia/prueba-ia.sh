#!/bin/bash
# Kit de prueba de modelos locales para EDUCAT IA — WAWA OS en Raspberry Pi 4
#
#   curl -fsSL https://raw.githubusercontent.com/wawalaptop/wawa-os/main/herramientas/prueba-ia/prueba-ia.sh | bash
#   (prueba rápida de 5 preguntas:  ... | bash -s -- --rapida)
#
# No necesita contraseña de root. Necesita internet solo la primera vez (descarga ~2,5 GB de modelos);
# después funciona sin internet. Deja el informe en "Mis trabajos/prueba-ia/informe.html".
set -euo pipefail

RAW="${WAWA_RAW:-https://raw.githubusercontent.com/wawalaptop/wawa-os/main/herramientas/prueba-ia}"
DIR="$HOME/prueba-ia"
MOD="$DIR/modelos"
mkdir -p "$MOD"

paso() { printf '\n\033[1;35m==> %s\033[0m\n' "$*"; }

# Modelos candidatos (Q4_K_M) — nombre_archivo|url
MODELOS=(
  "qwen3.5-0.8b-q4_k_m.gguf|https://huggingface.co/unsloth/Qwen3.5-0.8B-GGUF/resolve/main/Qwen3.5-0.8B-Q4_K_M.gguf"
  "gemma-3-1b-it-q4_k_m.gguf|https://huggingface.co/ggml-org/gemma-3-1b-it-GGUF/resolve/main/gemma-3-1b-it-Q4_K_M.gguf"
  "minicpm5-1b-q4_k_m.gguf|https://huggingface.co/openbmb/MiniCPM5-1B-GGUF/resolve/main/MiniCPM5-1B-Q4_K_M.gguf"
)

paso "Revisando la WAWA"
[ -x /opt/wawa/ia/bin/llama-server ] || { echo "No está llama-server de EDUCAT IA (/opt/wawa/ia/bin). ¿Es WAWA OS?"; exit 1; }
LIBRE_GB=$(df -BG --output=avail "$HOME" | tail -1 | tr -dc '0-9')
echo "Espacio libre: ${LIBRE_GB} GB · Memoria: $(free -m | awk '/Mem:/{print $2" MB total, "$7" MB disponibles"}')"
[ "${LIBRE_GB:-0}" -ge 4 ] || { echo "Hacen falta al menos 4 GB libres en la microSD."; exit 1; }
if systemctl is-active --quiet educat-ia 2>/dev/null; then
  echo "AVISO: EDUCAT IA local está encendida y ocupa memoria. Ciérrala y espera unos minutos, o reinicia antes de la prueba."
fi

paso "Descargando el kit"
curl -fsSL "$RAW/prueba_ia.py" -o "$DIR/prueba_ia.py"
curl -fsSL "$RAW/preguntas.json" -o "$DIR/preguntas.json"

paso "Descargando los modelos (solo la primera vez; se puede cortar y retomar)"
LISTA=()
for m in "${MODELOS[@]}"; do
  archivo="${m%%|*}"; url="${m##*|}"
  if [ ! -s "$MOD/$archivo" ]; then
    echo "→ $archivo"
    if curl -fL --retry 5 -C - -o "$MOD/$archivo.part" "$url"; then
      mv "$MOD/$archivo.part" "$MOD/$archivo"
    else
      echo "  No se pudo descargar $archivo (se omite)"; continue
    fi
  else
    echo "✔ $archivo ya está"
  fi
  LISTA+=("$MOD/$archivo")
done
# El modelo que ya trae EDUCAT IA, como referencia
ACTUAL=$(readlink -f /opt/wawa/ia/modelos/modelo.gguf 2>/dev/null || true)
[ -n "$ACTUAL" ] && [ -s "$ACTUAL" ] && LISTA+=("$ACTUAL")

paso "Probando ${#LISTA[@]} modelos (unos 10 a 15 minutos cada uno; 3 minutos en modo --rapida)"
echo "Deja la WAWA enchufada y sin otros programas abiertos."
python3 "$DIR/prueba_ia.py" --carpeta "$DIR" --modelos "${LISTA[@]}" "$@"

INFORME="$HOME/Mis trabajos/prueba-ia/informe.html"
paso "Listo. El informe está en: $INFORME"
if [ -n "${WAYLAND_DISPLAY:-}${DISPLAY:-}" ]; then
  (command -v chromium >/dev/null && chromium "$INFORME" >/dev/null 2>&1 &) || xdg-open "$INFORME" >/dev/null 2>&1 &
fi
