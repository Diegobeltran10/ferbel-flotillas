"""Mete datos-modelos.json + herramientas/extras.json dentro de index.html
(entre /*MODELOS-INICIO*/ y /*MODELOS-FIN*/). Ordena por ranking de flotillas."""
import json, pathlib, re
datos = json.loads(pathlib.Path("datos-modelos.json").read_text(encoding="utf-8"))
datos += json.loads(pathlib.Path("herramientas/extras.json").read_text(encoding="utf-8"))
for m in datos:  # quita la marca repetida al inicio del nombre ("CFMOTO CFMOTO 450MT")
    m["n"] = __import__("html").unescape(m["n"])
    while m["n"].upper().startswith(m["marca"].upper() + " "):
        m["n"] = m["n"][len(m["marca"]) + 1:]
datos.sort(key=lambda m: (m.get("top") or 99))
p = pathlib.Path("index.html")
h = p.read_text(encoding="utf-8")
visibles = [m for m in datos if not m.get("oculto")]
ocultos = [m for m in datos if m.get("oculto")]  # solo para PDFs de motopatrulla
nuevo = ("/*MODELOS-INICIO*/const MODELOS=" + json.dumps(visibles, ensure_ascii=False)
         + ";const OCULTOS=" + json.dumps(ocultos, ensure_ascii=False) + ";/*MODELOS-FIN*/")
h2, n = re.subn(r"/\*MODELOS-INICIO\*/[\s\S]*?/\*MODELOS-FIN\*/", lambda m: nuevo, h)
assert n == 1, "no encontré los marcadores en index.html"
p.write_text(h2, encoding="utf-8")
print("index.html actualizado con", len(visibles), "modelos y", len(ocultos), "ocultos")
