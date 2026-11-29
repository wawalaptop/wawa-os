# WAWA OS

Sistema operativo de la laptop educativa solar **WAWA**, para Raspberry Pi 4 (4 u 8 GB) y microSD de 32 GB.

Está basado en Raspberry Pi OS **Trixie** (Debian 13) de 64 bits y se construye con **pi-gen**, la misma herramienta que usa Raspberry Pi para sus imágenes oficiales. Es el sucesor del método de 2014 (Raspbian net-install de José Cerrejón): la imagen completa sale de una receta automática y reproducible.

## v0.7 — EDUCAT IA sin conexión

| Cambio | Detalle |
|---|---|
| **Modelo local** | Qwen 3.5 0.8B (ganó la prueba en la Pi de 4 GB: mismo acierto que Qwen 2.5 1.5B, 45 % más rápido, ~950 MB de RAM, carga en 5 s) |
| **EDUCAT IA sin conexión** | Ventana con el diseño de NOVA y tres pestañas: **Chat educativo** (responde con la Wikipedia local y muestra la fuente; las cuentas las verifica una calculadora), **Inglés** (traductor, explicación de gramática, ejercicio y palabras guardadas) y **Wikipedia** (buscador y lector) |
| **Con internet** | EDUCAT IA abre NOVA (`nova.iaeducat.com`). En el menú, *EDUCAT IA sin conexión* abre siempre la versión local |
| **Conversaciones** | SQLite en `/var/lib/wawa/educat/educat.db`, con copia diaria. Cada mensaje se graba en la microSD al momento; no se pierde al reiniciar, ni con `wawa-proteger` activo (servicio `wawa-datos`) |
| **Voz** | Piper sin internet (es_MX-ald y en_US-lessac, calidad media). Lee oración por oración y solo cuando terminó la respuesta, para que no se corte |
| **Wikipedia** | `su -c 'wawa-contenido descargar mini'` (≈3 GB) o desde una USB |
| **Wawabot** | "Ocultar por hoy" y "No mostrar más"; la parte transparente ya no tapa los clics. Se vuelve a mostrar desde *Ayuda de WAWA* |

Para actualizar una laptop con la v0.5 (pide la contraseña de root; necesita internet, ~700 MB la primera vez):

```bash
curl -fsSL https://raw.githubusercontent.com/wawalaptop/wawa-os/main/parches/v0.7.sh | sudo bash
sudo reboot
```

## Versión 0.5 (se aplica como parche sobre la 0.4.3)

| Cambio | Detalle |
|---|---|
| **Bandeja de la barra** | Íconos WAWA para Wi-Fi, volumen, Bluetooth, micrófono, actualizaciones y expulsar USB |
| **Inicio WAWA** | Sin tarjetas fijas en el escritorio (tapaban al Wawabot y a la papelera): al entrar se abre la ventana Inicio WAWA, y hay un botón **Inicio WAWA** como primer acceso directo de la barra |
| **Menú** | El submenú abierto ya no se pinta todo de magenta |
| **Explorador** | El árbol de carpetas usa las carpetas WAWA |

Se aplica en una laptop con la 0.4.3, sin volver a grabar la microSD (necesita internet):

```bash
curl -fsSL https://raw.githubusercontent.com/wawalaptop/wawa-os/main/parches/v0.5.sh | sudo bash
sudo reboot
```

Una imagen nueva construida desde este repositorio ya trae la 0.5.

## Versión 0.4.3: qué hay de nuevo

| Cambio | Detalle |
|---|---|
| **Tema WAWA en todo el sistema** | Íconos propios (con la escalera del logo), ventanas con barra blanca, borde magenta y botones redondos de colores (amarillo minimizar, verde maximizar, magenta cerrar), y controles GTK con los colores de marca. El tema se monta encima del de Raspberry Pi OS, así que lo que no cambia sigue funcionando igual |
| **Botón WAWA en la barra** | El menú de la barra muestra el logo WAWA en lugar de la frambuesa |
| **Tarjetas en el escritorio** | Las actividades del Inicio WAWA dibujadas sobre el fondo (en la 0.5 se volvió a la ventana Inicio WAWA; las tarjetas siguen disponibles con `wawa-escritorio`) |
| **Íconos de programas nuevos** | Lo que WAWA no dibujó se toma de Papirus (GPL-3) y, si tampoco está, del propio programa |
| **Apagar** | Diálogo propio "¿Terminaste por hoy?" en lugar de "Opciones de apagado" de Raspberry Pi |
| **Pantalla de arranque y apagado** | Sin textos: al encender, insignia y barra magenta que se llena; al apagar o reiniciar, el Wawabot durmiendo y una barra verde que va y viene |
| **Logo** | La insignia ya no tiene el cuadrado amarillo: solo el rombo blanco con el logo |
| **Wawabot** | Nuevas ilustraciones: saludo, de lado, pensando (en preguntas frecuentes) y con la laptop |
| **sudo** | `sudo` ahora funciona, pero pide la **contraseña de root**. El estudiante sigue sin poder instalar nada solo |
| **Chromium** | Se instala siempre (lo usan EDUCAT IA en línea y la Biblioteca) |
| **Español** | La categoría "Help" del menú ahora dice "Ayuda" |

