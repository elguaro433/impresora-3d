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
}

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

def limpio(s): return ''.join(c for c in s if c not in '<>:"/\\|?*').strip()[:80]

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

def traer(tid, tema, megusta=None):
    """Baja un modelo. Devuelve la carpeta, o None si no tiene archivos que sirvan."""
    tid = str(tid)
    if tid in bajados(): return bajados()[tid]
    t = api('things/' + tid)
    fs = [f for f in api('things/%s/files' % tid) if f['name'].lower().endswith(MODELOS) and (f.get('size') or 0) <= MAX_MB * 1e6]
    if not fs: return None
    carpeta = os.path.join(DEST, limpio('%s %s' % (tid, t['name'])))
    os.makedirs(carpeta, exist_ok=True)
    for f in fs[:12]:
        destino = os.path.join(carpeta, limpio(f['name']))
        if not os.path.exists(destino):
            open(destino, 'wb').write(api(f.get('direct_url') or f['download_url'], crudo=True))
    img = None
    for s in (t.get('default_image') or {}).get('sizes', []):
        if s.get('type') == 'display' and s.get('size') == 'large': img = s['url']
    img = img or t.get('thumbnail')
    if img:
        try: open(os.path.join(carpeta, 'foto.jpg'), 'wb').write(api(img, crudo=True))
        except Exception: pass
    json.dump({'id': tid, 'nombre': t['name'], 'autor': (t.get('creator') or {}).get('name', ''),
               'licencia': t.get('license', ''), 'enlace': t.get('public_url', ''), 'tema': tema,
               'megusta': megusta if megusta is not None else (t.get('like_count') or 0), 'archivos': len(fs)},
              open(os.path.join(carpeta, 'info.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return carpeta

def en_bloque(por_tema):
    # Por rondas (10, 25, … hasta por_tema) para que todos los temas tengan modelos pronto
    for tope in [x for x in (10, 25, 50, 100) if x < por_tema] + [por_tema]:
        print('#### Ronda: hasta %d por tema' % tope, flush=True)
        _ronda(tope)
    print('FIN', flush=True)

def _ronda(por_tema):
    os.makedirs(DEST, exist_ok=True)
    q = os.path.join(DEST, 'quitados.txt')
    vistos = set(bajados()) | (set(open(q).read().split()) if os.path.exists(q) else set())
    for tema, palabras in TEMAS.items():
        candidatos = {}
        for p in palabras:
            try: r = api('search/%s?type=things&per_page=30&sort=popular' % urllib.parse.quote(p))
            except Exception as e: print('  búsqueda falló:', p, e, flush=True); continue
            for h in r.get('hits', []):
                if h.get('is_nsfw') or h.get('is_private') or not h.get('is_published', True) or h.get('is_purchased'): continue
                candidatos[str(h['id'])] = h
        hechos = sum(1 for c in bajados().values() if json.load(open(os.path.join(c, 'info.json'), encoding='utf-8')).get('tema') == tema)
        print('== %s: %d candidatos, ya hay %d' % (tema, len(candidatos), hechos), flush=True)
        for h in sorted(candidatos.values(), key=lambda h: -(h.get('like_count') or 0)):
            if hechos >= por_tema: break
            tid = str(h['id'])
            if tid in vistos: continue
            vistos.add(tid)
            try:
                if traer(tid, tema, h.get('like_count') or 0):
                    hechos += 1; print('  [%d/%d] %s' % (hechos, por_tema, h['name']), flush=True)
                else:
                    print('  sin archivos útiles:', h['name'], flush=True)
            except Exception as e:
                print('  FALLO', tid, h.get('name'), e, flush=True)

if __name__ == '__main__':
    en_bloque(int(sys.argv[1]) if len(sys.argv) > 1 else 20)
