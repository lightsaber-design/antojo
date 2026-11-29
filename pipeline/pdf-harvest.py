#!/usr/bin/env python3
# Cosecha cartas en PDF con extraccion column-aware (pdftotext -bbox-layout).
# NUNCA usar pdftotext plano/-layout sobre menus a dos columnas: mezcla las
# columnas en una linea y atribuye el precio de un plato al vecino.
# Aqui cada <block> del XHTML es una columna/region; solo unimos palabras
# dentro de la misma linea del mismo bloque.
# Reglas Antojo: cada precio con variante etiquetada solo si la carta la da;
# dos precios sin etiqueta -> ambas filas con ambiguedad explicita;
# clases de basura filtradas (extras, salsas<=4.5, avisos, ofertas, refrescos).
import json, re, subprocess, sys, urllib.request, xml.etree.ElementTree as ET

HOY = "2026-11-29"
NS = "{http://www.w3.org/1999/xhtml}"

def norm(s):
    import unicodedata
    return ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if unicodedata.category(c) != 'Mn').strip()

def is_junk(name, price):
    n = norm(name)
    if len(n) < 3: return True
    junk_words = ['extra', 'suplement', 'supplement', 'add on', 'addon']
    if any(w in n for w in junk_words): return True
    sauces = ['salsa', 'sauce', 'dip', 'ketchup', 'mayonesa', 'mayonnaise', 'alioli', 'aioli']
    if any(w in n for w in sauces) and price <= 4.5: return True
    if price <= 2.0 and len(n.split()) <= 3 and any(w in n for w in ['sauce','salsa','dip','wasabi','jengibre','ginger','gari']): return True
    if 'available' in n or 'opciones' in n or 'options' in n or 'choice of' in n or 'ask your' in n: return True
    deals = ['lunch special', 'early bird', 'mid week', 'midweek', 'deal', 'offer', 'oferta', 'menu del dia', 'set menu', 'combo']
    if any(w in n for w in deals): return True
    drinks = ['coke', 'coca-cola', 'pepsi', 'fanta', 'sprite', '7up', 'club orange', 'mineral water', 'sparkling water', 'still water', 'soft drink', 'san pellegrino', 'espresso', 'americano', 'cappuccino', 'latte', 'flat white', 'tea ']
    if any(n.startswith(d) or n == d.strip() for d in drinks): return True
    return False

SIZE_RE = re.compile(r'(\d{1,2}(?:[.,]5)?)\s*["”″]\s*')
PRICE_RE = re.compile(r'€\s?(\d{1,3}[.,]\d{1,2})|(\d{1,3}[.,]\d{1,2})\s?€')

def collapse_spaced_digits(t):
    # "1 4 . 0 0" -> "14.00"; varias pasadas por si quedan pares
    for _ in range(4):
        t2 = re.sub(r'(?<=[€\d.,])\s+(?=[\d.,])', '', t)
        if t2 == t: break
        t = t2
    return t

def name_ok(name):
    if not name or len(name) < 3 or len(name) > 60: return False
    if re.search(r'\d', name) and not re.search(r'\d+\s*["”″]', name): return False
    if is_junk(name, 10): return False
    return True

def rows_for(name, prices):
    # prices: [(size|None, p)] ya validados; emite filas con las reglas de variante
    name = re.sub(r'\([\d\s,;\-wa-zA-Z]*\)\s*$', '', name).strip()
    if not name_ok(name): return []
    if len(prices) == 1:
        size, p = prices[0]
        if is_junk(name, p): return []
        nm = f'{name} ({size}")' if size else name
        return [{'name': nm, 'price': p}]
    rows = []
    vals = ', '.join(f'€{p:.2f}' for _, p in prices)
    for idx, (size, p) in enumerate(prices):
        if is_junk(name, p): continue
        if size:
            nm = f'{name} ({size}")'
        else:
            pos = 'primer' if idx == 0 else ('segundo' if idx == 1 else f'{idx+1}er')
            nm = f'{name} (variante/tamaño no especificado: la carta lista {len(prices)} precios, {vals}; este es el {pos})'
        if len(nm) > 90: continue
        rows.append({'name': nm, 'price': p})
    return rows

