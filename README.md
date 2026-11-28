# WAWA OS

Sistema operativo de la laptop educativa solar **WAWA**, para Raspberry Pi 4 (4 GB) y microSD de 32 GB.

Está basado en Raspberry Pi OS **Trixie** (Debian 13) de 64 bits y se construye con **pi-gen**, la misma herramienta que usa Raspberry Pi para sus imágenes oficiales. Es el sucesor directo del método de 2014 (Raspbian net-install de José Cerrejón). La diferencia es que ahora la imagen completa sale de una receta automática y reproducible, y ya no se arma a mano en cada equipo.

## Qué trae

| Componente | Detalle |
|---|---|
| Base | Raspberry Pi OS Trixie arm64 con escritorio (stage0 a stage3 de pi-gen) |
| Región | `es_PE.UTF-8`, teclado latinoamericano, `America/Lima`, Wi-Fi país PE |
| Usuarios | Solo `estudiante` (entra automáticamente, **sin** permisos de administrador). `root` queda reservado al personal de WAWA |
| **EDUCAT IA** | `llama-server` (llama.cpp) compilado para el Cortex-A72, más el modelo Qwen2.5 1.5B Q4_K_M. Funciona 100 % offline y solo escucha en `127.0.0.1:8080`. Se abre solo al iniciar sesión |
| Biblioteca | `kiwix-serve` para archivos `.zim` (Wikipedia en español, etc.) en `127.0.0.1:8090` |
| Aplicaciones | Chromium, GCompris, LibreOffice (Writer, Calc, Impress) en español |
| Mantenimiento | `wawa-estado` (energía, temperatura, servicios), `wawa-proteger` (microSD de solo lectura), `wawa-contenido` (cargar .zim desde USB) |

## Estructura

```
wawa-os/
├── config                    # TODO lo configurable: usuarios, región, modelo IA
├── construir.sh              # descarga pi-gen (commit fijo) y construye
├── .github/workflows/        # build automático en GitHub (runner ARM64)
└── stage-wawa/               # la "capa WAWA" encima de Raspberry Pi OS
    ├── 00-sistema/           # identidad, wawa-estado, wawa-proteger
    ├── 01-usuarios/          # usuario estudiante + autologin
    ├── 02-educat-ia/         # llama.cpp + modelo + servicio systemd
    │   └── files/modelos/    # (opcional) deja aquí el .gguf para no descargarlo
    ├── 03-biblioteca/        # Kiwix
    │   └── files/zim/        # (opcional) .zim a precargar
    └── 04-escritorio/        # apps educativas, Chromium, limpieza
```

Para desactivar una parte, crea un archivo vacío `SKIP` dentro de su carpeta (por ejemplo `touch stage-wawa/03-biblioteca/SKIP`).

## Antes de construir

1. Edita `config` y **cambia `WAWA_ROOT_PASS`** (contraseña de root, solo para el personal de WAWA) y, si quieres, `FIRST_USER_PASS` (la del estudiante).
2. (Recomendado) Descarga el modelo una sola vez y déjalo en `stage-wawa/02-educat-ia/files/modelos/`:
   ```bash
   curl -L -o stage-wawa/02-educat-ia/files/modelos/qwen2.5-1.5b-instruct-q4_k_m.gguf \
     https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/main/qwen2.5-1.5b-instruct-q4_k_m.gguf
   ```
