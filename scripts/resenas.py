"""Descarga las valoraciones públicas de Wallapop de CMC 3D Prints y genera resenas.json.
Si Wallapop no responde, deja el archivo anterior tal cual."""
import json, urllib.request, sys, time
UID = '8ejk1ygvqzxm'
BASE = f'https://api.wallapop.com/api/v3/users/{UID}'
H = {'X-DeviceOS': '0', 'User-Agent': 'Mozilla/5.0 (cmc3dprints.es)', 'Accept': 'application/json'}

def get(url):
    req = urllib.request.Request(url, headers=H)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r), r.headers.get('X-NextPage')

try:
    stats, _ = get(BASE + '/stats')
    revs, nxt, n = [], '0', 0
    while nxt is not None and n < 8:
        page, nxt = get(BASE + '/reviews' + (f'?init={nxt}' if nxt != '0' else ''))
        revs += page; n += 1; time.sleep(0.5)
except Exception as e:
    print('Wallapop no responde, se mantiene resenas.json:', e)
    sys.exit(0)

cont = {c['type']: c['value'] for c in stats.get('counters', [])}
out = {
    'actualizado': time.strftime('%Y-%m-%d'),
    'media': stats.get('rating_average'),
    'valoraciones': cont.get('reviews'),
    'ventas': cont.get('sells'),
    'perfil': 'https://es.wallapop.com/user/carlosm-7906695',
    'resenas': [],
}
for r in revs:
    rv, it, us = r.get('review', {}), r.get('item', {}), r.get('user', {})
    com = (rv.get('comments') or '').strip()
    # Solo valoraciones como vendedor, de 5 estrellas, con comentario útil y sobre figuras impresas en 3D
    if r.get('type') != 'sell' or (rv.get('rating_over_five') or 0) < 5 or len(com) < 18:
        continue
    titulo = it.get('title') or ''
    if not any(p in titulo.lower() for p in ('figura', 'impres', '3d', 'pokeball', 'cuadro', 'expositor')):
        continue
    out['resenas'].append({'nombre': us.get('micro_name') or 'Comprador', 'texto': com[:400],
                           'figura': titulo, 'fecha': rv.get('date')})
out['resenas'] = out['resenas'][:24]
json.dump(out, open('resenas.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(revs), 'valoraciones leídas,', len(out['resenas']), 'publicadas · media', out['media'], '·', out['valoraciones'], 'valoraciones')
