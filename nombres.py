# -*- coding: utf-8 -*-
"""Piezas con los nombres de la familia (Emmanuel, Emiliano, Elibel), a dos colores para la Kobra S1 Max.
Cada pieza es UN objeto con dos partes: la base (color 1) y las letras/bordes en relieve (color 2).
Uso: python -X utf8 nombres.py      → Listos para imprimir/Nombres de la familia/*.3mf (+ fotos .png)"""
import os, sys, json, re, shutil, tempfile, zipfile, functools
import numpy as np, trimesh
from shapely.geometry import Polygon, MultiPolygon, Point, box
from shapely.ops import unary_union
from shapely import affinity
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties

AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import adaptar

SALIDA = os.path.join(AQUI, 'Listos para imprimir', 'Nombres de la familia')
FUENTES = r'C:\Windows\Fonts'
NOMBRES = ['Emmanuel', 'Emiliano', 'Elibel']
APELLIDO = 'Díaz'
# (color base, color letras) para cada uno; se cambian luego en el programa si quieres otros
COLORES = {'Emmanuel': ('#1F3A93', '#FFFFFF'), 'Emiliano': ('#D62828', '#FFD60A'), 'Elibel': ('#F28AB2', '#FFFFFF'),
           'Familia': ('#2B2B2B', '#E0B23A')}


# ─────────────── letras → polígonos ───────────────
def texto(t, alto, fuente='COOPBL.TTF'):
    """Contorno del texto (shapely), con la altura de las mayúsculas = alto (mm), centrado en 0,0."""
    fp = FontProperties(fname=os.path.join(FUENTES, fuente))
    p = TextPath((0, 0), t, size=100, prop=fp)
    anillos = [Polygon(r).buffer(0) for r in p.to_polygons() if len(r) >= 3]
    g = functools.reduce(lambda a, b: a.symmetric_difference(b), anillos)   # par-impar: los huecos de la «e», «a»…
    ref = TextPath((0, 0), 'E', size=100, prop=fp).get_extents().height
    g = affinity.scale(g, alto / ref, alto / ref, origin=(0, 0))
    x0, y0, x1, y1 = g.bounds
    return affinity.translate(g, -(x0 + x1) / 2, -(y0 + y1) / 2).buffer(0)


def redondo(ancho, alto, r):
    return box(-ancho / 2 + r, -alto / 2 + r, ancho / 2 - r, alto / 2 - r).buffer(r, resolution=24)


def anillo(g, grosor):
    return g.difference(g.buffer(-grosor))


# ─────────────── polígonos → mallas ───────────────
def solido(g, z0, z1):
    gs = list(g.geoms) if isinstance(g, MultiPolygon) else [g]
    ms = []
    for p in gs:
        if p.is_empty or p.area < 0.05: continue
        m = trimesh.creation.extrude_polygon(p, z1 - z0); m.apply_translation((0, 0, z0)); ms.append(m)
    m = trimesh.util.concatenate(ms)
    try: m = trimesh.boolean.union(ms, engine='manifold') if len(ms) > 1 else m
    except Exception: pass
    return m


# ─────────────── 3MF de dos partes (formato del laminador) ───────────────
def _malla_xml(oid, m):
    v = ''.join('<vertex x="%.4f" y="%.4f" z="%.4f"/>' % tuple(p) for p in m.vertices)
    t = ''.join('<triangle v1="%d" v2="%d" v3="%d"/>' % tuple(f) for f in m.faces)
    return '<object id="%d" type="model"><mesh><vertices>%s</vertices><triangles>%s</triangles></mesh></object>' % (oid, v, t)


