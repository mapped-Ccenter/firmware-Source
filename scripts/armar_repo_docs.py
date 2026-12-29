#!/usr/bin/env python3
"""Arma el repositorio de documentacion (firmware-Source).

  python3 armar_repo_docs.py <raiz_catalogo> <destino_repo>

- Lee recoleccion/manifiesto.csv para saber que paquetes estan OK.
- Copia el catalogo (xlsx, pdf, zip, csv, scripts) SIN la carpeta recoleccion.
- En el xlsx pinta en verde las filas de paquetes y firmware ya descargados.
- Extrae en documentacion/ solo la documentacion de cada fuente descargada
  (README, LICENSE, docs/, etc.). Para firmware genera una ficha.md.
"""
import csv, os, re, shutil, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
FILL = "FFC6EFCE"   # verde claro estilo Excel "Bueno"
FUENTE_VERDE = "FF006100"
DOCS_DIR_MAX_MB = 150

PATRON_ARCHIVO = re.compile(
    r"^(readme|licen[cs]e|copying|notice|changelog|authors?|contributors?|"
    r"contributing|security|code_of_conduct|about|releasenotes|releases|"
    r"install|building|upgrading|hacking|faq|todo)", re.I)
PATRON_DIR = re.compile(r"^(docs?|documentation|manuals?|guides|wiki|help)$", re.I)


