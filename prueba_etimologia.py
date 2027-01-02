# Prueba de «La raíz y su etimología» en las fichas (docs/2026-12-29-raiz-y-etimologia-diseno.md) en Chrome sin cabeza: los
# 270 Nombres llevan el apartado si alguna de sus raíces tiene texto en significados/etimologia.md, y solo entonces; va justo
# encima de «Las letras» y justo debajo de «En Meyer et al.», cuando la ficha los tiene; trae las letras de cada raíz suya con
# texto, en su orden, su párrafo propio y las fuentes; el libro web (libro/fichas.json) lleva lo mismo; abre de verdad la ficha
# de un Nombre de la tablilla y la de uno de fuera sin TEXTOS (al-Jallāq); ningún error.
#   python3 arte/prueba_etimologia.py
import json, os, re, subprocess, sys, tempfile, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'investigacion', 'etimologia'))
from prueba_datos import libre, AQUI
import comprobar as C
import raices as RZ

SONDA = """<!DOCTYPE html><html><head><meta charset="utf-8"></head><body style="margin:0">
<iframe id="f" src="tablilla.html" width="1400" height="900" style="border:0"></iframe><pre id="o"></pre>
<script>
const f = document.getElementById('f'), espera = ms => new Promise(r => setTimeout(r, ms)), R = {fichas: {}, abiertas: {}};
f.addEventListener('load', async () => {
  const W = f.contentWindow, D = W.document, errores = [];
  W.addEventListener('error', e => errores.push(e.message));
  const mirar = raiz => {
    const secs = [...raiz.querySelectorAll('details.ficha-sec')], tit = secs.map(s => s.querySelector('summary').textContent.trim());
    const i = tit.indexOf('La raíz y su etimología'), s = secs[i];
    return {i, tit, raices: s ? [...s.querySelectorAll('.elems')].map(p => [...p.querySelectorAll('b')].map(b => b.textContent).join(' ')) : [],
            nombres: s ? [...s.querySelectorAll('[data-propio]')].map(d => d.textContent.length) : [], fuentes: s ? s.querySelectorAll('.fuente').length : 0};
  };
  try {
    await espera(500);
    const T = W.eval('Object.fromEntries([...TABULA.nombres, ...TABULA.fuera].map(x => [x.tr, x]))');
    for (const [t, x] of Object.entries(T)) { const d = D.createElement('div'); d.innerHTML = W.fichaNombre(x); R.fichas[t] = mirar(d); }
    for (const t of ABRIR) {
      const b = D.createElement('button'), i = W.eval('TABULA.fuera').findIndex(x => x.tr === t);
      if (i >= 0) b.dataset.fuera = i; else b.dataset.n = T[t].n;
      D.body.append(b); b.click(); b.remove(); await espera(150);
      R.abiertas[t] = [D.querySelector('#ficha h2').textContent, mirar(D.querySelector('#ficha')).i >= 0];
    }
    R.errores = errores;
  } catch (e) { R.excepcion = String(e.stack || e); }
  document.getElementById('o').textContent = 'RESULTADO ' + JSON.stringify(R) + ' FIN';
});
</script></body></html>"""


def main():
    textos, raices = C.leer(C.TEXTO), RZ.leer('datos', 'raices_265.json')
    abrir = [t for t in ('al-Jāliq', 'al-Jallāq') if any(r in textos for r in raices[t])]
    puerto, sonda = libre(), os.path.join(AQUI, '_sonda_etimologia.html')
    open(sonda, 'w', encoding='utf-8').write(SONDA.replace('ABRIR', json.dumps(abrir)))
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(puerto), '--bind', '127.0.0.1'], cwd=AQUI,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        time.sleep(1)
        with tempfile.TemporaryDirectory() as perfil:
            r = subprocess.run(['google-chrome', '--headless=new', '--disable-gpu', '--no-sandbox', f'--user-data-dir={perfil}',
                                '--window-size=1400,1000', '--virtual-time-budget=15000', '--dump-dom',
                                f'http://127.0.0.1:{puerto}/_sonda_etimologia.html'], capture_output=True, text=True, timeout=90)
    finally:
        srv.terminate()
        os.remove(sonda)
    m = re.search(r'RESULTADO (\{.*\}) FIN</pre>', r.stdout.replace('&quot;', '"').replace('&lt;', '<').replace('&gt;', '>').replace('&amp;', '&'), re.S)
    R = json.loads(m[1]) if m else {}
    if not R or 'excepcion' in R:
        print('la sonda no acabó:', R.get('excepcion', 'sin resultado'))
        return False
    mal = [] if textos else ['etimologia.md no tiene ninguna raíz']
    libro = json.load(open(os.path.join(AQUI, 'libro', 'fichas.json'), encoding='utf-8'))
    if set(R['fichas']) != set(raices):
        mal.append(f'no están los 270: {set(R["fichas"]) ^ set(raices)}')
    for t, x in R['fichas'].items():
        rs = [r for r in raices[t] if r in textos]
        if (x['i'] >= 0) != bool(rs):
            mal.append(f'{t}: el apartado {"falta" if rs else "sobra"}')
        elif rs:
            tit, i = x['tit'], x['i']
            if x['raices'] != rs or len(x['nombres']) != len(rs) or min(x['nombres']) < 80 or x['fuentes'] != len(rs):
                mal.append(f'{t}: raíces {x["raices"]} (se esperan {rs}), párrafos {x["nombres"]}, fuentes {x["fuentes"]}')
            if 'Las letras' in tit and tit.index('Las letras') != i + 1 or 'En Meyer et al.' in tit and tit.index('En Meyer et al.') != i - 1:
                mal.append(f'{t}: fuera de su sitio: {tit}')
        if [e['r'] for e in libro[t].get('etim', [])] != rs:
            mal.append(f'{t}: el libro web lleva {[e["r"] for e in libro[t].get("etim", [])]}, no {rs}')
    mal += [f'{t}: al abrirla, {v}' for t, v in R['abiertas'].items() if v != [t, True]]
    if R['errores']:
        mal.append(f'errores: {R["errores"]}')
    print('\n'.join(mal[:30]) if mal else f'todo bien ({len(textos)} raíces con texto, '
          f'{sum(any(r in textos for r in v) for v in raices.values())} fichas)')
    return not mal


if __name__ == '__main__':
    sys.exit(0 if main() else 1)
