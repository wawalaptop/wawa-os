#!/usr/bin/env python3
"""Genera el tema de íconos "WAWA" dentro de la imagen (se ejecuta en el chroot).

- Dibuja los íconos propios (programas WAWA, sistema, carpetas, archivos, categorías).
- Lee los .desktop y .directory instalados y, si reconoce el programa o la categoría,
  guarda el ícono WAWA con el mismo nombre que ese programa pide (Icon=...).
- Lo que no reconoce lo resuelven los temas heredados (Pi, Papirus, hicolor).

Uso: generar_iconos.py <destino> [<raiz>]    (raíz por defecto: /)
"""
import base64
import configparser
import fnmatch
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wawa_iconos import (AMA, MAG, MAGD, TXT, VER, VERD, archivo, baldosa,  # noqa: E402
                         carpeta, suave)

DEST = sys.argv[1] if len(sys.argv) > 1 else "/usr/share/icons/WAWA"
RAIZ = sys.argv[2] if len(sys.argv) > 2 else "/"
AZUL, NARANJA, MORADO, ROJO, GRIS = "#3E7CC0", "#E0742B", "#7A4FB5", "#C0392B", "#7C7268"
ROSA, VCLARO, ACLARO = "#FDE3EE", "#EAF3E1", "#FFF2CC"

escritos = {}


def guardar(contexto, nombre, svg):
    if not svg.startswith("<svg"):
        return
    svg = svg.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
    d = os.path.join(DEST, "scalable", contexto)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, nombre + ".svg"), "w", encoding="utf-8") as f:
        f.write(svg)
    escritos[nombre] = contexto


# ---------------------------------------------------------------- programas WAWA y sistema
APPS = {
    "wawa-inicio": ("casa", MAG), "wawa-escritorio": ("casa", MAG), "wawa-educat-ia": ("ia", MAG),
    "educat-ia": ("ia", MAG), "wawa-biblioteca": ("libro", MAGD), "wawa-mis-trabajos": ("estrella", AMA),
    "wawa-ayuda": ("corazon", MAG), "wawa-apagar": ("apagar", MAGD), "system-shutdown": ("apagar", MAGD),
    "system-file-manager": ("carpeta", AMA), "pcmanfm": ("carpeta", AMA), "org.xfce.thunar": ("carpeta", AMA),
    "web-browser": ("globo", VER), "chromium": ("globo", VER), "chromium-browser": ("globo", VER),
    "firefox": ("globo", VERD), "firefox-esr": ("globo", VERD),
    "utilities-terminal": ("terminal", TXT), "lxterminal": ("terminal", TXT), "terminal": ("terminal", TXT),
    "preferences-system": ("engranaje", GRIS), "preferences-desktop": ("engranaje", GRIS),
    "system-software-install": ("bolsa", VERD), "rpi-prefapps": ("bolsa", VERD),
    "accessories-calculator": ("calculadora", VER), "galculator": ("calculadora", VER),
    "accessories-text-editor": ("texto", AZUL), "org.xfce.mousepad": ("texto", AZUL), "mousepad": ("texto", AZUL),
    "accessories-screenshot": ("recorte", MAG), "applets-screenshooter": ("recorte", MAG), "wawa-captura": ("recorte", MAG),
    "help-browser": ("ayuda", AMA), "help-contents": ("ayuda", AMA),
    "wawa-grabador": ("grabar", ROJO), "media-record": ("grabar", ROJO), "wawa-grabadora": ("micro", MORADO),
}
for n, (g, c) in APPS.items():
    guardar("apps", n, baldosa(g, c))

