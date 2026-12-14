# Impresora en directo (modo LAN de la Kobra S1 Max) → app del móvil (14/12/2026)
# Con el «Modo LAN» encendido en la impresora (Ajustes → Red → Modo LAN), la impresora acepta
# conexiones de la red de casa. Este programa:
#   1. la encuentra (puerto 18910, /info), pide las claves de su MQTT y las descifra (AES-128-CBC);
#   2. se conecta a su MQTT (puerto 9883, TLS) y le pregunta cada 15 s cómo va;
#   3. escribe en la nube familiar el campo «envivo» (estado, %, tiempo que queda, capa, temperaturas,
#      bobinas del ACE) para que el móvil lo enseñe en la portada;
#   4. al acabar un trabajo marca solo la impresión de la app: terminada = ✅, cancelada = ❌.
# Solo LEE: no manda órdenes a la impresora. Protocolo: docs/PROTOCOL.md de github.com/Nino6689/anycubic-lan
#   pythonw impresora_lan.py        → siempre (busca la impresora; si el modo LAN está apagado, espera)
#   python impresora_lan.py prueba  → se conecta, enseña lo que ve 40 s y no escribe nada en la nube
import base64, hashlib, ipaddress, json, os, random, socket, ssl, string, struct, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import envios   # nube(), _val(), _py(), apuntar en el registro

REGISTRO = os.path.join(AQUI, 'biblioteca', 'impresora_lan.log')
IP_GUARDADA = os.path.join(AQUI, 'biblioteca', 'impresora_ip.txt')   # fuera de git
PRUEBA = 'prueba' in sys.argv[1:]

def log(t):
    if PRUEBA: print(t)
    try:
        if os.path.getsize(REGISTRO) > 400_000:   # se queda con la mitad más nueva
            datos = open(REGISTRO, encoding='utf-8', errors='ignore').read(); open(REGISTRO, 'w', encoding='utf-8').write(datos[-200_000:])
    except OSError: pass
    try:
        with open(REGISTRO, 'a', encoding='utf-8') as f: f.write(time.strftime('%d/%m %H:%M:%S ') + t + '\n')
    except OSError: pass

# ── 1. Encontrar la impresora ──
def info(ip, espera=2.5):
    with urllib.request.urlopen('http://%s:18910/info' % ip, timeout=espera) as r: return json.loads(r.read().decode('utf-8', 'ignore'))

def mis_redes():
    """Las redes /24 de este PC (192.168.x.0/24…)."""
    redes = set()
    try:
        for fam, _, _, _, dir_ in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            ip = dir_[0]
            if ipaddress.ip_address(ip).is_private and not ip.startswith('127.'): redes.add(ipaddress.ip_network(ip + '/24', strict=False))
    except OSError: pass
    try:   # la IP que sale a internet (por si la anterior no la da)
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.connect(('8.8.8.8', 80)); ip = s.getsockname()[0]; s.close()
        redes.add(ipaddress.ip_network(ip + '/24', strict=False))
    except OSError: pass
    return redes

def puerto_abierto(ip, puerto=18910):
    try:
        with socket.create_connection((str(ip), puerto), timeout=0.6): return str(ip)
    except OSError: return None

def buscar():
    """IP de la impresora (primero la última conocida) y su /info, o (None, motivo)."""
    candidatas = []
    try: candidatas.append(open(IP_GUARDADA).read().strip())
    except OSError: pass
    for ip in candidatas:
        try: return ip, info(ip)
        except Exception: pass
    for red in mis_redes():
        with ThreadPoolExecutor(64) as ex:
            for ip in ex.map(puerto_abierto, red.hosts()):
                if not ip: continue
                try:
                    d = info(ip)
                    if d.get('token') and d.get('modelId'):
                        open(IP_GUARDADA, 'w').write(ip); return ip, d
                except Exception: pass
    return None, 'no encontrada (¿apagada?)'

# ── 2. Claves del MQTT ──
def claves(d):
    if d.get('ctrlType') != 'lan': raise RuntimeError('el Modo LAN está apagado en la impresora')
    tok = d['token']; firma_k, aes_k = tok[:16], tok[16:32]
    ts = str(int(time.time() * 1000)); nonce = ''.join(random.choices(string.ascii_letters + string.digits, k=6))
    keyed = hashlib.md5(firma_k.encode()).hexdigest()
    sign = hashlib.md5((keyed + ts + nonce).encode()).hexdigest()
    did = ''.join(random.choices(string.ascii_uppercase + string.digits, k=32))
    url = '%s?ts=%s&nonce=%s&sign=%s&did=%s' % (d['ctrlInfoUrl'], ts, nonce, sign, did)
    with urllib.request.urlopen(urllib.request.Request(url, data=b'', method='POST'), timeout=10) as r: res = json.loads(r.read())
    if res.get('code') != 200: raise RuntimeError('la impresora no dio las claves: %s' % (res.get('message') or res.get('code')))
    iv = res['data']['token'].encode()[:16].ljust(16, b'\0')
    dec = Cipher(algorithms.AES(aes_k.encode()), modes.CBC(iv)).decryptor()
    plano = dec.update(base64.b64decode(res['data']['info'])) + dec.finalize()
    plano = plano[:-plano[-1]]   # PKCS#7
    c = json.loads(plano.decode('utf-8'))
    hostport = c['broker'].split('://', 1)[-1]
    host, _, puerto = hostport.partition(':')
    return {'host': host, 'puerto': int(puerto or 9883), 'usuario': c['username'], 'clave': c['password'], 'dev': c['deviceId'], 'modelo': str(d['modelId'])}

