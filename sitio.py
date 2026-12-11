"""Arma el sitio recursos.matiasbraszka.com: la página de cada recurso CON TODO EL CONTENIDO (para SEO) y el panel principal.

Lo llama nuevo.py. Si el recurso.json trae "contenido" (la ficha de korex-fabrica/herramientas/guia_movil.py), la página muestra
la guía entera: pasos, prompt completo con botón copiar, prompts de a uno, lo que necesitás y tips. Si no, muestra el resumen.
Regla de Matías (11/12/2026): prompts, skills y código de terceros van TEXTUALES y completos; logo en todas las páginas.
"""
import html, json, re, shutil, subprocess
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
BASE = "https://recursos.matiasbraszka.com"
e = html.escape

FUENTES = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
           '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&family=Prompt:wght@600;700;800'
           '&family=Instrument+Serif:ital@1&display=swap">')
CSS = """
:root{--noche:#0A1118;--noche2:#0F212E;--hueso:#F4F4EF;--crema:#FEF4E1;--texto:#F4F6F8;--mut:#9FB0C2;--azul:#2D68C4;--celeste:#66A3E0;--linea:rgba(244,246,248,.10)}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;font-family:'DM Sans',sans-serif;color:var(--texto);background:radial-gradient(1200px 600px at 80% -10%,rgba(45,104,196,.26),transparent 60%),var(--noche);min-height:100vh;font-size:16.5px;line-height:1.6}
a{color:var(--celeste)}
.wrap{max-width:1080px;margin:0 auto;padding:0 20px}.angosto{max-width:760px;margin:0 auto}
header{padding:18px 0;border-bottom:1px solid var(--linea);position:sticky;top:0;background:rgba(10,17,24,.88);backdrop-filter:blur(10px);z-index:5}
header .wrap{display:flex;align-items:center;justify-content:space-between;gap:12px}
header img{height:32px;display:block}
.volver{font-size:14px;font-weight:700;text-decoration:none;color:var(--mut)}.volver:hover{color:var(--texto)}
.tipo{font-size:12px;font-weight:700;letter-spacing:.16em;text-transform:uppercase;color:var(--celeste)}
h1{font-family:'Prompt',sans-serif;font-size:40px;line-height:1.12;margin:10px 0 14px;font-weight:800;letter-spacing:-.5px}
h2{font-family:'Prompt',sans-serif;font-size:28px;line-height:1.15;margin:0 0 18px;font-weight:800;letter-spacing:-.3px}
h1 em,h2 em{font-family:'Instrument Serif',serif;font-style:italic;font-weight:400;color:var(--celeste);font-size:1.12em;letter-spacing:0}
h3{font-family:'Prompt',sans-serif;font-size:18px;margin:0 0 4px}
.bajada{font-size:18px;color:var(--mut);margin:0 0 22px}
.btn{display:inline-block;padding:14px 22px;border-radius:12px;font-weight:700;font-size:15px;text-decoration:none;transition:transform .15s,background .15s;cursor:pointer;border:0;font-family:inherit}
.btn:hover{transform:translateY(-1px)}.btn.prim{background:var(--azul);color:#fff}.btn.prim:hover{background:#3A78DA}
.btn.sec{background:rgba(244,246,248,.06);color:var(--texto);border:1px solid var(--linea)}
.botones{display:flex;flex-wrap:wrap;gap:10px}
ul.puntos{list-style:none;padding:0;margin:0 0 26px}
ul.puntos li{position:relative;padding:6px 0 6px 28px;font-size:16px;line-height:1.45}
ul.puntos li::before{content:"";position:absolute;left:2px;top:12px;width:11px;height:11px;border-radius:3px;transform:rotate(45deg);background:var(--celeste);box-shadow:0 0 12px rgba(102,163,224,.6)}
.hero{display:grid;grid-template-columns:320px 1fr;gap:44px;align-items:center;padding:44px 0 36px}
.hero img.portada{width:100%;border-radius:14px;box-shadow:0 24px 60px rgba(0,0,0,.5),0 0 0 1px var(--linea)}
.indice{display:flex;flex-wrap:wrap;gap:8px;padding:18px 0 8px;border-top:1px solid var(--linea)}
.indice a{font-size:14px;font-weight:700;text-decoration:none;color:var(--texto);background:rgba(244,246,248,.05);border:1px solid var(--linea);padding:8px 14px;border-radius:30px}
.indice a span{color:var(--celeste);margin-right:6px}
section.blq{padding:44px 0 8px;scroll-margin-top:80px}
.num{font-size:12px;font-weight:700;letter-spacing:.16em;text-transform:uppercase;color:var(--celeste);margin-bottom:8px}
.tarjetas{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}
.tj{background:rgba(255,255,255,.04);border:1px solid rgba(102,163,224,.22);border-radius:14px;padding:18px}
.tj .k{font-size:12px;font-weight:700;color:var(--celeste);letter-spacing:.08em;text-transform:uppercase}
.tj p{margin:4px 0 0;color:#C9D3DC;font-size:15px}
.linea{position:relative;padding-left:46px;display:flex;flex-direction:column;gap:26px}
.linea::before{content:"";position:absolute;left:17px;top:8px;bottom:8px;width:2px;background:rgba(102,163,224,.3)}
.pa{position:relative}.pa .k{position:absolute;left:-46px;top:0;width:36px;height:36px;border-radius:50%;background:var(--noche);border:2px solid var(--celeste);color:var(--celeste);font:800 15px Prompt;display:flex;align-items:center;justify-content:center}
.pa p{margin:0;color:#C9D3DC}.pa .ok{color:#9fd0ff;font-size:14.5px;margin-top:4px}
.aviso{margin-top:26px;background:rgba(254,244,225,.07);border:1px solid rgba(254,244,225,.35);border-radius:14px;padding:16px 18px;color:var(--crema);font-size:15.5px}
.cap{margin:26px 0 0}.cap img{width:100%;border-radius:14px;border:1px solid rgba(102,163,224,.3);display:block}.cap figcaption{font-size:13.5px;color:var(--mut);margin-top:6px}
.prompt{position:relative;background:#07111a;border:1px solid rgba(102,163,224,.35);border-left:3px solid var(--celeste);border-radius:12px;padding:16px 18px;margin:0 0 18px}
.prompt .t{display:flex;justify-content:space-between;align-items:center;gap:10px;font-size:12px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:var(--celeste);margin-bottom:10px}
.prompt pre{margin:0;white-space:pre-wrap;word-wrap:break-word;font-family:'DM Sans',sans-serif;font-size:15.5px;line-height:1.6;color:#e9eef2}
.cor{color:var(--crema);font-weight:700}
.copiar{font:700 13px 'DM Sans';letter-spacing:0;text-transform:none;background:var(--azul);color:#fff;border:0;border-radius:8px;padding:7px 12px;cursor:pointer}
.copiar.ok{background:#1f8a5a}
.sub{color:var(--mut);margin:-8px 0 20px}
.costo{width:100%;border-collapse:collapse;font-size:15.5px}.costo td{padding:10px 0;border-bottom:1px dashed rgba(255,255,255,.15)}.costo td:last-child{text-align:right}
.costo tr:last-child td{border:0;color:#9fd0ff;font-weight:700}
.dos{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.tip b{display:block;font-family:Prompt;font-size:16px;color:#fff}
.cta{background:var(--crema);color:var(--noche);border-radius:18px;padding:30px;margin:48px 0;display:flex;flex-wrap:wrap;gap:18px;align-items:center;justify-content:space-between}
.cta p{margin:0;font-family:'Prompt',sans-serif;font-size:21px;font-weight:700;max-width:600px;line-height:1.3}
.cta span{display:block;font-family:'DM Sans',sans-serif;font-size:15px;font-weight:400;color:#33454f;margin-top:6px}
.grilla{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:18px}
.card{display:flex;flex-direction:column;text-decoration:none;color:var(--texto);background:rgba(255,255,255,.035);border:1px solid var(--linea);border-radius:16px;overflow:hidden;transition:transform .15s,border-color .15s}
.card:hover{transform:translateY(-3px);border-color:rgba(102,163,224,.5)}
.card img{width:100%;aspect-ratio:4/5;object-fit:cover;display:block;background:var(--noche2)}
.card .c{padding:14px 16px 16px;display:flex;flex-direction:column;gap:6px;flex:1}
.card h3{font-size:17px;line-height:1.25}.card p{margin:0;font-size:14px;color:var(--mut);display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.card .ir{margin-top:auto;padding-top:6px;font-size:14px;font-weight:700;color:var(--celeste)}
.mini{padding:40px 0 6px}.mini .indice{border:0;padding:4px 0 0}.candado{display:flex;flex-wrap:wrap;gap:10px;max-width:460px}.candado .buscar{margin:0;flex:1;min-width:200px}.err{width:100%;color:#ff9b9b;font-size:14px;margin:0}
.buscar{width:100%;max-width:420px;padding:13px 16px;border-radius:12px;border:1px solid var(--linea);background:rgba(255,255,255,.05);color:var(--texto);font:500 15px 'DM Sans';margin:0 0 26px}
footer{text-align:center;font-size:13px;color:var(--mut);padding:10px 0 34px}footer img{height:26px;display:block;margin:0 auto 8px;opacity:.85}
@media (max-width:760px){
 body{font-size:16px}.hero{grid-template-columns:1fr;gap:24px;padding:28px 0 20px}.hero img.portada{max-width:250px;margin:0 auto;display:block}
 h1{font-size:30px}h2{font-size:24px}.botones{flex-direction:column}.btn{text-align:center}.tarjetas,.dos{grid-template-columns:1fr}
 .grilla{grid-template-columns:1fr 1fr;gap:12px}.card .c{padding:10px 12px 12px}.card h3{font-size:15px}.card p{display:none}
 .cta{padding:22px}.cta p{font-size:18px}.prompt pre{font-size:15px}
}
"""
JS = """<script>
document.querySelectorAll('.copiar').forEach(b=>b.addEventListener('click',()=>{
 const t=b.closest('.prompt').querySelector('pre').innerText;
 navigator.clipboard.writeText(t).then(()=>{b.textContent='¡Copiado!';b.classList.add('ok');setTimeout(()=>{b.textContent='Copiar';b.classList.remove('ok')},1800)});
}));
const q=document.querySelector('.buscar');
if(q)q.addEventListener('input',()=>{const v=q.value.toLowerCase();document.querySelectorAll('.card').forEach(c=>c.style.display=c.innerText.toLowerCase().includes(v)?'':'none')});
</script>"""

