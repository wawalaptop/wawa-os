"""Juego de íconos WAWA (fuente única: sirve para las maquetas y luego para el tema del sistema).

Estilo:
- Glifos de línea en cuadrícula de 24, trazo 2, puntas redondas.
- Íconos de programa: baldosa redondeada de color de marca + glifo blanco + "andén"
  (escalera de 4 peldaños) en la esquina inferior derecha, tomada del logo.
- Carpetas: pestaña escalonada. Archivos: esquina doblada en escalera.
"""
MAG, MAGD, VER, VERD, AMA, TXT, CREMA = '#E7287B', '#CE1073', '#89BB60', '#4F7A2C', '#FCBD1D', '#2E2A27', '#FFF6E2'

G = {
 'casa': '<path d="M4 11l8-7 8 7v8a1 1 0 0 1-1 1h-4v-6H9v6H5a1 1 0 0 1-1-1z"/>',
 'ia': '<path d="M4 5h16v11H9l-5 4z"/><path d="M12 7.2l1 2.1 2.1 1-2.1 1-1 2.1-1-2.1-2.1-1 2.1-1z"/>',
 'libro': '<path d="M4 5c3-1 6-1 8 1 2-2 5-2 8-1v14c-3-1-6-1-8 1-2-2-5-2-8-1z"/><path d="M12 6v14"/>',
 'carpeta': '<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
 'estrella': '<path d="M12 4l2.4 4.9 5.4.8-3.9 3.8.9 5.4L12 16.4l-4.8 2.5.9-5.4-3.9-3.8 5.4-.8z"/>',
 'corazon': '<path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z"/>',
 'apagar': '<path d="M12 3v8M7.5 6.5a7 7 0 1 0 9 0"/>',
 'globo': '<circle cx="12" cy="12" r="8.5"/><path d="M3.5 12h17M12 3.5c2.6 2.4 3.8 5.2 3.8 8.5s-1.2 6.1-3.8 8.5c-2.6-2.4-3.8-5.2-3.8-8.5s1.2-6.1 3.8-8.5z"/>',
 'terminal': '<rect x="3" y="4" width="18" height="16" rx="2.5"/><path d="M7 9l3 3-3 3M12.5 15H17"/>',
 'codigo': '<path d="M8 8l-4 4 4 4M16 8l4 4-4 4M13.5 5l-3 14"/>',
 'matraz': '<path d="M9 3h6M10 3v6l-5 9a1.5 1.5 0 0 0 1.3 2.2h11.4A1.5 1.5 0 0 0 19 18l-5-9V3M7.6 14h8.8"/>',
 'documento': '<path d="M6 3h9l4 4v14H6z"/><path d="M15 3v4h4M9 12h7M9 16h7"/>',
 'video': '<rect x="3" y="5" width="18" height="14" rx="3"/><path d="M10 9l5 3-5 3z"/>',
 'nota': '<path d="M9 17.5V6l10-2v11.5"/><circle cx="6.5" cy="17.5" r="2.5"/><circle cx="16.5" cy="15.5" r="2.5"/>',
 'paleta': '<path d="M12 3a9 9 0 1 0 0 18c1.2 0 1.8-.9 1.8-1.8 0-1-.9-1.4-.9-2.4 0-1 .8-1.8 1.8-1.8H17a4 4 0 0 0 4-4c0-4.4-4-8-9-8z"/><circle cx="7.5" cy="11.5" r="1"/><circle cx="10" cy="7.5" r="1"/><circle cx="14.5" cy="7.5" r="1"/>',
 'juegos': '<rect x="4" y="4" width="7" height="7" rx="1.5"/><rect x="13" y="4" width="7" height="7" rx="1.5"/><rect x="4" y="13" width="7" height="7" rx="1.5"/><circle cx="16.5" cy="16.5" r="3.5"/>',
 'llave': '<path d="M15 4a5 5 0 0 0-4.6 6.9L4 17.3 6.7 20l6.4-6.4A5 5 0 0 0 20 9l-3 1-2-2 1-3z"/>',
 'engranaje': '<path d="M10.3 3h3.4l.5 2.4 1.6.7 2.1-1.3 2.4 2.4-1.3 2.1.7 1.6 2.4.5v3.4l-2.4.5-.7 1.6 1.3 2.1-2.4 2.4-2.1-1.3-1.6.7-.5 2.4h-3.4l-.5-2.4-1.6-.7-2.1 1.3-2.4-2.4 1.3-2.1-.7-1.6L3 13.7v-3.4l2.4-.5.7-1.6-1.3-2.1 2.4-2.4 2.1 1.3 1.6-.7z"/><circle cx="12" cy="12" r="3"/>',
 'birrete': '<path d="M2.5 9.5L12 5l9.5 4.5L12 14z"/><path d="M6.5 11.5v4.5c3 2.4 8 2.4 11 0v-4.5M21.5 9.5v5"/>',
 'descarga': '<path d="M12 4v11M7 10.5l5 4.5 5-4.5M5 19h14"/>',
 'imagen': '<rect x="3" y="5" width="18" height="14" rx="2.5"/><path d="M3.5 16.5l5-5 4 4 3-3 5 5"/><circle cx="16" cy="9" r="1.6"/>',
 'camara_video': '<rect x="3" y="6" width="13" height="12" rx="2.5"/><path d="M16 10.5l5-3v9l-5-3z"/>',
 'bluetooth': '<path d="M7 7.5l10 9-5 4.5V3l5 4.5-10 9"/>',
 'volumen': '<path d="M4 9h4l5-4v14l-5-4H4z"/><path d="M16.5 8.5a5 5 0 0 1 0 7M19 6a8.5 8.5 0 0 1 0 12"/>',
 'silencio': '<path d="M4 9h4l5-4v14l-5-4H4z"/><path d="M16.5 9.5l5 5M21.5 9.5l-5 5"/>',
 'bateria': '<rect x="2.5" y="7" width="17" height="10" rx="2.5"/><path d="M22 10.5v3"/><rect x="5" y="9.5" width="9" height="5" rx="1" fill="COLOR" stroke="none"/>',
 'cargando': '<rect x="2.5" y="7" width="17" height="10" rx="2.5"/><path d="M22 10.5v3M12 8.5l-3 3.5h4l-3 3.5"/>',
 'micro': '<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5.5 11a6.5 6.5 0 0 0 13 0M12 17.5V21M9 21h6"/>',
 'red': '<rect x="9" y="3" width="6" height="5" rx="1"/><rect x="3" y="16" width="6" height="5" rx="1"/><rect x="15" y="16" width="6" height="5" rx="1"/><path d="M12 8v4M6 16v-4h12v4"/>',
 'actualizar': '<path d="M20 12a8 8 0 0 1-14 5.3M4 12a8 8 0 0 1 14-5.3M18 3v4h-4M6 21v-4h4"/>',
 'calculadora': '<rect x="5" y="3" width="14" height="18" rx="2.5"/><path d="M8.5 7h7M8.5 11.5h.01M12 11.5h.01M15.5 11.5h.01M8.5 15.5h.01M12 15.5h.01M15.5 15.5h.01"/>',
 'recorte': '<path d="M6 3v13a2 2 0 0 0 2 2h13M3 6h13a2 2 0 0 1 2 2v13"/>',
 'grabar': '<circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="3.5" fill="COLOR" stroke="none"/>',
 'bolsa': '<path d="M5 8h14l-1 12H6z"/><path d="M9 8V6.5a3 3 0 0 1 6 0V8M12 11.5v5M9.5 14h5"/>',
 'lupa': '<circle cx="11" cy="11" r="6.5"/><path d="M20 20l-4.3-4.3"/>',
 'usuario': '<circle cx="12" cy="8" r="4"/><path d="M4.5 20a7.5 7.5 0 0 1 15 0"/>',
 'papelera': '<path d="M4 7h16M9.5 7V4.5h5V7M6 7l1 13h10l1-13M10 11v5.5M14 11v5.5"/>',
 'texto': '<path d="M5 5h14M12 5v14M9 19h6"/>',
 'cerrar': '<path d="M7 7l10 10M17 7L7 17"/>',
 'minimizar': '<path d="M7 12h10"/>',
 'maximizar': '<rect x="7" y="7" width="10" height="10" rx="2"/>',
 'izq': '<path d="M15 5l-7 7 7 7"/>', 'der': '<path d="M9 5l7 7-7 7"/>', 'abajo': '<path d="M6 9l6 6 6-6"/>',
 'check': '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
 'operaciones': '<path d="M5 7.5h6M8 4.5v6M13.5 7.5h6M5 15l5 5M10 15l-5 5M13.5 17.5h6"/>',
 'pincel': '<path d="M19 3.5a2.1 2.1 0 0 1 3 3L11.5 17l-4 1 1-4z"/><path d="M7 17c-2 0-3.5 1.5-3.5 3.5H7c1.5 0 2.5-1 2.5-2.5"/>',
 'foco': '<path d="M9 18h6M10 21h4M12 3a6 6 0 0 0-4 10.5c.7.7 1 1.5 1 2.5h6c0-1 .3-1.8 1-2.5A6 6 0 0 0 12 3z"/>',
 'bloques': '<rect x="3" y="4" width="8" height="6" rx="1.5"/><rect x="9" y="12" width="8" height="6" rx="1.5"/><path d="M7 10v2h2"/>',
 'ajedrez': '<path d="M8 21h8M9 17h6l1 4H8zM10 17V9h4v8M9 5h6l-1 4h-4z"/>',
 'tabla': '<rect x="4" y="4" width="16" height="16" rx="2"/><path d="M4 10h16M4 15h16M10 4v16"/>',
 'presentacion': '<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M12 16v4M8.5 20h7M8 12l3-3 2 2 3-3"/>',
 'wifi': '<path d="M5 12a10 10 0 0 1 14 0M8.5 15.5a5 5 0 0 1 7 0"/><circle cx="12" cy="19" r="1"/><path d="M2 8.5a15 15 0 0 1 20 0"/>',
 'sinwifi': '<path d="M3 3l18 18"/><path d="M5 12a10 10 0 0 1 4-2.5M19 12a10 10 0 0 0-5.5-2.8M8.5 15.5a5 5 0 0 1 7 0"/><circle cx="12" cy="19" r="1"/>',
 'pantalla': '<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M12 16v4M8 20h8"/>',
 'ayuda': '<circle cx="12" cy="12" r="9"/><path d="M9.5 9.5a2.5 2.5 0 1 1 3.5 2.3c-.7.3-1 .9-1 1.7M12 17h.01"/>',
 'usb': '<rect x="8" y="9" width="8" height="12" rx="2"/><path d="M9.5 9V4h5v5M11 6.2h.01M13 6.2h.01"/>',
 'reloj': '<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/>',
 'reiniciar': '<path d="M20 12a8 8 0 1 1-2.3-5.7M20 4v5h-5"/>',
 'salir': '<path d="M14 4h4a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2h-4M10 16l-4-4 4-4M6 12h10"/>',
 'zip': '<rect x="4" y="4" width="16" height="16" rx="2.5"/><path d="M12 4v2M12 8v2M12 12v1.5"/><rect x="10.5" y="14" width="3" height="3" rx=".8"/>',
 'pdf': '<path d="M7 15.5V9h2.2a1.6 1.6 0 0 1 0 3.2H7M12 9v6.5h1.5a2 2 0 0 0 2-2V11a2 2 0 0 0-2-2zM18 9h-2v6.5M16 12h1.6"/>',
}

