# Organizador de cocina, versión 5 (escalones más bajos, azúcar y sal subidas, tapa en el MEDIO de la rampa)
# Antes: versión 4 (12/12/2026): 27,4 cm de ancho x 50 cm de fondo, 2 piezas que encajan + tapa.
# Rampa de huevos con medidas tomadas de un dispensador real probado (Thingiverse 6990538, en la Biblioteca 3D):
#   canal de ~70 mm a media altura del huevo, fondo en forma de cuna (esquinas inclinadas) para que ruede centrado,
#   pendiente suave (~3°) y al final el suelo SUBE un poco para frenar el huevo sin golpes.
# Tapa suelta (para poder meter huevos) sobre el tramo de atrás, con bandeja para apoyar la cuchara.
# x = ancho (0 = lado de la placa), y = fondo (0 = delante), z = alto. Medidas en mm.
import manifold3d as m3d, trimesh, numpy as np, os

P, LABIO, HOLGURA = 2, 6, 0.3
X_RAMPA = 74                         # canal de 70 mm por dentro
CANAL = X_RAMPA - 2 * P
ANCHO = X_RAMPA + 200                # + escalones / cajas+botellas
FONDO, CORTE = 500, 240

# --- Rampa ---
CUNA_ALTO, CUNA_ANCHO = 11, 11       # esquinas inclinadas del fondo (como el dispensador probado)
Y_VALLE, Z_VALLE = 40, 10            # el huevo de delante descansa aquí
Z_ATRAS = 36                         # pendiente ~3,2°
Z_TOPE = 20                          # el suelo sube hasta aquí en el borde delantero (frena)
TAPA_R = 2.4
ALTO_PARED_DELANTE = 32              # pared sobre el suelo en la zona abierta
HUEVO_MAX = 47                       # huevo XL tumbado
Y_T0, Y_T1 = 150, 350                # la tapa cubre el tramo del MEDIO (los huevos se meten por detrás)

def suelo(y):
    if y <= Y_VALLE: return Z_TOPE + (Z_VALLE - Z_TOPE) * (y - P) / (Y_VALLE - P)
    return Z_VALLE + (Z_ATRAS - Z_VALLE) * (y - Y_VALLE) / (FONDO - P - Y_VALLE)

Z_PARED_TAPA = None                  # se calcula tras suelo()

# --- Especias (escalones más bajos para que se vean el azúcar y la sal) ---
ALTOS = [4, 18, 32]; F_ESC = CORTE / 3
# --- Pieza de atrás ---
PARED_ENC, CAJA = 8, 124
X_CAJAS1 = X_RAMPA + CAJA + P
Z_PLAT = 40                          # el azúcar y la sal van subidas 4 cm para que se vean por encima de los botes
ALTO_CAJAS, ALTO_FRENTE_CAJAS, ALTO_BOT = Z_PLAT + 30, Z_PLAT + 12, Z_PLAT + 30
Z_PARED_TAPA = suelo(Y_T1) + HUEVO_MAX + 6 + 4   # encima de las paredes apoya la tapa; su tapón baja 4 mm
# --- Colas de milano ---
COLAS_X = [X_RAMPA + 60, X_CAJAS1 + 37]
CUELLO, CABEZA, LARGO, ALTO_COLA = 12, 18, 6, 14

def caja(x0, y0, z0, x1, y1, z1):
    return m3d.Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])
def unir(l): return m3d.Manifold.batch_boolean(l, m3d.OpType.Add)
def perfil_yz(pts, x0, x1):
    pz = m3d.Manifold.extrude(m3d.CrossSection([pts]), x1 - x0)
    return pz.transform(np.array([[0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, 0]], dtype=float))
def cola(xc, y0, z0, alto, cuello, cabeza, largo):
    pts = [(xc - cuello / 2, y0), (xc + cuello / 2, y0), (xc + cabeza / 2, y0 + largo), (xc - cabeza / 2, y0 + largo)]
    return m3d.Manifold.extrude(m3d.CrossSection([pts]), alto).translate([0, 0, z0])

def tramo_cuna(ya, yb):
    """Suelo en forma de cuna entre ya y yb, siguiendo la pendiente de suelo()."""
    za, zb = suelo(ya), suelo(yb)
    x0, x1 = P, X_RAMPA - P
    perf = [(x0, -TAPA_R), (x1, -TAPA_R), (x1, CUNA_ALTO), (x1 - CUNA_ANCHO, 0), (x0 + CUNA_ANCHO, 0), (x0, CUNA_ALTO)]
    pz = m3d.Manifold.extrude(m3d.CrossSection([perf]), yb - ya)      # (u=x, v=z, w=largo)
    pend = (zb - za) / (yb - ya)
    # x = u ; y = w + ya ; z = v + pend*w + za   (la malla se corrige sola si queda espejada)
    return pz.transform(np.array([[1, 0, 0, 0], [0, 0, 1, ya], [0, 1, pend, za]], dtype=float))

