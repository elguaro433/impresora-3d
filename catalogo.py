# Hace el catálogo de la biblioteca de modelos: biblioteca/catalogo.json + biblioteca/miniaturas/*.jpg
# Lee las carpetas de biblioteca/: anycubic (los 10 de Anycubic), nasa (uno por carpeta) y mios (los tuyos).
# Para añadir un modelo tuyo: crea biblioteca/mios/<Nombre>/ y mete dentro los .stl/.3mf y una foto (.jpg/.png).
# Uso: python catalogo.py   (el programa «Biblioteca 3D» lo llama solo al pulsar «Actualizar»)
import time, io, json, os, re, struct, zipfile
import piezas

AQUI = os.path.dirname(os.path.abspath(__file__))
BIB = os.path.join(AQUI, 'biblioteca')
MINI = os.path.join(BIB, 'miniaturas')
# De qué foto sale cada miniatura (para rehacerla si cambia la portada)
ORIGEN_MINI = os.path.join(BIB, 'miniaturas_origen.json')
_ORIGEN = json.load(open(ORIGEN_MINI, encoding='utf-8')) if os.path.exists(ORIGEN_MINI) else {}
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
    modelos = [n for n in z.namelist() if n.lower().endswith('.model')]
    # La escala de cada pieza (sin moverla): hay 3MF dibujados en pulgadas que se agrandan ×25,4 al colocarlos
    escala = {}
    principal = next((n for n in modelos if n.lower() == '3d/3dmodel.model'), None)
    if principal:
        xml = z.read(principal)
        comps = {}
        for o in re.finditer(rb'<object\b([^>]*)>(.*?)</object>', xml, re.S):
            oid = re.search(rb'\bid="(\d+)"', o.group(1)).group(1)
            for c in re.finditer(rb'<component\b([^>]*)/?>', o.group(2)):
                if b'p:path' in c.group(1): continue
                tf = re.search(rb'transform="([^"]+)"', c.group(1))
                comps.setdefault(oid, []).append((re.search(rb'objectid="(\d+)"', c.group(1)).group(1), _matriz(tf.group(1) if tf else None)[:3]))
        def bajar(oid, M, prof=0):  # piezas dentro de piezas: se multiplican las escalas hasta llegar a la malla
            if prof > 8: return
            if oid in comps:
                for cid, Mc in comps[oid]: bajar(cid, Mc @ M, prof + 1)
            else: escala.setdefault(oid, M)
        for a in re.findall(rb'<item\b([^>]*)/?>', xml):
            tf = re.search(rb'transform="([^"]+)"', a)
            bajar(re.search(rb'objectid="(\d+)"', a).group(1), _matriz(tf.group(1) if tf else None)[:3])
    for n in modelos:
        xml = z.read(n)
        for obj in re.finditer(rb'<object\b([^>]*)>(.*?)</object>', xml, re.S):
            mm = re.search(rb'<mesh>(.*?)</mesh>', obj.group(2), re.S)
            if not mm: continue
            m = mm.group(1)
            v = np.array(re.findall(rb'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"', m), dtype=float)
            t = np.array(re.findall(rb'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"', m), dtype=int)
            if not (len(v) and len(t)): continue
            M = escala.get(re.search(rb'\bid="(\d+)"', obj.group(1)).group(1)) if n == principal else None
            if M is not None:
                sv = np.linalg.svd(M, compute_uv=False)
                # Solo una escala igual en los 3 ejes (pulgadas, cm…): las estiradas son cubos modificadores de Cura
                if abs(sv[0] - 1) > 0.01 and sv[0] / max(sv[2], 1e-9) < 1.02: v = v @ M
            yield v[t]

# ── Un 3MF tal como se ve en Slicer Next: cada pieza en su sitio y con su color ──
def _matriz(txt):
    import numpy as np
    try:
        v = [float(x) for x in (txt or b'').split()]
        if len(v) == 12: return np.array(v).reshape(4, 3)
    except ValueError: pass
    return np.vstack([np.eye(3), np.zeros(3)])

def _estado_pintura(s):
    """Bambu/Anycubic guardan el color pintado de cada triángulo en «paint_color». Devuelve el nº de filamento (0 = el de la pieza)."""
    i = len(s) - 1
    while i >= 0:
        n = int(s[i], 16)
        if n & 3 == 0:  # hoja: este trozo es de un solo color
            st = n >> 2
            if st == 3 and i > 0: st = int(s[i - 1], 16) + 3
            return st
        i -= 1  # triángulo partido: miramos el primer trozo
    return 0

