// La tablilla de los 99 de la tradición, con el camino de cada Nombre (la única desde el 2026-12-22: la de 19 × 19 salió
// del proyecto; docs/2026-12-22-solo-99-mapa.md). Lee TABLILLAS y TEXTOS (datos.js, de generar.py).
// ?n= y ?l= dejan fijo, al abrir, un Nombre (por su número interno, `n`) o una lectura; ?f=, la ficha de uno de fuera. Las
// direcciones viejas de la de 19 × 19 (?t=principal, ?t=raices o cualquier otra ?t=) abren esta; su ?n= de un Nombre que no
// está en ella abre su ficha de fuera.
const Q = new URLSearchParams(location.search), T_ = Q.get('t');
// ?t=raices99 (y la vieja ?t=raices): la capa de las raíces del Corán (raices_capa.js): la misma matriz, sin los caminos, y
// en el índice, en lugar de los Nombres, lo de las raíces
const CAPA_RAICES = T_ === 'raices' || T_ === 'raices99';
const ID = 'noventa';
let alTocarCasilla = null;  // en la capa de las raíces, lo que hace un toque en una casilla (lo pone raices_capa.js)
const TABULA = TABLILLAS[ID];
for (const x of [...TABULA.nombres, ...TABULA.fuera]) Object.assign(x, TEXTOS[x.tr]);
// los que no están en la tablilla, por orden alfabético, sin el artículo: su lectura y el final de «Por color» y «Por sello»
const llaveAlfa = t => t.replace(/^al-/, '').normalize('NFD').replace(/[^a-zA-Z ]/g, '').toLowerCase();
const FUERA_ALFA = TABULA.fuera.map((x, i) => i).sort((a, b) => llaveAlfa(TABULA.fuera[a].tr).localeCompare(llaveAlfa(TABULA.fuera[b].tr)));
const DEL = {fuego: 'del fuego', aire: 'del aire', agua: 'del agua', tierra: 'de la tierra'};
// los apartados de las lecturas (generar.py, GRUPO99)
const APARTADOS = [['letras', 'Las letras'], ['lugares', 'Los lugares'], ['numero', 'El número'], ['cielo', 'El cielo'],
                   ['lista', 'La lista agrupada']];
