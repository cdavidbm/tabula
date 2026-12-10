// La capa de raíces (raices.html): lee RAICES (raices.js, de raices.py) y, para los nombres, TABLILLAS y TEXTOS
// (datos.js). ?r=<raíz> abre una raíz; ?c=<f·c>, una casilla.
'use strict';
const L = RAICES.lado, G = RAICES.tablilla, T = 30;
const P = TABLILLAS.principal, porN = Object.fromEntries(P.nombres.map(x => [x.n, x]));
const ABJAD = 'ابجدهوزحطيكلمنسعفصقرشتثخذضظغ';
const NS = 'http://www.w3.org/2000/svg';

// el tema claro u oscuro, como en index.html
const botonTema = document.getElementById('tema');
function ponerTema(t) {
  document.documentElement.dataset.tema = t;
  botonTema.setAttribute('aria-pressed', t === 'oscuro');
  botonTema.textContent = t === 'oscuro' ? '☀' : '☾';
}
ponerTema(document.documentElement.dataset.tema === 'oscuro' ? 'oscuro' : 'claro');
botonTema.addEventListener('click', () => {
  const t = document.documentElement.dataset.tema === 'oscuro' ? 'claro' : 'oscuro';
  ponerTema(t);
  try { localStorage.setItem('tema', t); } catch (e) {}
});

const esc = s => String(s).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'})[c]);
const md = s => esc(s).replace(/\*([^*]+)\*/g, '<i>$1</i>');
// fila·columna: las filas desde arriba, las columnas desde la derecha (como coord de scripts/tabula.py)
const coord = i => `${Math.floor(i / L) + 1}·${L - i % L}`;
const centro = i => [(i % L) * T + T / 2, Math.floor(i / L) * T + T / 2];
const nombre = n => `<a href="nombres.html#n${n}"><i>${esc(porN[n].tr)}</i></a>`;
const separadas = r => [...r].join(' ');
const porRaiz = Object.fromEntries(RAICES.raices.flatMap(x => [[x.r, x], [x.l, x]]));
const pasan = {};   // casilla → los Nombres que pasan por ella
for (const x of P.nombres) for (const [r, c] of x.camino) (pasan[r * L + c] ??= []).push(x.n);
const enCasilla = {};   // casilla → las raíces que se leen pasando por ella
for (const x of RAICES.raices) for (const l of x.lec) for (const i of l.slice(0, 3)) (enCasilla[i] ??= new Set()).add(x.r);

// la tablilla: una casilla por letra
const svg = document.getElementById('tablero');
svg.setAttribute('viewBox', `0 0 ${L * T} ${L * T}`);
svg.innerHTML = G.map((fila, r) => [...fila].map((letra, c) => {
  const i = r * L + c;
  return `<rect class="casilla" data-i="${i}" x="${c * T}" y="${r * T}" width="${T}" height="${T}"/>` +
    `<text class="letra-casilla" x="${c * T + T / 2}" y="${r * T + T / 2}">${letra}</text>`;
}).join('')).join('') + '<g id="trazos"></g>';
const trazos = svg.querySelector('#trazos');

function marcarCasilla(i) {
  for (const e of svg.querySelectorAll('.casilla.elegida')) e.classList.remove('elegida');
  if (i != null) svg.querySelector(`.casilla[data-i="${i}"]`).classList.add('elegida');
}

function botones(rs, clase) {
  return rs.map(x => `<button type="button" class="${clase}" data-r="${x.r}"><span lang="ar">${x.r}</span> ` +
    `${esc(x.s)} <span class="cuantos">${x.v}</span></button>`).join('');
}

function ponerURL(k, v) {
  const u = new URL(location.href);
  u.searchParams.delete('r'); u.searchParams.delete('c');
  if (k) u.searchParams.set(k, v);
  history.replaceState(null, '', u);
}

function abrirRaiz(x) {
  marcarCasilla(null);
  trazos.innerHTML = x.lec.map(([a, b, c, tipo, recta]) => {
    const pts = [a, b, c].map(centro), [x0, y0] = pts[0];
    return `<polyline class="lectura ${tipo === 'e' ? 'entre' : 'dentro'}" points="${pts.map(p => p.join(',')).join(' ')}"/>` +
      `<circle class="inicio-lectura" cx="${x0}" cy="${y0}" r="4"/>`;
  }).join('');
  const d = x.lec.filter(l => l[3] === 'd').length, rectas = x.lec.filter(l => l[4]).length;
  const lecturas = x.lec.map(([a, b, c, tipo, recta, ns]) => {
    const quien = tipo === 'd'
      ? 'dentro de ' + ns[0].filter(n => ns[1].includes(n) && ns[2].includes(n)).map(nombre).join(', ')
      : 'entre ' + [...new Set(ns.flat())].map(nombre).join(', ');
    return `<li>${[a, b, c].map(coord).join(' → ')} · ${quien}${recta ? ' · en línea recta' : ''}</li>`;
  }).join('');
  document.getElementById('ficha').innerHTML = `<article id="ficha-raiz" class="ficha-raiz">
    <h2><span class="raiz-ar" lang="ar">${separadas(x.r)}</span> <span class="sentido">${esc(x.s)}</span></h2>
    <p class="datos">${x.v} veces en el Corán, en ${x.suras} suras. En la tablilla se lee ${x.lec.length === 1 ? 'una vez' : x.lec.length + ' veces'}:
      ${d} dentro de un Nombre, ${x.lec.length - d} entre Nombres${rectas ? `; ${rectas} en línea recta` : ''}.</p>
    <div class="explicacion"><p>${md(x.e)}</p></div>
    <p class="lemas">Sus palabras más frecuentes: ${x.lemas.map(([ar, g, v]) => `<bdi lang="ar">${ar}</bdi> ${esc(g)} (${v})`).join(' · ')}</p>
    <ol class="lecturas-lista">${lecturas}</ol>
  </article>`;
  document.getElementById('leyenda').textContent = 'Trazo entero: la raíz se lee dentro de un Nombre; a trazos: entre Nombres. El punto marca su primera letra.';
  ponerURL('r', x.r);
}