# programas reconocidos por el nombre del archivo .desktop
PROGRAMAS = [
    ("code*", "codigo", "#2E5E9E"), ("*visualstudio*", "codigo", "#2E5E9E"),
    ("scratch*", "bloques", AMA), ("*thonny*", "codigo", VERD), ("*geany*", "codigo", NARANJA),
    ("libreoffice-writer*", "documento", AZUL), ("libreoffice-calc*", "tabla", VERD),
    ("libreoffice-impress*", "presentacion", NARANJA), ("libreoffice-draw*", "pincel", NARANJA),
    ("libreoffice-math*", "operaciones", GRIS), ("libreoffice-base*", "tabla", MORADO),
    ("libreoffice-startcenter*", "documento", MAG),
    ("*gcompris*", "foco", AMA), ("*tuxpaint*", "pincel", MAG), ("*tuxmath*", "operaciones", VERD),
    ("*extremetuxracer*", "trineo", AZUL), ("*etr.desktop", "trineo", AZUL), ("*chess*", "ajedrez", TXT),
    ("*marble*", "globo", VER), ("*audacity*", "micro", MORADO), ("*mpv*", "video", ROJO), ("*vlc*", "video", ROJO),
    ("*swappy*", "recorte", MAG), ("*screen*record*", "grabar", ROJO), ("*bsr*", "grabar", ROJO),
    ("*kiwix*", "libro", MAGD), ("*chromium*", "globo", VER), ("*firefox*", "globo", VERD),
    ("*pcmanfm*", "carpeta", AMA), ("*lxterminal*", "terminal", TXT), ("*mousepad*", "texto", AZUL),
    ("*galculator*", "calculadora", VER), ("*rp-prefapps*", "bolsa", VERD), ("*prefapps*", "bolsa", VERD),
    ("*rc_gui*", "engranaje", GRIS), ("*control*centre*", "engranaje", GRIS), ("*raspi-config*", "engranaje", GRIS),
    ("*pipanel*", "engranaje", GRIS), ("*gnome-sudoku*", "juegos", MAG), ("*kbruch*", "operaciones", AMA),
    ("*kgeography*", "globo", AMA), ("*sonic-pi*", "nota", MAG), ("*minecraft*", "bloques", VERD),
]

# ---------------------------------------------------------------- carpetas
CARPETAS = {
    "folder": (GRIS, "#968C81", None), "folder-open": (GRIS, "#968C81", None),
    "folder-documents": (MAG, "#B8155F", "estrella"), "folder-download": (AMA, "#D69A00", "descarga"),
    "folder-pictures": ("#F06FA6", MAG, "imagen"), "folder-music": (MORADO, "#5C3A8C", "nota"),
    "folder-videos": (ROJO, "#962D22", "camara_video"), "folder-desktop": (VER, "#5E8A3A", "pantalla"),
    "user-desktop": (VER, "#5E8A3A", "pantalla"), "folder-templates": (GRIS, "#968C81", "documento"),
    "folder-publicshare": (VER, "#5E8A3A", "usuario"), "user-home": (MAG, "#B8155F", "casa"),
    "folder-home": (MAG, "#B8155F", "casa"), "folder-remote": (AZUL, "#2E5E9E", "red"),
}
for n, (c, o, e) in CARPETAS.items():
    guardar("places", n, carpeta(c, o, e))
for n, gl in [("user-trash", "papelera"), ("user-trash-full", "papelera")]:
    guardar("places", n, baldosa(gl, GRIS if n == "user-trash" else MAG))
for n in ("drive-removable-media", "drive-removable-media-usb", "media-removable"):
    guardar("devices", n, baldosa("usb", AZUL))

# ---------------------------------------------------------------- tipos de archivo
ARCHIVOS = [
    (["text-x-generic", "text-plain"], "documento", GRIS, "TXT"),
    (["x-office-document", "application-vnd.oasis.opendocument.text", "application-msword",
      "application-vnd.openxmlformats-officedocument.wordprocessingml.document"], "documento", AZUL, "DOC"),
    (["x-office-spreadsheet", "application-vnd.oasis.opendocument.spreadsheet", "application-vnd.ms-excel",
      "application-vnd.openxmlformats-officedocument.spreadsheetml.sheet"], "tabla", VERD, "HOJA"),
    (["x-office-presentation", "application-vnd.oasis.opendocument.presentation",
      "application-vnd.openxmlformats-officedocument.presentationml.presentation"], "presentacion", NARANJA, "PPT"),
    (["image-x-generic", "image-png", "image-jpeg", "image-svg+xml", "image-gif"], "imagen", MAGD, "IMG"),
    (["audio-x-generic", "audio-mpeg", "audio-x-wav", "audio-ogg"], "nota", MORADO, "AUDIO"),
    (["video-x-generic", "video-mp4", "video-webm", "video-x-matroska"], "video", ROJO, "VIDEO"),
    (["text-x-python", "text-x-python3", "text-x-script", "application-x-shellscript", "text-x-csrc",
      "text-html", "application-json"], "codigo", MAG, "CÓDIGO"),
    (["application-pdf"], "documento", ROJO, "PDF"),
    (["application-zip", "package-x-generic", "application-x-compressed-tar", "application-x-tar",
      "application-x-7z-compressed"], "zip", GRIS, "ZIP"),
]
for nombres, g, c, ext in ARCHIVOS:
    for n in nombres:
        guardar("mimetypes", n, archivo(g, c, ext))

