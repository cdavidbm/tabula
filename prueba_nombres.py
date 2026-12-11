# Prueba de arte/nombres.html en Chrome sin cabeza: cada vista carga sin errores de consola, muestra sus Nombres y no
# repite ningún id. Uso: python3 arte/prueba_nombres.py [vista …]   (sin argumentos, todas las vistas de lista.js)
import collections, json, os, re, socket, subprocess, sys, tempfile, time

AQUI = os.path.dirname(os.path.abspath(__file__))


def libre():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


def abrir(url, perfil):
    r = subprocess.run(['google-chrome', '--headless=new', '--disable-gpu', '--no-sandbox', f'--user-data-dir={perfil}',
                        '--enable-logging=stderr', '--v=0', '--virtual-time-budget=5000', '--dump-dom', url],
                       capture_output=True, text=True, timeout=90)
    errores = [l for l in r.stderr.splitlines() if re.search(r'Uncaught|TypeError|ReferenceError|SyntaxError', l)]
    return r.stdout, errores


def lista():
    s = open(os.path.join(AQUI, 'lista.js'), encoding='utf-8').read()
    return json.loads(s[s.index('=') + 1:s.rindex(';')])


def vistas():
    # las cuatro que se leen en la tablilla («Lecturas» de index.html) ya no son vistas de la lista
    return [x['id'] for x in lista()['sistemas'] if x['id'] not in EN_LECTURAS] + ['letras', 'curiosidades']


EN_LECTURAS = ('valor', 'letras_n', 'semejantes', 'familias', 'planeta', 'carta', 'elemento', 'raiz')   # como en nombres.js


def plegables(v):
    """Cuántos grupos plegables (<details class="grupo">) tiene que tener la vista: uno por grupo con título."""
    L = lista()
    if v == 'curiosidades':
        return len(L['curiosidades'])
    s = next((x for x in L['sistemas'] if x['id'] == v), None)
    return sum(1 for g in s['grupos'] if g['titulo']) if s else 0


def main(pedidas):
    puerto, fallos = libre(), []
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(puerto), '--bind', '127.0.0.1'], cwd=AQUI,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        time.sleep(1)
        with tempfile.TemporaryDirectory() as perfil:
            for v in pedidas:
                dom, errores = abrir(f'http://127.0.0.1:{puerto}/nombres.html?s={v}', perfil)
                ids = [i for i, k in collections.Counter(re.findall(r'\sid="([^"]+)"', dom)).items() if k > 1]
                n = len(re.findall(r'class="entrada[ "]', dom))
                activo = re.search(r'aria-pressed="true"[^>]*data-vista="([^"]+)"|data-vista="([^"]+)"[^>]*aria-pressed="true"', dom)
                activo = activo and (activo.group(1) or activo.group(2))
                minimo = 0 if v in ('letras', 'curiosidades') else 156
                esperado = 'alfabetico' if v == 'xyz' else v
                pl = len(re.findall(r'<details class="grupo[ "]', dom))
                abiertos = len(re.findall(r'<details class="grupo[ "][^>]*\sopen', dom))
                bien = (not errores and not ids and n >= minimo and activo == esperado
                        and pl == plegables(esperado) and abiertos == 0)
                if v in ('alfabetico', 'xyz'):
                    bien = bien and n == 156
                if v == 'alfabetico':   # cada raíz conocida lleva a la capa de raíces
                    con_raiz = sum(1 for r in lista()['raiz'].values() if r)
                    enl = len(re.findall(r'href="index\.html\?t=raices&amp;r=', dom))
                    bien = bien and enl == con_raiz and 'href="index.html?t=raices"' in dom
                    print(f'    raíces enlazadas: {enl} de {con_raiz}')
                if v == 'letras':   # una cifra en cada barra (28 por gráfico) y la tabla por elementos, con su subtotal
                    cifras, sub = len(re.findall(r'class="cifra"', dom)), len(re.findall(r'class="subtotal"', dom))
                    bien = bien and cifras == 56 and sub == 4
                    print(f'    letras: {cifras} cifras en las barras, {sub} subtotales por elemento')
                print(f"{'ok ' if bien else 'MAL'} {v}: {n} Nombres, {pl} plegables ({abiertos} abiertos), vista {activo}, ids repetidos {ids[:3]}, errores {errores[:2]}")
                if not bien:
                    fallos.append(v)
    finally:
        srv.terminate()
    print('todo bien' if not fallos else f'fallan: {fallos}')
    return not fallos


if __name__ == '__main__':
    sys.exit(0 if main(sys.argv[1:] or vistas() + ['xyz']) else 1)
