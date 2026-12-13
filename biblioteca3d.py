# «Biblioteca 3D»: programa del PC con tus modelos gratis.
# Abre una ventana (Edge en modo app) con las fotos; el botón «Abrir en Slicer Next» lanza el programa con el archivo.
# Se arranca con «Biblioteca 3D.vbs» (o: pythonw biblioteca3d.py). Se cierra solo unos minutos después de cerrar la ventana.
import datetime, http.server, json, os, socket, subprocess, sys, threading, time, urllib.parse, urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import importlib
import catalogo, thingiverse

# Nube (la misma que la app del móvil): familias/<id>/appdata/impresora-3d, campo «disenos».
# El <id> sale de la clave familiar y solo está en el PC (..\..\Familia\.clave_familiar_id).
FAM_ARCHIVO = os.path.join(AQUI, '..', '..', 'Familia', '.clave_familiar_id')
NUBE = 'https://firestore.googleapis.com/v1/projects/familia-diaz-gonzalez/databases/(default)/documents/familias/%s/appdata/impresora-3d'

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
def id_diseno(mid):  # el mismo que usa la app del móvil
    return 'bib_' + ''.join(c if c.isalnum() else '_' for c in mid)

PUERTO = 8767
SLICER = r'C:\Program Files\AnycubicSlicerNext\AnycubicSlicerNext.exe'

def slicer_abierto():
    """13/12/2026: si Slicer Next ya está abierto, abrir otro archivo AÑADE las piezas al proyecto abierto (se mezclan)."""
    try:
        r = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq AnycubicSlicerNext.exe', '/NH'], capture_output=True, text=True,
                           creationflags=0x08000000, timeout=15)
        return 'anycubicslicernext.exe' in r.stdout.lower()
    except Exception: return False
def cerrar_slicer(espera=90):
    """Le pide a Slicer Next que se cierre (como pulsar la X: si hay algo sin guardar, él pregunta). Espera a que se cierre."""
    subprocess.run(['taskkill', '/IM', 'AnycubicSlicerNext.exe'], capture_output=True, creationflags=0x08000000)
    for _ in range(espera):
        if not slicer_abierto(): time.sleep(1); return True
        time.sleep(1)
    return False
NAVEGADORES = [r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
               r'C:\Program Files\Microsoft\Edge\Application\msedge.exe',
               r'C:\Program Files\Google\Chrome\Application\chrome.exe']
ultimo_latido = time.time()

def hacer_catalogo():
    # Vuelve a cargar catalogo.py por si se ha mejorado mientras el programa estaba abierto
    import piezas
    importlib.reload(piezas); importlib.reload(catalogo); return catalogo.hacer()

def leer_catalogo():
    ruta = os.path.join(AQUI, 'biblioteca', 'catalogo.json')
    if not os.path.exists(ruta): hacer_catalogo()
    return {m['id']: m for m in json.load(open(ruta, encoding='utf-8'))['modelos']}

def ruta_segura(rel):
    p = os.path.normpath(os.path.join(AQUI, rel))
    if not p.startswith(os.path.join(AQUI, 'biblioteca') + os.sep): raise ValueError('ruta fuera de la biblioteca')
    return p

