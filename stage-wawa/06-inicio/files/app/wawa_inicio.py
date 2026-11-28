#!/usr/bin/env python3
"""Inicio WAWA: pantalla de inicio nativa (GTK 3) con las actividades del estudiante.

Una sola instancia: si ya está abierta, volver a ejecutar `wawa-inicio` la trae al frente.
La configuración de tarjetas y submenús está en /etc/wawa/inicio.json.
"""
import subprocess
import sys
import threading
import time

import wawa_comun as wc
from gi.repository import Gio, GLib, Gtk

COLUMNAS = 3


class Inicio(Gtk.ApplicationWindow):
    def __init__(self, app, escritorio=False):
        super().__init__(application=app, title="Inicio WAWA")
        self.cfg = wc.cargar_json("inicio.json")
        self.escritorio = escritorio
        self.set_decorated(False)
        if escritorio:
            self._preparar_capa_escritorio()
        else:
            self.set_default_size(1280, 800)
            self.maximize()
            wc.clases(self, "wawa-fondo")

        raiz = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        raiz.set_margin_start(40)
        raiz.set_margin_end(40)
        raiz.set_margin_top(16)
        raiz.set_margin_bottom(24)
        self.add(raiz)

        if not escritorio:
            raiz.pack_start(self._cabecera(), False, False, 0)
        else:
            raiz.set_margin_start(0)
            raiz.set_margin_end(0)
            raiz.set_margin_top(0)
            raiz.set_margin_bottom(0)

        cuerpo = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=28)
        raiz.pack_start(cuerpo, True, True, 0)

        self.pila = Gtk.Stack()
        self.pila.set_transition_type(Gtk.StackTransitionType.CROSSFADE)
        self.pila.set_transition_duration(150)
        self.pila.set_hexpand(True)
        cuerpo.pack_start(self.pila, True, True, 0)

        self.pila.add_named(self._pagina_inicio(), "inicio")
        for clave, sub in self.cfg.get("submenus", {}).items():
            self.pila.add_named(self._pagina_submenu(sub), "sub-" + clave)
        self.pila.add_named(self._pagina_apagar(), "apagar")

        self.lbl_burbuja = None
        self.btn_apagar = None
        if not escritorio:
            cuerpo.pack_start(self._columna_wawabot(), False, False, 0)
            pie = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
            self.btn_apagar = self._boton("Apagar", "oscuro", icono="apagar")
            self.btn_apagar.connect("clicked", lambda *_: self.mostrar("apagar"))
            pie.pack_end(self.btn_apagar, False, False, 0)
            raiz.pack_start(pie, False, False, 0)
        else:
            self.lbl_hora = Gtk.Label()
            self.lbl_red = Gtk.Label()

        self.mostrar("inicio")
        GLib.timeout_add_seconds(20, self._actualizar_estado)
        self._actualizar_estado()

    # ---------- modo escritorio: tarjetas dibujadas sobre el fondo, sin ventana ----------
    def _preparar_capa_escritorio(self):
        """Las tarjetas quedan en la capa del escritorio: detrás de las ventanas, sin barra
        de título y sin aparecer en la barra de tareas (igual que el Wawabot)."""
        self.set_app_paintable(True)
        visual = self.get_screen().get_rgba_visual()
        if visual is not None:
            self.set_visual(visual)
        self.connect("draw", self._dibujar_transparente)
        wc.clases(self, "escritorio")
        self.set_skip_taskbar_hint(True)
        self.set_skip_pager_hint(True)
        capa = False
        try:
            import gi
            gi.require_version("GtkLayerShell", "0.1")
            from gi.repository import GtkLayerShell
            if GtkLayerShell.is_supported():
                GtkLayerShell.init_for_window(self)
                GtkLayerShell.set_layer(self, GtkLayerShell.Layer.BOTTOM)
                GtkLayerShell.set_anchor(self, GtkLayerShell.Edge.TOP, True)
                GtkLayerShell.set_anchor(self, GtkLayerShell.Edge.LEFT, True)
                GtkLayerShell.set_margin(self, GtkLayerShell.Edge.TOP, 28)
                GtkLayerShell.set_margin(self, GtkLayerShell.Edge.LEFT, 56)
                GtkLayerShell.set_keyboard_mode(self, GtkLayerShell.KeyboardMode.ON_DEMAND)
                GtkLayerShell.set_namespace(self, "wawa-escritorio")
                capa = True
        except (ValueError, ImportError):
            pass
        if not capa:  # X11 u otro compositor: ventana de tipo escritorio, siempre al fondo
            from gi.repository import Gdk
            self.set_type_hint(Gdk.WindowTypeHint.DESKTOP)
            self.set_keep_below(True)
            self.move(56, 72)
        self.set_size_request(960, -1)

    def _dibujar_transparente(self, _w, cr):
        import cairo
        cr.set_source_rgba(0, 0, 0, 0)
        cr.set_operator(cairo.OPERATOR_SOURCE)
        cr.paint()
        cr.set_operator(cairo.OPERATOR_OVER)
        return False

    # ---------- piezas ----------
    def _cabecera(self):
        caja = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        caja.set_margin_bottom(14)
        caja.pack_start(wc.imagen("logo.png", alto=76), False, False, 0)
        self.lbl_hora = wc.etiqueta("", "pastilla titulo", wrap=False)
        self.lbl_red = wc.etiqueta("", "pastilla", wrap=False)
        for w in (self.lbl_hora, self.lbl_red):
            w.set_valign(Gtk.Align.CENTER)
        caja.pack_end(self.lbl_hora, False, False, 0)
        caja.pack_end(self.lbl_red, False, False, 0)
        return caja

    def _boton(self, texto, estilo, icono=None, color="#FFFFFF"):
        b = Gtk.Button()
        wc.clases(b, "boton", estilo)
        caja = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        if icono:
            caja.pack_start(wc.icono(icono, color if estilo in ("oscuro", "primario") else wc.TEXTO, 20),
                            False, False, 0)
        caja.pack_start(wc.etiqueta(texto, "boton", wrap=False), False, False, 0)
        b.add(caja)
        return b

    def _icono_tarjeta(self, nombre, color, tam=28):
        fondo, trazo = wc.COLORES.get(color, wc.COLORES["verde"])
        caja = Gtk.Box()
        wc.clases(caja, "icono-fondo", "icono-" + (color if color in wc.COLORES else "verde"))
        caja.set_halign(Gtk.Align.START)
        caja.set_valign(Gtk.Align.START)
        caja.add(wc.icono(nombre, trazo, tam))
        return caja

    def _tarjeta(self, t):
        b = Gtk.Button()
        b.set_size_request(-1, 112 if self.escritorio else 140)
        wc.clases(b, "tarjeta")
        color = t.get("color", "verde")
        destacado = color == "destacado"
        if destacado:
            wc.clases(b, "destacado")
        if t.get("accion") == "escritorio":
            wc.clases(b, "punteada")
        if destacado:
            caja = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=20)
            caja.pack_start(self._icono_tarjeta(t.get("icono", "chat"), color, 42), False, False, 0)
            textos = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
            textos.set_valign(Gtk.Align.CENTER)
            textos.pack_start(wc.etiqueta(t["titulo"], "titulo-grande"), False, False, 0)
            textos.pack_start(wc.etiqueta(t.get("desc", ""), "texto"), False, False, 0)
            caja.pack_start(textos, True, True, 0)
        else:
            caja = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
            caja.pack_start(self._icono_tarjeta(t.get("icono", "carpeta"), color), False, False, 0)
            caja.pack_end(wc.etiqueta(t.get("desc", ""), "desc"), False, False, 0)
            caja.pack_end(wc.etiqueta(t["titulo"], "titulo"), False, False, 0)
        b.add(caja)
        b.connect("clicked", self._al_tocar, t)
        return b

    def _al_tocar(self, _b, t):
        if t.get("submenu"):
            self.mostrar("sub-" + t["submenu"])
        elif t.get("accion") == "escritorio":
            if not self.escritorio:
                self.hide()
        elif t.get("cmd"):
            wc.lanzar(t["cmd"], self, t.get("titulo", "Esta actividad"))

    def _titulos(self, titulo, sub):
        caja = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        caja.set_margin_bottom(20)
        caja.pack_start(wc.etiqueta(titulo, "h1"), False, False, 0)
        caja.pack_start(wc.etiqueta(sub, "sub"), False, False, 0)
        return caja

    def _pagina_inicio(self):
        caja = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        caja.pack_start(self._titulos(self.cfg.get("saludo", "¡Hola!"),
                                      self.cfg.get("subtitulo", "")), False, False, 0)
        if self.escritorio:
            caja.get_children()[0].set_margin_bottom(14)
        grilla = Gtk.Grid(column_spacing=16, row_spacing=16, column_homogeneous=True)
        columnas = 4 if self.escritorio else COLUMNAS  # en el escritorio: 2 filas, deja libre al Wawabot
        fila = col = 0
        for t in self.cfg.get("tarjetas", []):
            if self.escritorio and t.get("accion") == "escritorio":
                continue
            ancho = min(int(t.get("ancho", 1)), columnas)
            if col + ancho > columnas:
                fila, col = fila + 1, 0
            grilla.attach(self._tarjeta(t), col, fila, ancho, 1)
            col += ancho
            if col >= columnas:
                fila, col = fila + 1, 0
        caja.pack_start(grilla, False, False, 0)
        return caja

    def _app_tarjeta(self, a):
        b = Gtk.Button()
        wc.clases(b, "tarjeta")
        caja = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        arriba = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        arriba.pack_start(self._icono_tarjeta(a.get("icono", "juegos"), a.get("color", "verde"), 34),
                          False, False, 0)
        if a.get("etiqueta"):
            et = wc.etiqueta(a["etiqueta"], "etiqueta", wrap=False)
            et.set_valign(Gtk.Align.START)
            arriba.pack_end(et, False, False, 0)
        caja.pack_start(arriba, False, False, 0)
        tit = wc.etiqueta(a["titulo"], "titulo")
        caja.pack_start(tit, False, False, 0)
        caja.pack_start(wc.etiqueta(a.get("desc", ""), "desc", max_chars=28), False, False, 0)
        b.add(caja)
        b.connect("clicked", lambda *_: wc.lanzar(a.get("cmd"), self, a.get("titulo", "Esta actividad")))
        return b

    def _pagina_submenu(self, sub):
        caja = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        arriba = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=24)
        volver = self._boton("Volver al inicio", "verde", icono="atras")
        volver.set_valign(Gtk.Align.CENTER)
        volver.connect("clicked", lambda *_: self.mostrar("inicio"))
        arriba.pack_start(volver, False, False, 0)
        arriba.pack_start(self._titulos(sub.get("titulo", ""), sub.get("subtitulo", "")), False, False, 0)
        caja.pack_start(arriba, False, False, 0)
        grilla = Gtk.Grid(column_spacing=18, row_spacing=18, column_homogeneous=True)
        for i, a in enumerate(sub.get("apps", [])):
            grilla.attach(self._app_tarjeta(a), i % COLUMNAS, i // COLUMNAS, 1, 1)
        caja.pack_start(grilla, False, False, 0)
        caja.burbuja = sub.get("burbuja")
        return caja

    def _pagina_apagar(self):
        caja = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16)
        caja.set_halign(Gtk.Align.CENTER)
        caja.set_valign(Gtk.Align.CENTER)
        marco = Gtk.Box()
        wc.clases(marco, "tarjeta-blanca")
        tarjeta = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16)
        for m in ("start", "end", "top", "bottom"):
            getattr(tarjeta, "set_margin_" + m)(32)
        marco.add(tarjeta)
        tarjeta.pack_start(wc.imagen("bot-dormido.png", ancho=220), False, False, 0)
        tit = wc.etiqueta("¿Terminaste por hoy?", "h2", xalign=0.5)
        tarjeta.pack_start(tit, False, False, 0)
        tarjeta.pack_start(wc.etiqueta("Antes de apagar, guarda tus trabajos. ¡Nos vemos mañana!",
                                       "texto", xalign=0.5, max_chars=34), False, False, 0)
        botones = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=14)
        botones.set_halign(Gtk.Align.CENTER)
        si = self._boton("Apagar", "primario", icono="apagar")
        si.connect("clicked", self._apagar)
        no = self._boton("Seguir aprendiendo", "secundario")
        no.connect("clicked", lambda *_: self.mostrar("inicio"))
        botones.pack_start(si, False, False, 0)
        botones.pack_start(no, False, False, 0)
        tarjeta.pack_start(botones, False, False, 0)
        caja.pack_start(marco, False, False, 0)
        caja.burbuja = "Zzz… ¡Hasta mañana!"
        return caja

    def _columna_wawabot(self):
        caja = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        caja.set_size_request(340, -1)
        caja.set_margin_top(20)
        marco = Gtk.Box()
        wc.clases(marco, "burbuja")
        self.lbl_burbuja = wc.etiqueta("", None, xalign=0.5, max_chars=26)
        self.lbl_burbuja.set_justify(Gtk.Justification.CENTER)
        self.lbl_burbuja.set_hexpand(True)
        marco.pack_start(self.lbl_burbuja, True, True, 0)
        caja.pack_start(marco, False, False, 0)
        caja.pack_start(wc.imagen("bot-laptop-rombo.png", ancho=320), False, False, 0)
        return caja

    # ---------- acciones ----------
    def mostrar(self, pagina):
        self.pila.set_visible_child_name(pagina)
        hijo = self.pila.get_visible_child()
        texto = getattr(hijo, "burbuja", None) or self.cfg.get("burbuja", "")
        if self.lbl_burbuja is not None:
            self.lbl_burbuja.set_text(texto)
        if self.btn_apagar is not None:
            self.btn_apagar.set_visible(pagina != "apagar")

    def _actualizar_estado(self):
        self.lbl_hora.set_text(time.strftime("%H:%M"))

        def revisar():  # en segundo plano: sin internet la consulta tarda y no debe congelar
            ok = wc.hay_internet(1.0)
            GLib.idle_add(self.lbl_red.set_text,
                          "Con internet" if ok else "Sin internet: todo funciona igual")

        threading.Thread(target=revisar, daemon=True).start()
        return True

    def _apagar(self, *_):
        subprocess.Popen(["systemctl", "poweroff"])


