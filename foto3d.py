# «Foto a 3D» (08/12/2026): convierte una foto en un STL para imprimir, sin internet y sin programas nuevos (solo Pillow y numpy).
#   litofania → placa fina: a contraluz (lámpara, ventana) se ve la foto. Lo oscuro es más grueso.
#   relieve   → la foto en relieve sobre una placa (cuadro, posavasos, regalo).
#   silueta   → la forma del dibujo recortada y con grosor (logos, dibujos, siluetas sobre fondo blanco). Con anilla = llavero.
# Uso desde la ventana de la biblioteca (pestaña «📷 Foto a 3D») o: python foto3d.py foto.jpg litofania 100
import io, os, struct, sys
import numpy as np
from PIL import Image, ImageFilter, ImageOps

PASO = {'litofania': 0.25, 'relieve': 0.3, 'silueta': 0.25}   # mm por píxel de la malla


def _gris(img, ancho_mm, paso, suave):
    img = ImageOps.exif_transpose(img).convert('L')
    w = max(20, int(round(ancho_mm / paso)))
    h = max(20, int(round(img.height * w / img.width)))
    if h * paso > 330:   # que quepa en la cama de la Kobra S1 Max (350 mm)
        h = int(330 / paso); w = int(round(img.width * h / img.height))
    img = img.resize((w, h), Image.LANCZOS)
    if suave: img = img.filter(ImageFilter.GaussianBlur(suave))
    return np.asarray(img, dtype=np.float32) / 255.0


def _stl(tris):
    tris = np.asarray(tris, dtype=np.float32).reshape(-1, 3, 3)
    n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    reg = np.zeros(len(tris), dtype=[('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')])
    reg['n'] = n; reg['v'] = tris
    return b'Foto a 3D - Biblioteca 3D'.ljust(80, b' ') + struct.pack('<I', len(tris)) + reg.tobytes()


def malla_lisa(z, paso):
    """Superficie continua (litofanía, relieve): arriba la altura de cada píxel, abajo plano, paredes alrededor. Cerrada."""
    h, w = z.shape
    ys, xs = np.mgrid[0:h, 0:w]
    X = xs * paso; Y = (h - 1 - ys) * paso
    P = np.stack([X, Y, z], -1)
    a, b, c, d = P[:-1, :-1], P[:-1, 1:], P[1:, :-1], P[1:, 1:]
    # Y crece hacia arriba en la foto: el orden (a, c, b) deja la normal hacia fuera (+Z)
    arriba = np.concatenate([np.stack([a, c, b], -2).reshape(-1, 3, 3), np.stack([b, c, d], -2).reshape(-1, 3, 3)])
    # Borde en el sentido de las agujas visto desde arriba; paredes y fondo con la cara hacia fuera
    borde = np.concatenate([P[0, :], P[1:, -1], P[-1, -2::-1], P[-2:0:-1, 0]])
    sig = np.roll(borde, -1, 0)
    abajo_p, abajo_q = borde.copy(), sig.copy(); abajo_p[:, 2] = 0; abajo_q[:, 2] = 0
    paredes = np.concatenate([np.stack([borde, sig, abajo_p], 1), np.stack([sig, abajo_q, abajo_p], 1)])
    centro = np.array([X.max() / 2, Y.max() / 2, 0], dtype=np.float32)
    fondo = np.stack([np.broadcast_to(centro, abajo_p.shape), abajo_p, abajo_q], 1)
    return np.concatenate([arriba, paredes, fondo])


