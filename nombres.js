// Algunos datos de la tablilla (nombres.html): las letras, las cifras y las curiosidades, de LISTA (lista.js, de
// lista.py). ?s=<vista> elige cuál; los Nombres que se citan llevan a su ficha en la tablilla.
'use strict';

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

const VISTAS = [['letras', 'Las letras', letras], ['cifras', 'Las cifras', cifras], ['curiosidades', 'Curiosidades', curiosidades]];
const nav = document.getElementById('vistas'), lista = document.getElementById('listado');
nav.innerHTML = VISTAS.map(([id, t]) => `<button type="button" data-vista="${id}" aria-pressed="false">${esc(t)}</button>`).join('');

function mostrar(id) {
  if (!VISTAS.some(v => v[0] === id)) id = VISTAS[0][0];
  for (const b of nav.querySelectorAll('button')) b.setAttribute('aria-pressed', b.dataset.vista === id);
  lista.innerHTML = VISTAS.find(v => v[0] === id)[2]();
  const u = new URL(location.href);
  u.searchParams.set('s', id);
  u.hash = '';
  history.replaceState(null, '', u);
}
nav.addEventListener('click', e => {
  const b = e.target.closest('button[data-vista]');
  if (b) { mostrar(b.dataset.vista); window.scrollTo(0, 0); }
});
mostrar(new URLSearchParams(location.search).get('s'));
// al abrir un apartado se cierra el anterior, y lo de arriba se encoge: que el título abierto quede a la vista
lista.addEventListener('toggle', e => {
  if (e.target.open && e.target.getBoundingClientRect().top < 0) e.target.scrollIntoView();
}, true);
