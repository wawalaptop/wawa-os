#!/usr/bin/env python3
"""Kit de prueba de modelos locales para EDUCAT IA en la WAWA (Raspberry Pi 4).

Para cada modelo: arranca llama-server, hace las mismas preguntas de colegio,
mide velocidad, memoria y temperatura, y genera un informe HTML para que el
equipo califique las respuestas.

Uso: prueba_ia.py --carpeta ~/prueba-ia [--rapida] [--modelos a.gguf b.gguf ...]
Solo usa la biblioteca estándar de Python.
"""
import argparse
import datetime
import html
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import time
import urllib.error
import urllib.request

SERVIDOR = "/opt/wawa/ia/bin/llama-server"
PUERTO = 8091
NOMBRES = {
    "qwen3.5-0.8b": "Qwen 3.5 0.8B", "gemma-3-1b": "Gemma 3 1B", "minicpm5-1b": "MiniCPM5 1B",
    "qwen2.5-1.5b": "Qwen 2.5 1.5B (el actual de EDUCAT IA)",
}


def nombre_bonito(archivo):
    base = os.path.basename(archivo).lower()
    for clave, nombre in NOMBRES.items():
        if base.startswith(clave):
            return nombre
    return os.path.basename(archivo)


def memoria_disponible_mb():
    with open("/proc/meminfo") as f:
        for linea in f:
            if linea.startswith("MemAvailable:"):
                return int(linea.split()[1]) // 1024
    return 0


def rss_mb(pid):
    try:
        with open(f"/proc/{pid}/status") as f:
            for linea in f:
                if linea.startswith("VmRSS:"):
                    return int(linea.split()[1]) // 1024
    except OSError:
        pass
    return 0


def temperatura():
    try:
        return int(open("/sys/class/thermal/thermal_zone0/temp").read()) / 1000
    except (OSError, ValueError):
        return 0.0


def limitacion():
    """vcgencmd get_throttled: 0x0 = sin problemas de energía ni calor."""
    if shutil.which("vcgencmd"):
        try:
            return subprocess.run(["vcgencmd", "get_throttled"], capture_output=True, text=True,
                                  timeout=5).stdout.strip().split("=")[-1]
        except Exception:
            pass
    return "?"


def mhz_cpu():
    """Frecuencia actual de la CPU en MHz (1500/1800 normal; 600 = frenada)."""
    try:
        return int(open("/sys/devices/system/cpu/cpu0/cpufreq/scaling_cur_freq").read()) // 1000
    except (OSError, ValueError):
        return 0


def explicar_limitacion(valor):
    """Traduce vcgencmd get_throttled a palabras. Devuelve (texto, es_grave)."""
    try:
        v = int(valor, 16)
    except (TypeError, ValueError):
        return "", False
    if v == 0:
        return "Energía y temperatura OK.", False
    partes = []
    if v & 0x1:
        partes.append("BAJO VOLTAJE ahora: la fuente o el cable no dan suficiente corriente")
    elif v & 0x10000:
        partes.append("hubo bajo voltaje en algún momento")
    if v & 0x4:
        partes.append("la CPU está frenada")
    if v & 0x8:
        partes.append("está llegando al límite de temperatura")
    elif v & 0x80000:
        partes.append("llegó al límite de temperatura")
    texto = "; ".join(partes) + "."
    return texto[0].upper() + texto[1:], bool(v & 0xD)


def pedir(url, datos=None, espera=600):
    req = urllib.request.Request(url, data=json.dumps(datos).encode() if datos is not None else None,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=espera) as r:
        return json.loads(r.read().decode())


def arrancar(modelo, hilos, contexto, log):
    base = [SERVIDOR, "-m", modelo, "--host", "127.0.0.1", "--port", str(PUERTO),
            "-c", str(contexto), "-t", str(hilos)]
    for extra in (["--jinja"], []):  # --jinja usa la plantilla de chat del modelo; si no existe, sin ella
        proc = subprocess.Popen(base + extra, stdout=log, stderr=subprocess.STDOUT)
        inicio = time.time()
        while time.time() - inicio < 240:
            if proc.poll() is not None:
                break
            try:
                if pedir(f"http://127.0.0.1:{PUERTO}/health", espera=5).get("status") == "ok":
                    return proc, time.time() - inicio
            except Exception:
                pass
            time.sleep(1)
        if proc.poll() is None:
            proc.kill()
            proc.wait()
    return None, 0


