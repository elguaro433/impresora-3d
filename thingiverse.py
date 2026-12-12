# Thingiverse (API oficial, con la clave de .thingiverse_token, que solo está en el PC).
# - Desde la línea de órdenes: python thingiverse.py [cuántos por tema]  → trae los más populares de cada tema.
# - El programa «Biblioteca 3D» usa buscar() y traer() para el buscador y el botón «➕ Traer».
# Cada modelo va a biblioteca/thingiverse/<id> <nombre>/ con sus archivos, foto.jpg e info.json.
# Los que quitas desde el programa se apuntan en biblioteca/thingiverse/quitados.txt y no se vuelven a traer en bloque.
import json, os, sys, time, urllib.parse, urllib.request, threading

AQUI = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(AQUI, 'biblioteca', 'thingiverse')
MODELOS = ('.stl', '.3mf', '.obj', '.step', '.stp')
MAX_MB = 80
MAX_ARCHIVOS = 250  # piezas por modelo (antes 12 y luego 60: a los kits grandes, dragones articulados, WALL-E…, les faltaban piezas)

TEMAS = {
    'Casa y cocina': ['kitchen', 'organizer', 'wall hook', 'bathroom', 'storage box', 'drawer organizer'],
    'Juguetes y figuras': ['articulated', 'flexi', 'fidget', 'toy', 'print in place'],
    'Animales': ['articulated animal', 'cat', 'dog figure', 'dinosaur', 'dragon', 'low poly animal'],
    'Niños y aprender': ['educational', 'kids', 'puzzle', 'marble run', 'alphabet', 'gear toy'],
    'Juegos de mesa': ['board game', 'chess', 'dice tower', 'card holder', 'game insert'],
    'Maquetas y miniaturas': ['miniature', 'tabletop', 'diorama', 'scale model', 'model kit'],
    'Coche y taller': ['car phone holder', 'car accessory', 'tool holder', 'workshop', 'garage organizer'],
    'Repuestos de coche': ['car clip', 'car replacement part', 'car cup holder', 'car trim', 'car knob'],
    'Bici, deporte y aventura': ['bike mount', 'bicycle', 'gopro mount', 'camping', 'carabiner', 'gym'],
    'Jardín y exteriores': ['planter', 'garden', 'hose', 'bird feeder', 'outdoor'],
    'Decoración': ['vase', 'wall art', 'decor', 'sculpture', 'low poly'],
    'Lámparas y luz': ['lamp', 'lamp shade', 'lithophane', 'night light', 'led'],
    'Navidad y fiestas': ['christmas', 'christmas ornament', 'halloween', 'easter', 'advent calendar'],
    'Regalos y llaveros': ['keychain', 'gift box', 'bookmark', 'name plate', 'coin'],
    'Joyas y moda': ['ring', 'bracelet', 'earrings', 'pendant', 'hair clip'],
    'Cosplay y máscaras': ['mask', 'helmet', 'cosplay', 'prop', 'sword'],
    'Oficina y escritorio': ['desk organizer', 'pen holder', 'monitor stand', 'cable clip', 'business card holder'],
    'Móvil y gadgets': ['phone stand', 'cable organizer', 'headphone stand', 'controller holder', 'charger stand'],
    'Electrónica': ['raspberry pi case', 'arduino', 'enclosure', 'speaker', 'battery holder'],
    'Música': ['guitar', 'ukulele', 'guitar pick', 'instrument', 'whistle'],
    'Mascotas': ['pet', 'cat toy', 'dog toy', 'pet feeder', 'leash'],
    'Herramientas': ['tool', 'clamp', 'funnel', 'measuring', 'wrench'],
    'Para la impresora 3D': ['spool holder', 'filament', 'calibration', '3d printer upgrade', 'nozzle'],
    # Muñequitos de personajes (07/12: Emmanuel los echó de menos: Pokémon, Dragon Ball…)
    'Personajes': ['pokemon', 'pikachu', 'dragon ball', 'goku', 'super mario', 'sonic', 'kirby', 'one piece',
                   'naruto', 'star wars figure', 'marvel figure', 'disney', 'minecraft', 'zelda', 'funko', 'chibi'],
}