def guardar(nombre, partes, colores, destino):
    """partes: [(nombre_parte, malla, extrusor)] → un objeto con varias partes;
    o bien [(nombre_objeto, [partes…])] → varios objetos sueltos en la cama (p. ej. las letras del puzle)."""
    objetos = partes if isinstance(partes[0][1], list) else [(nombre, partes)]
    tmp = tempfile.mkdtemp()
    try:
        recursos, items, conf, oid = [], [], [], 0
        for on, ps_ in objetos:
            ids = []
            for _, m, _ in ps_:
                oid += 1; recursos.append(_malla_xml(oid, m)); ids.append(oid)
            oid += 1
            recursos.append('<object id="%d" type="model"><components>%s</components></object>' % (oid, ''.join('<component objectid="%d"/>' % i for i in ids)))
            items.append('<item objectid="%d" transform="1 0 0 0 1 0 0 0 1 175 175 0"/>' % oid)
            conf.append('<object id="%d"><metadata key="name" value="%s"/><metadata key="extruder" value="1"/>%s</object>' % (oid, on, ''.join(
                '<part id="%d" subtype="normal_part"><metadata key="name" value="%s"/><metadata key="extruder" value="%d"/></part>' % (i, pn, ex)
                for i, (pn, _, ex) in zip(ids, ps_))))
        modelo = ('<?xml version="1.0" encoding="UTF-8"?><model unit="millimeter" xml:lang="en-US" '
                  'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><resources>%s</resources>'
                  '<build>%s</build></model>') % (''.join(recursos), ''.join(items))
        ms = '<?xml version="1.0" encoding="UTF-8"?><config>%s</config>' % ''.join(conf)
        ps = adaptar.plantilla([adaptar.PERFIL_FIL['PLA']] * len(colores))
        ps['filament_colour'] = list(colores)
        k = len(colores)
        ps['flush_volumes_matrix'] = ['0' if a == b else '280' for a in range(k) for b in range(k)]
        ps['flush_volumes_vector'] = ['140'] * (2 * k)
        crudo = os.path.join(tmp, 'a.3mf')
        with zipfile.ZipFile(crudo, 'w', zipfile.ZIP_DEFLATED) as z:
            z.writestr('[Content_Types].xml', '<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                       '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                       '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>'
                       '<Default Extension="config" ContentType="text/xml"/></Types>')
            z.writestr('_rels/.rels', '<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                       '<Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
            z.writestr('3D/3dmodel.model', modelo)
            z.writestr('Metadata/model_settings.config', ms)
            z.writestr('Metadata/project_settings.config', json.dumps(ps, ensure_ascii=False, indent=1))
        rc = adaptar._cli(['--orient', '0', '--arrange', '1', '--outputdir', tmp, '--export-3mf', 'b.3mf', crudo])
        sal = os.path.join(tmp, 'b.3mf')
        if not os.path.exists(sal): raise RuntimeError('el laminador no pudo (%s)' % rc)
        shutil.copy2(sal, destino)
    finally: shutil.rmtree(tmp, ignore_errors=True)


# ─────────────── los diseños ───────────────
BASE, REL = 3.0, 1.4      # grosor de la base y relieve de las letras (mm)

def llavero(nom):
    t = texto(nom, 13 if len(nom) <= 6 else 10.5)
    silueta = t.buffer(3.2, resolution=16)
    x0, y0, x1, y1 = silueta.bounds
    oreja = Point(x0 - 2, (y0 + y1) / 2).buffer(6.5, resolution=32)
    base = unary_union([silueta, oreja, box(x0 - 2, (y0 + y1) / 2 - 6.5, x0 + 4, (y0 + y1) / 2 + 6.5)])
    base = base.difference(Point(x0 - 2, (y0 + y1) / 2).buffer(3.0, resolution=32)).buffer(0.8).buffer(-0.8)
    return [('Base', solido(base, 0, BASE), 1), ('Letras', solido(t, BASE, BASE + REL), 2)]


def puerta(nom):
    t = texto(nom, 26)
    w = t.bounds[2] - t.bounds[0] + 36
    placa = redondo(w, 62, 12)
    borde = anillo(placa.buffer(-3), 2.5)
    adornos = unary_union([Point(-w / 2 + 11, 0).buffer(3.2, resolution=24), Point(w / 2 - 11, 0).buffer(3.2, resolution=24)])
    rel = unary_union([t, borde, adornos])
    return [('Base', solido(placa, 0, BASE), 1), ('Letras', solido(rel, BASE, BASE + 2.0), 2)]


def adorno(nom):
    t = texto(nom, 11 if len(nom) > 6 else 13)
    r = max(34, (t.bounds[2] - t.bounds[0]) / 2 + 9)
    disco = Point(0, 0).buffer(r, resolution=96)
    oreja = Point(0, r + 2).buffer(6, resolution=32)
    base = unary_union([disco, oreja]).difference(Point(0, r + 2).buffer(2.6, resolution=32))
    estrellas = unary_union([estrella(0, r * 0.55, 7), estrella(-r * 0.55, -r * 0.45, 4.5), estrella(r * 0.55, -r * 0.45, 4.5)])
    rel = unary_union([t, anillo(disco.buffer(-2), 2.4), estrellas])
    return [('Base', solido(base, 0, 2.6), 1), ('Letras', solido(rel, 2.6, 2.6 + 1.4), 2)]


def estrella(cx, cy, r, puntas=5):
    a = np.linspace(np.pi / 2, np.pi / 2 + 2 * np.pi, 2 * puntas, endpoint=False)
    rr = np.where(np.arange(2 * puntas) % 2 == 0, r, r * 0.45)
    return Polygon(np.c_[cx + rr * np.cos(a), cy + rr * np.sin(a)])


# ─────────────── juegos ───────────────
def letras_sueltas(nom, alto, fuente='COOPBL.TTF', hueco=5.0):
    """Cada letra por separado (para el puzle), puestas en fila con un hueco entre ellas."""
    fp = FontProperties(fname=os.path.join(FUENTES, fuente))
    ref = TextPath((0, 0), 'E', size=100, prop=fp).get_extents().height
    res, x = [], 0.0
    for c in nom:
        p = TextPath((0, 0), c, size=100, prop=fp)
        g = functools.reduce(lambda a, b: a.symmetric_difference(b), [Polygon(r).buffer(0) for r in p.to_polygons() if len(r) >= 3])
        g = affinity.scale(g, alto / ref, alto / ref, origin=(0, 0)).buffer(0)
        g = affinity.translate(g, x - g.bounds[0], 0)
        res.append((c, g)); x = g.bounds[2] + hueco
    todo = unary_union([g for _, g in res])
    cx = (todo.bounds[0] + todo.bounds[2]) / 2; cy = (todo.bounds[1] + todo.bounds[3]) / 2
    out = []
    for c, g in res:
        g = affinity.translate(g, -cx, -cy)
        if isinstance(g, MultiPolygon):   # la «i»: el punto unido al palo para que sea una sola pieza
            g = unary_union([g, box(g.centroid.x - 1.5, g.bounds[1] + 2, g.centroid.x + 1.5, g.bounds[3] - 2)]).buffer(0)
        out.append((c, g))
    return out


def puzle(nom):
    """Bandeja con el hueco de cada letra + las letras sueltas para encajar (un juego para los peques)."""
    ls = letras_sueltas(nom, 34 if len(nom) <= 6 else 28)
    todo = unary_union([g for _, g in ls])
    w = todo.bounds[2] - todo.bounds[0] + 26; h = todo.bounds[3] - todo.bounds[1] + 26
    bandeja = redondo(w, h, 10)
    huecos = unary_union([g.buffer(0.45, join_style=2) for _, g in ls])   # 0,45 mm de holgura: entran y salen fácil
    objetos = [('Bandeja', [('Fondo', solido(bandeja, 0, 2.4), 1), ('Marco', solido(bandeja.difference(huecos), 2.4, 6.4), 1)])]
    for i, (c, g) in enumerate(ls):
        objetos.append(('Letra %d %s' % (i + 1, c), [('Letra', solido(g, 0, 8.0), 2)]))   # más altas que el marco: se cogen bien
    return objetos


def giratorio(nom):
    """Llavero con el centro que GIRA dentro del aro; sale montado de la impresora (sin pegar nada)."""
    t = texto(nom, 7.5 if len(nom) > 6 else 9)
    R = max(22.0, (t.bounds[2] - t.bounds[0]) / 2 + 4)   # radio del disco del centro
    G, H, P = 0.5, 7.0, 0.2       # holgura, alto, capa
    def r_disco(z):               # perfil en rombo: el disco no se puede salir del aro
        if z < 2.0: return R
        if z < 3.5: return R + (z - 2.0)
        if z < 5.0: return R + 1.5 - (z - 3.5)
        return R
    Rext = R + 1.5 + G + 4.0
    disco, aro = [], []
    for k in range(int(round(H / P))):
        z0, z1 = k * P, (k + 1) * P; rz = r_disco((z0 + z1) / 2)
        disco.append(solido(Point(0, 0).buffer(rz, resolution=72), z0, z1))
        aro.append(solido(Point(0, 0).buffer(Rext, resolution=72).difference(Point(0, 0).buffer(rz + G, resolution=72)), z0, z1))
    d = trimesh.boolean.union(disco, engine='manifold'); a = trimesh.boolean.union(aro, engine='manifold')
    oreja = Point(Rext + 3, 0).buffer(7, resolution=32).difference(Point(0, 0).buffer(Rext - 1)).difference(Point(Rext + 4.5, 0).buffer(3, resolution=32))
    a = trimesh.boolean.union([a, solido(oreja, 0, H)], engine='manifold')
    puntos = unary_union([Point((Rext - 2) * np.cos(q), (Rext - 2) * np.sin(q)).buffer(1.1, resolution=12) for q in np.linspace(0.7, 2 * np.pi - 0.7, 8)])
    return [('Aro', a, 1), ('Disco', d, 1), ('Nombre', solido(t, H, H + 1.2), 2), ('Puntos', solido(puntos, H, H + 0.8), 2)]


def marcapaginas(nom):
    """Marcapáginas para el cole: el nombre a lo largo y un agujero para una cinta."""
    t = affinity.rotate(texto(nom, 15), 90, origin=(0, 0))
    largo = max(150, (t.bounds[3] - t.bounds[1]) + 50)
    base = redondo(40, largo, 8).difference(Point(0, largo / 2 - 9).buffer(2.8, resolution=24))
    t = affinity.translate(t, 0, -6)
    est = unary_union([estrella(0, largo / 2 - 22, 6), estrella(0, -largo / 2 + 11, 4.5)])
    rel = unary_union([t, est, anillo(redondo(34, largo - 6, 5.5), 1.4)])
    return [('Base', solido(base, 0, 1.4), 1), ('Letras', solido(rel, 1.4, 2.2), 2)]


def tres_en_raya(j1, j2):
    """Tablero de tres en raya con los nombres de los dos jugadores + 5 fichas de estrella y 5 de corazón."""
    L, c = 102.0, 34.0
    tab = redondo(L, L + 22, 10)
    lineas = unary_union([box(-L / 2 + 6, -c / 2 - 1.2 + 11, L / 2 - 6, -c / 2 + 1.2 + 11), box(-L / 2 + 6, c / 2 - 1.2 + 11, L / 2 - 6, c / 2 + 1.2 + 11),
                          box(-c / 2 - 1.2, -L / 2 + 6 + 11, -c / 2 + 1.2, L / 2 - 6 + 11), box(c / 2 - 1.2, -L / 2 + 6 + 11, c / 2 + 1.2, L / 2 - 6 + 11)])
    letrero = affinity.translate(texto('%s  vs  %s' % (j1, j2), 6.5, 'BRLNSDB.TTF'), 0, -(L + 22) / 2 + 9)
    rel = unary_union([lineas, letrero, anillo(redondo(L - 4, L + 18, 8), 1.6)])
    objs = [('Tablero', [('Tablero', solido(tab, 0, 3.0), 1), ('Lineas', solido(rel, 3.0, 4.6), 2)])]
    for i in range(5):
        disco = Point(0, 0).buffer(13, resolution=64)
        objs.append(('Ficha estrella %d' % (i + 1), [('Ficha', solido(disco, 0, 4), 1), ('Estrella', solido(estrella(0, 0, 9.5), 4, 5.6), 2)]))
        objs.append(('Ficha corazon %d' % (i + 1), [('Ficha', solido(disco, 0, 4), 2), ('Corazon', solido(corazon(0, -0.5, 9.5), 4, 5.6), 1)]))
    return objs


def corazon(cx, cy, s):
    a = np.linspace(0, 2 * np.pi, 90)
    x = 16 * np.sin(a) ** 3; y = 13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a)
    return Polygon(np.c_[cx + x * s / 17, cy + y * s / 17]).buffer(0)


