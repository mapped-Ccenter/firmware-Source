#!/usr/bin/env python3
"""Descarga los paquetes publicos del catalogo. Requiere Python 3.8+ y git.

  python3 recolectar.py                          lista lo que descargaria (no baja nada)
  python3 recolectar.py --ejecutar --categoria EDR/XDR
  python3 recolectar.py --ejecutar --tipo FULL_SOURCE
  python3 recolectar.py --ejecutar --id PKG-001 FW-001
  python3 recolectar.py --ejecutar --firmware    solo firmware con enlace directo

Guarda en ./recoleccion y escribe manifiesto.csv con commit o SHA-256.
El SHA-256 se calcula al bajar: sirve para detectar cambios, no prueba autenticidad.
Respeta la licencia de cada paquete antes de redistribuirlo.
"""
import argparse, csv, hashlib, os, re, subprocess, sys, urllib.request
from urllib.parse import quote, unquote, urlsplit, urlunsplit

AQUI = os.path.dirname(os.path.abspath(__file__))

def leer(n):
    with open(os.path.join(AQUI, n), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))

def limpio(s):
    return re.sub(r"[^\w.+-]+", "_", s)[:120]

def clonar(p, destino):
    base = ["git", "-c", "advice.detachedHead=false"]
    if not os.path.isdir(os.path.join(destino, ".git")):
        cmd = base + ["clone", "--depth", "1"]
        if p["version"] != "HEAD":
            cmd += ["--branch", p["version"]]
        subprocess.run(cmd + [p["repository_url"], destino], check=True)
    return subprocess.check_output(["git", "-C", destino, "rev-parse", "HEAD"], text=True).strip()

def bajar(url, destino):
    s = urlsplit(url)
    url = urlunsplit(s._replace(path=quote(unquote(s.path), safe="/+()")))
    if not os.path.exists(destino):
        req = urllib.request.Request(url, headers={"User-Agent": "recolectar/1.0"})
        with urllib.request.urlopen(req, timeout=60) as r, open(destino + ".part", "wb") as f:
            if "text/html" in r.headers.get("Content-Type", ""):
                raise RuntimeError("devolvio una pagina web, no un archivo")
            while True:
                b = r.read(1 << 20)
                if not b:
                    break
                f.write(b)
        os.replace(destino + ".part", destino)
    h = hashlib.sha256()
    with open(destino, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--ejecutar", action="store_true")
    a.add_argument("--categoria"); a.add_argument("--tipo")
    a.add_argument("--id", nargs="+"); a.add_argument("--firmware", action="store_true")
    a.add_argument("--destino", default="recoleccion")
    o = a.parse_args()
    items = []
    if not o.firmware:
        for p in leer("source_packages.csv"):
            if p["download_method"] in ("GIT", "HTTP") and p["access_status"] == "PUBLIC_DOWNLOAD":
                items.append((p["package_id"], p["category"], p["resource_type"], p["owner"] + "_" + p["name"], p))
    if o.firmware or o.id:
        for f in leer("firmware_inventory.csv"):
            if f["direct_link"] == "YES":
                f["download_method"] = "HTTP"
                items.append((f["firmware_id"], "FIRMWARE", "FIRMWARE", f["vendor"] + "_" + f["models"].split(";")[0], f))
    items = [i for i in items if (not o.categoria or i[1] == o.categoria)
             and (not o.tipo or i[2] == o.tipo) and (not o.id or i[0] in o.id)]
    if not o.ejecutar:
        for i in items:
            print(i[0], i[1], i[2], i[3], i[4]["version"], sep=" | ")
        print(f"\n{len(items)} elementos. Agrega --ejecutar para descargarlos.")
        return 0
    os.makedirs(o.destino, exist_ok=True)
    man = os.path.join(o.destino, "manifiesto.csv"); nuevo = not os.path.exists(man); fallos = 0
    with open(man, "a", encoding="utf-8", newline="") as mf:
        w = csv.writer(mf)
        if nuevo:
            w.writerow(["id", "nombre", "version", "url", "estado", "commit_o_sha256", "ruta"])
        for pid, cat, _, nom, p in items:
            d = os.path.join(o.destino, limpio(cat), pid + "_" + limpio(nom))
            git = p["download_method"] == "GIT"; url = p["repository_url"] if git else p["download_url"]
            try:
                os.makedirs(os.path.dirname(d) if git else d, exist_ok=True)
                ruta = d if git else os.path.join(d, limpio(os.path.basename(urlsplit(url).path)))
                huella = clonar(p, d) if git else bajar(url, ruta)
                fila = ["OK", huella, ruta]
            except Exception as e:
                fallos += 1; fila = ["ERROR", str(e)[:200], ""]
            w.writerow([pid, nom, p["version"], url] + fila); mf.flush()
            print(pid, nom, *fila[:2], sep=" | ")
    print(f"\n{len(items) - fallos} de {len(items)} descargados. Detalle en {man}")
    return 1 if fallos else 0

if __name__ == "__main__":
    sys.exit(main())