// las lecturas acaban con las agrupaciones de los Nombres que hace lista.py (lista.js); se leen solo aquí,
// no en nombres.html:
// por el valor, por el número de letras, los semejantes y las familias de Physicians, cada grupo con sus Nombres
// en la de los 99, cada grupo completo con los 270 (265 hasta el 2027-01-01; 2026-12-22): los que no están en ella van aparte, con su ficha
// (TABULA.fuera): los de la extensión por su número, los del umbral por su nombre (LISTA.completos, de lista.py)
if (TABULA.lecturas && typeof LISTA !== 'undefined') {   // con solo sus Nombres
  const suyos = new Set(TABULA.nombres.map(x => x.n));
  const fuN = {}, fuT = {};
  TABULA.fuera.forEach((x, i) => { if (x.n) fuN[x.n] = i; fuT[x.tr] = i; });
  const titulos = {valor: 'Por el valor', letras_n: 'Por el número de letras', semejantes: 'Los semejantes',
                   familias: 'Las familias de Meyer et al.', elemento: 'Por el elemento', raiz: 'Por la raíz',
                   forma: 'Por la forma'};
  for (const id of Object.keys(titulos)) {
    const sis = LISTA.sistemas.find(s => s.id === id);
    if (!sis) continue;
    const papel = m => (m.propuesta ? 'lo añade este libro' : '') + (m.propuesta && m.nota ? ': ' : '') + (m.nota || '');
    const grupos = (LISTA.completos?.[id] || sis.grupos).map(g => ({...g,
      nombres: g.nombres.filter(m => suyos.has(m.n)),
      fuera: [...g.nombres.filter(m => m.n in fuN).map(m => [fuN[m.n], papel(m)]), ...(g.fuera || []).map(([t, nota]) => [fuT[t], nota])]}))
      .filter(g => g.nombres.length || g.fuera.length);
    TABULA.lecturas.push({titulo: titulos[id], grupo: 'lista',
      texto: sis.nota + ' Con cada grupo van aparte los Nombres que no están en esta tablilla.',
      items: grupos.map(g => ({titulo: g.titulo, ns: g.nombres.map(m => m.n),
        nota: g.fuera.length ? `${g.nombres.length} en esta tablilla; ${g.fuera.length} fuera`
          : `${g.nombres.length} Nombre${g.nombres.length === 1 ? '' : 's'}`,
        largo: g.texto || '',
        papel: Object.fromEntries([...g.nombres.filter(m => m.propuesta || m.nota).map(m => [m.n, papel(m)]),
          ...g.fuera.filter(([, nota]) => nota).map(([i, nota]) => [`f${i}`, nota])]),
        ...(g.fuera.length && {fuera: g.fuera.map(([i]) => i), fuera_t: 'Fuera de esta tablilla:'})}))});
  }
  // en la de los 99, al final de todas, los que no están en ella, todos juntos (2026-12-22, a petición del usuario: «simplemente
  // todos estan fuera y ya»), por orden alfabético, sin el artículo
  if (TABULA.fuera.length) {
    const todos = FUERA_ALFA;
    TABULA.lecturas.push({titulo: 'Fuera de esta tablilla', grupo: 'lista',
      texto: 'Los Nombres que no tienen camino en esta tablilla, por orden alfabético. Cada uno abre su ficha.',
      items: [{titulo: 'Todos', ns: [], nota: `${todos.length} Nombres`, fuera: todos, fuera_t: 'Sus Nombres:'}]});
  }
}
const N = TABULA.lado, nombres = CAPA_RAICES ? [] : TABULA.nombres;
// la orla: una sucesión de letras por lado (las solares arriba y abajo, las lunares a los lados)
const LADOS = TABULA.orla;
const B = 44;  // la franja de la orla
const NF = TABULA.tablilla.length, NC = TABULA.tablilla[0].length;  // filas y columnas: la Gran Tabla no es cuadrada
// de fuera adentro: la franja de los números de fila y columna (NB), la franja de la orla (B) y un respiro (G)
const T = 44, NB = 28, G = 12, X0 = NB + B + G, FIN = X0 + NC * T, ANCHO = FIN + X0, ALTO = X0 + NF * T + X0;
const PIEZAS = [{r: 0, c: 0, lado: N}];   // la tablilla entera (la Gran Tabla, suprimida, tenía ocho)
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
const rejilla = el('g', {class: 'rejilla'}, svg);
for (const p of PIEZAS) for (let i = 1; i < p.lado; i++) {
  const x0 = X0 + p.c * T, y0 = X0 + p.r * T, fin = p.lado * T;
  el('line', {x1: x0 + i * T, y1: y0, x2: x0 + i * T, y2: y0 + fin}, rejilla);
  el('line', {x1: x0, y1: y0 + i * T, x2: x0 + fin, y2: y0 + i * T}, rejilla);
}
for (const p of PIEZAS) marco(p, 'borde');

