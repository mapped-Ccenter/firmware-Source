#!/usr/bin/env python3
"""Driver paralelo para recolectar.py: fuentes + firmware con hilos.

  python3 -I paralelo.py [hilos]

Reutiliza clonar()/bajar() de recolectar.py, salta los ids ya OK del
manifiesto y reanuda lo demas. Escribe las mismas columnas del manifiesto.
"""
import csv, os, sys, threading
from concurrent.futures import ThreadPoolExecutor, as_completed

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import recolectar as R

DEST = os.path.abspath(os.path.join(AQUI, "..", "recoleccion"))
MAN = os.path.join(DEST, "manifiesto.csv")
HILOS = int(sys.argv[1]) if len(sys.argv) > 1 else 5
lock = threading.Lock()
hechos = set()
if os.path.exists(MAN):
    with open(MAN, encoding="utf-8", newline="") as f:
        for fila in csv.DictReader(f):
            if fila["estado"] == "OK":
                hechos.add(fila["id"])

items = []
for p in R.leer("source_packages.csv"):
    if p["download_method"] in ("GIT", "HTTP") and p["access_status"] == "PUBLIC_DOWNLOAD":
        items.append((p["package_id"], p["category"], p["owner"] + "_" + p["name"], p))
for f in R.leer("firmware_inventory.csv"):
    if f["direct_link"] == "YES":
        f = dict(f, download_method="HTTP")
        items.append((f["firmware_id"], "FIRMWARE", f["vendor"] + "_" + f["models"].split(";")[0], f))

pend = [i for i in items if i[0] not in hechos]
print(f"{len(items)} descargables, {len(hechos)} ya OK, {len(pend)} por bajar, {HILOS} hilos", flush=True)

def trabajo(pid, cat, nom, p):
    d = os.path.join(DEST, R.limpio(cat), pid + "_" + R.limpio(nom))
    git = p["download_method"] == "GIT"
    url = p["repository_url"] if git else p["download_url"]
    try:
        if git:
            os.makedirs(os.path.dirname(d), exist_ok=True)
            huella = R.clonar(p, d)
            ruta = d
        else:
            os.makedirs(d, exist_ok=True)
            ruta = os.path.join(d, R.limpio(os.path.basename(R.urlsplit(url).path)))
            huella = R.bajar(url, ruta)
        fila = ["OK", huella, ruta]
    except Exception as e:
        fallo = str(e)[:200]
        with lock:
            print(f"FALLO {pid} {nom}: {fallo}", flush=True)
        fila = ["ERROR", fallo, ""]
    with lock:
        nuevo = not os.path.exists(MAN)
        with open(MAN, "a", encoding="utf-8", newline="") as mf:
            w = csv.writer(mf)
            if nuevo:
                w.writerow(["id", "nombre", "version", "url", "estado", "commit_o_sha256", "ruta"])
            w.writerow([pid, nom, p["version"], url] + fila)
        print(f"{'OK' if fila[0]=='OK' else 'ERROR'} | {pid} | {nom} | {fila[1][:12]}", flush=True)
        return fila[0]

ok = err = 0
with ThreadPoolExecutor(HILOS) as ex:
    fs = [ex.submit(trabajo, *i) for i in pend]
    for f in as_completed(fs):
        if f.result() == "OK":
            ok += 1
        else:
            err += 1

print(f"\nListo: {ok + len(hechos)} OK, {err} errores. Detalle en {MAN}", flush=True)
sys.exit(1 if err else 0)
