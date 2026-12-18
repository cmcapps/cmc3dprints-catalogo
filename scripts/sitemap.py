"""Genera sitemap.xml con la portada y una URL por figura visible (?figura=ID)."""
import json, urllib.request, datetime
API = 'https://script.google.com/macros/s/AKfycbyD8AgTz_y3qyXMpKjv9TF9M-V41cLJAvK7jd0aK0VSWIICUCBz7adtmaTAbpbnnmtr/exec?nocache=1'
try:
    with urllib.request.urlopen(API, timeout=60) as r:
        datos = json.load(r)
except Exception:
    datos = json.load(open('data.json', encoding='utf-8'))
hoy = datetime.date.today().isoformat()
urls = [('https://cmc3dprints.es/', '1.0')]
urls += [(f"https://cmc3dprints.es/?figura={f['id']}", '0.7') for f in datos['figuras'] if f.get('titulo') and not f.get('oculta')]
xml = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
xml += [f'  <url><loc>{u.replace("&", "&amp;")}</loc><lastmod>{hoy}</lastmod><priority>{p}</priority></url>' for u, p in urls]
xml.append('</urlset>')
open('sitemap.xml', 'w', encoding='utf-8').write('\n'.join(xml) + '\n')
print(len(urls), 'URLs')