class Manejador(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=AQUI, **k)
    def log_message(self, *a): pass
    def end_headers(self):
        # Que la ventana pida siempre la página y el catálogo nuevos (no la copia guardada)
        if not self.path.startswith('/biblioteca/miniaturas/'): self.send_header('Cache-Control', 'no-cache')
        super().end_headers()
    def responder(self, datos, codigo=200):
        cuerpo = json.dumps(datos, ensure_ascii=False).encode('utf-8')
        self.send_response(codigo); self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(cuerpo))); self.end_headers(); self.wfile.write(cuerpo)
    def do_POST(self):
        if self.headers.get('X-Biblioteca') != '1': return self.send_error(403)
        try:
            if self.path.startswith('/api/foto3d'): return _post_foto3d(self, self.path)
            if self.path == '/api/importar': return _post_importar(self)
            self.send_error(404)
        except Exception as e:
            self.responder({'ok': False, 'error': str(e)}, 500)
    def do_GET(self):
        global ultimo_latido
        u = urllib.parse.urlparse(self.path); q = dict(urllib.parse.parse_qsl(u.query))
        if u.path == '/':
            self.send_response(302); self.send_header('Location', '/biblioteca.html'); self.end_headers(); return
        if not u.path.startswith('/api/'):
            # Solo la página, las fotos y el catálogo: nada oculto (.thingiverse_token) ni programas
            partes = u.path.strip('/').split('/')
            if any(p.startswith('.') for p in partes) or u.path.endswith(('.py', '.vbs', '.ico')) or partes[0] in ('papeles', '__pycache__'):
                return self.send_error(404)
            return super().do_GET()
        # Las órdenes solo valen desde la propia página (otra web no puede poner esta cabecera)
        if self.headers.get('X-Biblioteca') != '1': return self.send_error(403)
        ultimo_latido = time.time()
        try:
            if u.path == '/api/latido':  # 'v' cambia cuando la página se mejora: la ventana se recarga sola
                cat = os.path.join(AQUI, 'biblioteca', 'catalogo.json')   # 'c' cambia cuando hay fotos o modelos nuevos
                return self.responder({'ok': True, 'v': int(os.path.getmtime(os.path.join(AQUI, 'biblioteca.html'))),
                                       'c': int(os.path.getmtime(cat)) if os.path.exists(cat) else 0})
            if u.path == '/api/actualizar':
                t0 = time.time(); cat = hacer_catalogo()
                nuevos = sum(1 for m in cat if (m.get('llegada') or 0) >= t0 - 2)
                return self.responder({'ok': True, 'modelos': len(cat), 'nuevos': nuevos, 'segundos': round(time.time() - t0)})
            if u.path == '/api/tv/buscar':
                return self.responder({'ok': True, 'hits': thingiverse.buscar(q.get('q', ''), int(q.get('p', '1')))})
            if u.path == '/api/tv/traer':
                c = thingiverse.traer(q['tv'], q.get('tema') or 'Otros')
                if not c: return self.responder({'ok': False, 'error': 'Ese modelo no trae archivos que se puedan imprimir'})
                hacer_catalogo(); return self.responder({'ok': True, 'id': 'tv-' + q['tv']})
            if u.path == '/api/descarga':  # cómo va la descarga en bloque de Thingiverse
                log = os.path.join(AQUI, 'biblioteca', 'thingiverse', 'descarga.log')
                lineas = open(log, encoding='utf-8', errors='replace').read().splitlines()[-200:] if os.path.exists(log) else []
                activa = 'thingiverse.py' in subprocess.run(['powershell', '-NoProfile', '-Command',
                    "Get-CimInstance Win32_Process -Filter \"Name like 'python%'\" | ForEach-Object CommandLine"],
                    capture_output=True, text=True, creationflags=0x08000000).stdout
                if q.get('seguir') == '1' and not activa:
                    subprocess.Popen(['wscript.exe', os.path.join(AQUI, 'Descargar modelos.vbs')]); activa = True
                temas = [l.strip('= ').split(':')[0] for l in lineas if l.startswith('==')]
                hecho = [l for l in lineas if l.strip().startswith('[')]
                return self.responder({'ok': True, 'activa': activa, 'tema': temas[-1] if temas else '',
                                       'ultimo': hecho[-1].strip() if hecho else '', 'fin': bool(lineas) and lineas[-1].strip() == 'FIN',
                                       'modelos': len(thingiverse.bajados())})
            if u.path == '/api/nube':
                d = _py({'mapValue': {'fields': nube().get('fields', {})}}).get('disenos') or {}
                return self.responder({'ok': True, 'marcas': {x['biblio']: x.get('estado', 'quiero') for x in d.values() if isinstance(x, dict) and x.get('biblio')}})
            m = leer_catalogo().get(q.get('id', ''))
            if not m: return self.responder({'ok': False, 'error': 'No encuentro ese modelo'}, 404)
            if u.path == '/api/abrir':
                # ns=0,2,2,5 → esas piezas (repetidas si hay que imprimirlas 2 veces), todas a la vez en la misma cama
                if q.get('ns'): arch = [m['archivos'][int(x)] for x in q['ns'].split(',')[:60] if x.isdigit() and int(x) < len(m['archivos'])]
                elif q.get('n', '') != '': arch = [m['archivos'][int(q['n'])]]
                else: arch = [a for a in m['archivos'] if a.get('imprimir', True) for _ in range(a.get('veces', 1))] or m['archivos']
                if not os.path.exists(SLICER): return self.responder({'ok': False, 'error': 'No está instalado Anycubic Slicer Next'})
                if slicer_abierto():
                    if q.get('cerrar') != '1': return self.responder({'ok': False, 'abierto': True})
                    if not cerrar_slicer(): return self.responder({'ok': False, 'error': 'Slicer Next sigue abierto: guarda o cierra su ventana y vuelve a pulsar «Abrir en Slicer Next»'})
                # (11/12) Se abre un proyecto ya preparado para la Kobra S1 Max (adaptar.py); los originales no se tocan
                notas, adaptado = [], True
                try:
                    import adaptar
                    importlib.reload(adaptar)
                    cuales = [m['archivos'].index(a) for a in arch]
                    rutas, notas = adaptar.preparar(m, cuales[:60])
                except Exception as e:
                    adaptado = False; rutas = [ruta_segura(a['ruta']) for a in arch]; notas = ['no se pudo preparar (%s): se abre el original' % str(e)[:80]]
                if adaptado:
                    for r in rutas: subprocess.Popen([SLICER, r], cwd=os.path.dirname(SLICER))   # cada proyecto, en su ventana
                else: subprocess.Popen([SLICER] + rutas, cwd=os.path.dirname(SLICER))
                return self.responder({'ok': True, 'adaptado': adaptado, 'notas': notas, 'ventanas': len(rutas) if adaptado else 1})
            if u.path == '/api/quitar':
                carpeta = ruta_segura(m['carpeta'])
                if os.path.basename(carpeta.rstrip(os.sep)) in ('anycubic', 'nasa', 'thingiverse', 'mios', 'biblioteca'):
                    # Carpeta compartida (los 10 de Anycubic): se quitan solo sus archivos
                    objetivos = [ruta_segura(a['ruta']) for a in m['archivos']]
                else:
                    objetivos = [carpeta]
                import subprocess as sp
                for o in objetivos:
                    tipo = 'DeleteDirectory' if os.path.isdir(o) else 'DeleteFile'
                    ps = ("Add-Type -AssemblyName Microsoft.VisualBasic; [Microsoft.VisualBasic.FileIO.FileSystem]::%s("
                          "$env:QUITAR, 'OnlyErrorDialogs', 'SendToRecycleBin')" % tipo)
                    sp.run(['powershell', '-NoProfile', '-Command', ps], env=dict(os.environ, QUITAR=o), check=True,
                           creationflags=0x08000000)
                n = len(hacer_catalogo())
                return self.responder({'ok': True, 'modelos': n})
            if u.path == '/api/marcar':  # estado: quiero | impreso | nada
                did = id_diseno(m['id']); est = q.get('estado', 'quiero')
                if est == 'nada':
                    nube('PATCH', {'fields': {}}, 'disenos.' + did)
                else:
                    doc = {'id': did, 'biblio': m['id'], 'nombre': m['nombre'], 'enlace': m.get('enlace', ''), 'fuente': 'Otro',
                           'filamento': m.get('filamento', ''), 'estado': est, 'alta': datetime.date.today().isoformat(),
                           'notas': 'De la biblioteca del PC (%s).' % m['fuente']}
                    nube('PATCH', {'fields': {'disenos': _val({did: doc})}}, 'disenos.' + did)
                return self.responder({'ok': True})
            if u.path == '/api/cama':  # las piezas elegidas colocadas en la cama de 350 × 350 (una cama por tirada)
                import numpy as np, struct
                ns = [int(x) for x in q.get('ns', '').split(',') if x.isdigit() and int(x) < len(m['archivos'])][:60]
                PALETA = np.array([(.31, .61, .91), (.95, .63, .37), (.44, .83, .61), (.85, .45, .65), (.95, .82, .35), (.55, .5, .9)])
                mallas = []
                for k, i in enumerate(ns):
                    ruta = ruta_segura(m['archivos'][i]['ruta'])
                    if ruta.lower().endswith('.stl'): t, col = catalogo._malla_stl(open(ruta, 'rb').read()), None
                    elif ruta.lower().endswith('.3mf'): t, col = catalogo.malla_3mf_colocada(ruta)
                    elif ruta.lower().endswith('.obj'): t, col = catalogo._malla_obj(ruta), None
                    else: continue
                    if t is None or not len(t): continue
                    t = t * float(m['archivos'][i].get('esc') or 1)   # archivos en pulgadas o cm: a su tamaño real
                    if col is None: col = np.tile(PALETA[i % len(PALETA)], (len(t), 1))
                    mallas.append((t, col))
                if not mallas: return self.send_error(404)
                huellas = []
                for t, _ in mallas:
                    p = t.reshape(-1, 3); huellas.append(tuple((p.max(0) - p.min(0))[:2]))
                sitios = catalogo.colocar_en_camas(huellas)
                T, C = [], []
                for (t, col), (cama, x, y), (w, h) in zip(mallas, sitios, huellas):
                    p = t.reshape(-1, 3); p = p - p.min(0)
                    if w < h: p = np.column_stack([p[:, 1], w - p[:, 0], p[:, 2]])  # girada 90° (como en colocar_en_camas)
                    p = p + [x + cama * (catalogo.MAQUINA[0] + 40), y, 0]
                    T.append(p.reshape(-1, 3, 3)); C.append(col)
                t = np.concatenate(T); col = np.concatenate(C)
                reg = np.zeros(len(t), dtype=np.dtype([('n', '<3f4'), ('v', '<9f4'), ('a', '<u2')]))
                reg['v'] = t.astype('<f4').reshape(-1, 9)
                c5 = np.round((col ** 2.2) * 31).astype(int); reg['a'] = c5[:, 0] | (c5[:, 1] << 5) | (c5[:, 2] << 10)
                cuerpo = b'Cama de la Biblioteca 3D COLOR=\xc8\xc8\xc8\xff'.ljust(80, b' ') + struct.pack('<I', len(t)) + reg.tobytes()
                self.send_response(200); self.send_header('Content-Type', 'application/octet-stream')
                self.send_header('X-Camas', str(max(s[0] for s in sitios) + 1))
                self.send_header('Content-Length', str(len(cuerpo))); self.end_headers(); self.wfile.write(cuerpo)
                return
            if u.path == '/api/malla':  # un 3MF convertido a STL para el visor 3D
                import numpy as np, struct
                ruta = ruta_segura(m['archivos'][int(q.get('n', '0'))]['ruta'])
                t, col = catalogo.malla_3mf_colocada(ruta)
                if t is None: return self.send_error(404)
                reg = np.zeros(len(t), dtype=np.dtype([('n', '<3f4'), ('v', '<9f4'), ('a', '<u2')]))
                reg['v'] = t.astype('<f4').reshape(-1, 9)
                cab = b'3MF de la Biblioteca 3D'
                if col is not None:  # color de cada triángulo (formato «COLOR=» de los STL), ya en lineal
                    c5 = np.round((col ** 2.2) * 31).astype(int)
                    reg['a'] = c5[:, 0] | (c5[:, 1] << 5) | (c5[:, 2] << 10)
                    cab += b' COLOR=\xc8\xc8\xc8\xff'
                cuerpo = cab.ljust(80, b' ') + struct.pack('<I', len(t)) + reg.tobytes()
                self.send_response(200); self.send_header('Content-Type', 'application/octet-stream')
                self.send_header('Content-Length', str(len(cuerpo))); self.end_headers(); self.wfile.write(cuerpo)
                return
            if u.path == '/api/renombrar':
                nuevo = q.get('nombre', '').strip()[:120]
                if not nuevo: return self.responder({'ok': False, 'error': 'Falta el nombre'})
                rn = os.path.join(AQUI, 'biblioteca', 'nombres_es.json')
                nombres = json.load(open(rn, encoding='utf-8')) if os.path.exists(rn) else {}
                nombres[catalogo.clave_nombre(m['id'])] = nuevo
                json.dump(nombres, open(rn, 'w', encoding='utf-8'), ensure_ascii=False, indent=1, sort_keys=True)
                hacer_catalogo(); return self.responder({'ok': True})
            if u.path == '/api/carpeta':
                subprocess.Popen(['explorer', ruta_segura(m['carpeta'])])
                return self.responder({'ok': True})
            self.responder({'ok': False, 'error': 'No sé hacer eso'}, 404)
        except Exception as e:
            self.responder({'ok': False, 'error': str(e)}, 500)