# Contador de personas por red (tabla recursos_visitas, migrations/recursos_visitas_v1.sql del panel). Clave PÚBLICA (publishable):
# solo puede llamar a recurso_visita(), que valida y no deja leer nada.
SB_URL = "https://cgdwieoxjoexzlfbxrfc.supabase.co"
SB_PUBLICA = "sb_publishable_qmvwijEpqxgNqRr8lXsI1A_UT94NitP"
CONTADOR = """<script>(function(){try{
var slug=location.pathname.split('/').filter(Boolean)[0];if(!slug)return;
var ua=navigator.userAgent||'',ref=document.referrer||'',r=(new URLSearchParams(location.search).get('r')||'').toLowerCase();
if(/bot|crawl|spider|preview|facebookexternalhit|meta-externalagent|headless/i.test(ua))return;
var f=/^(ig|tt|yt|fb|x|li|wa)$/.test(r)?r:/Instagram/i.test(ua)||/instagram\\.com/i.test(ref)?'ig':/musical_ly|BytedanceWebview|TikTok/i.test(ua)||/tiktok\\.com/i.test(ref)?'tt':
/youtube\\.com|youtu\\.be/i.test(ref)?'yt':/FBAN|FBAV|FB_IAB/i.test(ua)||/facebook\\.com|fb\\.me/i.test(ref)?'fb':/(^|\\/\\/)(t\\.co|x\\.com|twitter\\.com)/i.test(ref)?'x':
/linkedin/i.test(ua+ref)?'li':/WhatsApp/i.test(ua)||/whatsapp/i.test(ref)?'wa':(ref&&ref.indexOf(location.host)<0)?'otro':'directo';
var id=localStorage.getItem('mb_v');if(!id){id=(window.crypto&&crypto.randomUUID)?crypto.randomUUID():(Date.now()+'-'+Math.random().toString(36).slice(2));localStorage.setItem('mb_v',id);}
fetch('%s/rest/v1/rpc/recurso_visita',{method:'POST',keepalive:true,headers:{'apikey':'%s','Content-Type':'application/json'},
body:JSON.stringify({p_slug:slug,p_fuente:f,p_visitante:id,p_ref:ref.slice(0,200),p_movil:/Mobi|Android|iPhone/i.test(ua)})});
}catch(e){}})();</script>""" % (SB_URL, SB_PUBLICA)


