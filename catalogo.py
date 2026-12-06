# Hace el catálogo de la biblioteca de modelos: biblioteca/catalogo.json + biblioteca/miniaturas/*.jpg
# Lee las carpetas de biblioteca/: anycubic (los 10 de Anycubic), nasa (uno por carpeta) y mios (los tuyos).
# Para añadir un modelo tuyo: crea biblioteca/mios/<Nombre>/ y mete dentro los .stl/.3mf y una foto (.jpg/.png).
# Uso: python catalogo.py   (el programa «Biblioteca 3D» lo llama solo al pulsar «Actualizar»)
import io, json, os, re, struct, zipfile

AQUI = os.path.dirname(os.path.abspath(__file__))
BIB = os.path.join(AQUI, 'biblioteca')
MINI = os.path.join(BIB, 'miniaturas')
MAQUINA = (350, 350, 350)  # mm, Kobra S1 Max
MODELOS = ('.stl', '.3mf', '.obj', '.step', '.stp')
FOTOS = ('.jpg', '.jpeg', '.png', '.webp')

# ── Los 10 de Anycubic (carpeta oficial de la página de la Kobra S1 Max) ──
DRIVE_ANYCUBIC = 'https://drive.google.com/drive/folders/1J4Xg0ug23vPgeV_XvA4-trK_Hhgg09F8'
ANYCUBIC = {
    '01': ('Panda', 'Figuras y juguetes', 'Panda de colores.'),
    '02': ('Faro y barquito Benchy', 'Decoración', 'Faro con el barquito Benchy, el clásico para probar impresoras.'),
    '03': ('Cabaña acogedora', 'Decoración', 'Casita de madera con detalles de colores.'),
    '04': ('Molinillo de viento de dos capas', 'Figuras y juguetes', 'Tres piezas: abajo, arriba y el soporte con el pasador.'),
    '05': ('Marco de foto «Marshall»', 'Decoración', 'Marco para fotos.'),
    '06': ('Portalápices con calendario', 'Casa y oficina', 'Portalápices con calendario.'),
    '07': ('Garaje estilo robot', 'Figuras y juguetes', 'Garaje de estilo «mecha».'),
    '08': ('Cajas apilables «Pueblo de Navidad»', 'Navidad', 'Casitas que se apilan y sirven de cajas.'),
    '09': ('Pájaro', 'Decoración', 'Pájaro de colores.'),
    '10': ('Adorno para colgar en la pared', 'Decoración', 'Cuadro para la pared.'),
}

# ── NASA: nombre en español y tema ──
CAMBIOS = [
    (r'^Mars - (\w+) Landing Site$', r'Marte: aterrizaje del \1'), (r'^Mars - (\w+) Rover Path$', r'Marte: camino del \1'),
    (r'^Eta Carinae Homunculus Nebula', 'Nebulosa Homúnculo de Eta Carinae'), (r'High Mass-Loss Rate', 'mucha pérdida de masa'),
    (r'Low Mass-Loss Rate', 'poca pérdida de masa'), (r'Snowman Craters', 'cráteres «muñeco de nieve»'),
    (r'(\w+) Crater', r'cráter \1'), (r'^(.*) Space Telescope$', r'Telescopio espacial \1'), (r'^(.*) Rocket$', r'Cohete \1'),
    (r'^Asteroid ', 'Asteroide '), (r'^Moon - ', 'Luna: '), (r'^Moon$', 'La Luna'), (r'^Mars - ', 'Marte: '),
    (r'^Vesta - ', 'Vesta: '), (r'^Hurricane ', 'Huracán '), (r'^Earth$', 'La Tierra'),
    (r'^Apollo (\d+) - Landing Site$', r'Apolo \1: lugar del alunizaje'),
    (r'^(\w+) Landing Site$', r'\1: lugar del aterrizaje'), (r'^(\w+) Rover Path$', r'\1: camino del rover'),
    (r'Nebula', 'nebulosa'),
    (r'\(Simplified\)', '(sencillo)'), (r'\(Detailed\)', '(detallado)'), (r'Stage (\d)', r'fase \1'),
    (r'^International Space Station Tools$', 'Herramientas de la Estación Espacial'),
    (r'^Wrench$', 'Llave inglesa (impresa en la Estación Espacial)'), (r'^NASA Insignia$', 'Logo de la NASA'),
    (r'^Pillars of Creation$', 'Pilares de la Creación'), (r'^Whirlpool Galaxy$', 'Galaxia del Remolino'),
    (r'^Crab nebulosa$', 'Nebulosa del Cangrejo'), (r'^Orion Capsule$', 'Cápsula Orión'),
    (r'^Viking Lander$', 'Módulo Viking (Marte)'), (r'^Mars 2020 5 inch wheel$', 'Rueda del rover Mars 2020'),
    (r'^Mars 2020 sample tube$', 'Tubo de muestras del rover Mars 2020'), (r'^Multi-Purpose Precision Maintenance Tool$', 'Herramienta multiusos de precisión'),
    (r'^Hubble 25th Anniversary Medallion$', 'Medalla de los 25 años del Hubble'), (r'^Hubble 25th Anniversary Model$', 'Hubble (25 aniversario)'),
    (r'^Viking 40th Anniversary Emblem$', 'Emblema de los 40 años de Viking'), (r'^Eclipse 2017$', 'Eclipse de 2017'),
]
def nombre_es(n):
    for a, b in CAMBIOS: n = re.sub(a, b, n)
    return n[:1].upper() + n[1:]

