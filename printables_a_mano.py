# -*- coding: utf-8 -*-
"""Printables con ayuda (08/12/2026): desde diciembre de 2026 Printables pide un CAPTCHA para descargar,
así que los modelos llegan con fotos pero sin archivo. Este programa abre, uno a uno, la página de cada
modelo que se quedó sin archivo; tú pulsas «Download» (y el CAPTCHA si sale) y él coge lo que cae en
Descargas, lo mete en su carpeta y abre el siguiente. Al terminar rehace el catálogo.
Uso:  python printables_a_mano.py            → todos los que faltan (los más nuevos primero)
      python printables_a_mano.py 1149903 1012139   → solo esos
Si en 4 minutos no bajas nada, salta al siguiente. Ctrl+C para parar (lo hecho se queda)."""
import json, os, shutil, sys, time, zipfile, webbrowser
AQUI = os.path.dirname(os.path.abspath(__file__)); os.chdir(AQUI); sys.path.insert(0, AQUI)
import thingiverse as tv
from rellenar_printables import vacias

DESCARGAS = os.path.join(os.path.expanduser('~'), 'Downloads')
A_MEDIAS = ('.crdownload', '.tmp', '.part', '.partial', '.download')
ESPERA = 240

def nuevos(desde):
    out = []
    for f in os.listdir(DESCARGAS):
        r = os.path.join(DESCARGAS, f)
        if os.path.isfile(r) and os.path.getmtime(r) >= desde and not f.lower().endswith(A_MEDIAS): out.append(r)
    return out

def meter(archivo, carpeta):
    """Copia los modelos (sueltos o dentro del zip) a la carpeta. Devuelve cuántos."""
    n = 0
    if archivo.lower().endswith('.zip'):
        with zipfile.ZipFile(archivo) as z:
            for i in z.infolist():
                nombre = os.path.basename(i.filename)
                if nombre.lower().endswith(tv.MODELOS) and i.file_size <= tv.MAX_MB * 1e6:
                    with z.open(i) as s, open(os.path.join(carpeta, tv.limpio(nombre)), 'wb') as d: shutil.copyfileobj(s, d); n += 1
    elif archivo.lower().endswith(tv.MODELOS):
        shutil.copy2(archivo, os.path.join(carpeta, tv.limpio(os.path.basename(archivo)))); n = 1
    if n: os.remove(archivo)
    return n

if __name__ == '__main__':
    lista = vacias()
    if len(sys.argv) > 1: lista = [x for x in lista if x[0] in sys.argv[1:]]
    else: lista.sort(key=lambda x: -os.path.getctime(x[1]))
    print(f'{len(lista)} modelos de Printables sin archivo.\nEn cada página que se abra: botón «Download» → «Download all» (o el archivo .stl/.3mf).\n', flush=True)
    hechos = 0
    try:
        for k, (pid, carpeta) in enumerate(lista, 1):
            info = json.load(open(os.path.join(carpeta, 'info.json'), encoding='utf-8'))
            print(f'[{k}/{len(lista)}] {info["nombre"]}', flush=True)
            desde = time.time() - 1
            webbrowser.open(info['enlace'])
            fin = time.time() + ESPERA; n = 0
            while time.time() < fin and not n:
                time.sleep(2)
                for a in nuevos(desde):
                    time.sleep(1)   # que acabe de escribirse
                    try: n += meter(a, carpeta)
                    except Exception as e: print('   no pude abrirlo:', e, flush=True)
            print(f'   ✓ {n} archivo(s)' if n else '   … sin descarga, sigo con el siguiente', flush=True)
            hechos += bool(n)
    except KeyboardInterrupt:
        print('\nParado.', flush=True)
    if hechos:
        import catalogo; catalogo.hacer(); print(f'Catálogo al día: {hechos} modelos nuevos.', flush=True)
