# Prueba de la tablilla en escritorio (tablilla.html, ventana de 1400 × 900) en Chrome sin cabeza: al pasar el ratón por la lista,
# la ficha cambia de Nombre pero la lista no se mueve (antes la ficha iba encima, crecía y la empujaba: la fila bajo el
# cursor cambiaba y todo titilaba). La ficha va debajo de la lista. Y los caminos: sin el trazado paso a paso (play), la
# tablilla empieza solo con las letras; «Caminos» los muestra todos, y un filtro elegido (un color, una familia) solo los suyos.
# Y la línea «En los Awrād» de la ficha abre su oración en la lectura «La semana». Todo eso, en la de los 99, la única desde el
# 2026-12-22 (la de 19 × 19 salió del proyecto).
# La raíz del sitio (index.html) lleva al libro, y una dirección vieja de la tablilla (index.html?n=…), a tablilla.html;
# tablilla.html sin nada abre la de los 99 (sus 99 Nombres, sin aleya ni franja de tablillas; los botones Mapa, Caminos, Nombres y Raíces); las direcciones viejas de la de 19 × 19 (?t=principal,
# ?t=raices) abren la de los 99 o su capa de raíces, y su ?n= de un Nombre que no está en ella, su ficha de fuera, sin errores. La de los 99 lleva también las lecturas del libro, detrás de sus
# siete de antes (sus ?t=noventa&l=i.j no cambian), y una dirección ?t=noventa&l=i.j abre la entrada que dice.
#   python3 arte/prueba_tablilla.py
import json, os, re, subprocess, sys, tempfile, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prueba_datos import libre, abrir, AQUI

