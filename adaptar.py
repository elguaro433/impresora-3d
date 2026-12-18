# -*- coding: utf-8 -*-
"""Adapta cualquier modelo de la biblioteca a la Anycubic Kobra S1 Max (11/12/2026).
Nunca toca los originales: hace un proyecto .3mf en biblioteca/listos/ con la impresora, el filamento y los ajustes
de la Kobra, el tamaño real (pulgadas, metros…), soportes solo en las piezas que los piden y todo colocado en la cama.
Los .3mf hechos para otras impresoras (Bambu, Creality…) se pasan a la Kobra conservando colores y ajustes del autor.
Uso:  python adaptar.py tv-2716464        → hace el proyecto y dice dónde está
      python adaptar.py --todos [hilos]   → prueba todos los modelos (no guarda los .3mf) → biblioteca/adaptados.json"""
import hashlib, json, os, re, shutil, struct, subprocess, sys, tempfile, threading, time, zipfile
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import numpy as np
import catalogo
LAM = os.path.join(AQUI, 'laminador')
LISTOS = os.path.join(AQUI, 'biblioteca', 'listos')
EXE = r'C:\Program Files\AnycubicSlicerNext\AnycubicSlicerNext.exe'
VERSION = 3            # subirlo cuando cambie la forma de adaptar: los proyectos guardados se rehacen
MAX_CACHE = 40         # cuántos proyectos hechos se guardan
CAMA = 345.0           # 350 mm menos un margen
MAX_PROYECTOS = 4      # proyectos de colores que se abren aparte a la vez
PERFIL_FIL = {'PLA': 'PLA_HS.json', 'PETG': 'PETG.json', 'TPU': 'TPU.json', 'ASA': 'ASA.json'}
# Ajustes del autor que sí valen para la Kobra (lo demás —velocidades, g-code, temperaturas— es el de la Kobra)
DEL_AUTOR = ['layer_height', 'enable_support', 'support_type', 'support_threshold_angle', 'support_on_build_plate_only',
             'sparse_infill_density', 'sparse_infill_pattern', 'wall_loops', 'top_shell_layers', 'bottom_shell_layers',
             'brim_type', 'brim_width', 'spiral_mode', 'enable_prime_tower']

def bobinas():
    """Colores cargados en el ACE, por ranura (biblioteca/bobinas.json)."""
    return json.load(open(os.path.join(AQUI, 'biblioteca', 'bobinas.json'), encoding='utf-8'))

def _cli(args, seg=300):
    # 0x08000000: sin ventana
    return subprocess.run([EXE] + args, capture_output=True, timeout=seg, creationflags=0x08000000).returncode

def _reescribir(origen, destino, cambios, quitar=()):
    """Copia un zip cambiando algunos archivos (cambios: nombre → bytes)."""
    with zipfile.ZipFile(origen) as a, zipfile.ZipFile(destino, 'w', zipfile.ZIP_DEFLATED, compresslevel=4) as b:
        vistos = set()
        for i in a.infolist():
            if i.filename in quitar or i.filename in vistos: continue
            vistos.add(i.filename)
            b.writestr(i.filename, cambios.get(i.filename) if i.filename in cambios else a.read(i.filename))

PLACA = 'Textured PEI Plate'   # Emmanuel usa la cara RUGOSA de la placa (11/12/2026)

def _placa(origen, destino):
    """Copia el proyecto poniendo siempre la placa rugosa (algunos autores traen la lisa)."""
    with zipfile.ZipFile(origen) as z: ps = json.loads(z.read('Metadata/project_settings.config'))
    ps['curr_bed_type'] = PLACA
    _reescribir(origen, destino, {'Metadata/project_settings.config': json.dumps(ps, ensure_ascii=False, indent=1).encode('utf-8')})

def es_proyecto(ruta):
    if not ruta.lower().endswith('.3mf'): return False
    try:
        with zipfile.ZipFile(ruta) as z: return 'Metadata/project_settings.config' in z.namelist()
    except Exception: return False