def parse_prices(text):
    # extrae [(size|None, precio)] de una linea con digitos ya colapsados
    QUOTES = '["“”″\'´`]'
    combined = re.compile(r'(?:(\d{1,2}(?:[.,]5)?)\s*' + QUOTES + r')?\s*€\s?(\d{1,3}[.,]\d{2})|(?:(\d{1,2}(?:[.,]5)?)\s*' + QUOTES + r')?\s*(\d{1,3}[.,]\d{2})\s*€')
    out = []
    for m in combined.finditer(text):
        size = m.group(1) or m.group(3)
        val = m.group(2) or m.group(4)
        try: p = float(val.replace(',', '.'))
        except: continue
        if 1.5 <= p <= 80:
            out.append((m.start(), size, p))
    return out

def parse_line(words):
    # words: [(xmin, text)] ya ordenados por x.
    # -> ('rows', [filas]) si la linea tiene nombre+precio,
    #    ('name', texto) si es linea solo de nombre,
    #    ('prices', [precios]) si es linea solo de precios,
    #    ('skip', None) en otro caso
    text = ' '.join(w for _, w in words)
    text = collapse_spaced_digits(text)
    text = re.sub(r'\s+', ' ', text).strip()
    if not text: return ('skip', None)
    found = parse_prices(text)
    if not found:
        cand = re.sub(r'\s+', ' ', text).strip(' ·-–—:|')
        return ('name', cand) if name_ok(cand) else ('skip', None)
    name = text[:found[0][0]].strip(' ·-–—:|\t')
    name = re.sub(r'\s+', ' ', name).strip()
    prices = [(s, p) for _, s, p in found]
    if name_ok(name):
        return ('rows', rows_for(name, prices))
    return ('prices', prices)

def extract_pdf(path):
    subprocess.run(['pdftotext', '-bbox-layout', path, '/tmp/_pdf_bbox.html'], check=True, capture_output=True)
    tree = ET.parse('/tmp/_pdf_bbox.html')
    root = tree.getroot()
    seen = {}
    rows = []
    # Emparejado GEOMETRICO, no por bloques: los PDF de Illustrator fragmentan
    # cada texto en su propio bloque (nombre en un bloque, precio en el siguiente).
    # Un precio sin nombre se asigna al nombre mas reciente de la misma columna
    # (x cercano) y verticalmente proximo (<70px). Varios precios seguidos son
    # variantes del mismo plato.
    pending = None  # {'name': str, 'x': float, 'y': float, 'prices': []}
    def flush():
        nonlocal pending
        if pending and pending['prices']:
            for r in rows_for(pending['name'], pending['prices']):
                k = norm(r['name'])
                if k in seen: continue
                seen[k] = 1
                rows.append(r)
        pending = None
    for page in root.iter(NS + 'page'):
        flush()
        for line in page.iter(NS + 'line'):
            words = []
            for w in line.iter(NS + 'word'):
                t = (w.text or '').strip()
                if not t: continue
                words.append((float(w.get('xMin', '0')), t))
            if not words: continue
            words.sort()
            lx = float(line.get('xMin', '0')); ly = float(line.get('yMin', '0'))
            kind, payload = parse_line(words)
            if kind == 'rows':
                flush()
                for r in payload:
                    k = norm(r['name'])
                    if k in seen: continue
                    seen[k] = 1
                    rows.append(r)
            elif kind == 'name':
                flush()
                pending = {'name': payload, 'x': lx, 'y': ly, 'prices': []}
            elif kind == 'prices':
                if pending and abs(lx - pending['x']) < 170 and 0 <= ly - pending['y'] < 70:
                    pending['prices'].extend(payload)
                    pending['y'] = ly  # permite variantes en lineas consecutivas
                else:
                    flush()
        flush()
    return rows

def main():
    venues = json.load(open(sys.argv[1]))
    results = []
    for v in venues:
        rec = {'venue_id': v['id'], 'name': v['name'], 'menu_url': v['menu_url'], 'dishes': [], 'status': ''}
        try:
            req = urllib.request.Request(v['menu_url'], headers={'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AntojoBot/1.0'})
            data = urllib.request.urlopen(req, timeout=25).read()
            open('/tmp/_menu.pdf', 'wb').write(data)
            rec['dishes'] = extract_pdf('/tmp/_menu.pdf')
            rec['status'] = f"ok {len(rec['dishes'])}"
        except Exception as e:
            rec['status'] = 'error ' + str(e)[:80]
        results.append(rec)
        print(v['name'], '->', rec['status'], file=sys.stderr)
    json.dump({'hoy': HOY, 'results': results}, open(sys.argv[2], 'w'), ensure_ascii=False, indent=1)

if __name__ == '__main__':
    main()
