#!/usr/bin/env python3
"""Pone "wawa-inicio" como primer acceso directo de la barra (wf-panel-pi).

Uso: barra_inicio.py archivo.ini [archivo.ini ...]
Cambia solo los archivos que existen y ya tienen la clave launchers=; no inventa la lista
de accesos de Raspberry Pi si no la encuentra.
"""
import os
import re
import sys

ID = "wawa-inicio"
cambiados = 0
for ruta in sys.argv[1:]:
    if not os.path.exists(ruta):
        print("barra: no existe (se omite):", ruta)
        continue
    x = open(ruta, encoding="utf-8").read()
    m = re.search(r"^launchers=(.*)$", x, re.M)
    if not m:
        print("barra: sin launchers= (se omite):", ruta)
        continue
    lista = [ID] + [n for n in m.group(1).split() if n != ID]
    x = x[:m.start(1)] + " ".join(lista) + x[m.end(1):]
    open(ruta, "w", encoding="utf-8").write(x)
    print("barra:", ruta, "->", " ".join(lista))
    cambiados += 1
if not cambiados:
    print("barra: AVISO, no se encontró la lista de accesos; Inicio WAWA queda en el menú")