_PLANTILLAS = {}
_cerrojo = threading.Lock()
def plantilla(fils):
    """Ajustes completos de la Kobra con esos filamentos, hechos por el propio laminador."""
    clave = ';'.join(fils)
    with _cerrojo:
        if clave not in _PLANTILLAS:
            d = tempfile.mkdtemp()
            try:
                # un cubito de 10 mm, solo para que el laminador escriba los ajustes
                v = np.array([[x, y, z] for x in (0, 10) for y in (0, 10) for z in (0, 10)], float)
                c = [(0,1,3),(0,3,2),(4,6,7),(4,7,5),(0,4,5),(0,5,1),(2,3,7),(2,7,6),(0,2,6),(0,6,4),(1,5,7),(1,7,3)]
                _stl(v[np.array(c)], os.path.join(d, 'c.stl'))
                _cli(_ajustes(fils) + ['--arrange', '1', '--outputdir', d, '--export-3mf', 'p.3mf', os.path.join(d, 'c.stl')])
                with zipfile.ZipFile(os.path.join(d, 'p.3mf')) as z:
                    _PLANTILLAS[clave] = json.loads(z.read('Metadata/project_settings.config'))
            finally: shutil.rmtree(d, ignore_errors=True)
        return json.loads(json.dumps(_PLANTILLAS[clave]))

def _ajustes(fils):
    return ['--load-settings', os.path.join(LAM, 'maq.json') + ';' + os.path.join(LAM, 'proc.json'),
            '--load-filaments', ';'.join(os.path.join(LAM, f) for f in fils)]

def _stl(tri, destino):
    tri = np.asarray(tri, '<f4'); n = len(tri)
    r = np.zeros(n, dtype=np.dtype([('n', '<3f4'), ('v', '<9f4'), ('a', '<u2')])); r['v'] = tri.reshape(n, 9)
    r['n'] = -0.0   # sin ningún byte > 127 al principio, el laminador lo toma por un STL de texto y no lo abre
    with open(destino, 'wb') as f: f.write(bytes(80) + struct.pack('<I', n) + r.tobytes())

def _malla(ruta):
    e = ruta.lower().rsplit('.', 1)[-1]
    if e == 'stl': return catalogo._malla_stl(open(ruta, 'rb').read())
    if e == 'obj': return catalogo._malla_obj(ruta)
    if e == '3mf': return catalogo.malla_3mf_colocada(ruta)[0]

def _comprobar(ruta):
    """El proyecto tiene que ser de la Kobra y llevar piezas."""
    with zipfile.ZipFile(ruta) as z:
        p = json.loads(z.read('Metadata/project_settings.config'))
        camas = z.read('Metadata/model_settings.config').decode('utf-8', 'ignore').count('<plate>')
        piezas = z.read('3D/3dmodel.model').decode('utf-8', 'ignore').count('<item ')
    if p.get('printer_model') != 'Anycubic Kobra S1 Max' or not piezas: raise RuntimeError('el proyecto no salió bien')
    return camas

BORDE_MM = '5'   # borde exterior para las piezas que se pueden despegar (12/12/2026: se despegó un cono fidget)

def necesita_borde(tri):
    """Pieza alta para lo poco que apoya, o que apoya muy poco (bolas, conos, espirales, figuritas de pie).
    Mide lo que toca de verdad la cama: las caras planas de abajo del todo."""
    p = tri.reshape(-1, 3); z0 = p[:, 2].min(); alto = p[:, 2].max() - z0
    if alto < 10: return False   # lo bajito y plano se pega solo
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); largo = np.linalg.norm(n, axis=1)
    abajo = (n[:, 2] < -0.98 * largo) & (tri[:, :, 2].max(1) < z0 + 0.1)
    base = largo[abajo].sum() / 2                     # mm² apoyados
    esbelta = alto / max(base, 1) ** .5               # alto comparado con el lado de un cuadrado de esa base
    return base < 150 or esbelta > 2.5 or (base < 400 and esbelta > 1.5)

