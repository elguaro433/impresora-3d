# Entender los archivos de un modelo: nombre en castellano, para qué es cada pieza
# (principal, imprime 2 veces, otra versión, repuesto, ya montado) y si hay versiones repetidas.
import re

PALABRAS = {
    'can': 'lata', 'cans': 'latas', 'holder': 'soporte', 'shelf': 'estante', 'support': 'soporte', 'supports': 'soportes',
    'wall': 'pared', 'walls': 'paredes', 'stop': 'tope', 'base': 'base', 'lid': 'tapa', 'cover': 'tapa', 'cap': 'tapón',
    'box': 'caja', 'case': 'caja', 'container': 'caja', 'body': 'cuerpo', 'head': 'cabeza', 'arm': 'brazo', 'arms': 'brazos',
    'leg': 'pata', 'legs': 'patas', 'foot': 'pie', 'feet': 'pies', 'hand': 'mano', 'tail': 'cola', 'wing': 'ala', 'wings': 'alas',
    'eye': 'ojo', 'eyes': 'ojos', 'ear': 'oreja', 'ears': 'orejas', 'nose': 'nariz', 'mouth': 'boca', 'jaw': 'mandíbula',
    'wheel': 'rueda', 'wheels': 'ruedas', 'axle': 'eje', 'shaft': 'eje', 'gear': 'engranaje', 'gears': 'engranajes',
    'spring': 'muelle', 'pin': 'pasador', 'pins': 'pasadores', 'screw': 'tornillo', 'screws': 'tornillos', 'bolt': 'tornillo',
    'nut': 'tuerca', 'nuts': 'tuercas', 'washer': 'arandela', 'hinge': 'bisagra', 'clip': 'pinza', 'clips': 'pinzas',
    'hook': 'gancho', 'hooks': 'ganchos', 'handle': 'asa', 'knob': 'pomo', 'button': 'botón', 'lever': 'palanca',
    'door': 'puerta', 'roof': 'tejado', 'window': 'ventana', 'windows': 'ventanas', 'floor': 'suelo', 'frame': 'marco',
    'plate': 'placa', 'ring': 'anillo', 'tube': 'tubo', 'pipe': 'tubo', 'rail': 'raíl', 'track': 'pista', 'ramp': 'rampa',
    'drawer': 'cajón', 'drawers': 'cajones', 'tray': 'bandeja', 'insert': 'inserto', 'divider': 'separador',
    'bracket': 'escuadra', 'mount': 'soporte', 'stand': 'soporte', 'clamp': 'mordaza', 'jaw': 'mordaza',
    'blade': 'hoja', 'tip': 'punta', 'spool': 'bobina', 'nozzle': 'boquilla', 'fan': 'ventilador', 'duct': 'conducto',
    'lamp': 'lámpara', 'shade': 'pantalla', 'light': 'luz', 'vase': 'jarrón', 'pot': 'maceta', 'planter': 'maceta',
    'saucer': 'plato', 'bowl': 'cuenco', 'cup': 'vaso', 'bottle': 'botella', 'opener': 'abridor',
    'chimney': 'chimenea', 'cargo': 'carga', 'bridge': 'puente', 'deck': 'cubierta', 'hull': 'casco', 'boat': 'barco',
    'helmet': 'casco', 'mask': 'máscara', 'visor': 'visera', 'chest': 'pecho', 'back': 'espalda', 'shoulder': 'hombro',
    'torso': 'torso', 'neck': 'cuello', 'skull': 'calavera', 'spine': 'columna', 'rib': 'costilla', 'ribs': 'costillas',
    'piece': 'pieza', 'pieces': 'piezas', 'part': 'pieza', 'parts': 'piezas', 'set': 'juego', 'kit': 'kit',
    'key': 'llave', 'keychain': 'llavero', 'card': 'tarjeta', 'name': 'nombre', 'text': 'texto', 'logo': 'logo',
    'mold': 'molde', 'mould': 'molde', 'stamp': 'sello', 'cutter': 'cortador', 'tool': 'herramienta', 'tools': 'herramientas',
    'phone': 'móvil', 'cable': 'cable', 'cables': 'cables', 'battery': 'pila', 'batteries': 'pilas', 'board': 'tablero',
    'piece_holder': 'soporte', 'puzzle': 'puzle', 'dice': 'dado', 'king': 'rey', 'queen': 'reina', 'bishop': 'alfil',
    'knight': 'caballo', 'rook': 'torre', 'pawn': 'peón', 'tower': 'torre', 'house': 'casa', 'stairs': 'escalera',
    'blank': 'en blanco', 'fixture': 'sujeción', 'turntable': 'plato giratorio', 'beam': 'barra', 'flashlight': 'linterna',
    'smartphone': 'móvil', 'locking': 'de cierre', 'sliding': 'deslizante', 'set-screw': 'tornillo', 'gunwale': 'borda',
    'doorframe': 'marco de puerta', 'stern': 'popa', 'starboard': 'estribor', 'port': 'babor', 'boot': 'bota',
    'pen': 'boli', 'pencil': 'lápiz', 'brush': 'pincel', 'spiral': 'espiral', 'lockcap': 'tapón', 'turncap': 'tapón giratorio',
    # Más palabras (07/12), sacadas de los nombres de archivo más repetidos de la biblioteca
    'module': 'módulo', 'modules': 'módulos', 'connector': 'conector', 'connectors': 'conectores', 'adapter': 'adaptador',
    'panel': 'panel', 'panels': 'paneles', 'ball': 'bola', 'balls': 'bolas', 'bearing': 'rodamiento', 'bearings': 'rodamientos',
    'dragon': 'dragón', 'skeleton': 'esqueleto', 'bone': 'hueso', 'bones': 'huesos', 'cat': 'gato', 'dog': 'perro',
    'hole': 'agujero', 'holes': 'agujeros', 'corner': 'esquina', 'corners': 'esquinas', 'cornerpart': 'esquina',
    'end': 'extremo', 'drawer': 'cajón', 'label': 'etiqueta', 'labels': 'etiquetas', 'cage': 'jaula', 'egg': 'huevo',
    'spacer': 'separador', 'spacers': 'separadores', 'symbol': 'símbolo', 'symbols': 'símbolos', 'stencil': 'plantilla',
    'magnet': 'imán', 'magnets': 'imanes', 'number': 'número', 'numbers': 'números', 'bin': 'caja', 'bins': 'cajas',
    'armor': 'armadura', 'grip': 'empuñadura', 'slider': 'corredera', 'turret': 'torreta', 'loop': 'anilla', 'ghost': 'fantasma',
    'core': 'núcleo', 'rack': 'estante', 'lock': 'cierre', 'rod': 'varilla', 'rods': 'varillas', 'peg': 'clavija', 'pegs': 'clavijas',
    'carabiner': 'mosquetón', 'refrigerator': 'nevera', 'fridge': 'nevera', 'link': 'eslabón', 'links': 'eslabones', 'plug': 'tapón',
    'shell': 'carcasa', 'feeder': 'comedero', 'hose': 'manguera', 'daisy': 'margarita', 'band': 'banda', 'castle': 'castillo',
    'riser': 'elevador', 'stack': 'pila', 'tree': 'árbol', 'trees': 'árboles', 'trunk': 'tronco', 'flower': 'flor', 'flowers': 'flores',
    'leaf': 'hoja', 'leaves': 'hojas', 'star': 'estrella', 'heart': 'corazón', 'moon': 'luna', 'sun': 'sol', 'cloud': 'nube',
    'snowflake': 'copo de nieve', 'ornament': 'adorno', 'pumpkin': 'calabaza', 'bat': 'murciélago', 'spider': 'araña',
    'fish': 'pez', 'bird': 'pájaro', 'octopus': 'pulpo', 'turtle': 'tortuga', 'frog': 'rana', 'bunny': 'conejo', 'rabbit': 'conejo',
    'horse': 'caballo', 'tooth': 'diente', 'teeth': 'dientes', 'horn': 'cuerno', 'horns': 'cuernos', 'claw': 'garra', 'claws': 'garras',
    'finger': 'dedo', 'fingers': 'dedos', 'thumb': 'pulgar', 'hip': 'cadera', 'hips': 'caderas', 'knee': 'rodilla', 'elbow': 'codo',
    'wrist': 'muñeca', 'ankle': 'tobillo', 'pelvis': 'pelvis', 'thigh': 'muslo', 'shin': 'espinilla', 'forearm': 'antebrazo',
    'upperarm': 'brazo', 'joint': 'articulación', 'joints': 'articulaciones', 'segment': 'segmento', 'segments': 'segmentos',
    'sword': 'espada', 'hilt': 'empuñadura', 'guard': 'guarda', 'pommel': 'pomo', 'sheath': 'funda', 'scabbard': 'vaina',
    'barrel': 'cañón', 'trigger': 'gatillo', 'magazine': 'cargador', 'mag': 'cargador', 'stock': 'culata', 'scope': 'mira',
    'drum': 'tambor', 'cylinder': 'cilindro', 'hammer': 'martillo', 'slide': 'corredera', 'wire': 'cable', 'switch': 'interruptor',
    'led': 'LED', 'bulb': 'bombilla', 'socket': 'casquillo', 'stem': 'tallo', 'stems': 'tallos', 'mushroom': 'seta',
    'gnome': 'gnomo', 'beard': 'barba', 'hat': 'sombrero', 'face': 'cara', 'hair': 'pelo', 'tag': 'etiqueta', 'tags': 'etiquetas',
    'bracelet': 'pulsera', 'earring': 'pendiente', 'earrings': 'pendientes', 'pendant': 'colgante', 'necklace': 'collar', 'charm': 'colgante',
    'letter': 'letra', 'letters': 'letras', 'sign': 'cartel', 'plaque': 'placa', 'trophy': 'trofeo', 'coin': 'moneda', 'coins': 'monedas',
    'token': 'ficha', 'tokens': 'fichas', 'disc': 'disco', 'discs': 'discos', 'disk': 'disco', 'grid': 'rejilla', 'tile': 'loseta', 'tiles': 'losetas',
    'wheelbase': 'chasis', 'chassis': 'chasis', 'motor': 'motor', 'servo': 'servo', 'propeller': 'hélice', 'blade': 'pala',
    'blades': 'palas', 'nacelle': 'góndola', 'rotor': 'rotor', 'pulley': 'polea', 'belt': 'correa', 'idler': 'tensor', 'carriage': 'carro',
    'extruder': 'extrusor', 'hotend': 'fusor', 'bed': 'cama', 'filament': 'filamento', 'guide': 'guía', 'dryer': 'secadora',
    'funnel': 'embudo', 'scoop': 'cazo', 'spoon': 'cuchara', 'fork': 'tenedor', 'knife': 'cuchillo', 'jar': 'tarro', 'bag': 'bolsa',
    'shelf': 'estante', 'shelves': 'estantes', 'bracket': 'escuadra', 'brackets': 'escuadras', 'pole': 'mástil', 'stake': 'piqueta',
    'pipeline': 'tubería', 'bottom': 'fondo', 'cupholder': 'portavasos', 'holders': 'soportes', 'crate': 'caja', 'beer': 'cerveza',
    'keyring': 'llavero', 'whistle': 'silbato', 'mask': 'máscara', 'helm': 'casco', 'eyepiece': 'ocular', 'lens': 'lente', 'lenses': 'lentes',
    'cheek': 'mejilla', 'chin': 'barbilla', 'forehead': 'frente', 'brow': 'ceja', 'visor': 'visera', 'antenna': 'antena', 'vent': 'rejilla',
    'cartridge': 'cartucho', 'pocket': 'bolsillo', 'slot': 'ranura', 'slots': 'ranuras', 'pan': 'sartén', 'lid': 'tapa', 'lids': 'tapas',
    'gearbox': 'caja de cambios', 'axis': 'eje', 'nozzle': 'boquilla', 'clamp': 'sargento', 'vice': 'tornillo de banco', 'vise': 'tornillo de banco',
    'hanger': 'colgador', 'organizer': 'organizador', 'organiser': 'organizador', 'dispenser': 'dispensador', 'cutter': 'cortador',
    'drawerframe': 'marco de cajones', 'housing': 'carcasa', 'enclosure': 'caja', 'stopper': 'tope', 'knob': 'pomo', 'dial': 'rueda',
    'dials': 'ruedas', 'pointer': 'aguja', 'hand': 'mano', 'hands': 'manos', 'clock': 'reloj', 'pendulum': 'péndulo', 'weight': 'pesa',
    'weights': 'pesas', 'escapement': 'escape', 'ratchet': 'trinquete', 'pawl': 'trinquete', 'sprocket': 'piñón', 'pinion': 'piñón',
    'chain': 'cadena', 'track': 'oruga', 'tracks': 'orugas', 'bucket': 'cazo', 'boom': 'pluma', 'cab': 'cabina', 'cabin': 'cabina',
    'trailer': 'remolque', 'truck': 'camión', 'car': 'coche', 'rocket': 'cohete', 'engine': 'motor', 'engines': 'motores',
    'nosecone': 'punta', 'fin': 'aleta', 'fins': 'aletas', 'stage': 'etapa', 'tank': 'depósito', 'reservoir': 'depósito', 'cup': 'vaso',
    'netpot': 'maceta de red', 'tower': 'torre', 'dome': 'cúpula', 'wall': 'pared', 'gate': 'puerta', 'bridge': 'puente', 'fence': 'valla',
    'column': 'columna', 'pillar': 'columna', 'stair': 'escalera', 'staircase': 'escalera', 'ladder': 'escalera', 'arch': 'arco',
    'rock': 'roca', 'rocks': 'rocas', 'bush': 'arbusto', 'bushes': 'arbustos', 'grass': 'hierba', 'water': 'agua', 'lantern': 'farol',
    'candle': 'vela', 'tealight': 'vela de té', 'globe': 'globo', 'ringholder': 'portaanillos', 'washer': 'arandela', 'insert': 'inserto',
    'inserts': 'insertos', 'plate': 'placa', 'plates': 'placas', 'mount': 'soporte', 'mounts': 'soportes', 'foot': 'pie', 'pad': 'almohadilla',
    'pads': 'almohadillas', 'stand': 'soporte', 'clip': 'pinza', 'buckle': 'hebilla', 'strap': 'correa', 'case': 'funda',
}
# Palabras que no dicen qué pieza es (marcas, programas, etc.): se quitan del nombre en castellano
IGNORAR = {'gridfinity', 'bambu', 'bambulab', 'prusa', 'studio', 'pla', 'petg', 'printable', 'modded', 'remix', 'remixed', 'rev', 'stl',
           'final', 'print', 'printed', 'ready', 'file', 'files', 'copy', 'export', 'body1', 'mesh', 'object', 'merged', 'fixed', 'repaired',
           'modular', 'configurable', 'custom', 'standard', 'basic', 'classic', 'normal', 'default', 'original', 'version', 'updated', 'new',
           'in', 'on', 'to', 'by', 'you', 'need', 'all', 'one', 'only', 'is', 'my', 'it', 'this', 'with_', 'mk', 'mk3', 'mk4', 'mini', 'pro',
           'single', 'color', 'colour', 'with', 'without', 'no', 'non', 'multicolor', 'multicolour', 'ams', 'mmu', 'plated', 'plating', 'gen', 'gen2', 'gen.', 'way'}
