# Prueba de las fichas de las letras (lectura «El alfabeto» de la tablilla de los 99; docs/2026-12-28-fichas-de-las-letras-
# diseno.md) en Chrome sin cabeza: cinco apartados plegables, el primero abierto (el quinto, «Tres, siete, diez y doce», con la
# mansión, el signo y enlaces que encienden la letra); en «En los Nombres», las listas de los que
# empiezan con la letra, la llevan dentro o acaban en ella, las mismas que se calculan aquí desde build/lista.json (al-Wadūd
# una sola vez en «dentro» de la wāw; Mālik al-Mulk empieza con la mīm y lleva la alif dentro); un Nombre de fuera tocado
# abre su ficha y la flecha vuelve a la letra; la hamza no apaga la tablilla; la ficha de una casilla enlaza con la de su
# letra; la lista de la hamza trae todos los que empiezan con alif (salvo Allāh) y cada hamza de un Nombre; pasar el
# ratón por la tablilla no cierra el apartado abierto; ninguna cita sale dos veces en un apartado; en la lista, «El alfabeto»
# abre con «Lo común a las letras», la hamza y las tres vocales (u, a, i), y la alif sigue en ?l=0.0; cada vocal, cuatro
# apartados y los Nombres que la llevan sola, los mismos que se calculan aquí de la transliteración; ningún error.
#   python3 arte/prueba_letras.py
import json, os, re, subprocess, sys, tempfile, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from prueba_datos import libre, AQUI
import alfabeto as A


def esperado(l):
    """Las listas de una letra, calculadas aparte desde build/lista.json."""
    N = json.load(open(os.path.join(AQUI, '..', 'build', 'lista.json'), encoding='utf-8'))['nombres']
    return {'empiezan': sorted(x['tr'] for x in N if x['letras'][0] == l),
            'dentro': sorted(x['tr'] for x in N if l in x['letras'][1:-1]),
            'terminan': sorted(x['tr'] for x in N if len(x['letras']) > 1 and x['letras'][-1] == l)}


def solo_con(v):
    """Los Nombres que llevan esa vocal, breve o larga, y ninguna otra, de su transliteración sin el artículo."""
    N = json.load(open(os.path.join(AQUI, '..', 'build', 'lista.json'), encoding='utf-8'))['nombres']
    otras = {'a': 'iuīū', 'i': 'auāàū', 'u': 'aiāàī'}[v]
    return sorted(x['tr'] for x in N if not set(re.sub('^al-', '', x['tr']).lower()) & set(otras))


def inicial_alif():
    """Los Nombres que empiezan con alif (sin el artículo), salvo Allāh: todos llevan la hamza al principio."""
    N = json.load(open(os.path.join(AQUI, '..', 'build', 'lista.json'), encoding='utf-8'))['nombres']
    return [x['tr'] for x in N if x['letras'][0] == 'ا' and x['tr'] != 'Allāh']


def repetidas(L):
    """Las citas «…» que salen dos veces en un mismo apartado de una ficha de letra."""
    out = []
    for s in L:
        for it in s['items']:
            for t, h in it.get('secs', []):
                cs = [c for c in re.findall(r'«([^«»]{12,})»', re.sub(r'<[^>]+>', '', h))]
                out += [(it.get('letra'), t, c[:40]) for c in set(cs) if cs.count(c) > 1]
    return out


def serie(L):
    """El apartado «Tres, siete, diez y doce»: en las 29 letras, con su mansión y su signo (la alif no tiene) y enlaces que
    existen y encienden la letra (la hamza no tiene casillas)."""
    out = []
    ls = [it for s in L for it in s['items'] if len(it.get('letra') or '') == 1 and len(it.get('secs', [])) == 5]
    if len(ls) != 29:
        out.append(f'«Tres, siete, diez y doce» en {len(ls)} letras')
    for it in ls:
        h = it['secs'][4][1]
        refs = [tuple(map(int, r)) for r in re.findall(r'data-lectura="(\d+)\.(\d+)"', h)]
        if ('Su mansión de la Luna' in h) != (it['letra'] != 'ا'):
            out.append(f'{it["letra"]}: su mansión')
        if [L[i]['items'][j]['titulo'] for i, j in refs[:1]] != ['Una costumbre más antigua']:
            out.append(f'{it["letra"]}: sin la costumbre')
        for i, j in refs[1:]:
            if L[i]['titulo'] != 'Tres, siete, diez y doce' or it['letra'] != 'ء' and it['letra'] not in L[i]['items'][j]['nota']:
                out.append(f'{it["letra"]}: el enlace {i}.{j}')
        if len(refs) < 2:
            out.append(f'{it["letra"]}: sin enlaces')
    return out


