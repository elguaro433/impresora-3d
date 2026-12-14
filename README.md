# Mi Impresora 3D

App personal (web estática, GitHub Pages, instalable en el iPhone) para la Anycubic Kobra S1 Max Combo:
compra y garantía, primeros pasos, ficha técnica, bobinas de filamento, diario de impresiones y cuidados.

**En internet (14/12/2026, repositorio público + GitHub Pages):** app del móvil https://elguaro433.github.io/impresora-3d/ (pide la clave familiar) · Biblioteca 3D https://elguaro433.github.io/impresora-3d/biblioteca.html (solo mirar; los archivos siguen en el PC).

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
- 13/12/2026: botón **«🧵 Inventario»** (solo en el PC). Lee de la nube las mismas bobinas que la pestaña 🧵 Filamentos del móvil: cuánto queda, valor, **⚖️ Pesar** (lo que marca la báscula − carrete vacío) y **ranura del ACE** (también reescribe `biblioteca/bobinas.json`, que usa «Abrir en Slicer Next»). Abajo, los proveedores (campo `proveedores` de la nube; sus datos no van al repositorio). Orden: `POST /api/inventario`.
- 13/12/2026: **Printables ya no deja bajar archivos por programa**: `getDownloadLink` responde `turnstile_verification_failed` (comprobación anti-robots de Cloudflare). `printables.py traer()` solo baja fotos e info; no se intenta saltar esa comprobación. Los modelos de Printables/MakerWorld los baja el usuario en el navegador con su cuenta y se meten con «📥 Meter modelo».
- 13/12/2026: **borrado «📷 Foto a 3D»** entero (ventana, `/api/foto3d`, `foto3d.py` y las 6 piezas que hizo; daba resultados malos). La pestaña **📱 TikTok** solo enseña los vídeos cuyo modelo ya está en la biblioteca (se quitaron las tendencias, las tiendas y los enlaces a MakerWorld sin archivo). En Thingiverse/TikTok ya no salen las filas «Ver/Para» vacías.

## ⚙️ Mecanismos (14/12/2026)
- 59 modelos que funcionan de verdad (relojes, tourbillons, motores, diferenciales, cajas de cambios), todos con tema «Maquetas y miniaturas», nombre y resumen en español (`biblioteca/nombres_es.json`, `resumenes_es.json`, `temas_es.json`).
- Revisados uno a uno: los STL/3MF se abren bien y las portadas son correctas.
- Reloj de pared industrial (tv-5358036): `IndustrialWallClock (montado, solo para ver).stl` es el reloj entero (385 mm). Se imprimen los aros partidos en mitades, que sí caben en la cama de 350.
- MakerWorld: solo baja un archivo después de que el usuario pulse en la página; los demás hay que bajarlos a mano (lista en `RELOJES_Y_MECANISMOS.md`).
- 14/12/2026, iPhone (393 px): en la web la Biblioteca oculta lo que solo funciona en el PC (Meter modelo, Actualizar, Ver en 3D, galería de fotos grandes: en internet solo están las miniaturas) y la cabecera de filtros ya no se queda fija en pantallas estrechas. La app del móvil tiene las pestañas con el icono encima y un botón a la Biblioteca completa. Quitado «Descargar de Printables.vbs»: Printables bloquea las descargas automáticas y solo dejaba carpetas vacías.
