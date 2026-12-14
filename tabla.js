// Una tablilla con el camino de cada Nombre: la principal, de 19 × 19, o, con ?t=, una de las otras (las siete planetarias,
// ?t=saturno…, y las cuatro de los elementos, ?t=fuego…). Lee TABLILLAS y TEXTOS (datos.js, lo escribe generar.py).
// ?n= y ?l= dejan fijo, al abrir, un Nombre o una lectura de la principal.
const Q = new URLSearchParams(location.search);
const ID = Q.get('t') in TABLILLAS ? Q.get('t') : 'principal';
// ?t=raices: la capa de las raíces del Corán (raices_capa.js) sobre la principal: la misma matriz, sin los caminos, y en el
// índice, en lugar de los Nombres, lo de las raíces
const CAPA_RAICES = Q.get('t') === 'raices';
let alTocarCasilla = null;  // en la capa de las raíces, lo que hace un toque en una casilla (lo pone raices_capa.js)
const PRINCIPAL = TABLILLAS.principal, TABULA = TABLILLAS[ID];
for (const x of [...TABULA.nombres, ...TABULA.fuera]) Object.assign(x, TEXTOS[x.tr]);
const DEL = {fuego: 'del fuego', aire: 'del aire', agua: 'del agua', tierra: 'de la tierra'};
const APARTADOS = [['letras', 'Las letras'], ['nombres', 'Los Nombres en la tablilla'], ['lista', 'La lista agrupada']];
// en la principal, las lecturas acaban con cinco agrupaciones de los Nombres que hace lista.py (lista.js); se leen solo aquí,
// no en nombres.html:
// por el valor, por el número de letras, los semejantes y las familias de Physicians, cada grupo con sus Nombres
if (TABULA.lecturas && typeof LISTA !== 'undefined') {   // la principal y la de los 99, con solo sus Nombres
  const suyos = new Set(TABULA.nombres.map(x => x.n));
  const titulos = {valor: 'Por el valor', letras_n: 'Por el número de letras', semejantes: 'Los semejantes',
                   familias: 'Las familias de <i>Physicians</i>', elemento: 'Por el elemento', raiz: 'Por la raíz',
                   forma: 'Por la forma'};
  for (const id of Object.keys(titulos)) {
    const sis = LISTA.sistemas.find(s => s.id === id);
    if (!sis) continue;
    const grupos = sis.grupos.map(g => ({...g, nombres: g.nombres.filter(m => suyos.has(m.n))})).filter(g => g.nombres.length);
    TABULA.lecturas.push({titulo: titulos[id], grupo: 'lista',
      texto: sis.nota,
      items: grupos.map(g => ({titulo: g.titulo, ns: g.nombres.map(m => m.n),
        nota: `${g.nombres.length} Nombre${g.nombres.length === 1 ? '' : 's'}`,
        // los del elemento, con el enlace a su tablilla, donde están trazados juntos
        largo: g.texto || (id === 'elemento' && TABLILLAS[g.titulo.toLowerCase()] ? `<p><a class="enlace" href="?t=` +
          `${g.titulo.toLowerCase()}">La tablilla ${DEL[g.titulo.toLowerCase()]}</a>: sus ${g.nombres.length} Nombres trazados juntos.</p>` : ''),
        papel: Object.fromEntries(g.nombres.filter(m => m.propuesta || m.nota)
          .map(m => [m.n, (m.propuesta ? 'lo añade este cuaderno' : '') + (m.propuesta && m.nota ? ': ' : '') + (m.nota || '')]))}))});
  }
}
const N = TABULA.lado, nombres = CAPA_RAICES ? [] : TABULA.nombres;
const B = TABULA.basmala.length || TABULA.cuadrantes ? 44 : 14;  // la franja de la basmala o de los nombres de los elementos
const NF = TABULA.tablilla.length, NC = TABULA.tablilla[0].length;  // filas y columnas: la Gran Tabla no es cuadrada
// de fuera adentro: la franja de los números de fila y columna (NB), la orla, la franja de la basmala (B) y un respiro (G)
const T = 44, NB = 28, G = 12, X0 = NB + B + G, FIN = X0 + NC * T, ANCHO = FIN + X0, ALTO = X0 + NF * T + X0;
// las tablillas que forman la figura: una o, en la Gran Tabla, las ocho en sus sitios
const PIEZAS = TABULA.piezas || [{r: 0, c: 0, lado: N}];
const pieza = ([r, c]) => PIEZAS.find(p => r >= p.r && r < p.r + p.lado && c >= p.c && c < p.c + p.lado);
const SEP = 5.5;  // separación entre los caminos que recorren el mismo tramo
const COLORES = ['azul', 'bermellón', 'verde', 'rosa', 'ocre', 'gris', 'violeta'];  // gris y violeta, donde una casilla junta a más de cinco
const etiqueta = i => TABULA.etiquetas?.[i] ?? COLORES[i];  // en las de los elementos, el color es el elemento
const NS = 'http://www.w3.org/2000/svg';

// el tema claro u oscuro: se recuerda el elegido (tablilla.html lo pone antes de pintar)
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

function el(tag, attrs, padre, texto) {
  const e = document.createElementNS(NS, tag);
  for (const k in attrs) e.setAttribute(k, attrs[k]);
  if (texto != null) e.textContent = texto;
  return padre.appendChild(e);
}
const centro = ([r, c]) => [X0 + c * T + T / 2, X0 + r * T + T / 2];
// fila·columna, las columnas contadas desde la derecha, como en el libro; en la Gran Tabla, dentro de su tablilla
const coord = ([r, c]) => { const p = pieza([r, c]), k = `${r - p.r + 1}·${p.lado - (c - p.c)}`; return p.marca ? `${p.marca} ${k}` : k; };
const porN = Object.fromEntries(nombres.map(x => [x.n, x]));
const pasan = {};  // 'r,c' → los Nombres que pasan por la casilla
for (const x of nombres) for (const p of x.camino) (pasan[p] ||= []).push(x.n);

// ---- la tablilla
const svg = document.getElementById('tabla');
svg.setAttribute('viewBox', `0 0 ${ANCHO} ${ALTO}`);
el('rect', {x: NB + 6, y: NB + 6, width: ANCHO - 2 * NB - 12, height: ALTO - 2 * NB - 12, class: 'orla'}, svg);
el('rect', {x: NB + 12, y: NB + 12, width: ANCHO - 2 * NB - 24, height: ALTO - 2 * NB - 24, class: 'orla fina'}, svg);
const marco = (p, clase, padre = svg) =>
  el('rect', {x: X0 + p.c * T, y: X0 + p.r * T, width: p.lado * T, height: p.lado * T, class: clase}, padre);
