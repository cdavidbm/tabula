# Prueba de arte/libro/ en Chrome sin cabeza: cada página carga sin errores de consola; cada escena dibuja su figura y
# cambia al bajar; las notas, las marcas y los Nombres abren su ficha; el tema cambia; la voz (con una síntesis simulada:
# el Chrome sin cabeza no tiene voces) recorre el texto sin leer el árabe ni las marcas y mueve las escenas.
# Uso: python3 arte/prueba_libro.py [página …]   (sin argumentos, todas)
import os, re, subprocess, sys, tempfile, time

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from prueba_datos import libre   # noqa: E402

SONDA = """<!DOCTYPE html><html><head><meta charset="utf-8"></head><body>
<iframe id="f" src="libro/PAGINA.html" width="390" height="844"></iframe><pre id="o"></pre>
<script>
const f = document.getElementById('f'), out = [], espera = ms => new Promise(r => setTimeout(r, ms));
f.addEventListener('load', async () => {
  const W = f.contentWindow, D = W.document, errores = [];
  W.addEventListener('error', e => errores.push(e.message));
  const vz = D.getElementById('voz');   // sin texto que leer, el botón de la voz no se ve
  if (vz && vz.hidden && W.getComputedStyle(vz).display !== 'none') errores.push('la voz se ve sin texto');
  try {
    const escenas = [...D.querySelectorAll('.escena[data-tipo]')];
    let dibujadas = 0, cambian = 0; const quietas = [];
    for (const e of escenas) {
      if (e.classList.contains('cita')) { dibujadas++; cambian++; continue; }
      const fija = e.querySelector('.fija');
      // como un lector: primero se llega a la escena (se prepara en su estado inicial), luego se baja hasta su último párrafo
      W.scrollTo(0, e.getBoundingClientRect().top + W.scrollY - 300); W.libroEscenas();
      await espera(700);
      if (fija.querySelector('svg.tab, .grande')) dibujadas++;
      const antes = fija.innerHTML.length + '|' + fija.textContent;
      const pasos = e.querySelectorAll('.paso');
      if (!pasos.length) { cambian++; continue; }
      const ult = pasos[pasos.length - 1].querySelector('p');
      W.scrollTo(0, ult.getBoundingClientRect().top + W.scrollY - 200); W.libroEscenas();
      await espera(1600);
      const g = fija.querySelector('.zoom'), despues = fija.innerHTML.length + '|' + fija.textContent;
      if (despues !== antes || (g && g.style.transform)) cambian++; else quietas.push(e.dataset.tipo + '@' + Math.round(ult.getBoundingClientRect().top));
    }
    out.push(`escenas=${escenas.length} dibujadas=${dibujadas} cambian=${cambian}` + (quietas.length ? ` quietas=${quietas.join(',')}` : ''));
    // las láminas: todas vivas (dibujadas con los datos, ninguna imagen del PDF), y una casilla tocada abre su ficha
    const vivas = [...D.querySelectorAll('figure.viva-fig')], estaticas = D.querySelectorAll('figure.lamina:not(.viva-fig)').length;
    const vacias = vivas.filter(v => !v.querySelector('.viva svg.tab, .viva .sello-b')).length;
    let casilla = 'sin';
    const tv = vivas.map(v => v.querySelector('.viva svg.tab')).find(Boolean);
    if (tv) {
      const cam = tv.querySelector('.camino:not(.fuera)'), z = tv.querySelector('.zoom');
      const [x, y] = cam.getAttribute('points').split(' ')[0].split(',').map(Number);
      const p = new DOMPoint(x, y).matrixTransform(z.getScreenCTM());
      tv.dispatchEvent(new W.MouseEvent('click', {bubbles: true, clientX: p.x, clientY: p.y}));
      const h = D.getElementById('hoja');
      casilla = !h.hidden && h.querySelector('h3') ? 'bien' : 'MAL'; if (!h.hidden) h.querySelector('.cerrar').click();
    }
    if (vivas.length || estaticas) out.push(`laminas=${vivas.length} casilla=${casilla}` + (estaticas || vacias ? ` estaticas=${estaticas} vacias=${vacias} MAL` : ''));
    const abre = sel => { const b = D.querySelector(sel); if (!b) return 'sin'; b.click(); const h = D.getElementById('hoja');
      const ok = !h.hidden && h.textContent.trim().length > 8; h.querySelector('.cerrar').click(); return ok ? 'bien' : 'MAL'; };
    out.push(`nota=${abre('button.nota')} marca=${abre('button.marca')} nombre=${abre('button.nombre')} indice=${abre('button.ind')}`);
    // la ficha entera de un Nombre (fichas.json): su sello y su significado
    const bn = D.querySelector('button.nombre');
    if (bn) {
      bn.click(); await espera(1500);
      const h = D.getElementById('hoja'), ok = h.querySelector('.sello svg') && h.querySelector('.ficha-n').textContent.length > 100;
      out.push(`ficha=${ok ? 'bien' : 'MAL'}`); h.querySelector('.cerrar').click();
    }
    const t0 = D.documentElement.dataset.tema; D.getElementById('tema').click();
    out.push(`tema=${D.documentElement.dataset.tema !== t0 ? 'bien' : 'MAL'}`); D.getElementById('tema').click();
    // la voz, con una síntesis simulada que «dice» cada frase en 5 ms
    if (D.getElementById('voz') && !D.getElementById('voz').hidden) {
      const dichas = [];
      W.speechSynthesis.getVoices = () => []; W.speechSynthesis.cancel = () => {};
      W.speechSynthesis.speak = u => { dichas.push(u.text); setTimeout(() => u.onend && u.onend(), 5); };
      W.scrollTo(0, 0); await espera(200);
      D.getElementById('voz').click();
      await espera(5000);
      const arabe = dichas.some(t => /[\\u0600-\\u06FF]/.test(t)), marcas = dichas.some(t => /\\[[EDPOX]\\]/.test(t));
      // una cita de aleya se dice entera («7, 180»), nunca partida en «7:» y «180»; el pie de la figura no se lee
      const partida = dichas.some((t, i) => /\\d:$/.test(t) && /^\\d/.test(dichas[i + 1] || '') || /^(º|os )/.test(t) || /(^|\\s)(n|cap|p|pp)\\.$/.test(t)), pie = dichas.some(t => / · · /.test(t));
      out.push(`voz=${dichas.length} arabe=${arabe} marcas=${marcas} partida=${partida} pie=${pie}`);
      // leyendo una tarjeta de escena, la tarjeta queda por debajo de la figura fija
      const paso = D.querySelector('.escena[data-tipo] .paso p');
      if (paso) {
        const us = [...D.querySelectorAll('#texto h2, #texto h3, #texto p, #texto li')];
        W.scrollBy = o => W.scrollTo(0, W.scrollY + o.top);   // sin el desplazamiento suave
        W.scrollTo(0, paso.getBoundingClientRect().top + W.scrollY - 60); await espera(300);
        D.querySelector('.repro [data-r=mas]').click(); D.querySelector('.repro [data-r=aqui]').click();
        await espera(400);
        const leida = D.querySelector('.voz-actual');
        if (leida && leida.closest('.paso')) {
          W.speechSynthesis.speak = () => {};
          const fija = leida.closest('.escena').querySelector('.fija');
          W.document.querySelector('.repro [data-r=etq]').click(); await espera(1200);
          out.push(`tapada=${leida.getBoundingClientRect().top < fija.getBoundingClientRect().bottom - 2}`);
        }
      }
      W.document.querySelector('.repro [data-r=fin]').click();
    } else out.push('voz=sin');
  } catch (x) { errores.push(String(x)); }
  out.push(`errores=${JSON.stringify(errores)}`);
  document.getElementById('o').textContent = 'RESULTADO ' + out.join(' ');
});
</script></body></html>"""


