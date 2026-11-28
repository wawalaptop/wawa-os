#!/usr/bin/env python3
"""Abre EDUCAT IA según el modo configurado en /etc/wawa/educat-ia.env.

  en-linea -> abre la web de EDUCAT IA (IA_URL). No usa RAM de la laptop.
  local    -> enciende el modelo de la laptop (servicio educat-ia) y abre su chat.
              El modelo sale de la RAM solo tras IA_REPOSO segundos sin uso.
  auto     -> menos de 6 GB de RAM: en línea. 6 GB o más: en línea si hay internet,
              si no, local.
"""
import os
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request

import wawa_comun as wc
from gi.repository import GLib, Gtk

ENV = os.path.join(wc.ETC, "educat-ia.env")


def leer_env():
    datos = {}
    try:
        with open(ENV, encoding="utf-8") as f:
            for linea in f:
                linea = linea.strip()
                if linea and not linea.startswith("#") and "=" in linea:
                    k, v = linea.split("=", 1)
                    datos[k.strip()] = v.strip().strip('"').strip("'")
    except OSError:
        pass
    return datos


def responde(url, timeout=5):
    try:
        req = urllib.request.Request(url, method="GET", headers={"User-Agent": "WAWA-OS"})
        with urllib.request.urlopen(req, timeout=timeout):
            return True
    except urllib.error.HTTPError:
        return True  # el servidor existe aunque responda con error
    except Exception:
        return False


def abrir_ventana(url):
    for nav in ("chromium", "chromium-browser"):
        if shutil.which(nav):
            subprocess.Popen([nav, f"--app={url}", "--no-first-run", "--password-store=basic"],
                             start_new_session=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return True
    subprocess.Popen(["xdg-open", url], start_new_session=True)
    return True


def esperar_local(url_salud, segundos=120):
    """Muestra una ventanita 'Preparando...' mientras carga el modelo."""
    win = Gtk.Window(title="EDUCAT IA")
    win.set_position(Gtk.WindowPosition.CENTER)
    win.set_default_size(420, 300)
    wc.clases(win, "wawa-fondo")
    caja = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
    caja.set_border_width(24)
    caja.pack_start(wc.imagen("bot-laptop.png", ancho=170), False, False, 0)
    caja.pack_start(wc.etiqueta("Preparando EDUCAT IA…", "h2", xalign=0.5), False, False, 0)
    caja.pack_start(wc.etiqueta("La primera vez tarda un poquito.", "sub", xalign=0.5), False, False, 0)
    spinner = Gtk.Spinner()
    spinner.start()
    caja.pack_start(spinner, False, False, 0)
    win.add(caja)
    win.show_all()

    resultado = {"ok": False}
    inicio = time.time()

    def revisar():
        if responde(url_salud, timeout=2):
            resultado["ok"] = True
            Gtk.main_quit()
            return False
        if time.time() - inicio > segundos:
            Gtk.main_quit()
            return False
        return True

    win.connect("destroy", lambda *_: Gtk.main_quit())
    GLib.timeout_add(1000, revisar)
    Gtk.main()
    win.destroy()
    return resultado["ok"]


def main():
    wc.aplicar_css()
    env = leer_env()
    modo = env.get("IA_MODO", "auto").lower()
    url = env.get("IA_URL", "").strip()
    puerto = env.get("IA_PUERTO", "8080")
    local = f"http://127.0.0.1:{puerto}"
    modelo = env.get("IA_MODELO", "/opt/wawa/ia/modelos/modelo.gguf")

    if modo == "auto":
        if wc.ram_gb() < 6:
            modo = "en-linea"
        else:
            modo = "en-linea" if (url and responde(url)) else "local"

    if modo == "en-linea":
        if not url:
            wc.aviso(None, "EDUCAT IA todavía no está configurada",
                     "El equipo WAWA debe escribir la dirección del servidor en "
                     "/etc/wawa/educat-ia.env (IA_URL).")
            return 1
        if not responde(url):
            wc.aviso(None, "Sin conexión a internet",
                     "En esta laptop EDUCAT IA funciona por internet. Conéctate a una red "
                     "Wi-Fi e inténtalo otra vez. Mientras tanto, la Biblioteca y los "
                     "juegos funcionan sin internet.")
            return 1
        abrir_ventana(url)
        return 0

    # modo local
    if not os.path.exists(modelo):
        wc.aviso(None, "EDUCAT IA local no está instalada",
                 "Esta laptop no tiene el modelo de IA. Pide ayuda al equipo WAWA.")
        return 1
    if not responde(local + "/health", timeout=2):
        subprocess.run(["systemctl", "start", "--no-ask-password", "educat-ia.service"],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if not esperar_local(local + "/health"):
            wc.aviso(None, "EDUCAT IA no pudo iniciar",
                     "Pide ayuda a tu profe o al equipo WAWA (comando: wawa-estado).")
            return 1
    abrir_ventana(local)
    return 0


if __name__ == "__main__":
    sys.exit(main())