def _cor(t: str) -> str:
    return re.sub(r"\[([^\]]+)\]", r'<span class="cor">[\1]</span>', e(t))


def _sin_tags(t: str) -> str:
    return re.sub(r"<[^>]+>", " ", t or "").replace("  ", " ").strip()


def _cabeza(titulo, desc, url, img, extra="") -> str:
    return (f'<!DOCTYPE html><html lang="es"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">'
            f'<title>{titulo}</title><meta name="description" content="{desc}"><link rel="canonical" href="{url}">'
            f'<meta property="og:type" content="article"><meta property="og:title" content="{titulo}"><meta property="og:description" content="{desc}">'
            f'<meta property="og:url" content="{url}"><meta property="og:image" content="{img}"><meta name="twitter:card" content="summary_large_image">'
            f'<link rel="icon" href="/assets/favicon.png">{FUENTES}<style>{CSS}</style>{extra}</head><body>')


def _header(volver=True) -> str:
    return ('<header><div class="wrap"><a href="https://www.instagram.com/mati_bsz/" target="_blank" rel="noopener"><img src="/assets/mb-marca-hueso.png" alt="Matías Braszka"></a>'
            '<a class="volver" href="https://www.instagram.com/mati_bsz/" target="_blank" rel="noopener">@mati_bsz</a></div></header>')