def _piezas_3mf(z):
    """[(id del objeto, triángulos colocados)] de cada pieza de la cama de un proyecto."""
    modelos = {'/' + n: z.read(n) for n in z.namelist() if n.lower().endswith('.model')}
    principal = next((p for p in modelos if p.lower() == '/3d/3dmodel.model'), None)
    if not principal: return []
    objetos = {}
    for path, xml in modelos.items():
        for o in re.finditer(rb'<object\b([^>]*)>(.*?)</object>', xml, re.S):
            oid = re.search(rb'\bid="(\d+)"', o.group(1)).group(1).decode()
            mm = re.search(rb'<mesh>(.*?)</mesh>', o.group(2), re.S)
            if mm:
                v = np.array(re.findall(rb'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"', mm.group(1)), dtype=float)
                t = np.array(re.findall(rb'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"', mm.group(1)), dtype=int)
                objetos[(path, oid)] = ('malla', v[t] if len(v) and len(t) else np.zeros((0, 3, 3)))
            else:
                objetos[(path, oid)] = ('piezas', [((re.search(rb'p:path="([^"]+)"', a).group(1).decode() if b'p:path=' in a else path),
                                                   re.search(rb'objectid="(\d+)"', a).group(1).decode(),
                                                   catalogo._matriz((re.search(rb'transform="([^"]+)"', a) or [None, None])[1]))
                                                  for a in re.findall(rb'<component\b([^>]*)/?>', o.group(2))])
    def juntar(clave, M, prof=0):
        ob = objetos.get(clave)
        if not ob or prof > 8: return []
        if ob[0] == 'malla': return [(ob[1].reshape(-1, 3) @ M[:3] + M[3]).reshape(-1, 3, 3)]
        return [t for cp, cid, Mc in ob[1] for t in juntar((cp, cid), np.vstack([Mc[:3] @ M[:3], Mc[3] @ M[:3] + M[3]]), prof + 1)]
    sal = []
    for a in re.findall(rb'<item\b([^>]*)/?>', modelos[principal]):
        oid = re.search(rb'objectid="(\d+)"', a).group(1).decode()
        tf = re.search(rb'transform="([^"]+)"', a)
        ts = juntar((principal, oid), catalogo._matriz(tf.group(1) if tf else None))
        if ts: sal.append((oid, np.concatenate(ts)))
    return sal

def poner_bordes(origen, destino):
    """Copia el proyecto poniendo borde exterior a las piezas que lo necesitan. Devuelve cuántas.
    No toca nada si el autor ya eligió un borde (o ninguno) para todo el proyecto, ni las piezas que ya traen el suyo."""
    with zipfile.ZipFile(origen) as z:
        ps = json.loads(z.read('Metadata/project_settings.config'))
        ms = z.read('Metadata/model_settings.config').decode('utf-8') if 'Metadata/model_settings.config' in z.namelist() else ''
        piezas = _piezas_3mf(z) if ms and ps.get('brim_type', 'auto_brim') == 'auto_brim' else []
    quieren = {oid for oid, t in piezas if necesita_borde(t)}
    puestas = 0
    def obj(x):
        nonlocal puestas
        t = x.group(0); oid = x.group(1)
        if oid not in quieren or 'key="brim_type"' in t.split('<part ')[0]: return t
        puestas += 1
        return re.sub(r'(<object id="\d+">)', r'\1\n    <metadata key="brim_type" value="outer_only"/>'
                      r'\n    <metadata key="brim_width" value="%s"/>' % BORDE_MM, t, count=1)
    ms2 = re.sub(r'<object id="(\d+)">.*?</object>', obj, ms, flags=re.S) if quieren else ms
    if puestas: _reescribir(origen, destino, {'Metadata/model_settings.config': ms2.encode('utf-8')})
    else: shutil.copy2(origen, destino)
    return puestas

def sin_soportes(m):
    """Articulados (los soportes los dejarían pegados) y modelos cuyo autor dice que no los llevan."""
    t = ' '.join(str(m.get(k) or '') for k in ('nombre', 'original', 'resumen', 'descripcion')).lower()
    return 'montado' in (m.get('colecciones') or []) or bool(re.search(
        r'sin soportes|no (?:need for )?supports?\b|without (?:any )?supports?|zero supports|support[- ]?free|supports?:? not (?:required|needed)', t))