class AppInicio(Gtk.Application):
    def __init__(self):
        super().__init__(application_id="pe.wawa.Inicio", flags=Gio.ApplicationFlags.FLAGS_NONE)
        self.ventana = None

    def do_startup(self):
        Gtk.Application.do_startup(self)
        wc.aplicar_css()

    def do_activate(self):
        if self.ventana is None:
            self.ventana = Inicio(self)
            self.ventana.connect("delete-event", lambda w, e: w.hide() or True)
        self.ventana.mostrar("inicio")
        self.ventana.show_all()
        self.ventana.present()


class AppEscritorio(Gtk.Application):
    """Tarjetas de Inicio WAWA sobre el escritorio (se abre al iniciar sesión)."""
    def __init__(self):
        super().__init__(application_id="pe.wawa.Escritorio", flags=Gio.ApplicationFlags.FLAGS_NONE)
        self.ventana = None

    def do_startup(self):
        Gtk.Application.do_startup(self)
        wc.aplicar_css()

    def do_activate(self):
        if self.ventana is None:
            self.ventana = Inicio(self, escritorio=True)
            self.ventana.connect("delete-event", lambda w, e: True)  # no se cierra
        self.ventana.mostrar("inicio")
        self.ventana.show_all()


def main():
    if "--escritorio" in sys.argv:
        sys.argv.remove("--escritorio")
        return AppEscritorio().run(sys.argv)
    app = AppInicio()
    return app.run(sys.argv)


if __name__ == "__main__":
    sys.exit(main())
