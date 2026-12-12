// La lista de los Nombres (nombres.html): lee TABLILLAS.principal y TEXTOS (datos.js) y LISTA (lista.js, de lista.py);
// el bloque «En el Corán», de coran.js.
// ?s=<vista> elige cómo se agrupan; #n<n> lleva a un Nombre. Un Nombre que está en varios grupos se repite: su primera
// aparición lleva el id n<n>, las demás n<n>-2, n<n>-3…
'use strict';
const P = TABLILLAS.principal, L = P.lado;
const porN = Object.fromEntries(P.nombres.map(x => [x.n, x]));
const SIMBOLO = {Saturno: '♄', 'Júpiter': '♃', Marte: '♂', Sol: '☉', Venus: '♀', Mercurio: '☿', Luna: '☾'};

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
// fila·columna: las filas desde arriba, las columnas desde la derecha (como coord de scripts/tabula.py)
const coord = ([r, c]) => `${r + 1}·${L - c}`;
const nombreCorto = n => `<i>${esc(porN[n].tr)}</i>`;

// en qué grupos de cada sistema está cada Nombre (para decirlo en su entrada)
const deSistema = {};
for (const s of LISTA.sistemas)
  for (const g of s.grupos)
    for (const m of g.nombres) ((deSistema[s.id] ??= {})[m.n] ??= []).push(g.titulo);
// los semejantes de sello: los otros Nombres de su grupo
const deSello = {};
for (const g of P.grupos) for (const n of g.nombres) deSello[n] = g.nombres.filter(k => k !== n);

function sello(x) {
  const T = 14, rs = x.camino.map(p => p[0]), cs = x.camino.map(p => p[1]);
  const r0 = Math.min(...rs), c0 = Math.min(...cs);
  const w = (Math.max(...cs) - c0 + 1) * T, h = (Math.max(...rs) - r0 + 1) * T;
  const pts = x.camino.map(([r, c]) => [(c - c0) * T + T / 2, (r - r0) * T + T / 2]);
  const [sx, sy] = pts[0];
  return `<svg class="sigilo" viewBox="-2 -2 ${w + 4} ${h + 4}" width="${w + 4}" height="${h + 4}" role="img" ` +
    `aria-label="El sello de ${esc(x.tr)}" style="color: var(--c${x.color})">` +
    `<polyline points="${pts.map(p => p.join(',')).join(' ')}" fill="none" stroke="currentColor" stroke-width="2" ` +
    `stroke-linecap="round" stroke-linejoin="round"/><circle cx="${sx}" cy="${sy}" r="3" fill="currentColor"/></svg>`;
}

function enlaces(ns) {
  return ns.map(n => `<a href="#n${n}">${nombreCorto(n)}</a>`).join(', ');
}