SONDA = """<!DOCTYPE html><html><head><meta charset="utf-8"></head><body style="margin:0">
<iframe id="f" src="tablilla.html?t=noventa" width="1400" height="900" style="border:0"></iframe><pre id="o"></pre>
<script>
const f = document.getElementById('f'), out = [], espera = ms => new Promise(r => setTimeout(r, ms));
f.addEventListener('load', async () => {
  const W = f.contentWindow, D = W.document, errores = [];
  W.addEventListener('error', e => errores.push(e.message));
  try {
    await espera(500);
    const lista = D.getElementById('lista'), caja = D.getElementById('ficha-caja');
    const filas = [...lista.querySelectorAll('.fila:not(.fuera)')], fuera0 = lista.querySelectorAll('.fila.fuera').length;   // los de fuera, al final
    const nFuera = W.eval('TABLILLAS').noventa.fuera.length;
    const fuera_v = () => [...lista.querySelectorAll('.fila.fuera')].filter(b => !b.closest('li').hidden).length;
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
    c0.click(); const con_uno = [vistos_t(), filas_v()], fuera_con_uno = fuera_v();
    chips[1].click(); const n1 = +chips[1].querySelector('small').textContent, con_dos = vistos_t();
    chips[1].click(); c0.click(); const sin_ninguno = [vistos_t(), filas_v()], fuera_sin = fuera_v();
    out.push(`sin_play=${sin_play ? 'bien' : 'MAL'} al_abrir=${al_abrir}${al_abrir ? ' MAL' : ''} filtros_apagados=${apagados ? 'bien' : 'MAL'} ` +
             `caminos=${todos}/${otra_vez}${todos === filas.length && !otra_vez ? '' : ' MAL'} ` +
             `un_color=${con_uno}${con_uno[0] === n0 && con_uno[1] === n0 ? '' : ' MAL'} dos=${con_dos}${con_dos === n0 + n1 ? '' : ' MAL'} ` +
             `ninguno=${sin_ninguno}${!sin_ninguno[0] && sin_ninguno[1] === filas.length ? '' : ' MAL'}`);
    // los de fuera no tienen color ni sello: con un filtro no se ven, y sin él, sí (2026-12-23)
    out.push(`fuera_en_lista=${fuera0}${fuera0 === nFuera && nFuera ? '' : ' MAL'} fuera_con_filtro=${fuera_con_uno}${fuera_con_uno ? ' MAL' : ''} ` +
             `fuera_sin_filtro=${fuera_sin}${fuera_sin === nFuera ? '' : ' MAL'} filas=${filas.length} fichas=${vistos.size}${vistos.size < 40 ? ' MAL' : ''} ` +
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
    // ← vuelve a la ficha anterior (2026-12-27, a petición del usuario): de «La semana», a la de al-Hādī
    const atras = caja.querySelector('.atras'), con_atras = !atras.hidden;
    atras.click(); await espera(50);
    out.push(`atras=${con_atras && /al-Hādī/.test(D.querySelector('#ficha h2')?.textContent || '') ? 'bien' : 'MAL'}`);
    // las relaciones (2026-12-27): en la ficha de al-Ḥayy, «3 aleyas» abre «Las parejas del Corán», y en «En las lecturas de
    // la tablilla», «1 · El Viviente» abre «Las madres de los Nombres»
    const hayy = filas.find(b => /al-Ḥayy/.test(b.textContent));
    hayy.click(); await espera(50);
    const aleyas = [...D.querySelectorAll('#ficha .enlace')].find(e => e.textContent === '3 aleyas');
    aleyas?.click(); await espera(50);
    const corN = D.querySelector('#ficha h2')?.textContent || '';
    caja.querySelector('.atras').click(); await espera(50);
    const madre = [...D.querySelectorAll('#ficha .enlace[data-lectura]')].find(e => e.textContent === '1 · El Viviente');
    madre?.click(); await espera(50);
    const madN = D.querySelector('#ficha h2')?.textContent || '';
    out.push(`relaciones=${/al-Ḥayy.*al-Qayyūm/.test(corN) && /El Viviente/.test(madN) ? 'bien' : `MAL[${corN}|${madN}]`}`);
    // la voz de la ficha (voz.js, 2026-12-30, a petición del usuario), con una síntesis simulada: el icono lee los textos de
    // al-Ḥayy hasta el final y despliega sus apartados; no dice árabe, ni referencias entre paréntesis, ni fuentes, ni los
    // apartados que son listas; pasar el ratón por otro Nombre no la cambia, y abrir otra ficha la calla
    const S = W.speechSynthesis, dichas = [], voz = caja.querySelector('.voz');
    let ms = 1;
    S.getVoices = () => []; S.cancel = () => {}; S.speak = u => { dichas.push(u.text); setTimeout(() => u.onend(), ms); };
    const h2v = () => D.querySelector('#ficha h2')?.textContent, lee = () => voz?.getAttribute('aria-pressed') === 'true';
    if (h2v() !== 'al-Ḥayy') hayy.click();
    await espera(50); caja.scrollTop = 0; voz?.click(); await espera(20);
    const leia = lee(); filas[0].dispatchEvent(new W.PointerEvent('pointerover', {bubbles: true, pointerType: 'mouse'})); await espera(20);
    const quieta = h2v() === 'al-Ḥayy'; lista.dispatchEvent(new W.PointerEvent('pointerleave', {pointerType: 'mouse'}));
    for (let i = 0; i < 200 && lee(); i++) await espera(50);
    const todo_v = dichas.join(' | '), cuerpo_v = [...D.querySelectorAll('#ficha .significado p')], ultima = dichas.at(-1);
    const mal_v = {empieza: !leia || dichas[0] !== 'al-Hayy', cambia: !quieta, no_acaba: lee(), pocas: dichas.length < 40,
      arabe: /[\u0600-\u06FF]/.test(todo_v), referencias: /\([^()]*\d[^()]*\)|\(Fut|Fut\.\s*\|/.test(todo_v), listas: /Fuentes:|Nombres cercanos|En las lecturas/.test(todo_v),
      plegados: cuerpo_v.some(p => !p.getClientRects().length), vacias: dichas.some(t => !/[a-zá-úñ]/i.test(t))};
    // desde lo que se ve: con «Las letras» arriba, empieza por ahí; y al abrir otra ficha, se calla
    ms = 60; dichas.length = 0;
    const letras_v = [...D.querySelectorAll('#ficha .ficha-sec h3')].find(h => h.textContent === 'Las letras');
    caja.scrollTop += letras_v.getBoundingClientRect().top - caja.getBoundingClientRect().top - 60;
    voz?.click(); await espera(30); mal_v.desde = dichas[0] !== 'Las letras' ? dichas[0] || 'nada' : false;
    hadi.click(); await espera(30); const callada = dichas.length; await espera(300);
    mal_v.sigue = lee() || dichas.length !== callada;
    const malos_v = Object.entries(mal_v).filter(([, v]) => v).map(([k, v]) => v === true ? k : `${k}:${v}`);
    out.push(`voz=${malos_v.length ? `MAL[${malos_v}]` : 'bien'} [acaba: ${ultima}]`);
    // la ficha de una casilla da su letra en las Futūḥāt; una lectura de casillas (sin Nombres) las enciende
    D.querySelector('#tabla .casillas rect').dispatchEvent(new W.MouseEvent('click', {bubbles: true})); await espera(50);
    const fut = /Futūḥāt de Ibn ʿArabī, la .* es de .*; en al-Būnī, de/.test(D.getElementById('ficha').textContent);
    // los de fuera, al final de «Por color» y de «Por sello» (2026-12-23, a petición del usuario): la búsqueda los filtra y
    // cada uno abre su ficha
    const busca = D.getElementById('busca');
    busca.value = 'Allah'; busca.dispatchEvent(new W.Event('input')); await espera(30);
    const f_vis = [...lista.querySelectorAll('.fila.fuera')].filter(b => !b.closest('li').hidden);
    const allah = f_vis.find(b => /^Allāh/.test(b.textContent));
    // el buscador no exige la ortografía exacta (buscar.js, 2026-12-27): «jabbar» halla a al-Ŷabbār, y «khaliq», a al-Jāliq
    const vis = () => [...lista.querySelectorAll('li[data-n], .fila.fuera')].filter(e => !(e.closest('li') || e).hidden).map(e => e.textContent);
    busca.value = 'jabbar'; busca.dispatchEvent(new W.Event('input')); await espera(30);
    const v1 = vis();
    busca.value = 'khaliq'; busca.dispatchEvent(new W.Event('input')); await espera(30);
    const v2 = vis();
    out.push(`busca_flexible=${v1.some(t => t.includes('al-Ŷabbār')) && v1.length < 10 && v2.some(t => t.includes('al-Jāliq')) && v2.length < 10 ? 'bien' : 'MAL'}`);
    busca.value = ''; busca.dispatchEvent(new W.Event('input')); await espera(30);
    allah?.click(); await espera(50);
    const ficha_allah = D.querySelector('#ficha h2')?.textContent || '';
    D.querySelector('[data-modo="sellos"]').click(); await espera(50);
    const lis = [...lista.querySelectorAll(':scope > li')], f_sello = lista.querySelectorAll('.fila.fuera').length;
    const al_final = lis.length > nFuera && lis.slice(-nFuera).every(li => li.querySelector('.fila.fuera'));
    D.querySelector('[data-modo="colores"]').click(); await espera(50);
    out.push(`fuera_busca=${f_vis.length}${allah && f_vis.length < nFuera ? '' : ' MAL'} fuera_ficha=${/Allāh/.test(ficha_allah) ? 'bien' : 'MAL'} ` +
             `fuera_sello=${f_sello}${f_sello === nFuera && al_final ? '' : ' MAL'}`);
    [...D.querySelectorAll('button')].find(b => b.textContent.trim() === 'Lecturas')?.click(); await espera(50);
    const siete = [...D.querySelectorAll('button[data-lectura]')].find(b => /Siete esferas/.test(b.textContent));
    siete?.click(); await espera(50);
    const lit = D.querySelectorAll('#tabla .letras text.lit').length;
    const siete_n = W.eval('TABLILLAS').noventa.lecturas.flatMap(s => s.items).find(i => /Siete esferas/.test(i.titulo))?.celdas?.length;
    out.push(`futuhat=${fut ? 'bien' : 'MAL'} celdas=${lit}${lit && lit === siete_n ? '' : ' MAL'}`);
    // las lecturas, en cinco apartados (letras, lugares, número, cielo, la lista agrupada); las de letras encienden con
    // halo; la lectura 0.0 sigue siendo la alif (las direcciones ?l=i.j no cambian)
    const halo = () => D.getElementById('tabla').classList.contains('halo');
    const conHalo = halo();
    const ap = [...D.querySelectorAll('#lista li.apartado')].map(x => x.textContent.trim());
    const deLetras = [], cab = [...D.querySelectorAll('#lista > li')];
    let enLetras = false;
    for (const li of cab) { if (li.classList.contains('apartado')) enLetras = li.textContent.trim() === 'Las letras';
      else if (enLetras) deLetras.push(li.querySelector('summary')?.textContent || ''); }
    const encuentro = [...D.querySelectorAll('button[data-lectura]')].find(b => b.closest('details')?.querySelector('summary').textContent.startsWith('Los encuentros'));
    encuentro?.click(); await espera(50);
    const sinHalo = !halo(), alif = /alif/.test(D.querySelector('button[data-lectura="0.0"]')?.textContent || '');
    const bienAp = JSON.stringify(ap) === JSON.stringify(['Las letras', 'Los lugares', 'El número', 'El cielo', 'La lista agrupada'])
      && deLetras.some(t => t.startsWith('El alfabeto')) && deLetras.some(t => t.startsWith('Los mundos')) && !deLetras.some(t => t.startsWith('Los encuentros'));
    out.push(`apartados=${bienAp ? 'bien' : 'MAL'} halo=${conHalo && sinHalo && alif ? 'bien' : 'MAL'} [${ap}]`);
  } catch (x) { errores.push(String(x)); }
  out.push(`errores=${JSON.stringify(errores)}`);
  document.getElementById('o').textContent = 'RESULTADO ' + out.join(' ');
});
</script></body></html>"""

