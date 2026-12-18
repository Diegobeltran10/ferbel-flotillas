"""Baja a img/ las fotos de los modelos, el hero y los logos de marcas, para que la página funcione sin depender de otros sitios.
Reescribe datos-modelos.json y extras.json con las rutas locales (guarda la original en "fotos_origen")."""
import json, pathlib, urllib.request, re

def bajar(url, destino):
    destino = pathlib.Path(destino)
    if destino.exists() and destino.stat().st_size > 0:
        return True
    destino.parent.mkdir(parents=True, exist_ok=True)
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        destino.write_bytes(urllib.request.urlopen(req, timeout=40).read())
        return True
    except Exception as e:
        print("  no se pudo", url, e)
        return False

for archivo in ["datos-modelos.json", "herramientas/extras.json"]:
    p = pathlib.Path(archivo)
    datos = json.loads(p.read_text(encoding="utf-8"))
    def una(m):
        origen = m.get("fotos_origen") or m.get("fotos") or []
        m["fotos_origen"] = origen
        locales = []
        for k, url in enumerate(origen, 1):
            if not url.startswith("http"):  # foto que ya está en la carpeta (ej. fotos/proyectos/...)
                locales.append(url); continue
            ext = (re.search(r"\.(jpg|jpeg|png|webp|avif)", url.lower()) or [None, "jpg"])[1]
            d = f"img/modelos/{m['id']}-{k}.{ext}"
            locales.append(d if bajar(url, d) else url)  # si el sitio no deja bajarla, se queda la liga original
        m["fotos"] = locales
    import concurrent.futures
    with concurrent.futures.ThreadPoolExecutor(8) as ex:
        list(ex.map(una, datos))
    p.write_text(json.dumps(datos, ensure_ascii=False, indent=1), encoding="utf-8")

U = "https://ferbelpowersports.com/wp-content/uploads/"
bajar(U + "2026/12/portada-showroom-motos-cdmx.webp", "img/hero-showroom.webp")
for nombre, url in {
    "suzuki": "2026/05/Logos-marcas.png", "ktm": "2026/05/Logos-marcas-7.png", "yamaha": "2026/05/Logos-marcas-2.png",
    "husqvarna": "2026/05/Logos-marcas-1.png", "canam": "2026/05/Logos-marcas-9.png", "tvs": "2026/05/Logos-marcas-4.png",
    "ducati": "2026/05/Logos-marcas-3.png", "cfmoto": "2026/05/Logos-marcas-6.png", "cflite": "2026/05/Logos-marcas-8.png",
    "qjmotor": "2026/12/ferbel-powersports-logo-benda-qjmotor.png", "kawasaki": "2026/12/logo-menu-kawasaki.png",
    "bajaj": "2026/12/logo-menu-bajaj.png"}.items():
    bajar(U + url, f"img/marcas/{nombre}.png")
for slug, url in {
    "nota-requisitos": U + "2026/11/requisitos-comprar-moto-cdmx-agencia.webp",
    "nota-financiamiento": U + "2026/11/promociones-financiamiento-moto-nueva-ferbel.webp",
    "nota-mantenimiento": U + "2026/05/post-2-hero-scaled.png",
    "nota-primera": U + "2026/05/post-3-hero-1-scaled.png",
    "nota-montana": U + "2026/05/post-1-hero-scaled.png"}.items():
    ext = url.rsplit(".", 1)[1]
    bajar(url, f"img/notas/{slug}.{ext}")
print("listo")
