# Trae la descripción y las instrucciones que escribió el autor de cada modelo de Thingiverse
# y las guarda en su info.json (campo «descripcion»). Claude las resume en castellano en
# biblioteca/resumenes_es.json (clave = nº de Thingiverse).
# Uso: python descripciones.py
import json, os, re, html
import thingiverse as tv

def texto_limpio(s):
    s = re.sub(r'<br\s*/?>|</p>|</li>|</h\d>', '\n', s or '', flags=re.I)
    s = html.unescape(re.sub(r'<[^>]+>', '', s))
    s = re.sub(r'[ \t]+', ' ', s)
    return re.sub(r'\n\s*\n+', '\n', s).strip()

def descripcion(tid):
    t = tv.api('things/%s' % tid)
    partes = [texto_limpio(t.get('description_html') or t.get('description') or ''),
              texto_limpio(t.get('instructions_html') or t.get('instructions') or '')]
    return '\n'.join(p for p in partes if p)[:2500]

if __name__ == '__main__':
    n = 0
    for d in sorted(os.listdir(tv.DEST)):
        p = os.path.join(tv.DEST, d, 'info.json')
        if not os.path.exists(p): continue
        info = json.load(open(p, encoding='utf-8'))
        if 'descripcion' in info: continue
        try: info['descripcion'] = descripcion(info['id'])
        except Exception as e: print('  falló', info['id'], e); continue
        json.dump(info, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); n += 1
        print(n, info['nombre'][:50], len(info['descripcion']), flush=True)
    print('FIN', n)