function entrada(x, idx, nota, propuesta) {
  const t = TEXTOS[x.tr] || {};
  const pl = t.planeta ? `${t.planeta[1]} ${esc(t.planeta[0])}` : 'sin planeta';
  const el = !t.elemento ? '' : t.escalon === 'letras' ? `${esc(t.elemento)}, que predomina en sus letras`
    : `${esc(t.elemento)}, por ${t.escalon === 'cualidades' ? 'las cualidades de sus letras' : 'su sentido'}`;
  const cartas = (t.cartas || []).map(([num, c, papel]) => `${num} · ${esc(c)} (${esc(papel)})`).join('; ') || 'sin carta';
  const ecos = x.ecos.length ? `${x.ecos.length} (${x.ecos.map(e => coord(e[0])).join(', ')})` : 'ninguno';
  const raiz = LISTA.raiz[x.n] ? `<a href="index.html?t=raices&r=${encodeURIComponent(LISTA.raiz[x.n].replace(/ /g, ''))}" ` +
    `lang="ar" dir="rtl">${esc(LISTA.raiz[x.n])}</a>${(LISTA.raiz_sitio || []).includes(x.n) ? ' (del sitio de estudio del Corán)' : ''}` :
    'pendiente';   // lleva a la capa de raíces; las que el Apéndice G no da, del sitio
  const semejantesSello = deSello[x.n] ? `, como ${enlaces(deSello[x.n])}` : '';
  const otros = ['familias', 'semejantes'].filter(k => deSistema[k]?.[x.n])
    .map(k => `<span class="dato">${k === 'familias' ? 'familia' : 'semejantes'}: ${deSistema[k][x.n].map(esc).join('; ')}</span>`).join(' ');
  const rel = Object.entries(t.rel || {}).map(([k, v]) => `<li><b>${esc(k)}</b>: ${esc(v)}</li>`).join('');
  return `<article class="entrada${propuesta ? ' propuesta' : ''}" id="n${x.n}${idx > 1 ? '-' + idx : ''}">
  <div class="cabeza-nombre">
    <span class="ar" lang="ar" dir="rtl">${esc(x.ar)}</span>
    <span class="tr"><i>${esc(x.tr)}</i>, ${esc(t.glosa || '')}</span>
    ${sello(x)}
  </div>
  ${nota ? `<p class="nota-grupo">${nota}</p>` : ''}
  <p class="datos">
    <span class="dato">valor ${x.valor}</span>
    <span class="dato">${x.camino.length} letras</span>
    <span class="dato">empieza en la ${coord(x.camino[0])}</span>
    <span class="dato camino">${x.camino.map(coord).join(' → ')}</span>
  </p>
  <p class="datos">
    <span class="dato">${pl}</span>
    <span class="dato">${el}</span>
    <span class="dato">cartas: ${cartas}</span>
  </p>
  <p class="datos">
    <span class="dato">se cruza con: ${x.toca.length ? enlaces(x.toca) + ` (${x.toca.length})` : 'ninguno'}</span>
    <span class="dato">ecos: ${ecos}</span>
    ${x.contrario ? `<span class="dato">contrario: ${enlaces([x.contrario])}</span>` : ''}
  </p>
  <p class="datos">
    <span class="dato">sello: ${esc(x.familia)}${semejantesSello}</span>
    <span class="dato">raíz: ${raiz}</span>
    ${LISTA.forma[x.n] ? `<span class="dato">forma: <i>${esc(LISTA.forma[x.n])}</i></span>` : ''}
    ${otros}
  </p>
  <details class="significado"><summary>Significado</summary>${t.significado || ''}${rel ? `<ul>${rel}</ul>` : ''}</details>
  ${enElCoran(x.tr)}
  <p class="ver"><a href="index.html?n=${x.n}">Ver en la tablilla →</a></p>
</article>`;
}

function grupos(s) {
  const vistos = {};
  return (s.nota ? `<p class="nota-sistema">${s.nota}</p>` : '') + s.grupos.map(g => {
    const cuerpo = g.nombres.map(m => entrada(porN[m.n], vistos[m.n] = (vistos[m.n] || 0) + 1, m.nota, m.propuesta)).join('');
    const aparte = g.aparte.length ? `<p class="aparte">${g.aparte.join(' ')}</p>` : '';
    const dentro = `${g.texto ? `<div class="texto-grupo">${g.texto}</div>` : ''}${cuerpo}${aparte}`;
    // con título, un acordeón: abrir un grupo cierra el que estaba abierto (name); sin título (alfabético), a la vista
    return g.titulo ? `<details class="grupo" name="grupos"><summary><h2>${esc(g.titulo)} ` +
      `<span class="cuantos">${g.nombres.length}</span></h2></summary>${dentro}</details>` : `<section>${dentro}</section>`;
  }).join('');
}

// un gráfico de barras: las filas [etiqueta, cuenta] en su orden, cada barra con su cifra; la escala, la del gráfico.
// Con `ar`, las etiquetas son letras árabes (las letras); si no, texto (las cifras)
function barras(titulo, filas, total, ar = false) {
  const max = Math.max(...filas.map(f => f[1]));
  const html = filas.map(([e, k]) => {
    const pc = (100 * k / total).toLocaleString('es', {maximumFractionDigits: 1});
    return `<div class="fila-letra" title="${esc(e)} · ${k} de ${total} (${pc} %)">` +
      (ar ? `<span class="letra" lang="ar">${e}</span>` : `<span class="etiqueta">${esc(e)}</span>`) +
      `<span class="pista"><span class="barra" style="width: ${(86 * k / max).toFixed(1)}%"></span>` +
      `<span class="cifra">${k}</span></span></div>`;
  }).join('');
  return `<figure class="grafico${ar ? '' : ' con-etiquetas'}"><figcaption>${titulo}</figcaption>${html}</figure>`;
}
// las letras, de la que más sale a la que menos (a igual cuenta, en orden abjad)
const porCuenta = c => Object.keys(c).sort((a, b) => c[b] - c[a] || LISTA.letras.orden.indexOf(a) - LISTA.letras.orden.indexOf(b))
  .map(l => [l, c[l]]);