POSICION = {
    'lower': 'de abajo', 'bottom': 'de abajo', 'upper': 'de arriba', 'top': 'de arriba', 'middle': 'del medio', 'center': 'del centro',
    'centre': 'del centro', 'front': 'de delante', 'rear': 'de detrás', 'left': 'izquierda', 'right': 'derecha',
    'inner': 'de dentro', 'outer': 'de fuera', 'inside': 'de dentro', 'outside': 'de fuera', 'side': 'lateral',
    'small': 'pequeña', 'large': 'grande', 'big': 'grande', 'tall': 'alta', 'short': 'corta', 'wide': 'ancha',
    'medium': 'mediana', 'long': 'larga', 'slim': 'fina', 'flat': 'plana', 'straight': 'recta', 'curved': 'curva', 'round': 'redonda',
    'square': 'cuadrada', 'hollow': 'hueca', 'solid': 'maciza', 'mirrored': 'simétrica', 'mirror': 'simétrica', 'empty': 'vacía',
    'loose': 'holgada', 'tight': 'ajustada', 'smooth': 'lisa', 'textured': 'con textura', 'open': 'abierta', 'closed': 'cerrada',
    'white': 'blanca', 'black': 'negra', 'red': 'roja', 'green': 'verde', 'blue': 'azul', 'yellow': 'amarilla', 'orange': 'naranja',
    'pink': 'rosa', 'purple': 'morada', 'grey': 'gris', 'gray': 'gris', 'brown': 'marrón', 'gold': 'dorada', 'silver': 'plateada',
    'stackable': 'apilable', 'labelled': 'con etiqueta', 'labeled': 'con etiqueta', 'magnetic': 'magnética', 'blank': 'en blanco',
    'upside': None, 'down': 'abajo', 'up': 'arriba', 'l': 'izquierda', 'r': 'derecha',
    'thin': 'fina', 'thick': 'gruesa', 'full': 'entera', 'half': 'mitad', 'single': 'suelta', 'double': 'doble',
    'built': 'montado', 'assembled': 'montado', 'support': None,
}
# Más palabras (18/12), sacadas de las que seguían en inglés en los nombres de la biblioteca
PALABRAS.update({
    'type': 'tipo', 'size': 'tamaño', 'extender': 'alargador', 'gun': 'pistola', 'desk': 'escritorio', 'digit': 'cifra', 'temp': 'temperatura',
    'assembly': 'conjunto', 'modifier': 'modificador', 'layer': 'capa', 'crank': 'manivela', 'boxes': 'cajas', 'dividers': 'separadores',
    'thread': 'rosca', 'threads': 'roscas', 'gap': 'hueco', 'glass': 'cristal', 'branch': 'rama', 'angle': 'ángulo', 'storage': 'almacenaje',
    'ornament': 'adorno', 'ornaments': 'adornos', 'rings': 'anillos', 'block': 'bloque', 'blocks': 'bloques', 'counterweight': 'contrapeso',
    'demon': 'demonio', 'hub': 'buje', 'inch': 'pulgada', 'stone': 'piedra', 'bar': 'barra', 'input': 'entrada', 'output': 'salida',
    'steering': 'dirección', 'diamond': 'diamante', 'cam': 'leva', 'camshaft': 'árbol de levas', 'tensioner': 'tensor', 'electronics': 'electrónica',
    'latch': 'pestillo', 'anchor': 'áncora', 'cube': 'cubo', 'honey': 'miel', 'comb': 'panal', 'honeycomb': 'panal', 'shoe': 'zapato', 'blower': 'soplador',
    'slots': 'ranuras', 'ballhead': 'rótula', 'arrow': 'flecha', 'spaces': 'huecos', 'hour': 'hora', 'hours': 'horas', 'minute': 'minuto',
    'minutes': 'minutos', 'second': 'segundo', 'seconds': 'segundos', 'steel': 'acero', 'clasp': 'cierre', 'quarter': 'cuarto', 'fiber': 'fibra',
    'examples': 'ejemplos', 'width': 'ancho', 'height': 'alto', 'depth': 'fondo', 'diameter': 'diámetro', 'chuck': 'mandril', 'plant': 'planta',
    'plants': 'plantas', 'planting': 'plantación', 'compartment': 'compartimento', 'compartments': 'compartimentos', 'details': 'detalles', 'detail': 'detalle',
    'opening': 'abertura', 'edition': 'edición', 'lip': 'labio', 'planet': 'planeta', 'air': 'aire', 'snow': 'nieve', 'mechanic': 'mecánico',
    'collets': 'pinzas', 'things': 'cosas', 'pyramid': 'pirámide', 'tripod': 'trípode', 'balance': 'balanza', 'flaps': 'aletas', 'flap': 'aleta',
    'sleeve': 'funda', 'tabs': 'pestañas', 'tab': 'pestaña', 'covers': 'tapas', 'rose': 'rosa', 'knurl': 'moleteado', 'power': 'corriente',
    'endcap': 'tapa del extremo', 'wires': 'cables', 'wire': 'cable', 'scale': 'escala', 'spikes': 'pinchos', 'degrees': 'grados', 'deg': 'grados', 'degree': 'grados',
    'brake': 'freno', 'suspension': 'suspensión', 'prototype': 'prototipo', 'puck': 'disco', 'army': 'ejército', 'lead': 'guía', 'retainer': 'retén',
    'ship': 'barco', 'clearance': 'holgura', 'tolerance': 'holgura', 'tol': 'holgura', 'template': 'plantilla', 'display': 'expositor', 'starter': 'arranque', 'pump': 'bomba',
    'pivot': 'pivote', 'backplate': 'placa trasera', 'triangle': 'triángulo', 'row': 'fila', 'rows': 'filas', 'option': 'opción', 'camera': 'cámara',
    'connection': 'conexión', 'hemisphere': 'hemisferio', 'section': 'sección', 'sections': 'secciones', 'headset': 'cascos', 'coupling': 'acople',
    'coupler': 'acople', 'buildings': 'edificios', 'building': 'edificio', 'picks': 'púas', 'fist': 'puño', 'accessory': 'accesorio', 'accessories': 'accesorios',
    'brace': 'refuerzo', 'code': 'código', 'bevel': 'bisel', 'belly': 'barriga', 'platform': 'plataforma', 'sock': 'calcetín', 'inlay': 'incrustación',
    'inset': 'incrustación', 'cross': 'cruz', 'ridges': 'crestas', 'locks': 'cierres', 'straps': 'correas', 'torch': 'antorcha', 'carrier': 'portador',
    'receiver': 'receptor', 'drain': 'desagüe', 'deer': 'ciervo', 'mouse': 'ratón', 'maze': 'laberinto', 'oil': 'aceite', 'worm': 'tornillo sin fin',
    'strips': 'tiras', 'strip': 'tira', 'reel': 'carrete', 'mattress': 'colchón', 'header': 'cabecera', 'roller': 'rodillo', 'rollers': 'rodillos',
    'emperor': 'emperador', 'train': 'tren', 'casing': 'carcasa', 'cutouts': 'recortes', 'filter': 'filtro', 'palm': 'palma', 'chair': 'silla',
    'cockpit': 'cabina', 'design': 'diseño', 'attachment': 'accesorio', 'attachement': 'accesorio', 'teeth': 'dientes', 'tooth': 'diente',
    'switch': 'interruptor', 'swtich': 'interruptor', 'vending': 'venta', 'bat': 'murciélago', 'witch': 'bruja', 'elf': 'elfo', 'stocking': 'calcetín',
    'candle': 'vela', 'flower': 'flor', 'leaf': 'hoja', 'leaves': 'hojas', 'spice': 'especias', 'paper': 'papel', 'book': 'libro', 'sign': 'cartel',
    'letter': 'letra', 'letters': 'letras', 'number': 'número', 'numbers': 'números', 'coin': 'moneda', 'coins': 'monedas', 'water': 'agua', 'motor': 'motor',
    'min': 'minutos', 'clockhand': 'aguja', 'lobe': 'leva', 'test': 'prueba', 'container': 'recipiente', 'dowel': 'espiga', 'leds': 'LED', 'colors': 'colores',
    'sides': 'lados', 'sample': 'muestra', 'offset': 'desvío', 'seat': 'asiento', 'intake': 'admisión', 'exhuast': 'escape', 'exhaust': 'escape',
    'sensor': 'sensor', 'ventilator': 'ventilador', 'exit': 'salida', 'chute': 'rampa', 'results': 'resultados', 'scrubber': 'depurador', 'mountain': 'montaña',
    'turns': 'vueltas', 'hose': 'manguera', 'valve': 'válvula', 'barrel': 'cañón', 'trigger': 'gatillo', 'magazine': 'cargador', 'grip': 'empuñadura',
})
POSICION.update({
    'main': 'principal', 'hyperbolic': 'hiperbólica', 'ancient': 'anciano', 'adult': 'adulto', 'young': 'joven', 'presupported': 'con soportes', 'supported': 'con soportes',
    'split': 'partida', 'multi': 'múltiple', 'spur': 'de dientes rectos', 'cut': 'cortada', 'dual': 'doble', 'male': 'macho', 'female': 'hembra',
    'rounded': 'redondeada', 'old': 'antigua', 'plain': 'lisa', 'mid': 'del medio', 'metric': 'métrica', 'complete': 'completa', 'dark': 'oscura',
    'realistic': 'realista', 'two': 'dos', 'brim': 'con borde', 'smaller': 'más pequeña', 'larger': 'más grande', 'bigger': 'más grande', 'regular': 'normal',
    'strong': 'reforzada', 'stronger': 'más reforzada', 'sided': 'de lado', 'fore': 'de delante', 'nolabel': 'sin etiqueta', 'notext': 'sin texto',
    'longer': 'más larga', 'shorter': 'más corta', 'wider': 'más ancha', 'thicker': 'más gruesa', 'thinner': 'más fina', 'threaded': 'con rosca',
    'optional': 'opcional', 'flying': 'volando', 'retaining': 'de sujeción', 'tightening': 'de apriete', 'extended': 'alargada', 'push': 'de empuje',
    'legacy': 'versión antigua', 'winding': 'de cuerda', 'connecting': 'de unión', 'knurled': 'moleteada', 'flatbottom': 'con base plana',
    'reversing': 'de inversión', 'std': 'normal', 'embossed': 'en relieve', 'engraved': 'grabada', 'heavy': 'resistente', 'ribbed': 'con nervios',
    'external': 'exterior', 'internal': 'interior', 'angry': 'enfadado', 'mixed': 'variada', 'mix': 'variada', 'stacking': 'apilable', 'adjustable': 'ajustable',
    'adjusted': 'ajustada', 'english': 'en inglés', 'various': 'varias', 'swivel': 'giratoria', 'rotating': 'giratoria', 'mounting': 'de montaje',
    'easy': 'fácil', 'electric': 'eléctrica', 'third': 'tercera', 'hanging': 'colgante', 'minor': 'menor', 'structural': 'estructural', 'chamfered': 'achaflanada',
    'rescaled': 'reescalada', 'improved': 'mejorada', 'broken': 'rota', 'stiff': 'rígida', 'sturdier': 'más resistente', 'sticky': 'adhesiva', 'quick': 'rápida',
    'clean': 'limpia', 'breakable': 'para romper', 'landscape': 'apaisada', 'separate': 'aparte', 'articulated': 'articulada', 'smart': 'inteligente',
    'pointy': 'puntiaguda', 'customized': 'a medida', 'charging': 'de carga', 'general': 'general', 'sideways': 'de lado', 'max': 'máxima',
    'painted': 'pintada', 'low': 'baja', 'high': 'alta', 'simple': 'sencilla', 'decorative': 'decorativa', 'hidden': 'oculta', 'removable': 'extraíble', 'foldable': 'plegable', 'folding': 'plegable', 'happy': 'contento', 'sad': 'triste',
})
IGNORAR |= {'airpod', 'airpods', 'airtag', 'airtags', 'zml', 'iles', 'scaled', 'remesh', 'remeshed', 'flowalistik', 'thewhatbrandsg', 'buildfintiy', 'domestika', 'fdm', 'fdmfriendly', 'fix', 'update', 'revision',
            'mode', 'place', 'fit', 'non', 'stp', 'meshed', 'sanitized', 'these', 'them', 'out', 'more', 'due', 'false', 'plaplus', 'raw', 'plainly', 'pcs', 'bambustudio'}