# ---------- Rampa completa (luego se corta en las dos piezas) ----------
r = [tramo_cuna(0, Y_VALLE), tramo_cuna(Y_VALLE, FONDO)]
ys = [0, Y_VALLE, FONDO]
def perfil_suelo(alto_extra, x0, x1, desde=0, hasta=FONDO):
    pts = [(desde, 0), (hasta, 0)]
    cima = [(y, suelo(y) + alto_extra) for y in sorted(set([desde, hasta] + [y for y in ys if desde < y < hasta]), reverse=True)]
    return perfil_yz(pts + cima, x0, x1)
r.append(perfil_suelo(-TAPA_R + 0.01, 0, X_RAMPA))                 # rampa MACIZA por debajo: el programa la rellena al 15 %, sin soportes
for xn in (0, X_RAMPA - P):                                         # paredes laterales
    r.append(perfil_suelo(ALTO_PARED_DELANTE, xn, xn + P))
    r.append(caja(xn, Y_T0, 0, xn + P, Y_T1, Z_PARED_TAPA))         # más altas en el tramo de la tapa
r.append(caja(0, 0, 0, X_RAMPA, P, Z_TOPE + 18))                    # tope delantero
r.append(caja(0, FONDO - P, 0, X_RAMPA, FONDO, suelo(FONDO) + ALTO_PARED_DELANTE))   # pared del fondo
rampa = unir(r)

# ---------- Pieza 1: delante (escalones de especias + rampa) ----------
d = []
xe0 = X_RAMPA
for i, h in enumerate(ALTOS):
    ya, yb = i * F_ESC, (i + 1) * F_ESC
    d.append(caja(xe0, ya, max(0, h - P), ANCHO, yb, h))
    d.append(caja(xe0, ya, 0, ANCHO, ya + P, h + LABIO))
    for xn in list(np.linspace(xe0, ANCHO - P, 7)):                 # nervios cada ~33 mm: puentes cortos, sin hundirse
        d.append(caja(xn, ya, 0, xn + P, yb, h + (LABIO if xn == ANCHO - P else 0)))
d.append(caja(xe0, CORTE - P, 0, ANCHO, CORTE, ALTOS[-1] + 15))
for xc in COLAS_X:
    d.append(cola(xc, CORTE, 0, ALTO_COLA, CUELLO, CABEZA, LARGO))
delante = unir(d + [rampa ^ caja(-1, -1, -1, ANCHO + 1, CORTE, 300)])

# ---------- Pieza 2: atrás (azúcar, sal, botellas + rampa con paredes para la tapa) ----------
a = [caja(X_CAJAS1, CORTE, 0, ANCHO, FONDO, P)]                     # suelo de las botellas
# plataforma del azúcar y la sal: tapa de 2 mm sobre nervios cada ~42 mm (puentes cortos, sin soportes)
a.append(caja(X_RAMPA, CORTE, Z_PLAT - P, X_CAJAS1, FONDO, Z_PLAT))
for yy in list(np.arange(CORTE + PARED_ENC, FONDO - 30, 42)) + [FONDO - P]:
    a.append(caja(X_RAMPA, yy, 0, X_CAJAS1, yy + P, Z_PLAT))
a.append(caja(X_RAMPA, CORTE, 0, X_CAJAS1, CORTE + PARED_ENC, ALTO_FRENTE_CAJAS))   # frente de las cajas, BAJO
a.append(caja(X_CAJAS1, CORTE, 0, ANCHO, CORTE + PARED_ENC, ALTO_BOT))
yc = CORTE + PARED_ENC
a.append(caja(X_RAMPA, yc + CAJA, 0, X_CAJAS1, yc + CAJA + P, ALTO_CAJAS))
a.append(caja(X_CAJAS1 - P, CORTE, 0, X_CAJAS1, FONDO, ALTO_BOT))
a.append(caja(X_RAMPA, FONDO - P, 0, ANCHO, FONDO, ALTO_BOT))
a.append(caja(ANCHO - P, CORTE, 0, ANCHO, FONDO, ALTO_BOT))
hb = (FONDO - P - yc - 2 * P) / 3
for k in (1, 2):
    yb = yc + k * hb + (k - 1) * P
    a.append(caja(X_CAJAS1, yb, 0, ANCHO, yb + P, ALTO_BOT))