def contradice(L):
    """Lo que el texto de «En los Nombres» o de «Números» dice en contra de lo que la ficha muestra encima."""
    out = []
    for s in L:
        for it in s['items']:
            if not it.get('letra'):
                continue
            h, e = re.sub(r'<[^>]+>', '', it['secs'][1][1]), it['listas']['empiezan']
            if e and re.search(r'Ningún Nombre empieza', h) or len(e) > 1 and re.search(r'único de la lista que empieza', h):
                out.append(f'{it["letra"]}: el texto niega la lista de los que empiezan con ella ({len(e)})')
            if it['letra'] == 'غ' and 'gente de las luces, mil' not in it['secs'][2][1]:
                out.append('غ: la frase del número se corta antes del valor occidental')
    return out


def lecturas():
    s = open(os.path.join(AQUI, 'datos.js'), encoding='utf-8').read()
    i = s.index('const TABLILLAS = ') + len('const TABLILLAS = ')
    return json.loads(s[i:s.index(';\n', i)])['noventa']['lecturas']


SONDA = """<!DOCTYPE html><html><head><meta charset="utf-8"></head><body style="margin:0">
<iframe id="f" src="tablilla.html" width="1400" height="900" style="border:0"></iframe><pre id="o"></pre>
<script>
const f = document.getElementById('f'), espera = ms => new Promise(r => setTimeout(r, ms)), R = {};
f.addEventListener('load', async () => {
  const W = f.contentWindow, D = W.document, errores = [];
  W.addEventListener('error', e => errores.push(e.message));
  const abrir = async ref => { const b = D.createElement('button'); b.dataset.lectura = ref; D.body.append(b); b.click(); b.remove(); await espera(150); };
  const listas = () => Object.fromEntries([...D.querySelectorAll('#ficha [data-lista]')].map(p =>
    [p.dataset.lista, [...p.querySelectorAll('button')].map(b => b.querySelector('i')?.textContent || '')]));
  try {
    await espera(500);
    for (const [l, ref] of Object.entries(REFS)) {
      await abrir(ref);
      const secs = [...D.querySelectorAll('#ficha details.ficha-sec')];
      R[l] = {secs: secs.length, abierto: secs[0]?.open === true && secs.slice(1).every(d => !d.open), listas: listas(),
              svg_enfoque_vacio: D.querySelector('svg').classList.contains('enfoque') && !D.querySelector('svg .lit')};
    }
    // un Nombre de fuera, desde la ficha de la rāʾ, y la flecha de vuelta
    await abrir(REFS['ر']);
    const titulo = () => D.querySelector('#ficha h2')?.textContent;
    const letra = titulo(), fb = D.querySelector('#ficha [data-lista] button[data-fuera]');
    fb.click(); await espera(150);
    const nombre = titulo();
    D.querySelector('.atras').click(); await espera(150);
    R.vuelta = {letra, nombre, de_nuevo: titulo(), fuera: fb.querySelector('i').textContent};
    // la ficha de una casilla, con su enlace a la letra
    D.querySelector('.casillas rect').dispatchEvent(new W.MouseEvent('click', {bubbles: true})); await espera(150);
    R.casilla = !!D.querySelector('#ficha button[data-lectura]');
    // pasar el ratón por la tablilla no cierra el apartado que se abrió en la ficha de una letra
    await abrir(REFS['ر']);
    D.querySelectorAll('#ficha details.ficha-sec')[1].querySelector('summary').click(); await espera(100);
    const h = D.querySelector('.casillas rect'), pe = t => h.dispatchEvent(new W.PointerEvent(t, {pointerType: 'mouse'}));
    pe('pointerenter'); await espera(100); pe('pointerleave'); await espera(150);
    R.memoria = [...D.querySelectorAll('#ficha details.ficha-sec')].map(d => d.open);
    // en la lista de las lecturas, «El alfabeto» abre con «Lo común a las letras» y la hamza, y la alif sigue en 0.0
    D.querySelector('[data-modo="lecturas"]').click(); await espera(150);
    const alf = [...D.querySelectorAll('#lista details')].find(d => d.querySelector('summary').textContent.startsWith('El alfabeto'));
    R.orden = [...alf.querySelectorAll('button.lectura')].slice(0, 6).map(b => [b.dataset.lectura, b.textContent.trim().slice(0, 25)]);
    R.errores = errores;
  } catch (e) { R.excepcion = String(e); }
  document.getElementById('o').textContent = 'RESULTADO ' + JSON.stringify(R);
});
</script></body></html>"""