# ── A qué tema va cada modelo: por su categoría de Thingiverse, sus etiquetas y su nombre ──
# (la búsqueda de Thingiverse devuelve de todo: no basta con la palabra buscada)
import re
CAT_TEMA = {
    'Animales': ['animals', 'creatures'], 'Mascotas': ['pets'],
    'Juegos de mesa': ['chess', 'dice', 'games'],
    'Niños y aprender': ['puzzles', 'biology', 'engineering', 'math', 'physics & astronomy', 'chemistry', 'learning', 'math art'],
    'Juguetes y figuras': ['construction toys', 'mechanical toys', 'playsets', 'toy & game accessories', 'toys & games', 'toys and games'],
    'Maquetas y miniaturas': ['model robots', 'people', 'vehicles', 'buildings & structures', 'model furniture', 'food & drink', 'models', 'miniatures'],
    'Cosplay y máscaras': ['props', 'costume'], 'Coche y taller': ['automotive'],
    'Bici, deporte y aventura': ['sport & outdoors', 'sports & outdoors'], 'Jardín y exteriores': ['outdoor & garden'],
    'Decoración': ['decor', 'sculptures', 'scans & replicas', 'signs & logos', '2d art', 'art', 'interactive art', 'art tools'],
    'Regalos y llaveros': ['keychains', 'coins & badges'],
    'Joyas y moda': ['jewelry', 'rings', 'bracelets', 'earrings', 'accessories', 'glasses', 'fashion', 'wearables'],
    'Oficina y escritorio': ['office organization', 'office'],
    'Móvil y gadgets': ['mobile phone', 'tablet', 'camera', 'computer', 'audio', 'gadgets'],
    'Personajes': ['video games'],   # en Thingiverse «Video Games» son sobre todo muñecos de Kirby, Pokémon, Mario…
    'Electrónica': ['electronics'], 'Música': ['music'],
    'Herramientas': ['hand tools', 'machine tools', 'tool holders & boxes', 'tools', 'parts', 'diy'],
    'Para la impresora 3D': ['3d printer accessories', '3d printer extruders', '3d printer parts', '3d printers', '3d printing tests'],
    'Casa y cocina': ['kitchen & dining', 'bathroom', 'containers', 'household supplies', 'household', 'organization'],
}
PRACTICOS = {'Casa y cocina', 'Oficina y escritorio', 'Herramientas', 'Electrónica', 'Móvil y gadgets', 'Jardín y exteriores',
             'Para la impresora 3D', 'Coche y taller', 'Mascotas'}