for (const p of PIEZAS) marco(p, 'campo');
// sombreadas: las que llenan las letras del elemento en las de los elementos
for (const [r, c] of TABULA.sombra || []) el('rect', {x: X0 + c * T, y: X0 + r * T, width: T, height: T, class: 'sombra'}, svg);
// en la elemental, cada pieza teñida del color de su elemento
const COLOR_EL = {fuego: 1, aire: 4, agua: 0, tierra: 2};
const regionDe = {};
for (const [e, cs] of Object.entries(TABULA.regiones || {})) for (const p of cs) {
  regionDe[p] = e;
  el('rect', {x: X0 + p[1] * T, y: X0 + p[0] * T, width: T, height: T, class: 'region', style: `--c: var(--c${COLOR_EL[e]})`}, svg);
}
const rejilla = el('g', {class: 'rejilla'}, svg);
for (const p of PIEZAS) for (let i = 1; i < p.lado; i++) {
  const x0 = X0 + p.c * T, y0 = X0 + p.r * T, fin = p.lado * T;
  el('line', {x1: x0 + i * T, y1: y0, x2: x0 + i * T, y2: y0 + fin}, rejilla);
  el('line', {x1: x0, y1: y0 + i * T, x2: x0 + fin, y2: y0 + i * T}, rejilla);
}
// la retícula tradicional: cuando el lado es un múltiplo del número del planeta (o del cuatro de los elementos), cada
// `reticula` casillas una línea más fuerte, que dibuja el cuadrado de al-Būnī
if (TABULA.reticula > 1) {
  const g = el('g', {class: 'reticula'}, svg), fin = NC * T;
  for (let i = TABULA.reticula; i < NC; i += TABULA.reticula) {
    el('line', {x1: X0 + i * T, y1: X0, x2: X0 + i * T, y2: X0 + fin}, g);
    el('line', {x1: X0, y1: X0 + i * T, x2: X0 + fin, y2: X0 + i * T}, g);
  }
}
for (const p of PIEZAS) marco(p, 'borde');
// y una línea fuerte donde una pieza linda con otra
if (TABULA.regiones) {
  const g = el('g', {class: 'fronteras'}, svg);
  for (let r = 0; r < NF; r++) for (let c = 0; c < NC; c++) {
    if (c + 1 < NC && regionDe[[r, c]] !== regionDe[[r, c + 1]])
      el('line', {x1: X0 + (c + 1) * T, y1: X0 + r * T, x2: X0 + (c + 1) * T, y2: X0 + (r + 1) * T}, g);
    if (r + 1 < NF && regionDe[[r, c]] !== regionDe[[r + 1, c]])
      el('line', {x1: X0 + c * T, y1: X0 + (r + 1) * T, x2: X0 + (c + 1) * T, y2: X0 + (r + 1) * T}, g);
  }
}
// en la Gran Tabla, el nombre de cada tablilla encima, con el enlace a ella sola
if (TABULA.piezas) {
  const g = el('g', {class: 'piezas'}, svg);
  for (const p of PIEZAS) el('text', {x: X0 + (p.c + p.lado / 2) * T, y: X0 + (p.r - .5) * T},
    el('a', {href: `?t=${p.id}`}, g), p.nombre);
}

// la basmala, una vez en cada lado y en una sola vuelta: arriba de derecha a izquierda, baja por la izquierda,
// abajo de izquierda a derecha y sube por la derecha
const basmala = el('g', {class: 'basmala'}, svg), ext = NB + B / 2 + 8;
TABULA.basmala.forEach((l, i, todas) => {  // en la de 19 × 19, una letra por columna; en la Gran Tabla, repartidas
  const k = (i + .5) / todas.length, a = X0 + (1 - k) * NC * T, b = X0 + k * NF * T;
  const c = X0 + k * NC * T, d = X0 + (1 - k) * NF * T;
  for (const [x, y] of [[a, ext], [ext, b], [c, ALTO - ext], [ANCHO - ext, d]]) el('text', {x, y}, basmala, l);
});
// las de los elementos, juntas en sus cuadrantes, con el nombre de cada una arriba o abajo
if (TABULA.cuadrantes) {
  const L = TABULA.mitad, g = el('g', {class: 'cuadrantes'}, svg);
  el('line', {x1: X0 + L * T, y1: X0, x2: X0 + L * T, y2: FIN}, g);
  el('line', {x1: X0, y1: X0 + L * T, x2: FIN, y2: X0 + L * T}, g);
  TABULA.cuadrantes.forEach((fila, i) => fila.forEach((e, j) => el('text', {x: X0 + (j + .5) * L * T,
    y: i ? ANCHO - NB - B / 2 - 4 : NB + B / 2 + 4, style: `--c: var(--c${TABULA.colores_el[e]})`}, g, e)));
}
const numeros = el('g', {class: 'numeros'}, svg);
if (!TABULA.piezas) for (let i = 0; i < N; i++) {
  // fuera de la orla y de la basmala, en el margen, como las coordenadas de un mapa
  el('text', {x: NB / 2 + 2, y: X0 + i * T + T / 2, class: 'nfila'}, numeros, i + 1);
  el('text', {x: X0 + (N - 1 - i) * T + T / 2, y: NB / 2 + 2}, numeros, i + 1);
}

// los caminos: los que recorren un mismo tramo se apartan un poco para que se vean todos
const tramos = {};
const clave = (p, q) => [p + '', q + ''].sort().join('/');
for (const x of nombres) x.camino.slice(1).forEach((q, i) => (tramos[clave(x.camino[i], q)] ||= []).push(x.n));
const caminos = el('g', {class: 'caminos'}, svg);
const trazo = {};
for (const x of nombres) {
  const g = trazo[x.n] = el('g', {class: 'nombre', style: `--c: var(--c${x.color})`}, caminos);
  x.camino.slice(1).forEach((q, i) => {
    const p = x.camino[i], quien = tramos[clave(p, q)];
    const [u, v] = (p + '' < q + '' ? [p, q] : [q, p]).map(centro);  // el sentido del tramo, igual para todos
    const d = (quien.indexOf(x.n) - (quien.length - 1) / 2) * SEP, largo = Math.hypot(v[0] - u[0], v[1] - u[1]);
    const ox = -(v[1] - u[1]) / largo * d, oy = (v[0] - u[0]) / largo * d;
    const [a, b] = [p, q].map(centro);
    el('line', {x1: a[0] + ox, y1: a[1] + oy, x2: b[0] + ox, y2: b[1] + oy}, g);
  });
  // el banderín (fig. 7): un triángulo con la punta en la primera casilla y la base hacia atrás
  const [[x0, y0], [x1, y1]] = x.camino.slice(0, 2).map(centro);
  const ang = Math.atan2(y1 - y0, x1 - x0), t = 8;
  const bx = x0 - t * 1.3 * Math.cos(ang), by = y0 - t * 1.3 * Math.sin(ang);
  const px = -Math.sin(ang) * t * .6, py = Math.cos(ang) * t * .6;
  el('path', {d: `M${x0},${y0} L${bx + px},${by + py} L${bx - px},${by - py} Z`, class: 'banderin'}, g);
}

