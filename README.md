# WAWA OS

Sistema operativo de la laptop educativa solar **WAWA**, para Raspberry Pi 4 (4 u 8 GB) y microSD de 32 GB.

Está basado en Raspberry Pi OS **Trixie** (Debian 13) de 64 bits y se construye con **pi-gen**, la misma herramienta que usa Raspberry Pi para sus imágenes oficiales. Es el sucesor del método de 2014 (Raspbian net-install de José Cerrejón): la imagen completa sale de una receta automática y reproducible.

## Versión 0.3: qué trae

| Componente | Detalle |
|---|---|
| Base | Raspberry Pi OS Trixie arm64 **completo**: escritorio y todos los utilitarios de la edición estándar (stage0 a stage4 de pi-gen) |
| Región | `es_PE.UTF-8`, teclado latinoamericano, `America/Lima`, Wi-Fi país PE |
| Usuarios | Solo `estudiante` (entra automáticamente, **sin** permisos de administrador). `root` queda reservado al personal de WAWA |
| **Inicio WAWA** | Pantalla de inicio nativa (GTK) con el diseño del manual de marca: EDUCAT IA, Biblioteca, Juegos, Programar, Oficina, Explorar el mundo, Mis trabajos y Escritorio completo |
| **Wawabot** | Guía en la esquina del escritorio. Saluda la primera vez, ofrece el tutorial de 6 pasos y tiene preguntas frecuentes. No interrumpe |
| **EDUCAT IA** | Modo `auto`: en laptops de menos de 6 GB funciona **en línea** (sin usar RAM). Con 6 GB o más usa internet si hay; si no, el modelo local (llama.cpp + Qwen2.5 1.5B), que **solo se carga al abrirla** y sale de la RAM tras 10 minutos sin uso |
| Programar | VS Code (sin aceleración gráfica, sin telemetría), Scratch 3, Thonny |
| Juegos didácticos | GCompris, Tux Paint, TuxMath, Tux Racer, gBrainy, Ajedrez |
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
├── .github/workflows/        # build automático en GitHub (runner ARM64)
└── stage-wawa/               # la "capa WAWA" encima de Raspberry Pi OS
    ├── 00-sistema/           # identidad, wawa-estado, wawa-medir, wawa-proteger
    ├── 01-usuarios/          # estudiante sin sudo, root, autologin, reglas polkit
    ├── 02-educat-ia/         # llama.cpp + modelo + servicio bajo demanda
    ├── 03-biblioteca/        # Kiwix
    ├── 04-aplicaciones/      # programas (lista en files/paquetes-wawa.txt)
    ├── 05-marca/             # fondos, fuentes, pantalla de arranque
    └── 06-inicio/            # Inicio WAWA, Wawabot, ayuda, lanzador de EDUCAT IA
        └── files/config/     # inicio.json, tutorial.json, preguntas.json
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
| Fondo por defecto | `/etc/wawa/fondo` (ruta a una imagen de `/usr/share/wawa/fondos/`) |
| Desactivar el Wawabot | crear el archivo `/etc/wawa/sin-wawabot` |

## Antes de construir

1. Contraseñas: en GitHub, crea el secreto `ROOT_PASS` (y opcionalmente `ESTUDIANTE_PASS`). En una construcción local, cambia `WAWA_ROOT_PASS` en `config`.
2. EDUCAT IA en línea: cuando tengan el servidor, pon su dirección en `WAWA_IA_URL` de `config`. Mientras esté vacía, en las laptops de 4 GB EDUCAT IA mostrará un aviso de que falta configurarla.

## Construir

**En GitHub Actions (recomendado):** *Actions → Construir imagen WAWA OS → Run workflow*. Al terminar, descarga el artefacto `wawa-os` (queda 14 días) y descomprímelo: dentro está el `.img.xz`.

**En una Raspberry Pi 4/5 de 64 bits o una PC con Docker:** `./construir.sh` (hacen falta unos 40 GB libres). Para construcciones locales repetidas, pon `WAWA_LIBERAR_ESPACIO=0` en `config` y reanuda con `CONTINUAR=1 ./construir.sh`.

## Grabar y primer arranque

1. **Raspberry Pi Imager** → *Raspberry Pi 4* → *Usar personalizada* → el `.img.xz` → la microSD. No apliques la personalización del sistema.
2. El primer arranque expande la partición y tarda un poco más.
3. Entra solo como `estudiante`, aparece el **Inicio WAWA** y, a los pocos segundos, el **Wawabot** saluda y ofrece el tutorial.

## Usuarios y permisos

- **estudiante**: única cuenta de uso diario, sin permisos de administrador. Puede encender EDUCAT IA local y apagar la laptop.
- **root**: solo personal de WAWA. *Agregar/Quitar software* y la configuración del sistema piden su contraseña. En terminal: `su -c 'apt install NOMBRE'`.

## Operación en campo

```bash
wawa-estado                     # energía, temperatura, servicios, modo de EDUCAT IA
wawa-medir                      # rendimiento: arranque, memoria, microSD (guarda informe)
wawa-medir --ia                 # además, velocidad de EDUCAT IA local
su -c 'wawa-proteger on'        # microSD en solo lectura: resiste apagones bruscos
su -c 'wawa-contenido /media/estudiante/USB/archivo.zim'
```

Si `wawa-estado` avisa de **bajo voltaje**, el problema está en la alimentación solar (panel, batería, regulador o cable).

## Qué revisar en la primera prueba de la v0.3

Todavía no está probada en hardware. Las pantallas se probaron en una computadora de prueba, pero falta confirmar en la WAWA:

- que el **Inicio WAWA** y el **Wawabot** se abran solos al entrar (`/etc/xdg/autostart`);
- que el Wawabot quede en la esquina, detrás de las ventanas (usa gtk-layer-shell);
- que el **fondo Andes** se aplique en el primer inicio de sesión (`wawa-sesion` usa `pcmanfm --set-wallpaper`);
- que aparezca la **pantalla de arranque amarilla** (Plymouth);
- qué programas quedaron en `/etc/wawa/paquetes-faltantes.txt`;
- el informe de `wawa-medir` en la de 4 GB y en la de 8 GB.

## Hoja de ruta

- [ ] Wawabot con más estados (necesita sol, calor, sin internet) y animaciones, cuando estén las ilustraciones
- [ ] Voz del Wawabot en español y quechua (audios grabados)
- [ ] Ventana de chat de EDUCAT IA nativa (sin navegador)
- [ ] Tema WAWA para bordes de ventana, barra y menú
- [ ] Monitoreo de la batería solar según el regulador que usa la WAWA
- [ ] Kolibri con contenidos curriculares
- [ ] Actualizaciones offline por USB
- [ ] Variante para Raspberry Pi 5
