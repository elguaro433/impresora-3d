# Envíos de Slicer Next → app del móvil (14/12/2026)
# Cada vez que se manda algo a la impresora, Slicer Next deja una copia del G-code en
#   %TEMP%\anycubicslicer_model\<día>\<hora>\Metadata\MMDD-HHMM-<nombre>_plate(NN)_<material>_<capa>_<tiempo>.gcode
# Este programa las lee y apunta cada envío en «Impresiones» de la app (nube familiar):
# nombre, fecha, horas, gramos, coste y la bobina de ese color (así baja lo que queda en Filamentos).
# El resultado («salió bien / falló») lo marca la persona en el móvil con un toque.
#   pythonw envios.py           → vigila siempre (cada 2 minutos)
#   python envios.py una        → revisa una vez y dice qué ha apuntado
import glob, json, os, re, sys, time, urllib.parse, urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
FAM_ARCHIVO = os.path.join(AQUI, '..', '..', 'Familia', '.clave_familiar_id')
NUBE = 'https://firestore.googleapis.com/v1/projects/familia-diaz-gonzalez/databases/(default)/documents/familias/%s/appdata/impresora-3d'
VISTOS = os.path.join(AQUI, 'biblioteca', 'envios_vistos.json')   # fuera de git: lo ya apuntado (si borras uno en el móvil, no vuelve)
REGISTRO = os.path.join(AQUI, 'biblioteca', 'envios.log')
CARPETA = os.path.join(os.environ.get('TEMP', ''), 'anycubicslicer_model')
JUNTAR_MIN = 60   # reenvíos del mismo archivo en menos de 1 hora = un solo envío (el primero no llegó)
                  # (18/12) salvo que el anterior ya hubiera tenido tiempo de acabar: entonces son dos impresiones

def _val(v):
    if isinstance(v, bool): return {'booleanValue': v}
    if isinstance(v, int): return {'integerValue': str(v)}
    if isinstance(v, float): return {'doubleValue': v}
    if isinstance(v, dict): return {'mapValue': {'fields': {k: _val(x) for k, x in v.items()}}}
    return {'stringValue': str(v)}
def _py(v):
    if 'mapValue' in v: return {k: _py(x) for k, x in v['mapValue'].get('fields', {}).items()}
    for k in ('stringValue', 'booleanValue', 'doubleValue'):
        if k in v: return v[k]
    if 'integerValue' in v: return int(v['integerValue'])
    return None
def nube(metodo='GET', cuerpo=None, mascara=None):
    fam = open(FAM_ARCHIVO, encoding='utf-8').read().strip()
    url = NUBE % fam + ('?updateMask.fieldPaths=' + urllib.parse.quote(mascara) if mascara else '')
    datos = json.dumps(cuerpo).encode('utf-8') if cuerpo is not None else None
    req = urllib.request.Request(url, data=datos, method=metodo, headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=20) as r: return json.load(r)

def apuntar(t):
    try:
        if os.path.getsize(REGISTRO) > 400_000:   # se queda con la mitad más nueva
            datos = open(REGISTRO, encoding='utf-8', errors='ignore').read(); open(REGISTRO, 'w', encoding='utf-8').write(datos[-200_000:])
    except OSError: pass
    try:
        with open(REGISTRO, 'a', encoding='utf-8') as f: f.write(time.strftime('%d/%m %H:%M ') + t + '\n')
    except OSError: pass

NOMBRE_RE = re.compile(r'^(\d{2})(\d{2})-(\d{2})(\d{2})-(.+?)_plate\((\d+)\)_([^_]+)_([\d.]+)_(\d+h)?(\d+m)?(\d+s)?\.gcode$', re.I)