def malla_3mf_colocada(ruta):
    """(triángulos Nx3x3 colocados, colores Nx3 entre 0 y 1 o None)."""
    import numpy as np
    z = zipfile.ZipFile(ruta)
    modelos = {'/' + n: z.read(n) for n in z.namelist() if n.lower().endswith('.model')}
    if not modelos: return None, None
    principal = next((p for p in modelos if p.lower() == '/3d/3dmodel.model'), next(iter(modelos)))
    objetos = {}
    for path, xml in modelos.items():
        for o in re.finditer(rb'<object\b([^>]*)>(.*?)</object>', xml, re.S):
            oid = re.search(rb'\bid="(\d+)"', o.group(1)).group(1).decode()
            mm = re.search(rb'<mesh>(.*?)</mesh>', o.group(2), re.S)
            if mm:
                v = np.array(re.findall(rb'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"', mm.group(1)), dtype=float)
                tr = re.findall(rb'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"([^>]*)>', mm.group(1))
                if len(v) and tr:
                    idx = np.array([t[:3] for t in tr], dtype=int)
                    pint = []
                    for t in tr:
                        p = re.search(rb'paint_color="([0-9A-Fa-f]+)"', t[3])
                        pint.append(_estado_pintura(p.group(1).decode()) if p else 0)
                    objetos[(path, oid)] = ('malla', v[idx], np.array(pint))
            else:
                comps = []
                for c in re.finditer(rb'<component\b([^>]*)/?>', o.group(2)):
                    a = c.group(1)
                    cid = re.search(rb'objectid="(\d+)"', a).group(1).decode()
                    cp = re.search(rb'p:path="([^"]+)"', a)
                    tf = re.search(rb'transform="([^"]+)"', a)
                    comps.append((cp.group(1).decode() if cp else path, cid, _matriz(tf.group(1) if tf else None)))
                objetos[(path, oid)] = ('piezas', comps)
    # Filamento de cada pieza y colores de las bobinas (Metadata de Slicer Next / Bambu)
    extrusor, colores = {}, None
    try:
        cfg = z.read('Metadata/model_settings.config')
        for o in re.finditer(rb'<(object|part) id="(\d+)"[^>]*>(.*?)(?=<object |<part |</object>)', cfg, re.S):
            e = re.search(rb'key="extruder" value="(\d+)"', o.group(3))
            if e: extrusor[o.group(2).decode()] = int(e.group(1))
    except KeyError: pass
    try:
        ps = json.loads(z.read('Metadata/project_settings.config'))
        colores = [tuple(int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)) for c in ps.get('filament_colour', []) if len(c) >= 7]
    except Exception: pass
    tris, cols = [], []
    def poner(clave, M, ext, prof=0):
        ob = objetos.get(clave)
        if not ob or prof > 8: return
        ext = extrusor.get(clave[1], ext)
        if ob[0] == 'malla':
            t = ob[1].reshape(-1, 3) @ M[:3] + M[3]
            tris.append(t.reshape(-1, 3, 3))
            cols.append(np.where(ob[2] > 0, ob[2], ext or 1))
        else:
            for cp, cid, Mc in ob[1]:
                Mt = np.vstack([Mc[:3] @ M[:3], Mc[3] @ M[:3] + M[3]])
                poner((cp, cid), Mt, ext, prof + 1)
    grupos = []  # una entrada por pieza del «build»
    for a in re.findall(rb'<item\b([^>]*)/?>', modelos[principal]):
        if b'printable="0"' in a: continue
        oid = re.search(rb'objectid="(\d+)"', a).group(1).decode()
        tf = re.search(rb'transform="([^"]+)"', a)
        antes = len(tris)
        poner((principal, oid), _matriz(tf.group(1) if tf else None), 0)
        if len(tris) > antes: grupos.append((antes, len(tris)))
    # Las piezas pueden estar repartidas en varias placas, muy lejos unas de otras:
    # se juntan en filas sobre la cama (como «Ordenar» en el slicer), cada una apoyada en el suelo.
    if len(grupos) > 1:
        cajas = []
        for i, j in grupos:
            p = np.concatenate([t.reshape(-1, 3) for t in tris[i:j]])
            cajas.append((p.min(0), p.max(0)))
        ancho_fila = max(250, (sum((mx - mn)[0] * (mx - mn)[1] for mn, mx in cajas) ** .5) * 1.3)
        x = y = alto_fila = 0; hueco = 8
        for (i, j), (mn, mx) in sorted(zip(grupos, cajas), key=lambda g: -(g[1][1] - g[1][0])[1]):
            w, h = (mx - mn)[:2]
            if x > 0 and x + w > ancho_fila: x, y, alto_fila = 0, y + alto_fila + hueco, 0
            mover = np.array([x - mn[0], y - mn[1], -mn[2]])
            for k in range(i, j): tris[k] = tris[k] + mover
            x += w + hueco; alto_fila = max(alto_fila, h)
    if not tris:  # sin «build»: todas las mallas tal cual
        for clave, ob in objetos.items():
            if ob[0] == 'malla': tris.append(ob[1]); cols.append(np.ones(len(ob[1]), dtype=int))
    if not tris: return None, None
    T = np.concatenate(tris); E = np.concatenate(cols)
    if not colores: return T, None
    paleta = np.array(colores + [colores[0]] * 16)
    return T, paleta[np.clip(E - 1, 0, len(paleta) - 1)]

def _malla_obj(ruta):
    """Triángulos de un OBJ (las caras de más de 3 lados se parten en abanico)."""
    import numpy as np
    vs, tris = [], []
    for linea in open(ruta, encoding='latin-1'):
        if linea.startswith('v '):
            vs.append([float(x) for x in linea.split()[1:4]])
        elif linea.startswith('f '):
            idx = [int(t.split('/')[0]) for t in linea.split()[1:]]
            idx = [i - 1 if i > 0 else len(vs) + i for i in idx]
            for k in range(1, len(idx) - 1): tris.append((idx[0], idx[k], idx[k + 1]))
    if not tris: return None
    return np.array(vs, dtype=float)[np.array(tris)]

def medir(ruta):
    """{'mm': [x, y, z], 'cm3': volumen} de un STL o 3MF; None si no se puede."""
    try:
        import numpy as np
        if ruta.lower().endswith('.stl'):
            mallas = [_malla_stl(open(ruta, 'rb').read())]
        elif ruta.lower().endswith('.3mf'):
            mallas = list(_mallas_3mf(ruta))
        elif ruta.lower().endswith('.obj'):
            mallas = [_malla_obj(ruta)]
        else:
            return None
        mallas = [m for m in mallas if m is not None and len(m)]
        if not mallas: return None
        todo = np.concatenate(mallas)
        pts = todo.reshape(-1, 3)
        # Un archivo de 13 metros viene en otra unidad: se pasa a un tamaño razonable.
        # (Los diminutos, en pulgadas o metros, se deciden en ficha() mirando todo el modelo.)
        esc, mayor = 1.0, float((pts.max(0) - pts.min(0)).max())
        if mayor > 2000:
            while mayor * esc > 500: esc /= 10
        if esc != 1:
            mallas = [m * esc for m in mallas]; todo = todo * esc; pts = todo.reshape(-1, 3)
        vol = sum(abs(float(np.einsum('ij,ij->i', m[:, 0], np.cross(m[:, 1], m[:, 2])).sum())) / 6 for m in mallas)
        area = sum(float(np.linalg.norm(np.cross(m[:, 1] - m[:, 0], m[:, 2] - m[:, 0]), axis=1).sum()) / 2 for m in mallas)
        # Voladizos: caras que miran hacia abajo más de 45° y no están apoyadas en la cama → piden soportes
        suelo = pts[:, 2].min()
        cr = np.cross(todo[:, 1] - todo[:, 0], todo[:, 2] - todo[:, 0])
        largo = np.linalg.norm(cr, axis=1); ok = largo > 0
        nz = np.zeros(len(cr)); nz[ok] = cr[ok, 2] / largo[ok]
        al_aire = (nz < -0.75) & (todo[:, :, 2].min(1) > suelo + 0.4)
        sop = float(largo[al_aire].sum()) / 2 / 100
        r = (lambda x: round(x, 1)) if mayor >= 15 else (lambda x: float('%.4g' % x))  # los diminutos, sin perder cifras (por si hay que agrandarlos)
        return {'mm': [r(float(x)) for x in (pts.max(0) - pts.min(0))], 'cm3': r(vol / 1000),
                'cm2': r(area / 100), 'sop': r(sop), 'esc': esc, 'v': 2}
    except Exception:
        return None

_CACHE = {}
# Más rápido (08/12): cada archivo se mira una sola vez por vuelta, y las rutas relativas se cortan sin os.path.relpath (lento en Windows)
_STAT = {}
def _stat(ruta):
    st = _STAT.get(ruta)
    if st is None: st = _STAT[ruta] = os.stat(ruta)
    return st
def _rel(p, base):
    b = base.rstrip('\\/') + os.sep
    return p[len(b):] if p.startswith(b) else os.path.relpath(p, base)