const capaEcos = el('g', {class: 'ecos'}, svg);  // los ecos del Nombre elegido, a trazos
const letras = el('g', {class: 'letras'}, svg), letra = {};
const alfabeto = new Set(TABULA.alfabeto.map(([p]) => p + ''));
TABULA.tablilla.forEach((fila, r) => [...fila].forEach((l, c) => {
  const [x, y] = centro([r, c]);
  letra[[r, c]] = el('text', {x, y, class: alfabeto.has(r + ',' + c) ? 'alfabeto' : ''}, letras, l);
}));

const marca = el('rect', {class: 'marca', width: T, height: T, visibility: 'hidden'}, svg);  // la casilla elegida
const casillas = el('g', {class: 'casillas'}, svg);
for (const p of PIEZAS) for (let r = p.r; r < p.r + p.lado; r++) for (let c = p.c; c < p.c + p.lado; c++) {
  const h = el('rect', {x: X0 + c * T, y: X0 + r * T, width: T, height: T}, casillas);
  if (CAPA_RAICES) { h.addEventListener('click', () => alTocarCasilla?.(r, c)); continue; }
  h.addEventListener('pointerenter', e => {
    if (e.pointerType === 'mouse') { estado.casilla = [r, c]; estado.rect = h; pintar(); }
  });
  h.addEventListener('pointerleave', e => { if (e.pointerType === 'mouse') { estado.casilla = null; pintar(); } });
  h.addEventListener('click', () => fijar({ns: pasan[[r, c]] || [], casilla: [r, c]}));
}

// ---- el índice
const UNA = {rectas: 'recta', quiebres: 'quiebre', zigzags: 'zigzag', ganchos: 'gancho', compuestas: 'compuesta'};
const FIGURA = {rectas: '2,7 12,7', quiebres: '3,2 3,11 12,11', zigzags: '2,3 11,3 3,11 12,11', ganchos: '3,2 3,11 11,11 11,2',
                compuestas: '2,12 2,3 11,3 11,9 6,9'};  // el dibujo de cada familia en los botones
const figura = f => `<svg class="figura" viewBox="0 0 14 14" aria-hidden="true"><polyline points="${FIGURA[f]}"/></svg>`;
const punto = i => `<span class="punto" style="--c: var(--c${i})"></span>`;
function sello(x, t = 34) {
  const rs = x.camino.map(p => p[0]), cs = x.camino.map(p => p[1]);
  const r0 = Math.min(...rs), r1 = Math.max(...rs), c0 = Math.min(...cs), c1 = Math.max(...cs);
  const e = Math.min((t - 10) / Math.max(r1 - r0, c1 - c0, 1), t / 4);
  const pts = x.camino.map(([r, c]) => [t / 2 + (c - (c0 + c1) / 2) * e, t / 2 + (r - (r0 + r1) / 2) * e]);
  return `<svg class="sello" viewBox="0 0 ${t} ${t}" style="--c: var(--c${x.color})" aria-hidden="true">` +
    `<polyline points="${pts.join(' ')}"/><circle cx="${pts[0][0]}" cy="${pts[0][1]}" r="${t / 13}"/></svg>`;
}
// `nota`: cómo se obtiene el sello del primero de su grupo
const fila = (x, nota) => `<button type="button" class="fila" data-n="${x.n}" style="--c: var(--c${x.color})">${sello(x)}` +
  `<span class="tr">${x.tr}</span><span class="ar" lang="ar" dir="rtl">${x.ar}</span>` +
  `<span class="glosa">${x.glosa}${nota ? ` <span class="nota">· ${nota}</span>` : ''}</span>` +
  `<span class="valor" title="valor abjad">${x.valor}</span></button>`;
// los que no caben: sin camino, ni sello, ni número; no se fijan
const filaFuera = (i, nota, x = TABULA.fuera[i]) => `<button type="button" class="fila fuera" data-fuera="${i}">` +
  `<span class="tr">${x.tr}</span><span class="ar" lang="ar" dir="rtl">${x.ar}</span><span class="glosa">${x.glosa} ` +
  `<span class="nota">· ${nota || x.nota || `valor ${x.valor}, señala la ${x.senala}`}</span></span></button>`;
// la lectura de cada planeta y de cada carta, por su clave ('Sol', 'II'); son de la principal
const lecturaDe = {};
PRINCIPAL.lecturas.forEach((s, i) => s.items.forEach((it, j) => { if (it.clave) lecturaDe[it.clave] = `${i}.${j}`; }));
const tablillaDe = Object.fromEntries(Object.entries(TABLILLAS).filter(([, t]) => t.clave).map(([k, t]) => [t.clave, k]));
// en la de 19 × 19 la lectura se abre en la ficha; desde las otras, allí
const aLectura = (k, texto) => ID === 'principal' ? `<button type="button" class="enlace" data-lectura="${k}">${texto}</button>`
  : `<a class="enlace" href="?l=${k}">${texto}</a>`;
// el significado de un Nombre y lo que aporta a su planeta y a cada una de sus cartas
const vinculo = (x, k, titulo, rol) => `<p class="rel">${aLectura(lecturaDe[k], titulo)}` +
  `${rol ? ` <span class="nota">(${rol})</span>` : ''}${x.rel?.[k] ? `. ${x.rel[k]}` : ''}</p>`;
