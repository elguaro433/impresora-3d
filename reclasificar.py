# Vuelve a poner el tema de cada modelo de Thingiverse según su categoría, etiquetas y nombre.
# Uso: python reclasificar.py   (luego: python catalogo.py)
import json, os, collections
import thingiverse as tv

cambios = collections.Counter()
for d in sorted(os.listdir(tv.DEST)):
    p = os.path.join(tv.DEST, d, 'info.json')
    if not os.path.exists(p): continue
    info = json.load(open(p, encoding='utf-8'))
    if not (info.get('categorias') or info.get('etiquetas')):
        info['categorias'], info['etiquetas'] = tv.datos_tema(info['id'])
    nuevo = tv.tema_de(info['nombre'], info['categorias'], info['etiquetas'], info['tema'])
    if nuevo != info['tema']:
        print('%-45s %s -> %s' % (info['nombre'][:45], info['tema'], nuevo), flush=True)
        cambios[nuevo] += 1
    info['tema'] = nuevo
    json.dump(info, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('FIN', sum(cambios.values()), 'cambiados')