# ── 3. MQTT 3.1.1 mínimo (solo lo que hace falta: conectar, suscribirse, publicar QoS 0, ping) ──
def _largo(n):
    b = bytearray()
    while True:
        x = n % 128; n //= 128
        b.append(x | (0x80 if n else 0))
        if not n: return bytes(b)
def _cad(t): t = t.encode(); return struct.pack('!H', len(t)) + t

class MQTT:
    def __init__(self, k):
        ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE   # certificado propio de la impresora
        self.s = ctx.wrap_socket(socket.create_connection((k['host'], k['puerto']), timeout=15), server_hostname=k['host'])
        cid = 'casa-' + ''.join(random.choices('0123456789abcdef', k=12))
        var = _cad('MQTT') + bytes([4, 0xC2]) + struct.pack('!H', 60)
        self._enviar(0x10, var + _cad(cid) + _cad(k['usuario']) + _cad(k['clave']))
        tipo, datos = self.leer()
        if tipo != 0x20 or len(datos) < 2 or datos[1] != 0: raise RuntimeError('MQTT no aceptó la conexión (%r)' % datos)
        self.s.settimeout(1.0); self.buf = b''
    def _enviar(self, cab, cuerpo): self.s.sendall(bytes([cab]) + _largo(len(cuerpo)) + cuerpo)
    def suscribir(self, tema): self._enviar(0x82, struct.pack('!H', 1) + _cad(tema) + b'\0')
    def publicar(self, tema, obj): self._enviar(0x30, _cad(tema) + json.dumps(obj).encode())
    def ping(self): self._enviar(0xC0, b'')
    def _exacto(self, n):
        while len(self.buf) < n:
            trozo = self.s.recv(65536)
            if not trozo: raise ConnectionError('la impresora cerró la conexión')
            self.buf += trozo
        out, self.buf = self.buf[:n], self.buf[n:]; return out
    def leer(self):
        """(tipo, datos) del siguiente paquete; lanza socket.timeout si no llega nada en 1 s."""
        if not hasattr(self, 'buf'): self.buf = b''
        cab = self._exacto(1)[0]; mult, largo = 1, 0
        while True:
            b = self._exacto(1)[0]; largo += (b & 127) * mult; mult *= 128
            if not b & 128: break
        return cab & 0xF0, self._exacto(largo)
    def cerrar(self):
        try: self._enviar(0xE0, b''); self.s.close()
        except OSError: pass

# ── 4. Estado → nube ──
ESTADOS = {1: 'imprimiendo', 2: 'terminada', 3: 'cancelada', 4: 'descargando', 5: 'comprobando', 6: 'calentando', 7: 'preparando', 9: 'nivelando'}
def hexcolor(rgb):
    try: return '#%02x%02x%02x' % tuple(int(x) for x in rgb[:3])
    except Exception: return ''

class Estado:
    def __init__(self): self.v = {}; self.ultimo_envio = 0; self.ultimo_trabajo = None; self.ult_status = None
    def tratar(self, tema, d):
        if not isinstance(d, dict) or not d.get('type'): return
        t, data = d['type'], d.get('data') or {}
        if t == 'info' and isinstance(data, dict):
            self.v['libre'] = data.get('state') == 'free'
            tp = data.get('temp') or {}
            if tp: self.v.update(boquilla=tp.get('curr_nozzle_temp'), cama=tp.get('curr_hotbed_temp'))
            self.v['firmware'] = data.get('version') or self.v.get('firmware', '')
            p = data.get('project')
            if p: self.trabajo(p)
            elif 'project' in data:
                self.fin_si_hace_falta(None); self.v['trabajo'] = None
        elif t == 'print' and isinstance(data, dict) and data:
            self.trabajo(data)
        elif t == 'tempature' and isinstance(data, dict):
            self.v.update(boquilla=data.get('curr_nozzle_temp', self.v.get('boquilla')), cama=data.get('curr_hotbed_temp', self.v.get('cama')))
        elif t == 'multiColorBox' and isinstance(data, dict):
            ace = {}
            for caja in data.get('multi_color_box') or []:
                for s in caja.get('slots') or []:
                    ace[str(int(caja.get('id', 0)) * 4 + int(s.get('index', 0)) + 1)] = {'tipo': s.get('type') or '', 'color': hexcolor(s.get('color') or []), 'puesta': s.get('status') == 5}
            if ace: self.v['ace'] = ace
    def trabajo(self, p):
        st = p.get('print_status')
        st = st if isinstance(st, int) and st else self.ult_status
        nombre = os.path.splitext(os.path.basename(str(p.get('filename') or '')))[0]
        self.v['trabajo'] = {'nombre': nombre, 'estado': ESTADOS.get(st, str(p.get('state') or '')), 'pausa': bool(p.get('pause')),
                             'progreso': p.get('progress') or 0, 'quedaMin': p.get('remain_time') or 0, 'llevaMin': p.get('print_time') or 0,
                             'capa': p.get('curr_layer') or 0, 'capas': p.get('total_layers') or 0, 'mm': p.get('supplies_usage') or 0}
        self.fin_si_hace_falta(st)
        self.ult_status = st; self.ultimo_trabajo = self.v['trabajo']
    def fin_si_hace_falta(self, st):
        if self.ult_status in (1, 4, 5, 6, 7, 9) and st in (2, 3) and not PRUEBA:
            marcar_resultado('bien' if st == 2 else 'mal', self.v.get('trabajo') or self.ultimo_trabajo or {})
    def subir(self, forzar=False):
        ahora = time.time(); ocupada = bool(self.v.get('trabajo'))
        if not forzar and ahora - self.ultimo_envio < (60 if ocupada else 600): return
        self.v['visto'] = time.strftime('%Y-%m-%dT%H:%M:%S'); self.v['modo'] = 'lan'
        if PRUEBA: log('ESTADO ' + json.dumps(self.v, ensure_ascii=False)); self.ultimo_envio = ahora; return
        limpio = {k: v for k, v in self.v.items() if v is not None}
        envios.nube('PATCH', {'fields': {'envivo': envios._val(limpio)}}, 'envivo')
        self.ultimo_envio = ahora