def leer(n):
    with open(os.path.join(AQUI, n), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def manifiesto(raiz):
    """id -> fila, quedandose con la ultima aparicion de cada id."""
    res = {}
    with open(os.path.join(raiz, "recoleccion", "manifiesto.csv"),
              encoding="utf-8", newline="") as f:
        for fila in csv.DictReader(f):
            res[fila["id"]] = fila
    return res


def tam_mb(ruta):
    total = 0
    for d, _, files in os.walk(ruta):
        for n in files:
            try:
                total += os.lstat(os.path.join(d, n)).st_size
            except OSError:
                pass
    return total / (1 << 20)


PATRON_MIEMBRO = re.compile(
    r"(^|/)(readme|licen[cs]e|copying|notice|changelog|authors?|contributors?|"
    r"contributing|security|code_of_conduct|install|building|upgrading|hacking|"
    r"faq|todo)(\.[^/]+)?$|(^|/)(docs?|documentation|manuals?|guides|help)/",
    re.I)
TAR_EXTS = (".tar.gz", ".tar.bz2", ".tar.xz", ".tgz", ".tar")
MAX_MB_POR_TARBALL = 150


def extraer_docs_tarball(ruta, destino):
    """Extrae del tarball solo los miembros de documentacion (una pasada)."""
    import tarfile
    shutil.rmtree(destino, ignore_errors=True)
    os.makedirs(destino, exist_ok=True)
    copiados = []
    prefijo_comun = None
    total = 0
    try:
        with tarfile.open(ruta, "r:*") as t:
            for m in t:
                if not m.isfile() or not PATRON_MIEMBRO.search("/" + m.name):
                    continue
                partes = m.name.split("/")
                if prefijo_comun is None:
                    prefijo_comun = "/".join(partes[:1]) + "/"
                rel = m.name[len(prefijo_comun):] if m.name.startswith(prefijo_comun) else m.name
                if not rel or rel.endswith("/"):
                    continue
                size = m.size
                if total + size > MAX_MB_POR_TARBALL << 20:
                    continue
                d = os.path.join(destino, rel)
                os.makedirs(os.path.dirname(d), exist_ok=True)
                src = t.extractfile(m)
                with open(d, "wb") as f:
                    shutil.copyfileobj(src, f)
                total += size
                copiados.append(rel)
    except Exception as e:
        print(f"  aviso: {os.path.basename(ruta)}: {type(e).__name__}: {e}")
    return copiados


def copiar_docs(origen, destino):
    """Copia archivos y carpetas de documentacion del nivel superior."""
    shutil.rmtree(destino, ignore_errors=True)
    os.makedirs(destino, exist_ok=True)
    copiados = []
    try:
        entradas = sorted(os.listdir(origen))
    except OSError:
        return copiados
    for n in entradas:
        o = os.path.join(origen, n)
        d = os.path.join(destino, n)
        if os.path.isfile(o) and PATRON_ARCHIVO.match(n):
            shutil.copy2(o, d); copiados.append(n)
        elif os.path.isdir(o) and PATRON_DIR.match(n) and not os.path.islink(o):
            if tam_mb(o) <= DOCS_DIR_MAX_MB:
                shutil.copytree(o, d, symlinks=True)
                copiados.append(n + "/")
    return copiados


def ficha_firmware(fila_inv, fila_man, destino):
    os.makedirs(destino, exist_ok=True)
    sha = fila_man["commit_o_sha256"]
    lineas = [
        f"# {fila_inv['vendor']} — {fila_inv['models'].split(';')[0]}",
        "",
        f"- ID: {fila_inv['firmware_id']}",
        f"- Sistema: {fila_inv['name']}",
        f"- Versión: {fila_inv['version']}",
        f"- Fecha: {fila_inv['release_date']}",
        f"- Equipos: {fila_inv['models'].replace(';', ', ')}",
        f"- Enlace: {fila_inv['download_url']}",
        f"- SHA-256: `{sha}`",
        "",
        "Imagen de firmware descargada del fabricante; no contiene documentación extraíble.",
    ]
    with open(os.path.join(destino, "ficha.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lineas) + "\n")


def main():
    raiz = os.path.abspath(sys.argv[1])
    destino_repo = os.path.abspath(sys.argv[2])
    man = manifiesto(raiz)
    ok = {i for i, f in man.items() if f["estado"] == "OK"}

    os.makedirs(destino_repo, exist_ok=True)

    # ---- catalogo y datos (todo menos recoleccion) ----
    for n in os.listdir(raiz):
        o = os.path.join(raiz, n)
        if os.path.isfile(o) and (n.endswith((".xlsx", ".pdf", ".zip"))):
            shutil.copy2(o, os.path.join(destino_repo, n))
    dst_scripts = os.path.join(destino_repo, "scripts")
    os.makedirs(dst_scripts, exist_ok=True)
    for n in os.listdir(os.path.join(raiz, "scripts")):
        o = os.path.join(raiz, "scripts", n)
        if os.path.isfile(o) and n.endswith((".csv", ".py")):
            shutil.copy2(o, os.path.join(dst_scripts, n))
    shutil.copy2(os.path.join(raiz, "recoleccion", "manifiesto.csv"),
                 os.path.join(destino_repo, "manifiesto.csv"))

    # ---- xlsx con verdes ----
    import openpyxl
    from openpyxl.styles import PatternFill
    wb = openpyxl.load_workbook(os.path.join(destino_repo, "catalogo-completo.xlsx"))
    relleno = PatternFill("solid", fgColor=FILL)
    marcadas = {}
    for hoja in ("Código y paquetes", "Firmware"):
        ws = wb[hoja]
        n = 0
        for fila in ws.iter_rows(min_row=2, max_row=ws.max_row):
            if fila[0].value in ok:
                for c in fila:
                    c.fill = relleno
                n += 1
        marcadas[hoja] = n
    ws = wb["Resumen"]
    ws.cell(row=ws.max_row + 1, column=1,
            value="Verde: ya descargado correctamente (detalle y SHA-256 en manifiesto.csv).")
    wb.save(os.path.join(destino_repo, "catalogo-completo.xlsx"))

    # ---- documentacion extraida de las fuentes ----
    raiz_docs = os.path.join(destino_repo, "documentacion")
    inv_fw = {f["firmware_id"]: f for f in leer("firmware_inventory.csv")}
    resumen = []
    for i, fila in sorted(man.items()):
        if fila["estado"] != "OK":
            continue
        ruta = fila["ruta"]
        if not os.path.isabs(ruta):
            ruta = os.path.join(raiz, "recoleccion", *ruta.split(os.sep)[-2:])
        if i.startswith("FW-"):
            inv = inv_fw.get(i)
            if inv:
                carpeta = os.path.join(raiz_docs, "FIRMWARE", f"{i}_{fila['nombre']}")
                ficha_firmware(inv, fila, carpeta)
                resumen.append((i, fila["nombre"], "ficha.md"))
            continue
        if os.path.isfile(ruta):
            categoria = os.path.basename(os.path.dirname(os.path.dirname(ruta)))
            carpeta = os.path.join(raiz_docs, categoria, os.path.basename(os.path.dirname(ruta)))
            copiados = extraer_docs_tarball(ruta, carpeta)
            resumen.append((i, fila["nombre"], ", ".join(copiados[:6]) + (", ..." if len(copiados) > 6 else "") or "(sin docs)"))
        elif os.path.isdir(ruta):
            categoria = os.path.basename(os.path.dirname(ruta))
            carpeta = os.path.join(raiz_docs, categoria, os.path.basename(ruta))
            copiados = copiar_docs(ruta, carpeta)
            resumen.append((i, fila["nombre"], ", ".join(copiados) or "(sin docs)"))

    # ---- indice de la documentacion ----
    por_cat = {}
    for i, nom, docs in resumen:
        por_cat.setdefault(i.split("-", 1)[0], []).append((i, nom, docs))
    lineas = ["# Índice de documentación extraída", "",
              "Una carpeta por fuente descargada, con solo sus archivos de",
              "documentación (README, LICENSE, docs/, ...). El código completo",
              "quedó fuera a propósito: ver carpeta local `recoleccion/`.", ""]
    for pref in sorted(por_cat):
        titulo = {"PKG": "Código y paquetes", "FW": "Firmware"}.get(pref, pref)
        lineas += [f"## {titulo} ({len(por_cat[pref])})", ""]
        for i, nom, docs in sorted(por_cat[pref]):
            lineas.append(f"- **{i}** {nom.replace('_',' ')} → {docs}")
        lineas.append("")
    with open(os.path.join(raiz_docs, "INDICE.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lineas))

    # ---- resumen en consola ----
    pkg_ok = sum(1 for i in ok if i.startswith("PKG-"))
    fw_ok = sum(1 for i in ok if i.startswith("FW-"))
    errores = sorted(i for i, f in man.items() if f["estado"] != "OK")
    print(f"PKGs en verde: {marcadas['Código y paquetes']} | OK en manifiesto: {pkg_ok}")
    print(f"FWs en verde: {marcadas['Firmware']} | OK en manifiesto: {fw_ok}")
    print("Con ERROR:", ", ".join(errores))
    print(f"Carpetas de documentación: {len(resumen)}")


if __name__ == "__main__":
    main()
