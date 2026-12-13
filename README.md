# Mi Impresora 3D

App personal (web estática, GitHub Pages, instalable en el iPhone) para la Anycubic Kobra S1 Max Combo:
compra y garantía, primeros pasos, ficha técnica, bobinas de filamento, diario de impresiones y cuidados.

- Sin build: todo está en `index.html`.
- Los datos personales NO están en el repositorio: viven en Firestore (`familias/<id>/appdata/impresora-3d`),
  protegidos con la clave familiar (la misma que el calendario).
- Ficha técnica: web oficial de Anycubic EU y manual de usuario en español (leídos el 06/12/2026).

## Biblioteca de modelos (v1.3, 06/12/2026)
- `biblioteca/anycubic` (los 10 modelos que regala Anycubic con la S1 Max, .3mf ya con colores) y `biblioteca/nasa` (38 modelos de la NASA (naves, cohetes, rovers; se quitaron asteroides y terrenos), dominio público). Los archivos se quedan en el PC (.gitignore); al repositorio solo van `biblioteca/catalogo.json` y `biblioteca/miniaturas/`.
- Modelos propios: carpeta `biblioteca/mios/<Nombre>/` con los .stl/.3mf, una foto y, si quieres, `enlace.txt`. Luego «🔄 Actualizar».
- `catalogo.py` hace el catálogo (nombres en español, tema, tamaño de cada STL y si cabe en 350 × 350 × 350 mm).
- Programa del PC: menú Inicio → «Biblioteca 3D» (`Biblioteca 3D.vbs` → `biblioteca3d.py`, puerto 8767, ventana de Edge). «Abrir en Slicer Next» lanza el programa con el archivo. Se apaga solo 3 min después de cerrar la ventana.
- 13/12/2026: si Slicer Next ya está abierto, «Abrir en Slicer Next» avisa y ofrece cerrarlo (él pregunta si guardar) para abrir limpio, sin mezclar piezas. El visor 3D usa una copia local de three.js 0.160 en `vendor/three` (funciona sin internet). Filtro «🌙 Para la noche»: tiempo real ≤ 9 h, 1 color y 1 cama.
- App del móvil: pestaña 🗂️ Modelos (fotos y referencias; «Quiero imprimirlo» lo apunta en Diseños).