def medir_con_cache(ruta):
    st = _stat(ruta); k = '%s|%d|%d' % (_rel(ruta, BIB), st.st_size, int(st.st_mtime))
    v = _CACHE.get(k)
    raro = v and v.get('v') != 2 and v.get('mm') and not (15 <= max(v['mm']) <= 2000)  # medido antes de cambiar la unidad
    obj_sin_medir = v is None and ruta.lower().endswith('.obj')  # antes no se leían los OBJ
    tmf_viejo = v is not None and ruta.lower().endswith('.3mf') and not v.get('e4')  # antes no se aplicaba la escala de las piezas del 3MF
    if k not in _CACHE or (v and 'sop' not in v) or raro or obj_sin_medir or tmf_viejo:
        _CACHE[k] = medir(ruta)
        if _CACHE[k] and ruta.lower().endswith('.3mf'): _CACHE[k]['e4'] = 1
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

_PIEZAS_ES = {}
_SURTIDOS = None
def ficha(id_, nombre, original, tema, fuente, autor, licencia, enlace, carpeta, archivos, foto, nota='', colores=''):
    rel = lambda p: _rel(p, AQUI).replace('\\', '/')
    mini = os.path.join(MINI, id_ + '.jpg')
    try:
        # Se rehace si la foto es más nueva o si ahora la portada es OTRA foto (aunque sea más antigua)
        if foto and os.path.exists(mini) and os.path.getmtime(mini) >= os.path.getmtime(foto) \
                and _ORIGEN.get(id_) == rel(foto): pass
        elif foto: miniatura(foto, mini); _ORIGEN[id_] = rel(foto)
        elif archivos and archivos[0].lower().endswith('.3mf') and foto_de_3mf(archivos[0]): miniatura(foto_de_3mf(archivos[0]), mini)
        else: mini = None
    except Exception as e:
        print('  sin miniatura:', id_, e); mini = None
    arch, mayor = [], None
    fil, fil_txt = filamento(original + ' ' + nombre, tema, colores)
    rf = os.path.join(BIB, 'filamentos_es.json')   # plástico puesto a mano tras leer la descripción del autor
    f_fil = (json.load(open(rf, encoding='utf-8')) if os.path.exists(rf) else {}).get(id_[3:] if id_.startswith('tv-') else id_)
    if f_fil: fil, fil_txt = f_fil
    es_jarron = bool(re.search(r'\bvases?\b|jarr[oó]n', original + ' ' + nombre, re.I))
    meds = {a: dict(medir_con_cache(a) or {}) for a in archivos}
    # Si TODAS las piezas miden menos de 8 mm, el modelo viene en pulgadas (o en metros si < 1 mm).
    # (Entre 8 y 15 mm puede ser de verdad pequeño: una pinza, un tapón de válvula… no se toca.)
    medidos = [m for m in meds.values() if m.get('mm')]
    # Escala puesta a mano (biblioteca/escalas_es.json, nº de Thingiverse → factor) cuando la regla no lo adivina
    re_ = os.path.join(BIB, 'escalas_es.json')
    f_mano = (json.load(open(re_, encoding='utf-8')) if os.path.exists(re_) else {}).get(id_[3:] if id_.startswith('tv-') else id_)
    if medidos and (f_mano or all(max(m["mm"]) < 8 for m in medidos)):
        f = float(f_mano) if f_mano else 1000.0 if max(max(m['mm']) for m in medidos) < 1 else 25.4   # < 1 mm: venía en metros
        for m in medidos:
            m['mm'] = [round(v * f, 1) for v in m['mm']]
            m['cm3'] = round(m.get('cm3', 0) * f ** 3, 1); m['cm2'] = round(m.get('cm2', 0) * f ** 2, 1)
            m['sop'] = round(m.get('sop', 0) * f ** 2, 1); m['esc'] = f
    aviso_unidad = ''
    escalas = {m.get('esc', 1) for m in medidos if m.get('esc', 1) != 1}
    if escalas:
        f = escalas.pop()
        txt = ('al %s %%' % ('%g' % (f * 100)).replace('.', ',')) if f != 25.4 else 'en pulgadas: escálalo al 2540 %'
        if f == 1000: txt = 'en metros: escálalo al 100000 %'
        elif f == 10: txt = 'en centímetros: escálalo al 1000 %'
        elif f != 25.4: txt = 'en otra unidad: escálalo ' + txt
        aviso_unidad = 'Los archivos originales vienen en otra unidad: al abrirlo desde aquí ya sale a su tamaño real.'
    todo_muestra = all(MUESTRA.search(os.path.basename(a).replace('_', ' ').replace('-', ' ')) for a in archivos)
    for a in archivos:
        med = meds[a]
        m = med.get('mm')
        if m:
            mayor = m if not mayor else [max(x, y) for x, y in zip(mayor, m)]
        g = gramos_de(med)
        # Jarrón macizo: se imprime en modo jarrón (una sola pared de 0,45 mm), no relleno
        if g and es_jarron and med.get('cm2') and med['cm3'] / med['cm2'] > 0.5:
            g = max(1, round(med['cm2'] * 0.045 * 1.24))
        muestra = bool(MUESTRA.search(os.path.basename(a).replace('_', ' ').replace('-', ' ')))
        if muestra and todo_muestra: muestra = False   # un único «Shark_Assembly.stl»: es lo que se imprime
        mins = None if muestra else minutos(g, m, fil)
        lam = None if muestra else laminado(a, med)
        if lam:   # tiempo y gramos reales del Anycubic Slicer Next (laminado en PLA)
            mins = max(1, round(lam['min'] * VELOCIDAD_FIL.get(fil, 1)))
            if lam.get('g'): g = max(1, round(lam['g']))
        arch.append({'nombre': os.path.basename(a), 'ruta': rel(a), 'mb': round(_stat(a).st_size / 1e6, 2), 'mm': m,
                     'g': None if muestra else g, 'min': mins, 'muestra': muestra, 'laminado': bool(lam),
                     'cabe': cabe_en_maquina(m), 'sop': med.get('sop') or 0, 'esc': med.get('esc', 1)})
    # Para qué es cada archivo (principal, x2, otra versión, repuesto, montado) y cuáles se imprimen
    info_piezas = piezas.analizar(arch, original)
    # Colecciones (tallas, fuentes, colores…): de entrada se marca solo lo puesto a mano
    # (biblioteca/colecciones_es.json, nº de Thingiverse o pr-id → expresión con los archivos a imprimir)
    if _SURTIDOS is None:
        rc = os.path.join(BIB, 'colecciones_es.json')
        globals()['_SURTIDOS'] = json.load(open(rc, encoding='utf-8')) if os.path.exists(rc) else {}
    patron = _SURTIDOS.get(id_[3:] if id_.startswith('tv-') else id_)
    if patron and any(re.search(patron, x['nombre'], re.I) for x in arch):
        for x in arch:
            if x.get('muestra') or x.get('rol') == 'cad': continue
            si = bool(re.search(patron, x['nombre'], re.I))
            x['imprimir'] = si
            if not si and x.get('rol') not in ('montado', 'repuesto'): x['rol'] = 'version'
            elif si and x.get('rol') == 'version': x['rol'] = 'pieza'
        info_piezas['versiones'] = True
    # Nombre en castellano de cada pieza: puesto a mano (biblioteca/piezas_es.json, por ruta);
    # si el modelo tiene un solo archivo, la pieza se llama como el modelo; «1», «B»… → «Pieza 1», «Pieza B»
    if not _PIEZAS_ES:
        rp = os.path.join(BIB, 'piezas_es.json')
        _PIEZAS_ES.update(json.load(open(rp, encoding='utf-8')) if os.path.exists(rp) else {'': ''})
    for x in arch:
        mano = _PIEZAS_ES.get(x['ruta'])
        if mano: x['es'] = mano
        elif len(arch) == 1: x['es'] = nombre
        elif not x.get('es'):
            corto = ' '.join(piezas.palabras(x['nombre']))
            m_ = re.fullmatch(r'(?i)(?:part|piece|parte)?\s*([\dA-Z]{1,2})', corto)
            if m_: x['es'] = 'Pieza ' + m_.group(1)
    usar = [x for x in arch if x['imprimir']]
    medidas = [x['mm'] for x in (usar or arch) if x['mm']]
    if medidas: mayor = [max(v) for v in zip(*medidas)]
    # Cabe si cada pieza cabe en la máquina (se puede girar: se comparan las medidas ordenadas)
    cabe = all(x['cabe'] is not False for x in usar) if usar else None
    ncol = max([colores_3mf(a) for a in archivos if a.lower().endswith('.3mf')] or [1])
    gramos = sum((x['g'] or 0) * x['veces'] for x in usar) or None
    camas = tiradas(usar)
    total_min = (sum((x['min'] or 0) * x['veces'] for x in usar) + PREPARAR_MIN * camas) if any(x['min'] for x in usar) else None
    mayor_min = (max(x['min'] or 0 for x in usar) + PREPARAR_MIN) if total_min else None
    soportes = max([x['sop'] for x in usar] or [0])
    if carpeta and os.path.exists(os.path.join(carpeta, 'familia.txt')): soportes = 0   # piezas planas hechas a medida (11/12)
    dif = dificultad(usar, ncol, fil, total_min, soportes, cabe)
    kb = kobra(arch, cabe, fil, ncol, total_min)
    if aviso_unidad: kb['consejos'].insert(0, aviso_unidad)
    return {'id': id_, 'nombre': nombre, 'original': original, 'tema': tema, 'fuente': fuente, 'autor': autor,
            'licencia': licencia, 'enlace': enlace, 'carpeta': rel(carpeta), 'foto': (rel(mini) + '?v=%d' % int(os.path.getmtime(mini))) if mini else '',  # ?v=: si cambia la foto, el navegador no enseña la vieja
            'fotoGrande': rel(foto) if foto and os.path.exists(foto) else '',
            'archivos': arch, 'mm': mayor, 'cabe': cabe, 'nota': nota, 'colores': colores,
            'mb': round(sum(x['mb'] for x in arch), 1), 'filamento': fil, 'filamentoTxt': fil_txt, 'filamentoModelo': MODELO_FIL[fil],
            'gramos': gramos, 'euros': round(gramos * PRECIO_KG[fil] / 1000, 2) if gramos else None,
            'minutos': total_min, 'minutosPieza': mayor_min, 'verTodo': True, 'gramosVista': gramos,
            'piezasImprimir': sum(x['veces'] for x in usar), 'tiradas': camas,
            'opciones': info_piezas['opciones'], 'versiones': info_piezas['versiones'],
            'soportes': soportes > 2, 'dificultad': dif,
            'nColores': ncol, 'kobra': kb}