function letras() {
  const Le = LISTA.letras, T = Le.tablilla, N = Le.nombres;
  const por = c => Object.keys(c).sort((a, b) => c[b] - c[a]);
  const [t, n] = [por(T), por(N)];
  const menos = c => { const o = por(c), m = c[o[o.length - 1]]; return o.filter(l => c[l] === m); };
  const y = ls => ls.map(l => `la <bdi lang="ar">${l}</bdi>`).join(' y la ');   // bdi: la letra no arrastra el paréntesis
  const faltan = Le.orden.filter(l => !T[l]);
  const resumen = `<p class="nota-sistema">En las 361 casillas de la tablilla, la letra que más sale es ${y([t[0]])} (${T[t[0]]} veces), ` +
    `y las que menos, ${y(menos(T))} (${T[menos(T)[0]]}). En las 673 letras de los 156 Nombres, la que más es ${y([n[0]])} ` +
    `(${N[n[0]]}), y la que menos, ${y(menos(N))} (${N[menos(N)[0]]}). ` +
    `${faltan.length ? 'Faltan en la tablilla ' + y(faltan) + '.' : 'Las veintiocho letras están en la tablilla.'}</p>`;
  // la tabla, por elementos (el reparto de al-Būnī: siete letras cada uno, en orden abjad), con lo que pesa cada uno
  const pc = (k, t) => (100 * k / t).toLocaleString('es', {maximumFractionDigits: 1}) + ' %';
  const tabla = `<table class="tabla-letras"><caption>La carga de cada elemento: sus siete letras, en la tablilla y en los ` +
    `Nombres</caption><thead><tr><th>Letra</th><th>Valor</th><th>En la tablilla</th><th>En los Nombres</th></tr></thead>` +
    ['fuego', 'aire', 'agua', 'tierra'].map(e => {
      const ls = Le.orden.filter(l => Le.elemento[l] === e);
      const st = ls.reduce((a, l) => a + (T[l] || 0), 0), sn = ls.reduce((a, l) => a + (N[l] || 0), 0);
      return `<tbody><tr class="subtotal"><th scope="rowgroup">${e[0].toUpperCase() + e.slice(1)}</th><td></td>` +
        `<td>${st} <span class="pc">${pc(st, 361)}</span></td><td>${sn} <span class="pc">${pc(sn, 673)}</span></td></tr>` +
        ls.map(l => `<tr><td lang="ar">${l}</td><td>${Le.valor[l]}</td><td>${T[l] || 0}</td><td>${N[l] || 0}</td></tr>`).join('') +
        '</tbody>';
    }).join('') + '</table>';
  return resumen + `<div class="graficos">${barras('En las casillas de la tablilla (361)', porCuenta(T), 361, true)}` +
    `${barras('En las letras de los Nombres (673)', porCuenta(N), 673, true)}</div>` + tabla;
}
// las cifras: un apartado plegable por tema, con su frase (de lista.py) y sus gráficos
function cifras() {
  return LISTA.cifras.map(c =>
    `<details class="grupo curiosidad cifras" name="cifras" id="ci-${c.id}"><summary><h2>${esc(c.titulo)}</h2></summary>` +
    `${c.texto}<div class="graficos">${c.barras.map(b => barras(b.titulo, b.filas, b.total)).join('')}</div></details>`).join('');
}

function curiosidades() {
  return `<div class="entrada-curiosidades">${LISTA.entrada_curiosidades}</div>` + LISTA.curiosidades.map(c =>
    `<details class="grupo curiosidad" name="curiosidades" id="c-${c.id}"><summary><h2>${esc(c.titulo)}</h2></summary>` +
    `${c.texto}</details>`).join('');
}

