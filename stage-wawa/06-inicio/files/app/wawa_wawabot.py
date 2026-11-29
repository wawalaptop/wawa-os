#!/usr/bin/env python3
"""Wawabot: el guía de WAWA en el escritorio, con tutorial y preguntas frecuentes.

- Queda en la esquina inferior izquierda del escritorio (detrás de las ventanas).
- La primera vez saluda y ofrece el tutorial.
- Un clic: menú (Ir al inicio, Tutorial, Preguntas frecuentes, Ocultar por hoy, No mostrar más).
- "Ocultar por hoy": desaparece hasta el próximo encendido. "No mostrar más": no vuelve
  hasta que el estudiante lo llame desde Ayuda de WAWA (botón "Mostrar a Wawabot") o con
  `wawa-wawabot --mostrar`.
- Solo el dibujo (y la burbuja abierta) recibe clics: la parte transparente de la ventana
  deja pasar los clics al escritorio.
- Doble clic: abre la ayuda.
- `wawa-wawabot --ayuda` / `--preguntas` abre directamente la ayuda.
- Nunca interrumpe: solo habla cuando el estudiante lo toca (o la primera vez).
- Para desactivarlo en una laptop: root crea el archivo /etc/wawa/sin-wawabot
"""
import os
import sys

import wawa_comun as wc
from gi.repository import Gdk, Gio, GLib, Gtk

try:
    import gi
    gi.require_version("GtkLayerShell", "0.1")
    from gi.repository import GtkLayerShell
    HAY_LAYER_SHELL = True
except (ImportError, ValueError):
    HAY_LAYER_SHELL = False

MARCA_BIENVENIDA = os.path.join(wc.CONFIG_USUARIO, "bienvenida-vista")
MARCA_OCULTO = os.path.join(wc.CONFIG_USUARIO, "wawabot-oculto")


def oculto_para_siempre():
    return os.path.exists(MARCA_OCULTO)


def recordar_oculto(si):
    try:
        if si:
            os.makedirs(wc.CONFIG_USUARIO, exist_ok=True)
            open(MARCA_OCULTO, "w").close()
        elif os.path.exists(MARCA_OCULTO):
            os.remove(MARCA_OCULTO)
    except OSError:
        pass


