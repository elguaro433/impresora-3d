# Impresora 3D (Anycubic Kobra S1 Max Combo + ACE Pro)

- Antes de ayudar con **Anycubic Slicer Next** (laminar, placas, colores, errores de la impresora), lee **GUIA_SLICER_NEXT.md** y aplícala. Cuando aprendas algo nuevo, añádelo allí.
- El usuario habla español y no es técnico: pasos cortos, números de tecla claros y una cosa cada vez.
- No muevas piezas arrastrando con computer use en el slicer. Usa las casillas ☑ o V, Organizar sin mezclar colores, o edita el .3mf.
- Con una impresión en marcha, no toques el Banco de trabajo (ejes, pausa, fin) sin preguntar.

## Lo que está conectado (14/12/2026)
- **App del móvil:** https://elguaro433.github.io/impresora-3d/ (`index.html`, lleva `APP_VERSION`; sube `CACHE` en `sw.js` en cada publicación). Datos en Firestore `familias/<id>/appdata/impresora-3d`, con la clave familiar (id en `..\..\Familia\.clave_familiar_id`, fuera del repo).
- **Biblioteca 3D:** `biblioteca.html` + `biblioteca3d.py`, también en la web (`/biblioteca.html`); en el móvil se ve en modo solo lectura.
- **`envios.py`:** cada envío de Slicer Next (copias en `%TEMP%\anycubicslicer_model`) se apunta solo en Impresiones con horas, gramos, bobina, coste e `inicio`. El usuario marca ✅ o ❌.
- **`impresora_lan.py`:** estado en directo por el Modo LAN (campo `envivo`). Está **apagado a propósito**: el Modo LAN de la impresora está desactivado y el usuario decidió no activarlo.
- **Arranque:** la tarea «Impresora3D - envios» (al iniciar sesión y cada 30 min) ejecuta `Vigilar envios.vbs`, que lanza `envios.py`, `impresora_lan.py` y `..\MiCasa\casa.py`. Cada uno tiene su mutex.
- **Mi Casa** (`..\MiCasa`, https://elguaro433.github.io/mi-casa/) avisa al móvil cuando una impresión debería haber terminado. Lee su `CLAUDE.md` para todo lo de la casa.
- **Proveedor de filamento:** está en Firestore (`proveedores.senda3d`), **nunca** en este repo, que es público.