VERSION = re.compile(r'^(v\d+(\.\d+)?|(version|ver|alt|alternative|alternate|option|variant|sample|example|style|type|design|model)\d*|remix|fixed|updated|new|old|'
                     r'small|medium|large|big|mini|tall|short|wide|easy|hard|thin|thick|\d+(\.\d+)?mm|\d+%|nosupports?|netfabbed|fixed|repaired|brim|'
                     r'supported|support|supports|no|with|without|loose|tight|tolerance|test|solid|manual|decimated\w*|hollow|lowpoly|highpoly|hires|lowres)$', re.I)
TODOJUNTO = re.compile(r'\b(set|full|all|complete|final|assembled|assembly|whole|plate|city)\b', re.I)
MOLDE = re.compile(r'\b(mold|mould|molde)s?\b', re.I)
MULTIPARTE = re.compile(r'multi ?part|multipart', re.I)
SPLIT = re.compile(r'\b(split|cut)\b', re.I)
CAD = re.compile(r'\.(step|stp)$', re.I)   # archivos para editar en CAD: si hay STL, no hacen falta
REPUESTO = re.compile(r'\b(spare|extra|replacement)\b', re.I)
VECES = re.compile(r'(?:\b[x×]\s?(\d+)\b|\b(\d+)\s?[x×]\b|\b(\d+)\s?(?:pcs|pieces|stk)\b)', re.I)