# ======================================================================
# Ventana de ayuda: tutorial + preguntas frecuentes
# ======================================================================
class Ayuda(Gtk.Window):
    def __init__(self, app):
        super().__init__(title="Ayuda de WAWA")
        self.set_application(app)
        self.set_default_size(980, 640)
        self.set_position(Gtk.WindowPosition.CENTER)
        wc.clases(self, "wawa-fondo")
        self.connect("delete-event", lambda w, e: w.hide() or True)

        caja = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        self.add(caja)
        self.pila = Gtk.Stack()
        self.pila.set_transition_type(Gtk.StackTransitionType.SLIDE_LEFT_RIGHT)
        selector = Gtk.StackSwitcher(stack=self.pila)
        selector.set_halign(Gtk.Align.CENTER)
        selector.set_margin_top(14)
        selector.set_margin_bottom(6)
        caja.pack_start(selector, False, False, 0)
        caja.pack_start(self.pila, True, True, 0)

        pie = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        pie.set_halign(Gtk.Align.CENTER)
        pie.set_margin_bottom(12)
        self.btn_mostrar = Gtk.Button(label="Mostrar a Wawabot en el escritorio")
        wc.clases(self.btn_mostrar, "boton", "secundario")
        self.btn_mostrar.connect("clicked", lambda *_: app.mostrar_bot())
        pie.pack_start(self.btn_mostrar, False, False, 0)
        caja.pack_start(pie, False, False, 0)

        self.pasos = wc.cargar_json("tutorial.json", {"pasos": []}).get("pasos", [])
        self.paso = 0
        self.pila.add_titled(self._tutorial(), "tutorial", "Tutorial")
        self.pila.add_titled(self._preguntas(), "preguntas", "Preguntas frecuentes")
        self._mostrar_paso()

    # ----- tutorial -----
    def _tutorial(self):
        caja = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        caja.set_border_width(24)
        centro = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=40)
        centro.set_valign(Gtk.Align.CENTER)
        centro.set_vexpand(True)
        self.img_paso = Gtk.Image()
        centro.pack_start(self.img_paso, False, False, 0)
        textos = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16)
        textos.set_valign(Gtk.Align.CENTER)
        self.lbl_titulo = wc.etiqueta("", "h1", max_chars=22)
        self.lbl_texto = wc.etiqueta("", "texto", max_chars=36)
        self.lbl_consejo = wc.etiqueta("", "consejo", max_chars=40)
        for w in (self.lbl_titulo, self.lbl_texto, self.lbl_consejo):
            textos.pack_start(w, False, False, 0)
        centro.pack_start(textos, True, True, 0)
        caja.pack_start(centro, True, True, 0)

        pie = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        self.btn_atras = Gtk.Button(label="Atrás")
        wc.clases(self.btn_atras, "boton", "secundario")
        self.btn_atras.connect("clicked", lambda *_: self._ir(-1))
        self.btn_sig = Gtk.Button(label="Siguiente")
        wc.clases(self.btn_sig, "boton", "primario")
        self.btn_sig.connect("clicked", lambda *_: self._ir(+1))
        self.puntos = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        self.puntos.set_halign(Gtk.Align.CENTER)
        self.puntos.set_valign(Gtk.Align.CENTER)
        pie.pack_start(self.btn_atras, False, False, 0)
        pie.set_center_widget(self.puntos)
        pie.pack_end(self.btn_sig, False, False, 0)
        caja.pack_end(pie, False, False, 0)
        return caja

    def _mostrar_paso(self):
        if not self.pasos:
            return
        p = self.pasos[self.paso]
        try:
            from gi.repository import GdkPixbuf
            pb = GdkPixbuf.Pixbuf.new_from_file_at_scale(wc.asset(p.get("imagen", "bot-corazon-rombo.png")),
                                                         300, 320, True)
            self.img_paso.set_from_pixbuf(pb)
        except Exception:
            self.img_paso.clear()
        self.lbl_titulo.set_text(p.get("titulo", ""))
        self.lbl_texto.set_text(p.get("texto", ""))
        self.lbl_consejo.set_text(p.get("consejo", ""))
        for hijo in self.puntos.get_children():
            self.puntos.remove(hijo)
        for i in range(len(self.pasos)):
            d = Gtk.Box()
            wc.clases(d, "punto")
            if i < self.paso:
                wc.clases(d, "hecho")
            elif i == self.paso:
                wc.clases(d, "actual")
            self.puntos.pack_start(d, False, False, 0)
        self.puntos.show_all()
        self.btn_atras.set_sensitive(self.paso > 0)
        self.btn_sig.set_label("Empezar" if self.paso == len(self.pasos) - 1 else "Siguiente")

    def _ir(self, delta):
        if delta > 0 and self.paso == len(self.pasos) - 1:
            self.hide()
            self.paso = 0
            self._mostrar_paso()
            return
        self.paso = max(0, min(len(self.pasos) - 1, self.paso + delta))
        self._mostrar_paso()

    # ----- preguntas frecuentes -----
    def _preguntas(self):
        caja = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=28)
        caja.set_border_width(24)
        izq = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        burbuja = Gtk.Box()
        wc.clases(burbuja, "burbuja")
        burbuja.add(wc.etiqueta("¿En qué te ayudo hoy?", None, xalign=0.5))
        izq.pack_start(burbuja, False, False, 0)
        izq.pack_start(wc.imagen("bot-pregunta.png", ancho=220), False, False, 0)
        caja.pack_start(izq, False, False, 0)

        der = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        self.buscador = Gtk.SearchEntry()
        self.buscador.set_placeholder_text("Escribe tu pregunta, por ejemplo: guardar")
        wc.clases(self.buscador, "buscador")
        self.buscador.connect("search-changed", self._filtrar)
        der.pack_start(self.buscador, False, False, 0)

        lista = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        self.items = []
        for q in wc.cargar_json("preguntas.json", {"preguntas": []}).get("preguntas", []):
            exp = Gtk.Expander(label=q.get("p", ""))
            exp.add(wc.etiqueta(q.get("r", ""), "respuesta", max_chars=60))
            lista.pack_start(exp, False, False, 0)
            self.items.append((exp, wc.normalizar(q.get("p", "") + " " + q.get("r", ""))))
        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        scroll.add(lista)
        der.pack_start(scroll, True, True, 0)

        pie = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        pie.set_halign(Gtk.Align.CENTER)
        pie.pack_start(wc.etiqueta("¿No encuentras tu pregunta?", "texto", wrap=False), False, False, 0)
        ia = Gtk.Button(label="Pregúntale a EDUCAT IA")
        wc.clases(ia, "boton", "primario")
        ia.connect("clicked", lambda *_: wc.lanzar([["wawa-educat-ia"]], self, "EDUCAT IA"))
        pie.pack_start(ia, False, False, 0)
        der.pack_start(pie, False, False, 0)
        caja.pack_start(der, True, True, 0)
        return caja

    def _filtrar(self, entry):
        t = wc.normalizar(entry.get_text().strip())
        for exp, texto in self.items:
            exp.set_visible(not t or all(p in texto for p in t.split()))

    def actualizar_boton(self):
        bot = self.get_application().bot
        self.btn_mostrar.set_visible(bot is None or not bot.get_visible())

    def abrir(self, pagina="tutorial"):
        self.show_all()
        self.pila.set_visible_child_name(pagina)
        self.present()


