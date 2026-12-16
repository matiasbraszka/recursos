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
:root{--fondo:#FFFFFF;--texto:#0A1118;--mut:#4A5866;--suave:#6B7785;--linea:#E4E8EE;--caja:#F6F8FB;--azul:#2D68C4;--azul2:#1F4F9E;--celeste:#66A3E0;--noche:#0F212E;--crema:#FEF4E1}
*{box-sizing:border-box}code{overflow-wrap:anywhere}html{scroll-behavior:smooth}
body{margin:0;font-family:'DM Sans',sans-serif;color:var(--texto);background:var(--fondo);min-height:100vh;font-size:17px;line-height:1.65;-webkit-font-smoothing:antialiased}
a{color:var(--azul)}
.wrap{max-width:1080px;margin:0 auto;padding:0 20px}.angosto{max-width:740px;margin:0 auto}
header{padding:14px 0;border-bottom:1px solid var(--linea);position:sticky;top:0;background:rgba(255,255,255,.94);backdrop-filter:blur(10px);z-index:5}
header .wrap{display:flex;align-items:center;justify-content:space-between;gap:12px}
header img{height:30px;display:block}
.volver{font-size:14px;font-weight:700;text-decoration:none;color:var(--suave)}.volver:hover{color:var(--texto)}
.tipo{font-size:12px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:var(--azul)}
h1{font-family:'Prompt',sans-serif;font-size:42px;line-height:1.1;margin:10px 0 14px;font-weight:800;letter-spacing:-.6px;color:var(--texto)}
h2{font-family:'Prompt',sans-serif;font-size:28px;line-height:1.18;margin:0 0 18px;font-weight:800;letter-spacing:-.4px}
h1 em,h2 em{font-family:'Instrument Serif',serif;font-style:italic;font-weight:400;color:var(--azul);font-size:1.12em;letter-spacing:0}
h3{font-family:'Prompt',sans-serif;font-size:18px;line-height:1.3;margin:0 0 4px;font-weight:700}
.bajada{font-size:19px;color:var(--mut);margin:0 0 22px;line-height:1.55}
.btn{display:inline-block;padding:14px 22px;border-radius:12px;font-weight:700;font-size:15px;text-decoration:none;transition:transform .15s,background .15s,box-shadow .15s;cursor:pointer;border:0;font-family:inherit}
.btn:hover{transform:translateY(-1px)}.btn.prim{background:var(--azul);color:#fff;box-shadow:0 6px 18px rgba(45,104,196,.25)}.btn.prim:hover{background:var(--azul2)}
.btn.sec{background:#fff;color:var(--texto);border:1px solid var(--linea)}.btn.sec:hover{border-color:#C9D3E0}
.botones{display:flex;flex-wrap:wrap;gap:10px}
ul.puntos{list-style:none;padding:0;margin:0 0 26px}
ul.puntos li{position:relative;padding:6px 0 6px 30px;font-size:16.5px;line-height:1.5}
ul.puntos li::before{content:"";position:absolute;left:3px;top:13px;width:10px;height:10px;border-radius:3px;transform:rotate(45deg);background:var(--azul)}
.mini{padding:44px 0 10px;border-bottom:1px solid var(--linea)}
.indice{display:flex;flex-wrap:wrap;gap:8px;padding:4px 0 26px}
.indice a{font-size:14px;font-weight:700;text-decoration:none;color:var(--texto);background:var(--caja);border:1px solid var(--linea);padding:8px 14px;border-radius:30px;transition:border-color .15s}
.indice a:hover{border-color:var(--azul)}.indice a span{color:var(--azul);margin-right:6px}
section.blq{padding:48px 0 6px;scroll-margin-top:76px}
.num{font-size:12px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:var(--azul);margin-bottom:8px}
.tarjetas{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}
.tj{background:#fff;border:1px solid var(--linea);border-radius:14px;padding:18px;box-shadow:0 1px 2px rgba(10,17,24,.04)}
.tj .k{font-size:11.5px;font-weight:700;color:var(--azul);letter-spacing:.08em;text-transform:uppercase;margin-bottom:4px}
.tj p{margin:4px 0 0;color:var(--mut);font-size:15px;line-height:1.5}
.linea{position:relative;padding-left:50px;display:flex;flex-direction:column;gap:28px}
.linea::before{content:"";position:absolute;left:17px;top:10px;bottom:10px;width:2px;background:var(--linea)}
.pa{position:relative}.pa .k{position:absolute;left:-50px;top:-2px;width:36px;height:36px;border-radius:50%;background:var(--azul);color:#fff;font:800 15px Prompt;display:flex;align-items:center;justify-content:center;box-shadow:0 0 0 5px #fff}
.pa p{margin:0;color:var(--mut)}.pa p b,.pa p strong{color:var(--texto)}
.pa .ok{color:#1F7A4D;font-size:15px;margin-top:8px;padding:8px 12px;background:#EEF8F2;border-radius:8px;display:inline-block}
.aviso{margin-top:28px;background:var(--crema);border:1px solid #F0DCB4;border-radius:14px;padding:16px 18px;color:#5A4512;font-size:16px}
.aviso b{color:#3E2F0B}
.cap{margin:28px 0 0}.cap img{width:100%;border-radius:14px;border:1px solid var(--linea);display:block;box-shadow:0 8px 24px rgba(10,17,24,.08)}.cap figcaption{font-size:14px;color:var(--suave);margin-top:8px}
.prompt{position:relative;background:var(--caja);border:1px solid #DCE4F0;border-left:3px solid var(--azul);border-radius:12px;padding:16px 18px;margin:0 0 18px}
.prompt .t{display:flex;justify-content:space-between;align-items:center;gap:10px;font-size:12px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:var(--azul);margin-bottom:10px}
.prompt pre{margin:0;white-space:pre-wrap;word-wrap:break-word;font-family:'DM Sans',sans-serif;font-size:15.5px;line-height:1.65;color:var(--texto)}
.cor{color:var(--azul2);font-weight:700;background:#E8F0FC;border-radius:4px;padding:0 3px}
.copiar{font:700 13px 'DM Sans';letter-spacing:0;text-transform:none;background:var(--azul);color:#fff;border:0;border-radius:8px;padding:7px 14px;cursor:pointer;flex-shrink:0}
.copiar.ok{background:#1F7A4D}
.sub{color:var(--mut);margin:-8px 0 20px}
.costo{width:100%;border-collapse:collapse;font-size:15.5px}.costo td{padding:10px 0;border-bottom:1px dashed var(--linea)}.costo td:last-child{text-align:right;font-weight:700}
.costo tr:last-child td{border:0;color:var(--azul)}
.dos{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.tip{margin:10px 0 0;color:var(--mut);font-size:15px}.tip b{display:block;font-family:Prompt;font-size:16px;color:var(--texto)}
.cta{background:var(--noche);color:#fff;border-radius:18px;padding:32px;margin:56px 0;display:flex;flex-wrap:wrap;gap:18px;align-items:center;justify-content:space-between}
.cta p{margin:0;font-family:'Prompt',sans-serif;font-size:22px;font-weight:700;max-width:600px;line-height:1.3}
.cta span{display:block;font-family:'DM Sans',sans-serif;font-size:15.5px;font-weight:400;color:#B9C6D3;margin-top:6px}
.grilla{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:18px}
.card{display:flex;flex-direction:column;text-decoration:none;color:var(--texto);background:#fff;border:1px solid var(--linea);border-radius:16px;overflow:hidden;transition:transform .15s,box-shadow .15s,border-color .15s}
.card:hover{transform:translateY(-3px);box-shadow:0 12px 30px rgba(10,17,24,.10);border-color:#C9D3E0}
.card img{width:100%;aspect-ratio:4/5;object-fit:cover;display:block;background:var(--caja)}
.card .c{padding:14px 16px 16px;display:flex;flex-direction:column;gap:6px;flex:1}
.card h3{font-size:17px;line-height:1.25}.card p{margin:0;font-size:14px;color:var(--mut);display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.card .ir{margin-top:auto;padding-top:6px;font-size:14px;font-weight:700;color:var(--azul)}
.buscar{width:100%;max-width:420px;padding:13px 16px;border-radius:12px;border:1px solid var(--linea);background:var(--caja);color:var(--texto);font:500 15px 'DM Sans';margin:0 0 26px;outline:none}
.buscar:focus{border-color:var(--azul);background:#fff}
.candado{display:flex;flex-wrap:wrap;gap:10px;max-width:460px}.candado .buscar{margin:0;flex:1;min-width:200px}.err{width:100%;color:#C03A3A;font-size:14px;margin:0}
footer{text-align:center;font-size:13px;color:var(--suave);padding:10px 0 34px}footer img{height:24px;display:block;margin:0 auto 8px;opacity:.9}
@media (max-width:760px){
 body{font-size:16.5px}h1{font-size:31px}h2{font-size:24px}.bajada{font-size:17.5px}
 .botones{flex-direction:column}.btn{text-align:center}.tarjetas,.dos{grid-template-columns:1fr}
 .grilla{grid-template-columns:1fr 1fr;gap:12px}.card .c{padding:10px 12px 12px}.card h3{font-size:15px}.card p{display:none}
 .cta{padding:24px;margin:44px 0}.cta p{font-size:19px}.prompt{padding:14px 14px}.prompt pre{font-size:15px}
 .linea{padding-left:46px}.pa .k{left:-46px;width:32px;height:32px;font-size:14px}.linea::before{left:15px}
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
var t=new URLSearchParams(location.search).get('t')||'';if(/^[\\w-]{6,64}$/.test(t)){fetch('https://cgdwieoxjoexzlfbxrfc.supabase.co/functions/v1/ig-automatizaciones?s=1&c='+t,{mode:'no-cors',keepalive:true}).catch(function(){});history.replaceState(null,'',location.pathname);}
var f=/^(ig|tt|yt|fb|x|li|wa)$/.test(r)?r:/Instagram/i.test(ua)||/instagram\\.com/i.test(ref)?'ig':/musical_ly|BytedanceWebview|TikTok/i.test(ua)||/tiktok\\.com/i.test(ref)?'tt':
/youtube\\.com|youtu\\.be/i.test(ref)?'yt':/FBAN|FBAV|FB_IAB/i.test(ua)||/facebook\\.com|fb\\.me/i.test(ref)?'fb':/(^|\\/\\/)(t\\.co|x\\.com|twitter\\.com)/i.test(ref)?'x':
/linkedin/i.test(ua+ref)?'li':/WhatsApp/i.test(ua)||/whatsapp/i.test(ref)?'wa':(ref&&ref.indexOf(location.host)<0)?'otro':'directo';
var id=localStorage.getItem('mb_v');if(!id){id=(window.crypto&&crypto.randomUUID)?crypto.randomUUID():(Date.now()+'-'+Math.random().toString(36).slice(2));localStorage.setItem('mb_v',id);}
fetch('%s/rest/v1/rpc/recurso_visita',{method:'POST',keepalive:true,headers:{'apikey':'%s','Content-Type':'application/json'},
body:JSON.stringify({p_slug:slug,p_fuente:f,p_visitante:id,p_ref:ref.slice(0,200),p_movil:/Mobi|Android|iPhone/i.test(ua)})});
}catch(e){}})();</script>""" % (SB_URL, SB_PUBLICA)


def comillas(pag: str) -> str:
    """Matías 14/12: nunca «», siempre comillas comunes. Dentro de <script> van escapadas; en el resto, como entidad."""
    return "".join(x.replace("«", '\\"').replace("»", '\\"') if x.startswith("<script") else x.replace("«", "&quot;").replace("»", "&quot;")
                   for x in re.split(r"(<script.*?</script>)", pag, flags=re.S))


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
    return ('<header><div class="wrap"><a href="https://www.instagram.com/mati_bsz/" target="_blank" rel="noopener"><img src="/assets/mb-marca-noche.png" alt="Matías Braszka"></a>'
            '<a class="volver" href="https://www.instagram.com/mati_bsz/" target="_blank" rel="noopener">@mati_bsz</a></div></header>')


FOOTER = ('<footer><img src="/assets/mb-marca-noche.png" alt="Matías Braszka">Recursos gratis de IA para tu negocio · '
          '<a href="https://www.instagram.com/mati_bsz/" target="_blank" rel="noopener">@mati_bsz</a></footer>')


def _cta(r, link) -> str:
    # El CTA va en texto liso: si el recurso trae <em> u otra marca, se saca (Matías 14/12: salía escrito "<em>")
    r = {**r, **{k: re.sub(r"</?\w+>", "", r[k]) for k in ("cta_titulo", "cta_bajada", "cta_boton") if r.get(k)}}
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
    if c.get("consejos"):  # lista con la frase original: [{"t", "p", "cita", "fecha"}]
        it = "".join(f'<div class="pa"><span class="k">{i + 1}</span><h3>{x["t"]}</h3><p>{x["p"]}</p><p class="ok" lang="en">«{e(x["cita"])}» · {x["fecha"]}</p></div>' for i, x in enumerate(c["consejos"]))
        blq.append(("consejos", c.get("consejos_nombre", "Los consejos"), f'<h2>{c.get("consejos_t", "Los consejos")}</h2><p class="sub">{c.get("consejos_sub", "")}</p><div class="linea">{it}</div>'))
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


MESES = "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split()


def fecha_larga(iso: str) -> str:
    a, m, d = iso.split("-")
    return f"{int(d)} de {MESES[int(m) - 1]} de {a}"


def _fechas(r: dict) -> str:
    """Toda guía dice cuándo se subió; las de novedad, además, cuándo se revisó (Matías, 16/12/2026)."""
    if not r.get("fecha"):
        return ""
    rev = r.get("revisada")
    t = f"Publicada el {fecha_larga(r['fecha'])}" + (f" · Revisada el {fecha_larga(rev)}" if rev and rev > r["fecha"] else "")
    nota = " · Es una novedad y puede cambiar" if r.get("novedad") else ""
    return f'<p style="margin:10px 0 14px;font-size:13px;line-height:1.45;color:#8a94a0">{t}{nota}</p>'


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
          "image": f"{url}portada.jpg", **({"datePublished": r["fecha"], "dateModified": r.get("revisada") or r["fecha"]} if r.get("fecha") else {}), "author": {"@type": "Person", "name": "Matías Braszka", "url": "https://www.instagram.com/mati_bsz/"}}
    if c and c.get("p1", {}).get("pasos"):
        ld["step"] = [{"@type": "HowToStep", "name": _sin_tags(p["t"]), "text": _sin_tags(p.get("p", ""))} for p in c["p1"]["pasos"]]
    extra = f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>'
    # mini portada: se entiende que la guía arranca acá mismo (sin botones de descarga ni de "ver la guía")
    portada = (f'<section class="mini"><div class="tipo">{e(r.get("tipo", "Guía gratis")).replace(" · PDF", "")} · {minutos} min de lectura</div>'
               f'<h1>{titulo_html}</h1>{_fechas(r)}<p class="bajada">{e(r["bajada"])}</p>'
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
    (RAIZ / "index.html").write_text(comillas(pag), "utf-8")
    (RAIZ / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                                      + "".join(f"<url><loc>{BASE}/{r['slug']}/</loc></url>" for r in rs) + "</urlset>", "utf-8")
    (RAIZ / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n", "utf-8")