import functools
@functools.lru_cache(maxsize=None)
def _palabras(nombre):
    n = re.sub(r'\.(stl|3mf|obj|step|stp)$', '', nombre, flags=re.I)
    n = re.sub(r'\+Model from @.*$', '', n)
    n = re.sub(r'\s+-\s+[\w.]+\.com$', '', n.replace('_', ' '), flags=re.I)
    n = re.sub(r'([a-z])([A-Z])', r'\1 \2', n)         # CamelCase → Camel Case
    return tuple(w for w in re.split(r'[\s\-]+', n) if w)

def palabras(nombre): return list(_palabras(nombre))

UNIONES = {'no': 'sin', 'without': 'sin', 'wo': 'sin', 'with': 'con', 'w': 'con', 'for': 'para'}

def castellano(nombre, titulo_modelo=''):
    """«Can_Holder_Shelf_lower_front.stl» → «Estante de soporte de lata (de abajo, de delante)»."""
    ws = []
    nombre = re.sub(r'(?i)(air)[_ ]?(pod|tag)', r'\1\2', re.sub(r'(?i)rocket[_ ]?ship', 'rocket', nombre)).replace('AirPod', 'airpod').replace('AirTag', 'airtag')
    nombre = re.sub(r'(?i)((?:min|minute|hour|second|date|week|month|24h)[-_ ]?)hand(?![a-z])', r'\1clockhand', nombre)   # aguja de reloj, no mano
    for w in palabras(nombre):   # «gear1», «Gear.2», «(Non», «small&smooth» → palabras sueltas, si se conocen
        for t in re.split(r'[()\[\]&,+]+', w):
            m = re.fullmatch(r'(\d*)([A-Za-z]{3,})[.#]?(\d*)', t)
            if m and (m.group(1) or m.group(3)) and (m.group(2).lower() in PALABRAS or m.group(2).lower() in POSICION):
                ws += [g for g in m.groups() if g]
            elif t: ws.append(t)
    quitar = set(w.lower() for w in palabras(titulo_modelo)) if titulo_modelo else set()
    nombres, pos, otros, sabidas = [], [], [], 0
    saltar = 0
    for i, w in enumerate(ws):
        l = w.lower()
        if saltar: saltar -= 1; sabidas += 1; continue
        # «no threads» → (sin roscas), «with lid» → (con tapa), «for bearing» → (para rodamiento)
        if l in UNIONES and (i or UNIONES[l] == 'sin'):
            k = i + 1
            while k < len(ws) and ws[k].lower() in PALABRAS and ws[k].lower() not in POSICION: k += 1
            if k > i + 1:
                pos.append((UNIONES[l] + ' ' + ' de '.join(reversed([PALABRAS[x.lower()] for x in ws[i + 1:k]]))).replace('de de ', 'de ').replace(' de cierre de ', ' de ').replace('para de ', 'para '))
                saltar = k - i - 1; sabidas += 1; continue
        # «Type 2», «size L» → (tipo 2), (tamaño L)
        if l in ('type', 'size', 'number') and i and i + 1 < len(ws) and re.fullmatch(r'\d+(\.\d+)?|[A-Za-z]{1,2}', ws[i + 1]):
            pos.append(PALABRAS[l] + ' ' + ws[i + 1]); saltar = 1; sabidas += 1; continue
        if VECES.fullmatch(l) or re.fullmatch(r'[x×]\d+|\d+x', l): continue
        if l in POSICION and POSICION[l]: pos.append(POSICION[l]); sabidas += 1
        elif l in PALABRAS: nombres.append(PALABRAS[l]); sabidas += 1
        elif re.fullmatch(r'v?\d+(\.\d+)?(mm)?', l): otros.append(w); sabidas += 1
        elif l in quitar or l in IGNORAR or l in ('3dbenchy', 'stl', 'model', 'and', 'for', 'the', 'of', 'a'): sabidas += 1
        else: otros.append(w)
    unida = any(x.startswith(('sin ', 'con ', 'para ')) for x in pos)
    if unida and not nombres: nombres = ['pieza']
    if not nombres or sabidas < len(ws) * (0.4 if unida else 0.6): return None   # no se entiende bien: mejor dejar el original
    texto = ' de '.join(reversed(list(dict.fromkeys(nombres)))).replace('de de ', 'de ')
    texto = texto[0].upper() + texto[1:]
    extra = [x for x in otros if x]
    if extra: texto += ' ' + ' '.join(extra)
    if pos: texto += ' (' + ', '.join(dict.fromkeys(pos)) + ')'
    return texto

