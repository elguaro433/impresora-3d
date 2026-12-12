# Lamina cada pieza con el Anycubic Slicer Next (perfil 0,20 mm Standard de la Kobra S1 Max, PLA)
# y guarda minutos y gramos reales en biblioteca/laminado_cache.json
import json, os, re, subprocess, sys, shutil, tempfile, threading, time, struct
sys.path.insert(0, r'C:/Users/hpint/Desktop/Proyectos/Personal/Impresora3D')
import numpy as np
from catalogo import _malla_stl, _malla_obj, malla_3mf_colocada
def stl_temporal(ruta, esc, carpeta):
    if ruta.lower().endswith('.3mf'): tri = malla_3mf_colocada(ruta)[0]   # proyecto de otra impresora: solo sus piezas
    else: tri = _malla_obj(ruta) if ruta.lower().endswith('.obj') else _malla_stl(open(ruta, 'rb').read())
    tri = (tri * esc).astype('<f4')
    n = len(tri); dest = os.path.join(carpeta, 'pieza.stl')
    rec = np.zeros(n, dtype=np.dtype([('n', '<3f4'), ('v', '<9f4'), ('a', '<u2')])); rec['v'] = tri.reshape(n, 9)
    with open(dest, 'wb') as f: f.write(bytes(80) + struct.pack('<I', n) + rec.tobytes())
    return dest
from concurrent.futures import ThreadPoolExecutor
AQ = r'C:/Users/hpint/Desktop/Proyectos/Personal/Impresora3D'
LAM = os.path.dirname(os.path.abspath(__file__))
EXE = r'C:/Program Files/AnycubicSlicerNext/AnycubicSlicerNext.exe'
CACHE = os.path.join(AQ, 'biblioteca', 'laminado_cache.json')
cache = json.load(open(CACHE, encoding='utf-8')) if os.path.exists(CACHE) else {}
lock = threading.Lock()
m = json.load(open(os.path.join(AQ, 'biblioteca', 'catalogo.json'), encoding='utf-8'))['modelos']
trabajos = []
for x in m:
    for a in x['archivos']:
        if a.get('imprimir') and not a.get('muestra') and a.get('cabe') is not False:
            ruta = os.path.join(AQ, a['ruta'])
            if not os.path.exists(ruta): continue
            st = os.stat(ruta)
            sop = (a.get('sop') or 0) > 2
            k = '%s|%d|%d|%g|%d' % (a['ruta'], st.st_size, int(st.st_mtime), a.get('esc', 1), sop)
            # --reintentar (12/12/2026): vuelve a probar las que fallaron (830 eran .3mf de otras impresoras)
            if k not in cache or ('--reintentar' in sys.argv and not cache[k].get('ok')): trabajos.append((k, ruta, a.get('esc', 1), sop))
print('por laminar:', len(trabajos), 'ya hechos:', len(cache), flush=True)
def hms(t):
    s = 0
    for n, u in re.findall(r'(\d+)([dhms])', t): s += int(n) * {'d': 86400, 'h': 3600, 'm': 60, 's': 1}[u]
    return s
def uno(t):
    k, ruta, esc, sop = t
    out = tempfile.mkdtemp(dir=os.path.join(LAM, 'tmp'))
    r = {'ok': False}
    try:
        def lam(ruta, proyecto):
            if proyecto:   # proyecto preparado: con sus propios ajustes (colores, soportes…)
                args = [EXE, '--slice', '0', '--outputdir', out, ruta]
            else:
                args = [EXE, '--slice', '0', '--orient', '0', '--arrange', '1',
                        '--load-settings', os.path.join(LAM, 'maq.json') + ';' + os.path.join(LAM, 'proc_sop.json' if sop else 'proc.json'),
                        '--load-filaments', os.path.join(LAM, 'PLA.json'), '--outputdir', out, ruta]
            subprocess.run(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=600)
            min_ = g = 0
            for f in os.listdir(out):
                if f.endswith('.gcode'):
                    txt = open(os.path.join(out, f), encoding='utf-8', errors='ignore').read()
                    a = re.search(r'estimated printing time \(normal mode\) = ([^=\n]+)\n', txt)
                    b = re.search(r'total filament used \[g\] = ([\d.]+)', txt)
                    if a: min_ += hms(a.group(1)) / 60
                    if b: g += float(b.group(1))
            return min_, g
        es3mf = ruta.lower().endswith('.3mf')
        if es3mf: min_, g = lam(ruta, True)
        else:
            if esc != 1 or ruta.lower().endswith('.obj'): ruta = stl_temporal(ruta, esc, out)
            min_, g = lam(ruta, False)
        if es3mf and not min_:   # el .3mf es de otra impresora (Prusa, Bambu…) y no lamina: sus piezas con los ajustes de la Kobra
            for f in os.listdir(out): os.remove(os.path.join(out, f))
            min_, g = lam(stl_temporal(ruta, esc, out), False)
            if min_: r = {'ok': True, 'min': round(min_, 1), 'g': round(g, 1), 'piezas': True}
        elif min_: r = {'ok': True, 'min': round(min_, 1), 'g': round(g, 1)}
    except subprocess.TimeoutExpired:
        r = {'ok': False, 'err': 'tiempo'}
    except Exception as e:
        r = {'ok': False, 'err': str(e)[:100]}
    finally:
        shutil.rmtree(out, ignore_errors=True)
    with lock:
        cache[k] = r
    return r
os.makedirs(os.path.join(LAM, 'tmp'), exist_ok=True)
hechos = 0; t0 = time.time()
def guardar():
    with lock:
        json.dump(cache, open(CACHE + '.tmp', 'w', encoding='utf-8'))
    os.replace(CACHE + '.tmp', CACHE)
with ThreadPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 6) as ex:
    for r in ex.map(uno, trabajos):
        hechos += 1
        if hechos % 25 == 0:
            guardar()
            print('%d/%d  %.0f s/pieza' % (hechos, len(trabajos), (time.time() - t0) / hechos), flush=True)
guardar(); print('FIN', flush=True)