def glifo(nombre, color, size=24, sw=2, x=0, y=0):
    s = size / 24
    inner = G[nombre].replace('COLOR', color)
    return (f'<g transform="translate({x},{y}) scale({s:.4f})" fill="none" stroke="{color}" '
            f'stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round">{inner}</g>')

def svg_glifo(nombre, color=TXT, size=24, sw=2):
    return f'<svg aria-hidden="true" width="{size}" height="{size}" viewBox="0 0 {size} {size}">{glifo(nombre, color, size, sw)}</svg>'

_n = [0]
def baldosa(nombre, color, size=48, glifo_color='#FFFFFF', anden=True):
    """Ícono de programa: baldosa de color + glifo + andén escalonado."""
    _n[0] += 1; cid = f'cb{_n[0]}'
    r = 13
    peld = ''
    if anden:
        peld = (f'<path clip-path="url(#{cid})" fill="#FFFFFF" fill-opacity="0.2" '
                f'd="M48 24H43V29H38V34H33V39H28V48H48Z"/>')
    g = glifo(nombre, glifo_color, 26, 2.2 if size >= 40 else 2.4, 11, 11)
    return (f'<svg aria-hidden="true" width="{size}" height="{size}" viewBox="0 0 48 48">'
            f'<defs><clipPath id="{cid}"><rect width="48" height="48" rx="{r}"/></clipPath></defs>'
            f'<rect width="48" height="48" rx="{r}" fill="{color}"/>{peld}{g}</svg>')