# ---------------------------------------------------------------- categorías del menú
CATEGORIAS = [  # (palabras en el nombre del .directory / del ícono, glifo, fondo, color, nombre en español)
    (("programming", "development", "develop"), "codigo", VCLARO, VERD, "Programación"),
    (("education",), "birrete", ROSA, MAGD, "Educación"),
    (("science",), "matraz", VCLARO, VERD, "Ciencia"),
    (("office",), "documento", ACLARO, "#A87400", "Oficina"),
    (("internet", "network"), "globo", VCLARO, VERD, "Internet"),
    (("multimedia", "audiovideo", "sound", "audio", "video"), "video", ROSA, MAGD, "Sonido y vídeo"),
    (("graphics",), "paleta", ACLARO, "#A87400", "Gráficos"),
    (("games", "game"), "juegos", ROSA, MAGD, "Juegos"),
    (("accessories", "utility", "utilities"), "llave", VCLARO, VERD, "Accesorios"),
    (("system", "settings", "preferences", "administration"), "engranaje", "#F2EEE8", TXT, "Preferencias"),
    (("help",), "ayuda", ACLARO, "#A87400", "Ayuda"),
    (("other",), "juegos", "#F2EEE8", TXT, "Otros"),
]
for claves, g, f, c, _ in CATEGORIAS:
    for clave in claves:
        guardar("categories", "applications-" + clave, suave(g, f, c, 48))


def categoria_de(texto):
    t = texto.lower()
    for claves, g, f, c, es in CATEGORIAS:
        if any(k in t for k in claves):
            return g, f, c, es
    return None


# ---------------------------------------------------------------- bandeja de la barra (estado)
# Nombres que piden los complementos de Raspberry Pi (lxplug-netman, -volumepulse, -bluetooth,
# -updater, -ejecter). Línea oscura simple, como en la maqueta; lo apagado en gris claro.
GRIS_CLARO = "#CFC5B8"


def estado(cuerpo):
    return ('<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke-width="2" '
            'stroke-linecap="round" stroke-linejoin="round">' + cuerpo + "</svg>")


def wifi(nivel):  # nivel 0..4
    arcos = ["M8.5 15.5a5 5 0 0 1 7 0", "M5 12a10 10 0 0 1 14 0", "M2 8.5a15 15 0 0 1 20 0"]
    out = f'<circle cx="12" cy="19" r="1.3" fill="{TXT if nivel >= 1 else GRIS_CLARO}" stroke="none"/>'
    for i, d in enumerate(arcos):
        out += f'<path d="{d}" stroke="{TXT if nivel >= i + 2 else GRIS_CLARO}"/>'
    return estado(out)


PARLANTE = '<path d="M4 9h4l5-4v14l-5-4H4z" stroke="{c}"/>'


def volumen(ondas, mudo=False):
    out = PARLANTE.format(c=TXT)
    if mudo:
        out += f'<path d="M16.5 9.5l5 5M21.5 9.5l-5 5" stroke="{MAG}"/>'
    else:
        if ondas >= 1:
            out += f'<path d="M16.5 9a4.2 4.2 0 0 1 0 6" stroke="{TXT}"/>'
        if ondas >= 2:
            out += f'<path d="M18.8 6.8a7.5 7.5 0 0 1 0 10.4" stroke="{TXT}"/>'
    return estado(out)


MICRO = ('<rect x="9" y="3" width="6" height="11" rx="3" stroke="{c}"/>'
         '<path d="M5.5 11a6.5 6.5 0 0 0 13 0M12 17.5V21M9 21h6" stroke="{c}"/>')
