"""Publica un recurso (lead magnet) de Matías Braszka como página: <slug>/index.html + archivo + portada.

    python -I nuevo.py recurso.json        (y después git add/commit/push: GitHub Pages lo publica solo)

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
import html, json, shutil, sys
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
    r = json.loads(Path(ruta).read_text("utf-8"))
    d = RAIZ / r["slug"]; d.mkdir(exist_ok=True)
    if r.get("archivo"):
        src = Path(r["archivo"]); shutil.copy(src, d / src.name); recurso = src.name
    else:
        recurso = r["link"]
    portada = Path(r["portada"])
    if portada.suffix.lower() in (".jpg", ".jpeg"): shutil.copy(portada, d / "portada.jpg")
    else:
        from PIL import Image
        Image.open(portada).convert("RGB").save(d / "portada.jpg", quality=88)
    e = html.escape
    titulo_html = e(r["titulo"])
    if r.get("resaltar") and r["resaltar"] in r["titulo"]:
        titulo_html = titulo_html.replace(e(r["resaltar"]), f"<em>{e(r['resaltar'])}</em>", 1)
    campos = {"titulo": e(r["titulo"]), "titulo_html": titulo_html, "bajada": e(r["bajada"]), "tipo": e(r.get("tipo", "Recurso gratuito")),
              "puntos": "".join(f"<li>{e(p)}</li>" for p in r.get("puntos", [])), "recurso": e(recurso),
              "boton": e(r.get("boton", "Abrir el recurso gratis")), "slug": r["slug"], "base": BASE,
              "cta_titulo": e(r.get("cta_titulo", "¿Querés este sistema funcionando en tu negocio?")),
              "cta_bajada": e(r.get("cta_bajada", "Escribime por WhatsApp y vemos cómo armarlo en tu operación.")),
              "cta_boton": e(r.get("cta_boton", "Escribime por WhatsApp")), "cta_link": e(wa_link(r))}
    page = (RAIZ / "plantilla.html").read_text("utf-8")
    for k, v in campos.items(): page = page.replace("{{" + k + "}}", v)
    (d / "index.html").write_text(page, "utf-8")
    (d / "recurso.json").write_text(json.dumps(r, ensure_ascii=False, indent=1), "utf-8")
    print(f"{BASE}/{r['slug']}/")


if __name__ == "__main__":
    main(sys.argv[1])
