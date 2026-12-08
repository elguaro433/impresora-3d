# -*- coding: utf-8 -*-
"""Convierte los .step/.stp de una carpeta (o de varias) a .stl al lado, para que el laminador y el catálogo los usen.
Uso: python step_a_stl.py <carpeta> [<carpeta> ...]   (no toca los .stl que ya existen)"""
import os, sys, tempfile
import cascadio, trimesh


def convertir(step, stl):
    with tempfile.TemporaryDirectory() as t:
        glb = os.path.join(t, 'p.glb')
        cascadio.step_to_glb(step, glb, tol_linear=0.05, tol_angular=0.3)
        esc = trimesh.load(glb, force='scene')
        malla = esc.to_mesh() if hasattr(esc, 'to_mesh') else esc.dump(concatenate=True)
    # cascadio guarda en metros: si la pieza mide menos de 2 «unidades», se pasa a milímetros
    if max(malla.extents) < 2: malla.apply_scale(1000)
    malla.apply_translation(-malla.bounds[0])
    malla.export(stl)
    return malla.extents


if __name__ == '__main__':
    for carpeta in sys.argv[1:]:
        for raiz, _, archivos in os.walk(carpeta):
            for a in archivos:
                if not a.lower().endswith(('.step', '.stp')): continue
                step = os.path.join(raiz, a); stl = os.path.splitext(step)[0] + '.stl'
                if os.path.exists(stl): continue
                try:
                    x, y, z = convertir(step, stl)
                    print('OK  %s  %.0f×%.0f×%.0f mm' % (a, x, y, z))
                except Exception as e:
                    print('MAL %s: %s' % (a, e))
