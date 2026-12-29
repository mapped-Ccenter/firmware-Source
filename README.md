# firmware-Source

Documentación del catálogo de seguridad (proveedores, código fuente y firmware)
y de las fuentes que ya fueron descargadas. **El código fuente completo no está
en este repositorio** (pesa ~50 GB); aquí va solo la documentación de cada fuente.

Consultado el 19 de diciembre de 2026.

## Qué hay en verde

En `catalogo-completo.xlsx` (hojas **Código y paquetes** y **Firmware**) quedó
pintada en **verde** cada fila cuyo paquete o firmware ya está descargado
correctamente. El detalle (commit o SHA-256 y ruta local) está en
`manifiesto.csv`.

| Hoja | Filas | En verde (descargadas) |
|---|---|---|
| Código y paquetes | 187 | **171** |
| Firmware | 67 | **17** (las de enlace directo) |

Pendientes con error: FW-003, FW-021, FW-022, PKG-041, PKG-119, PKG-127,
PKG-164, PKG-165, PKG-166, PKG-167. Los demás firmwares del catálogo no tienen
enlace directo y se descargan desde el portal del fabricante.

## Estructura

- `catalogo-completo.xlsx` — catálogo completo con lo descargado marcado en verde.
- `Catálogo de seguridad proveedores, código fuente y firmware.pdf` — versión PDF del catálogo.
- `catalogo-completo.zip` — los CSV del catálogo empaquetados.
- `manifiesto.csv` — resultado de la recolección: id, versión, URL, estado (OK/ERROR), commit o SHA-256 y ruta local.
- `scripts/` — CSV del catálogo y los scripts de recolección (`recolectar.py`, `paralelo.py`, `armar_repo_docs.py`).
- `documentacion/` — una carpeta por fuente descargada con **solo su documentación**
  (README, LICENSE, CHANGELOG, `docs/`, etc.), organizada por categoría:
  `EDR_XDR`, `IDS_IPS_NDR`, `ROUTER_SWITCH_FIREWALL`, `WAF`, `FIRMWARE`.
  - El índice completo está en `documentacion/INDICE.md`.
  - Para los firmwares (imágenes `.bin`, sin documentación extraíble) se generó
    una `ficha.md` con versión, equipos, enlace y SHA-256.
  - Los tarballs GPL de TP-Link se procesaron extrayendo solo sus archivos de
    documentación; 3 de ellos (PKG-168, PKG-173, PKG-174) están truncados y su
    documentación quedó parcial.

## Cómo reproducir la recolección

```bash
python3 scripts/recolectar.py                      # lista lo que descargaría
python3 scripts/recolectar.py --ejecutar           # descarga todo lo público
python3 scripts/recolectar.py --ejecutar --firmware  # solo firmware con enlace directo
```

Guarda en `./recoleccion` y escribe `manifiesto.csv`. Respeta la licencia de
cada paquete antes de redistribuirlo.