def marcar_resultado(ok, trab):
    """La impresión más reciente sin resultado pasa a ✅ (terminada) o ❌ (cancelada)."""
    try:
        imp = envios._py(envios.nube()['fields'].get('impresiones', {'mapValue': {}}))
        pend = sorted((p for p in imp.values() if not p.get('ok')), key=lambda p: p.get('inicio') or p.get('fecha') or '', reverse=True)
        if not pend: return
        p = dict(pend[0], ok=ok)
        p['notas'] = (p.get('notas') or '').replace(' Toca ✅ o ❌ cuando termine.', '') + (' Terminó bien (lo dijo la impresora).' if ok == 'bien' else ' Se canceló en la impresora: si se gastó menos, corrige los gramos.')
        envios.nube('PATCH', {'fields': {'impresiones': envios._val({p['id']: p})}}, 'impresiones.' + p['id'])
        log('Resultado %s: %s' % (ok, p.get('nombre')))
    except Exception as ex: log('No pude marcar el resultado: %r' % ex)

CONSULTAS = [('info', 'query'), ('tempature', 'query'), ('print', 'query'), ('multiColorBox', 'getInfo')]

def sesion():
    ip, d = buscar()
    if not ip: return 'sin impresora: ' + d
    k = claves(d)
    log('Conectado a la impresora %s (%s, modelo %s)' % (ip, d.get('modelName', ''), k['modelo']))
    m = MQTT(k)
    m.suscribir('anycubic/anycubicCloud/v1/printer/public/%s/%s/#' % (k['modelo'], k['dev']))
    web = 'anycubic/anycubicCloud/v1/web/printer/%s/%s/' % (k['modelo'], k['dev'])
    est = Estado(); ult_q = ult_p = 0; fin = time.time() + 40 if PRUEBA else None
    try:
        while not fin or time.time() < fin:
            ahora = time.time()
            if ahora - ult_q > 15:
                for t, a in CONSULTAS: m.publicar(web + t, {'type': t, 'action': a, 'data': {}})
                ult_q = ahora
            if ahora - ult_p > 30: m.ping(); ult_p = ahora
            try:
                tipo, datos = m.leer()
                if tipo == 0x30:
                    n = struct.unpack('!H', datos[:2])[0]; tema = datos[2:2 + n].decode('utf-8', 'ignore')
                    try: est.tratar(tema, json.loads(datos[2 + n:].decode('utf-8', 'ignore')))
                    except ValueError: pass
            except socket.timeout: pass
            est.subir()
        est.subir(forzar=True)
    finally: m.cerrar()
    return 'fin de la prueba'

if __name__ == '__main__':
    if PRUEBA:
        try: print(sesion())
        except Exception as ex: print('ERROR:', ex)
        sys.exit(0)
    import ctypes
    k32 = ctypes.WinDLL('kernel32', use_last_error=True)
    _m = k32.CreateMutexW(None, False, 'Impresora3D_lan')
    if ctypes.get_last_error() == 183: sys.exit(0)
    log('Vigilante LAN en marcha')
    espera, ultimo_motivo = 60, ''
    while True:
        try: motivo = sesion()
        except Exception as ex: motivo = repr(ex)
        if motivo != ultimo_motivo: log(motivo); ultimo_motivo = motivo
        time.sleep(300 if 'sin impresora' in motivo or 'apagado' in motivo else espera)   # sin impresora: mira cada 5 min