def de_piezas(m, piezas, destino, tmp):
    """piezas: entradas de m['archivos'] (repetidas si van varias veces) → un proyecto con todas en la cama."""
    notas, rutas, con_soporte = [], [], set()
    reducir = 1.0
    if len(m['archivos']) == 1 or len({p['ruta'] for p in piezas}) == 1:
        # pieza única que no cabe: se reduce sola. Si el modelo lleva más piezas no, porque dejarían de encajar
        mm = piezas[0].get('mm')
        if mm and max(mm) > 350 and sum(1 for a in m['archivos'] if a.get('imprimir')) <= 1:
            reducir = CAMA / max(mm); notas.append('reducido al %d %% para que quepa' % int(reducir * 100))
    grandes = [p for p in piezas if p.get('cabe') is False] if reducir == 1 else []
    if grandes: notas.append('ojo: %d pieza(s) miden más de 35 cm, córtalas en Slicer Next' % len({p['ruta'] for p in grandes}))
    montado = sin_soportes(m)
    hechas = {}
    for p in piezas:
        orig = os.path.join(AQUI, p['ruta']); esc = float(p.get('esc') or 1) * reducir
        if p['ruta'] not in hechas:
            nom = re.sub(r'[^\w áéíóúüñÁÉÍÓÚÜÑ().,+-]', ' ', p.get('es') or os.path.splitext(p['nombre'])[0]).strip()[:50] or 'Pieza'
            base = '%02d %s' % (len(hechas) + 1, nom)
            ext = p['ruta'].lower().rsplit('.', 1)[-1]
            if ext in ('step', 'stp') : 
                dest = os.path.join(tmp, base + '.step'); shutil.copy2(orig, dest)
            elif ext == 'stl' and esc == 1:
                dest = os.path.join(tmp, base + '.stl'); shutil.copy2(orig, dest)
            else:
                t = _malla(orig)
                if t is None or not len(t): notas.append('no se pudo leer ' + p['nombre']); hechas[p['ruta']] = None; continue
                dest = os.path.join(tmp, base + '.stl'); _stl(t * esc, dest)
            hechas[p['ruta']] = dest
            if (p.get('sop') or 0) > 2 and not montado: con_soporte.add(os.path.splitext(os.path.basename(dest))[0])
        if hechas[p['ruta']]: rutas.append(hechas[p['ruta']])
    if not rutas: raise RuntimeError('no hay ninguna pieza que se pueda abrir')
    fil = m.get('filamento') if m.get('filamento') in PERFIL_FIL else 'PLA'
    ace = bobinas()
    fils = [PERFIL_FIL[fil]] * (len(ace) if fil == 'PLA' else 1)
    crudo = os.path.join(tmp, 'crudo.3mf')
    ajustes = _ajustes(fils)
    if len(rutas) > 1:
        # El laminador junta las piezas a pocos milímetros sin contar los soportes ni los bordes de cada una, y luego se niega a
        # laminar («path conflict»): se le dice que todas llevan soporte y borde ancho para que las separe, y después se quita
        pr = json.load(open(os.path.join(LAM, 'proc.json'), encoding='utf-8'))
        pr.update(enable_support='1', support_type='tree(auto)', brim_type='outer_only', brim_width='8')
        f = os.path.join(tmp, 'proc.json'); json.dump(pr, open(f, 'w', encoding='utf-8'))
        ajustes[1] = os.path.join(LAM, 'maq.json') + ';' + f
    rc = _cli(ajustes + ['--orient', '0', '--arrange', '1', '--outputdir', tmp, '--export-3mf', 'crudo.3mf'] + rutas)
    if not os.path.exists(crudo): raise RuntimeError('el laminador no pudo (%s)' % rc)
    with zipfile.ZipFile(crudo) as z:
        ps = json.loads(z.read('Metadata/project_settings.config')); ms = z.read('Metadata/model_settings.config').decode('utf-8')
    if len(rutas) > 1:
        limpio = plantilla(fils)
        for k in ('enable_support', 'support_type', 'brim_type', 'brim_width', 'different_settings_to_system'):
            if k in limpio: ps[k] = limpio[k]
            else: ps.pop(k, None)
    if fil == 'PLA': ps['filament_colour'] = [b['hex'] for b in ace]
    ps['curr_bed_type'] = PLACA
    if ms:
        def obj(x):
            nom = re.search(r'key="name" value="([^"]*)"', x.group(0))
            b = os.path.splitext(os.path.basename(nom.group(1)))[0] if nom else ''
            t = x.group(0)
            if nom: t = t.replace(nom.group(0), 'key="name" value="%s"' % re.sub(r'^\d\d ', '', b), 1)
            if b in con_soporte:
                t = re.sub(r'(<object id="\d+">)', r'\1\n    <metadata key="enable_support" value="1"/>', t, count=1)
            return t
        ms = re.sub(r'<object id=.*?</object>', obj, ms, flags=re.S)
    _reescribir(crudo, destino, {'Metadata/project_settings.config': json.dumps(ps, ensure_ascii=False, indent=1).encode('utf-8'),
                                 'Metadata/model_settings.config': ms.encode('utf-8')})
    if con_soporte: notas.append('soportes puestos en %d pieza(s)' % len(con_soporte))
    return notas

