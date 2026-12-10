#!/usr/bin/env python3
# Genera paginas estaticas por plato con datos reales de la base (SEO),
# sitemap.xml y 404.html. Sin tocar el diseno de la app.
import json, unicodedata, re, html, collections, math, os

d = json.load(open('/tmp/all_dishes.json'))
rows = d['result'][0]['results']
HOY = "2026-12-10"
BASE = "https://antojo.macd.ie"

def norm(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if unicodedata.category(c) != 'Mn').strip()

def slug(s):
    s = norm(s)
    s = re.sub(r'[^a-z0-9]+', '-', s).strip('-')
    return s[:60]

# variante: sufijo "(9.5\")" etc. se separa del nombre base para agrupar y mostrarse junto al precio
VAR = re.compile(r'^(.*) \(([^)]{1,90})\)$')
def base_variant(nombre):
    m = VAR.match(nombre)
    if m:
        return m.group(1), m.group(2)
    return nombre, ''

# agrupar por plato base normalizado (variantes del mismo plato comparten pagina)
by_dish = collections.defaultdict(list)
for r in rows:
    b, v = base_variant(r['dish'])
    r['base'] = b
    r['variant'] = v
    by_dish[norm(b)].append(r)

# distancia al centro
def km(lat, lon):
    if not lat: return None
    la, lo = math.radians(lat), math.radians(lon)
    a = math.sin((la-math.radians(53.3498))/2)**2 + math.cos(la)*math.cos(math.radians(53.3498))*math.sin((lo-math.radians(-6.2603))/2)**2
    return 6371*2*math.asin(math.sqrt(a))

# candidatos: platos con >=2 locales o precio minimo razonable, excluir bebidas simples
SKIP = {'diet coke','coke zero','sparkling water','still water','espresso','americano','latte','cappuccino','flat white','tea','san pellegrino','7up','fanta','sprite','mineral water','soft drink','diet 7up','club orange'}
cands = []
for k, items in by_dish.items():
    if k in SKIP or len(k) < 4: continue
    if len(items) >= 2:
        cands.append((k, items))
cands.sort(key=lambda t: -len(t[1]))
cands = cands[:400]

os.makedirs('/tmp/antojo-dist/plato', exist_ok=True)
urls = []
esc = html.escape
for k, items in cands:
    name = items[0]['base']
    sl = slug(name)
    if not sl: continue
    items = sorted(items, key=lambda r: r['price'])
    cheapest = items[0]
    n = len(set((r['venue'], r['address'] or '') for r in items))
    cheapvar = f" ({cheapest['variant']})" if cheapest['variant'] else ""
    title = f"{name} en Dublín: precio en {n} locales | Antojo"
    desc = f"¿Dónde comer {name} en Dublín? Compara precios reales de {n} locales: desde €{cheapest['price']:.2f} en {cheapest['venue']}{cheapvar}. Cada precio con su variante, fuente y fecha de verificación."
    trs = []
    for r in items:
        dist = km(r['lat'], r['lon'])
        dists = f"{dist:.1f} km del centro" if dist is not None else ""
        var = f" ({esc(r['variant'])})" if r['variant'] else ""
        trs.append(f"<tr><td>{esc(r['venue'])}</td><td>{esc(r['base'])}{var}</td><td>€{r['price']:.2f}</td><td>{esc(r['address'] or '')} {dists}</td><td><a href=\"{esc(r['src'] or '')}\" rel=\"nofollow noopener\">fuente</a> ({esc(r['ch'] or '')}, {esc(r['chk'] or '')})</td></tr>")
    page = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{BASE}/plato/{sl}/">
<style>body{{font-family:system-ui,sans-serif;max-width:760px;margin:0 auto;padding:16px;color:#222}}table{{border-collapse:collapse;width:100%}}td,th{{border-bottom:1px solid #ddd;padding:6px 8px;text-align:left;font-size:14px}}a{{color:#0b5fff}}.twrap{{overflow-x:auto;-webkit-overflow-scrolling:touch;border:1px solid #ddd;border-radius:6px}}.hint{{display:none;font-size:13px;color:#555}}@media (max-width:640px){{.hint{{display:block}}td,th{{padding:5px 6px;font-size:13px}}}}</style>
</head>
<body>
<p><a href="{BASE}">← Antojo: busca por plato en el mapa</a></p>
<h1>{esc(name)} en Dublín</h1>
<p>{n} locales lo tienen en carta. Precio más bajo verificado: <strong>€{cheapest['price']:.2f} en {esc(cheapest['venue'])}{esc(cheapvar)}</strong>. Ojo: los tamaños y variantes figuran junto a cada precio y no son equivalentes entre sí. Cada precio lleva su fuente y fecha de verificación.</p>
<p class="hint">La tabla se desliza horizontalmente: fuente y fecha al final →</p>
<div class="twrap">
<table>
<tr><th>Local</th><th>Plato / variante</th><th>Precio</th><th>Zona</th><th>Fuente</th></tr>
{''.join(trs)}
</table>
</div>
<p>Datos de Antojo, piloto Dublín. Los precios pueden cambiar: cada fila muestra cuándo se verificó. <a href="{BASE}">Buscar en el mapa</a>.</p>
</body>
</html>"""
    os.makedirs(f'/tmp/antojo-dist/plato/{sl}', exist_ok=True)
    open(f'/tmp/antojo-dist/plato/{sl}/index.html', 'w').write(page)
    urls.append(f"{BASE}/plato/{sl}/")

# sitemap
sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
      f'<url><loc>{BASE}/</loc><lastmod>{HOY}</lastmod><priority>1.0</priority></url>']
for u in urls:
    sm.append(f'<url><loc>{u}</loc><lastmod>{HOY}</lastmod></url>')
sm.append('</urlset>')
open('/tmp/antojo-dist/sitemap.xml', 'w').write('\n'.join(sm))

# 404 real
open('/tmp/antojo-dist/404.html', 'w').write(f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Página no encontrada | Antojo</title></head>
<body><p>Esta página no existe. <a href="{BASE}">Volver a Antojo</a>.</p></body></html>""")

# robots.txt propio con sitemap (sustituye al gestionado de Cloudflare en Pages)
open('/tmp/antojo-dist/robots.txt', 'w').write(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")

print(len(urls), 'paginas de plato + sitemap + 404 + robots')