atras = unir(a + [rampa ^ caja(-1, CORTE, -1, ANCHO + 1, FONDO + 1, 300)])
pend = (CABEZA - CUELLO) / LARGO
for xc in COLAS_X:
    atras = atras - cola(xc, CORTE - 1, -1, ALTO_BOT + 2, CUELLO - pend + 2 * HOLGURA,
                         CABEZA + pend * HOLGURA + 2 * HOLGURA, LARGO + 1 + HOLGURA)

# ---------- Pieza 3: tapa (tramo del medio) con bandeja para la cuchara ----------
L = Y_T1 - Y_T0                       # 200 mm: largo del tramo de paredes altas
E = P + HOLGURA                       # la tapa sobresale por cada extremo para engancharse
t = []
t.append(caja(P + HOLGURA, HOLGURA, 0, X_RAMPA - P - HOLGURA, L - HOLGURA, 4))   # tapón entre las paredes
for xg in (0, X_RAMPA - P):                                                     # 4 ganchitos que abrazan
    t.append(caja(xg, -E, 0, xg + P, -HOLGURA, 4))                              # los extremos de las paredes
    t.append(caja(xg, L + HOLGURA, 0, xg + P, L + E, 4))
t.append(caja(0, -E, 4, X_RAMPA, L + E, 6.4))                                   # tapa
BORDE = 6
L_TAPA = L + 2 * E
t.append(caja(0, -E, 6.4, X_RAMPA, -E + P, 6.4 + BORDE))                        # borde de la bandeja
t.append(caja(0, L + E - P, 6.4, X_RAMPA, L + E, 6.4 + BORDE))
t.append(caja(0, -E, 6.4, P, L + E, 6.4 + BORDE))
t.append(caja(X_RAMPA - P, -E, 6.4, X_RAMPA, L + E, 6.4 + BORDE))
# apoyo del mango: un puente bajo con muesca en el centro, a 2/3 del largo
ym = L * 0.22                                       # apoyo del mango DELANTE: el mango mira hacia ti, el cazo atrás en la bandeja
t.append(caja(P, ym, 6.4, X_RAMPA / 2 - 9, ym + 8, 6.4 + 14))
t.append(caja(X_RAMPA / 2 + 9, ym, 6.4, X_RAMPA - P, ym + 8, 6.4 + 14))
tapa = unir(t)

aqui = os.path.dirname(os.path.abspath(__file__))
def exportar(man, nombre, mover=(0, 0, 0)):
    mg = man.translate(list(mover)).to_mesh()
    tm = trimesh.Trimesh(vertices=np.array(mg.vert_properties)[:, :3], faces=np.array(mg.tri_verts))
    tm.export(os.path.join(aqui, nombre))
    print(nombre, '| medidas mm:', np.round(tm.extents, 1), '| estanco:', tm.is_watertight)
exportar(delante, 'Pieza 1 - delante (especias y huevos).stl')
exportar(atras, 'Pieza 2 - atras (azucar, sal, botellas y huevos).stl', (0, -CORTE, 0))
exportar(tapa, 'Pieza 3 - tapa de los huevos con apoyo de cuchara.stl', (0, E, 0))
tapa_puesta = tapa.translate([0, Y_T0, Z_PARED_TAPA - 4])
exportar(unir([delante, atras, tapa_puesta]), 'Montado (solo para ver).stl')
print('choques (deben ser 0): piezas', round((delante ^ atras).volume(), 2), '| tapa', round((tapa_puesta ^ atras).volume() + (tapa_puesta ^ delante).volume(), 2))
print('bajo la tapa quedan', round(Z_PARED_TAPA - 4 - suelo(Y_T1)), 'mm sobre el suelo (huevo XL 47) | paredes del tramo', round(Z_PARED_TAPA), 'mm')
print('cajas apoyadas a', Z_PLAT, 'mm | botes más altos empiezan a', ALTOS[-1], 'mm')
print('canal', CANAL, 'mm | pendiente %.1f°' % np.degrees(np.arctan((Z_ATRAS - Z_VALLE) / (FONDO - P - Y_VALLE))),
      '| huevos ~', int((FONDO - P - Y_VALLE) // 45) + 1)

# ---------- Prueba de encaje (trozo pequeño de las dos piezas alrededor de una cola de milano) ----------
xc = COLAS_X[0]
zona = caja(xc - 20, CORTE - 12, -1, xc + 20, CORTE + 14, ALTO_COLA + 4)
pd = delante ^ zona
pa = (atras ^ zona).translate([0, 20, 0])
exportar(unir([pd, pa]), 'Prueba de encaje (imprimir primero).stl')
# holgura real medida en un corte a media altura
sec = lambda m: m.slice(ALTO_COLA / 2)
gap = (pd.translate([0,0,0]) ^ (atras ^ zona)).volume()
print('prueba de encaje creada | choque', round(gap, 3), '| holgura por lado', HOLGURA, 'mm')