TAMANO = re.compile(r'\d+(\.\d+)?(inches|inch|in|cm|mm|pcnt|pct)$', re.I)   # «moon10inches» → «moon»
FECHA = re.compile(r'^(19|20)\d{6}')                                      # «20131015WV3body» → «WV3body»

def base(nombre):
    """Lo que queda del nombre sin las palabras de versión: dos archivos con la misma base son versiones."""
    ws = []
    for w in palabras(nombre):
        if VERSION.match(w): continue
        w = TAMANO.sub('', FECHA.sub('', w))
        if w: ws.append(w.lower())
    return ' '.join(ws) or nombre.lower()

def parecidas(a, b, tol=0.03):
    """Mismo tamaño (± 3 %) y peso parecido: dos variantes del mismo objeto, no dos piezas distintas."""
    ma, mb = a.get('mm'), b.get('mm')
    if not ma or not mb: return False
    if any(abs(x - y) > tol * max(x, y, 1) for x, y in zip(sorted(ma), sorted(mb))): return False
    ga, gb = a.get('g') or 0, b.get('g') or 0
    return abs(ga - gb) <= 0.35 * max(ga, gb, 1)

def veces(nombre):
    m = VECES.search(' '.join(palabras(nombre)))
    if not m: return 1
    n = int(next(g for g in m.groups() if g))
    return n if 1 < n <= 20 else 1