def malla_columnas(alto, paso):
    """Cada píxel con alto > 0 es una columnita; solo se dibujan las paredes de fuera (silueta, llavero). Cerrada."""
    h, w = alto.shape
    A = np.pad(alto, 1)
    tris = []
    ys, xs = np.nonzero(alto > 0)
    x0 = xs * paso; x1 = x0 + paso; y1 = (h - ys) * paso; y0 = y1 - paso; z = alto[ys, xs]; o = np.zeros_like(z)
    def quad(p, q, r, s):  # p q r s en orden antihorario visto desde fuera
        tris.append(np.stack([p, q, r], 1)); tris.append(np.stack([p, r, s], 1))
    V = lambda x, y, zz: np.stack([x, y, zz], -1)
    quad(V(x0, y0, z), V(x1, y0, z), V(x1, y1, z), V(x0, y1, z))   # arriba
    quad(V(x0, y0, o), V(x0, y1, o), V(x1, y1, o), V(x1, y0, o))   # abajo
    for dy, dx, cara in ((-1, 0, 'n'), (1, 0, 's'), (0, -1, 'o'), (0, 1, 'e')):
        vec = A[ys + 1 + dy, xs + 1 + dx]
        m = vec < z
        if not m.any(): continue
        a0, a1, b0, b1, zz, base = x0[m], x1[m], y0[m], y1[m], z[m], vec[m]
        if cara == 'n': quad(V(a1, b1, base), V(a0, b1, base), V(a0, b1, zz), V(a1, b1, zz))
        if cara == 's': quad(V(a0, b0, base), V(a1, b0, base), V(a1, b0, zz), V(a0, b0, zz))
        if cara == 'o': quad(V(a0, b1, base), V(a0, b0, base), V(a0, b0, zz), V(a0, b1, zz))
        if cara == 'e': quad(V(a1, b0, base), V(a1, b1, base), V(a1, b1, zz), V(a1, b0, zz))
    return np.concatenate(tris)


def _otsu(g):
    hist, _ = np.histogram(g, 256, (0, 1)); p = hist / hist.sum(); w = np.cumsum(p); mu = np.cumsum(p * np.arange(256))
    s = (mu[-1] * w - mu) ** 2 / np.maximum(w * (1 - w), 1e-9)
    return np.argmax(s) / 255.0


def convertir(datos, modo='litofania', ancho=100, grosor=None, invertir=False, anilla=False, marco=True):
    """datos = bytes de la foto. Devuelve (stl_bytes, vista_png_bytes, texto con medidas)."""
    img = Image.open(io.BytesIO(datos))
    paso = PASO[modo]
    if modo == 'litofania':
        g = _gris(img, ancho, paso, 0.6)
        g = 1 - g if not invertir else g          # oscuro = grueso (deja pasar menos luz)
        fino, grueso = 0.8, float(grosor or 3.0)
        z = fino + g * (grueso - fino)
        if marco:
            b = max(2, int(3 / paso)); z[:b, :] = z[-b:, :] = grueso; z[:, :b] = z[:, -b:] = grueso
        tris = malla_lisa(z, paso)
        txt = 'Litofanía: 0,8 a %.1f mm de grueso. Imprímela de pie, en PLA blanco, relleno 100 %%, capas de 0,12 mm.' % grueso
    elif modo == 'relieve':
        g = _gris(img, ancho, paso, 0.8)
        if invertir: g = 1 - g
        base, prof = 2.0, float(grosor or 3.0)
        z = base + g * prof                          # claro = alto
        tris = malla_lisa(z, paso)
        txt = 'Relieve: base de 2 mm y %.1f mm de relieve (lo claro sale más alto). Tumbado, sin soportes.' % prof
    else:
        g = _gris(img, ancho, paso, 0.5)
        m = g < _otsu(g)                             # lo oscuro es la figura
        if invertir: m = ~m
        alto = np.where(m, float(grosor or 4.0), 0).astype(np.float32)
        if anilla:  # anilla de llavero encima de la figura, por el centro
            ys, xs = np.nonzero(m)
            if len(ys):
                r_ext, r_int = 4.5 / paso, 2.2 / paso
                cx = int(xs.mean()); cy = int(ys.min() + r_int * 0.3)
                pad = int(r_ext) + 2
                alto = np.pad(alto, ((pad, 0), (0, 0))); cy += pad - int(r_ext * 0.8)
                yy, xx = np.mgrid[0:alto.shape[0], 0:alto.shape[1]]
                d = np.hypot(yy - cy, xx - cx)
                alto[d <= r_ext] = np.maximum(alto[d <= r_ext], float(grosor or 4.0))
                alto[d <= r_int] = 0
        tris = malla_columnas(alto, paso)
        z = alto
        txt = 'Silueta de %.1f mm de grueso%s. Va mejor con dibujos o logos oscuros sobre fondo blanco.' % (float(grosor or 4.0), ', con anilla de llavero' if anilla else '')
    alto_mm, ancho_mm = z.shape[0] * paso, z.shape[1] * paso
    txt = 'Mide %.0f × %.0f mm. ' % (ancho_mm, alto_mm) + txt
    return _stl(tris), vista(z), txt


