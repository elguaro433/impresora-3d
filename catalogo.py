# Hace el catálogo de la biblioteca de modelos: biblioteca/catalogo.json + biblioteca/miniaturas/*.jpg
# Lee las carpetas de biblioteca/: anycubic (los 10 de Anycubic), nasa (uno por carpeta) y mios (los tuyos).
# Para añadir un modelo tuyo: crea biblioteca/mios/<Nombre>/ y mete dentro los .stl/.3mf y una foto (.jpg/.png).
# Uso: python catalogo.py   (el programa «Biblioteca 3D» lo llama solo al pulsar «Actualizar»)
import io, json, os, re, struct, zipfile

AQUI = os.path.dirname(os.path.abspath(__file__))
BIB = os.path.join(AQUI, 'biblioteca')
MINI = os.path.join(BIB, 'miniaturas')
MAQUINA = (350, 350, 350)  # mm, Kobra S1 Max
MODELOS = ('.stl', '.3mf', '.obj', '.step', '.stp')
FOTOS = ('.jpg', '.jpeg', '.png', '.webp')

# ── Los 10 de Anycubic (carpeta oficial de la página de la Kobra S1 Max) ──
DRIVE_ANYCUBIC = 'https://drive.google.com/drive/folders/1J4Xg0ug23vPgeV_XvA4-trK_Hhgg09F8'
ANYCUBIC = {
    '01': ('Panda', 'Juguetes y figuras', 'Panda de colores.'),
    '02': ('Faro y barquito Benchy', 'Decoración', 'Faro con el barquito Benchy, el clásico para probar impresoras.'),
    '03': ('Cabaña acogedora', 'Decoración', 'Casita de madera con detalles de colores.'),
    '04': ('Molinillo de viento de dos capas', 'Juguetes y figuras', 'Tres piezas: abajo, arriba y el soporte con el pasador.'),
    '05': ('Marco de foto «Marshall»', 'Decoración', 'Marco para fotos.'),
    '06': ('Portalápices con calendario', 'Casa y cocina', 'Portalápices con calendario.'),
    '07': ('Garaje estilo robot', 'Juguetes y figuras', 'Garaje de estilo «mecha».'),
    '08': ('Cajas apilables «Pueblo de Navidad»', 'Navidad y fiestas', 'Casitas que se apilan y sirven de cajas.'),
    '09': ('Pájaro', 'Decoración', 'Pájaro de colores.'),
    '10': ('Adorno para colgar en la pared', 'Decoración', 'Cuadro para la pared.'),
}

# ── NASA: nombre en español y tema ──
CAMBIOS = [
    (r'^Mars - (\w+) Landing Site$', r'Marte: aterrizaje del \1'), (r'^Mars - (\w+) Rover Path$', r'Marte: camino del \1'),
    (r'^Eta Carinae Homunculus Nebula', 'Nebulosa Homúnculo de Eta Carinae'), (r'High Mass-Loss Rate', 'mucha pérdida de masa'),
    (r'Low Mass-Loss Rate', 'poca pérdida de masa'), (r'Snowman Craters', 'cráteres «muñeco de nieve»'),
    (r'(\w+) Crater', r'cráter \1'), (r'^(.*) Space Telescope$', r'Telescopio espacial \1'), (r'^(.*) Rocket$', r'Cohete \1'),
    (r'^Asteroid ', 'Asteroide '), (r'^Moon - ', 'Luna: '), (r'^Moon$', 'La Luna'), (r'^Mars - ', 'Marte: '),
    (r'^Vesta - ', 'Vesta: '), (r'^Hurricane ', 'Huracán '), (r'^Earth$', 'La Tierra'),
    (r'^Apollo (\d+) - Landing Site$', r'Apolo \1: lugar del alunizaje'),
    (r'^(\w+) Landing Site$', r'\1: lugar del aterrizaje'), (r'^(\w+) Rover Path$', r'\1: camino del rover'),
    (r'Nebula', 'nebulosa'),
    (r'\(Simplified\)', '(sencillo)'), (r'\(Detailed\)', '(detallado)'), (r'Stage (\d)', r'fase \1'),
    (r'^International Space Station Tools$', 'Herramientas de la Estación Espacial'),
    (r'^Wrench$', 'Llave inglesa (impresa en la Estación Espacial)'), (r'^NASA Insignia$', 'Logo de la NASA'),
    (r'^Pillars of Creation$', 'Pilares de la Creación'), (r'^Whirlpool Galaxy$', 'Galaxia del Remolino'),
    (r'^Crab nebulosa$', 'Nebulosa del Cangrejo'), (r'^Orion Capsule$', 'Cápsula Orión'),
    (r'^Viking Lander$', 'Módulo Viking (Marte)'), (r'^Mars 2020 5 inch wheel$', 'Rueda del rover Mars 2020'),
    (r'^Mars 2020 sample tube$', 'Tubo de muestras del rover Mars 2020'), (r'^Multi-Purpose Precision Maintenance Tool$', 'Herramienta multiusos de precisión'),
    (r'^Hubble 25th Anniversary Medallion$', 'Medalla de los 25 años del Hubble'), (r'^Hubble 25th Anniversary Model$', 'Hubble (25 aniversario)'),
    (r'^Viking 40th Anniversary Emblem$', 'Emblema de los 40 años de Viking'), (r'^Eclipse 2017$', 'Eclipse de 2017'),
]
def nombre_es(n):
    for a, b in CAMBIOS: n = re.sub(a, b, n)
    return n[:1].upper() + n[1:]