def leer(ruta):
    """Datos de un G-code enviado: lo de la cabecera y el resumen del final."""
    with open(ruta, 'rb') as f:
        cab = f.read(6000).decode('utf-8', 'ignore')
        f.seek(0, 2); n = f.tell(); f.seek(max(0, n - 80000))
        fin = f.read().decode('utf-8', 'ignore')
    def num_lista(clave):
        m = re.search(r'^; ' + re.escape(clave) + r' = (.+)$', fin, re.M)
        return [float(x) for x in re.findall(r'[\d.]+', m.group(1))] if m else []
    def texto(clave):
        m = re.search(r'^; ' + re.escape(clave) + r' = (.*)$', fin, re.M)
        return m.group(1).strip() if m else ''
    t = texto('estimated printing time (normal mode)')
    h = sum(int(v) * {'d': 24, 'h': 1, 'm': 1 / 60, 's': 1 / 3600}[u] for v, u in re.findall(r'(\d+)([dhms])', t))
    carpeta = ''
    m = re.search(r'"name":"([^"]+)"', cab)
    if m and '/' in m.group(1): carpeta = m.group(1).split('/')[-2].replace('_', ' ').strip()
    return {'gramos': num_lista('filament used [g]'), 'coste': (num_lista('total filament cost') or [0])[0],
            'colores': [c.strip() for c in texto('filament_colour').replace('"', '').split(';') if c.strip()],
            'tipos': [c.strip() for c in texto('filament_type').replace('"', '').split(';') if c.strip()],
            'horas': round(h, 2), 'carpeta': carpeta}

def id_envio(e): return 'env%04d%02d%02d%02d%02d' % (e['anio'], e['mes'], e['dia'], e['hh'], e['mi'])

def buscar_envios():
    """Envíos agrupados: [(clave, datos)] del más viejo al más nuevo."""
    vistos_arch = {}
    for ruta in glob.glob(os.path.join(CARPETA, '*', '*', 'Metadata', '*.gcode')):
        b = os.path.basename(ruta); m = NOMBRE_RE.match(b)
        if not m or b in vistos_arch: continue
        anio = time.localtime(os.path.getmtime(ruta)).tm_year
        mes, dia, hh, mi = (int(x) for x in m.group(1, 2, 3, 4))
        vistos_arch[b] = {'ruta': ruta, 'anio': anio, 'mes': mes, 'dia': dia, 'hh': hh, 'mi': mi, 'base': m.group(5),
                          'placa': int(m.group(6)), 'material': m.group(7), 'capa': m.group(8),
                          'dura': int((m.group(9) or '0')[:-1] or 0) * 60 + int((m.group(10) or '0')[:-1] or 0),   # minutos
                          't': time.mktime((anio, mes, dia, hh, mi, 0, 0, 0, -1))}
    envios = sorted(vistos_arch.values(), key=lambda e: e['t'])
    juntos = []
    for e in envios:   # el mismo archivo mandado varias veces seguidas: vale el último
        a = juntos[-1] if juntos else None
        if a and a['base'] == e['base'] and a['placa'] == e['placa'] and e['t'] - a['t'] < min(JUNTAR_MIN, a['dura'] or JUNTAR_MIN) * 60:
            # 'antes': los envíos a los que sustituye. Si ya estaban apuntados, revisar() los quita (18/12: salían 10 «Corpo36»)
            juntos[-1] = dict(e, veces=a.get('veces', 1) + 1, antes=a.get('antes', []) + [id_envio(a)])
        else: juntos.append(e)
    return juntos

def _rgb(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) if len(h) == 6 else None
def bobina_de(color, tipo, fil):
    """La bobina activa de color más parecido (las que están en el ACE ganan si están casi igual de cerca)."""
    c = _rgb(color or '')
    if not c: return ''
    mejor, dmin = '', 1e9
    for fid, f in fil.items():
        if f.get('acabado'): continue
        r = _rgb(f.get('hex') or '')
        if not r: continue
        d = sum((a - b) ** 2 for a, b in zip(c, r)) ** .5 - (30 if f.get('ranura') else 0)   # la que está puesta en el ACE gana
        if tipo and f.get('material') and tipo.upper() not in f['material'].upper(): d += 40
        if d < dmin: mejor, dmin = fid, d
    return mejor if dmin < 90 else ''