def tema_nasa(n):
    l = n.lower()
    if re.search(r'asteroid|vesta|bennu|itokawa|eros|toutatis|kleopatra', l): return 'Espacio: asteroides'
    if re.search(r'moon|apollo', l): return 'Espacio: la Luna'
    if re.search(r'mars|curiosity|spirit|opportunity|gale|victoria|linne|tharsis|viking lander', l): return 'Espacio: Marte'
    if re.search(r'nebula|supernova|sn \d|galaxy|crab|pillars|carinae|dg tau|scorpii|tycho|westerlund|ngc|ic \d', l): return 'Espacio: estrellas y nebulosas'
    if re.search(r'hurricane|earth|block island|eclipse', l): return 'Espacio: la Tierra'
    if re.search(r'tool|wrench|fablab', l): return 'Herramientas'
    if re.search(r'insignia|medallion|emblem', l): return 'Emblemas'
    return 'Espacio: naves y cohetes'

# ── Medidas de un STL (mm) ──
def medidas_stl(ruta):
    try:
        import numpy as np
        with open(ruta, 'rb') as f: datos = f.read()
        if len(datos) < 84: return None
        n = struct.unpack('<I', datos[80:84])[0]
        if 84 + n * 50 == len(datos):
            tri = np.frombuffer(datos, dtype=np.dtype([('n', '<3f4'), ('v', '<9f4'), ('a', '<u2')]), count=n, offset=84)
            v = tri['v'].reshape(-1, 3)
        else:
            v = np.array(re.findall(rb'vertex\s+(\S+)\s+(\S+)\s+(\S+)', datos), dtype=float)
        if not len(v): return None
        return [round(float(x), 1) for x in (v.max(0) - v.min(0))]
    except Exception:
        return None

def miniatura(origen, destino):
    """origen: ruta de imagen o bytes. Hace un JPG de 480 px de ancho como mucho."""
    from PIL import Image
    im = Image.open(io.BytesIO(origen) if isinstance(origen, bytes) else origen)
    if im.mode in ('RGBA', 'LA', 'P'):
        im = im.convert('RGBA'); fondo = Image.new('RGB', im.size, (255, 255, 255)); fondo.paste(im, mask=im.split()[-1]); im = fondo
    im = im.convert('RGB'); im.thumbnail((480, 480))
    im.save(destino, 'JPEG', quality=80, optimize=True)

def foto_de_3mf(ruta):
    try:
        z = zipfile.ZipFile(ruta)
        for n in z.namelist():
            if n.lower().endswith('.png') and ('thumbnail' in n.lower() or 'plate' in n.lower()): return z.read(n)
    except Exception: pass
    return None

def ficha(id_, nombre, original, tema, fuente, autor, licencia, enlace, carpeta, archivos, foto, nota='', colores=''):
    rel = lambda p: os.path.relpath(p, AQUI).replace('\\', '/')
    mini = os.path.join(MINI, id_ + '.jpg')
    try:
        if foto: miniatura(foto, mini)
        elif archivos and archivos[0].lower().endswith('.3mf') and foto_de_3mf(archivos[0]): miniatura(foto_de_3mf(archivos[0]), mini)
        else: mini = None
    except Exception as e:
        print('  sin miniatura:', id_, e); mini = None
    arch, mayor = [], None
    for a in archivos:
        m = medidas_stl(a) if a.lower().endswith('.stl') else None
        if m:
            mayor = m if not mayor else [max(x, y) for x, y in zip(mayor, m)]
        arch.append({'nombre': os.path.basename(a), 'ruta': rel(a), 'mb': round(os.path.getsize(a) / 1e6, 2), 'mm': m})
    # Cabe si cada pieza cabe en la máquina (se puede girar: se comparan las medidas ordenadas)
    piezas = [x['mm'] for x in arch if x['mm']]
    cabe = all(all(a <= b for a, b in zip(sorted(p), sorted(MAQUINA))) for p in piezas) if piezas else None
    return {'id': id_, 'nombre': nombre, 'original': original, 'tema': tema, 'fuente': fuente, 'autor': autor,
            'licencia': licencia, 'enlace': enlace, 'carpeta': rel(carpeta), 'foto': rel(mini) if mini else '',
            'archivos': arch, 'mm': mayor, 'cabe': cabe, 'nota': nota, 'colores': colores,
            'mb': round(sum(x['mb'] for x in arch), 1)}