// lo que ya se lee en la tablilla (index.html, «Lecturas», con sus Nombres resaltados) no se repite aquí como vista: el
// valor, el número de letras, los semejantes, las familias y el elemento (que la tablilla toma de lista.js), y el planeta y la carta
// (los mismos grupos que «El cielo» y «Los arcanos»); cada entrada sigue diciendo los suyos
const EN_LECTURAS = ['valor', 'letras_n', 'semejantes', 'familias', 'planeta', 'carta', 'elemento', 'raiz', 'forma'];
const VISTAS = [...LISTA.sistemas.filter(s => !EN_LECTURAS.includes(s.id)).map(s => [s.id, s.titulo, () => grupos(s)]),
  ['letras', 'Las letras', letras], ['cifras', 'Las cifras', cifras], ['curiosidades', 'Curiosidades', curiosidades]];
const nav = document.getElementById('vistas'), lista = document.getElementById('listado');
nav.innerHTML = VISTAS.map(([id, t]) => `<button type="button" data-vista="${id}" aria-pressed="false">${esc(t)}</button>`).join('');

function mostrar(id) {
  if (!VISTAS.some(v => v[0] === id)) id = 'alfabetico';
  for (const b of nav.querySelectorAll('button')) b.setAttribute('aria-pressed', b.dataset.vista === id);
  lista.innerHTML = VISTAS.find(v => v[0] === id)[2]();
  const u = new URL(location.href);
  u.searchParams.set('s', id);
  history.replaceState(null, '', u);
  busca.hidden = !['alfabetico', 'raiz'].includes(id);  // en las letras, las cifras y las curiosidades no hay Nombres que filtrar
  filtrar();
}
nav.addEventListener('click', e => {
  const b = e.target.closest('button[data-vista]');
  if (b) { mostrar(b.dataset.vista); window.scrollTo(0, 0); }
});
// el buscador: por el nombre (sin tildes ni artículo), el sentido, las letras árabes, o por el número o el valor exactos
const llano = t => t.normalize('NFD').replace(/[\u0300-\u036f\u064b-\u0652ʿʾ'’\-\s]/g, '').toLowerCase();
const pajar = Object.fromEntries(P.nombres.map(x => [x.n, llano(`${x.tr} ${TEXTOS[x.tr]?.glosa || ''} ${x.ar}`)]));
const busca = document.getElementById('busca'), buscaN = document.getElementById('busca-n');
function filtrar() {
  const q = busca.hidden ? '' : llano(busca.value.trim());   // oculto (letras, cifras, curiosidades): no filtra
  const casa = n => !q || (/^\d+$/.test(q) ? porN[n].n === +q || porN[n].valor === +q : pajar[n].includes(q));
  let vistos = 0;
  for (const a of lista.querySelectorAll('article.entrada')) {
    const n = +a.id.slice(1).split('-')[0];
    a.hidden = !casa(n);
    if (!a.hidden) vistos++;
  }
  for (const d of lista.querySelectorAll('details.grupo')) {  // los grupos sin ninguno se ocultan; con lo buscado, se abren
    const hay = d.querySelector('article.entrada:not([hidden])');
    d.hidden = q && !hay;
    if (q && hay && !d.open && busca.matches(':focus')) d.open = true;
  }
  buscaN.textContent = q && !busca.hidden ? (vistos ? `${vistos} entrada${vistos === 1 ? '' : 's'}` : 'Ningún Nombre casa con lo buscado.') : '';
}
busca.addEventListener('input', filtrar);
mostrar(new URLSearchParams(location.search).get('s'));
// ir a un Nombre (#n<n>): si está dentro de un grupo plegado, se abre antes
let destino = null;   // el Nombre al que se va cuando hay que abrir antes su grupo: el aviso «toggle» llega después
function ir(id) {
  const e = document.getElementById(id);
  if (!e) return false;
  const d = e.closest('details');
  if (d && !d.open) { destino = e; d.open = true; } else e.scrollIntoView();
  return true;
}
lista.addEventListener('click', e => {
  const a = e.target.closest('a[href^="#n"]');
  if (a && ir(a.getAttribute('href').slice(1))) { e.preventDefault(); history.replaceState(null, '', a.getAttribute('href')); }
});
// al abrir un grupo se cierra el anterior, y lo de arriba se encoge: que el título abierto quede a la vista
lista.addEventListener('toggle', e => {
  if (!e.target.open) return;
  if (destino) { destino.scrollIntoView(); destino = null; }
  else if (e.target.getBoundingClientRect().top < 0) e.target.scrollIntoView();
}, true);
if (location.hash) ir(location.hash.slice(1));