def de_proyecto(ruta, destino, tmp):
    """Un .3mf preparado para otra impresora → para la Kobra, con sus colores y lo principal de sus ajustes."""
    with zipfile.ZipFile(ruta) as z:
        nombres = z.namelist()
        ps = json.loads(z.read('Metadata/project_settings.config'))
        ms = z.read('Metadata/model_settings.config').decode('utf-8', 'replace') if 'Metadata/model_settings.config' in nombres else None
    col = [c if re.fullmatch(r'#[0-9A-Fa-f]{6,8}', c or '') else '#FFFFFF' for c in (ps.get('filament_colour') or [])] or ['#FFFFFF']
    # Los 3MF con «#FFRRGGBB» u opacidad: solo el color
    col = [c[:7] for c in col]
    tipos = [str(t).upper() for t in (ps.get('filament_type') or [])]
    if len(tipos) != len(col): tipos = ['PLA'] * len(col)
    fils = [PERFIL_FIL['TPU' if 'TPU' in t else 'PETG' if 'PETG' in t else 'ASA' if t in ('ASA', 'ABS') else 'PLA'] for t in tipos]
    mezcla = len(set(fils)) > 1
    if mezcla:   # PLA y PETG a la vez atascan la boquilla (el laminador no lo deja): todo del material que más se usa
        usados = [fils[int(e) - 1] for e in re.findall(r'key="extruder" value="(\d+)"', ms or '') if 0 < int(e) <= len(fils)] or fils
        fils = [max(sorted(set(usados)), key=usados.count)] * len(fils)
    nuevo = plantilla(fils); nuevo['filament_colour'] = col
    n = len(col)   # purga entre colores: una casilla por cada cambio posible
    nuevo['flush_volumes_matrix'] = ['0' if a == b else '280' for a in range(n) for b in range(n)]
    nuevo['flush_volumes_vector'] = ['140'] * (2 * n)
    cambiados = []
    for k in DEL_AUTOR:
        v = ps.get(k)
        if v is None or k not in nuevo or type(v) is not type(nuevo[k]) or v == nuevo[k]: continue
        if k == 'layer_height' and not 0.08 <= float(v) <= 0.28: continue
        nuevo[k] = v; cambiados.append(k)
    dif = nuevo.get('different_settings_to_system')
    if dif and cambiados: dif[0] = ';'.join(sorted(set(filter(None, dif[0].split(';'))) | set(cambiados)))
    limpio = os.path.join(tmp, 'limpio.3mf')
    cambios = {'Metadata/project_settings.config': json.dumps(nuevo, ensure_ascii=False, indent=1).encode('utf-8')}
    # Fuera las placas de la otra impresora: se vuelve a colocar todo en la cama de 35 × 35
    if ms is not None: cambios['Metadata/model_settings.config'] = re.sub(r'<plate>.*?</plate>', '', ms, flags=re.S).encode('utf-8')
    _reescribir(ruta, limpio, cambios)
    crudo = os.path.join(tmp, 'crudo.3mf')
    rc = _cli(['--orient', '0', '--arrange', '1', '--outputdir', tmp, '--export-3mf', 'crudo.3mf', limpio])
    if not os.path.exists(crudo): raise RuntimeError('el laminador no pudo (%s)' % rc)
    _placa(crudo, destino)
    de = ps.get('printer_model') or 'otra impresora'
    return ([] if 'Kobra S1 Max' in de else ['venía para %s: pasado a tu Kobra' % de]) + (['usa %d colores y tu ACE tiene 4' % len(col)] if len(col) > 4 else []) \
        + (['mezclaba materiales: todo en ' + fils[0].split('.')[0].replace('_HS', '')] if mezcla else [])

