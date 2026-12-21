# Prueba de la tablilla en escritorio (tablilla.html, ventana de 1400 × 900) en Chrome sin cabeza: al pasar el ratón por la lista,
# la ficha cambia de Nombre pero la lista no se mueve (antes la ficha iba encima, crecía y la empujaba: la fila bajo el
# cursor cambiaba y todo titilaba). La ficha va debajo de la lista. Y los caminos: sin el trazado paso a paso (play), la
# tablilla empieza solo con las letras; «Caminos» los muestra todos, y un filtro elegido (un color, una familia) solo los suyos.
# Y la línea «En los Awrād» de la ficha abre su oración en la lectura «La semana». La raíz del sitio (index.html) lleva al
# libro, y una dirección vieja de la tablilla (index.html?n=…), a tablilla.html.
#   python3 arte/prueba_tablilla.py
import os, re, subprocess, sys, tempfile, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prueba_datos import libre, abrir, AQUI

SONDA = """<!DOCTYPE html><html><head><meta charset="utf-8"></head><body style="margin:0">
<iframe id="f" src="tablilla.html" width="1400" height="900" style="border:0"></iframe><pre id="o"></pre>
<script>
const f = document.getElementById('f'), out = [], espera = ms => new Promise(r => setTimeout(r, ms));
f.addEventListener('load', async () => {
  const W = f.contentWindow, D = W.document, errores = [];
  W.addEventListener('error', e => errores.push(e.message));
  try {
    await espera(500);
    const lista = D.getElementById('lista'), caja = D.getElementById('ficha-caja');
    const filas = [...lista.querySelectorAll('.fila:not(.fuera)')], umbral = lista.querySelectorAll('.fila.fuera').length;   // los del umbral, en su lectura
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
    lista.dispatchEvent(new W.PointerEvent('pointerleave', {pointerType: 'mouse'}));
    await espera(50);
    // los caminos que se ven en la tablilla
    const vistos_t = () => [...D.querySelectorAll('#tabla .nombre')].filter(g => W.getComputedStyle(g).display !== 'none').length;
    const filas_v = () => filas.filter(b => !b.closest('li').hidden).length;
    const caminos = D.getElementById('solo'), chips = [...D.querySelectorAll('#filtros .chip')];
    const al_abrir = vistos_t(), sin_play = !D.getElementById('play') && !D.getElementById('paso');
    const apagados = chips.every(c => c.getAttribute('aria-pressed') === 'false');
    caminos.click(); const todos = vistos_t(); caminos.click(); const otra_vez = vistos_t();
    const c0 = chips[0], n0 = +c0.querySelector('small').textContent;
    c0.click(); const con_uno = [vistos_t(), filas_v()];
    chips[1].click(); const n1 = +chips[1].querySelector('small').textContent, con_dos = vistos_t();
    chips[1].click(); c0.click(); const sin_ninguno = [vistos_t(), filas_v()];
    out.push(`sin_play=${sin_play ? 'bien' : 'MAL'} al_abrir=${al_abrir}${al_abrir ? ' MAL' : ''} filtros_apagados=${apagados ? 'bien' : 'MAL'} ` +
             `caminos=${todos}/${otra_vez}${todos === filas.length && !otra_vez ? '' : ' MAL'} ` +
             `un_color=${con_uno}${con_uno[0] === n0 && con_uno[1] === n0 ? '' : ' MAL'} dos=${con_dos}${con_dos === n0 + n1 ? '' : ' MAL'} ` +
             `ninguno=${sin_ninguno}${!sin_ninguno[0] && sin_ninguno[1] === filas.length ? '' : ' MAL'}`);
    out.push(`umbral_en_lista=${umbral}${umbral === 0 ? '' : ' MAL'} filas=${filas.length} fichas=${vistos.size}${vistos.size < 40 ? ' MAL' : ''} ` +
             `mueve=${mueve.length ? mueve.slice(0, 5).join(',') + ' MAL' : 0} ficha_debajo=${debajo ? 'bien' : 'MAL'} ` +
             `alto_ficha=${altos.size === 1 ? 'fijo' : 'cambia MAL'}`);
    // los Awrād: la ficha de un Nombre que se invoca en ellos lleva su línea, y el enlace abre la lectura «La semana»
    const hadi = filas.find(b => /al-Hādī/.test(b.textContent));
    hadi.click(); await espera(50);
    lista.dispatchEvent(new W.PointerEvent('pointerleave', {pointerType: 'mouse'})); await espera(50);
    const enlace = [...D.querySelectorAll('#ficha .enlace')].find(e => /víspera del domingo/.test(e.textContent));
    enlace?.click(); await espera(100);
    const semana = D.querySelector('#ficha h2')?.textContent || '';
    out.push(`awrad=${enlace ? 'bien' : 'MAL'} semana=${/víspera del domingo/i.test(semana) ? 'bien' : 'MAL'} [${semana}]`);
    // la ficha de una casilla da su letra en las Futūḥāt; una lectura de casillas (sin Nombres) las enciende
    D.querySelector('#tabla .casillas rect').dispatchEvent(new W.MouseEvent('click', {bubbles: true})); await espera(50);
    const fut = /Futūḥāt de Ibn ʿArabī, la .* es de .*; en al-Būnī, de/.test(D.getElementById('ficha').textContent);
    [...D.querySelectorAll('button')].find(b => b.textContent.trim() === 'Lecturas')?.click(); await espera(50);
    const siete = [...D.querySelectorAll('button[data-lectura]')].find(b => /Siete esferas/.test(b.textContent));
    siete?.click(); await espera(50);
    const lit = D.querySelectorAll('#tabla .letras text.lit').length;
    out.push(`futuhat=${fut ? 'bien' : 'MAL'} celdas=${lit}${lit === 68 ? '' : ' MAL'}`);
    // las lecturas, en tres apartados (las de letras, las de Nombres, la lista agrupada); las de letras encienden con
    // halo; la lectura 5.0 sigue siendo la alif (las direcciones ?l=i.j no cambian)
    const halo = () => D.getElementById('tabla').classList.contains('halo');
    const conHalo = halo();
    const ap = [...D.querySelectorAll('#lista li.apartado')].map(x => x.textContent.trim());
    const deLetras = [], cab = [...D.querySelectorAll('#lista > li')];
    let enLetras = false;
    for (const li of cab) { if (li.classList.contains('apartado')) enLetras = li.textContent.trim() === 'Las letras';
      else if (enLetras) deLetras.push(li.querySelector('summary')?.textContent || ''); }
    const encuentro = [...D.querySelectorAll('button[data-lectura]')].find(b => b.closest('details')?.querySelector('summary').textContent.startsWith('Los encuentros'));
    encuentro?.click(); await espera(50);
    const sinHalo = !halo(), alif = /alif/.test(D.querySelector('button[data-lectura="5.0"]')?.textContent || '');
    const bienAp = JSON.stringify(ap) === JSON.stringify(['Las letras', 'Los Nombres en la tablilla', 'La lista agrupada', 'En el umbral'])
      && deLetras.some(t => t.startsWith('El alfabeto')) && deLetras.some(t => t.startsWith('Los mundos')) && !deLetras.some(t => t.startsWith('Los encuentros'));
    out.push(`apartados=${bienAp ? 'bien' : 'MAL'} halo=${conHalo && sinHalo && alif ? 'bien' : 'MAL'} [${ap}]`);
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
            # la raíz del sitio lleva al libro; una dirección vieja de la tablilla (index.html?n=…), a la tablilla
            raiz, vieja = (abrir(f'http://127.0.0.1:{puerto}/{q}', perfil)[0] for q in ('', '?n=1'))
        m = re.search(r'RESULTADO ([^<]*)', r.stdout)
        res = m[1] if m else 'SIN RESULTADO'
        res += ' raiz=' + ('libro' if 'tapa-libro' in raiz else 'MAL') + ' vieja=' + ('tablilla' if 'id="tabla"' in vieja else 'MAL')
    finally:
        srv.terminate()
        os.remove(sonda)
    bien = 'MAL' not in res and 'errores=[]' in res and m
    print(('ok   ' if bien else 'MAL  ') + 'escritorio: ' + res)
    print('todo bien' if bien else 'falla')
    sys.exit(0 if bien else 1)


if __name__ == '__main__':
    main()
