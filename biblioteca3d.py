# «Biblioteca 3D»: programa del PC con tus modelos gratis.
# Abre una ventana (Edge en modo app) con las fotos; el botón «Abrir en Slicer Next» lanza el programa con el archivo.
# Se arranca con «Biblioteca 3D.vbs» (o: pythonw biblioteca3d.py). Se cierra solo unos minutos después de cerrar la ventana.
import http.server, json, os, socket, subprocess, sys, threading, time, urllib.parse

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import catalogo

PUERTO = 8767
SLICER = r'C:\Program Files\AnycubicSlicerNext\AnycubicSlicerNext.exe'
NAVEGADORES = [r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
               r'C:\Program Files\Microsoft\Edge\Application\msedge.exe',
               r'C:\Program Files\Google\Chrome\Application\chrome.exe']
ultimo_latido = time.time()

def leer_catalogo():
    ruta = os.path.join(AQUI, 'biblioteca', 'catalogo.json')
    if not os.path.exists(ruta): catalogo.hacer()
    return {m['id']: m for m in json.load(open(ruta, encoding='utf-8'))['modelos']}

def ruta_segura(rel):
    p = os.path.normpath(os.path.join(AQUI, rel))
    if not p.startswith(os.path.join(AQUI, 'biblioteca')): raise ValueError('ruta fuera de la biblioteca')
    return p

class Manejador(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=AQUI, **k)
    def log_message(self, *a): pass
    def responder(self, datos, codigo=200):
        cuerpo = json.dumps(datos, ensure_ascii=False).encode('utf-8')
        self.send_response(codigo); self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(cuerpo))); self.end_headers(); self.wfile.write(cuerpo)
    def do_GET(self):
        global ultimo_latido
        u = urllib.parse.urlparse(self.path); q = dict(urllib.parse.parse_qsl(u.query))
        if u.path == '/':
            self.send_response(302); self.send_header('Location', '/biblioteca.html'); self.end_headers(); return
        if not u.path.startswith('/api/'): return super().do_GET()
        ultimo_latido = time.time()
        try:
            if u.path == '/api/latido': return self.responder({'ok': True})
            if u.path == '/api/actualizar':
                n = len(catalogo.hacer()); return self.responder({'ok': True, 'modelos': n})
            m = leer_catalogo().get(q.get('id', ''))
            if not m: return self.responder({'ok': False, 'error': 'No encuentro ese modelo'}, 404)
            if u.path == '/api/abrir':
                arch = m['archivos'] if q.get('n', '') == '' else [m['archivos'][int(q['n'])]]
                if not os.path.exists(SLICER): return self.responder({'ok': False, 'error': 'No está instalado Anycubic Slicer Next'})
                subprocess.Popen([SLICER] + [ruta_segura(a['ruta']) for a in arch], cwd=os.path.dirname(SLICER))
                return self.responder({'ok': True})
            if u.path == '/api/carpeta':
                subprocess.Popen(['explorer', ruta_segura(m['carpeta'])])
                return self.responder({'ok': True})
            self.responder({'ok': False, 'error': 'No sé hacer eso'}, 404)
        except Exception as e:
            self.responder({'ok': False, 'error': str(e)}, 500)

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