def revisar(hablar=False):
    try: vistos = set(json.load(open(VISTOS, encoding='utf-8')))
    except Exception: vistos = set()
    nuevos = [e for e in buscar_envios() if id_envio(e) not in vistos]
    if not nuevos:
        if hablar: print('Nada nuevo.')
        return 0
    campos = nube().get('fields', {})
    fil = _py(campos['filamentos']) if 'filamentos' in campos else {}
    imp = _py(campos['impresiones']) if 'impresiones' in campos else {}
    dis = _py(campos['disenos']) if 'disenos' in campos else {}
    hechos = 0
    for e in nuevos:
        iid = id_envio(e)
        if iid in imp: vistos.add(iid); continue
        d = leer(e['ruta'])
        usos = {}
        for i, g in enumerate(d['gramos']):
            if g <= 0: continue
            fid = bobina_de(d['colores'][i] if i < len(d['colores']) else '', d['tipos'][i] if i < len(d['tipos']) else '', fil)
            if fid: usos[fid] = round(usos.get(fid, 0) + g, 1)
        gramos = round(sum(d['gramos']), 1)
        nombre = e['base'].strip() + (' (placa %d)' % e['placa'] if e['placa'] > 1 else '')
        if d['carpeta'] and d['carpeta'].lower() not in nombre.lower(): nombre = d['carpeta'] + ' — ' + nombre
        notas = 'Enviado desde Slicer Next a las %02d:%02d (%s, capa %s mm' % (e['hh'], e['mi'], e['material'], e['capa'])
        notas += ', %s colores)' % len(usos) if len(usos) > 1 else ')'
        if e.get('veces', 1) > 1: notas += '. Se mandó %d veces seguidas; cuenta como una.' % e['veces']
        notas += ' Toca ✅ o ❌ cuando termine.'
        p = {'id': iid, 'nombre': nombre, 'fecha': '%04d-%02d-%02d' % (e['anio'], e['mes'], e['dia']),
             'inicio': '%04d-%02d-%02dT%02d:%02d' % (e['anio'], e['mes'], e['dia'], e['hh'], e['mi']),
             'horas': d['horas'], 'gramos': gramos, 'ok': '', 'auto': True, 'notas': notas,
             'filId': max(usos, key=usos.get) if usos else ''}
        if len(usos) > 1: p['usos'] = usos
        if d['coste']: p['costeSlicer'] = round(d['coste'], 2)
        nube('PATCH', {'fields': {'impresiones': _val({iid: p})}}, 'impresiones.' + iid)
        imp[iid] = p
        for viejo in e.get('antes', []):   # el reenvío sustituye al anterior, si nadie lo ha marcado ya con ✅ o ❌
            vistos.add(viejo)
            if imp.get(viejo, {}).get('auto') and not imp[viejo].get('ok'):
                nube('PATCH', {'fields': {}}, 'impresiones.' + viejo); imp.pop(viejo)
                apuntar('Quitado (se volvió a mandar): %s' % viejo)
        # Si estaba en Diseños como «por imprimir», pasa a impreso
        clave = re.sub(r'[^a-z0-9]', '', nombre.lower())
        for did, x in dis.items():
            n = re.sub(r'[^a-z0-9]', '', (x.get('nombre') or '').lower())
            if x.get('estado') != 'impreso' and len(n) >= 6 and n in clave:
                x = dict(x, estado='impreso')
                nube('PATCH', {'fields': {'disenos': _val({did: x})}}, 'disenos.' + did)
        vistos.add(iid); hechos += 1
        apuntar('Apuntado: %s · %s · %.1f h · %.0f g' % (p['fecha'], nombre, p['horas'], gramos))
        if hablar: print('Apuntado:', p['fecha'], nombre, p['horas'], 'h', gramos, 'g', 'bobina', p['filId'] or '?')
    json.dump(sorted(vistos), open(VISTOS, 'w', encoding='utf-8'))
    return hechos

if __name__ == '__main__':
    if 'una' in sys.argv[1:]:
        revisar(hablar=True); sys.exit(0)
    import ctypes
    k32 = ctypes.WinDLL('kernel32', use_last_error=True)
    _m = k32.CreateMutexW(None, False, 'Impresora3D_envios')   # una sola copia a la vez
    if ctypes.get_last_error() == 183: sys.exit(0)
    apuntar('Vigilante en marcha')
    while True:
        try: revisar()
        except Exception as ex: apuntar('Error: %r' % ex)
        time.sleep(120)