def main():
    L = lecturas()
    i_alf = next(i for i, s in enumerate(L) if s['titulo'] == 'El alfabeto')
    items = L[i_alf]['items']
    pos = {it.get('letra'): j for j, it in enumerate(items)}
    refs = {l: f'{i_alf}.{pos[l]}' for l in 'روما' if l in pos} | {'ء': f'{i_alf}.{pos.get("ء", -1)}'} | \
        {v: f'{i_alf}.{next((j for j, it in enumerate(items) if it.get("vocal") == v), -1)}' for v in 'uai'}
    puerto = libre()
    sonda = os.path.join(AQUI, '_sonda_letras.html')
    open(sonda, 'w', encoding='utf-8').write(SONDA.replace('REFS', json.dumps(refs)))
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(puerto), '--bind', '127.0.0.1'], cwd=AQUI,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        time.sleep(1)
        with tempfile.TemporaryDirectory() as perfil:
            r = subprocess.run(['google-chrome', '--headless=new', '--disable-gpu', '--no-sandbox', f'--user-data-dir={perfil}',
                                '--window-size=1400,1000', '--virtual-time-budget=15000', '--dump-dom',
                                f'http://127.0.0.1:{puerto}/_sonda_letras.html'], capture_output=True, text=True, timeout=120)
    finally:
        srv.terminate()
        os.remove(sonda)
    m = re.search(r'RESULTADO (\{.*?\})</pre>', r.stdout.replace('&quot;', '"').replace('&amp;', '&'), re.S)
    R = json.loads(m[1]) if m else {}
    mal = [f'cita repetida en un apartado: {x}' for x in repetidas(L)] + contradice(L) + serie(L)
    if not R or 'excepcion' in R:
        mal.append(f'la sonda no acabó: {R.get("excepcion", "sin resultado")}')
    else:
        for l in 'روم':
            x = R[l]
            if x['secs'] != 5 or not x['abierto']:
                mal.append(f'{l}: {x["secs"]} apartados, el primero abierto: {x["abierto"]}')
            for k, v in esperado(l).items():
                if sorted(x['listas'].get(k, [])) != v:
                    mal.append(f'{l}, {k}: {len(x["listas"].get(k, []))} botones; se esperan {len(v)}')
        for v in 'uai':
            if R[v]['secs'] != 4 or not R[v]['abierto'] or R[v]['svg_enfoque_vacio'] or sorted(R[v]['listas'].get('solas', [])) != solo_con(v):
                mal.append(f'la vocal {v}: {R[v]}; se esperan {len(solo_con(v))} con ella sola')
        if R['و']['listas'].get('dentro', []).count('al-Wadūd') != 1:
            mal.append('al-Wadūd no sale una vez en «dentro» de la wāw')
        if 'Mālik al-Mulk' not in R['م']['listas'].get('empiezan', []) or 'Mālik al-Mulk' not in R['ا']['listas'].get('dentro', []):
            mal.append('Mālik al-Mulk: no empieza con la mīm o no lleva la alif dentro')
        if R['ء']['svg_enfoque_vacio'] or R['ء']['secs'] != 5:
            mal.append(f'la hamza: {R["ء"]}')
        hz = R['ء']['listas']
        falta = [t for t in inicial_alif() if t not in hz.get('empiezan', [])]
        if falta or 'al-Alīm al-Ajḏ' not in hz.get('dentro', []):
            mal.append(f'la hamza: faltan en «empiezan» {falta}; al-Alīm al-Ajḏ en «dentro»: {"al-Alīm al-Ajḏ" in hz.get("dentro", [])}')
        if R.get('memoria', [None, None])[1] is not True:
            mal.append(f'al pasar el ratón por la tablilla se cierra el apartado abierto: {R.get("memoria")}')
        v = R['vuelta']
        if not (v['nombre'] == v['fuera'] and v['de_nuevo'] == v['letra'] != v['nombre']):
            mal.append(f'el Nombre de fuera y la vuelta: {v}')
        if not R['casilla']:
            mal.append('la ficha de una casilla no enlaza con su letra')
        o = R.get('orden', [])
        if not (len(o) == 6 and all(p in x[1] for p, x in zip(('Lo común', 'hamza', 'ḍamma', 'fatḥa', 'kasra', 'alif'), o)) and
                o[1][0] == f'{i_alf}.28' and o[0][0] == f'{i_alf}.29' and o[5][0] == f'{i_alf}.0'):
            mal.append(f'el orden de «El alfabeto» en la lista: {o}')
        if R['errores']:
            mal.append(f'errores: {R["errores"]}')
    print('\n'.join(mal) if mal else 'todo bien')
    return not mal


if __name__ == '__main__':
    sys.exit(0 if main() else 1)