def tema_nasa(n):
    l = n.lower()
    if re.search(r'asteroid|vesta|bennu|itokawa|eros|toutatis|kleopatra', l): return 'Espacio: asteroides'
    if re.search(r'moon|apollo', l): return 'Espacio: la Luna'
    if re.search(r'mars|curiosity|spirit|opportunity|gale|victoria|linne|tharsis|viking lander', l): return 'Espacio: Marte'
    if re.search(r'nebula|supernova|sn \d|galaxy|crab|pillars|carinae|dg tau|scorpii|tycho|westerlund|ngc|ic \d', l): return 'Espacio: estrellas y nebulosas'
    if re.search(r'hurricane|earth|block island|eclipse', l): return 'Espacio: la Tierra'
    if re.search(r'tool|wrench|fablab', l): return 'Herramientas'
    if re.search(r'insignia|medallion|emblem', l): return 'Emblemas'
    return 'Espacio: naves y cohetes'

# ── Medidas de un STL (mm) ──
def _malla_stl(datos):
    import numpy as np
    if len(datos) < 84: return None
    n = struct.unpack('<I', datos[80:84])[0]
    if 84 + n * 50 == len(datos):
        tri = np.frombuffer(datos, dtype=np.dtype([('n', '<3f4'), ('v', '<9f4'), ('a', '<u2')]), count=n, offset=84)
        return tri['v'].reshape(-1, 3, 3).astype(float)
    v = np.array(re.findall(rb'vertex\s+(\S+)\s+(\S+)\s+(\S+)', datos), dtype=float)
    return v[: len(v) // 3 * 3].reshape(-1, 3, 3) if len(v) else None

def _mallas_3mf(ruta):
    """Triángulos de todas las piezas de un 3MF (sin aplicar colocación: basta para medir y pesar)."""
    import numpy as np
    z = zipfile.ZipFile(ruta)
    for n in z.namelist():
        if not n.lower().endswith('.model'): continue
        xml = z.read(n)
        for obj in re.finditer(rb'<mesh>(.*?)</mesh>', xml, re.S):
            m = obj.group(1)
            v = np.array(re.findall(rb'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"', m), dtype=float)
            t = np.array(re.findall(rb'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"', m), dtype=int)
            if len(v) and len(t): yield v[t]

def medir(ruta):
    """{'mm': [x, y, z], 'cm3': volumen} de un STL o 3MF; None si no se puede."""
    try:
        import numpy as np
        if ruta.lower().endswith('.stl'):
            mallas = [_malla_stl(open(ruta, 'rb').read())]
        elif ruta.lower().endswith('.3mf'):
            mallas = list(_mallas_3mf(ruta))
        else:
            return None
        mallas = [m for m in mallas if m is not None and len(m)]
        if not mallas: return None
        todo = np.concatenate(mallas)
        pts = todo.reshape(-1, 3)
        vol = sum(abs(float(np.einsum('ij,ij->i', m[:, 0], np.cross(m[:, 1], m[:, 2])).sum())) / 6 for m in mallas)
        area = sum(float(np.linalg.norm(np.cross(m[:, 1] - m[:, 0], m[:, 2] - m[:, 0]), axis=1).sum()) / 2 for m in mallas)
        return {'mm': [round(float(x), 1) for x in (pts.max(0) - pts.min(0))], 'cm3': round(vol / 1000, 1), 'cm2': round(area / 100, 1)}
    except Exception:
        return None

_CACHE = {}
def medir_con_cache(ruta):
    st = os.stat(ruta); k = '%s|%d|%d' % (os.path.relpath(ruta, BIB), st.st_size, int(st.st_mtime))
    if k not in _CACHE or (_CACHE[k] and 'cm2' not in _CACHE[k]): _CACHE[k] = medir(ruta)
    return _CACHE[k]

# Filamento: qué usar según el tema y el nombre (la misma idea que el asistente de la app)
PRECIO_KG = {'PLA': 20, 'PETG': 22, 'TPU': 30, 'ASA': 25}
# Qué bobina comprar/poner (todas de 1,75 mm, las que usa la Kobra S1 Max)
MODELO_FIL = {'PLA': 'PLA 1,75 mm (Anycubic PLA o High Speed PLA)',
              'PETG': 'PETG 1,75 mm (Anycubic PETG)',
              'TPU': 'TPU 95A 1,75 mm (va directo a la impresora, no por el ACE)',
              'ASA': 'ASA 1,75 mm'}
def filamento(nombre, tema, colores):
    t = (nombre + ' ' + tema).lower()
    if re.search(r'\btpu\b|flexible|gasket|\btyre|\btire|bumper|phone case|watch strap', t): return 'TPU', 'Flexible (TPU): se dobla sin romperse.'
    # PETG: coche, exteriores y piezas que aguantan fuerza o calor. Lo demás (figuras, decoración, cajas…) PLA.
    if re.search(r'coche|repuestos|jard[ií]n|\bcar\b|dashboard|cup holder|\bvent\b|outdoor|garden|planter|flower ?pot|hose|bird ?feeder|\bbike|bicycle|gopro', t):
        return 'PETG', 'PETG: aguanta agua, sol y calor. Si va al sol todo el día (o en el coche en verano), mejor ASA.'
    if re.search(r'clamp|bracket|hinge|wrench|carabiner|\bvise|herramientas|spool holder|tool holder', t):
        return 'PETG', 'PETG: más fuerte que el PLA para piezas que aguantan peso. Para probar, vale PLA.'
    if 'Varios' in (colores or ''): return 'PLA', 'PLA de varios colores con el ACE.'
    return 'PLA', 'PLA: el fácil de siempre, para casi todo.'

def miniatura(origen, destino):
    """origen: ruta de imagen o bytes. Hace un JPG de 480 px de ancho como mucho."""
    from PIL import Image
    im = Image.open(io.BytesIO(origen) if isinstance(origen, bytes) else origen)
    if im.mode in ('RGBA', 'LA', 'P'):
        im = im.convert('RGBA'); fondo = Image.new('RGB', im.size, (255, 255, 255)); fondo.paste(im, mask=im.split()[-1]); im = fondo
    im = im.convert('RGB'); im.thumbnail((480, 480))
    im.save(destino, 'JPEG', quality=80, optimize=True)

def foto_de_3mf(ruta):
    try:
        z = zipfile.ZipFile(ruta)
        for n in z.namelist():
            if n.lower().endswith('.png') and ('thumbnail' in n.lower() or 'plate' in n.lower()): return z.read(n)
    except Exception: pass
    return None

def ficha(id_, nombre, original, tema, fuente, autor, licencia, enlace, carpeta, archivos, foto, nota='', colores=''):
    rel = lambda p: os.path.relpath(p, AQUI).replace('\\', '/')
    mini = os.path.join(MINI, id_ + '.jpg')
    try:
        if foto and os.path.exists(mini) and os.path.getmtime(mini) >= os.path.getmtime(foto): pass
        elif foto: miniatura(foto, mini)
        elif archivos and archivos[0].lower().endswith('.3mf') and foto_de_3mf(archivos[0]): miniatura(foto_de_3mf(archivos[0]), mini)
        else: mini = None
    except Exception as e:
        print('  sin miniatura:', id_, e); mini = None
    arch, mayor = [], None
    for a in archivos:
        med = medir_con_cache(a) or {}
        m = med.get('mm')
        if m:
            mayor = m if not mayor else [max(x, y) for x, y in zip(mayor, m)]
        g = gramos_de(med)
        muestra = bool(MUESTRA.search(os.path.basename(a).replace('_', ' ').replace('-', ' ')))
        arch.append({'nombre': os.path.basename(a), 'ruta': rel(a), 'mb': round(os.path.getsize(a) / 1e6, 2), 'mm': m,
                     'g': None if muestra else g, 'min': None if muestra else minutos(g, m), 'muestra': muestra})
    # Cabe si cada pieza cabe en la máquina (se puede girar: se comparan las medidas ordenadas)
    piezas = [x['mm'] for x in arch if x['mm']]
    cabe = all(all(a <= b for a, b in zip(sorted(p), sorted(MAQUINA))) for p in piezas) if piezas else None
    fil, fil_txt = filamento(original + ' ' + nombre, tema, colores)
    gramos = sum(x['g'] or 0 for x in arch) or None
    total_min = (sum(x['min'] or 0 for x in arch) + PREPARAR_MIN) if any(x['min'] for x in arch) else None
    # Con muchos archivos suelen ser versiones distintas de lo mismo: mejor contar la pieza más grande
    mayor_min = (max(x['min'] or 0 for x in arch) + PREPARAR_MIN) if total_min else None
    reales = [x for x in arch if not x['muestra']]
    ver_todo = len(reales) <= 4
    gramos_vista = gramos if ver_todo else max(x['g'] or 0 for x in arch)
    return {'id': id_, 'nombre': nombre, 'original': original, 'tema': tema, 'fuente': fuente, 'autor': autor,
            'licencia': licencia, 'enlace': enlace, 'carpeta': rel(carpeta), 'foto': rel(mini) if mini else '',
            'archivos': arch, 'mm': mayor, 'cabe': cabe, 'nota': nota, 'colores': colores,
            'mb': round(sum(x['mb'] for x in arch), 1), 'filamento': fil, 'filamentoTxt': fil_txt, 'filamentoModelo': MODELO_FIL[fil],
            'gramos': gramos, 'euros': round(gramos * PRECIO_KG[fil] / 1000, 2) if gramos else None,
            'minutos': total_min, 'minutosPieza': mayor_min,
            'verTodo': ver_todo, 'gramosVista': gramos_vista or None}

# Archivos que son el modelo ya montado (para ver cómo queda), no piezas para imprimir
MUESTRA = re.compile(r'assembly|not ?for ?print|montad|\bbuilt\b|with cans|preview|display|render|complete model|full model|\bdemo\b', re.I)

# Gramos con el perfil normal de Slicer Next: cáscara (paredes + techo/suelo ≈ 0,9 mm) + 15 % de relleno
# por dentro. PLA ≈ 1,24 g/cm³.
def gramos_de(med):
    if not med.get('cm3'): return None
    v = med['cm3']; casc = med.get('cm2', 0) * 0.09
    usado = min(v, casc + max(v - casc, 0) * 0.15) if casc else v * 0.4
    return max(1, round(usado * 1.24))

# Tiempo aproximado en la Kobra S1 Max con el perfil normal (0,2 mm): unos 9 mm³ de plástico por segundo
# de media (paredes de fuera más despacio, desplazamientos…) y ~2 s más por cada capa. Más 6 min de calentar y nivelar por impresión.
PREPARAR_MIN = 6
def minutos(g, mm):
    if not g: return None
    capas = (mm[2] if mm else 0) / 0.2   # alto (Z) tal como viene el archivo
    return max(1, round((g / 1.24 * 1000 / 9 + capas * 2) / 60))

def clave_nombre(mid):  # clave en nombres_es.json: el nº de Thingiverse, o el id del modelo
    return mid[3:] if mid.startswith('tv-') else mid

def hacer():
    os.makedirs(MINI, exist_ok=True)
    rn = os.path.join(BIB, 'nombres_es.json')
    nombres = json.load(open(rn, encoding='utf-8')) if os.path.exists(rn) else {}
    cache = os.path.join(BIB, 'medidas_cache.json')
    if os.path.exists(cache) and not _CACHE:
        try: _CACHE.update(json.load(open(cache, encoding='utf-8')))
        except Exception: pass
    salida = []
    # Anycubic
    d = os.path.join(BIB, 'anycubic')
    if os.path.isdir(d):
        todos = os.listdir(d)
        for num, (nom, tema, nota) in ANYCUBIC.items():
            arch = sorted(os.path.join(d, f) for f in todos if f.startswith('ac-%s-' % num) and f.lower().endswith(MODELOS))
            foto = next((os.path.join(d, f) for f in todos if f.startswith('ac-%s-' % num) and f.lower().endswith(FOTOS)), None)
            if not arch: continue
            orig = re.sub(r'^ac-\d+-', '', os.path.splitext(os.path.basename(foto or arch[0]))[0]).split('+')[0]
            autor = sorted(set(re.findall(r'@([^_]+)_\d+', ' '.join(arch))))
            salida.append(ficha('anycubic-' + num, nom, orig, tema, 'Anycubic (regalo con la S1 Max)', ', '.join(autor),
                                'Gratis para uso personal', DRIVE_ANYCUBIC, d, arch, foto, nota,
                                'Varios colores: preparado para la S1 con el ACE'))
    # NASA
    d = os.path.join(BIB, 'nasa')
    if os.path.isdir(d):
        for m in sorted(os.listdir(d)):
            c = os.path.join(d, m)
            if not os.path.isdir(c): continue
            arch, fotos = [], []
            for raiz, _, fs in os.walk(c):
                for f in sorted(fs):
                    p = os.path.join(raiz, f)
                    if f.lower().endswith(MODELOS): arch.append(p)
                    elif f.lower().endswith(FOTOS): fotos.append(p)
            if not arch: continue
            id_ = 'nasa-' + re.sub(r'[^a-z0-9]+', '-', m.lower()).strip('-')
            salida.append(ficha(id_, nombre_es(m), m, tema_nasa(m), 'NASA', 'NASA', 'Dominio público (sin derechos de autor)',
                                'https://github.com/nasa/NASA-3D-Resources/tree/master/3D%20Printing/' + m.replace(' ', '%20'),
                                c, arch, fotos[0] if fotos else None, '', 'Un color (PLA)'))
    # Thingiverse (los trae thingiverse.py; cada carpeta tiene info.json)
    d = os.path.join(BIB, 'thingiverse')
    if os.path.isdir(d):
        presentes = set()
        for m in sorted(os.listdir(d)):
            c = os.path.join(d, m); inf = os.path.join(c, 'info.json')
            if not os.path.exists(inf): continue
            info = json.load(open(inf, encoding='utf-8'))
            arch = sorted(os.path.join(c, f) for f in os.listdir(c) if f.lower().endswith(MODELOS))
            if not arch: continue
            foto = os.path.join(c, 'foto.jpg') if os.path.exists(os.path.join(c, 'foto.jpg')) else None
            presentes.add(info['id'])
            salida.append(ficha('tv-' + info['id'], info.get('nombre_es') or info['nombre'], info['nombre'], info['tema'], 'Thingiverse',
                                info.get('autor', ''), info.get('licencia', ''), info.get('enlace', ''), c, arch, foto,
                                '%s «me gusta» en Thingiverse' % info.get('megusta', 0), 'Un color (PLA)'))
        # Lo que estaba antes y ya no está, lo borraste tú: no volver a traerlo
        antes = os.path.join(BIB, 'catalogo.json')
        if os.path.exists(antes):
            viejos = {x['id'][3:] for x in json.load(open(antes, encoding='utf-8'))['modelos'] if x['id'].startswith('tv-')}
            borrados = viejos - presentes
            if borrados:
                with open(os.path.join(d, 'quitados.txt'), 'a') as q: q.write(''.join(b + '\n' for b in sorted(borrados)))
    # Los míos
    d = os.path.join(BIB, 'mios')
    os.makedirs(d, exist_ok=True)
    for m in sorted(os.listdir(d)):
        c = os.path.join(d, m)
        if not os.path.isdir(c): continue
        arch = sorted(os.path.join(c, f) for f in os.listdir(c) if f.lower().endswith(MODELOS))
        foto = next((os.path.join(c, f) for f in sorted(os.listdir(c)) if f.lower().endswith(FOTOS)), None)
        if not arch: continue
        enlace = ''
        txt = os.path.join(c, 'enlace.txt')
        if os.path.exists(txt): enlace = open(txt, encoding='utf-8').read().strip()
        id_ = 'mio-' + re.sub(r'[^a-z0-9]+', '-', m.lower()).strip('-')
        salida.append(ficha(id_, m, m, 'Mis modelos', 'Míos', '', '', enlace, c, arch, foto))
    # Nombres en castellano (los de Thingiverse los traduce Claude; desde el programa se pueden cambiar)
    for x in salida:
        es = nombres.get(clave_nombre(x['id']))
        if es: x['nombre'] = es
        x['sinTraducir'] = x['id'].startswith('tv-') and not es
    # Miniaturas que ya no se usan
    vivas = {os.path.basename(x['foto']) for x in salida if x['foto']}
    for f in os.listdir(MINI):
        if f not in vivas: os.remove(os.path.join(MINI, f))
    json.dump(_CACHE, open(cache, 'w', encoding='utf-8'))
    json.dump({'actualizado': __import__('datetime').date.today().isoformat(), 'maquina': MAQUINA, 'modelos': salida},
              open(os.path.join(BIB, 'catalogo.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return salida

if __name__ == '__main__':
    s = hacer()
    print(len(s), 'modelos en el catálogo')
    for x in s:
        if x['cabe'] is False: print('  NO CABE:', x['nombre'], x['mm'])
        if not x['foto']: print('  SIN FOTO:', x['nombre'])