def _post_foto3d(self, ruta):
    """📷 Foto a 3D: guarda la pieza en biblioteca/mios/<nombre>/ (con la foto) y la abre si se pide."""
    import base64, re, foto3d
    n = int(self.headers.get('Content-Length') or 0)
    if n > 40e6: return self.responder({'ok': False, 'error': 'La foto es demasiado grande'}, 413)
    d = json.loads(self.rfile.read(n) or b'{}')
    mios = os.path.join(AQUI, 'biblioteca', 'mios')
    if ruta == '/api/foto3d/traer':
        return _traer_imagen(self, str(d.get('url') or ''))
    if ruta == '/api/foto3d':
        modo = d.get('modo') if d.get('modo') in ('litofania', 'relieve', 'silueta', 'figura') else 'litofania'
        datos = base64.b64decode(d['foto'])
        if modo == 'figura':
            stl, png, txt = foto3d.figura_ia(datos, min(330, max(20, float(d.get('ancho') or 80))))
        else: stl, png, txt = foto3d.convertir(datos, modo, min(330, max(20, float(d.get('ancho') or 100))),
                                         min(15, max(0.5, float(d.get('grosor') or 3))), bool(d.get('invertir')),
                                         bool(d.get('anilla')), bool(d.get('marco', True)))
        nombre = re.sub(r'[<>:"/\\|?*]+', ' ', str(d.get('nombre') or 'Foto')).strip()[:60] or 'Foto'
        etiqueta = {'litofania': 'litofanía', 'relieve': 'relieve', 'silueta': 'silueta', 'figura': 'figura IA'}[modo]
        carpeta = os.path.join(mios, '%s (%s)' % (nombre, etiqueta))
        k = 2
        while os.path.exists(carpeta): carpeta = os.path.join(mios, '%s (%s %d)' % (nombre, etiqueta, k)); k += 1
        os.makedirs(carpeta)
        open(os.path.join(carpeta, '%s.stl' % nombre), 'wb').write(stl)
        open(os.path.join(carpeta, 'foto.png'), 'wb').write(png)
        open(os.path.join(carpeta, 'original.jpg'), 'wb').write(datos)
        return self.responder({'ok': True, 'carpeta': os.path.basename(carpeta), 'texto': txt, 'vista': base64.b64encode(png).decode()})
    carpeta = os.path.normpath(os.path.join(mios, str(d.get('carpeta') or '')))
    if not carpeta.startswith(mios + os.sep) or not os.path.isdir(carpeta): return self.responder({'ok': False, 'error': 'No encuentro la pieza'})
    if ruta == '/api/foto3d/carpeta':
        subprocess.Popen(['explorer', carpeta]); return self.responder({'ok': True})
    if ruta == '/api/foto3d/laminar':
        if not os.path.exists(SLICER): return self.responder({'ok': False, 'error': 'No está instalado Anycubic Slicer Next'})
        stl = [os.path.join(carpeta, x) for x in os.listdir(carpeta) if x.lower().endswith('.stl')]
        subprocess.Popen([SLICER] + stl, cwd=os.path.dirname(SLICER)); return self.responder({'ok': True})
    return self.responder({'ok': False, 'error': 'No sé hacer eso'}, 404)

