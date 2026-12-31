"""Genera la copia del catálogo (data.json), una página por figura (/figura/...),
una por temática (/tema/...), el sitemap y la lista de temáticas del pie de index.html.
Se ejecuta cada noche con GitHub Actions."""
import json, os, re, shutil, unicodedata, urllib.request, datetime, html

BASE = 'https://cmc3dprints.es'
API = 'https://script.google.com/macros/s/AKfycbyD8AgTz_y3qyXMpKjv9TF9M-V41cLJAvK7jd0aK0VSWIICUCBz7adtmaTAbpbnnmtr/exec?nocache=1'
IG_DM = 'https://ig.me/m/cmc3dprints'
WP_PERFIL = 'https://es.wallapop.com/user/carlosm-7906695'
VINTED = 'https://www.vinted.es/member/81842887'

# ---------- datos ----------
try:
    with urllib.request.urlopen(API, timeout=90) as r:
        datos = json.load(r)
    if not isinstance(datos.get('figuras'), list) or len(datos['figuras']) < 50:
        raise ValueError('catálogo incompleto')
    json.dump(datos, open('data.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('Copia del catálogo actualizada')
except Exception as e:
    print('Uso la copia guardada:', e)
    datos = json.load(open('data.json', encoding='utf-8'))

figs = [f for f in datos['figuras'] if f.get('titulo') and not f.get('oculta')]


def slug(t):
    t = ''.join(c for c in unicodedata.normalize('NFD', str(t)) if not ('\u0300' <= c <= '\u036f')).lower()
    return re.sub(r'[^a-z0-9]+', '-', t).strip('-')


def nombre(t):
    t = re.sub(r'^(figuras?|busto)\s+(de\s+)?', '', str(t), flags=re.I)
    return re.sub(r'\s+-\s+', ' · ', t, count=1)


def url_fig(f):
    return f"/figura/{slug(nombre(f['titulo']))}-{f['id']}/"


def url_tema(t):
    return f"/tema/{slug(t)}/"


def mini(u, w=640):
    u = str(u or '')
    if 'lh3.googleusercontent.com/d/' in u and '=' not in u:
        return f'{u}=w{w}'
    if 'cdn.wallapop.com' in u and '?' not in u:
        return f'{u}?pictureSize=W{w}'
    return u


def euros(p):
    return '' if p is None or p == '' else f"{round(float(p), 2):g}".replace('.', ',') + ' €'


e = lambda s: html.escape(str(s or ''), quote=True)

CSS = """:root{--navy:#071a3a;--navy2:#0b2550;--ink:#e9f0ff;--muted:#9db0d6;--grad:linear-gradient(135deg,#0a9be0 0%,#1f5fd6 45%,#6a1fb0 100%);--card:#0e2a58;--line:rgba(157,176,214,.18)}
*{box-sizing:border-box}body{margin:0;font-family:Nunito,system-ui,sans-serif;color:var(--ink);background:var(--navy);line-height:1.5}
a{color:#7cc8ff}h1,h2,.fred{font-family:Fredoka,Nunito,sans-serif;line-height:1.15}
.top{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:12px 18px;border-bottom:1px solid var(--line);background:var(--navy2)}
.brand{display:flex;align-items:center;gap:10px;color:var(--ink);text-decoration:none;font:600 19px Fredoka,sans-serif}.brand img{width:46px;height:46px}
.wrap{max-width:1100px;margin:0 auto;padding:18px}
.migas{font-size:14px;color:var(--muted);margin:4px 0 14px}.migas a{color:var(--muted)}
.ficha{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);gap:26px;align-items:start}
.fotos img{width:100%;border-radius:18px;background:#fff;display:block;aspect-ratio:1;object-fit:contain}
.th{display:flex;gap:8px;margin-top:8px;flex-wrap:wrap}.th img{width:72px;height:72px;border-radius:10px;object-fit:cover;background:#fff;cursor:pointer;aspect-ratio:auto}
h1{font-size:clamp(26px,4vw,38px);margin:0 0 8px}.precio{font:700 32px Fredoka,sans-serif;margin:6px 0}
.datos{color:var(--muted);margin:0 0 14px}.tags{display:flex;gap:6px;flex-wrap:wrap;margin:10px 0}
.tag{border:1px solid var(--line);border-radius:999px;padding:4px 12px;color:var(--ink);text-decoration:none;font-size:14px}
.btns{display:flex;flex-direction:column;gap:10px;margin:18px 0}
.btn{display:flex;justify-content:center;align-items:center;gap:6px;border-radius:999px;padding:13px 18px;font:800 16px Nunito,sans-serif;text-decoration:none;color:#fff;border:0}
.b-ig{background:var(--grad)}.b-wp{background:#13c1ac}.b-vt{background:#007782}.b-gh{background:transparent;border:1px solid var(--line);color:var(--ink)}
.nota{font-size:14px;color:var(--muted)}
h2{font-size:24px;margin:34px 0 12px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(170px,1fr));gap:14px}
.card{background:var(--card);border:1px solid var(--line);border-radius:16px;overflow:hidden;text-decoration:none;color:var(--ink);display:block}
.card img{width:100%;aspect-ratio:1;object-fit:cover;background:#fff;display:block}.card div{padding:9px 11px;font-weight:800;font-size:15px}.card span{display:block;color:var(--muted);font-weight:600;font-size:14px}
.intro{color:var(--muted);max-width:760px}
footer{border-top:1px solid var(--line);margin-top:40px;padding:22px 18px;color:var(--muted);font-size:14px;text-align:center}
footer nav{display:flex;flex-wrap:wrap;gap:6px 12px;justify-content:center;margin:10px auto;max-width:1000px}footer nav a{color:var(--muted)}
/* Iconos oficiales App Store, para enlaces identificativos de las plataformas. */
.b-wp::before,footer a[href*="wallapop.com/"]::before,footer a[href*="vinted.es/"]::before{content:"";display:inline-block;width:23px;height:23px;flex:0 0 23px;border-radius:6px;vertical-align:middle;background-size:cover;background-position:center;background-repeat:no-repeat;box-shadow:0 0 0 1px rgba(255,255,255,.25)}
.b-wp::before,footer a[href*="wallapop.com/"]::before{background-image:url("data:image/webp;base64,UklGRmAEAABXRUJQVlA4IFQEAACQGACdASpIAEgAPikSh0IhoQqWAngMAUJYgC4aYHW/k/mz5MPYPc/D1/zv3AdqnxNf8j+TPAR/XTfAP5t/Nut29AD9pPS6/Zn4Mv2i9gD9dKPbj0/5GBAlXwzPyQ/UPsDFmrQO9CMPzZUo7pWvPOj9+fiKuaf7GZmty6b04+jOLaZFfpYdlWq4LiX2UJoZzEdD517VIHDLmDAl75ZNwXANVytPcHCaChbdIcZRZgtCvuRZ3rGcHRFfBsHYxXv1sNQKkntOiD3cuTYwkG0AAP734HEtf/C3Dyo/KzBOn/7l8/+3I//uXz3Lf3bZEtTNi2LBOWL9fXG9dL23E21yR+UWySolA/g/knz4mJ4CUmgfjyOvxL4k5CGxf20HaxgoUr0DbEhcP6Zne0hYs6r8qE1TnkwMZvIo+vDSaOVBeUlGZ3vCglRxyx9CIcvTpRjxSSDHuBaDE0BdK+TqMmZvs4L2SKE16VvZ9ysAeDqVKh5zoII77eoyd0Vi7Qbuznat1I1oUstDwYnkUL5/iWl82UlzS+Q17/8erwPkQ9nb+OWL9b84vY9PPVV8Wiq9Opi2RirEAxgxHw99pGzyYeST+Od3fnX+6wIdxN0xRKlzW5gBHPhkpNJMc9Az8qfynqNBMHh9bo30udV24bJdayPT9XPp1tFgOUMNQs3BuTPqlU8RBuvpKCPSIzDynrFog2rClnKZ/rO7feZp2E5amyyjJmN84yw87aO7+CWli8Ym8jrZJWeLAA64DQ+6R84e9VxlQfV4TchZWSBNejkwP422jzhsRnM6tF4+pREjchlm24fdoJ1033N6mCXAHBBbnRlKuOO8AArebTU3MuHIOLU6wrjtIG+f0rlrTU6nZyUxJJceJ0huB8bg6ohCv0J50B+vcuwN9x/x4VcNzNHCH/+lNCmZY5/8yIcJe6Nt/25SKrQRCnh1c/brNyd6LMzD8LGcazD+Kon/c0eckXkDVbK8JfaMOmJCtayOhr3hSaRQaNJTimB73Lh/rn97BvBbx//x6qpeTJ/Q0HHhX4ScVa0kfTBTGnfa6UeJpPHIa0UkI1Bpit2MdHSo44mUBTARqQtQtUvhOykW4HOsaeZY/ONLFQPAIrkUyo10OiWa4aVQMW+PMdKIWZtHYhGzUAV//36VP4969gEZkDXIC0SLUlGQQTcU7G1sY3tnKQV9/HQavvM6CEqaEAICxOnWNKSLrL0ddmrN97aWNSX3292an7k0UKan/AagAkULa3ZkIr+9uvaXZv5wOMOerx+O+2I8vdPoCCRAm+Y7UT7ikDGpOhGQddcnQ0s/icuqB22Cud3HpOgZj/9xBukhkq5/HrxEpWD5CbeZxDZpS2FV5KKutWDOSHJd8v32ORlJlisnxhrV4W7EInSbp/VMA1+bX0klKSal3uPKyronbUOZO747p8pWBXi5qK61H71h8bfjqjyNeyzblGwIb7YduvoyWwRcuhQ5UXGzFAAA")}
footer a[href*="vinted.es/"]::before{background-image:url("data:image/webp;base64,UklGRrgDAABXRUJQVlA4IKwDAACwFQCdASpIAEgAPikSh0KhoQrlVmAMAUJQBlsCilH2Z+z5YP71+FcM1/LfYxwAHPx8wHkzeoz9M/9h7Lv9J6xr0Cv1u9Nj2aqzVwkGUieeflPokbZivM/Qi/xX5K68b/Qfcd8U3+t5wvoT/Ueq7/uRxjZwHeevH+ezUqATBsVOvSpE3+SUg0UrQcJD/j4iyXhtV/nPc4eI1Irh6BBurPnDRKCmLDiShMrx6p/UqU0wlFsxdztyAAD+96h9WW5j/9CT+hJ8el3/+gEf0Aj+djeczv+/yf/mn/8+3gYCSsQDL0pm+NzjrGJHZ/cENNGeH57+FRrcl1i+fRfbPxFh/d41O752G5Ajj1FQysGC0Y8SKOQ83HfQOIihuA1QxhC6mbm/pcAO7sPUrgdV+5Efy+Y+bJkRVvIGG6EX4nTjl77HNnEMGAnwW5433ZimWI2wwt69IkJpWn9I75Cz5NlrBkXSY9HaFVOcAHhZcviNWdktET4kJH0WaOBbXwFFF9VTe7/aDcVt8d1OL9KKcv5952dPvkLCsYKSfs0nA1vj/IqeP/Et8Ra+SN1UFps58WJ52deUdSUXcrx6yf7fZDP767CL+p5ns23i+neMRvPv4nW8UQOw6PTTrX2ehhH9MEz9sVdLNFPcxZuyBkifBWrbV49gRoHS5U2HITXeqqxpPV5STdJciA+3aL57CynPZCIJzT9lwMkkVlQx8PZNNwZnIxgkd+nOdfeGZM8FuSL9IUoELbNozQMZ0EoZPH3qmXL5eRpPfQIQpH0ZAuUQvRjMZ7Hm/5wIVjIAxgUZFTq9gl1F4pq3Eqha7aiV0mW5/kDMr+hyEO2mfE911MqPPrFdXVVohtAbZyLBgG02687xW0Qd9S4QP2jDHK0V8nBgDg5qP8ikneE/WVyYq0dJ3NGzlT+1dzicNwWHqZ5v+0hyFxzUnF8do/zzHkPN4GadqHb1XCv5vzqUaBzUvOgGtMQnHHkJIHQNO1y7U3/K0gHpH8XgWB/nrm/bayuK/Y2uIl9nnEbaw1QT/bCCCBAb7J+Pklj3/KRiMu7DsZROSCcRm3oEIojrQ3eJdHpT/n1sdvRemmQepBk0gK/y1l5tSOL2XBfzCDDCoeBeBRtWo+PiB4EjJ/Ui4FJvtZzJH2BumJyzrGiolEtiXcU0NYa/+jg2OIMAHEnEim/MPL32VPvL9f8ZdE2jeg/8MAQAAk9Mrwekled7cYB7lZZ0OLZdfX5H0bpSTq/gDHM0xsTwAAAA")}
footer a[href*="wallapop.com/"],footer a[href*="vinted.es/"]{display:inline-flex;align-items:center;gap:6px;vertical-align:middle;white-space:nowrap}

@media(max-width:760px){.ficha{grid-template-columns:minmax(0,1fr)}.fotos img#foto{max-height:58vh}.top .ocultar{display:none}.wrap{padding:14px}}"""

temas = {}
for f in figs:
    for t in f.get('tematicas') or []:
        temas.setdefault(t, []).append(f)
temas_ord = sorted(temas, key=lambda t: (t == 'Otros', -len(temas[t]), t))


def nav_temas():
    return '<nav aria-label="Temáticas">' + ''.join(
        f'<a href="{url_tema(t)}">{e(t)}</a>' for t in temas_ord if t != 'Otros') + '</nav>'


def pagina(titulo, desc, canon, imagen, cuerpo, ld, og_tipo='website'):
    lds = ''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in ld)
    return f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(titulo)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{BASE}{canon}">
<meta property="og:site_name" content="CMC 3D Prints"><meta property="og:type" content="{og_tipo}"><meta property="og:title" content="{e(titulo)}">
<meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{BASE}{canon}"><meta property="og:image" content="{e(imagen)}">
<meta property="og:locale" content="es_ES"><meta name="twitter:card" content="summary_large_image"><meta name="theme-color" content="#071a3a">
<link rel="icon" href="/logo.png"><link rel="preconnect" href="https://lh3.googleusercontent.com">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fredoka:wght@600&family=Nunito:wght@600;800&display=swap" rel="stylesheet">
<style>{CSS}</style>{lds}
<script async data-goatcounter="https://cmc3dprints.goatcounter.com/count" src="https://gc.zgo.at/count.js"></script>
</head><body>
<header class="top"><a class="brand" href="/"><img src="/logo.png" alt="" width="46" height="46">CMC 3D Prints</a>
<a class="btn b-gh" href="/">Ver catálogo</a></header>
<main class="wrap">{cuerpo}</main>
<footer><b class="fred" style="color:var(--ink)">CMC 3D Prints</b> · Figuras impresas en 3D a color y montadas a mano, por encargo.
{nav_temas()}
<p><a href="{WP_PERFIL}" rel="noopener">Wallapop</a> · <a href="{VINTED}" rel="noopener">Vinted</a> · <a href="https://www.instagram.com/cmc3dprints/" rel="noopener">Instagram</a></p>
<p>Todas las figuras son fan art hecho a mano. No son productos oficiales ni tienen relación con los propietarios de los personajes.</p></footer>
</body></html>"""


def tarjeta(f):
    return (f'<a class="card" href="{url_fig(f)}"><img src="{e(mini(f.get("foto"), 320))}" alt="{e(nombre(f["titulo"]))}" '
            f'loading="lazy" width="320" height="320"><div>{e(nombre(f["titulo"]))}<span>{e(euros(f.get("precio")))}</span></div></a>')


def disponibilidad(f):
    return 'https://schema.org/OutOfStock' if 'agotad' in str(f.get('etiqueta', '')).lower() else 'https://schema.org/PreOrder'


# ---------- limpiar y generar ----------
for carpeta in ('figura', 'tema'):
    shutil.rmtree(carpeta, ignore_errors=True)

for f in figs:
    n = nombre(f['titulo'])
    fotos = [u for u in (f.get('fotos') or [f.get('foto')]) if u] or ['/logo.png']
    ts = f.get('tematicas') or []
    desc_base = f.get('descripcion') or f'Figura impresa en 3D de {n}.'
    desc = f"{desc_base} {f.get('medida') + '. ' if f.get('medida') else ''}{euros(f.get('precio')) + '. ' if f.get('precio') not in (None, '') else ''}A color y montada a mano, por encargo."
    rel = []
    for t in ts:
        rel += [x for x in temas.get(t, []) if x is not f and x not in rel]
    rel = rel[:8]
    msg = urllib.request.quote(f'Hola, me interesa la figura {n} ({BASE}{url_fig(f)})')
    datos_txt = ' · '.join(x for x in [f.get('medida') and f'Medida: {f["medida"]}', 'Impresa en 3D a color', 'Montada y acabada a mano'] if x)
    thumbs = ''.join(f'<img src="{e(mini(u, 160))}" data-big="{e(mini(u, 900))}" alt="{e(n)}, foto {i+1}" width="72" height="72" loading="lazy">'
                     for i, u in enumerate(fotos)) if len(fotos) > 1 else ''
    botones = f'<a class="btn b-ig" href="{IG_DM}?text={msg}" rel="noopener">Pedir por Instagram</a>'
    if f.get('enlace'):
        botones += f'<a class="btn b-wp" href="{e(f["enlace"])}" rel="noopener">Ver en Wallapop</a>'
    botones += f'<a class="btn b-gh" href="/#figura-{f["id"]}">Ver en el catálogo</a>'
    cuerpo = f"""<nav class="migas"><a href="/">Catálogo</a>{''.join(f' › <a href="{url_tema(t)}">{e(t)}</a>' for t in ts[:1])} › {e(n)}</nav>
<article class="ficha"><div class="fotos"><img id="foto" src="{e(mini(fotos[0], 900))}" srcset="{e(mini(fotos[0], 600))} 600w, {e(mini(fotos[0], 900))} 900w" sizes="(max-width:760px) 100vw, 560px" alt="Figura de {e(n)} impresa en 3D" width="900" height="900" fetchpriority="high">
<div class="th">{thumbs}</div></div>
<div><h1>{e(n)}</h1><div class="precio">{e(euros(f.get('precio')))}</div><p class="datos">{e(datos_txt)}</p>
<p>{e(desc_base)}</p><div class="tags">{''.join(f'<a class="tag" href="{url_tema(t)}">{e(t)}</a>' for t in ts)}</div>
<div class="btns">{botones}</div>
{'<p class="nota"><b>⏳ Próximamente:</b> esta figura aún no tiene foto real. Ya puedes encargarla al precio indicado.</p>' if 'proxim' in unicodedata.normalize('NFD', str(f.get('etiqueta',''))).encode('ascii','ignore').decode().lower() else ''}
<p class="nota">Se hace por encargo. Envío por InPost. Escríbenos para colores, tamaño o cualquier duda.</p></div></article>
{'<h2>También te puede gustar</h2><div class="grid">' + ''.join(tarjeta(x) for x in rel) + '</div>' if rel else ''}
<script>document.querySelector('.th')&&document.querySelector('.th').addEventListener('click',function(e){{var i=e.target.closest('img');if(i){{var f=document.getElementById('foto');f.removeAttribute('srcset');f.src=i.dataset.big;}}}});</script>"""
    producto = {'@context': 'https://schema.org', '@type': 'Product', 'name': n, 'description': desc,
                'image': [mini(u, 900) for u in fotos[:4]], 'url': BASE + url_fig(f), 'sku': f'CMC-{f["id"]}',
                'brand': {'@type': 'Brand', 'name': 'CMC 3D Prints'}, 'category': ', '.join(ts)}
    if f.get('precio') not in (None, ''):
        producto['offers'] = {'@type': 'Offer', 'price': f'{float(f["precio"]):.2f}', 'priceCurrency': 'EUR',
                              'availability': disponibilidad(f), 'itemCondition': 'https://schema.org/NewCondition',
                              'url': BASE + url_fig(f), 'seller': {'@type': 'Organization', 'name': 'CMC 3D Prints'}}
    migas = {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement':
             [{'@type': 'ListItem', 'position': 1, 'name': 'Catálogo', 'item': BASE + '/'}] +
             ([{'@type': 'ListItem', 'position': 2, 'name': ts[0], 'item': BASE + url_tema(ts[0])}] if ts else []) +
             [{'@type': 'ListItem', 'position': 3 if ts else 2, 'name': n, 'item': BASE + url_fig(f)}]}
    titulo = f'{n} · Figura impresa en 3D' + (f' · {euros(f.get("precio"))}' if f.get('precio') not in (None, '') else '') + ' | CMC 3D Prints'
    ruta = url_fig(f).strip('/')
    os.makedirs(ruta, exist_ok=True)
    open(f'{ruta}/index.html', 'w', encoding='utf-8').write(
        pagina(titulo, desc, url_fig(f), mini(fotos[0], 1200), cuerpo, [producto, migas], 'product'))

for t in temas_ord:
    lista = sorted(temas[t], key=lambda f: -int(f['id']))
    precios = [float(f['precio']) for f in lista if f.get('precio') not in (None, '')]
    desde = f' desde {euros(min(precios))}' if precios else ''
    titulo = f'Figuras de {t} impresas en 3D | CMC 3D Prints'
    desc = f'{len(lista)} figuras de {t} impresas en 3D a color y montadas a mano{desde}. Por encargo, con envío por InPost.'
    otros = [x for x in temas_ord if x != t and x != 'Otros']
    cuerpo = f"""<nav class="migas"><a href="/">Catálogo</a> › {e(t)}</nav>
<h1>Figuras de {e(t)} impresas en 3D</h1>
<p class="intro">{len(lista)} {'figura' if len(lista) == 1 else 'figuras'} de {e(t)} impresas en 3D a color y montadas a mano{e(desde)}.
Todas se hacen por encargo: elige la que te guste y pídela por Instagram o Wallapop. Envío por InPost.</p>
<div class="grid">{''.join(tarjeta(f) for f in lista)}</div>
<div class="btns" style="max-width:420px"><a class="btn b-ig" href="{IG_DM}" rel="noopener">¿Quieres otra de {e(t)}? Pídela por Instagram</a></div>
<h2>Otras temáticas</h2><div class="tags">{''.join(f'<a class="tag" href="{url_tema(x)}">{e(x)}</a>' for x in otros)}</div>"""
    lst = {'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': f'Figuras de {t} impresas en 3D', 'url': BASE + url_tema(t),
           'mainEntity': {'@type': 'ItemList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'url': BASE + url_fig(f), 'name': nombre(f['titulo'])} for i, f in enumerate(lista)]}}
    ruta = url_tema(t).strip('/')
    os.makedirs(ruta, exist_ok=True)
    img = mini(lista[0].get('foto'), 1200) if lista[0].get('foto') else BASE + '/logo.png'
    open(f'{ruta}/index.html', 'w', encoding='utf-8').write(pagina(titulo, desc, url_tema(t), img, cuerpo, [lst]))

# ---------- sitemap ----------
hoy = datetime.date.today().isoformat()
urls = [('/', '1.0')] + [(url_tema(t), '0.8') for t in temas_ord] + [(url_fig(f), '0.7') for f in figs]
xml = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
xml += [f'  <url><loc>{BASE}{u}</loc><lastmod>{hoy}</lastmod><priority>{p}</priority></url>' for u, p in urls]
xml.append('</urlset>')
open('sitemap.xml', 'w', encoding='utf-8').write('\n'.join(xml) + '\n')

# ---------- temáticas en el pie de la portada (enlaces que Google ve sin JavaScript) ----------
ix = open('index.html', encoding='utf-8').read()
bloque = '<!--TEMAS-->' + nav_temas() + '<!--/TEMAS-->'
ix2 = re.sub(r'<!--TEMAS-->.*?<!--/TEMAS-->', lambda m: bloque, ix, flags=re.S)
if ix2 != ix:
    open('index.html', 'w', encoding='utf-8').write(ix2)
print(len(figs), 'figuras,', len(temas_ord), 'temáticas,', len(urls), 'URLs en el sitemap')