def tal_cual(m, piezas, guardar):
    """Modelos con la subcarpeta «tal cual» (18/12/2026): ya vienen preparados y revisados para la Kobra. No se adapta nada
    (perderían paredes y relleno: así se rompió el organizador v6). Una pieza → su archivo; varias → el proyecto con todas."""
    d = os.path.join(AQUI, m.get('carpeta') or '', 'tal cual')
    if not m.get('carpeta') or not os.path.isdir(d): return None
    rutas = {os.path.join(AQUI, p['ruta']) for p in piezas}
    if len(rutas) > 1: rutas = {os.path.join(d, f) for f in os.listdir(d) if f.lower().endswith('.3mf')}
    if not rutas: raise RuntimeError('falta el proyecto en la carpeta «tal cual»')
    os.makedirs(guardar, exist_ok=True); sal = []
    for r in sorted(rutas):   # se abre una copia: si se guarda encima, el original no se estropea
        dest = os.path.join(guardar, os.path.basename(r))
        if os.path.exists(dest) and open(dest, 'rb').read() != open(r, 'rb').read():   # Emmanuel guardó cambios en la copia: se apartan, no se pisan
            os.replace(dest, dest[:-4] + time.strftime(' (cambiado %d-%m %H%M).3mf'))
        shutil.copyfile(r, dest); sal.append(dest)
    return sal, ['se abre tal cual, con sus paredes y su relleno' + (' (todas las placas juntas: elige arriba la que toca)' if len(piezas) > 1 else '')]

