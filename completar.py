# Trae las piezas que faltan: las de los modelos bajados con el tope viejo de 12 archivos
# y las que se quedaron vacías (0 bytes) porque se cortó la descarga.
import os, json
import thingiverse as tv

def main():
    for m in sorted(os.listdir(tv.DEST)):
        c = os.path.join(tv.DEST, m); inf = os.path.join(c, 'info.json')
        if not os.path.exists(inf): continue
        info = json.load(open(inf, encoding='utf-8'))
        llenos = [f for f in os.listdir(c) if f.lower().endswith(tv.MODELOS) and os.path.getsize(os.path.join(c, f)) > 0]
        vacios = [f for f in os.listdir(c) if f.lower().endswith(tv.MODELOS) and os.path.getsize(os.path.join(c, f)) == 0]
        if min(info.get('archivos') or 0, tv.MAX_ARCHIVOS) <= len(llenos) and not vacios: continue
        try:
            fs = [f for f in tv.api('things/%s/files' % info['id']) if f['name'].lower().endswith(tv.MODELOS)
                  and (f.get('size') or 0) <= tv.MAX_MB * 1e6]
            nuevos = 0
            for f in fs[:tv.MAX_ARCHIVOS]:
                destino = os.path.join(c, tv.limpio(f['name']))
                if tv.falta(destino): tv.guardar(f, destino); nuevos += 1
            print('%s: +%d piezas' % (info['nombre'][:50], nuevos), flush=True)
        except Exception as e:
            print('%s: fallo %s' % (info['nombre'][:50], e), flush=True)
    print('FIN', flush=True)

if __name__ == '__main__':
    main()