def suave(nombre, fondo, color, size=36):
    """Ícono de categoría: fondo pastel + glifo de color (mismo estilo que Inicio WAWA)."""
    g = glifo(nombre, color, 20, 2.2, 8, 8)
    return (f'<svg aria-hidden="true" width="{size}" height="{size}" viewBox="0 0 36 36">'
            f'<rect width="36" height="36" rx="11" fill="{fondo}"/>{g}</svg>')

def carpeta(color, oscuro, emblema=None, size=64):
    e = glifo(emblema, '#FFFFFF', 18, 2.4, 23, 27) if emblema else ''
    return (f'<svg aria-hidden="true" width="{size}" height="{size*56//64}" viewBox="0 0 64 56">'
            f'<path fill="{oscuro}" d="M4 14a6 6 0 0 1 6-6h12v3h4v3h4v3h24a6 6 0 0 1 6 6v25a6 6 0 0 1-6 6H10a6 6 0 0 1-6-6z"/>'
            f'<rect x="4" y="20" width="56" height="32" rx="6" fill="{color}"/>{e}</svg>')

def archivo(nombre, color, ext, size=48):
    g = glifo(nombre, color, 18, 2.2, 12, 17)
    return (f'<svg aria-hidden="true" width="{size}" height="{size*56//48}" viewBox="0 0 48 56">'
            f'<path fill="#FFFFFF" stroke="#E2D9CC" stroke-width="1.5" d="M10 3h20v4h4v4h4v4h4v34a4 4 0 0 1-4 4H10a4 4 0 0 1-4-4V7a4 4 0 0 1 4-4z"/>'
            f'<path fill="{color}" d="M30 3v4h4v4h4v4h4z" opacity=".9"/>'
            f'{g}<rect x="6" y="40" width="36" height="13" rx="0" fill="{color}"/>'
            f'<path fill="{color}" d="M6 40h36v9a4 4 0 0 1-4 4H10a4 4 0 0 1-4-4z"/>'
            f'<text x="24" y="50" text-anchor="middle" font-family="Arial, Arimo, sans-serif" font-size="9" font-weight="700" fill="#FFFFFF">{ext}</text></svg>')
G['trineo'] = '<path d="M3 18c4-2 6-8 9-8s5 6 9 8"/><circle cx="12" cy="6" r="2"/>'
G['lapiz'] = '<path d="M4 20l4-1 11-11-3-3L5 16z"/><path d="M14 6l3 3"/>'
G['cara'] = '<circle cx="12" cy="12" r="8"/><path d="M9 10h.01M15 10h.01M9 15c1.5 1.3 4.5 1.3 6 0"/>'
G['mas'] = '<path d="M12 5v14M5 12h14"/>'
