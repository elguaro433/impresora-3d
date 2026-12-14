# Guía de Anycubic Slicer Next (para Claude y para mí)

Impresora: **Anycubic Kobra S1 Max Combo** con **ACE Pro** (4 bobinas), boquilla 0,4 mm, cama PEI texturizada.
Programa: **Anycubic Slicer Next 2.0.0.7**, en español. Está basado en **OrcaSlicer** y casi todo funciona igual.
Escrita el 12/12/2026. Si algo no coincide con la app, verifícalo en la app y corrige esta guía.

## Dónde está cada cosa en el PC
- Programa: `C:\Program Files\AnycubicSlicerNext\AnycubicSlicerNext.exe`
- Ajustes del usuario: `%APPDATA%\AnycubicSlicerNext\` (`AnycubicSlicerNext.conf`, `user\`, `system\Anycubic\process\` con los perfiles de capa).
  Hay copias del conf: `.antes_placa`, `.antes_una_ventana` y `.bak`. Haz copia **antes** de tocar el conf y **con el programa cerrado** (lleva una suma MD5 al final).
- Impresora configurada: `Anycubic Kobra S1 Max 0.4 nozzle`. Perfiles útiles: 0.20mm Standard (normal), 0.16mm (más fino), 0.28mm (rápido).
- Traducciones: `resources\i18n\es\AnycubicSlicer.mo`. Para saber cómo se llama una opción en español, búscala ahí, por ejemplo con `gettext` de Python.
- Bobinas del ACE: **1 gris, 2 blanco, 3 negro, 4 naranja**. Desde el 13/12/2026 el **negro de la 3 es Smartfil PLA Basic** (PLA normal, no rápido); las otras tres son Anycubic PLA High Speed. El negro de Anycubic quedó guardado.
- **Inventario de bobinas**: en la app del móvil, pestaña 🧵 Filamentos (Firestore, campo `filamentos`). El 13/12/2026 se apuntaron 8 bobinas PLA de 1 kg: transparente, rojo, plata, blanco, dorado, azul celeste y gris (genéricas, «3D Printing Filament», 200–230 °C) y el negro Smartfil (200–220 °C). Cada ficha lleva el peso al llegar y la bobina vacía aprox. (bruto − 1000 g). En el PC: **Biblioteca 3D → «🧵 Inventario»** (pesar, cambiar de ranura del ACE y ver a quién comprar más). Al cambiar una bobina del ACE, apúntalo ahí: así «Abrir en Slicer Next» usa los colores correctos.
  Ojo: en un proyecto, el número de filamento es el que tú le das en el proyecto. Comprueba siempre el emparejado de colores al enviar.

## Boquillas (13/12/2026)
- Tengo dos: la **de 0,4 mm** (la puesta, para casi todo) y una **de 0,6 mm de acero endurecido, de cambio rápido** («Quick-swap Hardened Steel Nozzle 0.6mm», venía en la caja).
- **La de 0,6 sirve para:**
  - **filamentos que desgastan**: con fibra de carbono (PLA-CF, PETG-CF), que brillan en la oscuridad o de madera;
  - **piezas grandes y fuertes**, que salen antes (capas de 0,3 mm).
  - **No sirve para detalle fino** (relojes de pulsera, agujas, letras pequeñas): para eso hace falta la **de 0,25 mm**, que no tengo. Slicer Next trae perfiles de la S1 Max para boquillas de **0,25 / 0,4 / 0,6 / 0,8**, pero **no de 0,2**.
- Al cambiarla, elige en Slicer Next la impresora **«Anycubic Kobra S1 Max 0.6 nozzle»** y vuelve a rebanar. Si no, el programa calcula como si fuera de 0,4. El perfil existe, comprobado en `system\Anycubic\machine`. *Falta ver cómo pide la impresora el cambio (menú de la pantalla).*

## Preferencias (menú Archivo → Preferencias; vistas el 12/12/2026)
- Está bien así: idioma Español, unidades mm/g, una sola ventana, los **volúmenes de purga se calculan solos** (déjalos marcados), **copia de seguridad cada 10 s**, perfiles sincronizados con la nube.
- **Desmarcado** (12/12/2026) «Eliminar restricción de temperaturas mixtas». Comprobado en las traducciones del programa: con la restricción puesta, si mezclas filamentos cuyas temperaturas no encajan, sale el aviso «Las temperaturas de boquilla seleccionadas son incompatibles… podrían producirse atascos en la boquilla o daños en la impresora». Con las 4 bobinas de PLA High Speed no cambia nada; solo protege si un día se mezcla PLA con PETG, ABS…
- **Marcado** (12/12/2026) «Hacer zoom en la posición del ratón»: solo cambia cómo se mueve la vista, no afecta a la impresión.
- «Disposición automática de la placa tras la clonación» (desmarcado): si lo marcas, al clonar con + o Ctrl+K reordena la cama solo.
- Asociar .3mf y .stl: opcional (con doble clic se abrirían en el slicer; la Biblioteca 3D ya los abre sin esto).
- Traducciones engañosas: «Región de inicio» es la región de inicio de sesión de la cuenta (Global está bien). «Malla escalonada» es la **malla de los archivos STEP**: al abrir un .step pregunta con qué detalle convertirlo (dejar marcado). «Cámara libre» desmarcada = la vista no se tumba (mejor así).
- **No hay sección de atajos de teclado** en Preferencias (en OrcaSlicer sí): la lista está en la ayuda (tecla **?**).

## Gestión de almacenamiento (vista el 12/12/2026)
- **Espacio en la nube**: 2 GB gratis en la cuenta Anycubic, ahora vacío (0 B). Sirve para guardar archivos ya laminados y lanzarlos desde el móvil (app Anycubic). No hace falta usarlo.
- **Dispositivo**: los archivos guardados **dentro de la impresora**. Útil para **reimprimir sin volver a laminar** y para **borrar los viejos** si se llena la memoria. *Verificar qué opciones da.*

## Mis filamentos (visto el 12/12/2026)
- **13/12/2026: ya hay bobinas de otra marca.** Para el Smartfil negro (y las genéricas) usa en el proyecto el perfil **«Anycubic PLA»** (normal, no «High Speed») y vuelve a rebanar: no son PLA rápidos y con el perfil High Speed pueden salir huecos. *Verificar el resultado de la primera impresión con Smartfil.*
- Ahí van los **filamentos personalizados**. Ahora está vacío, y es lo correcto: las bobinas son **Anycubic PLA High Speed**, que ya tienen perfil oficial para la S1 Max (220 °C, cama 55 °C).
- Solo hace falta **«Nuevo filamento»** si un día compras **otra marca** (Sunlu, eSun, Elegoo…). Créalo partiendo del perfil del mismo material (PLA → «Anycubic PLA»), cambia solo lo que diga la etiqueta de la bobina (temperatura) y ponle de nombre la marca y el color.

## Pestañas
- **Preparar**: colocar piezas, colores, placas (camas).
- **Vista previa**: después de «Rebanar». Abajo a la derecha salen el tiempo, los gramos, los cambios de color y el plástico purgado.
- **Banco de trabajo**: control en directo de la impresora (temperaturas, ACE, cámara, **Saltar pieza**, Pausa, Fin).
  **No tocar los ejes ni los botones con una impresión en marcha.**

## Lección de ayer (11/12): cómo NO hacerlo
- **No muevas piezas entre placas arrastrando con el ratón** (computer use). Arrastrar piezas finas **gira la vista** y fue un desastre. Además, cortar y pegar pieza a pieza es lentísimo.
- Formas buenas, de mejor a peor:
  1. **Imprimir un color cada vez con la casilla ☑ de la lista de objetos** (o la tecla **V**, «imprimible sí/no»): quitas la marca a las piezas que no son de ese color, rebanas e imprimes. No hay que mover nada.
  2. **Organizar sin mezclar colores**: en las opciones de «Organizar» (la ruedecita junto al icono de ordenar) **desmarca «Permitir múltiples colores en una cama»** y pulsa **A**. El programa reparte las piezas por placas según su color y crea las placas que hagan falta. *Verificarlo en la app la primera vez.*
  3. **Editar el archivo .3mf** con un script (copia de seguridad antes). Es un zip: `Metadata/model_settings.config` dice a qué placa va cada objeto y qué extrusor usa.
- **Ojo (12/12/2026):** si Slicer Next ya está abierto, lanzar otra vez `AnycubicSlicerNext.exe archivo.3mf` **no abre un proyecto nuevo: AÑADE las piezas al proyecto abierto** (el título no cambia). Así se duplicaron los fidgets dos veces. Para abrir un .3mf que has preparado: que el usuario haga **Archivo → Nuevo proyecto (Ctrl+N)** sin guardar y luego **Ctrl+O** con el archivo, o cierra el programa antes de lanzarlo.
- Antes de usar computer use, **pregúntale primero al usuario** si prefiere hacerlo él con instrucciones cortas. Suele ser más rápido.

## Multicolor: la regla de oro
- **Varios colores en la misma pieza** (o en la misma capa) = cientos de cambios de bobina. Por ejemplo, una placa de 4 colores dio **2 días, 1042 cambios y 420 g de basura** para 131 g de piezas.
- **Si cada pieza es de un solo color**, imprime **una placa (o impresión) por color**: 0 cambios y 0 basura.
- Si de verdad hace falta multicolor, en **Multimaterial**:
  - marca **«Purgar en el relleno de objetos»** («Flush into objects' infill») y/o **«Purgar en los soportes»**;
  - o añade una pieza de relleno con «Purgar en este objeto».
  - La **Torre de purga** sale sola: no la quites.
- Para impresiones nocturnas, mejor algo **corto (≤ 8–10 h)** y de un solo color.

## Atajos de teclado (los de OrcaSlicer; comprueba la lista con la tecla **?** dentro de la app)
- Proyecto: Ctrl+N nuevo, Ctrl+O abrir, **Ctrl+S guardar** (el «*» del título desaparece), Ctrl+I importar, **Ctrl+R rebanar placa**.
- Selección: Ctrl+A todo en la placa, Ctrl+Shift+A todo en todas las placas, Ctrl+clic varias, Shift+arrastrar rectángulo, Esc quitar selección.
- Edición: Ctrl+Z/Y deshacer/rehacer, Ctrl+X/C/V cortar/copiar/pegar, **Ctrl+K clonar**, Supr borrar, **+ / −** añadir/quitar copia, **V imprimible sí/no**.
- **Teclas 1–9 con la pieza seleccionada = poner ese filamento (color)**. Funciona bien, ya probado.
- Colocar: **A organizar todo**, Shift+A organizar la placa seleccionada (según la wiki de Anycubic), Q orientar automático.
  Flechas: mover 10 mm (con Shift, 1 mm). Re Pág / Av Pág: girar 45°.
- Herramientas: M mover, R rotar, S escalar, **F apoyar cara en la cama**, C cortar, T texto, U medir, N pintar colores, L pintar soportes, E orejas de borde.
- Vistas: **Ctrl+0 por defecto, Ctrl+1 desde arriba**, Ctrl+3 frontal, **Ctrl+7 placa actual**.
- Vista previa: Tab cambia entre Preparar y Vista previa; L muestra una capa; Shift+G salta a una capa.

## Ajustes de fábrica de la Kobra S1 Max (perfil «0.20mm Standard», boquilla 0,4, PLA High Speed)
Leídos de los perfiles del programa el 12/12/2026. Son buenos: **no cambies nada que no esté en las recetas de abajo**.
- Capa 0,20 mm (la primera 0,20). **2 paredes**, **5 capas arriba y 3 abajo**, relleno **15 % en rejilla** («grid»).
- Velocidades altas: paredes exteriores 200 mm/s, relleno 300 mm/s, primera capa 50 mm/s. CoreXY con cama fija, así que la altura no da problemas de vaivén.
- **Borde: «Automático»** (brim_type = auto_brim, 5 mm). El programa decide si pone borde o no, y **a veces no lo pone** en piezas pequeñas y altas: ahí hay que forzarlo (receta B).
- Soportes **apagados** por defecto. Al encenderlos salen en **árbol automático** («tree(auto)»), ángulo 30°, **solo sobre la cama**.
- Costura (seam) **Alineada**. Planchado (ironing) **apagado**.
- Multicolor: **torre de purga encendida** y purgar en soportes encendido. **«Purgar en el relleno» viene apagado**: enciéndelo para multicolor.
- PLA High Speed: boquilla 220 °C, **cama 55 °C con la placa rugosa (Textured PEI)**, ventilador al 100 % (apagado la primera capa).
- Cama de 350 × 350 mm y 350 mm de alto. La posición ideal de las piezas es el **centro** de la cama.
- Otros perfiles de capa: 0,08 / 0,12 / 0,16 (fino, más lento), **0,20 Standard (normal)**, 0,24 / 0,28 (rápido, se notan las rayas). Los «High Quality» son algo más lentos y finos.

## Colocar y orientar las piezas (esto es lo más importante)
1. **La cara más plana y más grande, abajo.** Si no está así: selecciona la pieza, pulsa **F** («Apoyar cara en la cama») y haz clic en la cara que quieres abajo.
   - O pulsa **Q** (orientar automático) y **revisa lo que hace**, porque a veces se equivoca con piezas complicadas.
2. **Menos voladizos = menos soportes.** Gira la pieza para que nada quede «en el aire» con más de unos 45° de inclinación.
3. **Resistencia:** las piezas se rompen siempre **entre capas**. Si una pieza va a hacer fuerza (un gancho, una pinza, un soporte de pared), ponla tumbada para que la fuerza vaya a lo largo de las capas y no las despegue.
   - Ejemplo: un gancho, de lado y no de pie.
4. **Lo que se ve, arriba o de lado.** La cara de abajo queda con la textura de la placa (rugosa), y lo que va sobre soportes queda feo.
5. **Varias piezas:** pulsa **A** (Organizar).
   - Que haya **separación** entre piezas: mínimo 5–10 mm si son altas, para que no se toquen al vibrar ni al despegarse una.
   - Lo alto y lo fino, **lejos de los bordes de la cama** y no todo en fila.
6. **Opciones de Organizar** (la ruedecita junto al icono de Organizar):
   - **Espaciado**: súbelo si las piezas salen muy pegadas.
   - **Rotación automática**: deja que gire las piezas para que quepan más.
   - **Permitir múltiples colores / materiales en una cama**: desmárcalo para **una placa por color**.
   - **Alinear con el eje Y**: **no hace falta** en la S1 Max, porque solo sirve para impresoras de cama que se mueve.
   - **Evitar la zona de calibración del extrusor**: déjalo **marcado**, porque la Kobra calibra en una esquina de la cama.
7. **Piezas de alturas distintas en la misma placa:** no pasa nada con «Secuencia de impresión: Por capa» (la de siempre). Se hacen todas a la vez y, cuando las bajas terminan, las altas siguen solas. Lo que importa:
   - Que las **altas y finas lleven borde** (receta B).
   - Que estén **separadas** de las demás.
   - Que no queden en el borde de la cama.
   Borde para todas de golpe: **Proceso → «Global» → pestaña Otros → Tipo de borde: Exterior, 5 mm**. Para una sola pieza: elígela en la lista, cambia a **«Objetos»** y ajusta solo esa.
8. **Copias de la misma pieza:** selecciona y pulsa **+** (o Ctrl+K para clonar), o usa clic derecho → **«Llenar la cama de copias»**.

## Borde automático de la Biblioteca 3D (desde el 12/12/2026)
- **Comprobado:** con el borde en «Automático», el programa **no puso borde** al reloj de arena, a la espiral de dentro ni a la bola. Por eso se despegó el cono.
- Ahora **«Abrir en Slicer Next»** (`adaptar.py`, `poner_bordes`) pone a cada pieza que lo necesita un **borde exterior de 5 mm** como ajuste **de esa pieza**: en la lista sale con su propio ajuste. Las demás piezas se quedan sin borde.
- Cuándo se pone, mirando lo que toca de verdad la cama:
  - piezas de **10 mm de alto o más**,
  - y que apoyan **menos de 150 mm²**, o son **muy altas para su base** (alto > 2,5 × el lado de su base), o tienen base pequeña (< 400 mm²) y son algo altas.
- No toca los proyectos en los que el autor ya eligió un borde, o ninguno, para todo, ni las piezas que traen su propio borde.
- La ficha avisa con «borde puesto en N pieza(s)». En una muestra de 30 modelos, 12 llevaron alguna pieza con borde y ninguno falló.
- Para cambiar el ancho: `BORDE_MM` en `adaptar.py`. Si se cambian las reglas, sube `VERSION` para que se rehagan los proyectos guardados.

## Perfil propio «con borde» (para no tener que acordarse)
Los perfiles de Anycubic no se pueden cambiar, pero se pueden **guardar copias con tus cambios**:
1. En **Proceso → Global**, elige el perfil de siempre (0.20mm Standard, o 0.16).
2. **Otros → Borde de adherencia → Tipo de borde de adherencia: «Solo borde de adherencia exterior», ancho 5 mm.**
3. Pulsa el **disquete** 💾 a la derecha del nombre del perfil (comprobado en una foto: está junto a «* 0.20mm Standard @AC KS1 Max…»; el «*» significa que tiene cambios) y ponle de nombre **«0.20 Standard con borde»**.
4. Desde entonces aparece en la lista de perfiles, en la parte de **«Perfiles de usuario»**. Elígelo para piezas pequeñas, altas o de base estrecha. Se sincroniza con la nube.
- Ojo: los proyectos .3mf traen guardados sus propios ajustes. Al abrir uno, mira qué perfil sale elegido y cambia al tuyo si hace falta.

## Recetas según el tipo de pieza (clic derecho sobre la pieza → Añadir ajustes, o en la pestaña de proceso)
- **A. Normal (llaveros, cajas, decoración):** deja todo de fábrica. Perfil 0,20 Standard.
- **B. Alta y con poca base (conos, torres, jarrones finos, figuritas de pie):**
  - **Borde → Tipo «Exterior», ancho 5–8 mm.** No te fíes del «Automático».
  - Si es muy alta y fina, mejor que vaya sola o con mucha separación. Si se puede, tumbada.
- **C. Esquinas que se levantan (piezas largas y planas):** **Orejas de borde** (tecla **E**, o tipo de borde «Oreja de ratón»), que pone bordecitos solo en las esquinas.
- **D. Con partes en el aire:**
  - Primero intenta **girarla** (punto 2).
  - Si no se puede, enciende **Soportes → árbol automático**, **solo sobre la cama**.
  - Para soportes solo en un sitio concreto, **píntalos** (tecla **L**) y usa el tipo «tree(manual)».
- **D2. Soportes flojitos (12/12/2026, organizador de cocina):**
  - Sin cambiar nada, el árbol automático soportaba **también los techos planos** (puentes): +137 g y +10 h en una placa, y +170 g y +11 h en la otra.
  - **Causa real:** en Soportes → Avanzado, **«Distancia máxima de puentes sin soporte» viene en 10 mm**. Así que cualquier techo de más de 1 cm lleva soporte. Súbela a **50 mm**.
  - Además: **Estilo «Árbol Esbelto»** y **«Pendiente máxima» 20°**. Para ver todo esto hay que activar el interruptor **Avanzado**.
  - «No soportar puentes» **no aparece** en la pestaña Soportes de esta versión.
  - Resultado en el organizador: soportes de 307 g → 66 g, y la advertencia de «conflictos de rutas G-code» desapareció.
  - Los suelos inclinados (rampas) **no cuentan como puente**: mejor diseñarlos **macizos por debajo**. El relleno al 15 % gasta menos que los soportes.
  - Al escribir en las casillas de número, usa **Ctrl+A** antes. El triple clic dejó «1050» y «090».
  - **13/12/2026, al imprimirlo:** el «Árbol Esbelto» que quedaba debajo de la plataforma del azúcar y la sal (techo a 40 mm, sobre nervios cada ~42 mm) **se torció y se hizo hilos**. Era tan fino que no aguantó. Como ese techo es un puente corto y por debajo no se ve, la próxima vez imprime esa pieza **sin soportes**, o bloquéalos en esa zona.
  - Ojo: los ajustes de soporte de un .3mf hecho por la línea de comandos **no se cargaron** al abrirlo. Hubo que volver a ponerlos a mano y guardar con Ctrl+S.
- **D3. Gastar menos plástico (13/12/2026, pieza de delante del organizador):** en **Fuerza → Relleno**, densidad **10 %** y patrón **«Rayo»** (Lightning). Bajó de 375 g / 10 h 31 min a **328 g / 9 h 53 min** sin tocar paredes ni capas. Sirve para piezas que no hacen fuerza. Después, con **capas de cubierta superior 4 y «Espesor mínimo de la cubierta superior» 0,8 mm** (hay que cambiar las dos casillas, porque si no el espesor sigue obligando a poner 5 capas) y **sin soportes**, bajó a **286 g / 7 h 29 min**. Se pudo quitar los soportes porque, revisado en el STL, lo único que queda en el aire son los techos de los escalones, apoyados en nervios cada ~33 mm, y eso son puentes cortos.
- **E. Que aguante peso (ganchos, soportes, piezas del coche):** **4 paredes**, relleno **30–40 %** en «giroide» o «cúbico», y orientada como dice el punto 3. Para el coche, **PETG o ASA** y no PLA (el PLA se ablanda al sol, a unos 45 °C).
- **F. Superficie de arriba muy lisa (placas, letreros):** **Planchado → «Superficie superior»**. Tarda más.
- **G. Figuras con detalle:**
  - Perfil **0,12 o 0,16**.
  - Costura **«Alineado atrás»**, para que la marca no quede en la cara.
  - O **altura de capa variable** (adaptativa) para que sea fina solo donde hay detalle.
- **H. Multicolor de verdad (varios colores en la misma pieza):**
  - En Multimaterial, marca **«Purgar en el relleno de objetos»**.
  - Mira en la Vista previa los **cambios de color y los gramos purgados**. Si la basura pasa de la mitad de lo que pesan las piezas, **replantéalo**: imprime un color por placa.
- **I. Muchas piezas pequeñas iguales:** todas en la misma placa, separadas. Mejor que «Por capa» (la opción por defecto).
  - «Secuencia de impresión → Por objeto» imprime una entera y luego la siguiente: si falla una, las demás se salvan. Pero tiene límites de altura, porque el cabezal choca con las piezas ya hechas. *Verificarlo antes de usarlo.*

## Antes de darle a Imprimir (repaso de 30 segundos)
1. **Vista previa**: mira el tiempo, los gramos y los **cambios de color**. Por la noche, ≤ 8–10 h y mejor un solo color.
2. Sube y baja la barra de capas y mira la **primera capa**: que todo toque la cama y que haya borde donde hace falta.
3. Al enviar, comprueba que **cada color del proyecto va a la ranura correcta del ACE** (1 gris, 2 blanco, 3 negro, 4 naranja).
4. Cama **limpia**: agua caliente con jabón de platos, o alcohol isopropílico. Sin tocarla con los dedos.

## Errores de la impresora
- **CODE 11801 «Filamento enredado detectado. ¿Detener impresión?»**: la traducción engaña. En la S1 Max es la **detección de espaguetis por la cámara (IA)**, no la bobina. Ve plástico revuelto, hilos o una pieza despegada.
  Qué hacer: mira la cama. Si una pieza se ha despegado, en el Banco de trabajo usa **Saltar pieza** para esa pieza y pulsa **Reanudar**. Si está todo revuelto, **Detener**. Antes de la siguiente impresión, limpia la cama (agua caliente con jabón de platos, o alcohol isopropílico) y pon borde a las piezas pequeñas.
  Fuente: wiki de Anycubic, `wiki.anycubic.com/en/error-codes/11801-code/s1-max`.
- Los enredos de verdad en el ACE tienen **otros códigos** (11519, 11833, 11842…). Solución: cortar el tramo doblado, dejar la punta recta, recargar y revisar que la bobina gire libre y no tenga vueltas cruzadas.

## Historial
- 11/12/2026, noche: falla una impresión multicolor de madrugada.
- 12/12/2026: impresión de fidgets en negro (BedScraper…plate(01)). Salta el 11801 al 65 % porque **un cono se despegó**. Se salta ese cono y se reanuda. Hay que reimprimir 1 cono con borde.
- 12/12/2026, 11:58: impresa en **blanco** la otra mitad de los fidgets (2 espirales de dentro, 2 bolas, 2 conos de fuera y el cono de dentro que se despegó) junto con la **base del Apple Watch Mac** (3 piezas, con soportes solo ellas). Proyecto: `Listos para imprimir\Fidgets que faltan\Fidgets y base Apple Watch (blanco).3mf`. 0,16 High Quality, 7 h 16 min, 73 g, 0 cambios de color. Al enviar, el aviso verde «la asignación de colores no coincide» salió solo porque el tono del blanco del proyecto no es igual al del ACE: no importa si va a la ranura correcta.

## Envíos a la impresora → app del móvil (14/12/2026)
- Cada vez que se **envía** algo a la impresora, Slicer Next deja una copia del G-code en `%TEMP%\anycubicslicer_model\<día>\<hora>\Metadata\MMDD-HHMM-<nombre>_plate(NN)_<material>_<capa>_<tiempo>.gcode`. Al final del archivo vienen `filament used [g]`, `total filament cost`, `estimated printing time (normal mode)` y `filament_colour`. Solo se guardan los últimos días (desde el 11/12 había copias).
- `envios.py` lee esas copias cada 2 minutos y apunta cada envío en **📦 Impresiones** de la app (⚡, «¿qué tal?»): horas, gramos, coste y la bobina de ese color (gana la que está puesta en el ACE según el Inventario). Así baja sola la bobina en 🧵 Filamentos. Si ese modelo estaba en 💡 Diseños como «por imprimir», pasa a impreso. Varios envíos seguidos del mismo archivo en menos de 1 hora cuentan como uno.
- El resultado (✅ salió bien / ❌ falló) se marca en el móvil con un toque. Si falló a medias, toca la impresión y corrige los gramos.
- Arranca con «Vigilar envios.vbs» (y solo al abrir la Biblioteca 3D). Registro: `biblioteca\envios.log`; lo ya apuntado: `biblioteca\envios_vistos.json` (si borras uno en el móvil, no vuelve). Prueba a mano: `python envios.py una`.
- La impresora en sí habla con la nube de Anycubic (cuenta del usuario, MQTT cifrado; la lista LAN está apagada): leer su estado en directo pediría la contraseña de Anycubic, y eso no se hace.

## Impresora en directo por la red de casa (Modo LAN) → app del móvil (14/12/2026)
- **Qué hace:** `impresora_lan.py` (arranca solo con el PC, en la misma tarea «Impresora3D - envios», y al abrir la Biblioteca 3D) habla con la impresora por la red de casa y escribe en la nube el campo `envivo`: estado, %, tiempo que queda, capa, temperaturas y colores del ACE. El móvil lo enseña arriba en 🖨️ Máquina con «● en directo».
- **Al terminar** marca sola la impresión pendiente más reciente: terminada = ✅, cancelada = ❌.
- **Solo lee.** No manda órdenes a la impresora (ni pausa, ni temperaturas, ni movimientos).
- **Requisito:** en la pantalla de la impresora, Ajustes → Red → **Modo LAN** encendido. Con el Modo LAN la impresora **deja la nube de Anycubic**: la app de Anycubic del móvil no la ve. Para volver: apagar el Modo LAN y volver a vincularla en la app de Anycubic.
- **Ojo con Slicer Next:** con Modo LAN hay que enviarle los trabajos como impresora de red local (LAN), no por la nube. Si da problemas, apagar el Modo LAN y todo vuelve a como estaba; `envios.py` sigue funcionando igual.
- **Python:** usa el Python 3.13 del usuario (`%LOCALAPPDATA%\Programs\Python\Python313`), que tiene `cryptography`. El Python de la Microsoft Store no la tiene.
- **Probar a mano:** `python impresora_lan.py prueba` (40 s, enseña lo que ve, no escribe en la nube). Registro: `biblioteca/impresora_lan.log`.
- **Protocolo:** documentado en `docs/PROTOCOL.md` de github.com/Nino6689/anycubic-lan (puerto 18910 `/info` + `/ctrl` firmado, MQTT TLS 9883).
- Sin Modo LAN el programa no hace nada: mira cada 5 min si aparece la impresora.