PALABRAS = [  # (tema, expresión, dónde mira: 'n' solo el nombre, 'ne' nombre y etiquetas). La primera que encaja manda.
    ('Navidad y fiestas', r'christmas|xmas|halloween|easter|\badvent calendar|\bsanta\b|pumpkin|christmas ornament', 'n'),
    ('Lámparas y luz', r'\blamps?\b|lampshade|lamp shade|lithophane|night ?light|\blantern', 'ne'),
    ('Jardín y exteriores', r'planter|flower ?pot|\bgarden|bird ?feeder|\bhose\b|watering', 'n'),
    ('Para la impresora 3D', r'calibrat|torture|printer test|benchy|spool|filament|nozzle|extruder|bed level', 'n'),
    ('Repuestos de coche', r'\bcar\b.*\b(clip|knob|trim|replacement|part|cover|cap)\b', 'n'),
    ('Coche y taller', r'\bcar (phone|holder|mount|accessor)|automotive|garage|workshop', 'n'),
    ('Electrónica', r'arduino|raspberry|\bpcb\b|electronics|enclosure|resistor', 'ne'),
    ('Mascotas', r'\bpets?\b|cat toy|dog toy|leash|pet feeder|litter', 'n'),
    ('Música', r'guitar|ukulele|ocarina|whistle|flute|instrument|\bmusic', 'n'),
    ('Juegos de mesa', r'chess|board ?game|\bdice\b|card game|game insert|meeple|dice tower', 'n'),
    ('Joyas y moda', r'\bring\b|bracelet|earring|pendant|necklace|jewel|hair clip', 'n'),
    ('Regalos y llaveros', r'keychain|key chain|key ring|gift card|bookmark|name ?plate|business card|\bcoin\b', 'n'),
    ('Cosplay y máscaras', r'\bmask\b|helmet|cosplay|\bsword|armou?r|costume|iron ?man', 'n'),
    ('Personajes', r'pok[eé]mon|pikachu|bulbasaur|charmander|squirtle|eevee|snorlax|jigglypuff|dragon ?ball|\bdbz\b|goku|vegeta|'
                   r'\bmario\b|luigi|yoshi|bowser|\btoad\b|sonic|kirby|one ?piece|luffy|naruto|minecraft|creeper|zelda|\blink\b|'
                   r'groot|yoda|grogu|stitch|minion|totoro|funko|chibi|spider-?man|batman|deadpool|hulk|darth|stormtrooper|bender|'
                   r'among us|pac-?man|hello kitty|disney|marvel|anime', 'ne'),
    ('Animales', r'\b(cats?|kitten|dogs?|puppy|dragons?|dinosaurs?|dino|t-?rex|raptor|velociraptor|turtles?|fox|bears?|octopus|lizard|sharks?|birds?|fish|elephant|owl|pangolins?|frog|snake|whale|dolphin|horse|unicorn|rabbit|bunny|lion|tiger|panda|penguin|axolotl|crab|butterfly|deer|wolf|squid|seal|cow|pig|chicken|duck|monkey|spider|hippo|giraffe|koala|sloth|hedgehog|animals?)\b', 'ne'),
]
def tema_de(nombre, categorias, etiquetas, por_defecto='Otros'):
    cats = [c.lower() for c in categorias]
    por_cat = next((t for t, l in CAT_TEMA.items() if any(c in l for c in cats)), None)
    solo_nombre = nombre.lower(); con_etiquetas = ' '.join([nombre] + list(etiquetas)).lower()
    if por_cat == 'Personajes' and re.search(r'controller|joy-?con|gamepad|console|xbox|playstation|\bps[2345]\b|switch|steam deck|'
                                              r'cartridge|\bstand\b|holder|mount|\bdock\b|\bgrip|\bcase\b|wall', solo_nombre):
        por_cat = 'Móvil y gadgets'   # accesorios de consola, no muñecos
    reglas = PALABRAS[:3] if por_cat in PRACTICOS else PALABRAS
    for t, r, donde in reglas:
        if donde == 'ne' and t == 'Animales' and por_cat in ('Juegos de mesa', 'Maquetas y miniaturas'): donde = 'n'
        if re.search(r, solo_nombre if donde == 'n' else con_etiquetas): return t
    if por_cat: return por_cat
    if re.search(r'groot|yoda|pokemon|figur|\btoy|flexi|articulated|print in place', con_etiquetas): return 'Juguetes y figuras'
    return por_defecto

def datos_tema(tid):
    """(categorías, etiquetas) de Thingiverse."""
    try: cats = [c.get('name', '') for c in api('things/%s/categories' % tid)]
    except Exception: cats = []
    try: tags = [g.get('name', '') for g in api('things/%s/tags' % tid)]
    except Exception: tags = []
    return cats, tags

def token():
    return open(os.path.join(AQUI, '.thingiverse_token'), encoding='utf-8').read().strip()

