# Vigilante de la descarga: mantiene el PC despierto mientras se bajan modelos y,
# si la descarga se para antes de acabar, la vuelve a arrancar. Se cierra solo cuando
# descarga.log dice FIN. No cambia ninguna configuración de Windows: al cerrarse, todo vuelve a lo normal.
#   pythonw vigilar.py
#   pythonw vigilar.py novedades   → vigila «Descargar novedades.vbs» y novedades.log
import ctypes, os, subprocess, sys, time, datetime

AQUI = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(AQUI, 'biblioteca', 'thingiverse', 'descarga.log')
MIO = os.path.join(AQUI, 'biblioteca', 'thingiverse', 'vigilante.log')
VBS = os.path.join(AQUI, 'Descargar modelos.vbs')
PROGRAMA = 'thingiverse'
if len(sys.argv) > 1 and sys.argv[1] == 'novedades':
    LOG = os.path.join(AQUI, 'biblioteca', 'thingiverse', 'novedades.log')
    VBS = os.path.join(AQUI, 'Descargar novedades.vbs')
if len(sys.argv) > 1 and sys.argv[1] == 'printables':   # pythonw vigilar.py printables
    LOG = os.path.join(AQUI, 'biblioteca', 'printables', 'printables.log')
    VBS = os.path.join(AQUI, 'Descargar de Printables.vbs')
    PROGRAMA = 'printables'

ES_CONTINUOUS, ES_SYSTEM_REQUIRED = 0x80000000, 0x00000001

def apuntar(t):
    with open(MIO, 'a', encoding='utf-8') as f:
        f.write('%s %s\n' % (datetime.datetime.now().strftime('%d/%m %H:%M'), t))

def descargando():
    r = subprocess.run(['powershell', '-NoProfile', '-Command',
                        "Get-CimInstance Win32_Process | Where-Object { $_.Name -like 'python*' -and $_.CommandLine -match '" + PROGRAMA + "\\.py' } | Measure-Object | Select-Object -ExpandProperty Count"],
                       capture_output=True, text=True, creationflags=0x08000000)
    return (r.stdout.strip() or '0') != '0'

def terminada():
    try:
        with open(LOG, encoding='utf-8', errors='replace') as f:
            return f.read()[-200:].strip().endswith('FIN')
    except OSError:
        return False

def catalogo():
    r = subprocess.run(['python', os.path.join(AQUI, 'catalogo.py')], cwd=AQUI, capture_output=True, text=True,
                       env=dict(os.environ, PYTHONIOENCODING='utf-8'), creationflags=0x08000000)
    apuntar((r.stdout.strip().splitlines() or ['catálogo: error'])[-1])

def main():
    apuntar('vigilante en marcha')
    reinicios = vueltas = 0
    while not terminada():
        ctypes.windll.kernel32.SetThreadExecutionState(ES_CONTINUOUS | ES_SYSTEM_REQUIRED)  # que no se duerma
        if not descargando():
            if reinicios >= 20:
                apuntar('la descarga se ha parado 20 veces: lo dejo'); break
            reinicios += 1
            apuntar('la descarga estaba parada: la arranco otra vez (%d)' % reinicios)
            subprocess.Popen(['wscript', VBS], creationflags=0x08000000)
        vueltas += 1
        if vueltas % 3 == 0: catalogo()  # cada 15 min: los modelos nuevos salen solos en la Biblioteca
        time.sleep(300)
    catalogo()
    ctypes.windll.kernel32.SetThreadExecutionState(ES_CONTINUOUS)
    apuntar('descarga terminada: el PC ya puede dormirse')

if __name__ == '__main__':
    main()