def _post_importar(self):
    """📥 Meter modelo: guarda en biblioteca/mios/<nombre>/ los STL/3MF/OBJ/STEP (o un ZIP con ellos) que se arrastran
    a la ventana, p. ej. lo bajado de MakerWorld, Tripo o Meshy. Los STEP se pasan a STL."""
    import base64, re, zipfile, io as _io
    n = int(self.headers.get('Content-Length') or 0)
    if n > 400e6: return self.responder({'ok': False, 'error': 'Es demasiado grande (más de 300 MB)'}, 413)
    d = json.loads(self.rfile.read(n) or b'{}')
    VALE = ('.stl', '.3mf', '.obj', '.step', '.stp', '.jpg', '.jpeg', '.png', '.webp')
    limpio = lambda x: re.sub(r'[<>:"/\\|?*\x00-\x1f]+', ' ', x).strip(' .')[:80]
    nombre = limpio(str(d.get('nombre') or '')) or 'Modelo'
    mios = os.path.join(AQUI, 'biblioteca', 'mios'); carpeta = os.path.join(mios, nombre); k = 2
    while os.path.exists(carpeta): carpeta = os.path.join(mios, '%s %d' % (nombre, k)); k += 1
    guardados = []
    def guardar(nom, datos):
        nom = limpio(os.path.basename(nom.replace('\\', '/')))
        if not nom.lower().endswith(VALE): return
        os.makedirs(carpeta, exist_ok=True)
        base, ext = os.path.splitext(nom); destino = os.path.join(carpeta, nom); j = 2
        while os.path.exists(destino): destino = os.path.join(carpeta, '%s %d%s' % (base, j, ext)); j += 1
        open(destino, 'wb').write(datos); guardados.append(destino)
    for a in d.get('archivos') or []:
        datos = base64.b64decode(a.get('datos') or '')
        if str(a.get('nombre', '')).lower().endswith('.zip'):
            with zipfile.ZipFile(_io.BytesIO(datos)) as z:
                for i in z.infolist():
                    if not i.is_dir() and i.file_size < 300e6: guardar(i.filename, z.read(i))
        else: guardar(str(a.get('nombre') or ''), datos)
    modelos = [g for g in guardados if g.lower().endswith(('.stl', '.3mf', '.obj', '.step', '.stp'))]
    if not modelos:
        for g in guardados: os.remove(g)
        if os.path.isdir(carpeta): os.rmdir(carpeta)
        return self.responder({'ok': False, 'error': 'No había ningún modelo (STL, 3MF, OBJ o STEP)'})
    steps = [g for g in modelos if g.lower().endswith(('.step', '.stp'))]
    if steps:
        try:
            import step_a_stl
            os.makedirs(os.path.join(carpeta, 'original step'), exist_ok=True)
            for g in steps:
                step_a_stl.convertir(g, os.path.splitext(g)[0] + '.stl')
                os.replace(g, os.path.join(carpeta, 'original step', os.path.basename(g)))
        except Exception: pass
    return self.responder({'ok': True, 'carpeta': os.path.basename(carpeta), 'modelos': len(modelos)})