3. (Opcional) Copia archivos `.zim` en `stage-wawa/03-biblioteca/files/zim/` (descargas en https://library.kiwix.org).

## Construir

Hacen falta unos 25 GB libres en la máquina que construye. En una Pi, una microSD de 32 GB no alcanza: usa una de 64 GB o un disco USB. Elige una opción:

**A. En una Raspberry Pi 4/5 con Raspberry Pi OS de 64 bits (recomendado, nativo):**
```bash
sudo apt install -y git docker.io && sudo usermod -aG docker $USER   # luego cerrar sesión
./construir.sh
```

**B. En el VPS o una PC x86 con Docker.** Funciona por emulación qemu, pero es bastante más lento, sobre todo al compilar llama.cpp:
```bash
./construir.sh
```

**C. En GitHub Actions (sin instalar nada):**
1. Crea un repositorio **público** y sube el contenido de esta carpeta, incluida la carpeta oculta `.github`. El runner ARM64 es gratuito solo en repositorios públicos.
2. En *Settings → Secrets and variables → Actions → New repository secret*, crea `ROOT_PASS` (obligatorio) y, si quieres, `ESTUDIANTE_PASS`. Así las contraseñas no quedan visibles en el repositorio público, y la contraseña de `config` se reemplaza al construir.
3. Ve a *Actions → Construir imagen WAWA OS → Run workflow*. Al terminar (1–3 horas), descarga el artefacto `wawa-os` y descomprímelo: dentro está el `.img.xz`.

Si falla a mitad de camino, corrige el error y reanuda con `CONTINUAR=1 ./construir.sh`.

La imagen sale en `salida/AAAA-MM-DD-wawa-os.img.xz`.

## Grabar y primer arranque

1. Abre **Raspberry Pi Imager** → *Elegir SO* → *Usar personalizada* → el `.img.xz` → la microSD.
   No apliques la "personalización del SO" de Imager: la imagen ya trae usuarios y región.
2. Inserta la microSD en la WAWA y enciende. El primer arranque expande la partición a los 32 GB y tarda un poco más.
3. Entra como `estudiante` y EDUCAT IA se abre solo tras unos segundos (el modelo se carga desde la microSD).

## Usuarios y permisos

- **estudiante** es la única cuenta de uso diario. Entra sola al encender y no puede modificar el sistema.
- **root** es solo para el personal de WAWA.
  - Cuando el estudiante quiere instalar un programa (*Menú → Preferencias → Agregar/Quitar software*) o cambiar la configuración del sistema, aparece una ventana que pide la **contraseña de root**. El técnico o docente autorizado la escribe y la instalación continúa.
  - En la terminal, la misma autorización se da con `su -c 'apt install NOMBRE'`.
  - Para un mantenimiento completo: `su -` desde la sesión del estudiante, o iniciar sesión como `root` en una consola de texto (Ctrl+Alt+F2).
- El estudiante no tiene `sudo`. Por SSH no se permite entrar como root con contraseña, y SSH viene apagado.

## Operación en campo

```bash
wawa-estado                         # ¿bajo voltaje del panel/batería?, temperatura, servicios
wawa-proteger estado
su -c 'wawa-proteger on'            # microSD en solo lectura: resiste apagones bruscos
su -c 'wawa-proteger off'           # desactivar para actualizar o cargar contenido
su -c 'wawa-contenido /media/estudiante/USB/archivo.zim'
su -c 'nano /etc/wawa/educat-ia.env && systemctl restart educat-ia'   # ajustar IA
```

`wawa-estado` interpreta `vcgencmd get_throttled`: si avisa de **bajo voltaje**, el problema está en la alimentación solar (panel, batería, regulador o cable). Es la primera revisión en caso de cuelgues o lentitud.

## Cambiar el modelo de IA

En `config`, cambia `WAWA_MODELO_ARCHIVO` y `WAWA_MODELO_URL` por cualquier GGUF de hasta ~2 GB (con 4 GB de RAM conviene quedarse en 1–3B parámetros y cuantización Q4). El prompt de sistema de EDUCAT IA está en `stage-wawa/02-educat-ia/files/educat-ia-ui.json`.

Si EDUCAT IA tiene su propia interfaz (RAG, materiales MINEDU, etc.), se conecta a la API compatible con OpenAI en `http://127.0.0.1:8080/v1`.

## Estado

**Versión 0.1, todavía sin probar en hardware.** Los scripts siguen la estructura de pi-gen y las opciones de llama.cpp v1.1.0. Revisar en la primera construcción:

- que `kiwix-tools`, `gcompris-qt` y los paquetes de `04-escritorio/00-packages` estén disponibles en Trixie; si alguno falla, quítalo de la lista;
- el autologin de `estudiante` en `/etc/lightdm/lightdm.conf`;
- que *Agregar/Quitar software* pida la contraseña de root (regla polkit en `/etc/polkit-1/rules.d/50-wawa-admin.rules`);
- que EDUCAT IA se abra solo al iniciar sesión (`/etc/xdg/autostart`);
- la velocidad real de respuesta del modelo en la Pi 4.

## Hoja de ruta

- [ ] Fondo de pantalla, tema e íconos WAWA; accesos directos en el escritorio
- [ ] Monitoreo de batería según el regulador/HAT solar que usa la WAWA, con apagado seguro por batería baja
- [ ] Perfil de ahorro de energía (gobernador de CPU, apagar Bluetooth/HDMI no usados)
- [ ] Kolibri con contenidos curriculares en español
- [ ] Interfaz en quechua y otras lenguas originarias
- [ ] Actualizaciones offline por USB (paquete firmado `wawa-actualizacion`)
- [ ] Variante para Raspberry Pi 5 (`WAWA_LLAMA_ARCH=armv8.2-a+dotprod`)
