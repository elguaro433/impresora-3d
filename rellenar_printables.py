"""Printables: carpetas que tienen info.json pero ningún modelo → vuelve a pedir los archivos.
Uso: python rellenar.py lista | python rellenar.py probar | python rellenar.py bajar"""
import os, sys, json, urllib.request
sys.path.insert(0, r'C:/Users/hpint/Desktop/Proyectos/Personal/Impresora3D')
import printables as p, thingiverse as tv

def vacias():
    out = []
    for m in sorted(os.listdir(p.DEST)):
        c = os.path.join(p.DEST, m)
        if os.path.isdir(c) and os.path.exists(os.path.join(c, 'info.json')) and \
           not any(f.lower().endswith(tv.MODELOS) for f in os.listdir(c)):
            out.append((m.split(' ')[0], c))
    return out

def archivos(pid, carpeta):
    pr = p.gql('query($id: ID!){ p: print(id:$id){ stls{id name fileSize} } }', {'id': pid})['p']
    fs = [f for f in pr.get('stls') or [] if f['name'].lower().endswith(tv.MODELOS) and (f.get('fileSize') or 0) <= tv.MAX_MB * 1e6]
    n = 0
    for f in fs[:tv.MAX_ARCHIVOS]:
        destino = os.path.join(carpeta, tv.limpio(f['name']))
        if not tv.falta(destino): n += 1; continue
        r = p.gql('mutation($id: ID!, $mid: ID!){ g: getDownloadLink(id:$id, printId:$mid, fileType: stl, source: model_detail){ ok errors{field messages} output{link} } }',
                  {'id': f['id'], 'mid': pid})['g']
        if not r or not r.get('ok'): print('    sin enlace:', f['name'], r and r.get('errors'), flush=True); continue
        datos = p.bajar(r['output']['link'])
        if not datos: continue
        open(destino + '.parte', 'wb').write(datos); os.replace(destino + '.parte', destino); n += 1
    return n, len(fs)

if __name__ == '__main__':
    V = vacias()
    if sys.argv[1] == 'lista': print(len(V)); [print(' ', i) for i, _ in V]
    elif sys.argv[1] == 'probar':
        i, c = V[0]; print(i, archivos(i, c))
    else:
        for i, c in V:
            try: print('  ', i, '%d/%d' % archivos(i, c), flush=True)
            except Exception as e: print('  FALLO', i, e, flush=True)
        print('FIN', flush=True)
