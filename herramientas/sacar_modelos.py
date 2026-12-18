"""Saca modelos (precio, fotos, specs) de ferbelpowersports.com y los guarda en datos-modelos.json.
Uso:  python herramientas/sacar_modelos.py   (desde la carpeta ferbel-flotillas)
Luego: python herramientas/inyectar_datos.py  para meterlos al index.html
"""
import json, re, html, urllib.request, pathlib

BASE = "https://ferbelpowersports.com/moto/"
# slug -> (giros, lugar en ranking de flotillas)
MODELOS = {
    # Orden = ranking de ventas en flotilla (SAP, clientes con 4+ motos desde 2022). "top" = lugar en el ranking.
    "v-strom-250-sx": (["seguridad", "gobierno", "rescate"], 1),
    "fz25-abs-connected": (["seguridad", "gobierno", "reparto"], 3),
    "ray-zr": (["reparto", "gobierno"], 5),
    "tracer-9-gt": (["seguridad", "gobierno"], 6),
    "xtz-125-e": (["gobierno", "agro", "seguridad"], 7),
    "yzf-r3": (["seguridad", "gobierno"], 0),
    "mt-03": (["seguridad", "gobierno"], 0),
    "mt-07": (["seguridad", "gobierno"], 0),
    "mt-09": (["seguridad", "gobierno"], 0),
    "tenere-700": (["seguridad", "rescate", "gobierno"], 0),
    "gixxer-sf-250": (["seguridad"], 0),
    "390-adventure-x": (["seguridad", "rescate"], 0),
    "xtz-150": (["seguridad", "gobierno", "agro", "rescate"], 0),
    "450mt": (["seguridad", "gobierno", "rescate"], 0),
    "c4-touring": (["agro", "rescate", "seguridad"], 0),
    "kodiak-450": (["agro", "seguridad", "gobierno"], 0),
    "dr160": (["gobierno", "agro"], 0),
    "burgman-street-125": (["reparto"], 0),
    "ax4": (["reparto", "gobierno", "agro"], 0),
    "ntorq-125-re": (["reparto"], 0),
    "hlx-150-f-5-gear": (["reparto"], 0),
    # Agregados 17-dic-2026 (pedido de Diego, por categoría de motor)
    "fz-s-fi-2-0": (["reparto", "seguridad", "gobierno"], 0),
    "fz-3-0-fi": (["reparto", "seguridad", "gobierno"], 0),
    "fz-s4-0-fi-abs": (["reparto", "seguridad", "gobierno"], 0),
    "230-dual": (["gobierno", "agro", "seguridad"], 0),
    "250-dual-fi-abs": (["gobierno", "agro", "seguridad"], 0),
    "gixxer-250-abs": (["seguridad", "gobierno"], 0),
    "450-nk-g2": (["seguridad", "gobierno"], 0),
    "kawasaki-versys-x-300-abs": (["seguridad", "gobierno", "rescate"], 0),
    "kawasaki-kle500-abs": (["seguridad", "gobierno", "rescate"], 0),
    "kawasaki-klr650": (["seguridad", "rescate", "gobierno"], 0),
    "kawasaki-versys-650-abs": (["seguridad", "gobierno"], 0),
    "790-duke": (["seguridad"], 0),
    "790-adventure": (["seguridad", "rescate"], 0),
    "890-adventure-r": (["seguridad", "rescate"], 0),
    "kawasaki-versys-1100-se-abs": (["seguridad", "gobierno"], 0),
    "v-strom-1050-de": (["seguridad", "gobierno", "rescate"], 0),
    "700mt": (["seguridad", "rescate", "gobierno"], 0),
    "675nk": (["seguridad", "gobierno"], 0),
    "kawasaki-brute-force-450-4x4": (["agro", "seguridad", "gobierno", "rescate"], 0),
    "v-strom-800-de": (["seguridad", "gobierno", "rescate"], 0),
    "gsx-8s": (["seguridad", "gobierno"], 0),
}
# Motos que entregamos como motopatrulla pero no van en el catálogo: solo se usan
# para el PDF de cada proyecto (ficha de la moto + MPS + sirena + torreta).
OCULTOS = {
    "800mt-x": (["rescate", "seguridad"], 0),
}
MODELOS.update(OCULTOS)
# Todo lo demás que vende ferbelpowersports.com (todas las marcas). Solo sale en el filtro "Todos".
# Se marcan con "extra": True; los de arriba son la selección de flotillas.
import concurrent.futures
TODOS_SITIO = True

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (demo flotillas)"})
    return urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")