FOOTER = ('<footer><img src="/assets/mb-marca-hueso.png" alt="Matías Braszka">Recursos gratis de IA para tu negocio · '
          '<a href="https://www.instagram.com/mati_bsz/" target="_blank" rel="noopener">@mati_bsz</a></footer>')


def _cta(r, link) -> str:
    return (f'<section class="cta"><p>{e(r.get("cta_titulo", "¿Querés este sistema funcionando en tu negocio?"))}'
            f'<span>{e(r.get("cta_bajada", "Escribime por WhatsApp y lo vemos juntos."))}</span></p>'
            f'<a class="btn prim" href="{e(link)}" target="_blank" rel="noopener">{e(r.get("cta_boton", "Escribime por WhatsApp"))}</a></section>')


def _card(r) -> str:
    return (f'<a class="card" href="/{r["slug"]}/"><img src="/{r["slug"]}/portada.jpg" alt="{e(r["titulo"])}" loading="lazy">'
            f'<div class="c"><span class="tipo">{e(r.get("tipo", "Recurso gratis")).replace(" · PDF", "")}</span><h3>{e(r["titulo"])}</h3>'
            f'<p>{e(r["bajada"])}</p><span class="ir">Ver la guía →</span></div></a>')


def todos() -> list:
    """Todos los recursos publicados, del más nuevo al más viejo (fecha del primer commit de su carpeta)."""
    rs = []
    for p in RAIZ.glob("*/recurso.json"):
        r = json.loads(p.read_text("utf-8"))
        f = subprocess.run(["git", "-C", str(RAIZ), "log", "--diff-filter=A", "--format=%ct", "--", f"{r['slug']}/recurso.json"],
                           capture_output=True, text=True).stdout.split()
        r["_fecha"] = int(f[-1]) if f else 9_999_999_999  # recién creado (sin commit): primero
        rs.append(r)
    return sorted(rs, key=lambda r: -r["_fecha"])


