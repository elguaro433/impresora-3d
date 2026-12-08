# Printables (la web de Prusa): segunda fuente de modelos, desde el 07/12/2026.
# Deja buscar y bajar los modelos gratis sin cuenta (su API GraphQL pública, la misma que usa su web).
# Trae, por cada tema de thingiverse.TEMAS, los más populares publicados desde 2024 (lo actual y bonito).
#   python printables.py 25           → hasta 25 por tema
# Cada modelo va a biblioteca/printables/<id> <nombre>/ con sus archivos, fotos/ e info.json (como Thingiverse).
# Los de pago, «premium» o para adultos no se traen. Entre peticiones espera un poco para no molestar.
import json, os, sys, time, urllib.request, urllib.error
import thingiverse as tv

AQUI = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(AQUI, 'biblioteca', 'printables')
API = 'https://api.printables.com/graphql/'
MEDIA = 'https://media.printables.com/'
DESDE = '2024-01-01'
MAX_FOTOS = 8
_ultima = [0.0]

def _pausa(s=1.5):
    espera = s - (time.time() - _ultima[0])
    if espera > 0: time.sleep(espera)
    _ultima[0] = time.time()

def gql(q, v=None):
    for intento in range(6):
        _pausa()
        req = urllib.request.Request(API, json.dumps({'query': q, 'variables': v or {}}).encode(),
                                     {'Content-Type': 'application/json', 'User-Agent': 'Biblioteca3D/1.0'})
        try:
            r = json.loads(urllib.request.urlopen(req, timeout=120).read())
            if r.get('errors') and not r.get('data'): raise RuntimeError(r['errors'][0].get('message'))
            return r['data']
        except urllib.error.HTTPError as e:
            if e.code in (429, 502, 503): time.sleep(30 * (intento + 1)); continue
            raise
    raise RuntimeError('Printables no responde; prueba en un rato')

def bajar(url):
    for intento in range(5):
        _pausa(1)
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Biblioteca3D/1.0'}), timeout=300).read()
        except urllib.error.HTTPError as e:
            if e.code in (429, 502, 503): time.sleep(30 * (intento + 1)); continue
            raise

def bajados():
    os.makedirs(DEST, exist_ok=True)
    return {m.split(' ')[0]: os.path.join(DEST, m) for m in os.listdir(DEST)
            if os.path.exists(os.path.join(DEST, m, 'info.json'))}

CAMPOS = 'id name slug likesCount downloadCount datePublished price premium nsfw category{path{name}} tags{name}'

def buscar(q, n=100):
    return gql('query($q: String!, $n: Int){ r: searchPrints2(query:$q, limit:$n){ items{ %s } } }' % CAMPOS, {'q': q, 'n': n})['r']['items']

