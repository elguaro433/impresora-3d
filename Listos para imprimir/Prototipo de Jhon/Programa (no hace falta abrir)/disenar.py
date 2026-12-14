# Rejilla (inserto con separadores) para la caja negra con tapa transparente.
# Medidas del dibujo del usuario (13/12/2026), interior de la caja:
#   largo 177,6 mm, ancho 89,8 mm; en el lado del cierre hay un entrante: ahí el ancho baja a 79,6 mm,
#   y los extremos anchos miden 29,9 mm de largo. Alto de la rejilla 6 mm.
# Reparto (como en el papel): 4 columnas a lo largo; las 3 primeras con un separador por la mitad (6 huecos),
#   la última (extremo ancho) con un separador cerca del lado de las bisagras (1 hueco grande + 1 estrecho).
# x = largo, y = ancho (y = 0 lado de las bisagras, y = ANCHO lado del cierre/entrante), z = alto. Medidas en mm.
import manifold3d as m3d, trimesh, numpy as np, os
from shapely.geometry import Polygon, box as rect
from shapely.geometry.polygon import orient

# v2 (13/12/2026, tras imprimir la v1): la v1 quedaba holgada (1,9-2,4 mm de hueco) y con mucho hueco
#   en las esquinas y en la curva del entrante (4,8-5 mm) porque las curvas eran demasiado grandes.
#   Medidas nuevas con calibre: ancho 89,6 mm; entre los dos salientes del cierre 117 mm -> extremos de 30,3 mm.
LARGO, ANCHO, ANCHO_ESTRECHO, EXTREMO = 177.6, 89.6, 79.6, (177.6 - 117) / 2
ALTO = 6.0
HOLGURA = 0.5          # por cada lado (1 mm menos en total). Con 1,0 quedaba demasiado suelta
PARED = 3.1            # pared exterior (anotado en la hoja: 3,1 mm)
SEP = 3.1              # separadores (3,1 mm, como en la hoja)
PARED_BOL = 1.1        # pared de los huequitos de las esquinas (1,1 mm, como en la hoja)
SUELO = 1.0            # suelo fino: la rejilla sale entera y nada se mete por debajo
R_ESQ = 6.5            # esquinas de la caja (en la v1 eran 9: quedaba hueco en las esquinas)
R_HOMBRO = 3           # curva donde empieza el entrante del cierre (en la v1 era 9: 5 mm de hueco)
R_RINCON = 3           # rincón del saliente del cierre
HUECO_ESTRECHO = 22    # ancho del hueco pequeño de la última columna (del dibujo)

# --- Contorno del interior de la caja ---
caja = rect(0, 0, LARGO, ANCHO).difference(rect(EXTREMO, ANCHO_ESTRECHO, LARGO - EXTREMO, ANCHO + 1))
caja = caja.buffer(-R_HOMBRO, join_style=1).buffer(R_HOMBRO, join_style=1)           # curva del entrante
caja = caja.intersection(rect(R_ESQ, R_ESQ, LARGO - R_ESQ, ANCHO - R_ESQ).buffer(R_ESQ))   # esquinas de la caja
caja = caja.buffer(R_RINCON, join_style=1).buffer(-R_RINCON, join_style=1)           # rincones del saliente
borde = caja.buffer(-HOLGURA, join_style=1)                                           # contorno de la rejilla
hueco = borde.buffer(-PARED, join_style=1)

def extruir(pol, z0, z1):
    pol = pol.simplify(0.02)
    anillos = []
    for p in getattr(pol, 'geoms', [pol]):
        p = orient(p, 1.0)                     # contorno antihorario, huecos horarios
        anillos += [list(p.exterior.coords)[:-1]] + [list(i.coords)[:-1] for i in p.interiors]
    cs = m3d.CrossSection(anillos)
    return m3d.Manifold.extrude(cs, z1 - z0).translate([0, 0, z0])

