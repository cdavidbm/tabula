# Prueba de arte/esfera.html en Chrome sin cabeza (WebGL por software): los datos cumplen las reglas de la esfera, la página dibuja sin
# errores de consola, abre un Nombre por su dirección, y desde una sonda se toca una letra, se busca, se cambia de mirada, se abre en dos
# hemisferios y se ven los caminos. Uso: python3 arte/prueba_esfera.py
import functools, http.server, json, os, re, subprocess, sys, tempfile, threading
from concurrent.futures import ThreadPoolExecutor

AQUI = os.path.dirname(os.path.abspath(__file__))
E = json.loads(re.search(r'^const ESFERA = (.*);$', open(os.path.join(AQUI, 'esfera_datos.js'), encoding='utf-8').read(), re.M)[1])
M, N = 28, E['nombres']


def datos():
    """Las promesas de la página, contadas otra vez desde esfera_datos.js."""
    assert len(N) == 265 and len(E['letras']) == 786 and E['letras'][784:] == 'اا'
    assert {v for x in N for v in x['c']} == set(range(786)), 'nodos vacíos'
    for x in N:
        n, v = (x['valor'] - 1) % 784, x['c'][0]
        assert 27 - v % M == n % M, (x['tr'], 'fuera de su meridiano')
        assert ((27 - v // M) - n // M) % M == x['sube'], x['tr']
        if x['contra'] is not None:
            assert N[x['contra']]['c'][0] // M + v // M == 27, (x['tr'], 'sin espejo')
    assert sum(x['sube'] == 0 for x in N) == E['cuentas']['exactas']
    return f"datos=bien ({E['cuentas']['exactas']} en su nodo)"


SONDA = """<!DOCTYPE html><html><head><meta charset="utf-8"></head><body style="margin:0">
<iframe id="a" src="esfera.html" width="1200" height="800"></iframe><pre id="o"></pre><script>
const espera = ms => new Promise(r => setTimeout(r, ms));
(async () => {
  const r = [], W = document.getElementById('a').contentWindow, D = () => W.document, $ = s => D().querySelector(s);
  for (let i = 0; i < 60 && !D().documentElement.dataset.esfera; i++) await espera(100);
  const dice = (n, b) => r.push(n + '=' + (b ? 'bien' : 'MAL'));
  const c = $('#esfera'), q = c.getBoundingClientRect();
  const toca = (x, y) => { for (const t of ['pointerdown', 'pointerup']) c.dispatchEvent(new W.PointerEvent(t, {clientX: x, clientY: y, isPrimary: true, pointerId: 1, bubbles: true})); };
  toca(q.left + q.width / 2, q.top + q.height / 2); await espera(100);
  dice('letra', /^Una /.test($('#ficha h2')?.textContent) && $('#ficha button.nom'));
  const t = $('#ficha button.nom').textContent; $('#ficha button.nom').click(); await espera(1200);
  dice('nombre', $('#ficha h2').textContent === t && W.location.search.includes(encodeURIComponent(t).slice(0, 6)));
  dice('enlace', /^tablilla\\.html\\?[nf]=\\d+$/.test($('#ficha a').getAttribute('href')));
  toca(q.left + 4, q.top + q.height - 4); await espera(100);
  dice('soltar', !$('#ficha h2'));
  $('[data-vista=centro]').click(); await espera(200);
  dice('centro', $('[data-vista=centro]').getAttribute('aria-pressed') === 'true' && W.location.search.includes('v=centro'));
  toca(q.left + q.width / 2, q.top + q.height / 2); await espera(100);
  dice('centro_letra', /^Una |polo/.test($('#ficha h2')?.textContent));
  $('#caminos').click(); await espera(100);
  dice('caminos', $('#caminos').getAttribute('aria-pressed') === 'true');
  const b = $('#busca'); b.value = 'rahman'; b.dispatchEvent(new W.Event('input', {bubbles: true})); b.dispatchEvent(new W.KeyboardEvent('keydown', {key: 'Enter', bubbles: true})); await espera(300);
  dice('buscar', $('#ficha h2')?.textContent === 'al-Raḥmān');
  dice('pareja', [...D().querySelectorAll('#ficha h3')].some(h => h.textContent === 'Su pareja'));
  const llegar = () => W.eval('if (vuelo) { volar(vuelo.desde + 750); volar(vuelo.desde + 1500); }');   // con el tiempo simulado, Chrome deja de pedir cuadros
  $('[data-vista=hemisferios]').click(); llegar();
  dice('hemisferios', W.location.search.includes('v=hemisferios') && W.eval('apertura') === 1);
  // cada letra, dentro del círculo de su polo, y los paralelos en espejo, a la misma distancia del centro
  dice('circulos', W.eval(`PUNTO.every((p, v) => { const d = v => enMapa(v).distanceTo(enMapa(PUNTO[v].y < 0 ? NP + 1 : NP)); return d(v) < 1 && (v >= NP || Math.abs(d(v) - d((27 - Math.floor(v / M)) * M + v % M)) < 1e-9); })`));
  $('[data-zoom="0"]').click(); await espera(300);
  const u = W.eval('(() => { camara.updateMatrixWorld(); const p = enMapa(NP).project(camara); return [p.x, p.y]; })()');
  toca(q.left + q.width * (u[0] + 1) / 2, q.top + q.height * (1 - u[1]) / 2); await espera(100);
  dice('hemisferios_letra', $('#ficha h2')?.textContent === 'La alif del polo de arriba');
  $('[data-vista=fuera]').click(); llegar();
  dice('cerrar', W.eval('apertura') === 0 && !W.location.search.includes('v='));
  $('#tema').click(); await espera(100);
  dice('tema', D().documentElement.dataset.tema === 'oscuro' || D().documentElement.dataset.tema === 'claro');
  dice('ancho', D().documentElement.scrollWidth <= W.innerWidth);
  document.getElementById('o').textContent = 'sonda ' + r.join(' ');
})().catch(e => { document.getElementById('o').textContent = 'sonda MAL ' + e; });
</script></body></html>"""


def abrir(url):
    with tempfile.TemporaryDirectory() as perfil:
        r = subprocess.run(['google-chrome', '--headless=new', '--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', f'--user-data-dir={perfil}',
                            '--enable-logging=stderr', '--window-size=1200,900', '--virtual-time-budget=14000', '--dump-dom', url], capture_output=True, text=True, timeout=120)
    return r.stdout, [l for l in r.stderr.splitlines() if re.search(r'Uncaught|TypeError|ReferenceError|SyntaxError|THREE\.', l)]


class Mudo(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path != '/_sonda': return super().do_GET()
        b = SONDA.encode(); self.send_response(200); self.send_header('Content-Type', 'text/html; charset=utf-8'); self.send_header('Content-Length', str(len(b))); self.end_headers(); self.wfile.write(b)

    def log_message(self, *a): pass


if __name__ == '__main__':
    print(datos())
    s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Mudo, directory=AQUI))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    with ThreadPoolExecutor(2) as ex:
        sonda, nombre = ex.map(lambda u: abrir(f'http://127.0.0.1:{s.server_port}/{u}'), ['_sonda', 'esfera.html?a=al-N%C5%ABr'])
    dicho = re.search(r'<pre id="o">(.*?)</pre>', sonda[0], re.S)
    dicho = dicho[1] if dicho else 'sonda sin respuesta'
    abre = 'data-esfera="lista"' in nombre[0] and '<h2>al-Nūr</h2>' in nombre[0]
    print(dicho, 'direccion=' + ('bien' if abre else 'MAL'), *sonda[1], *nombre[1], sep='\n' if sonda[1] or nombre[1] else ' ')
    sys.exit('hay algo mal' if 'MAL' in dicho or dicho.count('=bien') < 15 or not abre or sonda[1] or nombre[1] else print('todo bien'))
