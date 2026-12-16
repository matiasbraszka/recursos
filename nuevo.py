"""Publica un recurso (lead magnet) de Matías Braszka como página: <slug>/index.html + archivo + portada.

    python -I nuevo.py recurso.json        (y después git add/commit/push: GitHub Pages lo publica solo)
    python -I nuevo.py --todo              (rehace todas las páginas + el panel principal)
  El diseño y el panel viven en sitio.py.

recurso.json:
{ "slug": "sistema-de-contenido", "tipo": "Guía gratuita", "titulo": "El sistema que ...",
  "resaltar": "sistema",                      # palabra del título en Instrument Serif celeste (opcional)
  "bajada": "...", "puntos": ["...", "..."],
  "wa_interes": "instalar … en mi negocio",    # cierra el mensaje de WhatsApp «vengo del recurso X y me interesa …»
  "archivo": "C:/.../guia.pdf",               # se copia a la carpeta (o "link": "https://..." si es externo)
  "boton": "Abrir el recurso gratis",
  "portada": "C:/.../portada.jpg",
  "cta_titulo": "¿Querés este sistema funcionando en tu negocio?",
  "cta_bajada": "Escribime por DM y vemos cómo armarlo en tu operación." }
Imprime la URL pública.
"""
import datetime, html, json, shutil, sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
BASE = "https://recursos.matiasbraszka.com"
WHATSAPP = "5492923514625"  # Matías 09/12: el CTA de los recursos va a su WhatsApp con mensaje pre-armado


def wa_link(r: dict) -> str:
    """WhatsApp de Matías con el mensaje armado: «Hola Matías, vengo del recurso X y me interesa Y» (campo wa_interes)."""
    from urllib.parse import quote
    msj = f"Hola Matías, vengo del recurso «{r['titulo']}» y me interesa {r.get('wa_interes', 'armar este sistema en mi negocio')}."
    return f"https://wa.me/{WHATSAPP}?text={quote(msj)}"


def main(ruta: str) -> None:
    sys.path.insert(0, str(RAIZ)); import sitio  # noqa: E402 (python -I no agrega la carpeta del script)
    r = json.loads(Path(ruta).read_text("utf-8"))
    d = RAIZ / r["slug"]; d.mkdir(exist_ok=True)
    previo = json.loads((d / "recurso.json").read_text("utf-8")) if (d / "recurso.json").exists() else {}
    for k in ("fecha", "revisada", "novedad"):  # republicar no borra la fecha de subida ni la saca de la rotación de novedades
        if previo.get(k) and not r.get(k): r[k] = previo[k]
    r.setdefault("fecha", datetime.date.today().isoformat())
    if r.get("archivo"):
        src = Path(r["archivo"])
        if src.exists(): shutil.copy(src, d / src.name)
        recurso = src.name
    else:
        recurso = r["link"]
    portada = Path(r.get("portada", ""))
    if portada.is_file():
        if portada.suffix.lower() in (".jpg", ".jpeg"): shutil.copy(portada, d / "portada.jpg")
        else:
            from PIL import Image
            Image.open(portada).convert("RGB").save(d / "portada.jpg", quality=88)
    (d / "recurso.json").write_text(json.dumps(r, ensure_ascii=False, indent=1), "utf-8")
    (d / "index.html").write_text(sitio.comillas(sitio.pagina_recurso(r, recurso, wa_link(r))), "utf-8")
    sitio.panel()
    print(f"{BASE}/{r['slug']}/")


if __name__ == "__main__":
    if sys.argv[1] == "--ficha":  # python -I nuevo.py --ficha E:/lead-magnets/web/<slug>/ficha.json → la guía entera en la página
        fi = json.loads(Path(sys.argv[2]).read_text("utf-8"))
        rj = RAIZ / fi["slug"] / "recurso.json"; r = json.loads(rj.read_text("utf-8"))
        for dsc in fi.get("descargas", []):  # archivos locales (skills, zip) → se copian a la carpeta del recurso
            if dsc.get("archivo_local"):
                src = Path(dsc.pop("archivo_local")); shutil.copy(src, RAIZ / fi["slug"] / src.name); dsc["url"] = src.name
        r["contenido"] = fi
        for k_r, k_f in (("titulo", "titulo"), ("bajada", "bajada"), ("puntos", "puntos"), ("resaltar", "resaltar")):
            if fi.get(k_f): r[k_r] = fi[k_f]
        if fi.get("cta"): r["cta_titulo"] = fi["cta"].get("titulo", r.get("cta_titulo")); r["cta_bajada"] = fi["cta"].get("bajada", r.get("cta_bajada"))
        rj.write_text(json.dumps(r, ensure_ascii=False, indent=1), "utf-8"); main(str(rj))
    elif sys.argv[1] == "--todo":  # rehace todas las páginas y el panel con el diseño actual
        for j in sorted(RAIZ.glob("*/recurso.json")): main(str(j))
    else:
        main(sys.argv[1])
