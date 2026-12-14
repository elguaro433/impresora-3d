# Relojes y mecanismos de verdad (investigado el 13/12/2026)

## Dos clases de «reloj impreso»

### 1. Mecanismos 100 % impresos (de mesa)
Tourbillons, escapes, relojes de péndulo, motores. Todo sale de la impresora: engranajes, muelle real impreso, ejes de filamento.
- **Funcionan de verdad**: les das cuerda y hacen tic-tac.
- Los tourbillons y escapes de juguete **andan de 20 segundos a unos minutos** por cada cuerda. Son para ver cómo funciona un reloj por dentro, no para dar la hora.
- Los **relojes de péndulo o de pesas** sí dan la hora durante horas, pero algunos necesitan algo de ferretería: varilla roscada, tornillos o rodamientos. Cada ficha lo dice.
- Algunos (los de shiura: calendario perpetuo, Ginebra, 7 segmentos) llevan **una máquina de cuarzo de reloj de pared** (de 3 a 6 €), y todo lo que se ve moverse es impreso.

### 2. Relojes de pulsera (como el «3d printed Watch» de Printschnitzel)
Se imprime **la caja, la esfera, las agujas, la corona y la correa**. **El «motor» (la máquina o movimiento) se compra**, porque es demasiado pequeño y preciso para imprimirlo. Hay dos tipos:

| Máquina | Qué es | Quién la fabrica | Precio aproximado | Cómo funciona |
|---|---|---|---|---|
| **Miyota 2035 / 2025** | Cuarzo (pila) | Miyota, la marca de máquinas de Citizen (Japón) | 3–10 € | Pila de botón SR626SW, dura unos 3 años. Es la que usan casi todos los relojes impresos (Trolex, Printschnitzel…). |
| **Seiko NH35** | **Automática** (sin pila) | Seiko Instruments (se ensambla en Malasia) | 35–60 € | Se da cuerda sola con el movimiento de la muñeca. Late 6 veces por segundo y tiene 24 rubíes y unas 41 h de reserva de marcha. Es la que usan las cajas «NH35» (como la de ThePrintableWatch de Etsy). |

**Además de la máquina se compran:**
- **El cristal**: el del de Printschnitzel es de 32 × 1 mm, con bisel.
- **La tija (stem)**: la varilla de la corona.
- **La rueda de horas**.
- Con la NH35, normalmente también **la esfera y las agujas** de metal.

Se compra en AliExpress, eBay o tiendas de recambios de relojería (Cousins UK, Esslinger). El autor de Printschnitzel vende el juego completo (enlace en su página de Printables).

**⚠️ Ojo con la boquilla:** las esferas y las agujas de los relojes de pulsera piden **boquilla de 0,2 mm**. La Kobra tiene puesta la de 0,4. Con 0,4 salen la caja y la correa, pero las agujas salen bastas. Para la S1 Max, la más fina con perfil en Slicer Next es la **de 0,25 mm** (no hay perfil de 0,2): esa es la que hay que comprar. La de 0,6 mm de acero endurecido que tienes no sirve para esto: es para piezas grandes y filamentos que desgastan.

**Consejos del de Printschnitzel:**
- Imprímelo en PLA.
- La esfera tiene que quedar exactamente de 0,3 mm de grueso, con capas que sumen 0,3.
- Agranda los agujeros de las agujas con agujas de coser de 0,7 y 1,2 mm.
- El número del nombre del archivo es la medida de tu muñeca, de 140 a 205 mm.

## Cómo se mete la máquina (Trolex, con Miyota 2035; instrucciones de su autor)
1. Mete la máquina en su **soporte impreso** (el anillo de dentro) y encaja la **esfera** encima, a presión.
2. Mete todo en la **caja**, por delante.
3. **Tapa de atrás** a presión. Después, el **anillo separador** encima de la esfera, que sujeta la máquina, y por último el **bisel** (el aro de arriba).
4. **La tija**: métela en la máquina por el agujero de las 3 y sácala un poco, a la posición de poner la hora. **Enrosca la corona impresa** por fuera, deja un poco de holgura para que vuelva a entrar y fíjala con una gota de **pegamento instantáneo**.
5. Con la tija en posición de hora, **mete las agujas a presión con pinzas finas** (primero la hora y luego el minuto, las dos marcando las 12). Es lo más difícil: ten paciencia.
6. Gira la corona y mira que las agujas giran sin rozarse. Empuja la corona hacia dentro y el reloj ya anda.
7. **La correa**: los eslabones se unen con trozos de filamento, que entran justos (empújalos con alicates). La correa rígida se ajusta quitando o poniendo eslabones. Hay otra versión flexible, de TPU.

**Consejos del autor y de la gente:**
- Compró **5 máquinas por unas 9 libras** en AliExpress.
- Para que dure, mejor **comprar las agujas**: las impresas son lo más frágil, y la de los segundos sale demasiado fina incluso con boquilla de 0,2.
- La esfera de dos colores lleva una pausa para cambiar el filamento en la capa 14. Uno que la hizo con boquilla de 0,4 tuvo que mover esa pausa a la capa de arriba.
- Ese mismo puso encima un cristal de 32 mm, haciendo un rebaje en el bisel.
- **Herramientas**: un kit barato de relojero (pinzas finas, empujador de agujas, abridor de tapas), unos 10 €. La pila es una **SR626SW**.

