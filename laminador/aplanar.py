import json, os, sys
P = r'C:/Program Files/AnycubicSlicerNext/resources/profiles/Anycubic'
def buscar(tipo, nombre):
    for base in (os.path.join(P, tipo), os.path.join(P, '..', 'OrcaFilamentLibrary', tipo)):
        for raiz, _, fs in os.walk(base):
            for f in fs:
                if f == nombre + '.json': return os.path.join(raiz, f)
    # buscar por "name"
    for raiz, _, fs in os.walk(os.path.join(P, tipo)):
        for f in fs:
            try:
                if json.load(open(os.path.join(raiz, f), encoding='utf-8')).get('name') == nombre: return os.path.join(raiz, f)
            except Exception: pass
    raise SystemExit('no encontrado %s %s' % (tipo, nombre))
def plano(tipo, nombre):
    d = json.load(open(buscar(tipo, nombre), encoding='utf-8'))
    if d.get('inherits'):
        b = plano(tipo, d['inherits']); b.update(d); d = b
    return d
for tipo, nombre, sal in [('machine', 'Anycubic Kobra S1 Max 0.4 nozzle', 'maq.json'),
                          ('process', '0.20mm Standard @Anycubic Kobra S1 Max 0.4 nozzle', 'proc.json'),
                          ('filament', 'Anycubic PLA @Anycubic Kobra S1 Max 0.4 nozzle', 'PLA.json'),
                          ('filament', 'Anycubic PETG @Anycubic Kobra S1 Max 0.4 nozzle', 'PETG.json'),
                          ('filament', 'Anycubic TPU 95A @Anycubic Kobra S1 Max 0.4 nozzle', 'TPU.json'),
                          ('filament', 'Anycubic ASA @Anycubic Kobra S1 Max 0.4 nozzle', 'ASA.json')]:
    d = plano(tipo, nombre); d.pop('inherits', None); d['from'] = 'User'; d['name'] = nombre
    json.dump(d, open(sal, 'w', encoding='utf-8'), indent=1)
    print(sal, len(d))