_ultima = [0.0]
_cerrojo = threading.Lock()
def api(ruta, crudo=False):
    with _cerrojo:  # 300 peticiones cada 5 min como mucho
        espera = 1.05 - (time.time() - _ultima[0])
        if espera > 0: time.sleep(espera)
        _ultima[0] = time.time()
    url = ruta if ruta.startswith('http') else 'https://api.thingiverse.com/' + ruta
    # Fotos con nombres en chino, japonés…: urllib solo acepta ASCII en la dirección
    url = urllib.parse.quote(url, safe=":/?&=%+~#,;@!$*()'[]")
    req = urllib.request.Request(url, headers={'Authorization': 'Bearer ' + token(), 'User-Agent': 'Biblioteca3D/1.0'})
    for _ in range(12):
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                datos = r.read()
                return datos if crudo else json.loads(datos)
        except urllib.error.HTTPError as e:
            # Las descargas de archivos tienen su propio límite: Thingiverse dice cuánto esperar
            if e.code == 429:
                try: espera = int(e.headers.get('Retry-After') or 30)
                except ValueError: espera = 30
                time.sleep(min(espera, 120) + 2); continue
            raise
    raise RuntimeError('Thingiverse dice que hay demasiadas peticiones; prueba en un rato')

def limpio(s): return ''.join(c for c in s if c not in '<>:"/\\|?*')[:80].strip(' .')

def falta(destino):
    """No está, o se quedó vacío porque se cortó la descarga."""
    return not os.path.exists(destino) or os.path.getsize(destino) == 0

def guardar(f, destino):
    """Baja el archivo entero primero y luego lo guarda: si se corta, no queda un archivo vacío."""
    datos = api(f.get('direct_url') or f['download_url'], crudo=True)
    if not datos: raise RuntimeError('archivo vacío: ' + f['name'])
    with open(destino + '.parte', 'wb') as s: s.write(datos)
    os.replace(destino + '.parte', destino)

def bajados():
    """{id: carpeta} de lo que ya está en el PC."""
    os.makedirs(DEST, exist_ok=True)
    return {d.split(' ')[0]: os.path.join(DEST, d) for d in os.listdir(DEST) if os.path.exists(os.path.join(DEST, d, 'info.json'))}

def buscar(q, pagina=1):
    r = api('search/%s?type=things&per_page=30&page=%d&sort=relevant' % (urllib.parse.quote(q), pagina))
    ya = bajados()
    return [{'id': str(h['id']), 'nombre': h['name'], 'foto': h.get('preview_image') or h.get('thumbnail'),
             'megusta': h.get('like_count') or 0, 'autor': (h.get('creator') or {}).get('name', ''),
             'enlace': h.get('public_url', ''), 'ya': str(h['id']) in ya}
            for h in r.get('hits', []) if not h.get('is_nsfw') and not h.get('is_private') and not h.get('is_purchased')]

def _descripcion(t):
    from descripciones import texto_limpio
    partes = [texto_limpio(t.get('description_html') or t.get('description') or ''),
              texto_limpio(t.get('instructions_html') or t.get('instructions') or '')]
    return '\n'.join(p for p in partes if p)[:2500]

def _fotos(tid, carpeta):
    # Varias fotos y, de portada, una de verdad del objeto entero (no el render azul de una pieza)
    try:
        import fotos; return fotos.traer_fotos(tid, carpeta)
    except Exception as e:
        print('   sin fotos extra:', e, flush=True); return {}