def traer(h, tema):
    pid = str(h['id'])
    if pid in bajados(): return bajados()[pid]
    p = gql('query($id: ID!){ p: print(id:$id){ id name slug summary description license{name} user{publicUsername} '
            'images{filePath} stls{id name fileSize} } }', {'id': pid})['p']
    fs = [f for f in p.get('stls') or [] if f['name'].lower().endswith(tv.MODELOS) and (f.get('fileSize') or 0) <= tv.MAX_MB * 1e6]
    if not fs: return None
    carpeta = os.path.join(DEST, tv.limpio('%s %s' % (pid, p['name'])))
    os.makedirs(carpeta, exist_ok=True)
    for f in fs[:tv.MAX_ARCHIVOS]:
        destino = os.path.join(carpeta, tv.limpio(f['name']))
        if not tv.falta(destino): continue
        d = gql('mutation($id: ID!, $mid: ID!){ g: getDownloadLink(id:$id, printId:$mid, fileType: stl, source: model_detail){ ok output{link} } }',
                {'id': f['id'], 'mid': pid})['g']
        if not d or not d.get('ok'): continue
        datos = bajar(d['output']['link'])
        if not datos: continue
        with open(destino + '.parte', 'wb') as s: s.write(datos)
        os.replace(destino + '.parte', destino)
    # Fotos: las pone el autor, la primera suele ser la buena (foto de verdad del objeto)
    dest = os.path.join(carpeta, 'fotos'); os.makedirs(dest, exist_ok=True)
    fotos = []
    for im in p.get('images') or []:
        if len(fotos) >= MAX_FOTOS: break
        fp = im.get('filePath') or ''
        if not fp.lower().endswith(('.jpg', '.jpeg', '.png', '.webp')): continue
        nombre = '%02d.jpg' % len(fotos)
        try:
            datos = bajar(MEDIA + fp)
            from PIL import Image
            import io
            Image.open(io.BytesIO(datos)).convert('RGB').save(os.path.join(dest, nombre), quality=88)
            fotos.append('fotos/' + nombre)
        except Exception as e:
            print('   foto que no vale:', fp[-40:], e, flush=True)
    from descripciones import texto_limpio
    json.dump({'id': pid, 'nombre': p['name'], 'autor': (p.get('user') or {}).get('publicUsername', ''),
               'licencia': (p.get('license') or {}).get('name', ''),
               'enlace': 'https://www.printables.com/model/%s-%s' % (pid, p.get('slug', '')), 'tema': tema,
               'fecha': (h.get('datePublished') or '')[:10], 'megusta': h.get('likesCount') or 0,
               'descargas': h.get('downloadCount') or 0, 'archivos': len(fs),
               'categorias': [c['name'] for c in (h.get('category') or {}).get('path') or []],
               'etiquetas': [t['name'] for t in h.get('tags') or []],
               'descripcion': texto_limpio((p.get('summary') or '') + '\n' + (p.get('description') or ''))[:2500],
               'fotos': fotos, 'portada': fotos[0] if fotos else ''},
              open(os.path.join(carpeta, 'info.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return carpeta

def ronda(por_tema):
    q = os.path.join(DEST, 'quitados.txt')
    vistos = set(bajados()) | (set(open(q).read().split()) if os.path.exists(q) else set())
    for tema, palabras in tv.TEMAS.items():
        cand = {}
        for pal in palabras:
            try: hits = buscar(pal)
            except Exception as e: print('  búsqueda falló:', pal, e, flush=True); continue
            for h in hits:
                if h.get('price') or h.get('premium') or h.get('nsfw'): continue
                if (h.get('datePublished') or '') < DESDE or (h.get('likesCount') or 0) < 50: continue
                cand[str(h['id'])] = h
        hechos = sum(1 for c in bajados().values() if json.load(open(os.path.join(c, 'info.json'), encoding='utf-8')).get('tema') == tema)
        print('== %s: %d candidatos, ya hay %d' % (tema, len(cand), hechos), flush=True)
        for h in sorted(cand.values(), key=lambda h: -(h.get('likesCount') or 0)):
            if hechos >= por_tema: break
            pid = str(h['id'])
            if pid in vistos: continue
            vistos.add(pid)
            cats = [c['name'] for c in (h.get('category') or {}).get('path') or []]
            real = tv.tema_de(h['name'], cats, [t['name'] for t in h.get('tags') or []], tema)
            if real != tema:
                print('  no es de este tema (%s): %s' % (real, h['name']), flush=True); continue
            try:
                if traer(h, tema): hechos += 1; print('  [%d/%d] %s' % (hechos, por_tema, h['name']), flush=True)
                else: print('  sin archivos útiles:', h['name'], flush=True)
            except Exception as e:
                print('  FALLO', pid, h.get('name'), e, flush=True)

ORDEN_TENDENCIAS = [('-likes_count_7_days', 'lo que más gusta esta semana'), ('-likes_count_30_days', 'lo que más gusta este mes'),
                    ('-makes_count_30_days', 'lo que más gente imprime este mes'), ('-download_count_30_days', 'lo más bajado este mes')]

def tendencias(total, desde='2025-06-01'):
    """Lo más actual de Printables (sin buscar por palabras): lo que más gusta, se imprime y se baja estas semanas.
    Se reparte entre los 4 rankings; solo modelos publicados desde «desde», gratis y no para adultos."""
    q = os.path.join(DEST, 'quitados.txt')
    vistos = set(bajados()) | (set(open(q).read().split()) if os.path.exists(q) else set())
    hechos = 0
    por_orden = -(-total // len(ORDEN_TENDENCIAS))
    for orden, txt in ORDEN_TENDENCIAS:
        print('== %s' % txt, flush=True)
        cursor, aqui, paginas = None, 0, 0
        while aqui < por_orden and hechos < total and paginas < 50:
            r = gql('query($c: String, $o: String){ r: morePrints(limit:20, ordering:$o, cursor:$c){ cursor items{ %s } } }' % CAMPOS,
                    {'c': cursor, 'o': orden})['r']
            paginas += 1
            if not r or not r.get('items'): break
            for h in r['items']:
                if aqui >= por_orden or hechos >= total: break
                pid = str(h['id'])
                if pid in vistos: continue
                vistos.add(pid)
                if h.get('price') or h.get('premium') or h.get('nsfw') or (h.get('datePublished') or '') < desde: continue
                cats = [c['name'] for c in (h.get('category') or {}).get('path') or []]
                tema = tv.tema_de(h['name'], cats, [t['name'] for t in h.get('tags') or []], 'Casa y cocina')
                try:
                    if traer(h, tema): hechos += 1; aqui += 1; print('  [%d/%d] %s (%s)' % (hechos, total, h['name'], tema), flush=True)
                    else: print('  sin archivos útiles:', h['name'], flush=True)
                except Exception as e:
                    print('  FALLO', pid, h.get('name'), e, flush=True)
            cursor = r.get('cursor')
            if not cursor: break

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'tendencias':   # python printables.py tendencias 200
        total = int(sys.argv[2]) if len(sys.argv) > 2 else 200
        print('#### Printables: lo más actual (hasta %d)' % total, flush=True)
        tendencias(total)
        print('FIN', flush=True); sys.exit()
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 25
    for tope in [x for x in (10,) if x < n] + [n]:
        print('#### Printables desde %s: hasta %d por tema' % (DESDE, tope), flush=True)
        ronda(tope)
    print('FIN', flush=True)
