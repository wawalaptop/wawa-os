# Kit de prueba de modelos locales para EDUCAT IA

Compara modelos pequeños (≈1B, Q4) en la WAWA (Raspberry Pi 4B, 4 GB) como tutor
offline de **Matemática, Razonamiento verbal, Programación e Inglés**.

## Qué hace
1. Descarga los modelos candidatos a `~/prueba-ia/modelos` (reanuda si se corta):
   - Qwen 3.5 0.8B (Q4_K_M) — unsloth
   - Gemma 3 1B it (Q4_K_M) — ggml-org
   - MiniCPM5 1B (Q4_K_M) — openbmb
   - Más el modelo actual de EDUCAT IA (`/opt/wawa/ia/modelos/modelo.gguf`) como referencia.
2. Levanta cada modelo con el `llama-server` de WAWA OS (puerto 8091, 4 hilos, contexto 2048).
3. Le hace las mismas 20 preguntas (5 por área) con el prompt de tutor.
4. Mide velocidad (tokens/s), tiempo por respuesta, memoria usada, temperatura y si la Pi se limitó.
5. Genera `~/Mis trabajos/prueba-ia/informe.html` con las respuestas lado a lado para calificar.

## Cómo correrlo (como estudiante, sin root)
Cierra EDUCAT IA antes. Primero la prueba rápida (5 preguntas, ~3 min por modelo):

```bash
curl -fsSL https://raw.githubusercontent.com/wawalaptop/wawa-os/main/herramientas/prueba-ia/prueba-ia.sh | bash -s -- --rapida
```

Luego la completa (20 preguntas, ~10–15 min por modelo):

```bash
curl -fsSL https://raw.githubusercontent.com/wawalaptop/wawa-os/main/herramientas/prueba-ia/prueba-ia.sh | bash
```

Para probar solo algunos modelos (por ejemplo, sin Gemma):

```bash
curl -fsSL https://raw.githubusercontent.com/wawalaptop/wawa-os/main/herramientas/prueba-ia/prueba-ia.sh | bash -s -- --solo qwen3.5,minicpm5,actual
```
(`actual` = el modelo que ya trae EDUCAT IA; se puede combinar con `--rapida`).

- **Energía primero:** usa una fuente de 5,1 V / 3 A con cable USB-C corto, conectada directo a la Pi.
  Si hay bajo voltaje, la Pi frena la CPU y las velocidades salen mucho más bajas. El kit lo
  revisa al empezar y el informe lo marca en rojo, con la frecuencia de la CPU (1500–1800 MHz es lo normal).
- Primera vez: ~2,5 GB de descarga. Después funciona sin internet.
- Necesita al menos 4 GB libres en la microSD.
- Puede quedar Kiwix (Wikipedia offline) encendido: el informe anota si estaba activo,
  así medimos el caso real.
- Conviene que la Pi tenga disipador o ventilador; el informe avisa si hubo limitación térmica.

## Cómo calificar
Abre el informe (se abre solo en Chromium). En cada respuesta elige
**Bien (2) / A medias (1) / Mal (0)**; el puntaje de cada modelo se suma arriba.
Para decidir, mira juntos:
- **Puntaje**: que acierte y explique paso a paso.
- **Velocidad**: más de 5 tokens/s se siente fluido.
- **Memoria**: en la de 4 GB conviene que el modelo use menos de 1 200 MB.

Envía `resultados.json` (misma carpeta) para preparar la siguiente versión de WAWA OS
con el modelo ganador.

## Si un modelo dice "No arrancó"
El `llama.cpp` de la imagen puede no reconocer arquitecturas muy nuevas
(Qwen 3.5, MiniCPM5). El detalle queda en `servidor.log`. No es un fallo de la Pi:
basta con actualizar `llama.cpp` en la próxima versión.