# ======================================================================
# Wawabot en el escritorio
# ======================================================================
class Wawabot(Gtk.Window):
    def __init__(self, app):
        super().__init__(title="Wawabot")
        self.app = app
        self.set_application(app)
        self.set_decorated(False)
        self.set_resizable(False)
        self.set_skip_taskbar_hint(True)
        self.set_skip_pager_hint(True)
        self.set_app_paintable(True)
        visual = self.get_screen().get_rgba_visual()
        if visual is not None:
            self.set_visual(visual)
        self.connect("draw", self._fondo_transparente)
        self.connect("delete-event", lambda *_: True)

        caja = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        self.add(caja)

        self.revelador = Gtk.Revealer()
        self.revelador.set_transition_type(Gtk.RevealerTransitionType.CROSSFADE)
        self.burbuja = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        wc.clases(self.burbuja, "burbuja")
        self.burbuja.set_size_request(320, -1)
        self.revelador.add(self.burbuja)
        caja.pack_start(self.revelador, False, False, 0)

        evento = Gtk.EventBox()
        evento.set_visible_window(False)
        evento.add(wc.imagen("bot-corazon.png", ancho=150))
        evento.set_halign(Gtk.Align.START)
        evento.connect("button-press-event", self._clic)
        caja.pack_start(evento, False, False, 0)
        self.evento = evento

        # Solo el dibujo y la burbuja reciben clics (ver _region_clic)
        self.connect("size-allocate", lambda *_: GLib.idle_add(self._region_clic))
        self.revelador.connect("notify::child-revealed", lambda *_: self._region_clic())

        self._ubicar()

    def _region_clic(self):
        import cairo
        if not self.get_realized():
            return False
        rects = []
        a = self.evento.get_allocation()
        if a.width > 1:
            rects.append(cairo.RectangleInt(a.x, a.y, a.width, a.height))
        if self.revelador.get_reveal_child() or self.revelador.get_child_revealed():
            b = self.revelador.get_allocation()
            if b.width > 1:
                rects.append(cairo.RectangleInt(b.x, b.y, b.width, b.height))
        if rects:
            self.input_shape_combine_region(cairo.Region(rects))
        return False

    def _fondo_transparente(self, _w, cr):
        import cairo
        cr.set_source_rgba(0, 0, 0, 0)
        cr.set_operator(cairo.OPERATOR_SOURCE)
        cr.paint()
        cr.set_operator(cairo.OPERATOR_OVER)
        return False

    def _ubicar(self):
        if HAY_LAYER_SHELL:
            try:
                if GtkLayerShell.is_supported():
                    GtkLayerShell.init_for_window(self)
                    GtkLayerShell.set_layer(self, GtkLayerShell.Layer.BOTTOM)  # detrás de las ventanas
                    GtkLayerShell.set_anchor(self, GtkLayerShell.Edge.LEFT, True)
                    GtkLayerShell.set_anchor(self, GtkLayerShell.Edge.BOTTOM, True)
                    GtkLayerShell.set_margin(self, GtkLayerShell.Edge.LEFT, 24)
                    GtkLayerShell.set_margin(self, GtkLayerShell.Edge.BOTTOM, 24)
                    GtkLayerShell.set_keyboard_mode(self, GtkLayerShell.KeyboardMode.NONE)
                    return
            except Exception:
                pass
        # Respaldo (X11 u otro escritorio): ventana fija abajo a la izquierda.
        self.set_keep_below(True)
        self.set_type_hint(Gdk.WindowTypeHint.DOCK)
        display = Gdk.Display.get_default()
        monitor = display.get_primary_monitor() or display.get_monitor(0)
        geo = monitor.get_workarea()
        self.connect("size-allocate",
                     lambda w, a: w.move(geo.x + 24, geo.y + geo.height - a.height - 24))

    # ----- burbuja -----
    def _limpiar_burbuja(self):
        for h in self.burbuja.get_children():
            self.burbuja.remove(h)

    def _boton(self, texto, estilo, accion):
        b = Gtk.Button(label=texto)
        wc.clases(b, "boton", estilo)
        b.connect("clicked", lambda *_: (self.ocultar_burbuja(), accion()))
        return b

    def bienvenida(self):
        self._limpiar_burbuja()
        self.burbuja.pack_start(wc.etiqueta("¡Hola! Soy Wawabot", "titulo"), False, False, 0)
        self.burbuja.pack_start(wc.etiqueta("Esta es tu nueva WAWA. ¿Quieres que te enseñe a usarla? "
                                            "Son 6 pasos cortitos.", None, max_chars=30), False, False, 0)
        fila = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        fila.pack_start(self._boton("¡Sí, vamos!", "primario", lambda: self.app.ayuda("tutorial")),
                        False, False, 0)
        fila.pack_start(self._boton("Después", "secundario", lambda: None), False, False, 0)
        self.burbuja.pack_start(fila, False, False, 0)
        self._mostrar_burbuja()
        os.makedirs(wc.CONFIG_USUARIO, exist_ok=True)
        try:
            open(MARCA_BIENVENIDA, "w").close()
        except OSError:
            pass

    def menu(self):
        self._limpiar_burbuja()
        self.burbuja.pack_start(wc.etiqueta("¿En qué te ayudo?", "titulo"), False, False, 0)
        for texto, estilo, accion in (
            ("Ir al inicio", "primario", lambda: wc.lanzar([["wawa-inicio"]], None, "El inicio")),
            ("Ver el tutorial", "verde", lambda: self.app.ayuda("tutorial")),
            ("Preguntas frecuentes", "verde", lambda: self.app.ayuda("preguntas")),
            ("Ocultar por hoy", "secundario", self.ocultar_hoy),
            ("No mostrar más", "secundario", self.ocultar_siempre),
        ):
            self.burbuja.pack_start(self._boton(texto, estilo, accion), False, False, 0)
        self._mostrar_burbuja()

    def ocultar_hoy(self):
        GLib.timeout_add(260, lambda: (self.hide(), False)[1])

    def ocultar_siempre(self):
        recordar_oculto(True)
        self.ocultar_hoy()

    def _mostrar_burbuja(self):
        self.revelador.show()
        self.burbuja.show_all()
        self.revelador.set_reveal_child(True)

    def ocultar_burbuja(self):
        self.revelador.set_reveal_child(False)
        GLib.timeout_add(250, self._encoger)

    def _encoger(self):
        if not self.revelador.get_reveal_child():
            self.revelador.hide()   # sin esto la ventana transparente queda grande
        self.resize(1, 1)
        self._region_clic()
        return False

    def _clic(self, _w, ev):
        if ev.type == Gdk.EventType._2BUTTON_PRESS:
            self.ocultar_burbuja()
            self.app.ayuda("tutorial")
        elif ev.type == Gdk.EventType.BUTTON_PRESS and ev.button == 1:
            if self.revelador.get_reveal_child():
                self.ocultar_burbuja()
            else:
                self.menu()
        return True