piezas = [extruir(borde.difference(hueco), 0, ALTO)]   # sin suelo (13/12/2026, lo pidió el usuario)
# separadores (recortados al contorno)
col = (LARGO - 2 * HOLGURA - 2 * PARED - 3 * SEP) / 4
xs = [HOLGURA + PARED + (i + 1) * col + i * SEP for i in range(3)]
seps = [rect(x, -5, x + SEP, ANCHO + 5) for x in xs]
ym = (HOLGURA + ANCHO_ESTRECHO - HOLGURA) / 2 - SEP / 2                               # mitad de la parte estrecha
seps.append(rect(-5, ym, xs[2], ym + SEP))
yc = HOLGURA + PARED + HUECO_ESTRECHO
seps.append(rect(xs[2], yc, LARGO + 5, yc + SEP))
for s in seps:
    piezas.append(extruir(s.intersection(hueco.buffer(0.3)), 0, ALTO))

# --- Huequitos en la esquina de cada uno de los 6 huecos (las "L" con esquina cortada del dibujo) ---
# Van en el rincón del lado del cierre y del extremo sin dividir; la esquina cortada mira al centro del hueco.
BOL_X, BOL_Y, CHAFLAN = 13, 12, 3.5     # interior del huequito, mm
yb0, yb1 = HOLGURA + PARED, ym                                   # fila de las bisagras
yt0, yt1 = ym + SEP, ANCHO_ESTRECHO - HOLGURA - PARED            # fila del cierre
x_ini = [HOLGURA + PARED] + [x + SEP for x in xs[:2]]
bolsillos = []
for x0 in x_ini:
    for (c0, c1) in ((yb0, yb1), (yt0, yt1)):
        if c1 == yt1 and x0 + BOL_X < EXTREMO:                   # en el extremo ancho el hueco llega más arriba
            c1 = ANCHO - HOLGURA - PARED
        celda = rect(x0, c0, x0 + col, c1).intersection(hueco)
        a, b, c = x0 + BOL_X, c1 - BOL_Y, CHAFLAN
        dentro = Polygon([(x0 - 2, c1 + 2), (a, c1 + 2), (a, b + c), (a - c, b), (x0 - 2, b)])
        pared = dentro.buffer(PARED_BOL, join_style=2).difference(dentro).intersection(celda.buffer(0.3, join_style=2)).intersection(hueco.buffer(0.3))
        piezas.append(extruir(pared, 0, ALTO))
        bolsillos.append(celda)
rejilla = m3d.Manifold.batch_boolean(piezas, m3d.OpType.Add)

aqui = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
mg = rejilla.to_mesh()
tm = trimesh.Trimesh(vertices=np.array(mg.vert_properties)[:, :3], faces=np.array(mg.tri_verts))
tm.export(os.path.join(aqui, 'Diseño 2 - el nuevo (más ajustado).stl'))
print('medidas mm:', np.round(tm.extents, 1), '| estanco:', tm.is_watertight, '| volumen cm3:', round(tm.volume / 1000, 1))
print('columnas de', round(col, 1), 'mm | huecos de la mitad:', round(ym - HOLGURA - PARED, 1), 'y',
      round(ANCHO_ESTRECHO - HOLGURA - PARED - ym - SEP, 1), 'mm')

# ---------- Prueba de encaje: solo el contorno, 2 mm de alto y sin suelo (se imprime en pocos minutos) ----------
prueba = extruir(borde.difference(hueco), 0, 2.0)
mg = prueba.to_mesh()
tp = trimesh.Trimesh(vertices=np.array(mg.vert_properties)[:, :3], faces=np.array(mg.tri_verts))
tp.export(os.path.join(aqui, 'Diseño 2 - prueba de encaje (imprimir primero).stl'))
print('prueba:', np.round(tp.extents, 1), '| estanco:', tp.is_watertight, '| gramos aprox:', round(tp.volume / 1000 * 1.24, 1))
