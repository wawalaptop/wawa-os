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
             "categories": "Categories", "devices": "Devices"}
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