def vista(z):
    """Dibujo con luz de lado, para ver cómo quedará antes de imprimir."""
    gy, gx = np.gradient(z.astype(np.float32))
    luz = np.clip(0.6 + (-gx * 0.7 + gy * 0.7) * 1.2, 0, 1)
    vacio = z <= 0
    img = (luz * 200 + 40).astype(np.uint8); img[vacio] = 30
    im = Image.fromarray(img)
    if im.width > 700: im = im.resize((700, int(im.height * 700 / im.width)))
    b = io.BytesIO(); im.save(b, 'PNG'); return b.getvalue()


if __name__ == '__main__':
    foto, modo, ancho = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else 'litofania', float(sys.argv[3]) if len(sys.argv) > 3 else 100
    stl, png, txt = convertir(open(foto, 'rb').read(), modo, ancho, anilla='anilla' in sys.argv)
    base = os.path.splitext(foto)[0] + '_' + modo
    open(base + '.stl', 'wb').write(stl); open(base + '.png', 'wb').write(png); print(txt)


# ── 🤖 Figura con IA (08/12): la hace ia\figura.py (TripoSR) con su propio Python, en la gráfica del PC ──
IA = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ia')


def ia_instalada():
    return os.path.exists(os.path.join(IA, 'venv', 'Scripts', 'python.exe')) and os.path.exists(os.path.join(IA, 'figura.py'))


def vista_malla(stl_bytes, lado=420):
    """Dibujo sombreado de la figura vista de frente y un poco desde arriba (sin programas extra)."""
    from PIL import ImageDraw
    n = struct.unpack('<I', stl_bytes[80:84])[0]
    d = np.frombuffer(stl_bytes[84:84 + n * 50], dtype=np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')]))
    v = d['v'].astype(np.float64)
    a, b = np.radians(-25), np.radians(20)        # gira un poco para que se vea el volumen
    rz = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
    rx = np.array([[1, 0, 0], [0, np.cos(b), -np.sin(b)], [0, np.sin(b), np.cos(b)]])
    v = v @ rz.T @ rx.T
    nor = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]); nor /= np.linalg.norm(nor, axis=1, keepdims=True) + 1e-12
    luz = np.clip(-nor[:, 1] * 0.75 + nor[:, 2] * 0.45 + 0.25, 0.12, 1)
    x, z, prof = v[..., 0], v[..., 2], v[..., 1].mean(1)
    esc = (lado - 30) / max(np.ptp(x), np.ptp(z))
    px = (x - x.min()) * esc + (lado - np.ptp(x) * esc) / 2
    pz = lado - ((z - z.min()) * esc + (lado - np.ptp(z) * esc) / 2)
    img = Image.new('RGB', (lado, lado), (16, 24, 35)); dib = ImageDraw.Draw(img)
    for i in np.argsort(-prof):                  # de atrás hacia delante
        c = int(70 + 170 * luz[i])
        dib.polygon([(px[i, 0], pz[i, 0]), (px[i, 1], pz[i, 1]), (px[i, 2], pz[i, 2])], fill=(c, int(c * 0.93), int(c * 0.85)))
    s = io.BytesIO(); img.save(s, 'PNG'); return s.getvalue()


def figura_ia(datos, alto=80, detalle=192):
    """Devuelve (stl, png, texto). Tarda 1-3 minutos; la primera vez carga el modelo (1,7 GB)."""
    import subprocess, tempfile, shutil
    if not ia_instalada(): raise RuntimeError('La IA no está instalada (falta la carpeta Impresora3D/ia)')
    t = tempfile.mkdtemp()
    try:
        foto, stl = os.path.join(t, 'foto.png'), os.path.join(t, 'figura.stl')
        Image.open(io.BytesIO(datos)).convert('RGB').save(foto)
        r = subprocess.run([os.path.join(IA, 'venv', 'Scripts', 'python.exe'), os.path.join(IA, 'figura.py'), foto, stl, str(alto), str(detalle)],
                           capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=900,
                           env=dict(os.environ, PYTHONIOENCODING='utf-8'), creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
        linea = next((l for l in r.stdout.splitlines() if l.startswith('OK ')), None)
        if not linea or not os.path.exists(stl):
            err = (r.stderr or r.stdout).strip().splitlines()
            raise RuntimeError('la IA falló: ' + (err[-1] if err else 'sin mensaje'))
        stl_b = open(stl, 'rb').read()
        medida = linea[3:].split(' · ')[0]
        return stl_b, vista_malla(stl_b), 'Figura de %s. La parte de atrás se la imagina la IA: revísala en el laminador (puede necesitar soportes).' % medida
    finally:
        shutil.rmtree(t, ignore_errors=True)