def _traer_imagen(self, url):
    """Baja una imagen de internet (enlace pegado o arrastrado) y la devuelve tal cual, comprobando que es una imagen."""
    import urllib.request, urllib.parse, ipaddress, socket, io as _io
    from PIL import Image
    try:
        u = urllib.parse.urlparse(url)
        if u.scheme not in ('http', 'https') or not u.hostname: raise ValueError('el enlace no es de internet')
        for info in socket.getaddrinfo(u.hostname, None):
            ip = ipaddress.ip_address(info[4][0])
            if ip.is_private or ip.is_loopback or ip.is_link_local: raise ValueError('ese enlace no vale')
        # curl de Windows usa los certificados del sistema (Python falla con algunas webs, p. ej. Wikipedia)
        r = subprocess.run(['curl.exe', '-sSfL', '--max-time', '25', '--max-filesize', '25000000', '--proto', '=http,https',
                            '-A', 'Mozilla/5.0', '-H', 'Accept: image/*,*/*', url], capture_output=True, timeout=40,
                           creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
        if r.returncode: raise ValueError('la página no deja bajarla')
        datos = r.stdout
        if len(datos) > 25_000_000: raise ValueError('la imagen es demasiado grande')
        im = Image.open(_io.BytesIO(datos)); im.load()
        if im.format not in ('JPEG', 'PNG', 'WEBP', 'GIF', 'BMP'):
            b = _io.BytesIO(); im.convert('RGB').save(b, 'PNG'); datos, fmt = b.getvalue(), 'PNG'
        else: fmt = im.format
    except Exception as e:
        msg = str(e) if isinstance(e, ValueError) else 'no es una imagen o la página no deja bajarla'
        return self.responder({'ok': False, 'error': msg}, 400)
    self.send_response(200)
    self.send_header('Content-Type', 'image/' + fmt.lower()); self.send_header('Content-Length', str(len(datos)))
    self.end_headers(); self.wfile.write(datos)

def abrir_ventana():
    url = 'http://127.0.0.1:%d/biblioteca.html' % PUERTO
    for n in NAVEGADORES:
        if os.path.exists(n):
            datos = os.path.join(os.environ.get('LOCALAPPDATA', AQUI), 'Biblioteca3D')
            subprocess.Popen([n, '--app=' + url, '--user-data-dir=' + datos, '--window-size=1280,860'])
            return
    import webbrowser; webbrowser.open(url)

def ya_abierto():
    try:
        with socket.create_connection(('127.0.0.1', PUERTO), timeout=0.5): return True
    except OSError: return False

if __name__ == '__main__':
    if ya_abierto():
        abrir_ventana(); sys.exit(0)
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', PUERTO), Manejador)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    abrir_ventana()
    # Se apaga solo si la ventana lleva 3 minutos cerrada (la página da un latido cada 30 s)
    while time.time() - ultimo_latido < 180: time.sleep(10)
    srv.shutdown()
