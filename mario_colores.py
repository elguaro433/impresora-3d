# -*- coding: utf-8 -*-
"""Hace «Listos para imprimir/Mario por colores/»: un .3mf por color de la figura tv-1991111, ya para la Kobra S1 Max."""
import json, os, shutil, tempfile, zipfile, sys
import adaptar, catalogo
import numpy as np
from adaptar import AQUI
GRUPOS = [('1 Blanco', '#F2F0EC', [4, 7, 15, 17]), ('2 Negro', '#1E2420', [6, 8]), ('3 Rojo', '#D0121B', [3, 5, 11, 12, 13, 14, 16]),
          ('4 Azul', '#1F3FBF', [10]), ('5 Marrón', '#6B3F1D', [2, 9]), ('6 Carne', '#F0BE94', [1]), ('7 Amarillo', '#FFC81E', [18, 19])]
SOPORTES = {1, 2, 3, 6, 10, 11, 14, 15, 16, 17}
NOM = {1: 'Cabeza', 2: 'Pelo', 3: 'Gorra', 4: 'Círculo de la M', 5: 'Boca', 6: 'Bigote', 7: 'Ojos', 8: 'Cejas', 9: 'Zapatos', 10: 'Pantalón',
       11: 'Pecho', 12: 'Hombro A', 13: 'Hombro B', 14: 'Brazo A', 15: 'Mano A', 16: 'Brazo B', 17: 'Mano B', 18: 'Botón A', 19: 'Botón B'}
m = next(x for x in json.load(open(os.path.join(AQUI, 'biblioteca', 'catalogo.json'), encoding='utf-8'))['modelos'] if x['id'] == 'tv-1991111')
por = {int(a['nombre'][6:-4]): a for a in m['archivos']}
# Cara que va apoyada en la cama (dirección hacia abajo); las demás se imprimen como vienen
ABAJO = {1: (0, -.88, -.48), 2: (0, 0, 1), 3: (0, -1, 0), 9: (0, -1, 0), 10: (0, -1, 0), 11: (0, -1, 0), 12: (1, 0, 0), 13: (-1, 0, 0),
         14: (1, 0, 0), 15: (.55, .83, 0), 16: (-1, 0, 0), 17: (-.55, .83, 0), 18: (.4, -.3, -.87), 19: (-.4, -.3, -.87)}
def girada(n, tmp):
    t = np.array(adaptar._malla(os.path.join(AQUI, por[n]['ruta'])), float).reshape(-1, 3, 3)
    if n in (18, 19):   # normal exacta de la cara plana
        k = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); k = k[(k @ np.array(ABAJO[n])) > .99 * np.linalg.norm(k, axis=1)]; a = k.sum(0)
    else: a = np.array(ABAJO.get(n, (0, 0, -1)), float)
    a = a / np.linalg.norm(a); b = np.array([0, 0, -1.]); v = np.cross(a, b); c = a @ b
    if c < -.999: R = np.diag([1., -1, -1])
    else:
        K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); R = np.eye(3) + K + K @ K / (1 + c)
    t = t @ R.T; q = t.reshape(-1, 3); t = t - [*((q.max(0) + q.min(0)) / 2)[:2], q[:, 2].min()]
    f = os.path.join(tmp, 'p%d.stl' % n); adaptar._stl(t, f); return f
sal = os.path.join(AQUI, 'Listos para imprimir', 'Mario por colores'); os.makedirs(sal, exist_ok=True)
for nom, hexa, ns in GRUPOS:
    adaptar.bobinas = lambda h=hexa: [{'hex': h}]
    tmp = tempfile.mkdtemp()
    ps = [dict(por[n], ruta=girada(n, tmp), esc=1, es=NOM[n], sop=9 if n in SOPORTES else 0) for n in ns]
    try:
        a = os.path.join(tmp, 'a.3mf'); b = os.path.join(tmp, 'b.3mf')
        adaptar.de_piezas(m, ps, a, tmp)
        with zipfile.ZipFile(a) as z: c = json.loads(z.read('Metadata/project_settings.config'))
        c['brim_type'] = 'outer_only'; c['brim_width'] = '4'   # piezas muy pequeñas: que no se despeguen
        d = c.get('different_settings_to_system')
        if d: d[0] = ';'.join(sorted(set(filter(None, d[0].split(';'))) | {'brim_type', 'brim_width'}))
        adaptar._reescribir(a, b, {'Metadata/project_settings.config': json.dumps(c, ensure_ascii=False, indent=1).encode('utf-8')})
        print(nom, adaptar._comprobar(b), 'placa', flush=True); shutil.copy2(b, os.path.join(sal, 'Mario %s.3mf' % nom))
    finally: shutil.rmtree(tmp, ignore_errors=True)