def preparar(m, ns, guardar=LISTOS):
    """m: modelo del catálogo; ns: índices de archivos. Devuelve (rutas de los proyectos, notas)."""
    piezas = [m['archivos'][i] for i in ns]
    tal = tal_cual(m, piezas, guardar)
    if tal: return tal
    proyectos, sueltas = [], []
    for p in piezas:
        r = os.path.join(AQUI, p['ruta'])
        # Un .3mf solo, o de varios colores, conserva su proyecto; el resto va junto en la misma cama
        if es_proyecto(r) and p['ruta'] not in [x['ruta'] for x in proyectos] and len(proyectos) < MAX_PROYECTOS \
                and (len({x['ruta'] for x in piezas}) == 1 or catalogo.colores_3mf(r) > 1): proyectos.append(p)
        elif not (es_proyecto(r) and p['ruta'] in [x['ruta'] for x in proyectos]): sueltas.append(p)
    tareas = [('p', [p]) for p in proyectos] + ([('s', sueltas)] if sueltas else [])
    os.makedirs(guardar, exist_ok=True)
    rutas, notas = [], []
    for tipo, ps in tareas:
        firma = json.dumps([VERSION, tipo, m.get('filamento'), bobinas(), sin_soportes(m),
                            [(p['ruta'], os.path.getmtime(os.path.join(AQUI, p['ruta'])), p.get('esc'), p.get('sop')) for p in ps]])
        nom = re.sub(r'[<>:"/\\|?*]+', ' ', m['nombre']).strip()[:60]
        dest = os.path.join(guardar, '%s [%s].3mf' % (nom, hashlib.md5(firma.encode()).hexdigest()[:8]))
        nota_f = dest[:-4] + '.json'
        if os.path.exists(dest) and os.path.exists(nota_f):
            os.utime(dest); rutas.append(dest); notas += json.load(open(nota_f, encoding='utf-8')); continue
        tmp = tempfile.mkdtemp()
        try:
            hecho = os.path.join(tmp, 'hecho.3mf')
            try:
                n = de_proyecto(os.path.join(AQUI, ps[0]['ruta']), hecho, tmp) if tipo == 'p' else de_piezas(m, ps, hecho, tmp)
            except Exception:
                if tipo != 'p': raise
                if os.environ.get('DEPURAR'): import traceback; traceback.print_exc()
                n = de_piezas(m, ps, hecho, tmp) + ['no se pudieron conservar los colores del autor']
            con_borde = os.path.join(tmp, 'borde.3mf')
            nb = poner_bordes(hecho, con_borde); os.replace(con_borde, hecho)
            if nb: n.append('borde puesto en %d pieza(s) altas o de poca base' % nb)
            camas = _comprobar(hecho)
            if camas > 1: n.append('%d placas' % camas)
            shutil.move(hecho, dest); json.dump(n, open(nota_f, 'w', encoding='utf-8'), ensure_ascii=False)
            rutas.append(dest); notas += n
        finally: shutil.rmtree(tmp, ignore_errors=True)
    if guardar == LISTOS:   # solo se guardan los últimos
        viejos = sorted((os.path.join(LISTOS, f) for f in os.listdir(LISTOS) if f.endswith('.3mf')), key=os.path.getmtime)[:-MAX_CACHE]
        for v in viejos:
            for x in (v, v[:-4] + '.json'):
                try: os.remove(x)
                except OSError: pass
    return rutas, list(dict.fromkeys(notas))

def por_defecto(m):
    ns = [i for i, a in enumerate(m['archivos']) if a.get('imprimir', True) for _ in range(a.get('veces', 1))]
    return (ns or list(range(len(m['archivos']))))[:60]

def todos(hilos):
    from concurrent.futures import ThreadPoolExecutor
    ms = json.load(open(os.path.join(AQUI, 'biblioteca', 'catalogo.json'), encoding='utf-8'))['modelos']
    sal = os.path.join(AQUI, 'biblioteca', 'adaptados.json')
    res = json.load(open(sal, encoding='utf-8')) if os.path.exists(sal) else {}
    faltan = [m for m in ms if not (res.get(m['id'], {}).get('ok') and res[m['id']].get('v') == VERSION)]
    print(len(faltan), 'por probar', flush=True); t0 = time.time()
    def uno(m):
        d = tempfile.mkdtemp()
        try:
            r, n = preparar(m, por_defecto(m), d); return m['id'], {'ok': True, 'v': VERSION, 'notas': n}
        except Exception as e: return m['id'], {'ok': False, 'v': VERSION, 'error': str(e)[:150]}
        finally: shutil.rmtree(d, ignore_errors=True)
    def guarda(): json.dump(res, open(sal, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    with ThreadPoolExecutor(hilos) as ex:
        for k, (i, r) in enumerate(ex.map(uno, faltan), 1):
            res[i] = r
            if not r['ok']: print('FALLA', i, r['error'], flush=True)
            if k % 50 == 0: guarda(); print('%d/%d %.1f s/modelo' % (k, len(faltan), (time.time() - t0) / k), flush=True)
    guarda(); print('FIN', sum(r['ok'] for r in res.values()), 'bien de', len(res), flush=True)

if __name__ == '__main__':
    if sys.argv[1:2] == ['--todos']: todos(int(sys.argv[2]) if len(sys.argv) > 2 else 5)
    else:
        ms = {m['id']: m for m in json.load(open(os.path.join(AQUI, 'biblioteca', 'catalogo.json'), encoding='utf-8'))['modelos']}
        m = ms[sys.argv[1]]; print(*preparar(m, por_defecto(m)), sep='\n')
