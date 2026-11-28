#!/usr/bin/env python3
"""¿Apagar la WAWA?: diálogo de apagado propio (reemplaza "Opciones de apagado" de Raspberry Pi).

Se abre desde el botón de apagar de la barra, desde el menú y desde Inicio WAWA.
"""
import subprocess
import sys

import wawa_comun as wc
from gi.repository import Gdk, Gio, Gtk


class Apagar(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title="Apagar la WAWA")
        self.set_resizable(False)
        self.set_position(Gtk.WindowPosition.CENTER)
        self.set_keep_above(True)
        self.set_type_hint(Gdk.WindowTypeHint.DIALOG)
        wc.clases(self, "wawa-fondo")
        self.connect("key-press-event", self._tecla)

        marco = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        for m in ("start", "end", "top", "bottom"):
            getattr(marco, "set_margin_" + m)(28)
        self.add(marco)

        marco.pack_start(wc.imagen("bot-dormido.png", ancho=200), False, False, 0)
        marco.pack_start(wc.etiqueta("¿Terminaste por hoy?", "h2", xalign=0.5), False, False, 0)
        marco.pack_start(wc.etiqueta("Antes de apagar, guarda tus trabajos. ¡Nos vemos mañana!",
                                     "texto", xalign=0.5, max_chars=34), False, False, 0)

        botones = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        botones.set_halign(Gtk.Align.CENTER)
        botones.set_margin_top(6)
        apagar = self._boton("Apagar", "primario", "apagar", "#FFFFFF")
        apagar.connect("clicked", lambda *_: self._ejecutar(["systemctl", "poweroff"]))
        reiniciar = self._boton("Reiniciar", "secundario", None)
        reiniciar.connect("clicked", lambda *_: self._ejecutar(["systemctl", "reboot"]))
        seguir = self._boton("Seguir aprendiendo", "verde", None)
        seguir.connect("clicked", lambda *_: self.close())
        for b in (apagar, reiniciar, seguir):
            botones.pack_start(b, False, False, 0)
        marco.pack_start(botones, False, False, 0)
        apagar.grab_focus()

    def _boton(self, texto, estilo, icono, color=None):
        b = Gtk.Button()
        wc.clases(b, "boton", estilo)
        caja = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        if icono:
            caja.pack_start(wc.icono(icono, color or wc.TEXTO, 20), False, False, 0)
        caja.pack_start(wc.etiqueta(texto, "boton", wrap=False), False, False, 0)
        b.add(caja)
        return b

    def _tecla(self, _w, ev):
        if ev.keyval == Gdk.KEY_Escape:
            self.close()

    def _ejecutar(self, cmd):
        subprocess.Popen(cmd)
        self.close()


class AppApagar(Gtk.Application):
    def __init__(self):
        super().__init__(application_id="pe.wawa.Apagar", flags=Gio.ApplicationFlags.FLAGS_NONE)

    def do_startup(self):
        Gtk.Application.do_startup(self)
        wc.aplicar_css()

    def do_activate(self):
        ventanas = self.get_windows()
        v = ventanas[0] if ventanas else Apagar(self)
        v.show_all()
        v.present()


if __name__ == "__main__":
    sys.exit(AppApagar().run(sys.argv[:1]))