def laberinto(nom, n=8, celda=10.0, pared=1.6, alto=9.0):
    """Laberinto con bolita y tapa de rejilla (se ve la bola pero no se sale). Lleva el nombre debajo."""
    import random
    rnd = random.Random(nom)                       # cada nombre, su propio laberinto (siempre el mismo)
    visto = {(0, 0)}; pila = [(0, 0)]; abiertos = set()
    while pila:
        x, y = pila[-1]
        vec = [(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= x + dx < n and 0 <= y + dy < n and (x + dx, y + dy) not in visto]
        if not vec: pila.pop(); continue
        s = rnd.choice(vec); abiertos.add(frozenset([(x, y), s])); visto.add(s); pila.append(s)
    W = n * celda; o = -W / 2
    paredes = [box(o - pared / 2, o - pared / 2, -o + pared / 2, -o + pared / 2).difference(box(o + pared / 2, o + pared / 2, -o - pared / 2, -o - pared / 2))]
    for x in range(n):
        for y in range(n):
            if x < n - 1 and frozenset([(x, y), (x + 1, y)]) not in abiertos:
                X = o + (x + 1) * celda; paredes.append(box(X - pared / 2, o + y * celda - pared / 2, X + pared / 2, o + (y + 1) * celda + pared / 2))
            if y < n - 1 and frozenset([(x, y), (x, y + 1)]) not in abiertos:
                Y = o + (y + 1) * celda; paredes.append(box(o + x * celda - pared / 2, Y - pared / 2, o + (x + 1) * celda + pared / 2, Y + pared / 2))
    paredes = unary_union(paredes)
    t = affinity.translate(texto(nom, 9), 0, o - 13)
    suelo = unary_union([box(o - pared / 2, o - 22, -o + pared / 2, -o + pared / 2)]).buffer(3, join_style=1)
    marcas = unary_union([estrella(o + celda / 2, o + celda / 2, 3.6), corazon(-o - celda / 2, -o - celda / 2, 4.2)])
    bandeja = [('Suelo', solido(suelo, 0, 2.0), 1), ('Paredes', solido(paredes, 2.0, 2.0 + alto), 1),
               ('Nombre', solido(unary_union([t, marcas]), 2.0, 2.8), 2)]
    # tapa: placa con rejilla + faldón que abraza la pared de fuera (se imprime boca abajo)
    ext = W + pared; g = 0.3
    placa = box(-ext / 2 - g - 1.8, -ext / 2 - g - 1.8, ext / 2 + g + 1.8, ext / 2 + g + 1.8)
    agujeros = unary_union([box(o + 1 + i * 6.2, o + 1 + j * 6.2, o + 1 + i * 6.2 + 4.6, o + 1 + j * 6.2 + 4.6)
                            for i in range(int(W // 6.2)) for j in range(int(W // 6.2))]).intersection(box(o + 0.8, o + 0.8, -o - 0.8, -o - 0.8))
    falda = placa.difference(box(-ext / 2 - g, -ext / 2 - g, ext / 2 + g, ext / 2 + g))
    tapa = [('Tapa', solido(placa.difference(agujeros), 0, 1.6), 2), ('Falda', solido(falda, 1.6, 5.0), 2)]
    bola = trimesh.creation.icosphere(subdivisions=4, radius=3.6); bola.apply_translation((0, 0, 3.6 - 0.25))
    bola = trimesh.boolean.intersection([bola, trimesh.creation.box((10, 10, 10), trimesh.transformations.translation_matrix((0, 0, 5)))], engine='manifold')
    return [('Laberinto', bandeja), ('Tapa', tapa), ('Bolita', [('Bolita', bola, 2)])]


def dado_caritas():
    """Dado de 25 mm con una carita distinta hundida en cada cara (un solo color: rápido; se pintan con rotulador)."""
    L, P = 25.0, 1.0
    cubo = trimesh.boolean.intersection([trimesh.creation.box((L, L, L)), trimesh.creation.icosphere(subdivisions=5, radius=L * 0.72)], engine='manifold')
    ojo = lambda x, y, r=1.6: Point(x, y).buffer(r, resolution=20)
    def boca(arriba, ancho=6.5, y=-2.5):
        a = Point(0, y + (ancho if arriba else -ancho) * 0.0).buffer(ancho, resolution=40)
        b = a.difference(Point(0, y).buffer(ancho - 1.6, resolution=40))
        return b.intersection(box(-9, y - 9, 9, y)) if not arriba else affinity.translate(b.intersection(box(-9, y, 9, y + 9)), 0, -6)
    caras = [
        unary_union([ojo(-4, 3.5), ojo(4, 3.5), boca(False)]),                                          # contento
        unary_union([ojo(-4, 3.5), box(2.2, 3, 5.8, 4.2), boca(False)]),                                 # guiño
        unary_union([ojo(-4, 3.5), ojo(4, 3.5), Point(0, -4).buffer(3.2, resolution=30)]),                # sorpresa
        unary_union([ojo(-4, 3.5), ojo(4, 3.5), boca(True)]),                                            # triste
        unary_union([corazon(-4.2, 3.5, 3.4), corazon(4.2, 3.5, 3.4), boca(False)]),                      # enamorado
        unary_union([ojo(-4, 3.5), ojo(4, 3.5), Point(0, -2.8).buffer(5.5, resolution=40).intersection(box(-6, -9, 6, -2.8))]),  # risa
    ]
    giros = [np.eye(4),
             trimesh.transformations.rotation_matrix(np.pi, (1, 0, 0)),
             trimesh.transformations.rotation_matrix(np.pi / 2, (1, 0, 0)),
             trimesh.transformations.rotation_matrix(-np.pi / 2, (1, 0, 0)),
             trimesh.transformations.rotation_matrix(np.pi / 2, (0, 1, 0)),
             trimesh.transformations.rotation_matrix(-np.pi / 2, (0, 1, 0))]
    incr = []
    for g, c in zip(giros, caras):
        m = solido(c, L / 2 - P, L / 2 + 0.01); m.apply_transform(g); incr.append(m)
    inc = trimesh.boolean.union(incr, engine='manifold')
    cuerpo = trimesh.boolean.difference([cubo, inc], engine='manifold')
    cuerpo.apply_translation((0, 0, L / 2))
    return [('Dado', cuerpo, 1)]


def familia():
    t1 = texto('Familia ' + APELLIDO, 20)
    t2 = texto('  ·  '.join(NOMBRES), 11, 'BRLNSDB.TTF')
    h1 = t1.bounds[3] - t1.bounds[1]; h2 = t2.bounds[3] - t2.bounds[1]
    t1 = affinity.translate(t1, 0, h2 / 2 + 6); t2 = affinity.translate(t2, 0, -h1 / 2 - 6)
    w = max(t1.bounds[2] - t1.bounds[0], t2.bounds[2] - t2.bounds[0]) + 34
    placa = redondo(w, h1 + h2 + 40, 14)
    placa = unary_union([placa, Point(0, placa.bounds[3]).buffer(9, resolution=32)])
    placa = placa.difference(Point(0, placa.bounds[3] - 7).buffer(2.8, resolution=32))
    rel = unary_union([t1, t2, anillo(redondo(w - 6, h1 + h2 + 34, 11), 2.4)])
    return [('Base', solido(placa, 0, BASE), 1), ('Letras', solido(rel, BASE, BASE + 2.0), 2)]


def foto(partes, colores, destino):
    """Vista desde arriba en sus colores, para ver cómo queda."""
    import matplotlib; matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon as P
    fig, ax = plt.subplots(figsize=(6, 3.2), dpi=110)
    todas = [p for _, q in partes for p in q] if isinstance(partes[0][1], list) else partes
    for _, m, ex in todas:
        sec = m.section(plane_origin=(0, 0, m.bounds[1][2] - 0.05), plane_normal=(0, 0, 1))
        if sec is None: continue
        pl, _ = sec.to_2D(to_2D=np.eye(4))
        for poly in pl.polygons_full:
            ax.add_patch(P(np.array(poly.exterior.coords), fc=colores[ex - 1], ec='#00000040', lw=0.5))
            for h in poly.interiors: ax.add_patch(P(np.array(h.coords), fc=colores[0] if ex == 2 else 'white', ec='none'))
    ax.autoscale(); ax.set_aspect('equal'); ax.axis('off'); fig.patch.set_facecolor('#f4f4f4')
    fig.savefig(destino, bbox_inches='tight'); plt.close(fig)


if __name__ == '__main__':
    os.makedirs(SALIDA, exist_ok=True)
    trabajos = []
    for nom in NOMBRES:
        trabajos += [('Llavero %s' % nom, llavero(nom), COLORES[nom]), ('Letrero de puerta %s' % nom, puerta(nom), COLORES[nom]),
                     ('Adorno de Navidad %s' % nom, adorno(nom), COLORES[nom]),
                     ('Puzle del nombre %s' % nom, puzle(nom), COLORES[nom]), ('Llavero giratorio %s' % nom, giratorio(nom), COLORES[nom]),
                     ('Marcapaginas %s' % nom, marcapaginas(nom), COLORES[nom]), ('Laberinto con bolita %s' % nom, laberinto(nom), COLORES[nom])]
    trabajos.append(('Placa Familia %s' % APELLIDO, familia(), COLORES['Familia']))
    trabajos.append(('Tres en raya Emiliano y Elibel', tres_en_raya('Emiliano', 'Elibel'), ('#D62828', '#FFD60A')))
    trabajos.append(('Dado de caritas', dado_caritas(), ('#FFD60A',)))
    solo = sys.argv[1:]
    for titulo, partes, col in trabajos:
        if solo and not any(s.lower() in titulo.lower() for s in solo): continue
        dest = os.path.join(SALIDA, titulo + '.3mf')
        try:
            guardar(titulo, partes, col, dest)
            foto(partes, col, os.path.join(SALIDA, titulo + '.png'))
            todas = [p for _, q in partes for p in q] if isinstance(partes[0][1], list) else partes
            tam = np.ptp(np.vstack([m.vertices for _, m, _ in todas]), axis=0)
            print('OK  %-34s %.0f × %.0f × %.1f mm' % (titulo, *tam))
        except Exception as e: print('FALLA', titulo, e)