## Lo que trae (desde la v0.3)

| Componente | Detalle |
|---|---|
| Base | Raspberry Pi OS Trixie arm64 **completo**: escritorio y todos los utilitarios de la edición estándar (stage0 a stage4 de pi-gen) |
| Región | `es_PE.UTF-8`, teclado latinoamericano, `America/Lima`, Wi-Fi país PE |
| Usuarios | Solo `estudiante` (entra automáticamente, **sin** permisos de administrador). `root` queda reservado al personal de WAWA |
| **Inicio WAWA** | Pantalla de inicio nativa (GTK) con el diseño del manual de marca: EDUCAT IA, Biblioteca, Juegos, Programar, Oficina, Explorar el mundo, Mis trabajos y Escritorio completo |
| **Wawabot** | Guía en la esquina del escritorio. Saluda la primera vez, ofrece el tutorial de 6 pasos y tiene preguntas frecuentes. No interrumpe |
| **EDUCAT IA** | Modo `auto`: con internet abre NOVA; sin internet, EDUCAT IA sin conexión (llama.cpp + Qwen 3.5 0.8B desde la v0.7), cuyo modelo **solo se carga al usarla** y sale de la RAM tras 10 minutos sin uso |
| Programar | VS Code (sin aceleración gráfica, sin telemetría), Scratch 3, Thonny |
| Juegos didácticos | GCompris, Tux Paint, TuxMath, Tux Racer, Ajedrez (gBrainy salió de Debian 13) |
| Explorar el mundo | Marble: globo terráqueo y mapas con OpenStreetMap |
| Oficina | LibreOffice Writer, Calc e Impress en español |
| Utilitarios | Captura de pantalla con dibujo (grim + swappy), grabador de pantalla (Botspot Screen Recorder), Audacity |
| Biblioteca | Kiwix para archivos `.zim` (Wikipedia en español, etc.) |
| Marca | Fondos WAWA (Andes por defecto, más Andenes, Atardecer, Noche e Insignia), pantalla de arranque amarilla, fuentes equivalentes a las del manual (URW Gothic por Century Gothic, Liberation Sans por Arial) |
| Mantenimiento | `wawa-estado`, `wawa-medir`, `wawa-proteger`, `wawa-contenido` |

Si algún programa de la lista no existe en esta versión de Debian, la construcción **no se detiene**: queda anotado en `/etc/wawa/paquetes-faltantes.txt` y `wawa-estado` lo muestra.

## Estructura

```
wawa-os/
├── config                    # TODO lo configurable: usuarios, región, EDUCAT IA
├── construir.sh              # descarga pi-gen (commit fijo) y construye
├── parches/                  # actualizaciones que se aplican sin volver a grabar la microSD
├── .github/workflows/        # build automático en GitHub (runner ARM64)
└── stage-wawa/               # la "capa WAWA" encima de Raspberry Pi OS
    ├── 00-sistema/           # identidad, wawa-estado, wawa-medir, wawa-proteger
    ├── 01-usuarios/          # estudiante, root, autologin, reglas polkit
    ├── 02-educat-ia/         # llama.cpp + modelo, EDUCAT IA sin conexión, voz Piper, wawa-datos
    ├── 03-biblioteca/        # Kiwix y wawa-contenido
    ├── 04-aplicaciones/      # programas (lista en files/paquetes-wawa.txt)
    ├── 05-marca/             # fondos, fuentes, pantalla de arranque y apagado
    ├── 06-inicio/            # tarjetas del escritorio, Inicio WAWA, Wawabot, apagar
    │   └── files/config/     # inicio.json, tutorial.json, preguntas.json
    └── 07-tema/              # tema WAWA: íconos, ventanas (labwc), controles (GTK), sudo
```

Para desactivar una parte, crea un archivo vacío `SKIP` dentro de su carpeta.

## Personalizar sin programar

Todo esto se edita como root en la laptop (o en el repositorio, antes de construir):

| Qué | Dónde |
|---|---|
| Tarjetas y submenús del inicio | `/etc/wawa/inicio.json` |
| Pasos del tutorial del Wawabot | `/etc/wawa/tutorial.json` |
| Preguntas frecuentes | `/etc/wawa/preguntas.json` |
| Modo y servidor de EDUCAT IA | `/etc/wawa/educat-ia.env` (`IA_MODO`, `IA_URL`) |
| Instrucción del tutor y prompts sin conexión | `/opt/wawa/educat/servidor.py` (`SISTEMA_TUTOR`) |
| Fondo por defecto | `/etc/wawa/fondo` (ruta a una imagen de `/usr/share/wawa/fondos/`) |
| Desactivar el Wawabot | crear el archivo `/etc/wawa/sin-wawabot` |
| Colores de las ventanas | `/usr/share/themes/WAWA/labwc/themerc` (y `~/.config/labwc/themerc-override` del estudiante) |
| Colores de los controles | `/usr/share/themes/WAWA/gtk-3.0/gtk.css` |
| Íconos | `/usr/share/icons/WAWA/` (se generan al construir; ver `stage-wawa/07-tema/files/iconos/`) |
| Fuente del sistema | `URW Gothic 11` en `/etc/gtk-3.0/settings.ini` y `/etc/dconf/db/local.d/00-wawa` |