def hacer():
    os.makedirs(MINI, exist_ok=True)
    salida = []
    # Anycubic
    d = os.path.join(BIB, 'anycubic')
    if os.path.isdir(d):
        todos = os.listdir(d)
        for num, (nom, tema, nota) in ANYCUBIC.items():
            arch = sorted(os.path.join(d, f) for f in todos if f.startswith('ac-%s-' % num) and f.lower().endswith(MODELOS))
            foto = next((os.path.join(d, f) for f in todos if f.startswith('ac-%s-' % num) and f.lower().endswith(FOTOS)), None)
            if not arch: continue
            orig = re.sub(r'^ac-\d+-', '', os.path.splitext(os.path.basename(foto or arch[0]))[0]).split('+')[0]
            autor = sorted(set(re.findall(r'@([^_]+)_\d+', ' '.join(arch))))
            salida.append(ficha('anycubic-' + num, nom, orig, tema, 'Anycubic (regalo con la S1 Max)', ', '.join(autor),
                                'Gratis para uso personal', DRIVE_ANYCUBIC, d, arch, foto, nota,
                                'Varios colores: preparado para la S1 con el ACE'))
    # NASA
    d = os.path.join(BIB, 'nasa')
    if os.path.isdir(d):
        for m in sorted(os.listdir(d)):
            c = os.path.join(d, m)
            if not os.path.isdir(c): continue
            arch, fotos = [], []
            for raiz, _, fs in os.walk(c):
                for f in sorted(fs):
                    p = os.path.join(raiz, f)
                    if f.lower().endswith(MODELOS): arch.append(p)
                    elif f.lower().endswith(FOTOS): fotos.append(p)
            if not arch: continue
            id_ = 'nasa-' + re.sub(r'[^a-z0-9]+', '-', m.lower()).strip('-')
            salida.append(ficha(id_, nombre_es(m), m, tema_nasa(m), 'NASA', 'NASA', 'Dominio público (sin derechos de autor)',
                                'https://github.com/nasa/NASA-3D-Resources/tree/master/3D%20Printing/' + m.replace(' ', '%20'),
                                c, arch, fotos[0] if fotos else None, '', 'Un color (PLA)'))
    # Los míos
    d = os.path.join(BIB, 'mios')
    os.makedirs(d, exist_ok=True)
    for m in sorted(os.listdir(d)):
        c = os.path.join(d, m)
        if not os.path.isdir(c): continue
        arch = sorted(os.path.join(c, f) for f in os.listdir(c) if f.lower().endswith(MODELOS))
        foto = next((os.path.join(c, f) for f in sorted(os.listdir(c)) if f.lower().endswith(FOTOS)), None)
        if not arch: continue
        enlace = ''
        txt = os.path.join(c, 'enlace.txt')
        if os.path.exists(txt): enlace = open(txt, encoding='utf-8').read().strip()
        id_ = 'mio-' + re.sub(r'[^a-z0-9]+', '-', m.lower()).strip('-')
        salida.append(ficha(id_, m, m, 'Mis modelos', 'Míos', '', '', enlace, c, arch, foto))
    # Miniaturas que ya no se usan
    vivas = {os.path.basename(x['foto']) for x in salida if x['foto']}
    for f in os.listdir(MINI):
        if f not in vivas: os.remove(os.path.join(MINI, f))
    json.dump({'actualizado': __import__('datetime').date.today().isoformat(), 'maquina': MAQUINA, 'modelos': salida},
              open(os.path.join(BIB, 'catalogo.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return salida

if __name__ == '__main__':
    s = hacer()
    print(len(s), 'modelos en el catálogo')
    for x in s:
        if x['cabe'] is False: print('  NO CABE:', x['nombre'], x['mm'])
        if not x['foto']: print('  SIN FOTO:', x['nombre'])