function abrirCasilla(i) {
  trazos.innerHTML = '';
  marcarCasilla(i);
  const rs = [...(enCasilla[i] || [])].map(r => porRaiz[r]).sort((a, b) => b.v - a.v);
  document.getElementById('ficha').innerHTML = `<article class="ficha-raiz">
    <h2>La casilla ${coord(i)} <span class="raiz-ar" lang="ar">${G[Math.floor(i / L)][i % L]}</span></h2>
    <p class="datos">Pasan por ella: ${(pasan[i] || []).map(nombre).join(', ')}.</p>
    <p class="datos">${rs.length ? `Se leen pasando por ella ${rs.length} raíces:` : 'Ninguna raíz se lee pasando por ella.'}</p>
    <div class="botones-raiz">${rs.map(x => `<button type="button" class="raiz-casilla" data-r="${x.r}"><span lang="ar">${x.r}</span> ` +
      `${esc(x.s)} <span class="cuantos">${x.v}</span></button>`).join('')}</div>
  </article>`;
  document.getElementById('leyenda').textContent = 'Toca una de sus raíces para ver dónde se lee.';
  ponerURL('c', coord(i));
}

// las listas: las raíces de los Nombres, y todas por su primera letra, en acordeón
const deNombres = RAICES.raices.filter(x => x.lec.some(l => l[3] === 'd'));
const grupo = (titulo, rs) => `<details class="grupo" name="raices"><summary><h2>${titulo} <span class="cuantos">${rs.length}</span></h2>` +
  `</summary><div class="botones-raiz">${botones(rs, 'raiz-boton')}</div></details>`;
document.getElementById('listas').innerHTML =
  `<p class="nota-sistema">Se leen ${RAICES.raices.length} de las ${RAICES.total} raíces de tres letras del Corán.</p>` +
  grupo('Las raíces de los Nombres (se leen dentro de alguno)', deNombres) +
  [...ABJAD].map(a => [a, RAICES.raices.filter(x => x.l[0] === a)]).filter(([, rs]) => rs.length)
    .map(([a, rs]) => grupo(`Empiezan por <bdi lang="ar">${a}</bdi>`, rs)).join('');   // bdi: el número no salta delante

// buscar: por las letras (la hamza por su soporte, como en la tablilla) o por el sentido y las glosas
const SEDES = {'أ': 'ا', 'إ': 'ا', 'آ': 'ا', 'ؤ': 'و', 'ئ': 'ي', 'ى': 'ي', 'ة': 'ه'};
const plano = s => s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
const busca = document.getElementById('busca'), resultados = document.getElementById('resultados');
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

document.addEventListener('click', e => {
  const b = e.target.closest('button[data-r]');
  if (b) { abrirRaiz(porRaiz[b.dataset.r]); svg.scrollIntoView({behavior: 'smooth', block: 'start'}); return; }
  const c = e.target.closest('.casilla');
  if (c) abrirCasilla(+c.dataset.i);
});

const Q = new URLSearchParams(location.search);
const pedida = (Q.get('r') || '').replace(/[\s\u064b-\u0652]/g, '');   // «ر ح م» o «رحم»; sin vocales
if (pedida && porRaiz[pedida]) abrirRaiz(porRaiz[pedida]);
else if (pedida) document.getElementById('ficha').innerHTML = `<article id="ficha-vacia" class="ficha-raiz"><p class="datos">` +
  `La raíz <bdi lang="ar">${esc(pedida)}</bdi> no se lee en la tablilla: ningún camino de tres casillas vecinas la deletrea. ` +
  `Pasa con varias raíces de los Nombres: las de letra doble se escriben con una sola (<bdi lang="ar">ر ب ب</bdi> en <i>al-Rabb</i>), ` +
  `y las de letra débil, con otra (<bdi lang="ar">ج و ب</bdi> en <i>al-Muŷīb</i>, que lleva <bdi lang="ar">ي</bdi>).</p></article>`;
else if (Q.get('c')) {
  const [f, k] = Q.get('c').split('·').map(Number);
  if (f >= 1 && f <= L && k >= 1 && k <= L) abrirCasilla((f - 1) * L + (L - k));
}