BT = '<path d="M7 7.5l10 9-5 4.5V3l5 4.5-10 9" stroke="{c}"/>'
CABLE = ('<rect x="9" y="3" width="6" height="5" rx="1" stroke="{c}"/><rect x="3" y="16" width="6" height="5" rx="1" stroke="{c}"/>'
         '<rect x="15" y="16" width="6" height="5" rx="1" stroke="{c}"/><path d="M12 8v4M6 16v-4h12v4" stroke="{c}"/>')
CANDADO = '<rect x="6" y="11" width="12" height="9" rx="2" stroke="{c}"/><path d="M8.5 11V8a3.5 3.5 0 0 1 7 0v3" stroke="{c}"/>'

BANDEJA = {}
for n, lv in [("00", 1), ("25", 2), ("50", 3), ("75", 4), ("100", 4)]:
    BANDEJA["network-wireless-connected-" + n] = wifi(lv)
    BANDEJA["nm-signal-" + n] = wifi(lv)
for n in ("network-wireless-hotspot", "nm-device-wireless", "network-wireless", "notify-wifi-avail-data"):
    BANDEJA[n] = wifi(4)
BANDEJA["nm-no-connection"] = estado(f'<path d="M3 3l18 18" stroke="{MAG}"/><path d="M5 12a10 10 0 0 1 4-2.5M19 12a10 10 0 0 0-5.5-2.8M8.5 15.5a5 5 0 0 1 7 0" stroke="{GRIS_CLARO}"/><circle cx="12" cy="19" r="1.3" fill="{GRIS_CLARO}" stroke="none"/>')
BANDEJA["network-offline"] = BANDEJA["nm-no-connection"]
for n in ("nm-device-wired", "network-idle", "network-receive", "network-transmit", "network-transmit-receive", "network-wired"):
    BANDEJA[n] = estado(CABLE.format(c=TXT))
for n in ("network-wireless-encrypted", "nm-secure-lock", "network-vpn-lock", "nm-vpn-active-lock"):
    BANDEJA[n] = estado(CANDADO.format(c=TXT))
BANDEJA.update({
    "audio-volume-high": volumen(2), "audio-volume-medium": volumen(1), "audio-volume-low": volumen(0),
    "audio-volume-silent": volumen(0), "audio-volume-muted": volumen(0, mudo=True),
    "audio-input-microphone": estado(MICRO.format(c=TXT)),
    "audio-input-mic-muted": estado(MICRO.format(c=TXT) + f'<path d="M4 4l16 16" stroke="{MAG}"/>'),
    "bluetooth": estado(BT.format(c=TXT)), "bluetooth-active": estado(BT.format(c=TXT)),
    "bluetooth-online": estado(BT.format(c=TXT)), "bluetooth-inactive": estado(BT.format(c=GRIS_CLARO)),
    "bluetooth-offline": estado(BT.format(c=GRIS_CLARO)),
    "update-avail": estado(f'<path d="M12 4v11M7 10.5l5 4.5 5-4.5M5 19h14" stroke="{MAG}"/>'),
    "gui-updater": estado(f'<path d="M20 12a8 8 0 0 1-14 5.3M4 12a8 8 0 0 1 14-5.3M18 3v4h-4M6 21v-4h4" stroke="{TXT}"/>'),
    "media-eject": estado(f'<path d="M5 18h14M12 5l7 8H5z" stroke="{TXT}"/>'),
    "plugin-eject": estado(f'<path d="M5 18h14M12 5l7 8H5z" stroke="{TXT}"/>'),
})
for n, svg in BANDEJA.items():
    guardar("status", n, svg)

# carpetas que algunos programas piden por tipo de archivo (el árbol del explorador)
for n in ("inode-directory", "folder-symbolic"):
    guardar("mimetypes" if n == "inode-directory" else "places", n, carpeta(GRIS, "#968C81"))

# ---------------------------------------------------------------- start-here: botón del menú WAWA
def start_here():
    simbolo = os.path.join(RAIZ, "opt/wawa/app/assets/simbolo.png")
    img = ""
    if os.path.exists(simbolo):
        b64 = base64.b64encode(open(simbolo, "rb").read()).decode()
        img = (f'<rect x="7" y="7" width="34" height="34" rx="10" fill="#FFFFFF"/>'
               f'<image x="11" y="11" width="26" height="26" preserveAspectRatio="xMidYMid meet" '
               f'href="data:image/png;base64,{b64}" xlink:href="data:image/png;base64,{b64}"/>')
    return ('<svg xmlns:xlink="http://www.w3.org/1999/xlink" width="48" height="48" viewBox="0 0 48 48">'
            f'<rect width="48" height="48" rx="13" fill="{MAG}"/>{img}</svg>')