# ── Cuántas tiradas (camas llenas) hacen falta para imprimir todas las piezas ──
def colocar_en_camas(huellas, cama=MAQUINA[0], hueco=6):
    """huellas: [(ancho, fondo)]. Devuelve [(nº de cama, x, y)] por pieza (lado largo en X).
    Rellena los huecos libres antes de empezar otra cama (como hace «Ordenar» en Slicer Next)."""
    sitio = [None] * len(huellas)
    lado = cama + hueco                      # cada pieza ocupa su tamaño + el hueco; en el borde no hace falta hueco
    camas = []                               # por cama: lista de rectángulos libres (x, y, ancho, fondo)
    orden = sorted(range(len(huellas)), key=lambda i: -(huellas[i][0] * huellas[i][1]))
    for i in orden:
        w, h = sorted(huellas[i], reverse=True)
        w, h = min(w, cama) + hueco, min(h, cama) + hueco
        mejor = None
        for n, libres in enumerate(camas):
            for (x, y, a, f) in libres:
                if w <= a and h <= f:
                    nota = (min(a - w, f - h), y, x)          # el hueco que mejor encaja
                    if mejor is None or (n, nota) < (mejor[0], mejor[1]): mejor = (n, nota, x, y)
            if mejor: break
        if mejor is None:
            camas.append([(0, 0, lado, lado)]); n, x, y = len(camas) - 1, 0, 0
        else:
            n, _, x, y = mejor
        sitio[i] = (n, x, y)
        # Partir los rectángulos libres que pisa la pieza
        nuevos = []
        for (fx, fy, a, f) in camas[n]:
            if x >= fx + a or x + w <= fx or y >= fy + f or y + h <= fy: nuevos.append((fx, fy, a, f)); continue
            if x > fx: nuevos.append((fx, fy, x - fx, f))
            if x + w < fx + a: nuevos.append((x + w, fy, fx + a - x - w, f))
            if y > fy: nuevos.append((fx, fy, a, y - fy))
            if y + h < fy + f: nuevos.append((fx, y + h, a, fy + f - y - h))
        camas[n] = [r for r in nuevos if not any(o != r and o[0] <= r[0] and o[1] <= r[1] and o[0] + o[2] >= r[0] + r[2]
                                                  and o[1] + o[3] >= r[1] + r[3] for o in nuevos)]
    return sitio

def tiradas(usar):
    huellas = [tuple(x['mm'][:2]) for x in usar if x['mm'] for _ in range(x['veces'])]
    if not huellas: return 1
    return max(s[0] for s in colocar_en_camas(huellas)) + 1

# ── Dificultad para alguien que empieza: 🟢 fácil, 🟡 media, 🔴 difícil ──
def dificultad(usar, ncol, fil, total_min, soportes, cabe):
    puntos, porque = 0, []
    if soportes > 8: puntos += 2; porque.append('necesita soportes')
    elif soportes > 2: puntos += 1; porque.append('puede necesitar soportes')
    n = sum(x['veces'] for x in usar)
    if n > 10: puntos += 2; porque.append('%d piezas que montar' % n)
    elif n > 3: puntos += 1; porque.append('%d piezas que montar' % n)
    if ncol > 4: puntos += 2; porque.append('%d colores (más que el ACE)' % ncol)
    elif ncol > 1: puntos += 1; porque.append('%d colores' % ncol)
    if fil == 'TPU': puntos += 2; porque.append('filamento flexible')
    elif fil == 'PETG': puntos += 1; porque.append('PETG')
    if total_min and total_min > 24 * 60: puntos += 2; porque.append('más de un día')
    elif total_min and total_min > 6 * 60: puntos += 1; porque.append('más de 6 horas')
    if cabe is False: puntos += 2; porque.append('hay que escalarlo')
    nivel = 'Fácil' if puntos <= 1 else 'Media' if puntos <= 3 else 'Difícil'
    return {'nivel': nivel, 'porque': porque}