def contenido(c: dict, d: Path, extra: list = None) -> tuple:
    """Bloques de la guía completa a partir de la ficha de guia_movil. Devuelve (índice, html)."""
    a, b = c.get("p1", {}), c.get("p2", {})
    blq = list(extra or [])  # (ancla, nombre, html)
    if a.get("opciones"):
        tj = "".join(f'<div class="tj"><div class="k">{o.get("k", "")}</div><h3>{o["t"]}</h3><p>{o["p"]}</p></div>' for o in a["opciones"])
        blq.append(("logras", "Qué vas a lograr", f'<h2>Qué vas a <em>lograr</em></h2><div class="tarjetas">{tj}</div>'))
    caps = a.get("capturas", [])
    for cp in caps:
        src = Path(c["carpeta"]) / cp["img"]
        if src.exists():
            (d / "img").mkdir(exist_ok=True); shutil.copy(src, d / "img" / src.name)
    figs = "".join(f'<figure class="cap"><img src="img/{Path(cp["img"]).name}" alt="{e(cp["capt"])}" loading="lazy"><figcaption>{cp["capt"]}</figcaption></figure>'
                   for cp in caps if (d / "img" / Path(cp["img"]).name).exists())
    pasos = "".join(f'<div class="pa"><span class="k">{i + 1}</span><h3>{p["t"]}</h3><p>{p.get("p", "")}</p>'
                    + (f'<p class="ok">Listo cuando: {p["ok"]}</p>' if p.get("ok") else "") + "</div>" for i, p in enumerate(a.get("pasos", [])))
    if pasos:
        blq.append(("pasos", "Los pasos", f'<h2>{a.get("h2", "Los pasos")}</h2><div class="linea">{pasos}</div>'
                    + (f'<div class="aviso">{a["aviso"]}</div>' if a.get("aviso") else "") + figs))
    caja = lambda t, txt: (f'<div class="prompt"><div class="t"><span>{t}</span><button class="copiar" type="button">Copiar</button></div>'
                           f'<pre>{_cor(txt)}</pre></div>')
    pc = b.get("prompt_completo")
    if pc:
        blq.append(("prompt", "El prompt completo", f'<h2>{pc.get("t", "El prompt completo")}</h2>'
                    + (f'<p class="sub">{pc["sub"]}</p>' if pc.get("sub") else "") + caja("Prompt completo", pc["texto"])))
    if b.get("pasos"):
        uno = "".join(caja(f'{i + 1} · {_sin_tags(p["t"])}', p["prompt"]) for i, p in enumerate(b["pasos"]))
        blq.append(("de-a-uno", "De a uno" if pc else "Los prompts", f'<h2>{b.get("h1", "Copiá y pegá")}</h2>'
                    + (f'<p class="sub">{b["sub"]}</p>' if b.get("sub") else "") + uno))
    if b.get("atajo") and not pc:
        blq.append(("atajo", "El atajo", f'<h2>{b.get("atajo_titulo", "El atajo")}</h2>' + caja("Prompt", _sin_tags(b["atajo"]))))
    nec = ""
    if b.get("costo"):
        nec += ('<div class="tj"><div class="k">' + e(b.get("costo_titulo", "Lo que necesitás")) + '</div><table class="costo">'
                + "".join(f"<tr><td>{x}</td><td>{y}</td></tr>" for x, y in b["costo"]) + "</table></div>")
    if b.get("tips"):
        nec += '<div class="tj"><div class="k">Tips</div>' + "".join(f'<p class="tip"><b>{t}</b>{p}</p>' for t, p in b["tips"]) + "</div>"
    if nec:
        blq.append(("arrancar", "Antes de arrancar", f'<h2>Antes de <em>arrancar</em></h2><div class="dos">{nec}</div>'))
    indice = '<nav class="indice">' + "".join(f'<a href="#{k}"><span>{i + 1}</span>{n}</a>' for i, (k, n, _) in enumerate(blq)) + "</nav>"
    cuerpo = "".join(f'<section class="blq" id="{k}"><div class="num">{i + 1} · {n}</div>{h}</section>' for i, (k, n, h) in enumerate(blq))
    return indice, cuerpo


