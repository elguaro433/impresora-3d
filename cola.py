# -*- coding: utf-8 -*-
"""Cola de descargas de Thingiverse que trabaja sola (sin ventana): lee biblioteca/cola_thingiverse.txt
(una línea «id:tema»), baja lo que falta y rehace el catálogo cada 10 modelos y al terminar, para que la
Biblioteca lo muestre sin tocar nada. Lo ya bajado se salta, así que se puede relanzar cuando sea.
Uso: pythonw cola.py      (registro en biblioteca/cola_thingiverse.log)"""
import os, sys, time, traceback
AQUI = os.path.dirname(os.path.abspath(__file__)); os.chdir(AQUI); sys.path.insert(0, AQUI)
COLA = os.path.join(AQUI, 'biblioteca', 'cola_thingiverse.txt')
LOG = open(os.path.join(AQUI, 'biblioteca', 'cola_thingiverse.log'), 'a', encoding='utf-8', buffering=1)
sys.stdout = sys.stderr = LOG
import thingiverse as tv, catalogo


def log(*a): print(time.strftime('%H:%M'), *a, flush=True)


def catalogar():
    try: catalogo.hacer(); log('catálogo al día')
    except Exception: log('FALLO catálogo', traceback.format_exc(limit=2))


if __name__ == '__main__':
    pares = [l.strip().split(':', 1) for l in open(COLA, encoding='utf-8') if ':' in l]
    ya = tv.bajados(); hechos = 0
    log('EMPIEZA: %d en la cola, %d ya estaban' % (len(pares), sum(i in ya for i, _ in pares)))
    for i, tema in pares:
        if i in ya: continue
        try: log('OK' if tv.traer(i, tema.strip()) else 'sin archivos', i)
        except Exception as e: log('FALLO', i, e)
        hechos += 1
        if hechos % 10 == 0: catalogar()
    catalogar()
    log('FIN')