class AppWawabot(Gtk.Application):
    def __init__(self):
        super().__init__(application_id="pe.wawa.Wawabot",
                         flags=Gio.ApplicationFlags.HANDLES_COMMAND_LINE)
        self.bot = None
        self.ventana_ayuda = None

    def do_startup(self):
        Gtk.Application.do_startup(self)
        wc.aplicar_css()

    def ayuda(self, pagina="tutorial"):
        if self.ventana_ayuda is None:
            self.ventana_ayuda = Ayuda(self)
        self.ventana_ayuda.abrir(pagina)
        self.ventana_ayuda.actualizar_boton()

    def mostrar_bot(self):
        recordar_oculto(False)
        if os.path.exists(os.path.join(wc.ETC, "sin-wawabot")):
            return
        if self.bot is None:
            self.bot = Wawabot(self)
        self.bot.show_all()
        self.bot.revelador.hide()
        if self.ventana_ayuda is not None:
            self.ventana_ayuda.actualizar_boton()

    def do_command_line(self, linea):
        args = linea.get_arguments()[1:]
        if "--ayuda" in args:
            self.ayuda("tutorial")
        elif "--preguntas" in args:
            self.ayuda("preguntas")
        if "--mostrar" in args:
            self.mostrar_bot()
        elif self.bot is None and not os.path.exists(os.path.join(wc.ETC, "sin-wawabot")) \
                and "--solo-ayuda" not in args and not oculto_para_siempre():
            self.bot = Wawabot(self)
            self.bot.show_all()
            self.bot.revelador.hide()
            if not os.path.exists(MARCA_BIENVENIDA):
                GLib.timeout_add_seconds(4, lambda: (self.bot.bienvenida(), False)[1])
        return 0


def main():
    app = AppWawabot()
    return app.run(sys.argv)


if __name__ == "__main__":
    sys.exit(main())