CLAVE_PANEL = "operaciones123"  # Matías 11/12: el panel con todos los recursos va con contraseña; cada recurso se abre solo con su link


def _descargas(r: dict, recurso: str, c: dict) -> str:
    """Botones para bajar lo que la guía usa (skills, ZIP, repos). El PDF de la guía NO se ofrece: la guía está en la página."""
    ds = list((c or {}).get("descargas", []))  # [{"t": "Descargar la skill", "url": "...", "nota": "..."}]
    if recurso and not recurso.lower().endswith(".pdf") and not any(d.get("url") == recurso for d in ds):
        ds.insert(0, {"t": r.get("boton", "Descargar"), "url": recurso})
    if not ds:
        return ""
    bts = "".join(f'<a class="btn {"prim" if i == 0 else "sec"}" href="{e(d["url"])}" target="_blank" rel="noopener">{e(d["t"])}</a>' for i, d in enumerate(ds))
    notas = "".join(f'<p class="sub" style="margin:10px 0 0">{d["nota"]}</p>' for d in ds if d.get("nota"))
    return f'<h2>Lo que vas a <em>usar</em></h2><div class="botones">{bts}</div>{notas}'


def pagina_recurso(r: dict, recurso: str, cta_link: str) -> str:
    d = RAIZ / r["slug"]
    url = f'{BASE}/{r["slug"]}/'
    titulo_html = e(r["titulo"])
    if r.get("resaltar") and r["resaltar"] in r["titulo"]:
        titulo_html = titulo_html.replace(e(r["resaltar"]), f"<em>{e(r['resaltar'])}</em>", 1)
    c = r.get("contenido")
    desc_html = _descargas(r, recurso, c)
    extra_blq = [("descargas", "Lo que vas a usar", desc_html)] if desc_html else []
    indice, cuerpo = contenido(c, d, extra_blq) if c else ("", "")
    minutos = max(2, round(len(_sin_tags(cuerpo).split()) / 200))
    ld = {"@context": "https://schema.org", "@type": "HowTo" if c else "Article", "name": r["titulo"], "description": r["bajada"],
          "image": f"{url}portada.jpg", "author": {"@type": "Person", "name": "Matías Braszka", "url": "https://www.instagram.com/mati_bsz/"}}
    if c and c.get("p1", {}).get("pasos"):
        ld["step"] = [{"@type": "HowToStep", "name": _sin_tags(p["t"]), "text": _sin_tags(p.get("p", ""))} for p in c["p1"]["pasos"]]
    extra = f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>'
    # mini portada: se entiende que la guía arranca acá mismo (sin botones de descarga ni de "ver la guía")
    portada = (f'<section class="mini"><div class="tipo">{e(r.get("tipo", "Guía gratis")).replace(" · PDF", "")} · {minutos} min de lectura</div>'
               f'<h1>{titulo_html}</h1><p class="bajada">{e(r["bajada"])}</p>'
               + ('<ul class="puntos">' + "".join(f"<li>{e(p)}</li>" for p in r.get("puntos", [])) + "</ul>")
               + (indice if c else f'<div class="botones"><a class="btn prim" href="{e(recurso)}" target="_blank" rel="noopener">{e(r.get("boton", "Abrir el recurso"))}</a></div>')
               + "</section>")
    return (_cabeza(f'{e(r["titulo"])} · Matías Braszka', e(r["bajada"]), url, f"{url}portada.jpg", extra) + _header()
            + f'<main class="wrap"><div class="angosto">{portada}{cuerpo}</div>' + _cta(r, cta_link) + "</main>" + FOOTER + JS + CONTADOR + "</body></html>")


