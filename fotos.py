# Fotos de cada modelo de Thingiverse: baja varias, aparta los «renders» automáticos de una sola pieza
# (pieza azul sobre fondo gris) y elige como portada una foto de verdad del objeto entero.
#   python fotos.py          → todos los modelos que aún no tienen fotos/
#   python fotos.py 411193   → solo ese
import os, re, io, sys, json

MAX_FOTOS = 10

def es_render(datos):
    """Thingiverse dibuja sola cada pieza: azul (#4f9be8 o parecido) sobre suelo gris con cuadrícula."""
    from PIL import Image
    im = Image.open(io.BytesIO(datos)).convert('RGB'); im.thumbnail((160, 160))
    px = list(im.get_flattened_data() if hasattr(im, 'get_flattened_data') else im.getdata()); n = len(px) or 1
    azul = sum(1 for r, g, b in px if b > 150 and b - r > 60 and b - g > 15 and r < 140) / n
    gris = sum(1 for r, g, b in px if abs(r - g) < 8 and abs(g - b) < 8 and 150 < r < 245) / n
    return azul > 0.04 and gris > 0.35 and azul + gris > 0.6

def _palabras(s):
    return set(w for w in re.split(r'[^a-z0-9]+', s.lower()) if len(w) > 2)

def de_pieza(nombre_foto, archivos):
    """«Lid__red_80.png» es la foto de la pieza «Lid.stl»: no enseña el objeto entero."""
    t = _palabras(re.sub(r'\.(jpe?g|png|gif|webp)$', '', nombre_foto, flags=re.I)) - {'black', 'white', 'red', 'blue', 'green'}
    for a in archivos:
        p = _palabras(re.sub(r'\.(stl|3mf|obj|step|stp)$', '', a, flags=re.I))
        if p and t and (t <= p or p <= t): return True
    return False

def traer_fotos(tid, carpeta):
    import thingiverse as tv
    archivos = [f for f in os.listdir(carpeta) if f.lower().endswith(tv.MODELOS)]
    ims = tv.api('things/%s/images' % tid) or []
    dest = os.path.join(carpeta, 'fotos'); os.makedirs(dest, exist_ok=True)
    lista = []
    for i, im in enumerate(ims[:MAX_FOTOS * 2]):
        if len(lista) >= MAX_FOTOS: break
        url = next((s['url'] for s in im.get('sizes', []) if s.get('type') == 'display' and s.get('size') == 'large'), None)
        if not url: continue
        nombre = '%02d.jpg' % len(lista)
        ruta = os.path.join(dest, nombre)
        try:
            datos = open(ruta, 'rb').read() if os.path.exists(ruta) and os.path.getsize(ruta) else tv.api(url, crudo=True)
            render = es_render(datos)
        except Exception as e:
            print('   foto que no vale:', im.get('name'), e, flush=True); continue
        if not os.path.exists(ruta):
            with open(ruta + '.parte', 'wb') as s: s.write(datos)
            os.replace(ruta + '.parte', ruta)
        pieza = de_pieza(im.get('name') or '', archivos)
        lista.append({'f': 'fotos/' + nombre, 'render': render, 'pieza': pieza, 'nombre': im.get('name') or ''})
    # Portada: la primera foto de verdad del objeto entero; si no hay, un render que no sea de una sola pieza
    buenas = [x for x in lista if not x['render'] and not x['pieza']] or [x for x in lista if not x['pieza']] or lista
    portada = buenas[0]['f'] if buenas else ''
    orden = buenas + [x for x in lista if x not in buenas]
    return {'fotos': [x['f'] for x in orden], 'portada': portada}

def main(solo=None, reves=False):
    import thingiverse as tv
    for m in sorted(os.listdir(tv.DEST), reverse=reves):
        c = os.path.join(tv.DEST, m); inf = os.path.join(c, 'info.json')
        if not os.path.exists(inf): continue
        info = json.load(open(inf, encoding='utf-8'))
        if solo and info['id'] != solo: continue
        if 'fotos' in info and not solo: continue
        try:
            r = traer_fotos(info['id'], c)
        except Exception as e:
            print('%s: fallo %s' % (info['nombre'][:50], e), flush=True); continue
        info = json.load(open(inf, encoding='utf-8'))  # por si otro programa lo tocó mientras
        info.update(r)
        json.dump(info, open(inf, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('%s: %d fotos, portada %s' % (info['nombre'][:50], len(r['fotos']), r['portada']), flush=True)
    print('FIN', flush=True)

if __name__ == '__main__':
    arg = sys.argv[1] if len(sys.argv) > 1 else None
    main(None if arg == 'reves' else arg, reves=arg == 'reves')   # «reves»: empieza por el final (para ir el doble de rápido)
