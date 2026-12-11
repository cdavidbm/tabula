// La capa de las raíces del Corán (index.html?t=raices): sobre la tablilla principal que dibuja tabla.js (sin los caminos),
// las raíces de tres letras que se leen en ella; en el índice, el buscador, la ficha de una raíz o de una casilla y las
// listas. Lee RAICES (raices.js, de raices.py), que tabla.js carga antes que este. ?r=<raíz> abre una raíz; ?c=<f·c>,
// una casilla. Usa de tabla.js: svg, el, centro, coord, T, X0, alTocarCasilla. Va en un bloque: sus nombres no chocan.
'use strict';
{
  const LR = RAICES.lado, G = RAICES.tablilla, P = TABLILLAS.principal;
  const trNom = Object.fromEntries(P.nombres.map(x => [x.n, x.tr]));
  const ABJAD = 'ابجدهوزحطيكلمنسعفصقرشتثخذضظغ';
  const esc = s => String(s).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'})[c]);
  const md = s => esc(s).replace(/\*([^*]+)\*/g, '<i>$1</i>');
  const rc = i => [Math.floor(i / LR), i % LR];          // el índice de raices.js: fila · LR + columna, como la tablilla
  const coordI = i => coord(rc(i));
  const centroI = i => centro(rc(i));
  const nombre = n => `<a href="?n=${n}"><i>${esc(trNom[n])}</i></a>`;   // a la principal, con el Nombre fijo
  const separadas = r => [...r].join(' ');
  const porRaiz = Object.fromEntries(RAICES.raices.flatMap(x => [[x.r, x], [x.l, x]]));
  const pasanR = {};   // casilla → los Nombres que pasan por ella
  for (const x of P.nombres) for (const [r, c] of x.camino) (pasanR[r * LR + c] ??= []).push(x.n);
  const enCasilla = {};   // casilla → las raíces que se leen pasando por ella
  for (const x of RAICES.raices) for (const l of x.lec) for (const i of l.slice(0, 3)) (enCasilla[i] ??= new Set()).add(x.r);

  // en la tablilla, bajo las letras: la casilla elegida y los trazos de la raíz abierta
  const letrasG = svg.querySelector('.letras');
  const capa = svg.insertBefore(document.createElementNS('http://www.w3.org/2000/svg', 'g'), letrasG);
  capa.setAttribute('class', 'capa-raiz');
  const elegida = el('rect', {class: 'elegida-raiz', width: T, height: T, visibility: 'hidden'}, capa);
  const trazos = el('g', {}, capa);

  // el panel, en el índice, en lugar de los Nombres
  const panel = document.createElement('section');
  panel.className = 'panel-raices';
  panel.innerHTML = `<p class="leyenda-raiz" id="leyenda-raiz">Toca una casilla, o busca una raíz.</p>
    <div class="buscar"><label for="busca">Buscar una raíz, por sus letras o por su sentido</label>
      <input id="busca" type="search" placeholder="رحم, misericordia, saber…" autocomplete="off" lang="es">
      <div id="resultados" class="botones-raiz"></div></div>
    <div id="ficha-raices" aria-live="polite"></div>
    <div id="listas-raices"></div>`;
  document.querySelector('.indice').append(panel);
  const fichaR = panel.querySelector('#ficha-raices'), leyenda = panel.querySelector('#leyenda-raiz');

  function marcar(i) {
    elegida.setAttribute('visibility', i == null ? 'hidden' : 'visible');
    if (i != null) { const [r, c] = rc(i); elegida.setAttribute('x', X0 + c * T); elegida.setAttribute('y', X0 + r * T); }
  }
  const botones = (rs, clase) => rs.map(x => `<button type="button" class="${clase}" data-r="${x.r}"><span lang="ar">${x.r}</span> ` +
    `${esc(x.s)} <span class="cuantos">${x.v}</span></button>`).join('');
  function ponerURL(k, v) {
    const u = new URL(location.href);
    u.searchParams.delete('r'); u.searchParams.delete('c');
    if (k) u.searchParams.set(k, v);
    history.replaceState(null, '', u);
  }
  const verFicha = () => fichaR.scrollIntoView({block: 'nearest', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth'});

  function abrirRaiz(x) {
    marcar(null);
    trazos.innerHTML = '';
    for (const [a, b, c, tipo] of x.lec) {
      const pts = [a, b, c].map(centroI);
      el('polyline', {class: `trazo-raiz ${tipo === 'e' ? 'entre' : 'dentro'}`, points: pts.map(p => p.join(',')).join(' ')}, trazos);
      el('circle', {class: 'inicio-raiz', cx: pts[0][0], cy: pts[0][1], r: 6}, trazos);
    }
    const d = x.lec.filter(l => l[3] === 'd').length, rectas = x.lec.filter(l => l[4]).length;
    const lecturas = x.lec.map(([a, b, c, tipo, recta, ns]) => {
      const quien = tipo === 'd'
        ? 'dentro de ' + ns[0].filter(n => ns[1].includes(n) && ns[2].includes(n)).map(nombre).join(', ')
        : 'entre ' + [...new Set(ns.flat())].map(nombre).join(', ');
      return `<li>${[a, b, c].map(coordI).join(' → ')} · ${quien}${recta ? ' · en línea recta' : ''}</li>`;
    }).join('');
    fichaR.innerHTML = `<article id="ficha-raiz" class="ficha-raiz">
      <h2><span class="raiz-ar" lang="ar">${separadas(x.r)}</span> <span class="sentido">${esc(x.s)}</span></h2>
      <p class="datos">${x.v} veces en el Corán, en ${x.suras} suras. En la tablilla se lee ${x.lec.length === 1 ? 'una vez' : x.lec.length + ' veces'}:
        ${d} dentro de un Nombre, ${x.lec.length - d} entre Nombres${rectas ? `; ${rectas} en línea recta` : ''}.</p>
      <div class="explicacion"><p>${md(x.e)}</p></div>
      <p class="lemas">Sus palabras más frecuentes: ${x.lemas.map(([ar, g, v]) => `<bdi lang="ar">${ar}</bdi> ${esc(g)} (${v})`).join(' · ')}</p>
      <ol class="lecturas-lista">${lecturas}</ol></article>`;
    leyenda.textContent = 'Trazo entero: la raíz se lee dentro de un Nombre; a trazos: entre Nombres. El punto marca su primera letra.';
    ponerURL('r', x.r);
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
      <div class="botones-raiz">${botones(rs, 'raiz-casilla')}</div></article>`;
    leyenda.textContent = 'Toca una de sus raíces para ver dónde se lee.';
    ponerURL('c', coordI(i));
  }

  // las listas: las raíces de los Nombres, y todas por su primera letra, en acordeón
  const deNombres = RAICES.raices.filter(x => x.lec.some(l => l[3] === 'd'));
  const grupo = (titulo, rs) => `<details class="grupo" name="raices"><summary><h2>${titulo} <span class="cuantos">${rs.length}</span></h2>` +
    `</summary><div class="botones-raiz">${botones(rs, 'raiz-boton')}</div></details>`;
  panel.querySelector('#listas-raices').innerHTML =
    `<p class="nota-sistema">Se leen ${RAICES.raices.length} de las ${RAICES.total} raíces de tres letras del Corán.</p>` +
    grupo('Las raíces de los Nombres (se leen dentro de alguno)', deNombres) +
    [...ABJAD].map(a => [a, RAICES.raices.filter(x => x.l[0] === a)]).filter(([, rs]) => rs.length)
      .map(([a, rs]) => grupo(`Empiezan por <bdi lang="ar">${a}</bdi>`, rs)).join('');   // bdi: el número no salta delante

  // buscar: por las letras (la hamza por su soporte, como en la tablilla) o por el sentido y las glosas
  const SEDES = {'أ': 'ا', 'إ': 'ا', 'آ': 'ا', 'ؤ': 'و', 'ئ': 'ي', 'ى': 'ي', 'ة': 'ه'};
  const plano = s => s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
  const busca = panel.querySelector('#busca'), resultados = panel.querySelector('#resultados');
  busca.addEventListener('input', () => {
    const q = busca.value.trim();
    if (!q) { resultados.innerHTML = ''; return; }
    const ar = [...q.replace(/[ً-ْ\s]/g, '')].map(c => SEDES[c] || c).join('');
    const hallados = /[؀-ۿ]/.test(q)
      ? RAICES.raices.filter(x => x.l.startsWith(ar) || x.r.startsWith(q))
      : RAICES.raices.filter(x => plano(x.s + ' ' + x.lemas.map(l => l[1]).join(' ')).includes(plano(q)));
    resultados.innerHTML = hallados.length ? botones(hallados.slice(0, 40), 'raiz-boton') +
      (hallados.length > 40 ? `<p class="nota-sistema">y ${hallados.length - 40} más</p>` : '') : '<p class="nota-sistema">Ninguna raíz que se lea en la tablilla.</p>';
  });

  panel.addEventListener('click', e => {
    const b = e.target.closest('button[data-r]');
    if (b) { abrirRaiz(porRaiz[b.dataset.r]); verFicha(); }
  });
  alTocarCasilla = (r, c) => { abrirCasilla(r * LR + c); verFicha(); };

  const pedida = (Q.get('r') || '').replace(/[\sً-ْ]/g, '');   // «ر ح م» o «رحم»; sin vocales
  if (pedida && porRaiz[pedida]) abrirRaiz(porRaiz[pedida]);
  else if (pedida) fichaR.innerHTML = `<article id="ficha-vacia" class="ficha-raiz"><p class="datos">` +
    `La raíz <bdi lang="ar">${esc(pedida)}</bdi> no se lee en la tablilla: ningún camino de tres casillas vecinas la deletrea. ` +
    `Pasa con varias raíces de los Nombres: las de letra doble se escriben con una sola (<bdi lang="ar">ر ب ب</bdi> en <i>al-Rabb</i>), ` +
    `y las de letra débil, con otra (<bdi lang="ar">ج و ب</bdi> en <i>al-Muŷīb</i>, que lleva <bdi lang="ar">ي</bdi>).</p></article>`;
  else if (Q.get('c')) {
    const [f, k] = Q.get('c').split('·').map(Number);
    if (f >= 1 && f <= LR && k >= 1 && k <= LR) abrirCasilla((f - 1) * LR + (LR - k));
  }
}