def limpiar(texto):
    texto = re.sub(r"<think>.*?</think>", "", texto or "", flags=re.S)
    return texto.replace("<think>", "").strip()


def probar(modelo, preguntas, sistema, args, log):
    res = {"archivo": os.path.basename(modelo), "nombre": nombre_bonito(modelo),
           "tamano_mb": os.path.getsize(modelo) // (1024 * 1024), "respuestas": [], "error": ""}
    libre_antes = memoria_disponible_mb()
    proc, carga = arrancar(modelo, args.hilos, args.contexto, log)
    if not proc:
        res["error"] = ("No arrancó: probablemente el llama.cpp de esta imagen no reconoce este modelo. "
                        "Revisa servidor.log.")
        return res
    res["carga_s"] = round(carga, 1)
    temps, velocidades, rss_max, relojes = [], [], rss_mb(proc.pid), []
    try:
        for i, p in enumerate(preguntas, 1):
            print(f"   {i:2d}/{len(preguntas)} {p['area']}: {p['pregunta'][:60]}…", flush=True)
            datos = {"messages": [{"role": "system", "content": sistema},
                                  {"role": "user", "content": p["pregunta"]}],
                     "max_tokens": args.max_tokens, "temperature": 0.3, "stream": False,
                     "chat_template_kwargs": {"enable_thinking": False}}
            t0 = time.time()
            try:
                r = pedir(f"http://127.0.0.1:{PUERTO}/v1/chat/completions", datos)
                texto = limpiar(r["choices"][0]["message"].get("content", ""))
                tm = r.get("timings", {})
                vel = tm.get("predicted_per_second") or 0
                toks = tm.get("predicted_n") or r.get("usage", {}).get("completion_tokens", 0)
                primero = (tm.get("prompt_ms") or 0) / 1000
            except Exception as e:
                texto, vel, toks, primero = f"[error: {e}]", 0, 0, 0
            seg = time.time() - t0
            if vel:
                velocidades.append(vel)
            temps.append(temperatura())
            relojes.append(mhz_cpu())
            rss_max = max(rss_max, rss_mb(proc.pid))
            res["respuestas"].append({"texto": texto, "seg": round(seg, 1), "tokens": toks,
                                      "vel": round(vel, 1), "primer_token_s": round(primero, 1)})
    finally:
        proc.send_signal(signal.SIGTERM)
        try:
            proc.wait(timeout=20)
        except subprocess.TimeoutExpired:
            proc.kill()
    res.update({
        "vel_media": round(sum(velocidades) / len(velocidades), 1) if velocidades else 0,
        "seg_medio": round(sum(r["seg"] for r in res["respuestas"]) / max(1, len(res["respuestas"])), 1),
        "ram_modelo_mb": rss_max, "ram_libre_antes_mb": libre_antes,
        "temp_max": round(max(temps), 1) if temps else 0, "limitacion": limitacion(),
        "mhz_min": min(relojes) if relojes else 0, "mhz_max": max(relojes) if relojes else 0,
    })
    return res


ESTILO = """
body{margin:0;font-family:'URW Gothic','Century Gothic',Questrial,sans-serif;color:#2E2A27;background:#FBF8F3}
header{background:#E7287B;color:#fff;padding:22px 32px}header h1{margin:0;font-family:Arial,sans-serif;font-size:26px}
header p{margin:6px 0 0;opacity:.9}main{padding:24px 32px}
.tarjetas{display:flex;flex-wrap:wrap;gap:14px;margin-bottom:26px}
.tarjeta{background:#fff;border:1px solid #EFE7DA;border-radius:16px;padding:16px 18px;min-width:230px;flex:1}
.tarjeta h3{margin:0 0 8px;font-family:Arial,sans-serif;font-size:17px}.dato{font-size:13px;color:#5C524B;margin:3px 0}
.dato b{color:#2E2A27}.total{font-size:22px;font-family:Arial,sans-serif;font-weight:700;color:#CE1073;margin-top:8px}
table{border-collapse:collapse;width:100%;background:#fff;border-radius:14px;overflow:hidden}
th,td{border-bottom:1px solid #EFE7DA;padding:10px;vertical-align:top;text-align:left;font-size:13px}
th{background:#FDE3EE;color:#CE1073;font-family:Arial,sans-serif;position:sticky;top:0}
.area{font-size:11px;letter-spacing:.06em;text-transform:uppercase;color:#4F7A2C;font-weight:700}
.esperada{color:#4F7A2C}.resp{white-space:pre-wrap}.meta{color:#A39A90;font-size:11px;margin-top:6px}
select{margin-top:6px;border-radius:8px;border:1.5px solid #EFE7DA;padding:3px 6px}
.error{color:#C0392B}.ayuda{background:#FFF2CC;border-radius:12px;padding:12px 16px;margin-bottom:20px;font-size:14px}
"""


def informe(resultados, preguntas, info, destino):
    e = html.escape
    tarjetas = ""
    for j, r in enumerate(resultados):
        if r["error"]:
            tarjetas += f'<div class="tarjeta"><h3>{e(r["nombre"])}</h3><div class="dato error">{e(r["error"])}</div></div>'
            continue
        tarjetas += (f'<div class="tarjeta"><h3>{e(r["nombre"])}</h3>'
                     f'<div class="dato">Velocidad: <b>{r["vel_media"]} tokens/s</b></div>'
                     f'<div class="dato">Tiempo medio por respuesta: <b>{r["seg_medio"]} s</b></div>'
                     f'<div class="dato">Memoria del modelo: <b>{r["ram_modelo_mb"]} MB</b> (libre antes: {r["ram_libre_antes_mb"]} MB)</div>'
                     f'<div class="dato">Archivo: {r["tamano_mb"]} MB · carga en {r.get("carga_s", 0)} s</div>'
                     f'<div class="dato">Temperatura máx.: <b>{r["temp_max"]} °C</b> · CPU: {(str(r.get("mhz_min")) + "–" + str(r.get("mhz_max")) + " MHz") if r.get("mhz_max") else "?"}</div>'
                     f'<div class="dato{" error" if explicar_limitacion(r["limitacion"])[1] else ""}">{e(explicar_limitacion(r["limitacion"])[0] or "Limitación: " + r["limitacion"])}</div>'
                     f'<div class="total">Puntaje: <span id="total{j}">0</span> / {2 * len(preguntas)}</div></div>')
    cab = "".join(f"<th>{e(r['nombre'])}</th>" for r in resultados)
    filas = ""
    for i, p in enumerate(preguntas):
        celdas = ""
        for j, r in enumerate(resultados):
            if r["error"] or i >= len(r["respuestas"]):
                celdas += "<td>—</td>"
                continue
            a = r["respuestas"][i]
            celdas += (f'<td><div class="resp">{e(a["texto"])}</div>'
                       f'<div class="meta">{a["seg"]} s · {a["tokens"]} tokens · {a["vel"]} t/s</div>'
                       f'<select data-m="{j}" onchange="sumar()"><option value="0">Calificar…</option>'
                       f'<option value="2">✔ Bien (2)</option><option value="1">~ A medias (1)</option>'
                       f'<option value="0">✘ Mal (0)</option></select></td>')
        filas += (f'<tr><td><div class="area">{e(p["area"])}</div>{e(p["pregunta"])}'
                  f'<div class="esperada"><br>Esperada: {e(p["esperada"])}</div></td>{celdas}</tr>')
    js = ("function sumar(){var t={};document.querySelectorAll('select').forEach(function(s){"
          "t[s.dataset.m]=(t[s.dataset.m]||0)+parseInt(s.value)});"
          "for(var k in t){var el=document.getElementById('total'+k);if(el)el.textContent=t[k];}}")
    alerta = ""
    if any(explicar_limitacion(r.get("limitacion"))[1] for r in resultados if not r["error"]):
        alerta = ('<div class="ayuda" style="background:#FDE3EE;color:#CE1073"><b>Ojo: la Pi tuvo bajo voltaje y/o la CPU '
                  'frenada durante la prueba.</b> Las velocidades de este informe son más bajas que las reales. Usa la '
                  'fuente oficial de 5,1 V y 3 A (o una equivalente) con un cable USB-C corto y grueso, y repite la prueba.</div>')
    doc = (f'<!doctype html><html lang="es"><head><meta charset="utf-8"><title>Prueba de modelos locales · EDUCAT IA</title>'
           f'<style>{ESTILO}</style></head><body><header><h1>Prueba de modelos locales para EDUCAT IA</h1>'
           f'<p>{e(info)}</p></header><main>{alerta}'
           '<div class="ayuda">Califica cada respuesta con el menú (Bien = 2, A medias = 1, Mal = 0). El puntaje de cada '
           'modelo se suma solo arriba. Para decidir, mira juntos: puntaje, velocidad (más de 5 t/s se siente fluido) '
           'y memoria (en la de 4 GB conviene que el modelo use menos de 1 200 MB).</div>'
           f'<div class="tarjetas">{tarjetas}</div><table><tr><th style="width:24%">Pregunta</th>{cab}</tr>{filas}</table>'
           f'</main><script>{js}</script></body></html>')
    with open(destino, "w", encoding="utf-8") as f:
        f.write(doc)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--carpeta", required=True)
    ap.add_argument("--modelos", nargs="*")
    ap.add_argument("--rapida", action="store_true", help="solo 5 preguntas (una o dos por área)")
    ap.add_argument("--hilos", type=int, default=4)
    ap.add_argument("--contexto", type=int, default=2048)
    ap.add_argument("--max-tokens", type=int, default=320)
    ap.add_argument("--salida", default=os.path.expanduser("~/Mis trabajos/prueba-ia"))
    args = ap.parse_args()

    if not os.access(SERVIDOR, os.X_OK):
        sys.exit(f"No encuentro {SERVIDOR}. ¿Es una WAWA con WAWA OS?")
    datos = json.load(open(os.path.join(args.carpeta, "preguntas.json"), encoding="utf-8"))
    preguntas = datos["preguntas"]
    if args.rapida:
        preguntas = [preguntas[k] for k in (0, 4, 7, 11, 15)]
    modelos = args.modelos or []
    os.makedirs(args.salida, exist_ok=True)
    log = open(os.path.join(args.salida, "servidor.log"), "w")

    commit = ""
    try:
        commit = open("/opt/wawa/ia/LLAMA_CPP_COMMIT").read().strip()[:10]
    except OSError:
        pass
    ram_total = 0
    with open("/proc/meminfo") as f:
        ram_total = int(f.readline().split()[1]) // 1024
    info = (f"{datetime.datetime.now():%d/%m/%Y %H:%M} · RAM {ram_total} MB · {len(preguntas)} preguntas · "
            f"{args.hilos} hilos · llama.cpp {commit or '?'}")
    biblioteca = subprocess.run(["systemctl", "is-active", "wawa-biblioteca"], capture_output=True, text=True).stdout.strip()
    if biblioteca == "active":
        info += " · Biblioteca (Kiwix) encendida durante la prueba"

    resultados = []
    for k, m in enumerate(modelos, 1):
        print(f"\n[{k}/{len(modelos)}] {nombre_bonito(m)}", flush=True)
        r = probar(m, preguntas, datos["sistema"], args, log)
        if r["error"]:
            print("   ✘", r["error"])
        else:
            print(f"   ✔ {r['vel_media']} t/s · {r['seg_medio']} s por respuesta · {r['ram_modelo_mb']} MB · {r['temp_max']} °C")
        resultados.append(r)
        json.dump({"info": info, "resultados": resultados}, open(os.path.join(args.salida, "resultados.json"), "w"),
                  ensure_ascii=False, indent=1)
        informe(resultados, preguntas, info, os.path.join(args.salida, "informe.html"))
    print(f"\nInforme: {os.path.join(args.salida, 'informe.html')}")


if __name__ == "__main__":
    main()