# la de los 99: las siete de antes (índices 0 a 6) y, de las del libro, la primera y la última
SIETE = ['El alfabeto', 'Los encuentros', 'Las parejas', 'Los parientes por el número', 'Los ecos', 'El cielo', 'Los arcanos']
L99 = ('?t=noventa&l=0.0', '?t=noventa&l=7.4', '?t=noventa&l=18.26')
LF = ['?l=25.6', '?l=25.12', '?l=25.16', '?l=7.7']   # el corazón, los dos círculos, el molde del dominio y las esquinas en equis
_d = open(os.path.join(AQUI, 'datos.js'), encoding='utf-8').read()
TAB = json.loads(re.search(r'^const TABLILLAS = (.*?);$', _d, re.M | re.S)[1])
_NL = len(TAB['noventa']['lecturas'])   # las lecturas de datos.js; detrás, las agrupaciones de la lista y «Fuera de esta tablilla»
FUEGO = f'?t=noventa&l={_NL + 4}.0'   # «Por el elemento · Fuego», la quinta agrupación de la lista
FUERA = f'?t=noventa&l={_NL + 7}.0'   # «Fuera de esta tablilla · Todos», la última lectura, detrás de las agrupaciones
TEXTOS = json.loads(re.search(r'^const TEXTOS = (.*?);$', _d, re.M | re.S)[1])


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
            abre = {q: abrir(f'http://127.0.0.1:{puerto}/tablilla.html{q}', perfil)
                    for q in ('', '?n=1', '?n=9', '?t=principal', '?t=principal&n=9', '?t=raices', '?t=raices99', FUEGO, FUERA) + L99 + tuple(LF)}
        m = re.search(r'RESULTADO ([^<]*)', r.stdout)
        res = m[1] if m else 'SIN RESULTADO'
        res += ' raiz=' + ('libro' if 'tapa-libro' in raiz else 'MAL') + ' vieja=' + ('tablilla' if 'id="tabla"' in vieja else 'MAL')
        h1 = lambda q: (re.search(r'<h1>([^<]*)</h1>', abre[q][0]) or [None, ''])[1]
        noventa = h1('') == 'La tabla de los Nombres de Dios' and abre[''][0].count('class="fila"') == 99 and 'aleya' not in abre[''][0] and 'id="tablillas"' not in abre[''][0]
        res += ' por_defecto=' + ('los99' if noventa else f'MAL[{h1("")}]')
        # al-ʿAdl (n 1) está en ella; Allāh (n 9) no: su ?n= abre su ficha de fuera, que dice que es de la extensión de la lista
        allah = all('<h2>Allāh</h2>' in abre[q][0] and 'Es de la extensión de la lista (n.º 12 de 270)' in abre[q][0] for q in ('?n=9', '?t=principal&n=9'))
        res += ' viejas=' + ('los99' if h1('?n=1') == h1('?t=principal') == h1('') and '<h2>al-ʿAdl' in abre['?n=1'][0] and allah else 'MAL')
        res += ' capas=' + ('bien' if all('Las raíces del Corán' in h1(q) for q in ('?t=raices', '?t=raices99'))
                            and re.search(r'<a href="\?" aria-current="page">Nombres', abre[''][0])
                            and re.search(r'<a href="\?t=raices99" aria-current="page">Raíces', abre['?t=raices99'][0]) else 'MAL')
        # los botones, en el orden que pidió el usuario; el pie, con su cursiva y sin etiquetas a la vista
        nav = re.findall(r'<(?:a|button)[^>]*>([^<]+)<', re.search(r'<nav class="capas".*?</nav>', abre[''][0], re.S)[0])
        res += ' botones=' + ('bien' if nav == ['Mapa', 'Esfera', 'Caminos', 'Nombres', 'Raíces'] else f'MAL{nav}')
        pie = re.search(r'<footer class="pie".*?</footer>', abre[''][0], re.S)[0]
        res += ' pie=' + ('bien' if '<i>Futūḥāt</i>' in pie and '&lt;' not in pie else 'MAL')
        lec = TAB['noventa']['lecturas']
        h2 = lambda q: re.sub(r'<[^>]+>', '', (re.search(r'<h2[^>]*>(.*?)</h2>', abre[q][0]) or [None, ''])[1])
        tit = lambda q: re.sub(r'<[^>]+>', '', (lambda i, j: lec[i]['items'][j]['titulo'])(*map(int, q.split('=')[-1].split('.'))))
        bien99 = ([x['titulo'] for x in lec[:7]] == SIETE and len(lec) == 26 and all(x.get('cap') for x in lec)
                  and all(h2(q) == tit(q) for q in L99))
        res += ' lecturas99=' + ('bien' if bien99 else f'MAL{[(h2(q), tit(q)) for q in L99]}')
        # los cinco apartados de la de los 99 (2026-12-22): en cada uno, por capítulo y sección; tabla.js los conoce todos
        js = open(os.path.join(AQUI, 'tabla.js'), encoding='utf-8').read()
        orden = lambda g: [x['titulo'] for x in sorted((x for x in lec if x.get('grupo') == g), key=lambda x: (x['cap'], x.get('sec', 0)))]
        bienAp99 = ({x.get('grupo') for x in lec} == {'letras', 'lugares', 'numero', 'cielo', 'lista'}
                    and all(f"['{g}', " in js for g in ('lugares', 'numero', 'cielo'))
                    and orden('cielo') == ['El cielo', 'La semana', 'Los arcanos', 'Las mansiones de la Luna']
                    and orden('letras')[0] == 'El alfabeto' and orden('lista') == ['El Ŷawšan al-kabīr', 'Las madres de los Nombres', 'Lo que enlazan las fuentes', 'Las parejas del Corán'])
        # el tres, el siete, el diez y el doce (cap. 9, §§9–10): los cuatro grupos de signos se reparten las casillas, salvo la alif
        t7 = {re.sub(r'<[^>]+>', '', i['titulo']): i for i in next(x for x in lec if x['titulo'] == 'Tres, siete, diez y doce')['items']}
        sg = [i['celdas'] for t, i in t7.items() if re.match('Aries|Cáncer|Libra|Capricornio', t)]
        bien7 = (len(t7) == 13 and t7['Una costumbre más antigua'].get('primero') == 0 and [len(c) for c in sg] == [33, 46, 42, 57] and len({tuple(p) for c in sg for p in c}) == 196 - 18
                 and len(t7['Las cubiertas y sus parejas']['ns']) == 6 and len(t7['Las cubiertas y sus parejas']['fuera']) == 1
                 and len(t7['Las diez categorías']['ns']) == 6)
        res += ' tres_siete_doce=' + ('bien' if bien7 else 'MAL')
        # las figuras de varios Nombres (cap. 7, §7): las siete bordadas, sus cruces; las seis geométricas y las tres que suman, sus esquinas; los cuatro moldes, una forma por Nombre, y se quitan al salir
        i7 = next(i for i, x in enumerate(lec) if x['titulo'] == 'Figuras de varios Nombres')
        fg = [i['figura'] for i in lec[i7]['items']]
        corazon, circulos = (re.search(r'<g class="dibujo">(.*?)</g>', abre[q][0], re.S) for q in LF[:2])
        molde, equis = (abre[q][0] for q in LF[2:])
        bienF = ([f'?l={i7}.6', f'?l={i7}.12', f'?l={i7}.16'] == LF[:3] and [len(f.get('cruces', [])) for f in fg] == [5, 7, 7, 5, 7, 9, 14] + [0] * 13
                 and [len(f.get('puntos', [])) for f in fg[13:16]] == [4, 3, 4] and [i for i, f in enumerate(fg[13:16]) if f.get('centro')] == [0, 2]
                 and corazon and corazon[1].count('<path') == 4 * 14 and circulos and circulos[1].count('class="forma"') == 2
                 and [len(f.get('formas', [])) for f in fg[16:]] == [6, 4, 2, 2] and molde.count('class="forma"') == 6 and molde.count('class="vertice"') == 18
                 and equis.count('class="trazo"') == 2 and equis.count('class="vertice"') == 4
                 and circulos[1].count('class="vertice"') == 6 and 'class="dibujo"' not in abre['?n=1'][0])
        res += ' figuras=' + ('bien' if bienF else 'MAL')
        res += ' apartados99=' + ('bien' if bienAp99 else f"MAL{sorted({str(x.get('grupo')) for x in lec})}")
        # cada categoría de los 99, completa con los 270 (265 hasta el 2027-01-01; 2026-12-22, a petición del usuario): los que no están en ella van
        # en su lista «Fuera de esta tablilla» (los 67 de la extensión, los 95 del umbral y los 4 del Corán)
        F9, trs99 = TAB['noventa']['fuera'], {x['tr'] for x in TAB['noventa']['nombres']}
        de = lambda t: next(x for x in lec if x['titulo'] == t)['items']
        miembros = lambda i: [TAB['noventa']['nombres'][[x['n'] for x in TAB['noventa']['nombres']].index(n)]['tr'] for n in i['ns']] + [F9[k]['tr'] for k in i.get('fuera', [])]
        todos = {x['tr'] for x in F9} | trs99
        elem = {t: x['elemento'] for t, x in TEXTOS.items()} | {x['tr']: x['elemento'] for x in F9 if 'elemento' in x}
        con_carta = {t for t, x in TEXTOS.items() if x.get('cartas') or any(not sim for _, sim, _ in x.get('cielo_prop') or [])}
        valores = {}
        for x in TAB['noventa']['nombres'] + F9:
            valores.setdefault(x['valor'], set()).add(x['tr'])
        fic = abre[FUEGO][0].split('id="ficha"', 1)[-1]
        bienF = (len(F9) == 171 and len(todos) == 270 and not trs99 & {x['tr'] for x in F9}
                 and sorted(t for i in de('El cielo') for t in miembros(i)) == sorted(todos)
                 and {t for i in de('Los arcanos') for t in miembros(i)} == con_carta & todos
                 and {frozenset(miembros(i)) for i in de('Los parientes por el número')} == {frozenset(v) for v in valores.values() if len(v) > 1}
                 and all(len(miembros(i)) == 1 for i in de('El Aliento del Misericordioso') if i['titulo'].split('<i>')[1].split('</i>')[0] in todos)
                 and fic.count('class="fila fuera"') > 0
                 and fic.count('class="fila fuera"') + fic.count('class="fila"') == sum(1 for t in todos if elem.get(t) == 'fuego'))
        res += ' completas99=' + ('bien' if bienF else 'MAL')
        # al final de todas, la lectura de los que están fuera de la tablilla (2026-12-22, a petición del usuario): todos
        # juntos, sin repartirlos entre la extensión, el umbral y el Corán («simplemente todos estan fuera y ya»)
        fu = abre[FUERA][0].split('id="ficha"', 1)[-1]
        bienFu = (h2(FUERA) == 'Todos' and fu.count('class="fila fuera"') == 171 and {x['seccion'] for x in F9} == {'fuera'}
                  and not re.search(r'en la extensión|en el umbral', fu + fic))
        res += ' fuera99=' + ('bien' if bienFu else f'MAL[{h2(FUERA)}, {fu.count(chr(34) + "fila fuera")}]')
        malos = {q: e for q, (_, e) in abre.items() if e}
        res += ' errores_js=' + (f'MAL{malos}' if malos else '0')
    finally:
        srv.terminate()
        os.remove(sonda)
    bien = 'MAL' not in res and 'errores=[]' in res and m
    print(('ok   ' if bien else 'MAL  ') + 'escritorio: ' + res)
    print('todo bien' if bien else 'falla')
    sys.exit(0 if bien else 1)


if __name__ == '__main__':
    main()