# ── ¿Sirve para la Kobra S1 Max Combo? (cama 350 × 350 × 350, boquilla 0,4, ACE Pro de 4 bobinas, hasta 320 °C) ──
def cabe_en_maquina(mm):
    return all(a <= b for a, b in zip(sorted(mm), sorted(MAQUINA))) if mm else None

def colores_3mf(ruta):
    """Cuántos filamentos (colores) usa un 3MF preparado en Slicer Next / Bambu."""
    try:
        ps = json.loads(zipfile.ZipFile(ruta).read('Metadata/project_settings.config'))
        return max(1, len(ps.get('filament_colour', [])))
    except Exception:
        return 1

# Perfiles de Slicer Next: cuánto tarda cada uno comparado con el normal (0,20 mm)
PERFILES = [('Rápido (0,28 mm)', 0.65), ('Normal (0,20 mm)', 1.0), ('Fino (0,12 mm)', 1.7)]
def kobra(arch, cabe, fil, ncol, minutos_vista):
    avisos = []
    if cabe is False:
        grandes = [x for x in arch if x['cabe'] is False and not x['muestra']]
        nombres = ', '.join(x['nombre'] for x in grandes[:3])
        # Escala que lo hace caber (girándolo como haga falta), redondeada hacia abajo a 5 %
        esc = min([min(b / a for a, b in zip(sorted(x['mm']), sorted(MAQUINA)) if a) for x in grandes if x.get('mm')] or [0])
        pct = int(esc * 100 // 5 * 5)
        if pct >= 60:
            avisos.append('No cabe entero (%s): en Slicer Next escálalo al %d %% y ya cabe.' % (nombres, pct))
        elif pct:
            avisos.append('Es muy grande (%s): para que quepa habría que dejarlo al %d %%. Mejor córtalo en trozos '
                          'en Slicer Next (botón «Cortar») y pégalos después.' % (nombres, pct))
        else:
            avisos.append('Mide más de 35 cm (%s): en Slicer Next escálalo o córtalo en trozos.' % nombres)
    if ncol > 4:
        avisos.append('Usa %d colores y tu ACE Pro tiene 4 huecos: o juntas colores, o te pedirá cambiar bobinas a mano.' % ncol)
    if fil == 'TPU':
        avisos.append('TPU: mételo directo a la impresora (no por el ACE) y usa el perfil de TPU, más lento.')
    consejos = []
    if fil == 'PETG':
        consejos.append('PETG: placa limpia (sin grasa) y perfil de PETG de Slicer Next; va algo más lento que el PLA.')
    if minutos_vista and minutos_vista > 24 * 60:
        avisos.append('Impresión de más de un día: mejor con el perfil «Rápido» o por trozos.')
    tiempos = [{'perfil': p, 'min': round(minutos_vista * f)} for p, f in PERFILES] if minutos_vista else []
    return {'apto': cabe is not False, 'avisos': avisos, 'consejos': consejos, 'tiempos': tiempos,
            'ace': ncol > 1, 'colores': ncol}

# Archivos que son el modelo ya montado (para ver cómo queda), no piezas para imprimir
MUESTRA = re.compile(r'assembly|not ?for ?print|unprintable|do ?not ?print|\breference\b|montad|\bbuilt\b|with cans|preview|display|render|complete model|full model|\bdemo\b|for ?demo|gallery', re.I)

# Gramos con el perfil normal de Slicer Next: cáscara (paredes + techo/suelo ≈ 0,9 mm) + 15 % de relleno
# por dentro. PLA ≈ 1,24 g/cm³.
def gramos_de(med):
    if not med.get('cm3'): return None
    v = med['cm3']; casc = med.get('cm2', 0) * 0.09
    mm = med.get('mm') or []
    caja = mm[0] * mm[1] * mm[2] / 1000 if len(mm) == 3 else 0
    if caja and v > caja:   # malla rota (capas repetidas o solapadas): el volumen no puede pasar del de su caja
        r = caja * 0.5 / v; v *= r; casc *= r
    usado = min(v, casc + max(v - casc, 0) * 0.15) if casc else v * 0.4
    return max(1, round(usado * 1.24))

# Tiempo aproximado en la Kobra S1 Max con el perfil normal (0,2 mm): unos 9 mm³ de plástico por segundo
# de media (paredes de fuera más despacio, desplazamientos…) y ~2 s más por cada capa. Más 6 min de calentar y nivelar por impresión.
PREPARAR_MIN = 6
# El PETG, el ASA y sobre todo el TPU se imprimen más despacio que el PLA.
VELOCIDAD_FIL = {'PLA': 1.0, 'PETG': 1.3, 'ASA': 1.2, 'TPU': 2.5}
# Ajuste medido (07/12/2026) contra el Anycubic Slicer Next en 518 piezas: la cuenta de arriba
# se quedaba corta, el laminador da de media 1,5 veces más. Solo se usa si la pieza no está laminada.
AJUSTE_LAMINADOR = 1.5
def minutos(g, mm, fil='PLA'):
    if not g: return None
    capas = (mm[2] if mm else 0) / 0.2   # alto (Z) tal como viene el archivo
    return max(1, round((g / 1.24 * 1000 / 9 + capas * 2) / 60 * VELOCIDAD_FIL.get(fil, 1) * AJUSTE_LAMINADOR))

# Resultados del laminador (biblioteca/laminado_cache.json): ruta|tamaño|fecha|escala|soportes → {ok, min, g}
_LAMINADO = {}
def laminado(ruta, med):
    if not _LAMINADO:
        rl = os.path.join(BIB, 'laminado_cache.json')
        _LAMINADO.update(json.load(open(rl, encoding='utf-8')) if os.path.exists(rl) else {'': {}})
    st = _stat(ruta)
    k = '%s|%d|%d|%g|%d' % (_rel(ruta, AQUI).replace('\\', '/'),st.st_size, int(st.st_mtime), med.get('esc', 1), (med.get('sop') or 0) > 2)
    r = _LAMINADO.get(k)
    return r if r and r.get('ok') and r.get('min') else None

# ── Cuándo se publicó cada modelo en Thingiverse ──
# Los números de Thingiverse van creciendo con el tiempo: con estas fechas reales (sacadas de la API el 07/12/2026)
# se calcula la del resto. Los que se bajan ahora ya traen su fecha exacta («fecha» en info.json).
_FECHAS_ID = [(255, '2008-12-19'), (22018, '2012-04-25'), (71235, '2013-04-07'), (192211, '2013-11-28'), (325294, '2014-05-12'),
              (497948, '2014-10-12'), (669272, '2015-02-06'), (901259, '2015-06-27'), (1084182, '2015-10-21'), (1360345, '2016-02-22'),
              (1597716, '2016-05-30'), (1779274, '2016-09-22'), (2020668, '2017-01-07'), (2299812, '2017-05-06'), (2507060, '2017-08-29'),
              (2787075, '2018-02-09'), (2933691, '2018-05-27'), (3113398, '2018-09-21'), (3432384, '2019-03-02'), (3931969, '2019-10-22'),
              (4601489, '2020-09-20'), (4786176, '2021-03-07'), (5264499, '2022-02-26'), (6055169, '2023-05-31'), (6857162, '2024-12-04'),
              (7411115, '2026-09-17'), (7447465, '2026-12-07')]
def fecha_por_numero(n):
    import datetime as dt
    d = lambda f: dt.date.fromisoformat(f).toordinal()
    for (a, fa), (b, fb) in zip(_FECHAS_ID, _FECHAS_ID[1:]):
        if n <= b:
            k = max(0, min(1, (n - a) / (b - a)))
            return dt.date.fromordinal(round(d(fa) + k * (d(fb) - d(fa)))).isoformat()
    return _FECHAS_ID[-1][1]

# ── Secciones para encontrar lo mejor (Emmanuel, 07/12; revisado 08/12: antes eran listas fijas de 60 y 100) ──
#   tendencia: publicado en el último año y con más de 100 «me gusta» al mes (lo que gusta AHORA)
#   novedad:   publicado en los últimos 3 meses
#   reciente:  entró en la biblioteca en las últimas 24 horas
#   top:       los clásicos de siempre: más de 10 000 «me gusta»
def secciones(modelos):
    import datetime as dt, time
    hoy = dt.date.today()
    hace1 = (hoy - dt.timedelta(days=365)).isoformat()
    hace3m = (hoy - dt.timedelta(days=91)).isoformat()
    ayer = time.time() - 86400
    for m in modelos:
        m['secciones'] = []
        pub = m.get('publicado')
        if pub:
            meses = max(2, (hoy - dt.date.fromisoformat(pub)).days / 30.4)
            m['ritmo'] = round((m.get('megusta') or 0) / meses, 1)   # «me gusta» al mes
            if pub >= hace1 and m['ritmo'] >= 100: m['secciones'].append('tendencia')
            if pub >= hace3m: m['secciones'].append('novedad')
        if (m.get('llegada') or 0) >= ayer: m['secciones'].append('reciente')
        if (m.get('megusta') or 0) >= 10000: m['secciones'].append('top')
    # «Antiguos» (Emmanuel, 07/12: «limpiar lo viejo»): no se borran, se esconden y hay un botón para verlos.
    # Publicados antes de 2017 con menos de 3000 «me gusta», o hasta 2019 si la portada es solo un render.
    # Nunca los útiles (repuestos, herramientas, electrónica, impresora, coche) ni los 100 clásicos.
    UTILES = {'Repuestos de coche', 'Para la impresora 3D', 'Herramientas', 'Electrónica', 'Coche y taller'}
    for m in modelos:
        pub = m.get('publicado') or ''
        # Los de filamento especial (TPU, ASA, brilla, madera, seda) se pidieron a propósito (08/12): siempre a la vista
        especial = m.get('filamento') in ('TPU', 'ASA') or re.search(r'oscuridad|madera|seda', m.get('filamentoTxt') or '')
        m['antiguo'] = bool(pub and not especial and m['id'] not in _MECANISMOS and m['tema'] not in UTILES and 'top' not in m['secciones'] and
                            ((pub < '2017-01-01' and (m.get('megusta') or 0) < 3000) or (pub < '2020-01-01' and m.get('portadaRender'))))

# ── Colecciones (Emmanuel, 07/12): grupos listos para elegir sin buscar ──
# Cada modelo puede estar en varias. Se decide por el tema, el nombre (castellano y original), el tiempo y los colores.
_MECANISMOS = {'tv-' + x for x in (
    # relojes y tourbillons
    '328569 1249221 2751917 3415296 3894352 2845522 3078909 3524448 6285769 1739676 3061474 1891599 1624844 3364860 7266806 5358036 '
    # motores
    '1911808 1643878 3006071 2537602 3604214 3652570 392115 3014536 278422 644933 1327093 3432558 6710929 4575774 '
    # transmisiones y engranajes
    '1344716 1719594 2116304 2375916 219779 2995199 478913 356169 713815 34778 '
    # otros: planetario, calculadoras, andadores
    '4613061 1943171 1821540 48087 3073375 '
    # (13/12) más relojes que funcionan: calendario perpetuo, Ginebra, 7 segmentos, Triaxial II, reloj de buceo de mesa
    '6227085 5980536 7008738 6512301 6617288 5437453 2761730 619550 3677946').split()} | {'pr-1054427', 'pr-1457586'}
_NO_JUGUETE = ('Herramientas', 'Electrónica', 'Para la impresora 3D', 'Lámparas y luz', 'Repuestos de coche', 'Coche y taller', 'Oficina y escritorio')
_COLECCIONES = [
    ('regalo', lambda m, t: m['tema'] in ('Regalos y llaveros', 'Joyas y moda') or
        re.search(r'gift|regalo|keychain|llavero|\bvase|jarr[oó]n|\blamp|l[aá]mpara|lithophane|litofan|planter|maceta|bookmark|marcap', t)),
    # (08/12) sin bustos ni estatuas de adultos, y sin lámparas o herramientas «articuladas»
    ('ninos', lambda m, t: not re.search(r'\bbust\b|busto|statue|estatua', t) and (m['tema'] in ('Juguetes y figuras', 'Niños y aprender', 'Personajes') or
        m['tema'] not in _NO_JUGUETE and re.search(r'articulated|articulad|\bflexi\b|fidget|\btoys?\b|juguete|puzzle|puzle|marble|canica', t))),
    ('casa', lambda m, t: m['tema'] in ('Casa y cocina', 'Oficina y escritorio', 'Jardín y exteriores', 'Mascotas', 'Móvil y gadgets') and
        not re.search(r'figur|statue|\bbust\b|busto', t)),
    ('coche', lambda m, t: m['tema'] in ('Repuestos de coche', 'Coche y taller') or re.search(r'\bcar\b|\bcoche\b|\bford\b|automotive', t)),
    ('fiestas', lambda m, t: m['tema'] == 'Navidad y fiestas' or re.search(r'christmas|navidad|halloween|easter|pascua|advent|adviento', t)),
    ('montado', lambda m, t: re.search(r'print[- ]?in[- ]?place|no assembly|sin montar|sale montad|se imprime montad|articulated|articulad|\bflexi\b', t)),
    # (08/12) «juego de galgas / llaves / vasos» son herramientas, no juegos
    ('juegos', lambda m, t: not re.search(r'juego de (tronos|ba[ñn]o)|altavoz|speaker', t) and m['tema'] == 'Juegos de mesa' or
        m['tema'] not in _NO_JUGUETE and re.search(r'chess|ajedrez|dice|dados?|dice tower|card game|juego|games?|board ?game|domin[oó]|checkers|damas|tic ?tac ?toe|tres en raya|maze|laberinto|marble run|rubber band gun|pistola de gomas|catapult|cat[aá]pulta|yo-?yo|spinning top|peonza|trompo|puzzle|puzle|rompecabezas|cubo de rubik|rubik', t) and not re.search(r'juego de (tronos|ba[ñn]o)|altavoz|speaker', t)),
    # (11/12) lo hecho con los nombres de Emmanuel, Emiliano y Elibel
    ('familia', lambda m, t: m['tema'] == 'Mis modelos' and re.search(r'emmanuel|emiliano|elibel|familia d[ií]az|dado de caritas', t)),
    ('rapido', lambda m, t: m.get('minutos') and m['minutos'] <= 60),
    ('colores', lambda m, t: (m.get('nColores') or 1) > 1 or re.search(r'multi ?colou?r|varios colores|dos colores|two ?colou?r', t)),
    # (13/12/2026) ⚙️ Mecanismos de verdad, elegidos a mano: relojes con escape, tourbillons, motores, diferenciales, cajas de cambios
    ('mecanismos', lambda m, t: m['id'] in _MECANISMOS or m['id'].startswith('mio-') and
        re.search(r'tourbillon|escapement|escape de reloj|reloj mec[aá]nico|engine|motor de|differential|diferencial|gearbox|caja de cambios|planetar|miyota|nh35|reloj de pulsera|watch', t)),
]
# ── «🖨️ Mi impresora 3D» (Emmanuel, 11/12/2026): todo lo de la impresora junto, por apartados ──
# Solo lo que vale para su Anycubic Kobra S1 Max: fuera las piezas hechas para otras impresoras (Ender, Prusa…)
_OTRA_IMPRESORA = r'ender|anet|\bcr-?\d|prusa|creality|tevo|ultimaker|bambu|\bx1c?\b|\bp1[ps]\b|\ba1\b|voron|sovol|elegoo|neptune|' \
    r'flashforge|adventurer|monoprice|maker ?select|kobra (?:2|3|neo|go|max|plus)\b|kobra 2|vyper|4max|mega|core ?one|\bmk[34]\b|ad5x|ikea lack|lack enclosure|cerramiento|enclosure|d-bot|hypercube|mulbot|blv|impresora 3d (d-bot|hypercube|blv)'
_APARTADOS = [
    ('calibrar', r'^(?!.*(?:estudio de fotos|photo studio)).*(?:calibra|test|prueba|benchy|temperature tower|torre de temperatura|level|nivel|tolerance|holgura|stringing|retraction|cali cat)'),
    ('kobra', r'kobra s1|\bs1 max|\bace(?: 2)? pro\b|\bace\b|anycubic'),
    ('herramientas', r'scraper|rasquet|rascador|esp[aá]tula|spatula|tweezer|pinzas? de punta|tool ?(?:box|caddy|holder|stand|tray|set|organi)|caja de herramientas|'
                     r'portaherramientas|herramienta|nozzle|boquilla|allen|hex key|llave(?:s)? (?:allen|hexagonal)|caliper|calibre|pie de rey|glue|pegamento|deburr|desbarb|'
                     r'dial indicator|comparador|piranha'),
    ('filamento', r'filament|filamento|spool|bobina|dry ?box|secador|swatch|muestra|purge|poop|desecho|waste|trash|basura|papelera|silica|s[ií]lice|desiccant'),
]
def apartado_impresora(m):
    t = ' '.join(str(m.get(k) or '') for k in ('nombre', 'original', 'resumen')).lower()
    if m['tema'] != 'Para la impresora 3D' and not re.search(r'kobra s1|\bace pro\b|(?:3d )?print(?:er)? (?:bed )?scraper|bed scraper|nozzle (?:box|holder|storage)|'
                                                           r'filament (?:clip|dry|cutter|swatch)|rasqueta|rascador de (?:cama|precisi)|anycubic', t) and not m['id'].startswith('anycubic-'): return None
    if re.search(r'kobra s1|\bs1 max|\bace pro\b', t): return 'kobra'
    if re.search(_OTRA_IMPRESORA, t): return None
    for k, rx in _APARTADOS:   # las pruebas se reconocen por el nombre (en la descripción «test» sale en casi todo)
        if re.search(rx, (m.get('nombre') or '').lower() if k == 'calibrar' else t): return k
    return 'otros'

# (11/12) Piezas que el autor subió en OTRA página («compatible con…», «el soporte está en…»):
# la ficha avisa y deja abrirlas, para que el modelo salga completo
_VA_CON = r"compatible with|can be downloaded|files for the .{0,30}(?:are|can)|you(?:'ll| will)? (?:also )?need|requires?|needed|works? with|goes? with|" \
          r"to be used with|for use with|designed (?:to fit|for)|other parts?|rest of the|display stand is"
def va_con(modelos):
    hay = {x['id'] for x in modelos}
    for m in modelos:
        m.pop('vaCon', None)
        if not m['id'].startswith('tv-'): continue
        ids = []
        for linea in (m.get('descripcion') or '').split('\n'):
            for mm in re.finditer(r'thing:(\d+)', linea):
                antes = re.sub(r'https?://\S*', '', linea[:mm.start()]).lower()
                if re.search(_VA_CON, antes) and not re.search(r'remix|based on|inspired|my other|see also', antes):
                    t = 'tv-' + mm.group(1)
                    if t != m['id'] and t in hay and t not in ids: ids.append(t)
        if ids: m['vaCon'] = ids
    # Y sus piezas se meten en la lista del modelo, para abrirlo todo junto. Marcado solo UN juego completo:
    # las del primer acompañante (las «Default»/normales); las demás quedan para elegir
    por_id = {x['id']: x for x in modelos}
    propias = {x['id']: list(x['archivos']) for x in modelos}
    for m in modelos:
        for n_o, i in enumerate(m.get('vaCon', [])):
            o = por_id[i]
            hay_def = any(re.search(r'default', a['nombre'], re.I) for a in propias[i])
            for a in propias[i]:
                b = dict(a, de=o['nombre'])
                b['imprimir'] = n_o == 0 and bool(a.get('imprimir', True)) and (not hay_def or bool(re.search(r'default', a['nombre'], re.I)))
                m['archivos'].append(b)

def colecciones(modelos):
    for m in modelos:
        t = ' '.join(str(m.get(k) or '') for k in ('nombre', 'original')).lower()
        m['colecciones'] = [k for k, regla in _COLECCIONES if regla(m, t)]
        ap = apartado_impresora(m)
        if ap: m['colecciones'].append('impresora'); m['impresora'] = ap
        else: m.pop('impresora', None)

def clave_nombre(mid):  # clave en nombres_es.json: el nº de Thingiverse, o el id del modelo
    return mid[3:] if mid.startswith('tv-') else mid

_LLEGADAS = {}
def hacer():
    _STAT.clear()
    rl = os.path.join(BIB, 'llegadas.json')
    _LLEGADAS.clear()
    if os.path.exists(rl): _LLEGADAS.update(json.load(open(rl, encoding='utf-8')))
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
    # Thingiverse (los trae thingiverse.py) y Printables (printables.py, desde 07/12): cada carpeta tiene info.json
    for carpeta_web, pref, web in (('thingiverse', 'tv-', 'Thingiverse'), ('printables', 'pr-', 'Printables')):
      d = os.path.join(BIB, carpeta_web)
      if os.path.isdir(d):
        presentes = set()
        for m in sorted(os.listdir(d)):
            c = os.path.join(d, m); inf = os.path.join(c, 'info.json')
            if not os.path.exists(inf): continue
            info = json.load(open(inf, encoding='utf-8'))
            arch = sorted(os.path.join(c, f) for f in os.listdir(c) if f.lower().endswith(MODELOS))
            if not arch: continue
            foto = os.path.join(c, 'foto.jpg') if os.path.exists(os.path.join(c, 'foto.jpg')) else None
            # Portada elegida por fotos.py: una foto de verdad del objeto entero (no el render azul de una pieza)
            portada = info.get('portada_fija') or info.get('portada')   # portada_fija: elegida a mano, manda sobre la automática
            if portada and os.path.exists(os.path.join(c, portada)): foto = os.path.join(c, portada)
            presentes.add(info['id'])
            salida.append(ficha(pref + info['id'], info.get('nombre_es') or info['nombre'], info['nombre'], info['tema'], web,
                                info.get('autor', ''), info.get('licencia', ''), info.get('enlace', ''), c, arch, foto,
                                '%s «me gusta» en %s' % (info.get('megusta', 0), web), 'Un color (PLA)'))
            salida[-1]['descripcion'] = info.get('descripcion', '')[:1200]
            salida[-1]['megusta'] = info.get('megusta', 0)
            # Cuándo entró (08/12): se apunta la primera vez que se ve en llegadas.json; Windows cambia la fecha de las carpetas al tocarlas
            if pref + info['id'] not in _LLEGADAS: _LLEGADAS[pref + info['id']] = int(time.time())
            salida[-1]['llegada'] = _LLEGADAS[pref + info['id']]
            salida[-1]['publicado'] = info.get('fecha') or (fecha_por_numero(int(info['id'])) if pref == 'tv-' else None)
            _det = {x.get('f'): x for x in info.get('detalle', [])}
            salida[-1]['portadaRender'] = bool(_det.get(info.get('portada_fija') or info.get('portada'), {}).get('render'))
            salida[-1]['fotos'] = [_rel(os.path.join(c, f), AQUI).replace(os.sep, '/') for f in info.get('fotos', []) if os.path.exists(os.path.join(c, f))]
            total = info.get('archivos') or 0
            if total > len(arch):  # el descargador solo baja los 12 primeros
                salida[-1]['faltan'] = total - len(arch)
                salida[-1]['kobra']['avisos'].insert(0, 'Este modelo tiene %d archivos y aquí solo hay %d: el tiempo y los gramos son '
                                                     'solo de estos. El resto está en %s (botón «🔗 Página original», al final de la ficha).' % (total, len(arch), web))
        # Lo que estaba antes y ya no está, lo borraste tú: no volver a traerlo
        antes = os.path.join(BIB, 'catalogo.json')
        if os.path.exists(antes):
            viejos = {x['id'][3:] for x in json.load(open(antes, encoding='utf-8'))['modelos'] if x['id'].startswith(pref)}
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
        # Creaciones propias (30/12/2026): autor.txt con «Emmanuel Díaz»; así salen al buscar su nombre
        firma = os.path.join(c, 'autor.txt')
        autor = open(firma, encoding='utf-8').read().strip() if os.path.exists(firma) else ''
        salida.append(ficha(id_, m, m, 'Mis modelos', 'Míos', autor, '', enlace, c, arch, foto))
    # Nombres en castellano (los de Thingiverse los traduce Claude; desde el programa se pueden cambiar)
    rr = os.path.join(BIB, 'resumenes_es.json')
    resumenes = json.load(open(rr, encoding='utf-8')) if os.path.exists(rr) else {}
    for x in salida:
        es = nombres.get(clave_nombre(x['id']))
        if es: x['nombre'] = es
        # (18/12) La pieza única se llama como el modelo, pero ya con el nombre en castellano (antes se quedaba el original)
        if len(x['archivos']) == 1 and x['archivos'][0]['ruta'] not in _PIEZAS_ES: x['archivos'][0]['es'] = x['nombre']
        x['sinTraducir'] = x['id'].startswith(('tv-', 'pr-')) and not es
        # Lo que explica el autor, resumido en castellano por Claude (si aún no está, se ve el original en inglés)
        x['resumen'] = resumenes.get(clave_nombre(x['id']), '')
    # Miniaturas que ya no se usan
    vivas = {os.path.basename(x['foto'].split('?')[0]) for x in salida if x['foto']}
    for f in os.listdir(MINI):
        if f not in vivas: os.remove(os.path.join(MINI, f))
    # Modelos ocultos a mano (biblioteca/ocultos.json): el autor quitó los archivos y solo dejó un cubo de prueba, etc.
    ro = os.path.join(BIB, 'ocultos.json')
    ocultos = set(json.load(open(ro, encoding='utf-8'))) if os.path.exists(ro) else set()
    salida = [x for x in salida if clave_nombre(x['id']) not in ocultos]
    # Tema corregido a mano (biblioteca/temas_es.json): manda sobre el que se puso al descargar
    rt = os.path.join(BIB, 'temas_es.json')
    temas_fijos = json.load(open(rt, encoding='utf-8')) if os.path.exists(rt) else {}
    for x in salida:
        t = temas_fijos.get(clave_nombre(x['id']))
        if t: x['tema'] = t
    open(cache, 'w', encoding='utf-8').write(json.dumps(_CACHE))
    open(os.path.join(BIB, 'llegadas.json'), 'w', encoding='utf-8').write(json.dumps(_LLEGADAS))
    open(ORIGEN_MINI, 'w', encoding='utf-8').write(json.dumps(_ORIGEN, ensure_ascii=False))
    secciones(salida)
    colecciones(salida)
    va_con(salida)
    # Se escribe en un archivo aparte y luego se cambia de golpe (07/12): si dos lo hacen a la vez, no se rompe
    tmp = os.path.join(BIB, 'catalogo.json.%d.tmp' % os.getpid())
    with open(tmp, 'w', encoding='utf-8') as f_:
        f_.write(json.dumps({'actualizado': __import__('datetime').date.today().isoformat(), 'maquina': MAQUINA, 'modelos': salida},
                            ensure_ascii=False, separators=(',', ':')))
    os.replace(tmp, os.path.join(BIB, 'catalogo.json'))
    return salida

if __name__ == '__main__':
    s = hacer()
    print(len(s), 'modelos en el catálogo')
    for x in s:
        if x['cabe'] is False: print('  NO CABE:', x['nombre'], x['mm'])
        if not x['foto']: print('  SIN FOTO:', x['nombre'])