## Ya en la Biblioteca 3D (colección «⚙️ Mecanismos»)
Bajados de Thingiverse (el programa los baja solo):
- **Relojes y tourbillons**: reloj con escape de áncora y reloj de pulsera con tourbillon (los dos de TheGoofy), Flying Tourbillon 1.5 (el original del que viste en MakerWorld), Triaxial Tourbillon, TT Furious, Clockwork Heart, relojes de A26, reloj de péndulo de Steve Peterson, Triaxial Numechron, reloj de fases de la luna, reloj totalmente impreso, calendarios perpetuos, Ginebra y 7 segmentos de shiura, Clockwerk.
- **Motores**: V8 LS3 de Camaro, bóxer de Subaru, Wankel del RX7, V8 Ford Flathead, radiales de 5 y 7 cilindros, motor a reacción de GE, turbohélice, Stirling, Toyota 22RE, motores a reacción.
- **Transmisiones**: diferencial Toyota, diferencial esférico, diferencial hipoide motorizado, planetaria 160:1, harmonic drive, caja de tornillo sin fin en corte, caja de 4 marchas con palanca en H, Torsen, caja de 5 marchas, cambio automático.
- **Otros**: planetario mecánico, calculadora Curta, mecanismo de Anticitera y Brabeast (andador tipo Strandbeest).

## Para bajar de MakerWorld (hace falta tu cuenta: Descargar → .3mf → «📥 Meter modelo»)
MakerWorld no deja bajar sin iniciar sesión, así que estos los bajas tú. Abajo, cuántas veces se ha bajado cada uno, para que se vea cuáles gustan más.

**Relojes de pulsera que funcionan**
- Trolex, con Miyota 2035 (3,7 mil): https://makerworld.com/es/models/463323
- Eclipsar, automático, con máquina **Miyota 8215** (automática, ~30–45 €), agujas de metal y cristal comprados: https://makerworld.com/es/models/2111172
- DIY Watch, caja y correa para Miyota 2035: https://makerworld.com/es/models/2991511
- Maker Watch (5 mil). Mira en su página qué máquina lleva. Está pensado para boquillas de 0,2 mm: https://makerworld.com/es/models/3538797

**Cajas para la Seiko NH35, gratis (como la de Etsy de 7,57 €)**
- Reloj negro de 40 mm, hecho para la NH35A (PLA mate, boquilla 0,2 y capas de 0,06): https://makerworld.com/es/models/2441472
- Kredd vintage de 38 mm, para VH31 o Miyota 2035 (la versión para NH35 está en camino). Lleva cristal de 30 × 1 mm y esfera de 28,5 mm: https://makerworld.com/es/models/3653182
- Soporte para meter la VH31 o la Miyota 2115 en cajas NH35 (Printables): https://www.printables.com/model/1182656
- La de Etsy (ThePrintableWatch, 7,57 €) es de pago. Si la quieres, cómprala tú en Etsy: luego la meto en la biblioteca.

**Tourbillons y escapes**
- Tourbillon totalmente impreso, de AndyMB (13,6 mil): https://makerworld.com/es/models/1700173
- Tourbillon volador 1.5 SOF, el que viste (3,4 mil): https://makerworld.com/es/models/887819
- Tourbillon 100 % impreso, sin piezas compradas (9,5 mil, unos 60 s por cuerda): https://makerworld.com/es/models/1402465
- TT Furious Tourbillon (15 mil): https://makerworld.com/es/models/13297
- Tourbillon de escritorio (3,7 mil): https://makerworld.com/es/models/2029724
- Escape suizo con muelle (4,8 mil): https://makerworld.com/es/models/955901
- Escape Graham totalmente impreso: https://makerworld.com/es/models/3558396
- Escape remontoir de gravedad: https://makerworld.com/es/models/2741715
- Reloj mecánico de péndulo con escape de áncora de golpe muerto (necesita una varilla roscada de 1 m): https://makerworld.com/es/models/1242934

**Motores**
- Motor Wankel a mano (16,5 mil): https://makerworld.com/es/models/690541
- Motor Wankel motorizado (11 mil): https://makerworld.com/es/models/701074
- Motor de 4 tiempos funcional: https://makerworld.com/es/models/677564
- V8 LS biturbo a escala 1/6 (8,9 mil): https://makerworld.com/es/models/1554758
- V12 biturbo a escala 1/6: https://makerworld.com/es/models/2834453
- Motor radial que sale montado (9 mil): https://makerworld.com/es/models/728834
- Motor radial de 9 cilindros: https://makerworld.com/es/models/602331
- Turbohélice de tres ejes: https://makerworld.com/es/models/1845690
- Turbofán de bajo bypass de CATIAV5FTW (10 mil): https://makerworld.com/es/models/744985
- Turbofán Trent 900: https://makerworld.com/es/models/1461584

**Engranajes**
- Reductora de 262.144:1: https://makerworld.com/es/models/921295
- Caja de 3 marchas con marcha atrás: https://makerworld.com/es/models/71162
- Reductora planetaria modular: https://makerworld.com/es/models/1236996
- Planetario mecánico preciso (lleva rodamientos de agujas): https://makerworld.com/es/models/2716694
- Sistema solar con un 99,9 % de precisión: https://makerworld.com/es/models/2436738

## Tendencias de MakerWorld (13/12/2026), pendientes de bajar
Regalo de tarjeta termoformado/adorno (3742684) · Martillo espiral fidget (3758988) · Llavero 5 en 1 con NFC (3768202) · Rodillo para cola de carpintero (3775967) · Cascanueces de punto navideño (3765591) · Caja organizadora parametrizable (3785872) · Pinza para rollos de papel de regalo (3764006) · Pirámides para pintores (3750491) · Farol navideño de bosque con LED (3783861) · Caimán articulado flexi (3768047) · Conejo flexi (3775912) · Pinzas mariposa para plantas (3779747) · Teclado Clickeez serie 3 (3763099) · Soporte de mando PS5 (3796027) · Reno de jengibre grande (3787370) · Porta bálsamos de labios (3775989)
