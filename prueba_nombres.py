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
    return [x['id'] for x in lista()['sistemas'] if x['id'] not in EN_LECTURAS] + ['letras', 'cifras', 'curiosidades']


EN_LECTURAS = ('valor', 'letras_n', 'semejantes', 'familias', 'planeta', 'carta', 'elemento', 'raiz', 'forma')   # como en nombres.js


def plegables(v):
    """Cuántos grupos plegables (<details class="grupo">) tiene que tener la vista: uno por grupo con título."""
    L = lista()
    if v == 'curiosidades':
        return len(L['curiosidades'])
    if v == 'cifras':
        return len(L['cifras'])
    s = next((x for x in L['sistemas'] if x['id'] == v), None)
    return sum(1 for g in s['grupos'] if g['titulo']) if s else 0


# lo que el volcado del DOM no ve: en una pantalla de 320 px, ninguna cifra de barra partida en dos líneas; y, con texto
# en el buscador de «Alfabético», «Las cifras» sigue mostrando sus apartados (el buscador queda oculto allí)
SONDA = """<!DOCTYPE html><html><head><meta charset="utf-8"></head><body>
<iframe id="a" src="nombres.html?s=cifras" width="320" height="3000"></iframe>
<iframe id="b" src="nombres.html?s=alfabetico" width="1000" height="800"></iframe><pre id="o"></pre>
<script>setTimeout(() => {
  const A = document.getElementById('a').contentWindow.document, alturas = [];
  for (const d of A.querySelectorAll('details.cifras')) {
    d.open = true;
    for (const c of d.querySelectorAll('.cifra')) alturas.push(c.getBoundingClientRect().height);
  }
  const partidas = alturas.filter(h => h > 1.5 * Math.min(...alturas)).length;
  const B = document.getElementById('b').contentWindow.document, busca = B.getElementById('busca');
  busca.value = 'rabb'; busca.dispatchEvent(new Event('input'));
  B.querySelector('button[data-vista="cifras"]').click();
  const visibles = B.querySelectorAll('details.grupo:not([hidden])').length;
  document.getElementById('o').textContent = `sonda partidas=${partidas} de ${alturas.length} visibles=${visibles}`;
}, 2500);</script></body></html>"""


def sonda(puerto, perfil):
    f = os.path.join(AQUI, '_sonda_cifras.html')
    open(f, 'w', encoding='utf-8').write(SONDA)
    try:
        dom, errores = abrir(f'http://127.0.0.1:{puerto}/_sonda_cifras.html', perfil)
    finally:
        os.remove(f)
    m = re.search(r'sonda partidas=(\d+) de (\d+) visibles=(\d+)', dom)
    bien = bool(m) and m.group(1) == '0' and int(m.group(2)) > 100 and int(m.group(3)) == len(lista()['cifras']) and not errores
    print(f"{'ok ' if bien else 'MAL'} {m.group(0) if m else 'la sonda no respondió'} (esperadas: 0 partidas, {len(lista()['cifras'])} visibles)")
    return bien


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
                minimo = 0 if v in ('letras', 'cifras', 'curiosidades') else 156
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
                    con_forma = sum(1 for f in lista()['forma'].values() if f)   # y cada molde, en su entrada
                    fo = len(re.findall(r'class="dato">forma: <i>', dom))
                    bien = bien and fo == con_forma
                    print(f'    formas: {fo} de {con_forma}')
                    print(f'    raíces enlazadas: {enl} de {con_raiz}')
                if v == 'letras':   # una cifra en cada barra (28 por gráfico) y la tabla por elementos, con su subtotal
                    cifras, sub = len(re.findall(r'class="cifra"', dom)), len(re.findall(r'class="subtotal"', dom))
                    bien = bien and cifras == 56 and sub == 4
                    print(f'    letras: {cifras} cifras en las barras, {sub} subtotales por elemento')
                if v == 'cifras':   # una cifra en cada barra de cada gráfico, y los Nombres de las frases enlazados
                    barras = sum(len(b['filas']) for c in lista()['cifras'] for b in c['barras'])
                    cifras, enl = len(re.findall(r'class="cifra"', dom)), len(re.findall(r'href="\?s=alfabetico#n\d+"', dom))
                    bien = bien and cifras == barras and enl >= 20 and 'id="busca"' in dom and re.search(r'id="busca"[^>]*hidden', dom)
                    print(f'    cifras: {cifras} de {barras} barras con su cifra, {enl} Nombres enlazados')
                print(f"{'ok ' if bien else 'MAL'} {v}: {n} Nombres, {pl} plegables ({abiertos} abiertos), vista {activo}, ids repetidos {ids[:3]}, errores {errores[:2]}")
                if not bien:
                    fallos.append(v)
            if 'cifras' in pedidas and not sonda(puerto, perfil):
                fallos.append('sonda de las cifras')
    finally:
        srv.terminate()
    print('todo bien' if not fallos else f'fallan: {fallos}')
    return not fallos


if __name__ == '__main__':
    sys.exit(0 if main(sys.argv[1:] or vistas() + ['xyz']) else 1)