// dónde más está un Nombre: su número en cada una de las otras tablillas, o que no cabe en ella
function enTablillas(x) {
  const otras = (x.en || []).filter(([k]) => k !== ID);
  return `<h3>En las otras tablillas</h3><div class="cruces">` + otras.map(([k, t, i]) =>
    `<a class="cruce" href="?${k === 'principal' ? '' : `t=${k}&`}${t}=${i}">${TABLILLAS[k].corto}` +
    `<span class="nota">${t === 'n' ? ` · n.º ${i}` : ' · no cabe'}</span></a>`).join('') + '</div>';
}
// las letras del Nombre con su elemento (al-Būnī, capítulo 8) y lo que sus cualidades dicen del Nombre
const CUALIDADES = {fuego: 'cálido y seco', aire: 'cálido y húmedo', agua: 'frío y húmedo', tierra: 'frío y seco'};
function lasLetras(x) {
  if (!x.letras_txt) return '';
  const c = {};
  x.elementos.forEach(([, e]) => { c[e] = (c[e] || 0) + 1; });
  const cuenta = Object.keys(CUALIDADES).filter(e => c[e]).map(e => `${e} ${c[e]}`).join(' · ');
  return `<h3>Las letras</h3><p class="elems" lang="ar" dir="rtl">` +
    x.elementos.map(([l, e]) => `<span class="elem"><b>${l}</b><small lang="es" dir="ltr">${e}</small></span>`).join('') + '</p>' +
    `<p class="datos">${cuenta}: ${x.predomina ? `predomina el ${x.predomina}, ${CUALIDADES[x.predomina]}` :
      `ninguno predomina; ${x.escalon === 'cualidades' ? 'por las cualidades de sus letras' : 'por su sentido'}, es del ` +
      `${x.elemento}, ${CUALIDADES[x.elemento]}${x.razon_elemento ? `: ${x.razon_elemento}` : ''}`}</p>` +
    `<div class="significado">${x.letras_txt}</div>`;
}
const sentido = x => (x.significado ? `<div class="significado">${x.significado}</div>` : '') + lasLetras(x) +
  (x.planeta ? `<h3>En el cielo de <i>Nomina Dei</i></h3>` + vinculo(x, x.planeta[0], `${x.planeta[1]} ${x.planeta[0]}`) : '') +
  (x.cartas.length ? `<h3>En las cartas de <i>De Nominibus</i></h3>` +
    x.cartas.map(([num, carta, rol]) => vinculo(x, num, `${num} · ${carta}`, rol)).join('') : '') +
  (x.awrad?.length ? `<h3>En los <i>Awrād</i> de Ibn ʿArabī</h3><p class="rel">` +
    x.awrad.map(([k, t]) => aLectura(lecturaDe[k], t)).join(' · ') + '</p>' : '');
const cruce = n => `<button type="button" class="cruce" data-n="${n}">${punto(porN[n].color)}${n} <i>${porN[n].tr}</i></button>`;

const lista = document.getElementById('lista'), ficha = document.getElementById('ficha');
const caja = document.getElementById('ficha-caja'), asa = caja.querySelector('.asa'), ampliar = caja.querySelector('.ampliar');
caja.querySelector('.cerrar').addEventListener('click', () => { estado.fijo = null; pintar(); });
// la ficha cambia de alto tirando de su borde superior; un toque en el asa la amplía o la devuelve a su alto
let tiron = null, arrastrada = false;
asa.addEventListener('pointerdown', e => { tiron = e.target.closest('.cerrar') ? null : e.clientY; arrastrada = false; });
asa.addEventListener('pointermove', e => {
  if (tiron === null || (!arrastrada && Math.abs(e.clientY - tiron) < 6)) return;
  if (!arrastrada) { arrastrada = true; asa.setPointerCapture(e.pointerId); caja.classList.add('tirando'); }
  caja.style.maxHeight = `${Math.min(innerHeight * .92, Math.max(80, innerHeight - e.clientY))}px`;
});
for (const t of ['pointerup', 'pointercancel']) asa.addEventListener(t, () => { tiron = null; caja.classList.remove('tirando'); });
ampliar.addEventListener('click', () => {
  if (arrastrada) return;  // fue un tirón, no un toque
  caja.style.maxHeight = '';
  ampliar.setAttribute('aria-expanded', caja.classList.toggle('amplia'));
});
const filtros = document.getElementById('filtros');
const busca = document.getElementById('busca'), buscaN = document.getElementById('busca-n');
busca.addEventListener('input', () => { estado.busca = llano(busca.value.trim()); aplicarFiltros(); });
busca.addEventListener('keydown', e => { if (e.key === 'Escape' && busca.value) { e.stopPropagation(); busca.value = ''; busca.dispatchEvent(new Event('input')); } });
const estado = {modo: 'colores', elegidos: new Set(), caminos: false, casilla: null, rect: null, sobre: null, fijo: null, busca: ''};
const unicos = f => nombres.filter(x => x.familia === f && !x.grupo).map(x => x.n);