def texto(fragmento):
    t = re.sub(r"<(script|style)[\s\S]*?</\1>", " ", fragmento)
    t = re.sub(r"<[^>]+>", "\n", t)
    t = html.unescape(t)
    return [l.strip() for l in t.split("\n") if l.strip()]

EXTRAS = []
if TODOS_SITIO:
    sm = get("https://ferbelpowersports.com/moto-sitemap.xml")
    for u in re.findall(r"<loc>([^<]+)</loc>", sm):
        sl = u.rstrip("/").split("/")[-1]
        if "/moto/" in u and sl not in MODELOS and sl not in EXTRAS:
            EXTRAS.append(sl)
    for sl in EXTRAS:
        MODELOS[sl] = ([], 0)

def bajar_pagina(slug):
    try:
        return slug, get(BASE + slug + "/")
    except Exception as e:
        return slug, e

with concurrent.futures.ThreadPoolExecutor(8) as ex:
    PAGINAS = dict(ex.map(bajar_pagina, MODELOS))

salida = []
for slug, (giros, top) in MODELOS.items():
    url = BASE + slug + "/"
    h = PAGINAS[slug]
    if isinstance(h, Exception):
        print("ERROR", slug, h); continue
    prod = None
    for m in re.finditer(r'<script[^>]*application/ld\+json[^>]*>([\s\S]*?)</script>', h):
        try:
            j = json.loads(m.group(1))
        except Exception:
            continue
        for x in (j.get("@graph") or [j]):
            if "Product" in (x.get("@type") if isinstance(x.get("@type"), list) else [x.get("@type")]):
                prod = x
    if not prod:
        print("sin datos", slug); continue
    lineas = texto(h)
    specs = {}
    try:
        i = next(k for k in range(len(lineas) - 2) if lineas[k] == "Especificaciones técnicas" and lineas[k+1] == "Chasis" and lineas[k+2] == "Dimensiones")
        j = lineas.index("Especificaciones técnicas", i + 1)
        par = lineas[i+3:j]
        for k in range(0, len(par) - 1, 2):
            specs[par[k]] = par[k+1]
    except (StopIteration, ValueError):
        pass
    of = prod.get("offers", {}) or {}
    salida.append({
        "id": slug,
        "marca": prod.get("brand", {}).get("name", ""),
        "n": re.sub(r"\s+20\d\d$", "", prod.get("name", "")),
        "anio": (re.search(r"(20\d\d)$", prod.get("name", "")) or [None, ""])[1],
        "cat": prod.get("category", ""),
        "seg": giros,
        "top": top,
        "precio": of.get("price"),
        "antes": (of.get("priceSpecification") or {}).get("price"),
        "fotos": (prod.get("image") if isinstance(prod.get("image"), list) else [prod.get("image")])[:4],
        "desc": (prod.get("description") or "").replace("\r", "").strip(),
        "colores": prod.get("color", ""),
        "url": url,
        "specs": specs,
        **({"oculto": True} if slug in OCULTOS else {}),
        **({"extra": True} if slug in EXTRAS else {}),
    })
    if slug in EXTRAS:
        salida[-1]["fotos"] = salida[-1]["fotos"][:1]  # una sola foto para no cargar de más
    print("ok", slug, len(specs), "specs")

pathlib.Path("datos-modelos.json").write_text(json.dumps(salida, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(salida), "modelos guardados")
