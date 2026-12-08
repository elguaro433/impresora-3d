# -*- coding: utf-8 -*-
"""Figura 3D con IA (TripoSR) a partir de una foto. Todo en este PC, sin internet (después de la primera vez).
Uso: venv\\Scripts\\python figura.py <foto> <salida.stl> [altura_mm=80] [detalle=192]
Imprime al final una línea «OK ancho×fondo×alto»."""
import os, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault('HF_HOME', os.path.join(AQUI, 'modelos', 'hf'))
os.environ.setdefault('U2NET_HOME', os.path.join(AQUI, 'modelos', 'rembg'))
sys.path.insert(0, os.path.join(AQUI, 'TripoSR'))

import numpy as np, torch, trimesh, rembg
from PIL import Image
from tsr.system import TSR
from tsr.utils import remove_background, resize_foreground


def main(foto, salida, alto_mm=80.0, detalle=192):
    t0 = time.time()
    dev = 'cuda' if torch.cuda.is_available() else 'cpu'
    modelo = TSR.from_pretrained('stabilityai/TripoSR', config_name='config.yaml', weight_name='model.ckpt')
    modelo.renderer.set_chunk_size(4096)   # poca memoria: la gráfica tiene 4 GB
    modelo.to(dev)
    img = remove_background(Image.open(foto).convert('RGB'), rembg.new_session())
    img = resize_foreground(img, 0.85)
    a = np.array(img).astype(np.float32) / 255.0
    a = a[:, :, :3] * a[:, :, 3:4] + (1 - a[:, :, 3:4]) * 0.5
    img = Image.fromarray((a * 255.0).astype(np.uint8))
    with torch.no_grad():
        codigo = modelo([img], device=dev)
    malla = modelo.extract_mesh(codigo, False, resolution=detalle)[0]
    malla = trimesh.Trimesh(malla.vertices, malla.faces)
    # La figura sale con Z hacia arriba de la foto: se deja de pie y apoyada en la cama
    partes = malla.split(only_watertight=False)
    if len(partes) > 1: malla = max(partes, key=lambda m: len(m.faces))  # quita motas sueltas
    trimesh.repair.fix_normals(malla); trimesh.repair.fill_holes(malla)
    malla.apply_scale(alto_mm / malla.extents[2])
    malla.apply_translation([-malla.centroid[0], -malla.centroid[1], -malla.bounds[0][2]])
    malla.export(salida)
    x, y, z = malla.extents
    print('OK %.0f×%.0f×%.0f mm · %d s · %s' % (x, y, z, time.time() - t0, dev), flush=True)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 80.0,
         int(sys.argv[4]) if len(sys.argv) > 4 else 192)
