# WAWA OS v0.4.3 — pasos para construir y probar

## 1. Subir los cambios a GitHub (unos 5 minutos)

1. Descomprime `wawa-os-v0.4.3.zip` en tu Mac.
2. Abre https://github.com/wawalaptop/wawa-os → **Add file → Upload files**.
3. Arrastra **todo el contenido** de la carpeta descomprimida: `README.md`, `PASOS-v0.4.3.md`, `config`, `construir.sh` y la carpeta **`stage-wawa`** completa (trae la carpeta nueva `07-tema`).
   - El zip no trae `.github`: tu flujo de trabajo actual (retención de 7 días) se queda como está.
4. Abajo, en el mensaje, escribe `WAWA OS v0.4.3` y pulsa **Commit changes**.
5. Comprueba que en GitHub exista `stage-wawa/07-tema/01-run.sh`. Si no aparece, súbela de nuevo arrastrando solo la carpeta `stage-wawa`.

(Opcional) Puedes borrar en GitHub `stage-wawa/06-inicio/files/desktop/autostart-wawa-inicio.desktop`. Ya no se usa; si se queda, no pasa nada.

## 2. Construir la imagen (unos 30 minutos)

1. **Actions → Construir imagen WAWA OS → Run workflow → Run workflow**.
2. Al terminar (check verde), entra a la ejecución y descarga el artefacto **`wawa-os`**.
3. Si falla, descarga igual el artefacto (trae `build.log`) o copia el final del paso "Construir" y mándamelo.

## 3. Grabar

1. Descomprime el artefacto: dentro está `image_…-wawa-os.img.xz`.
2. **Raspberry Pi Imager** → Raspberry Pi 4 → *Usar personalizada* → el `.img.xz` → la microSD de 64 GB.
3. Cuando pregunte por la personalización, elige **No**.

## 4. Qué revisar en la WAWA

- [ ] Al encender: insignia blanca y **barra magenta** que se llena (sin textos).
- [ ] Escritorio: **tarjetas** sobre el fondo (EDUCAT IA, Biblioteca, Juegos, Programar, Oficina, Explorar el mundo, Mis trabajos) y el Wawabot abajo a la izquierda, sin taparse.
- [ ] Barra superior: botón del menú con el **logo WAWA** e íconos WAWA en el menú.
- [ ] Ventanas: barra de título blanca, **borde magenta** y botones redondos amarillo, verde y magenta.
- [ ] Menú → la categoría que decía "Help" ahora dice **Ayuda**.
- [ ] Explorador de archivos: carpetas y archivos con los íconos WAWA.
- [ ] **Chromium** en Internet.
- [ ] Terminal: `sudo apt install fastfetch` → pide la **contraseña de root** (la del secreto ROOT_PASS) → instala. Luego `fastfetch`.
- [ ] Apagar desde la barra o el menú → ventana **"¿Terminaste por hoy?"**.
- [ ] Al apagar: **Wawabot durmiendo** y barra verde.
- [ ] `wawa-estado` muestra la versión **0.4.3** y los paquetes faltantes.

Mándame fotos de lo que no se vea como en las maquetas: con eso ajusto la siguiente versión.