for n in ("start-here", "rpi-logo", "raspberrypi-logo", "distributor-logo", "wawa-menu"):
    guardar("places", n, start_here())


# ---------------------------------------------------------------- lectura de lo instalado
def leer_ini(ruta, seccion):
    cp = configparser.RawConfigParser(strict=False, interpolation=None)
    cp.optionxform = str
    try:
        cp.read(ruta, encoding="utf-8")
        return cp[seccion] if cp.has_section(seccion) else None
    except Exception:
        return None


apps_dir = os.path.join(RAIZ, "usr/share/applications")
reconocidos = 0
if os.path.isdir(apps_dir):
    for nombre in sorted(os.listdir(apps_dir)):
        if not nombre.endswith(".desktop"):
            continue
        sec = leer_ini(os.path.join(apps_dir, nombre), "Desktop Entry")
        if not sec:
            continue
        icono = sec.get("Icon", "").strip()
        if not icono or "/" in icono or icono in escritos:
            continue
        for patron, g, c in PROGRAMAS:
            if fnmatch.fnmatch(nombre.lower(), patron):
                guardar("apps", icono, baldosa(g, c))
                reconocidos += 1
                break

dirs_dir = os.path.join(RAIZ, "usr/share/desktop-directories")
traducidas = 0
if os.path.isdir(dirs_dir):
    for nombre in sorted(os.listdir(dirs_dir)):
        if not nombre.endswith(".directory"):
            continue
        ruta = os.path.join(dirs_dir, nombre)
        sec = leer_ini(ruta, "Desktop Entry")
        if not sec:
            continue
        cat = categoria_de(nombre + " " + sec.get("Name", "") + " " + sec.get("Icon", ""))
        if not cat:
            continue
        g, f, c, es = cat
        icono = sec.get("Icon", "").strip()
        if icono and "/" not in icono:
            guardar("categories", icono, suave(g, f, c, 48))
        # nombre en español si falta (por ejemplo "Help")
        texto = open(ruta, encoding="utf-8").read()
        if not re.search(r"^Name\[es\]=", texto, re.M):
            texto = re.sub(r"^(Name=.*)$", r"\1\nName[es]=" + es, texto, count=1, flags=re.M)
            # copia en /usr/local/share (tiene prioridad y no se pisa al actualizar paquetes)
            local = os.path.join(RAIZ, "usr/local/share/desktop-directories")
            os.makedirs(local, exist_ok=True)
            open(os.path.join(local, nombre), "w", encoding="utf-8").write(texto)
            traducidas += 1

# ---------------------------------------------------------------- index.theme
herencia = []
iconos_dir = os.path.join(RAIZ, "usr/share/icons")
if os.path.isdir(iconos_dir):
    for d in sorted(os.listdir(iconos_dir)):
        if d.lower().startswith("pix") and os.path.exists(os.path.join(iconos_dir, d, "index.theme")):
            herencia.append(d)
herencia += ["Papirus-Light", "Papirus", "Adwaita", "hicolor"]
contextos = {"apps": "Applications", "places": "Places", "mimetypes": "MimeTypes",
             "categories": "Categories", "devices": "Devices", "status": "Status"}
usados = sorted(set(escritos.values()))
with open(os.path.join(DEST, "index.theme"), "w", encoding="utf-8") as f:
    f.write("[Icon Theme]\nName=WAWA\nComment=Íconos de WAWA Laptop (la escalera del logo en cada ícono)\n")
    f.write("Inherits=" + ",".join(dict.fromkeys(herencia)) + "\n")
    f.write("Example=folder\n")
    f.write("Directories=" + ",".join("scalable/" + c for c in usados) + "\n\n")
    for c in usados:
        f.write(f"[scalable/{c}]\nSize=48\nMinSize=8\nMaxSize=512\nType=Scalable\nContext={contextos[c]}\n\n")

print(f"Tema de íconos WAWA: {len(escritos)} íconos, {reconocidos} programas reconocidos, "
      f"{traducidas} categorías traducidas. Hereda de: {', '.join(dict.fromkeys(herencia))}")
