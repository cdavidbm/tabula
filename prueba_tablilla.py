# Prueba de la tablilla en escritorio (index.html, ventana de 1400 × 900) en Chrome sin cabeza: al pasar el ratón por la lista,
# la ficha cambia de Nombre pero la lista no se mueve (antes la ficha iba encima, crecía y la empujaba: la fila bajo el
# cursor cambiaba y todo titilaba). La ficha va debajo de la lista. También en la capa de las raíces.
#   python3 arte/prueba_tablilla.py
import os, re, subprocess, sys, tempfile, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prueba_datos import libre, abrir, AQUI

SONDA = """<!DOCTYPE html><html><head><meta charset="utf-8"></head><body style="margin:0">
<iframe id="f" src="index.html" width="1400" height="900" style="border:0"></iframe><pre id="o"></pre>
<script>
const f = document.getElementById('f'), out = [], espera = ms => new Promise(r => setTimeout(r, ms));
f.addEventListener('load', async () => {
  const W = f.contentWindow, D = W.document, errores = [];
  W.addEventListener('error', e => errores.push(e.message));
  try {
    await espera(500);
    const lista = D.getElementById('lista'), caja = D.getElementById('ficha-caja');
    const filas = [...lista.querySelectorAll('.fila')];
    const donde = () => { const r = lista.getBoundingClientRect(); return [Math.round(r.top), Math.round(r.height), Math.round(filas[3].getBoundingClientRect().top)]; };
    const antes = donde(), altos = new Set(), mueve = [], vistos = new Set();
    // por Nombres de ficha corta y larga, como quien baja el ratón por la lista
    for (const b of filas.slice(0, 40)) {
      b.dispatchEvent(new W.PointerEvent('pointerover', {bubbles: true, pointerType: 'mouse'}));
      await espera(30);
      altos.add(Math.round(caja.getBoundingClientRect().height));
      vistos.add(D.querySelector('#ficha h2')?.textContent);
      if (donde().join() !== antes.join()) mueve.push(b.dataset.n);
    }
    const debajo = caja.getBoundingClientRect().top >= lista.getBoundingClientRect().bottom - 1;
    out.push(`filas=${filas.length} fichas=${vistos.size}${vistos.size < 40 ? ' MAL' : ''} ` +
             `mueve=${mueve.length ? mueve.slice(0, 5).join(',') + ' MAL' : 0} ficha_debajo=${debajo ? 'bien' : 'MAL'} ` +
             `alto_ficha=${altos.size === 1 ? 'fijo' : 'cambia MAL'}`);
  } catch (x) { errores.push(String(x)); }
  out.push(`errores=${JSON.stringify(errores)}`);
  document.getElementById('o').textContent = 'RESULTADO ' + out.join(' ');
});
</script></body></html>"""


def main():
    puerto = libre()
    sonda = os.path.join(AQUI, '_sonda_tablilla.html')
    open(sonda, 'w', encoding='utf-8').write(SONDA)
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(puerto), '--bind', '127.0.0.1'], cwd=AQUI,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        time.sleep(1)
        with tempfile.TemporaryDirectory() as perfil:
            r = subprocess.run(['google-chrome', '--headless=new', '--disable-gpu', '--no-sandbox', f'--user-data-dir={perfil}',
                                '--window-size=1400,1000', '--virtual-time-budget=15000', '--dump-dom',
                                f'http://127.0.0.1:{puerto}/_sonda_tablilla.html'], capture_output=True, text=True, timeout=120)
        m = re.search(r'RESULTADO ([^<]*)', r.stdout)
        res = m[1] if m else 'SIN RESULTADO'
    finally:
        srv.terminate()
        os.remove(sonda)
    bien = 'MAL' not in res and 'errores=[]' in res and m
    print(('ok   ' if bien else 'MAL  ') + 'escritorio: ' + res)
    print('todo bien' if bien else 'falla')
    sys.exit(0 if bien else 1)


if __name__ == '__main__':
    main()