def analizar(arch, titulo=''):
    """Pone a cada archivo: es (castellano), rol, veces, imprimir (si cuenta en el tiempo total) y opcion."""
    for a in arch:
        a['es'] = castellano(a['nombre'], titulo)
        a['veces'] = veces(a['nombre'])
        a['rol'] = 'montado' if a.get('muestra') else 'repuesto' if REPUESTO.search(a['nombre'].replace('_', ' ')) else 'pieza'
        a['imprimir'] = not a.get('muestra') and a['rol'] != 'repuesto'
        a['opcion'] = ''
    # «Nozzle Replacement Tool»: si todo parece repuesto, es que el modelo es eso; se imprime
    if all(a['rol'] in ('repuesto', 'montado') for a in arch):
        for a in arch:
            if a['rol'] == 'repuesto': a['rol'] = 'pieza'; a['imprimir'] = True
    if any(not CAD.search(a['nombre']) for a in arch):
        for a in arch:
            if CAD.search(a['nombre']): a['rol'] = 'cad'; a['imprimir'] = False
    # Un .OBJ junto a STL/3MF suele ser el modelo montado (de referencia): no se imprime
    if any(re.search(r'\.(stl|3mf)$', a['nombre'], re.I) for a in arch):
        for a in arch:
            if a['nombre'].lower().endswith('.obj') and a['rol'] == 'pieza': a['rol'] = 'montado'; a['imprimir'] = False
    # «Turn_Table_Split_2» = la misma pieza cortada para camas pequeñas: en la S1 Max (350 mm) cabe entera
    def sin_split(n):
        return ' '.join(w for w in base(n).split() if not re.fullmatch(r'split|cut|half|part|\d+', w))
    enteras = {base(a['nombre']) for a in arch if a['rol'] == 'pieza' and not SPLIT.search(' '.join(palabras(a['nombre'])))}
    for a in arch:
        if a['rol'] == 'pieza' and SPLIT.search(' '.join(palabras(a['nombre']))) and sin_split(a['nombre']) in enteras:
            a['rol'] = 'version'; a['imprimir'] = False; a['partida'] = True
    # «Earth_Stone_Top» + «Earth_Stone_Btm» = la piedra entera partida en dos; si la entera cabe, las mitades sobran
    MITAD = r'top|btm|bottom|grp'
    def sin_mitad(n):
        return ' '.join(w for w in sin_split(n).split() if not re.fullmatch(MITAD, w))
    enteras_caben = {sin_split(a['nombre']): a for a in arch if a['rol'] == 'pieza' and a.get('mm') and max(a['mm']) <= 350
                     and not re.search(r'\b(%s)\b' % MITAD, base(a['nombre']))}
    mitades = {}
    for a in arch:
        if a['rol'] == 'pieza' and a.get('mm') and re.search(r'\b(%s)\b' % MITAD, base(a['nombre'])) and sin_mitad(a['nombre']) in enteras_caben:
            mitades.setdefault(sin_mitad(a['nombre']), []).append(a)
    for k, g in mitades.items():
        arriba = [a for a in g if re.search(r'\btop\b', base(a['nombre']))]
        abajo = [a for a in g if re.search(r'\b(btm|bottom)\b', base(a['nombre']))]
        alto = max(enteras_caben[k]['mm'])
        if arriba and abajo and abs(max(arriba[0]['mm']) + max(abajo[0]['mm']) - alto) <= alto * 0.1:
            for a in g: a['rol'] = 'version'; a['imprimir'] = False; a['partida'] = True
    # Moldes para hacerlo en cemento: aparte, si también está el objeto para imprimir
    moldes = [a for a in arch if a['rol'] == 'pieza' and MOLDE.search(' '.join(palabras(a['nombre'])))]
    if moldes and len(moldes) < sum(1 for a in arch if a['rol'] == 'pieza'):
        for a in moldes: a['rol'] = 'molde'; a['imprimir'] = False
    reales = [a for a in arch if a['rol'] == 'pieza']
    # Opción A (entero) / Opción B (por partes): p. ej. el Benchy entero o en 11 trocitos
    multi = [a for a in reales if MULTIPARTE.search(' '.join(palabras(a['nombre'])))]
    enteros = [a for a in reales if a not in multi]
    if multi and enteros and len(multi) >= 3:
        for a in enteros: a['opcion'] = 'A'
        for a in multi: a['opcion'] = 'B'; a['imprimir'] = False
    # Versiones: archivos con la misma base (v1/v2, small/large, con/sin soportes…) → se imprime solo una
    grupos = {}
    for a in reales:
        if a['opcion'] == 'B': continue
        grupos.setdefault(base(a['nombre']), []).append(a)
    hay_versiones = False
    for g in grupos.values():
        if len(g) < 2: continue
        hay_versiones = True
        # La reparada (netfabbed/repaired/fixed) es la buena; si no, la más grande
        principal = max(g, key=lambda a: (bool(re.search(r'netfabb|repaired|fixed', a['nombre'], re.I)), a.get('g') or 0))
        for a in g:
            a['rol'] = 'principal' if a is principal else 'version'
            a['imprimir'] = a is principal
    # «Flower_pot», «Flower_pot_2», «Flower_pot_3» del mismo tamaño = 3 diseños del mismo objeto (no 3 piezas)
    numeradas = {}
    for a in reales:
        if a['opcion'] == 'B' or a['rol'] not in ('pieza', 'principal'): continue
        numeradas.setdefault(re.sub(r'\s*\d+$', '', base(a['nombre'])), []).append(a)
    for g in numeradas.values():
        if len(g) < 2 or not all(parecidas(g[0], b) for b in g[1:]): continue
        hay_versiones = True
        principal = g[0]
        for a in g:
            a['rol'] = 'principal' if a is principal else 'version'
            a['imprimir'] = a is principal
    # Tallas de calzado (EU_39 … EU_44, G1_35 … G1_46): se imprime una sola talla (la 42 de entrada)
    tallas = {}
    for a in reales:
        if a['opcion'] == 'B' or a['rol'] not in ('pieza', 'principal'): continue
        m = re.fullmatch(r'(.*?[a-z].*?)\s*(\d+)', ' '.join(palabras(a['nombre'])).lower())
        if m: tallas.setdefault(m.group(1), []).append((int(m.group(2)), a))
    for g in tallas.values():
        # Solo si TODOS los números son tallas (33–48): «parte 1 … parte 60» no son tallas
        if len(g) < 4 or not all(33 <= n <= 48 for n, _ in g): continue
        hay_versiones = True
        principal = min(g, key=lambda t: abs(t[0] - 42))[1]
        for _, a in g:
            a['rol'] = 'principal' if a is principal else 'version'
            a['imprimir'] = a is principal
        for a in reales:   # «G1_BambuStudio_Project»: el proyecto con todas las tallas, no otra pieza
            if re.search(r'project|proyecto', a['nombre'], re.I): a['rol'] = 'version'; a['imprimir'] = False
    # «Final_City», «Chess_Set»: todo el modelo en un solo archivo que no cabe; se imprimen las piezas sueltas
    def cabe(a):
        mm = sorted(a.get('mm') or [0])
        return len(mm) == 3 and mm[2] <= 350
    sueltas = [a for a in arch if a['imprimir'] and cabe(a)]
    for a in arch:
        if a['imprimir'] and not cabe(a) and len(sueltas) >= 2 and TODOJUNTO.search(' '.join(palabras(a['nombre']))):
            a['rol'] = 'montado'; a['imprimir'] = False
    return {'opciones': bool(multi and enteros and len(multi) >= 3), 'versiones': hay_versiones}