def probar(pag, puerto, perfil):
    sonda = os.path.join(AQUI, '_sonda_libro.html')
    open(sonda, 'w', encoding='utf-8').write(SONDA.replace('PAGINA', pag))
    try:
        r = subprocess.run(['google-chrome', '--headless=new', '--disable-gpu', '--no-sandbox', f'--user-data-dir={perfil}',
                            '--enable-logging=stderr', '--v=0', '--virtual-time-budget=120000', '--dump-dom',
                            f'http://127.0.0.1:{puerto}/_sonda_libro.html'], capture_output=True, text=True, timeout=240)
    finally:
        os.remove(sonda)
    m = re.search(r'RESULTADO ([^<]*)', r.stdout)
    errores_consola = [l for l in r.stderr.splitlines() if re.search(r'Uncaught|TypeError|ReferenceError|SyntaxError', l)]
    return (m[1] if m else 'SIN RESULTADO'), errores_consola


def main():
    pags = sys.argv[1:] or ['index'] + sorted(f[:-5] for f in os.listdir(os.path.join(AQUI, 'libro')) if re.fullmatch(r'(\d\d|[a-f])\.html', f))
    puerto = libre()
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(puerto), '--bind', '127.0.0.1'], cwd=AQUI,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1)
    fallan = []
    try:
        with tempfile.TemporaryDirectory() as perfil:
            for p in pags:
                res, err = probar(p, puerto, perfil)
                m = re.search(r'escenas=(\d+) dibujadas=(\d+) cambian=(\d+)', res)
                bien = (m and m[1] == m[2] == m[3] and 'MAL' not in res and 'errores=[]' in res and not err
                        and not re.search(r'(arabe|marcas|partida|pie|tapada)=true', res)
                        and (p == 'index' or re.search(r'voz=(\d+)', res) and int(re.search(r'voz=(\d+)', res)[1]) > 3))
                print(('ok   ' if bien else 'MAL  ') + p + ': ' + res + (f' consola={err[:2]}' if err else ''))
                if not bien:
                    fallan.append(p)
    finally:
        srv.terminate()
    print('todo bien' if not fallan else f'fallan: {fallan}')
    sys.exit(1 if fallan else 0)


if __name__ == '__main__':
    main()
