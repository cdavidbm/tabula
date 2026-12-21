// La capa de las raíces del Corán (tablilla.html?t=raices99 o ?t=raices): sobre la tablilla que dibuja tabla.js (sin los caminos),
// las raíces de tres letras que se leen en ella, de tres maneras (raices.py): letra a letra, como se escriben y como
// palabra; en el índice, el buscador, la ficha de una raíz o de una casilla y las
// listas. Lee RAICES (raices.js, de raices.py), que tabla.js carga antes que este. ?r=<raíz> abre una raíz; ?c=<f·c>,
// una casilla. Usa de tabla.js: svg, el, centro, coord, T, X0, alTocarCasilla. Va en un bloque: sus nombres no chocan.
'use strict';
{
  const LR = RAICES.lado, G = RAICES.tablilla, P = TABLILLAS[ID];
  const trNom = Object.fromEntries(P.nombres.map(x => [x.n, x.tr]));
  const ABJAD = 'ابجدهوزحطيكلمنسعفصقرشتثخذضظغ';
  const esc = s => String(s).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'})[c]);
  const md = s => esc(s).replace(/\*([^*]+)\*/g, '<i>$1</i>');
  const rc = i => [Math.floor(i / LR), i % LR];          // el índice de raices.js: fila · LR + columna, como la tablilla
  const coordI = i => coord(rc(i));
  const centroI = i => centro(rc(i));
  const nombre = n => `<a href="?t=${ID}&n=${n}"><i>${esc(trNom[n])}</i></a>`;   // a su tablilla, con el Nombre fijo
  const separadas = r => [...r].join(' ');
  // todas las raíces leídas, con sus lecturas en una forma: casillas (c), 'd' o 'e' (t), recta (re), Nombres de cada
  // casilla (ns) y las posiciones de las vocales largas (v); m, la manera: 0 letra a letra, 1 como se escribe, 2 como palabra
  const TODAS = [
    ...RAICES.raices.map(x => ({...x, m: 0, lec: x.lec.map(([a, b, c, t, re, ns]) => ({c: [a, b, c], t, re, ns, v: []}))})),
    ...RAICES.mas.map(x => ({...x, lec: x.lec.map(([c, t, re, ns, v]) => ({c, t, re, ns, v}))}))];
  const MANERA = ['letra a letra', 'como se escribe', 'como palabra'];
  let soloRectas = false;   // el modo «solo en línea recta»: listas, búsqueda y trazos, solo con lecturas rectas
  const conRecta = x => x.lec.some(l => l.re), ver = rs => soloRectas ? rs.filter(conRecta) : rs;
  const porRaiz = Object.fromEntries(TODAS.flatMap(x => [[x.r, x], [x.l, x]]));
  const pasanR = {};   // casilla → los Nombres que pasan por ella
  for (const x of P.nombres) for (const [r, c] of x.camino) (pasanR[r * LR + c] ??= []).push(x.n);
  const enCasilla = {};   // casilla → las raíces que se leen pasando por ella
  for (const x of TODAS) for (const l of x.lec) for (const i of l.c) (enCasilla[i] ??= new Set()).add(x.r);

  // en la tablilla, bajo las letras: la casilla elegida y los trazos de la raíz abierta
  const letrasG = svg.querySelector('.letras');
  const capa = svg.insertBefore(document.createElementNS('http://www.w3.org/2000/svg', 'g'), letrasG);
  capa.setAttribute('class', 'capa-raiz');
  const elegida = el('rect', {class: 'elegida-raiz', width: T, height: T, visibility: 'hidden'}, capa);
  const trazos = el('g', {}, capa);

  // el panel, en el índice, en lugar de los Nombres
  const panel = document.createElement('section');
  panel.className = 'panel-raices';
  // como las «Lecturas» de los Nombres: el buscador y, debajo, las raíces en acordeón, una por fila
  panel.innerHTML = `<p class="leyenda-raiz" id="leyenda-raiz">Toca una casilla, o busca una raíz.</p>
    <input id="busca-raiz" class="busca" type="search" placeholder="Buscar una raíz: رحم, misericordia, saber…"
      aria-label="Buscar una raíz, por sus letras o por su sentido" autocomplete="off" spellcheck="false" lang="es">
    <button type="button" id="solo-rectas" class="conmuta" aria-pressed="false"
      title="Leer como en una sopa de letras: solo las raíces y las lecturas en línea recta">Solo en línea recta</button>
    <ol id="resultados" class="lista" aria-label="Raíces halladas" hidden></ol>
    <ol id="listas-raices" class="lista" aria-label="Las raíces que se leen en la tablilla"></ol>`;
  document.getElementById('ficha-caja').before(panel);   // como la lista de los Nombres: encima de la ficha
  const leyenda = panel.querySelector('#leyenda-raiz');
  // la ficha de una raíz o de una casilla va en la misma caja que la de los Nombres: en el móvil, un panel que sube desde
  // abajo (con su asa para cambiarle el alto y su ×); en la pantalla grande, el recuadro fijo del índice
  const caja = document.getElementById('ficha-caja'), fichaR = document.getElementById('ficha');
  const movilR = matchMedia('(max-width: 999px)'), quietoR = matchMedia('(prefers-reduced-motion: reduce)');
  const VACIA = '<p class="ayuda">Toca una casilla para ver qué raíces pasan por ella, o busca una raíz y tócala para ver dónde se lee.</p>';
  fichaR.innerHTML = VACIA;
  function abrirCaja() {
    caja.classList.add('abierta');
    document.body.classList.add('con-ficha');
    caja.scrollTop = 0;
    // en el móvil, la página baja hasta que la tablilla queda fija arriba, con la ficha debajo (como con los Nombres)
    const arriba = document.querySelector('.lamina').getBoundingClientRect().top;
    if (movilR.matches && arriba > 0) scrollBy({top: arriba, behavior: quietoR.matches ? 'auto' : 'smooth'});
  }
  function cerrarCaja() {
    caja.classList.remove('abierta', 'amplia');
    caja.style.maxHeight = '';
    document.body.classList.remove('con-ficha');
    trazos.innerHTML = '';
    marcar(null);
    fichaR.innerHTML = VACIA;
    leyenda.textContent = 'Toca una casilla, o busca una raíz.';
    ponerURL();
  }
  // la × y Esc cierran la de la raíz (antes que el cierre de los Nombres de tabla.js, que aquí no tiene nada que soltar)
  caja.addEventListener('click', e => { if (e.target.closest('.cerrar')) { e.stopPropagation(); cerrarCaja(); } }, true);
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && caja.classList.contains('abierta')) cerrarCaja(); });

  function marcar(i) {
    elegida.setAttribute('visibility', i == null ? 'hidden' : 'visible');
    if (i != null) { const [r, c] = rc(i); elegida.setAttribute('x', X0 + c * T); elegida.setAttribute('y', X0 + r * T); }
  }
  // una raíz, una fila: su sentido, cuántas veces está en el Corán y se lee en la tablilla, y sus letras
  const fila = x => `<li><button type="button" class="fila-raiz" data-r="${x.r}"><span class="sentido">${esc(x.s)}</span>` +
    `<span class="ar" lang="ar">${separadas(x.r)}</span><small>${x.v} veces en el Corán · se lee ` +
    `${x.lec.length === 1 ? 'una vez' : `${x.lec.length} veces`}${x.m ? `, ${MANERA[x.m]}` : ''}` +
    `${x.lec.some(l => l.t === 'd') ? ', dentro de un Nombre' : ''}</small></button></li>`;
  const filas = rs => rs.map(fila).join('');
  function senalar(raiz) {   // la fila de la raíz abierta, marcada en las listas
    for (const b of panel.querySelectorAll('.fila-raiz')) b.classList.toggle('fijo', b.dataset.r === raiz);
  }
  function ponerURL(k, v) {
    const u = new URL(location.href);
    u.searchParams.delete('r'); u.searchParams.delete('c');
    if (k) u.searchParams.set(k, v);
    history.replaceState(null, '', u);
  }

  function abrirRaiz(x) {
    marcar(null);
    trazos.innerHTML = '';
    for (const l of x.lec) {
      if (soloRectas && !l.re) continue;
      const pts = l.c.map(centroI);
      el('polyline', {class: `trazo-raiz ${l.t === 'e' ? 'entre' : 'dentro'}`, points: pts.map(p => p.join(',')).join(' ')}, trazos);
      el('circle', {class: 'inicio-raiz', cx: pts[0][0], cy: pts[0][1], r: 6}, trazos);
      for (const k of l.v) el('circle', {class: 'vocal-raiz', cx: pts[k][0], cy: pts[k][1], r: 9}, trazos);   // la vocal larga
    }
    const d = x.lec.filter(l => l.t === 'd').length, rectas = x.lec.filter(l => l.re).length;
    const letrasDe = l => l.c.map((i, k) => { const [r, c] = rc(i); return l.v.includes(k) ? `<span class="vocal">${G[r][c]}</span>` : G[r][c]; }).join(' ');
    const lecturas = x.lec.map(l => {
      const quien = l.t === 'd'
        ? 'dentro de ' + l.ns[0].filter(n => l.ns.every(c => c.includes(n))).map(nombre).join(', ')
        : 'entre ' + [...new Set(l.ns.flat())].map(nombre).join(', ');
      return `<li>${x.m ? `<bdi lang="ar" class="ar-lectura">${letrasDe(l)}</bdi> · ` : ''}${l.c.map(coordI).join(' → ')} · ${quien}` +
        `${l.re ? ' · en línea recta' : ''}</li>`;
    }).join('');
    const como = [
      '',
      `<p class="manera">No se lee letra a letra: se lee <b>como se escribe</b>, como escriben sus palabras los Nombres: la letra ` +
        `doble, con una sola (<bdi lang="ar">ر ب ب</bdi> en <i>al-Rabb</i>, <bdi lang="ar">ر ب</bdi>); la hamza, en su soporte; la ` +
        `débil, <bdi lang="ar">و</bdi> o <bdi lang="ar">ي</bdi>, como <bdi lang="ar">ا</bdi>, <bdi lang="ar">و</bdi> o <bdi lang="ar">ي</bdi>.</p>`,
      `<p class="manera">No se lee letra a letra: se lee <b>como palabra</b>, con una vocal larga (<bdi lang="ar">ا و ي</bdi>) ` +
        `entre sus radicales, como en <bdi lang="ar">رحيم</bdi> o <bdi lang="ar">غفور</bdi>. La vocal va en un círculo.</p>`][x.m];
    fichaR.innerHTML = `<article id="ficha-raiz" class="ficha-raiz">
      <h2><span class="raiz-ar" lang="ar">${separadas(x.r)}</span> <span class="sentido">${esc(x.s)}</span></h2>
      <p class="datos">${x.v} veces en el Corán, en ${x.suras} suras. En la tablilla se lee ${x.lec.length === 1 ? 'una vez' : x.lec.length + ' veces'}:
        ${d} dentro de un Nombre, ${x.lec.length - d} entre Nombres${rectas ? `; ${rectas} en línea recta` : ''}.</p>
      ${como}
      <div class="explicacion"><p>${md(x.e)}</p></div>
      <p class="lemas">Sus palabras más frecuentes: ${x.lemas.map(([ar, g, v]) => `<bdi lang="ar">${ar}</bdi> ${esc(g)} (${v})`).join(' · ')}</p>
      <ol class="lecturas-lista">${lecturas}</ol></article>`;
    leyenda.textContent = 'Trazo entero: la raíz se lee dentro de un Nombre; a trazos: entre Nombres. El punto marca su primera letra' +
      (x.m === 2 ? '; el círculo, la vocal larga.' : '.');
    ponerURL('r', x.r);
    senalar(x.r);
  }

  function abrirCasilla(i) {
    trazos.innerHTML = '';
    marcar(i);
    const rs = [...(enCasilla[i] || [])].map(r => porRaiz[r]).sort((a, b) => b.v - a.v);
    const [r, c] = rc(i);
    fichaR.innerHTML = `<article class="ficha-raiz">
      <h2>La casilla ${coordI(i)} <span class="raiz-ar" lang="ar">${G[r][c]}</span></h2>
      <p class="datos">Pasan por ella: ${(pasanR[i] || []).map(nombre).join(', ')}.</p>
      <p class="datos">${rs.length ? `Se leen pasando por ella ${rs.length} raíces:` : 'Ninguna raíz se lee pasando por ella.'}</p>
      <ol class="filas-raiz">${filas(rs)}</ol></article>`;
    leyenda.textContent = 'Toca una de sus raíces para ver dónde se lee.';
    ponerURL('c', coordI(i));
    senalar(null);
  }

  // las listas, en acordeón: las raíces de los Nombres; dos recorridos (los términos clave de Sinai, las cien raíces más
  // frecuentes del Corán); las que se leen como se escriben y como palabra; y todas por su primera letra
  const nM = k => TODAS.filter(x => x.m <= k).length;
  const grupo = (titulo, rs) => `<li><details name="raices"><summary class="cabeza">${titulo} <small>${rs.length}</small></summary>` +
    `<ol>${filas(rs)}</ol></details></li>`;
  function pintarListas() {
    const cien = RAICES.cien.map(r => porRaiz[r]).filter(Boolean);
    panel.querySelector('#listas-raices').innerHTML = (soloRectas
      ? `<li class="aviso">En línea recta, como en una sopa de letras, se leen ${TODAS.filter(conRecta).length} raíces.</li>`
      : `<li class="aviso">De las ${RAICES.total} raíces de tres letras del Corán, se leen ${nM(0)} letra a letra; ${nM(1)} ` +
        `contando las que se leen como se escriben; y ${nM(2)} contando las que se leen como palabra.</li>`) +
      grupo('Las raíces de los Nombres', ver(TODAS.filter(x => x.lec.some(l => l.t === 'd')))) +
      grupo('Los términos clave de Sinai', ver(TODAS.filter(x => x.k))) +
      grupo(`Las cien más frecuentes del Corán (se leen ${cien.length})`, ver(cien)) +
      grupo('Se leen como se escriben', ver(TODAS.filter(x => x.m === 1))) +
      grupo('Se leen como palabra', ver(TODAS.filter(x => x.m === 2))) +
      [...ABJAD].map(a => [a, ver(TODAS.filter(x => x.l[0] === a))]).filter(([, rs]) => rs.length)
        .map(([a, rs]) => grupo(`Empiezan por <bdi lang="ar">${a}</bdi>`, rs)).join('');   // bdi: el número no salta delante
    senalar(new URL(location.href).searchParams.get('r'));
  }
  pintarListas();

  // buscar: por las letras (la hamza por su soporte, como en la tablilla) o por el sentido y las glosas
  const SEDES = {'أ': 'ا', 'إ': 'ا', 'آ': 'ا', 'ؤ': 'و', 'ئ': 'ي', 'ى': 'ي', 'ة': 'ه'};
  const plano = s => s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
  const busca = panel.querySelector("#busca-raiz"), resultados = panel.querySelector('#resultados');
  const listas = panel.querySelector('#listas-raices');
  busca.addEventListener('input', () => {
    const q = busca.value.trim();
    resultados.hidden = !q;
    listas.hidden = !!q;   // mientras se busca, solo lo hallado
    if (!q) { resultados.innerHTML = ''; return; }
    const ar = [...q.replace(/[ً-ْ\s]/g, '')].map(c => SEDES[c] || c).join('');
    const hallados = ver(/[؀-ۿ]/.test(q)
      ? TODAS.filter(x => x.l.startsWith(ar) || x.r.startsWith(q))
      : TODAS.filter(x => plano(x.s + ' ' + x.lemas.map(l => l[1]).join(' ')).includes(plano(q))));
    resultados.innerHTML = hallados.length
      ? `<li class="aviso">${hallados.length === 1 ? 'Una raíz' : `${hallados.length} raíces`}${hallados.length > 60 ? '; las 60 más frecuentes:' : ''}</li>` +
        filas([...hallados].sort((a, b) => b.v - a.v).slice(0, 60))
      : '<li class="aviso">Ninguna raíz que se lea en la tablilla.</li>';
    senalar(new URL(location.href).searchParams.get('r'));
  });
  busca.addEventListener('keydown', e => { if (e.key === 'Escape' && busca.value) { e.stopPropagation(); busca.value = ''; busca.dispatchEvent(new Event('input')); } });

  panel.querySelector('#solo-rectas').addEventListener('click', e => {
    soloRectas = !soloRectas;
    e.currentTarget.setAttribute('aria-pressed', soloRectas);
    pintarListas();
    busca.dispatchEvent(new Event('input'));
    const r = new URL(location.href).searchParams.get('r');
    if (r && porRaiz[r]) abrirRaiz(porRaiz[r]);   // la raíz abierta, redibujada con solo sus rectas (o con todas)
  });
  panel.addEventListener('click', e => {
    const b = e.target.closest('button[data-r]');
    if (b) { abrirRaiz(porRaiz[b.dataset.r]); abrirCaja(); }
  });
  fichaR.addEventListener('click', e => {   // las raíces de una casilla, en su ficha: abren la suya en la misma caja
    const b = e.target.closest('button[data-r]');
    if (b) { abrirRaiz(porRaiz[b.dataset.r]); caja.scrollTop = 0; }
  });
  alTocarCasilla = (r, c) => { abrirCasilla(r * LR + c); abrirCaja(); };

  const pedida = (Q.get('r') || '').replace(/[\sً-ْ]/g, '');   // «ر ح م» o «رحم»; sin vocales
  if (pedida && porRaiz[pedida]) { abrirRaiz(porRaiz[pedida]); abrirCaja(); }
  else if (pedida) (abrirCaja(), fichaR).innerHTML = `<article id="ficha-vacia" class="ficha-raiz"><p class="datos">` +
    `La raíz <bdi lang="ar">${esc(pedida)}</bdi> no se lee en la tablilla de ninguna de las tres maneras: ni letra a letra, ` +
    `ni como se escribe, ni como palabra. Les pasa a ${RAICES.total - TODAS.length} de las ${RAICES.total}; más de la mitad ` +
    `llevan alguna de las letras que la tablilla apenas tiene (<bdi lang="ar">ث ظ ز خ غ ض</bdi>).</p></article>`;
  else if (Q.get('c')) {
    const [f, k] = Q.get('c').split('·').map(Number);
    if (f >= 1 && f <= LR && k >= 1 && k <= LR) { abrirCasilla((f - 1) * LR + (LR - k)); abrirCaja(); }
  }
}