// la orla, en una sola vuelta: arriba de derecha a izquierda, baja por la izquierda, abajo de izquierda a derecha y sube
// por la derecha; una letra por columna o por fila
const orla = el('g', {class: 'orla-letras'}, svg), ext = NB + B / 2 + 8;
LADOS.forEach((lado, s) => lado.forEach((l, i, todas) => {
  const k = (i + .5) / todas.length;
  const [x, y] = [[X0 + (1 - k) * NC * T, ext], [ext, X0 + k * NF * T], [X0 + k * NC * T, ALTO - ext], [ANCHO - ext, X0 + (1 - k) * NF * T]][s];
  el('text', {x, y}, orla, l);
}));
const numeros = el('g', {class: 'numeros'}, svg);
for (let i = 0; i < N; i++) {
  // fuera de la orla, en el margen, como las coordenadas de un mapa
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
  `<span class="tr">${x.tr}</span><span class="ar" lang="ar" dir="rtl">${x.ar}</span><span class="glosa">${x.glosa}` +
  ((n => n ? ` <span class="nota">· ${n}</span>` : '')([x.nota || (x.senala ? `valor ${x.valor}, señala la ${x.senala}` : ''), nota]
    .filter(Boolean).join('; '))) + '</span></button>';
// la lectura de cada planeta, de cada carta, de cada oración…, por su clave ('Sol', 'II'): [tablilla, 'i.j']
const lecturaDe = {};
for (const k of [ID])
  (TABLILLAS[k].lecturas || []).forEach((s, i) => s.items.forEach((it, j) => { if (it.clave && !lecturaDe[it.clave]) lecturaDe[it.clave] = [k, `${i}.${j}`]; }));
// una lectura de esta tablilla se abre en la ficha; una de la otra, allí
const aLectura = (ref, texto, [k, l] = ref || []) => !ref ? texto : k === ID ? `<button type="button" class="enlace" data-lectura="${l}">${texto}</button>`
  : `<a class="enlace" href="?t=${k}&l=${l}">${texto}</a>`;
// la ficha de un Nombre: ficha.js, la misma del libro web; lo que tiene lectura propia, con el botón que la abre
const nDeTr = Object.fromEntries(nombres.map(x => [x.tr, x.n]));
const fDeTr = Object.fromEntries(TABULA.fuera.map((x, i) => [x.tr, i]));
const aNombre = tr => nDeTr[tr] ? cruce(nDeTr[tr]) : fDeTr[tr] !== undefined
  ? `<button type="button" class="cruce" data-fuera="${fDeTr[tr]}"><i>${tr}</i></button>` : `<i>${tr}</i>`;
const sentido = (x, coran, tablilla) => fichaNombre(x, {enlace: (k, t) => aLectura(lecturaDe[k], t), nombre: aNombre,
  cercanos: (typeof LISTA !== 'undefined' && LISTA.cercanos?.[x.tr]) || [], coran, tablilla,
  lectura: (r, t) => aLectura(['noventa', r], t)});
// las fichas de las letras («El alfabeto»; docs/2026-12-28-fichas-de-las-letras-diseno.md): sus apartados plegables, el
// primero abierto, y en «En los Nombres» los que le da Ibn ʿArabī y los que empiezan con ella, la llevan dentro o acaban en ella
const LISTAS_LETRA = {suyos: 'Los que le da Ibn ʿArabī en el capítulo 2 (Marconi, 2022, anexo 4)', empiezan: 'Empiezan con ella',
  dentro: 'La llevan dentro', terminan: 'Acaban en ella', solas: 'No llevan otra vocal, ni breve ni larga'};
const abiertos = {};   // los apartados abiertos de cada ficha de letra: rehacer la ficha (al pasar el ratón) no los cierra
const fichaLetra = (it, ref) => it.secs.map(([t, h], i) => `<details class="ficha-sec" data-ref="${ref}" data-i="${i}"${(abiertos[ref] || new Set([0])).has(i) ? ' open' : ''}><summary><h3>${t}</h3></summary>` +
  (t === 'En los Nombres' ? Object.entries(it.listas).filter(([, ts]) => ts.length).map(([k, ts]) =>
    `<p class="datos">${LISTAS_LETRA[k]}: ${ts.length}${k === 'suyos' ? '' : `, ${ts.filter(t => nDeTr[t]).length || 'ninguno'} en esta tablilla`}</p>` +
    `<p class="nombres-letra" data-lista="${k}">${ts.map(aNombre).join(' ')}</p>`).join('') : '') + h + '</details>').join('');
const refLetra = {};   // la entrada de cada letra en «El alfabeto», para la ficha de una casilla
(TABULA.lecturas || []).forEach((s, i) => s.items.forEach((it, j) => { if (it.letra) refLetra[it.letra] = `${i}.${j}`; }));
const cruce = n => `<button type="button" class="cruce" data-n="${n}">${punto(porN[n].color)}${porN[n].num ?? n} <i>${porN[n].tr}</i></button>`;

const lista = document.getElementById('lista'), ficha = document.getElementById('ficha');
ficha.addEventListener('toggle', e => {   // 'toggle' no sube: se oye en la captura
  const d = e.target;
  if (!d.matches?.('details.ficha-sec') || !ficha.contains(d)) return;
  const s = abiertos[d.dataset.ref] ||= new Set([0]);
  d.open ? s.add(+d.dataset.i) : s.delete(+d.dataset.i);
}, true);
const caja = document.getElementById('ficha-caja'), asa = caja.querySelector('.asa'), ampliar = caja.querySelector('.ampliar');
caja.querySelector('.cerrar').addEventListener('click', () => fijar(estado.fijo));
// ← vuelve a la ficha anterior (las que se fueron dejando fijas desde que se abrió; al cerrarla, se olvidan)
const historial = [], atras = caja.querySelector('.atras');
atras.addEventListener('click', () => fijar(historial.pop(), true));
const lector = Voz?.ficha(caja, ficha);   // el icono que lee la ficha en voz alta (voz.js)
let pintada = null;   // lo que estaba fijo al pintar la ficha
// la ficha cambia de alto tirando de su borde superior; un toque en el asa la amplía o la devuelve a su alto
let tiron = null, arrastrada = false;
asa.addEventListener('pointerdown', e => { tiron = e.target.closest('.cerrar, .atras, .voz') ? null : e.clientY; arrastrada = false; });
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
busca.addEventListener('input', () => { estado.busca = busca.value.trim(); estado.casan = buscarAqui(estado.busca); aplicarFiltros(); });
busca.addEventListener('keydown', e => { if (e.key === 'Escape' && busca.value) { e.stopPropagation(); busca.value = ''; busca.dispatchEvent(new Event('input')); } });
const estado = {modo: 'colores', elegidos: new Set(), caminos: false, casilla: null, rect: null, sobre: null, fijo: null, busca: ''};
const unicos = f => nombres.filter(x => x.familia === f && !x.grupo).map(x => x.n);

// los filtros: sin nada elegido se ven todos en la lista y ninguno en la tablilla (solo las letras); al elegir, solo lo
// elegido, en las dos: dentro de un mismo tipo (color, familia, semejantes o únicos), cualquiera; entre tipos, todos.
// Al cambiar de modo se apagan
const claves = x => [`c${x.color}`, `f:${x.familia}`, x.grupo ? 't:semejantes' : 't:unicos'];
// el texto se busca sin exigir la ortografía exacta (buscar.js), en los Nombres de la tablilla y en los de fuera
const candidatos = [...nombres.map(x => ['n' + x.n, x]), ...TABULA.fuera.map((x, i) => ['f' + i, x])];
const buscarEn = Buscar.preparar(candidatos.map(c => c[1]));
const buscarAqui = q => new Set(/^\d+$/.test(q) ? [] : buscarEn(q).map(i => candidatos[i][0]));
const casaFuera = i => !estado.busca || (/^\d+$/.test(estado.busca) ? TABULA.fuera[i].valor === +estado.busca : estado.casan.has('f' + i));
function casa(n) {  // el Nombre casa con lo buscado: un número busca el número o el valor exactos; si no, el texto
  const q = estado.busca;
  if (!q || estado.modo === 'lecturas') return true;
  return /^\d+$/.test(q) ? porN[n].n === +q || porN[n].valor === +q : estado.casan.has('n' + n);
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
  // los de fuera no tienen color ni sello: con un filtro elegido no se ven; la búsqueda los filtra como a los demás
  for (const li of lista.querySelectorAll('li[data-fuera-li]')) li.hidden = estado.elegidos.size > 0 || !casaFuera(+li.dataset.fueraLi);
  const cab = lista.querySelector('li[data-fuera-cab]');
  if (cab) cab.hidden = !lista.querySelector('li[data-fuera-li]:not([hidden])');
  const n = estado.busca && estado.modo !== 'lecturas' ? nombres.filter(x => casa(x.n)).length + FUERA_ALFA.filter(casaFuera).length : null;
  buscaN.textContent = n === null ? '' : n ? `${n} Nombre${n === 1 ? '' : 's'}` : 'Ningún Nombre casa con lo buscado.';
}

// la lista: en orden, o (por sello) por familias, cada grupo de semejantes con su número y al final los únicos,
// como en las láminas XVI–XIX; en las dos, al final, los que no están en la tablilla, cada uno con su ficha (2026-12-23, a
// petición del usuario: «para que puedan consultarse sus fichas fácilmente también desde esas pestañas»)
const listaFuera = () => CAPA_RAICES || !FUERA_ALFA.length ? '' :
  `<li class="cabeza" data-fuera-cab="1">Fuera de esta tablilla <small>${FUERA_ALFA.length}</small></li>` +
  FUERA_ALFA.map(i => `<li data-fuera-li="${i}">${filaFuera(i)}</li>`).join('');
function ponerLista() {
  if (estado.modo === 'colores') {
    // primero la tablilla misma, que se abre en la ficha
    lista.innerHTML = `<li><button type="button" class="titulo lectura" data-intro="1">` +
      `${TABULA.titulo}<small>${TABULA.sub}</small></button></li>` +
      nombres.map(x => `<li data-n="${x.n}">${fila(x)}</li>`).join('') + listaFuera();
  } else if (estado.modo === 'lecturas') {
    // en acordeón: cada lectura se abre con su título, y al abrir una se cierra la que estaba abierta; en tres apartados y,
    // dentro, por capítulo; cada una guarda su índice en los datos (las direcciones ?l=i.j no cambian); una entrada con
    // `primero` va antes que las demás («Lo común a las letras», la hamza y las vocales, en «El alfabeto»)
    lista.innerHTML = APARTADOS.map(([g, t]) => {
      const ls = TABULA.lecturas.map((s, i) => [s, i]).filter(([s]) => (s.grupo || 'nombres') === g).sort((a, b) => (a[0].cap || 99) - (b[0].cap || 99) || (a[0].sec || 0) - (b[0].sec || 0));
      return ls.length ? `<li class="apartado">${t}</li>` + ls.map(([s, i]) => `<li><details name="lecturas"><summary class="cabeza">${s.titulo} ` +
        `<small>${s.cap ? `cap. ${s.cap} · ` : ''}${s.items.length}</small></summary><ol>` +
        s.items.map((it, j) => [it, j]).sort((a, b) => (a[0].primero ?? 99) - (b[0].primero ?? 99)).map(([it, j]) => `<li><button type="button" class="titulo lectura" data-lectura="${i}.${j}">` +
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
    lista.innerHTML = h + listaFuera();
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
document.getElementById('pie').innerHTML = TABULA.pie;   // lleva cursivas
document.title = `Tabula Nominum · ${TABULA.titulo[0].toLowerCase()}${TABULA.titulo.slice(1)}`;
document.getElementById('tabla-titulo').textContent = `${TABULA.titulo}, con el camino de cada Nombre`;
document.querySelector('[data-modo=lecturas]').hidden = !TABULA.lecturas;
// las dos capas de la tablilla: «Nombres» y «Raíces» (las del Corán)
document.querySelector(`.capas a[href="${CAPA_RAICES ? '?t=raices99' : '?'}"]`).setAttribute('aria-current', 'page');
// la capa de las raíces: sus títulos, y sus datos (raices.js, 730 kB) y su código, solo cuando se piden
if (CAPA_RAICES) {
  document.body.classList.add('capa-raices');
  document.title = 'Tabula Nominum · las raíces del Corán en la tablilla';
  document.querySelector('h1').textContent = 'Las raíces del Corán en la tablilla';
  document.getElementById('sub').textContent = 'Otra capa de la tablilla de los 99: ' +
    'las raíces de tres letras del Corán que se leen en ella, de casilla en casilla, como en una sopa de letras.';
  document.getElementById('pie').textContent = 'Una raíz se lee letra a letra en tres casillas vecinas, también en diagonal; ' +
    'como se escribe, con la letra doble en una sola y la hamza y la débil en su soporte; como palabra, con una vocal larga ' +
    'entre sus radicales. Trazo entero si todas sus casillas son de un mismo Nombre; a trazos, si pasa de un Nombre a otro. ' +
    'Solo cuentan las letras de dentro: la orla es adorno.';
  document.getElementById('tabla-titulo').textContent = `${TABULA.titulo}, con sus ${N * N} letras; toca una casilla para ver qué raíces pasan por ella`;
  const cargar = src => new Promise((ok, mal) => document.body.append(Object.assign(document.createElement('script'), {src, onload: ok, onerror: mal})));
  cargar('raices_noventa.js').then(() => cargar('raices_capa.js'));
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
    ...(it.celdas?.length && {celdas: it.celdas}), ...(it.figura && {figura: it.figura})};
}
const lectura = k => { const [i, j] = k.split('.'), s = TABULA.lecturas[i]; return [s, s.items[j]]; };
const SELECCIONABLE = 'button[data-n], button[data-fuera], button[data-grupo], button[data-unicos], button[data-lectura], button[data-intro]';
function vista() {
  if (estado.casilla) return {ns: pasan[estado.casilla] || [], casilla: estado.casilla};
  return estado.sobre || estado.fijo || {ns: []};
}
const movil = matchMedia('(max-width: 999px)'), quieto = matchMedia('(prefers-reduced-motion: reduce)');
function fijar(v, volver) {
  const antes = estado.fijo;
  estado.fijo = JSON.stringify(v) === JSON.stringify(antes) ? null : v;
  if (!estado.fijo) historial.length = 0;
  else if (antes && !volver) historial.push(antes);
  // en el móvil, la página baja hasta que la tablilla queda fija arriba, con la ficha debajo
  const arriba = document.querySelector('.lamina').getBoundingClientRect().top;
  if (estado.fijo && movil.matches && arriba > 0) scrollBy({top: arriba, behavior: quieto.matches ? 'auto' : 'smooth'});
  const f = estado.fijo?.ns.length === 1 && !estado.fijo.casilla && lista.querySelector(`.fila[data-n="${v.ns[0]}"]`);
  if (f) lista.scrollTo({top: f.offsetTop - lista.clientHeight / 3, behavior: 'smooth'});  // la lista, no la página
  pintar();
}

// lo que dibujan varios Nombres juntos (cap. 7, §7): sus casillas en punto de cruz, o una de cada uno unida con líneas
function dibujarFigura({cruces = [], puntos = [], centro: medio, radio, formas = [], trazos = []}) {
  const g = el('g', {class: 'dibujo'}, caminos), q = T / 2, xy = p => { const [cx, cy] = centro(p); return {cx, cy}; };
  for (const p of cruces) {
    const [x, y] = centro(p);
    for (const [i, j] of [[-1, -1], [0, -1], [-1, 0], [0, 0]]) el('path', {d: `M${x + i * q + 2},${y + j * q + 2} l18,18 m0,-18 l-18,18`}, g);
  }
  if (radio) for (const p of puntos.slice(0, 2)) el('circle', {...xy(p), r: radio * T, class: 'forma'}, g);
  else if (puntos.length) el('polygon', {points: puntos.map(centro).join(' '), class: 'forma'}, g);
  if (medio) for (const p of puntos) el('polyline', {points: [medio, p].map(centro).join(' '), class: 'radio'}, g);
  const vertices = medio ? [...puntos, medio] : puntos;
  for (const p of vertices) el('circle', {...xy(p), r: 19, class: 'vertice'}, g);
  for (const p of [...cruces, ...vertices]) letra[p].classList.add('lit');
  // los moldes: una misma forma por Nombre, cada una de un color, el de su fila en la ficha; y las cuatro esquinas, unidas con dos trazos
  const sueltas = (ps, estilo, forma, clase) => {
    const h = el('g', {style: estilo}, g);
    el(forma, {points: ps.map(centro).join(' '), class: clase}, h);
    for (const p of ps) { el('circle', {...xy(p), r: 19, class: 'vertice'}, h); letra[p].classList.add('lit'); }
  };
  formas.forEach((f, i) => sueltas(f, `--c: var(--c${i})`, 'polygon', 'forma'));
  for (const t of trazos) sueltas(t, '', 'polyline', 'trazo');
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
  if (!v.figura) for (const n of ns) for (const p of porN[n].camino) letra[p].classList.add('lit');
  caminos.querySelector('.traza')?.remove();
  caminos.querySelector('.dibujo')?.remove();
  svg.classList.toggle('con-figura', !!v.figura);
  svg.classList.toggle('con-moldes', !!v.figura?.formas);
  if (v.figura) dibujarFigura(v.figura);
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
  // mientras se lee la ficha fija, pasar el ratón por otra no la cambia
  if (!lector?.leyendo || estado.fijo !== pintada) { rellenar(v); pintada = estado.fijo; }
  globo();
  // en el móvil la ficha es un panel que sube desde abajo mientras hay algo fijado
  caja.classList.toggle('abierta', !!estado.fijo);
  if (!estado.fijo) {  // cerrada, vuelve a su alto: la próxima no tapa la tablilla
    caja.style.maxHeight = '';
    ampliar.setAttribute('aria-expanded', caja.classList.toggle('amplia', false));
  }
  document.body.classList.toggle('con-ficha', !!estado.fijo);
  atras.hidden = !estado.fijo || !historial.length;
}

// el número de una casilla en la cuenta de la regla 2 (por columnas de derecha a izquierda, cada una de abajo arriba,
// desde la esquina de abajo a la derecha) y los Nombres cuyo valor la señala: empiezan en ella o, si no pudieron, saltaron
const cuentaDe = ([r, c]) => (TABULA.lado - 1 - c) * TABULA.lado + (TABULA.lado - 1 - r);
function notaCasilla(p) {
  const nota = TABULA.notas?.[coord(p)] ? `<p class="nota-casilla">${TABULA.notas[coord(p)]}</p>` : '';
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
    ficha.innerHTML = `<div class="cab"><h2>${x.tr}</h2><span class="grande" lang="ar" dir="rtl">${x.voc || x.ar}</span></div>` +
      `<p>${x.glosa}</p>` + sentido(x, enElCoran(x.tr) || enElCoranUmbral(x),
        `<p class="datos">${TABULA.secciones[x.seccion]?.titulo || 'Fuera de la tablilla'}. Valor ${x.valor}` +
        `${x.senala ? `: señala la ${x.senala}, marcada` : ''}. ${x.porque}</p>`);
  } else if (v.intro) {
    ficha.innerHTML = intro();
  } else if (v.lectura) {
    const [s, it] = lectura(v.lectura);
    ficha.innerHTML = `<div class="cab"><h2 class="recto">${it.titulo}</h2></div>` +
      (it.largo ? `<div class="significado">${it.largo}</div>` : '') + (it.secs ? fichaLetra(it, v.lectura) : '') + (it.nota ? `<p>${it.nota}</p>` : '') +
      `<p class="datos">${s.texto}${s.cap ? ` (capítulo ${s.cap})` : ''}</p>` + ns.map((n, i) => fila(it.figura?.formas ? {...porN[n], color: i} : porN[n], it.papel?.[n])).join('') +
      (it.fuera ? `<p class="datos">${it.fuera_t || 'No caben en la tablilla:'}</p>` +
        it.fuera.map(i => filaFuera(i, it.papel?.[`f${i}`])).join('') : '') +
      (it.otros?.length ? `<p class="datos">No están en la lista: ` +
        it.otros.map(([t, r]) => `<i>${t}</i> (${r})`).join(', ') + '.</p>' : '');
  } else if (casilla) {
    const [r, c] = casilla;
    ficha.innerHTML = `<div class="cab"><h2>Casilla ${coord(casilla)}</h2>` +
      `<span class="grande" lang="ar">${TABULA.tablilla[r][c]}</span></div>` + notaCasilla(casilla) +
      (LETRAS[TABULA.tablilla[r][c]] ? `<p class="datos">${LETRAS[TABULA.tablilla[r][c]]}` +
        (refLetra[TABULA.tablilla[r][c]] ? ` <button type="button" class="enlace" data-lectura="${refLetra[TABULA.tablilla[r][c]]}">La ficha de la letra</button>` : '') + '</p>' : '') + (ns.length
        ? `<p class="datos">${ns.length === 1 ? 'La escribe un Nombre' : `La comparten ${ns.length} Nombres`}:</p>` +
          ns.map(n => fila(porN[n])).join('')
        : `<p class="datos">${TABULA.vacia}</p>`);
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
      `<span class="grande" lang="ar" dir="rtl">${x.voc || x.ar}</span></div><p>${x.glosa}</p>` + sentido(x, enElCoran(x.tr),
      `<p class="datos">Valor ${x.valor} · ${x.camino.length} casillas, de la ${coord(x.camino[0])} a la ` +
      `${coord(x.camino.at(-1))}</p>` +
      `<p class="datos">${figura(x.familia)} Sello: ${UNA[x.familia]}, ` + (x.grupo
        ? `del <button type="button" class="enlace" data-grupo="${x.grupo}">grupo ${x.grupo}</button> de semejantes` +
          (x.relacion ? ` (${x.relacion})` : '')
        : `<button type="button" class="enlace" data-unicos="${x.familia}">único</button>`) + '</p>' +
      `<p class="datos">${x.ecos.length ? `Se lee ${x.ecos.length} ${x.ecos.length === 1 ? 'vez' : 'veces'} más fuera de su ` +
        `camino: sus ecos, a trazos.` : 'No se lee fuera de su camino.'}</p>` +
      relacionados('Se cruza con', x.toca) + relacionados('Vale lo mismo', parientes(x)) +
      (x.toca.length ? '' : `<p class="datos">No comparte casilla con ningún otro.</p>`));
  } else {
    ficha.innerHTML = intro() + `<p class="ayuda">Pasa el cursor por una casilla para ver ` +
      `qué Nombres la escriben, o por un Nombre de la lista para seguir su camino y sus ecos. Un clic lo deja fijo; otro ` +
      `clic o Esc lo suelta.</p>`;
  }
}

// lo que es la tablilla: de una planetaria, el significado de su planeta (el de la lectura del cielo) y cómo se hizo
function intro() {
  const k = TABULA.clave && lecturaDe[TABULA.clave];
  return `<div class="cab"><h2 class="recto">${TABULA.titulo}</h2></div>` +
    (k ? `<div class="significado">${lectura(k[1])[1].largo}</div>` : '') + TABULA.intro +
    (k ? `<p class="datos">${aLectura(k, `Sus Nombres en la tabla principal`)}</p>` : '');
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
const fueraN = Q.has('n') ? TABULA.fuera.findIndex(x => x.n === +Q.get('n')) : -1;   // un Nombre de la lista que no está en ella
if (porN[Q.get('n')]) fijar({ns: [+Q.get('n')]});
else if (fueraN >= 0) fijar(seleccion({dataset: {fuera: String(fueraN)}}));
else if (TABULA.fuera[Q.get('f')]) fijar(seleccion({dataset: {fuera: Q.get('f')}}));
else if (TABULA.lecturas && Q.get('l')?.includes('.')) fijar(seleccion({dataset: {lectura: Q.get('l')}}));