## Antes de construir

1. Contraseñas: en GitHub, crea el secreto `ROOT_PASS` (y opcionalmente `ESTUDIANTE_PASS`). En una construcción local, cambia `WAWA_ROOT_PASS` en `config`.
2. EDUCAT IA en línea: `WAWA_IA_URL` en `config` (NOVA, `https://nova.iaeducat.com`). Si se deja vacía, EDUCAT IA usa siempre la versión sin conexión.

## Construir

**En GitHub Actions (recomendado):** *Actions → Construir imagen WAWA OS → Run workflow*. Al terminar, descarga el artefacto `wawa-os` (queda 14 días) y descomprímelo: dentro está el `.img.xz`.

**En una Raspberry Pi 4/5 de 64 bits o una PC con Docker:** `./construir.sh` (hacen falta unos 40 GB libres). Para construcciones locales repetidas, pon `WAWA_LIBERAR_ESPACIO=0` en `config` y reanuda con `CONTINUAR=1 ./construir.sh`.

## Grabar y primer arranque

1. **Raspberry Pi Imager** → *Raspberry Pi 4* → *Usar personalizada* → el `.img.xz` → la microSD. No apliques la personalización del sistema.
2. El primer arranque expande la partición y tarda un poco más.
3. Entra solo como `estudiante`: aparecen las **tarjetas WAWA sobre el escritorio** y, a los pocos segundos, el **Wawabot** saluda y ofrece el tutorial.

## Usuarios y permisos

- **estudiante**: única cuenta de uso diario, sin permisos de administrador. Puede encender EDUCAT IA local y apagar la laptop.
- **root**: solo personal de WAWA. *Agregar/Quitar software* y la configuración del sistema piden su contraseña.
- En la terminal, desde la v0.4.3: `sudo apt install NOMBRE` y escribir la **contraseña de root** (no la del estudiante). También sigue funcionando `su -c 'apt install NOMBRE'`.

## Operación en campo

```bash
wawa-estado                     # energía, temperatura, servicios, modo de EDUCAT IA
wawa-medir                      # rendimiento: arranque, memoria, microSD (guarda informe)
wawa-medir --ia                 # además, velocidad de EDUCAT IA local
su -c 'wawa-proteger on'        # microSD en solo lectura: resiste apagones bruscos
su -c 'wawa-contenido descargar mini'                      # Wikipedia en español desde internet
su -c 'wawa-contenido /media/estudiante/USB/archivo.zim'  # o desde una USB
```

Si `wawa-estado` avisa de **bajo voltaje**, el problema está en la alimentación solar (panel, batería, regulador o cable).

## Qué revisar en la prueba de la v0.4.3

La v0.3 se probó en hardware (arranque, Inicio, Wawabot, fondo y Plymouth funcionaron). En la v0.4.3 hay que confirmar:

- que la barra, las ventanas y los menús tomen el **tema WAWA** (si alguno sigue con el aspecto de Raspberry Pi, anotar cuál);
- que el botón del menú muestre el **logo WAWA**;
- que las **tarjetas** aparezcan sobre el fondo, detrás de las ventanas, sin tapar al Wawabot;
- que el botón de apagar de la barra abra **"¿Terminaste por hoy?"**;
- la **pantalla de apagado** con el Wawabot durmiendo;
- `sudo apt install fastfetch` con la contraseña de root;
- que **Chromium** aparezca en Internet;
- qué programas quedaron en `/etc/wawa/paquetes-faltantes.txt`.

## Hoja de ruta

- [ ] Wawabot con más estados (necesita sol, calor, sin internet) y animaciones, cuando estén las ilustraciones
- [ ] Voz del Wawabot en español y quechua (audios grabados)
- [x] EDUCAT IA sin conexión con calculadora y consulta a la Wikipedia (v0.7)
- [ ] Perfiles por estudiante cuando varios comparten una WAWA
- [ ] Subir a NOVA las conversaciones hechas sin internet
- [x] Tema WAWA para bordes de ventana, barra, controles e íconos (v0.4.3)
- [ ] Menú WAWA propio con buscador y dos columnas (como en la maqueta)
- [ ] Íconos de programas nuevos dentro de la baldosa WAWA, automático al instalar
- [ ] Monitoreo de la batería solar según el regulador que usa la WAWA
- [ ] Kolibri con contenidos curriculares
- [ ] Actualizaciones offline por USB
- [ ] Variante para Raspberry Pi 5