// los filtros: sin nada elegido se ven todos en la lista y ninguno en la tablilla (solo las letras); al elegir, solo lo
// elegido, en las dos: dentro de un mismo tipo (color, familia, semejantes o únicos), cualquiera; entre tipos, todos.
// Al cambiar de modo se apagan
const claves = x => [`c${x.color}`, `f:${x.familia}`, x.grupo ? 't:semejantes' : 't:unicos'];
const llano = t => t.normalize('NFD').replace(/[\u0300-\u036f\u064b-\u0652ʿʾ'’\-\s]/g, '').toLowerCase();
const pajar = Object.fromEntries(nombres.map(x => [x.n, llano(`${x.tr} ${x.glosa || ''} ${x.ar}`) + '|' + llano(x.tr.replace(/^al-/, ''))]));
function casa(n) {  // el Nombre casa con lo buscado: un número busca el número o el valor exactos; si no, el texto
  const q = estado.busca;
  if (!q || estado.modo === 'lecturas') return true;
  return /^\d+$/.test(q) ? porN[n].n === +q || porN[n].valor === +q : pajar[n].includes(q);
}
const pasa = n => claves(porN[n]).every(k => { const del = [...estado.elegidos].filter(e => e[0] === k[0]); return !del.length || del.includes(k); });
const seVe = n => pasa(n) && casa(n);
const cuantos = f => nombres.filter(f).length;
const chip = (k, texto, cuenta, marca) =>
  `<button type="button" class="chip" aria-pressed="false" data-filtro="${k}">${marca}${texto} <small>${cuenta}</small></button>`;
function ponerFiltros() {
  filtros.hidden = estado.modo === 'lecturas';
  busca.hidden = estado.modo === 'lecturas';
  filtros.innerHTML = estado.modo === 'lecturas' ? '' : estado.modo === 'colores'
    ? COLORES.map((t, i) => cuantos(x => x.color === i) ? chip(`c${i}`, etiqueta(i), cuantos(x => x.color === i), punto(i)) : '').join('')
    : TABULA.familias.map(f => cuantos(x => x.familia === f) ? chip(`f:${f}`, f, cuantos(x => x.familia === f), figura(f)) : '').join('') +
      '<span class="corte"></span>' + chip('t:semejantes', 'con semejantes', cuantos(x => x.grupo), '') +
      chip('t:unicos', 'únicos', cuantos(x => !x.grupo), '');
}
function aplicarFiltros() {
  for (const x of nombres) trazo[x.n].classList.toggle('apagado', !seVe(x.n));
  svg.classList.toggle('solo-letras', !estado.caminos && !estado.elegidos.size);   // «Caminos» o algo elegido
  for (const li of lista.querySelectorAll('li[data-n]')) li.hidden = !seVe(li.dataset.n);
  for (const li of lista.querySelectorAll('li[data-miembros]')) li.hidden = !li.dataset.miembros.split(',').some(seVe);
  const n = estado.busca && estado.modo !== 'lecturas' ? nombres.filter(x => casa(x.n)).length : null;
  buscaN.textContent = n === null ? '' : n ? `${n} Nombre${n === 1 ? '' : 's'}` : 'Ningún Nombre casa con lo buscado.';
}

// la lista: en orden, o (por sello) por familias, cada grupo de semejantes con su número y al final los únicos,
// como en las láminas XVI–XIX
function ponerLista() {
  if (estado.modo === 'colores') {
    // en las otras, primero la tablilla misma, que se abre en la ficha; al final, por apartados, los que no caben
    lista.innerHTML = (ID === 'principal' ? '' : `<li><button type="button" class="titulo lectura" data-intro="1">` +
      `${TABULA.titulo}<small>${TABULA.sub}</small></button></li>`) +
      nombres.map(x => `<li data-n="${x.n}">${fila(x)}</li>`).join('') +
      TABULA.fuera.map((x, i, f) => (i && f[i - 1].seccion === x.seccion ? '' : `<li class="cabeza">` +
        `${TABULA.secciones[x.seccion].titulo}</li><li class="aviso">${TABULA.secciones[x.seccion].aviso}</li>`) +
        `<li>${filaFuera(i)}</li>`).join('');
  } else if (estado.modo === 'lecturas') {
    // en acordeón: cada lectura se abre con su título, y al abrir una se cierra la que estaba abierta; en tres apartados y,
    // dentro, por capítulo; cada una guarda su índice en los datos (las direcciones ?l=i.j no cambian)
    lista.innerHTML = APARTADOS.map(([g, t]) => {
      const ls = TABULA.lecturas.map((s, i) => [s, i]).filter(([s]) => (s.grupo || 'nombres') === g).sort((a, b) => (a[0].cap || 99) - (b[0].cap || 99));
      return ls.length ? `<li class="apartado">${t}</li>` + ls.map(([s, i]) => `<li><details name="lecturas"><summary class="cabeza">${s.titulo} ` +
        `<small>${s.cap ? `cap. ${s.cap} · ` : ''}${s.items.length}</small></summary><ol>` +
        s.items.map((it, j) => `<li><button type="button" class="titulo lectura" data-lectura="${i}.${j}">` +
          `${it.titulo}${it.nota ? `<small>${it.nota}</small>` : ''}</button></li>`).join('') + '</ol></details></li>').join('') : '';
    }).join('');
  } else {
    let h = '';
    for (const f of TABULA.familias) {
      if (!cuantos(x => x.familia === f)) continue;  // en las pequeñas falta alguna familia
      h += `<li class="cabeza" data-miembros="${nombres.filter(x => x.familia === f).map(x => x.n)}">${figura(f)}` +
        `${f} <small>${cuantos(x => x.familia === f)}</small></li>`;
      TABULA.grupos.forEach((g, i) => {
        if (g.familia !== f) return;
        h += `<li data-miembros="${g.nombres}"><button type="button" class="titulo" data-grupo="${i + 1}">` +
          `Grupo ${i + 1} <small>${g.nombres.length} semejantes</small></button></li>` +
          g.nombres.map(n => `<li data-n="${n}">${fila(porN[n], porN[n].relacion)}</li>`).join('');
      });
      const u = unicos(f);
      if (u.length) h += `<li data-miembros="${u}"><button type="button" class="titulo" data-unicos="${f}">` +
        `Únicos <small>${u.length}</small></button></li>` + u.map(n => `<li data-n="${n}">${fila(porN[n])}</li>`).join('');
    }
    lista.innerHTML = h;
  }
  aplicarFiltros();
  pintar();
}

filtros.addEventListener('click', e => {
  const b = e.target.closest('.chip');
  if (!b) return;
  const k = b.dataset.filtro, ya = estado.elegidos.has(k);
  estado.elegidos[ya ? 'delete' : 'add'](k);
  b.setAttribute('aria-pressed', !ya);
  aplicarFiltros();
});
document.getElementById('modos').addEventListener('click', e => {
  const b = e.target.closest('[data-modo]');
  if (!b || b.dataset.modo === estado.modo) return;
  estado.modo = b.dataset.modo;
  for (const m of document.querySelectorAll('[data-modo]')) m.setAttribute('aria-pressed', m === b);
  estado.elegidos.clear();
  ponerFiltros();
  ponerLista();
});

document.querySelector('h1').textContent = TABULA.titulo;
if (TABULA.aleya) {   // la principal: en lugar del subtítulo, la aleya 2:115
  const sub = document.getElementById('sub');
  sub.classList.add('aleya');
  sub.textContent = `«${TABULA.aleya.es}» (${TABULA.aleya.ref})`;
} else document.getElementById('sub').textContent = TABULA.sub;
document.getElementById('pie').textContent = TABULA.pie;
if (ID !== 'principal') {
  document.title = `Tabula Nominum · ${TABULA.titulo[0].toLowerCase()}${TABULA.titulo.slice(1)}`;
  document.getElementById('tabla-titulo').textContent = `${TABULA.titulo}, con el camino de cada Nombre`;
}
document.querySelector('[data-modo=lecturas]').hidden = !TABULA.lecturas;
// todas las tablillas, para pasar de una a otra, en dos niveles: arriba las familias; debajo, las de la familia abierta
{
  const FAMILIAS = [
    ['Principal', [['principal', 'Los Nombres'], ['raices', 'Las raíces del Corán']]],
    ['Los 99', [['noventa']]],
    ['El cielo', ['saturno', 'jupiter', 'marte', 'sol', 'venus', 'mercurio', 'luna'].map(k => [k])],
    ['Los elementos', [['fuego'], ['aire'], ['agua'], ['tierra'], ['elemental']]],
  ].map(([f, ks]) => [f, ks.filter(([k]) => k === 'raices' || TABLILLAS[k])]);   // solo las que generar.py trae
  const actual = CAPA_RAICES ? 'raices' : ID;
  const url = k => k === 'principal' ? '?' : `?t=${k}`;
  const corto = (k, r) => r || TABLILLAS[k].corto;
  const abierta = FAMILIAS.find(([, ks]) => ks.some(([k]) => k === actual)) || FAMILIAS[0];
  const nav = document.getElementById('tablillas');
  nav.innerHTML = '<div class="familias">' + FAMILIAS.map(f => {
    const [nombre, ks] = f, aqui = f === abierta;
    return `<a href="${url(aqui ? actual : ks[0][0])}"${aqui ? ' aria-current="true"' : ''}>${nombre}</a>`;
  }).join('') + '</div>' + (abierta[1].length > 1 ? '<div class="hermanas">' + abierta[1].map(([k, r]) =>
    `<a href="${url(k)}"${k === actual ? ' aria-current="page"' : ''}>${corto(k, r)}</a>`).join('') + '</div>' : '');
}
// la capa de las raíces: sus títulos, y sus datos (raices.js, 730 kB) y su código, solo cuando se piden
if (CAPA_RAICES) {
  document.body.classList.add('capa-raices');
  document.title = 'Tabula Nominum · las raíces del Corán en la tablilla';
  document.querySelector('h1').textContent = 'Las raíces del Corán en la tablilla';
  document.getElementById('sub').classList.remove('aleya');
  document.getElementById('sub').textContent = 'Otra capa de la principal: las raíces de tres letras del Corán que se leen ' +
    'en ella, de casilla en casilla, como en una sopa de letras.';
  document.getElementById('pie').textContent = 'Una raíz se lee letra a letra en tres casillas vecinas, también en diagonal; ' +
    'como se escribe, con la letra doble en una sola y la hamza y la débil en su soporte; como palabra, con una vocal larga ' +
    'entre sus radicales. Trazo entero si todas sus casillas son de un mismo Nombre; a trazos, si pasa de un Nombre a otro. ' +
    'Solo cuentan las letras de dentro: la basmala de la orla es adorno.';
  document.getElementById('tabla-titulo').textContent = 'La tablilla principal, con sus 361 letras; toca una casilla para ver qué raíces pasan por ella';
  const cargar = src => new Promise((ok, mal) => document.body.append(Object.assign(document.createElement('script'), {src, onload: ok, onerror: mal})));
  cargar('raices.js').then(() => cargar('raices_capa.js'));
}

// ---- lo que se resalta: lo que está bajo el cursor; si no hay nada, lo fijado con un clic
function seleccion(b) {  // lo que nombra un botón: un Nombre, un grupo de semejantes o los únicos de una familia
  if (b.dataset.n) return {ns: [+b.dataset.n]};
  if (b.dataset.fuera) return {ns: [], fuera: +b.dataset.fuera, casilla: TABULA.fuera[b.dataset.fuera].rc};
  if (b.dataset.intro) return {ns: [], intro: true};
  if (b.dataset.grupo) return {ns: TABULA.grupos[b.dataset.grupo - 1].nombres, grupo: +b.dataset.grupo};
  if (b.dataset.unicos) return {ns: unicos(b.dataset.unicos), unicos: b.dataset.unicos};
  const [s, it] = lectura(b.dataset.lectura);
  return {ns: it.ns, lectura: b.dataset.lectura, ...(s.grupo === 'letras' && {letras: true}), ...(it.casilla && {casilla: it.casilla}), ...(it.traza?.length && {traza: it.traza}),
    ...(it.celdas?.length && {celdas: it.celdas})};
}
const lectura = k => { const [i, j] = k.split('.'), s = (TABULA.lecturas || PRINCIPAL.lecturas)[i]; return [s, s.items[j]]; };
const SELECCIONABLE = 'button[data-n], button[data-fuera], button[data-grupo], button[data-unicos], button[data-lectura], button[data-intro]';
function vista() {
  if (estado.casilla) return {ns: pasan[estado.casilla] || [], casilla: estado.casilla};
  return estado.sobre || estado.fijo || {ns: []};
}
const movil = matchMedia('(max-width: 999px)'), quieto = matchMedia('(prefers-reduced-motion: reduce)');
function fijar(v) {
  estado.fijo = JSON.stringify(v) === JSON.stringify(estado.fijo) ? null : v;
  // en el móvil, la página baja hasta que la tablilla queda fija arriba, con la ficha debajo
  const arriba = document.querySelector('.lamina').getBoundingClientRect().top;
  if (estado.fijo && movil.matches && arriba > 0) scrollBy({top: arriba, behavior: quieto.matches ? 'auto' : 'smooth'});
  const f = estado.fijo?.ns.length === 1 && !estado.fijo.casilla && lista.querySelector(`.fila[data-n="${v.ns[0]}"]`);
  if (f) lista.scrollTo({top: f.offsetTop - lista.clientHeight / 3, behavior: 'smooth'});  // la lista, no la página
  pintar();
}

function pintar() {
  const v = vista(), ns = v.ns;
  svg.classList.toggle('enfoque', ns.length > 0 || !!v.celdas);
  svg.classList.toggle('halo', !!v.letras);  // en las lecturas de letras, las encendidas con un halo de color
  for (const n in trazo) trazo[n].classList.toggle('activo', ns.includes(+n));
  for (const n of ns) caminos.appendChild(trazo[n]);  // los resaltados, encima de los demás
  for (const k in letra) letra[k].classList.remove('lit', 'eco');
  capaEcos.replaceChildren();
  if (ns.length === 1) for (const e of porN[ns[0]].ecos) {
    const estilo = `--c: var(--c${porN[ns[0]].color})`, [x, y] = centro(e[0]);
    el('polyline', {points: e.map(centro).join(' '), style: estilo}, capaEcos);
    el('circle', {cx: x, cy: y, r: 5, style: estilo}, capaEcos);
    for (const p of e) letra[p].classList.add('eco');
  }
  for (const n of ns) for (const p of porN[n].camino) letra[p].classList.add('lit');
  caminos.querySelector('.traza')?.remove();
  if (v.traza) {  // una palabra leída en la tablilla (bism, lawḥ, qalam): una banda, encima de los caminos y bajo las letras
    el('polyline', {points: v.traza.map(centro).join(' '), class: 'traza'}, caminos);
    for (const p of v.traza) letra[p].classList.add('lit');
  }
  for (const p of v.celdas || []) letra[p].classList.add('lit');  // una lectura de casillas sin Nombres (las letras de las Futūḥāt)
  marca.setAttribute('visibility', v.casilla ? 'visible' : 'hidden');
  if (v.casilla) { marca.setAttribute('x', X0 + v.casilla[1] * T); marca.setAttribute('y', X0 + v.casilla[0] * T); }
  const fijos = estado.fijo?.ns || [];
  for (const b of lista.querySelectorAll('.fila')) {
    b.classList.toggle('activo', ns.includes(+b.dataset.n));
    b.classList.toggle('fijo', b.dataset.fuera ? estado.fijo?.fuera === +b.dataset.fuera : fijos.includes(+b.dataset.n));
  }
  rellenar(v);
  globo();
  // en el móvil la ficha es un panel que sube desde abajo mientras hay algo fijado
  caja.classList.toggle('abierta', !!estado.fijo);
  if (!estado.fijo) {  // cerrada, vuelve a su alto: la próxima no tapa la tablilla
    caja.style.maxHeight = '';
    ampliar.setAttribute('aria-expanded', caja.classList.toggle('amplia', false));
  }
  document.body.classList.toggle('con-ficha', !!estado.fijo);
}

// el número de una casilla en la cuenta de la regla 2 (por columnas de derecha a izquierda, cada una de abajo arriba,
// desde la esquina de abajo a la derecha) y los Nombres cuyo valor la señala: empiezan en ella o, si no pudieron, saltaron
const cuentaDe = ([r, c]) => (TABULA.lado - 1 - c) * TABULA.lado + (TABULA.lado - 1 - r);
function notaCasilla(p) {
  const nota = TABULA.notas?.[coord(p)] ? `<p class="nota-casilla">${TABULA.notas[coord(p)]}</p>` : '';
  if (TABULA.regiones || TABULA.cuadrantes) return nota;  // en la elemental, cada pieza cuenta solo sus casillas
  const k = cuentaDe(p), L2 = TABULA.lado * TABULA.lado, senalan = nombres.filter(x => x.valor % L2 === k);
  const quien = x => `<i>${x.tr}</i> (${x.valor}${x.valor >= L2 ? `, que da ${k} tras ${Math.floor(x.valor / L2)} vuelta` +
    `${x.valor >= 2 * L2 ? 's' : ''}` : ''}${x.camino[0][0] === p[0] && x.camino[0][1] === p[1] ? ', empieza aquí'
    : `, saltó a la ${coord(x.camino[0])}`})`;
  return nota + `<p class="datos">Casilla ${k} de la cuenta${senalan.length ? `; la señala el valor de ${senalan.map(quien).join(', ')}`
    : '; ningún valor la señala'}.</p>`;
}

function rellenar(v) {
  const {ns, casilla} = v;
  if (v.fuera !== undefined) {
    const x = TABULA.fuera[v.fuera];
    ficha.innerHTML = `<div class="cab"><h2>${x.tr}</h2><span class="grande" lang="ar" dir="rtl">${x.ar}</span></div>` +
      `<p>${x.glosa}</p>` + sentido(x) + `<h3>Fuera de la tablilla</h3><p class="datos">Valor ${x.valor}` +
      `${x.senala ? `: señala la ${x.senala}, marcada` : ''}. ${x.porque}</p>` + enTablillas(x);
  } else if (v.intro) {
    ficha.innerHTML = intro();
  } else if (v.lectura) {
    const [s, it] = lectura(v.lectura);
    ficha.innerHTML = `<div class="cab"><h2 class="recto">${it.titulo}</h2></div>` +
      (it.largo ? `<div class="significado">${it.largo}</div>` : '') + (it.nota ? `<p>${it.nota}</p>` : '') +
      (tablillaDe[it.clave] ? `<p class="datos"><a class="enlace" href="?t=${tablillaDe[it.clave]}">La tablilla de ` +
        `${it.clave}</a>: sus ${TABLILLAS[tablillaDe[it.clave]].nombres.length} Nombres trazados juntos.</p>` : '') +
      `<p class="datos">${s.texto}${s.cap ? ` (capítulo ${s.cap})` : ''}</p>` + ns.map(n => fila(porN[n], it.papel?.[n])).join('') +
      (it.fuera ? `<p class="datos">No caben en la tablilla:</p>` +
        it.fuera.map(i => filaFuera(i, it.papel?.[`f${i}`])).join('') : '') +
      (it.otros?.length ? `<p class="datos">No están en la lista: ` +
        it.otros.map(([t, r]) => `<i>${t}</i> (${r})`).join(', ') + '.</p>' : '');
  } else if (casilla) {
    const [r, c] = casilla;
    ficha.innerHTML = `<div class="cab"><h2>Casilla ${coord(casilla)}${regionDe[casilla] ? ` · ${regionDe[casilla]}` : ''}</h2>` +
      `<span class="grande" lang="ar">${TABULA.tablilla[r][c]}</span></div>` + notaCasilla(casilla) +
      (LETRAS[TABULA.tablilla[r][c]] ? `<p class="datos">${LETRAS[TABULA.tablilla[r][c]]}</p>` : '') + (ns.length
        ? `<p class="datos">${ns.length === 1 ? 'La escribe un Nombre' : `La comparten ${ns.length} Nombres`}:</p>` +
          ns.map(n => fila(porN[n])).join('')
        : `<p class="datos">${TABULA.vacia}</p>`) + (TABULA.cuadrantes ? sumas(casilla) : '');
  } else if (v.grupo) {
    const f = TABULA.grupos[v.grupo - 1].familia;
    ficha.innerHTML = `<div class="cab">${sello(porN[ns[0]], 56)}<h2>Grupo ${v.grupo} de semejantes</h2></div>` +
      `<p class="datos">${figura(f)} ${ns.length} ${f} con la misma figura: girada, en espejo o recorrida al revés. ` +
      `Junto a cada uno, cómo se obtiene del primero.</p>` + ns.map(n => fila(porN[n], porN[n].relacion)).join('');
  } else if (v.unicos) {
    ficha.innerHTML = `<div class="cab"><h2>Sellos únicos</h2></div>` +
      `<p class="datos">${figura(v.unicos)} ${ns.length} ${v.unicos}: ningún otro sello de la tablilla tiene su figura.</p>` +
      ns.map(n => fila(porN[n])).join('');
  } else if (ns.length === 1) {
    const x = porN[ns[0]];
    ficha.innerHTML = `<div class="cab">${sello(x, 56)}<h2>${x.tr}</h2>` +
      `<span class="grande" lang="ar" dir="rtl">${x.ar}</span></div><p>${x.glosa}</p>` + sentido(x) +
      `<h3>En la tablilla${x.elemento ? ` ${DEL[x.elemento]}` : ''}</h3><p class="datos">Valor ${x.valor} · ${x.camino.length} casillas, de la ${coord(x.camino[0])} a la ` +
      `${coord(x.camino.at(-1))}</p>` +
      `<p class="datos">${figura(x.familia)} Sello: ${UNA[x.familia]}, ` + (x.grupo
        ? `del <button type="button" class="enlace" data-grupo="${x.grupo}">grupo ${x.grupo}</button> de semejantes` +
          (x.relacion ? ` (${x.relacion})` : '')
        : `<button type="button" class="enlace" data-unicos="${x.familia}">único</button>`) + '</p>' +
      `<p class="datos">${x.ecos.length ? `Se lee ${x.ecos.length} ${x.ecos.length === 1 ? 'vez' : 'veces'} más fuera de su ` +
        `camino: sus ecos, a trazos.` : 'No se lee fuera de su camino.'}</p>` +
      relacionados('Se cruza con', x.toca) + relacionados('Vale lo mismo', parientes(x)) +
      relacionados('Su contrario', x.contrario ? [x.contrario] : []) +
      (x.toca.length ? '' : `<p class="datos">No comparte casilla con ningún otro.</p>`) + enTablillas(x) + enElCoran(x.tr);
  } else {
    ficha.innerHTML = (ID === 'principal' ? '' : intro()) + `<p class="ayuda">Pasa el cursor por una casilla para ver ` +
      `qué Nombres la escriben, o por un Nombre de la lista para seguir su camino y sus ecos. Un clic lo deja fijo; otro ` +
      `clic o Esc lo suelta.</p>`;
  }
}

// lo que es la tablilla: de una planetaria, el significado de su planeta (el de la lectura del cielo) y cómo se hizo
function intro() {
  const k = TABULA.clave && lecturaDe[TABULA.clave];
  return `<div class="cab"><h2 class="recto">${TABULA.titulo}</h2></div>` +
    (k ? `<div class="significado">${lectura(k)[1].largo}</div>` : '') + TABULA.intro +
    (k ? `<p class="datos">${aLectura(k, `Sus Nombres en la tabla principal`)}</p>` : '');
}

// en las de los elementos: el valor de la letra y lo que suman su fila y su columna, en su tablilla y en la grande
function sumas([r, c]) {
  const L = TABULA.mitad, v = (i, j) => TABULA.abjad[TABULA.tablilla[i][j]], suma = a => a.reduce((s, n) => s + n, 0);
  const r0 = r - r % L, c0 = c - c % L, e = TABULA.cuadrantes[r0 / L][c0 / L];
  const fila = [...Array(L)].map((_, k) => v(r, c0 + k)), col = [...Array(L)].map((_, k) => v(r0 + k, c));
  const filaG = [...Array(N)].map((_, k) => v(r, k)), colG = [...Array(N)].map((_, k) => v(k, c));
  return `<p class="datos">Su letra vale ${v(r, c)}. En la tablilla ${DEL[e]}, su fila suma ${fila.join(' + ')} = ` +
    `${suma(fila)}, y su columna, ${col.join(' + ')} = ${suma(col)}. En la grande, la fila y la columna suman ` +
    `${suma(filaG)} y ${suma(colG)}.</p>`;
}

const parientes = x => nombres.filter(y => y.valor === x.valor && y.n !== x.n).map(y => y.n);
const relacionados = (titulo, ns) =>
  ns.length ? `<p class="datos">${titulo}:</p><div class="cruces">${ns.map(cruce).join('')}</div>` : '';

function globo() {
  const g = document.getElementById('globo');
  g.hidden = !estado.casilla;
  if (!estado.casilla) return;
  const [r, c] = estado.casilla, ns = pasan[estado.casilla] || [];
  g.innerHTML = `${coord(estado.casilla)} · <span lang="ar">${TABULA.tablilla[r][c]}</span> · ` +
    (ns.length ? ns.map(n => porN[n].tr).join(', ') : 'sin Nombre');
  const a = estado.rect.getBoundingClientRect(), b = g.parentNode.getBoundingClientRect();
  g.style.left = `${a.left + a.width / 2 - b.left}px`;
  g.style.top = `${a.top - b.top}px`;
}

function sobre(b) {
  const v = b && seleccion(b);
  if (JSON.stringify(v ?? null) !== JSON.stringify(estado.sobre)) { estado.sobre = v ?? null; pintar(); }
}
lista.addEventListener('pointerover', e => { if (e.pointerType === 'mouse') sobre(e.target.closest(SELECCIONABLE)); });
lista.addEventListener('pointerleave', e => { if (e.pointerType === 'mouse') sobre(null); });
// el foco resalta solo con el teclado: en Android un botón tocado se queda con el foco
lista.addEventListener('focusin', e => { if (e.target.matches(':focus-visible')) sobre(e.target.closest(SELECCIONABLE)); });
lista.addEventListener('focusout', () => sobre(null));
document.addEventListener('click', e => {
  const b = e.target.closest(SELECCIONABLE);
  if (b) fijar(seleccion(b));
});
document.addEventListener('keydown', e => { if (e.key === 'Escape' && estado.fijo) fijar(estado.fijo); });
// la orla de la basmala, en la principal, abre su lectura: lo que da su número, 786
const basmalaLectura = (TABULA.lecturas || []).findIndex(x => x.titulo === TABULA.basmala_lectura);
if (basmalaLectura >= 0 && !CAPA_RAICES) {
  basmala.classList.add('clicable');
  el('title', {}, basmala, 'La basmala: lo que da su número, 786');
  basmala.addEventListener('click', () => fijar(seleccion({dataset: {lectura: `${basmalaLectura}.0`}})));
}
ponerFiltros();
ponerLista();

// ---- la barra de la tablilla: «Caminos», todos a la vez; sin él, solo las letras y lo que se elige o se señala
const barra = document.querySelector('.trazado');
// en el móvil la barra va al índice y se va con la página: fija arriba queda solo la tablilla
const colocarBarra = () => movil.matches ? document.querySelector('.indice').prepend(barra) : document.getElementById('globo').before(barra);
movil.addEventListener('change', colocarBarra);
colocarBarra();
const solo = document.getElementById('solo');
solo.addEventListener('click', () => { estado.caminos = !estado.caminos; solo.setAttribute('aria-pressed', estado.caminos); aplicarFiltros(); });

// lo que el enlace pide dejar fijo al abrir
if (porN[Q.get('n')]) fijar({ns: [+Q.get('n')]});
else if (TABULA.fuera[Q.get('f')]) fijar(seleccion({dataset: {fuera: Q.get('f')}}));
else if (TABULA.lecturas && Q.get('l')?.includes('.')) fijar(seleccion({dataset: {lectura: Q.get('l')}}));