def _cifrar(texto: str, clave: str) -> dict:
    """AES-GCM con clave derivada (PBKDF2-SHA256): el contenido del panel no se puede leer sin la contraseña."""
    import base64, os
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
    sal, iv = os.urandom(16), os.urandom(12)
    k = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=sal, iterations=150_000).derive(clave.encode())
    b = lambda x: base64.b64encode(x).decode()
    return {"sal": b(sal), "iv": b(iv), "dato": b(AESGCM(k).encrypt(iv, texto.encode("utf-8"), None))}


PANEL_JS = """<script>
const C=%s;const d=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));
async function abrir(clave){
 const base=await crypto.subtle.importKey('raw',new TextEncoder().encode(clave),'PBKDF2',false,['deriveKey']);
 const k=await crypto.subtle.deriveKey({name:'PBKDF2',salt:d(C.sal),iterations:150000,hash:'SHA-256'},base,{name:'AES-GCM',length:256},false,['decrypt']);
 const t=await crypto.subtle.decrypt({name:'AES-GCM',iv:d(C.iv)},k,d(C.dato));
 document.getElementById('panel').innerHTML=new TextDecoder().decode(t);document.getElementById('candado').remove();
 localStorage.setItem('mb_panel',clave);
 const q=document.querySelector('.buscar');q.addEventListener('input',()=>{const v=q.value.toLowerCase();document.querySelectorAll('.card').forEach(c=>c.style.display=c.innerText.toLowerCase().includes(v)?'':'none')});
}
const f=document.getElementById('candado');
f.addEventListener('submit',ev=>{ev.preventDefault();const v=f.clave.value.toLowerCase().replace(/\\s+/g,'');abrir(v).catch(()=>{f.querySelector('.err').textContent='Contraseña incorrecta'})});
const g=localStorage.getItem('mb_panel');if(g)abrir(g).catch(()=>localStorage.removeItem('mb_panel'));
</script>"""


def panel() -> None:
    """Panel con todos los recursos, con contraseña (contenido cifrado). Fuera de Google; las páginas de cada recurso sí van al sitemap."""
    rs = todos()
    desc = "Guías, prompts y skills de IA que uso en mi negocio, gratis y paso a paso."
    adentro = ('<input class="buscar" type="search" placeholder="Buscar: Claude, reels, Instagram…" aria-label="Buscar recurso">'
               f'<p class="sub" style="margin:-14px 0 20px">{len(rs)} recursos</p><div class="grilla">' + "".join(_card(r) for r in rs) + "</div>")
    candado = ('<form id="candado" class="candado"><input class="buscar" name="clave" type="password" placeholder="Contraseña" autocomplete="current-password" required>'
               '<button class="btn prim" type="submit">Entrar</button><p class="err"></p></form>')
    pag = (_cabeza("Recursos · Matías Braszka", desc, f"{BASE}/", "", '<meta name="robots" content="noindex,nofollow">')
           + _header() + '<main class="wrap"><section style="padding:48px 0 18px;max-width:720px">'
           + '<div class="tipo">Panel de recursos</div><h1>Todos los <em>recursos</em></h1>'
           + f'<p class="bajada">{desc}</p>{candado}</section><div id="panel"></div></main>' + FOOTER
           + PANEL_JS % json.dumps(_cifrar(adentro, CLAVE_PANEL)) + "</body></html>")
    (RAIZ / "index.html").write_text(pag, "utf-8")
    (RAIZ / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                                      + "".join(f"<url><loc>{BASE}/{r['slug']}/</loc></url>" for r in rs) + "</urlset>", "utf-8")
    (RAIZ / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n", "utf-8")