def traer(tid, tema, megusta=None, cats=None, tags=None):
    """Baja un modelo. Devuelve la carpeta, o None si no tiene archivos que sirvan."""
    tid = str(tid)
    if tid in bajados(): return bajados()[tid]
    t = api('things/' + tid)
    fs = [f for f in api('things/%s/files' % tid) if f['name'].lower().endswith(MODELOS) and (f.get('size') or 0) <= MAX_MB * 1e6]
    if not fs: return None
    carpeta = os.path.join(DEST, limpio('%s %s' % (tid, t['name'])))
    os.makedirs(carpeta, exist_ok=True)
    for f in fs[:MAX_ARCHIVOS]:
        destino = os.path.join(carpeta, limpio(f['name']))
        if falta(destino): guardar(f, destino)
    img = None
    for s in (t.get('default_image') or {}).get('sizes', []):
        if s.get('type') == 'display' and s.get('size') == 'large': img = s['url']
    img = img or t.get('thumbnail')
    if img:
        try: open(os.path.join(carpeta, 'foto.jpg'), 'wb').write(api(img, crudo=True))
        except Exception: pass
    json.dump({'id': tid, 'nombre': t['name'], 'autor': (t.get('creator') or {}).get('name', ''),
               'licencia': t.get('license', ''), 'enlace': t.get('public_url', ''), 'tema': tema, 'fecha': (t.get('added') or '')[:10],
               'megusta': megusta if megusta is not None else (t.get('like_count') or 0), 'archivos': len(fs),
               'categorias': cats or [], 'etiquetas': tags or [],
               'descripcion': _descripcion(t), **_fotos(tid, carpeta)},
              open(os.path.join(carpeta, 'info.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return carpeta

def en_bloque(por_tema):
    # Por rondas (10, 25, … hasta por_tema) para que todos los temas tengan modelos pronto
    for tope in [x for x in (10, 25, 50, 100) if x < por_tema] + [por_tema]:
        print('#### Ronda: hasta %d por tema' % tope, flush=True)
        _ronda(tope)
    print('FIN', flush=True)

def _ronda(por_tema, solo=None, desde=None):
    # desde='2024-01-01' → «novedades»: solo modelos publicados desde esa fecha, los más populares,
    # y cuenta por tema solo los nuevos (Emmanuel, 07/12: la biblioteca era casi toda de 2014-2019)
    os.makedirs(DEST, exist_ok=True)
    q = os.path.join(DEST, 'quitados.txt')
    vistos = set(bajados()) | (set(open(q).read().split()) if os.path.exists(q) else set())
    for tema, palabras in TEMAS.items():
        if solo and tema != solo: continue
        candidatos = {}
        for p in palabras:
            try: r = api('search/%s?type=things&per_page=30&sort=%s' % (urllib.parse.quote(p),
                         'popular&posted_after=' + desde if desde else 'relevant'))
            except Exception as e: print('  búsqueda falló:', p, e, flush=True); continue
            for h in r.get('hits', []):
                if h.get('is_nsfw') or h.get('is_private') or not h.get('is_published', True) or h.get('is_purchased'): continue
                if desde and (h.get('is_ai') or (h.get('like_count') or 0) < 30): continue   # novedades: nada hecho por IA ni sin éxito
                candidatos[str(h['id'])] = h
        hechos = 0
        for c in bajados().values():
            i = json.load(open(os.path.join(c, 'info.json'), encoding='utf-8'))
            if i.get('tema') == tema and (not desde or (i.get('fecha') or '') >= desde): hechos += 1
        print('== %s: %d candidatos, ya hay %d' % (tema, len(candidatos), hechos), flush=True)
        for h in sorted(candidatos.values(), key=lambda h: -(h.get('like_count') or 0)):
            if hechos >= por_tema: break
            tid = str(h['id'])
            if tid in vistos: continue
            vistos.add(tid)
            try:
                cats, tags = datos_tema(tid)
                real = tema_de(h['name'], cats, tags, tema)
                if real != tema:
                    print('  no es de este tema (%s): %s' % (real, h['name']), flush=True); continue
                if traer(tid, tema, h.get('like_count') or 0, cats, tags):
                    hechos += 1; print('  [%d/%d] %s' % (hechos, por_tema, h['name']), flush=True)
                else:
                    print('  sin archivos útiles:', h['name'], flush=True)
            except Exception as e:
                print('  FALLO', tid, h.get('name'), e, flush=True)

def novedades(por_tema, desde='2024-01-01'):
    for tope in [x for x in (10,) if x < por_tema] + [por_tema]:
        print('#### Novedades desde %s: hasta %d por tema' % (desde, tope), flush=True)
        _ronda(tope, desde=desde)
    print('FIN', flush=True)

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'novedades':   # python thingiverse.py novedades 25
        novedades(int(sys.argv[2]) if len(sys.argv) > 2 else 25); sys.exit()
    if len(sys.argv) > 2 and sys.argv[1] == 'tema':   # python thingiverse.py tema "Personajes" 50
        _ronda(int(sys.argv[3]) if len(sys.argv) > 3 else 25, sys.argv[2]); print('FIN', flush=True)
    else:
        en_bloque(int(sys.argv[1]) if len(sys.argv) > 1 else 20)
