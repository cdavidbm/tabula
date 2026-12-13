// El libro en la web (docs/2026-12-12-libro-web-diseno.md). Las páginas las genera arte/libro.py; esto las anima: el tema
// (el mismo de la tablilla), la barra y el avance, las fichas que suben desde abajo (notas, marcas, Nombres, índice), las
// láminas a pantalla completa, las escenas (la figura fija mientras pasa el texto) y la voz (como la del sitio de estudio
// del Corán: la síntesis del propio dispositivo).
'use strict';
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const DATOS = JSON.parse($('#datos-libro').textContent);
const NS = 'http://www.w3.org/2000/svg';
const quieto = matchMedia('(prefers-reduced-motion: reduce)').matches;
function el(tag, attrs, padre) {
  const e = document.createElementNS(NS, tag);
  for (const k in attrs) e.setAttribute(k, attrs[k]);
  if (padre) padre.appendChild(e);
  return e;
}
const esc = s => String(s).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));

/* ── El tema, como en la tablilla ── */
const botonTema = $('#tema');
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

/* ── La barra y el avance ── */
const portada = $('.portada'), avance = $('#avance');
function alDesplazar() {
  const max = document.documentElement.scrollHeight - innerHeight;
  avance.style.width = (max > 0 ? 100 * scrollY / max : 0) + '%';
  document.body.classList.toggle('leyendo', scrollY > (portada ? portada.offsetHeight * .55 : -1));
}

/* ── Los párrafos entran con un fundido ── */
if (!quieto && 'IntersectionObserver' in window) {
  const ver = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('visto'); ver.unobserve(e.target); } }),
    {rootMargin: '0px 0px -8% 0px'});
  $$('.texto > p, .texto > ul, .texto > ol, .texto > h2, .texto > .orla').forEach(x => {
    if (x.getBoundingClientRect().top > innerHeight) { x.classList.add('revela'); ver.observe(x); }
  });
  const citas = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) e.target.classList.add('visto'); }), {rootMargin: '-25% 0px -25% 0px'});
  $$('.escena.cita').forEach(x => citas.observe(x));
} else $$('.escena.cita').forEach(x => x.classList.add('visto'));

/* ── La hoja que sube desde abajo ── */
const hoja = $('#hoja'), cuerpo = $('.cuerpo', hoja);
const MARCAS = {E: 'La fuente lo dice.', D: 'Se deriva de los datos o de dos fuentes.', P: 'Lo propone este libro.',
  O: 'Viene de una fuente operativa (al-Būnī) y se usa como base declarada.', X: 'Viene de fuera de las fuentes del libro.'};
let quienAbrio = null;
function abrir(html, desde) {
  cuerpo.innerHTML = html; cuerpo.dataset.tr = ''; hoja.hidden = false; hoja.scrollTop = 0; quienAbrio = desde || null;
  $('.cerrar', hoja).focus({preventScroll: true});
}
function cerrar() { if (hoja.hidden) return; hoja.hidden = true; if (quienAbrio) quienAbrio.focus({preventScroll: true}); }
$('.cerrar', hoja).addEventListener('click', cerrar);
document.addEventListener('keydown', e => { if (e.key === 'Escape') { cerrar(); cerrarPantalla(); } });
document.addEventListener('click', e => {
  const b = e.target.closest('button');
  if (!hoja.hidden && !e.target.closest('#hoja') && !(b && b.matches('.nota, .marca, .nombre, .ind'))) cerrar();
  if (!b) return;
  if (b.classList.contains('nota')) {
    const li = document.getElementById('fn' + b.dataset.nota);
    abrir(`<h3>Nota ${b.dataset.nota}</h3>${li ? li.innerHTML : ''}`, b);
  } else if (b.classList.contains('marca')) {
    abrir(`<h3>Marca ${b.dataset.m}</h3><p>${MARCAS[b.dataset.m]}</p><p style="color:var(--tinta-2);font-size:.95rem">Las marcas de evidencia: ` +
      'E, la fuente lo dice; D, se deriva de los datos o de dos fuentes; P, lo propone este libro; O, fuente operativa; X, de fuera de las fuentes. ' +
      'Toda lectura de la tablilla es P.</p>', b);
  } else if (b.classList.contains('nombre')) {
    abrirNombre(b.dataset.tr, b);
  } else if (b.classList.contains('ind')) {
    abrir($('#t-indice').innerHTML, b);
  } else if (b.classList.contains('ampliar')) {
    abrirPantalla(b);
  }
});
function abrirNombre(tr, desde) {
    const d = DATOS.nombres[tr];
    if (!d) return;
    const [n, ar, glosa, valor] = d;
    // lo corto, enseguida; la ficha entera (la de la tablilla) llega con fichas.json, que se pide una vez
    abrir(`<h3>${esc(tr)}</h3><div class="cab-n"><span class="sello" aria-hidden="true"></span><p class="ar" lang="ar" dir="rtl">${ar}</p></div>` +
      `<p>${glosa ? esc(glosa[0].toUpperCase() + glosa.slice(1)) + ' · ' : ''}vale ${valor} · ` +
      `<a class="ir" href="../tablilla.html?n=${n}">verlo en la tablilla →</a></p><div class="ficha-n"></div>`, desde);
    cuerpo.dataset.tr = tr;
    pedirFichas().then(F => {
      const f = F && F[tr];
      if (!f || hoja.hidden || cuerpo.dataset.tr !== tr) return;
      $('.sello', cuerpo).innerHTML = sello(f.c, f.k);
      $('.ficha-n', cuerpo).innerHTML = f.h;
    });
}
const TR = Object.fromEntries(Object.entries(DATOS.nombres).map(([tr, v]) => [v[0], tr]));   // n → tr
// una casilla tocada: la ficha de su Nombre o, si pasan varios, la lista de ellos
function abrirCasilla(t, r, k, ns, desde) {
  if (ns.length === 1 && TR[ns[0]]) { abrirNombre(TR[ns[0]], desde); return; }
  abrir(`<h3>La casilla ${r + 1}·${t.lado - k}</h3><p>Pasan por ella ${ns.length} Nombres:</p><p class="lista-n">` +
    ns.filter(n => TR[n]).map(n => `<button type="button" class="nombre" data-tr="${esc(TR[n])}"><span class="punto" style="background: var(--c${t.nombres[n][1]})"></span>` +
      `<i>${esc(TR[n])}</i></button>`).join('') + '</p>', desde);
}

let fichas = null;
const pedirFichas = () => fichas ??= fetch('fichas.json').then(r => r.json()).catch(() => null);
// el sello: el camino solo, en su color, con un punto donde empieza (como en la tablilla)
function sello(cam, color) {
  const T = 14, rs = cam.map(p => p[0]), ks = cam.map(p => p[1]), r0 = Math.min(...rs), k0 = Math.min(...ks);
  const w = (Math.max(...ks) - k0 + 1) * T, h = (Math.max(...rs) - r0 + 1) * T;
  const pts = cam.map(([r, k]) => [(k - k0) * T + T / 2, (r - r0) * T + T / 2]);
  return `<svg viewBox="-2 -2 ${w + 4} ${h + 4}" width="${w + 4}" height="${h + 4}" style="color: var(--c${color})">` +
    `<polyline points="${pts.map(p => p.join(',')).join(' ')}" fill="none" stroke="currentColor" stroke-width="2.4" ` +
    `stroke-linecap="round" stroke-linejoin="round"/><circle cx="${pts[0][0]}" cy="${pts[0][1]}" r="3.4" fill="currentColor"/></svg>`;
}

/* ── Las láminas, a pantalla completa (se amplían con los dedos) ── */
let pantalla = null;
function abrirPantalla(b) {
  pantalla = document.createElement('div');
  pantalla.className = 'pantalla';
  pantalla.setAttribute('role', 'dialog'); pantalla.setAttribute('aria-label', 'Lámina a pantalla completa');
  pantalla.desde = b;
  pantalla.innerHTML = '<button type="button" class="cerrar" aria-label="Cerrar">×</button>';
  const viva = b.closest('figure') && $('.viva', b.closest('figure'));
  if (viva) pantalla.classList.add('viva-p');
  pantalla.appendChild((viva || $('svg', b)).cloneNode(true));
  document.body.appendChild(pantalla);
  $('.cerrar', pantalla).addEventListener('click', cerrarPantalla);
  $('.cerrar', pantalla).focus();
  const s = (viva ? $('.viva', pantalla) : $('svg', pantalla)).getBoundingClientRect();
  pantalla.scrollLeft = (s.width - innerWidth) / 2;
}
function cerrarPantalla() { if (pantalla) { const b = pantalla.desde; pantalla.remove(); pantalla = null; b.focus({preventScroll: true}); } }

/* ── Las escenas ── */
const S = 10;   // lado de una casilla en el dibujo
function dibujar(id, op = {}) {
  const t = DATOS.tablillas[id], L = t.lado, M = t.basmala.length ? 1.7 * S : .4 * S, W = L * S + 2 * M;
  const c = (r, k) => [M + (k + .5) * S, M + (r + .5) * S];
  const svg = el('svg', {viewBox: `0 0 ${W} ${W}`, class: 'tab', role: 'img'});
  const zoom = el('g', {class: 'zoom'}, svg);
  for (const [r, k] of t.sombra) el('rect', {x: M + k * S, y: M + r * S, width: S, height: S, class: 'sombra'}, zoom);
  if (t.reticula && t.reticula < L) {
    for (let i = t.reticula; i < L; i += t.reticula) {
      el('line', {x1: M + i * S, y1: M, x2: M + i * S, y2: M + L * S, class: 'reticula', 'stroke-width': .5}, zoom);
      el('line', {x1: M, y1: M + i * S, x2: M + L * S, y2: M + i * S, class: 'reticula', 'stroke-width': .5}, zoom);
    }
  }
  const region = {};
  for (const [e, cs] of Object.entries(t.regiones)) for (const [r, k] of cs) {
    region[r + ',' + k] = e;
    if (op.tinte) el('rect', {x: M + k * S, y: M + r * S, width: S, height: S, class: `tinte t-${e}`}, zoom);
  }
  if (Object.keys(region).length) {   // la frontera de las piezas de la elemental
    const g = el('g', {class: 'pieza', 'stroke-width': 1.1}, zoom);
    for (let r = 0; r < L; r++) for (let k = 0; k < L; k++) {
      const a = region[r + ',' + k];
      if (k + 1 < L && region[r + ',' + (k + 1)] !== a) el('line', {x1: M + (k + 1) * S, y1: M + r * S, x2: M + (k + 1) * S, y2: M + (r + 1) * S}, g);
      if (r + 1 < L && region[(r + 1) + ',' + k] !== a) el('line', {x1: M + k * S, y1: M + (r + 1) * S, x2: M + (k + 1) * S, y2: M + (r + 1) * S}, g);
    }
  }
  const caminos = el('g', {class: 'caminos'}, zoom), porN = {};
  for (const [n, [cam, color]] of Object.entries(t.nombres)) {
    porN[n] = el('polyline', {points: cam.map(([r, k]) => c(r, k).join(',')).join(' '), class: 'camino',
      stroke: `var(--c${color})`, 'stroke-width': 1.15}, caminos);
  }
  const extra = el('g', {class: 'extra'}, zoom), letras = el('g', {class: 'letras'}, zoom), porC = {};
  t.grid.forEach((fila, r) => [...fila].forEach((l, k) => {
    const [x, y] = c(r, k), e = el('text', {x, y: y + .3, 'font-size': S * .58, 'stroke-width': S * .13}, letras);
    e.textContent = l; porC[r + ',' + k] = e;
  }));
  if (t.basmala.length) {
    const g = el('g', {class: 'orla-b'}, zoom), n = t.basmala.length, ext = M - .85 * S;
    t.basmala.forEach((l, i) => {
      const q = (i + .5) / n;
      for (const [x, y] of [[M + (1 - q) * L * S, ext], [ext, M + q * L * S], [M + q * L * S, W - ext], [W - ext, M + (1 - q) * L * S]])
        el('text', {x, y, 'font-size': S * .62}, g).textContent = l;
    });
  }
  svg.addEventListener('click', e => {   // la casilla tocada: quién pasa por ella (de los caminos que se ven)
    const p = new DOMPoint(e.clientX, e.clientY).matrixTransform(zoom.getScreenCTM().inverse());
    const k = Math.floor((p.x - M) / S), r = Math.floor((p.y - M) / S);
    if (r < 0 || k < 0 || r >= L || k >= L) return;
    const ns = Object.keys(t.nombres).filter(n => !porN[n].classList.contains('fuera') && t.nombres[n][0].some(([a, b]) => a === r && b === k)).map(Number);
    if (!ns.length) return;
    e.stopPropagation();
    abrirCasilla(t, r, k, ns, null);
  });
  return {svg, zoom, extra, porN, porC, t, c, W, M};
}
function enfocar(fig, celdas, maxS = 3.2) {
  if (!celdas || !celdas.length) { fig.zoom.style.transform = ''; return; }
  let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
  for (const [r, k] of celdas) { const [x, y] = fig.c(r, k); x0 = Math.min(x0, x); y0 = Math.min(y0, y); x1 = Math.max(x1, x); y1 = Math.max(y1, y); }
  const pad = 2.2 * S, s = Math.max(1, Math.min(maxS, fig.W / (Math.max(x1 - x0, y1 - y0) + 2 * pad)));
  const tx = fig.W / 2 - s * (x0 + x1) / 2, ty = fig.W / 2 - s * (y0 + y1) / 2;
  fig.zoom.style.transform = s <= 1.02 ? '' : `translate(${tx.toFixed(1)}px, ${ty.toFixed(1)}px) scale(${s.toFixed(3)})`;
}
const camino = (fig, n) => fig.t.nombres[n][0];
function marcarLetras(fig, celdas, encendidas) {
  for (const e of Object.values(fig.porC)) e.classList.remove('en', 'lit');
  for (const [r, k] of celdas) fig.porC[r + ',' + k].classList.add('en');
  for (const [r, k] of encendidas || celdas) fig.porC[r + ',' + k].classList.add('lit');
}
const fmt = n => n >= 10000 ? n.toLocaleString('fr-FR').replace(/\s/g, ' ') : String(n);

const ESCENAS = [];
function montar(esc_) {
  const d = JSON.parse($('script.datos', esc_).textContent), fija = $('.fija', esc_), pasos = $$('.paso', esc_), pie = document.createElement('p');
  pie.className = 'pie-fig';
  const E = {el: esc_, d, pasos, i: null};
  if (d.tipo === 'cifras') {
    const grande = $('.grande', fija), quien = $('.quien', fija), regla = $('.regla', fija);
    const todos = d.valores.flat(), lo = Math.log10(Math.min(...todos)), hi = Math.log10(Math.max(...todos));
    const pos = v => hi > lo ? 100 * (Math.log10(v) - lo) / (hi - lo) : 50;
    regla.innerHTML = todos.map((v, j) => `<i class="punto" data-j="${j}" style="left:${pos(v).toFixed(1)}%"></i>`).join('') +
      `<span class="ext" style="left:0">${fmt(Math.min(...todos))}</span><span class="ext" style="right:0">${fmt(Math.max(...todos))}</span>`;
    let ahora = 0, anim, cola = [];
    grande.textContent = fmt(d.valores[0][0]); ahora = d.valores[0][0];
    const contar = (a, b) => new Promise(ok => {
      cancelAnimationFrame(anim);
      if (quieto) { grande.textContent = fmt(b); ok(); return; }
      const t0 = performance.now(), dur = 850;
      const paso = t => { const k = Math.max(0, Math.min(1, (t - t0) / dur)), e = 1 - Math.pow(1 - k, 3);
        grande.textContent = fmt(Math.round(a + (b - a) * e)); if (k < 1) anim = requestAnimationFrame(paso); else ok(); };
      anim = requestAnimationFrame(paso);
      setTimeout(() => { grande.textContent = fmt(b); ok(); }, dur + 80);
    });
    E.poner = async i => {
      const base = d.valores.slice(0, Math.max(i, 0)).flat().length, vs = d.valores[Math.max(i, 0)], qs = d.quien[Math.max(i, 0)];
      const mio = cola = [];
      for (let j = 0; j < vs.length; j++) {
        if (cola !== mio) return;
        quien.innerHTML = esc(qs[j]);
        $$('.punto', regla).forEach(p => { p.classList.toggle('on', +p.dataset.j <= base + j); p.classList.toggle('ahora', +p.dataset.j === base + j); });
        if (vs[j] !== ahora) { const a = ahora; ahora = vs[j]; await contar(a, vs[j]); }
        if (j < vs.length - 1) await new Promise(ok => setTimeout(ok, 700));
      }
    };
    ESCENAS.push(E); return;
  }
  let fig = null;
  const poner = id => { fija.innerHTML = ''; fig = dibujar(id); fija.append(fig.svg, pie); };
  if (d.tipo === 'tablillas') {
    E.poner = i => {
      const id = d.ids[Math.max(i, 0)];
      if (!fig || fig.id !== id) { poner(id); fig.id = id; }
      // antes de su primer párrafo se ven solo las letras; al llegar, los caminos
      for (const p of Object.values(fig.porN)) p.classList.toggle('fuera', i < 0);
      pie.textContent = DATOS.tablillas[id].titulo || '';
    };
  } else {
    poner(d.tab);
    const todas = Object.values(fig.porN);
    if (d.tipo === 'trazado') {
      const cam = camino(fig, d.n), L = cam.length, P = pasos.length;
      fig.porN[d.n].classList.add('fuera');
      const tramos = [];
      for (let j = 1; j < L; j++) {
        const [x1, y1] = fig.c(...cam[j - 1]), [x2, y2] = fig.c(...cam[j]), len = Math.hypot(x2 - x1, y2 - y1);
        tramos.push(el('line', {x1, y1, x2, y2, class: 'tramo', 'stroke-width': 1.5, 'stroke-dasharray': len, 'stroke-dashoffset': len}, fig.extra));
      }
      const [ax, ay] = fig.c(...cam[0]), anillo = el('circle', {cx: ax, cy: ay, r: S * .46, class: 'anillo', 'stroke-width': .8, opacity: 0}, fig.extra);
      const info = Object.entries(DATOS.nombres).find(([, v]) => v[0] === d.n);
      pie.innerHTML = info ? `${esc(info[0])} · <span lang="ar" dir="rtl">${info[1][1]}</span> · ${info[1][3]}` : '';
      E.poner = i => {
        const k = i < 0 ? -1 : P === 1 ? L - 1 : Math.round(i * (L - 1) / (P - 1));
        tramos.forEach((t, j) => t.style.strokeDashoffset = j + 1 <= k ? 0 : t.getAttribute('stroke-dasharray'));
        anillo.setAttribute('opacity', k >= 0 ? 1 : 0);
        fig.svg.classList.toggle('foco', k >= 0);
        todas.forEach(p => p.classList.toggle('tenue', k >= 0 && p !== fig.porN[d.n]));
        marcarLetras(fig, k >= 0 ? cam : [], cam.slice(0, k + 1));
        if (k < 0) for (const e of cam) fig.porC[e.join(',')].classList.remove('en');
        enfocar(fig, k >= 0 ? cam : null);
      };
    } else if (d.tipo === 'aparecen') {
      const N = d.orden.length, P = Math.max(1, pasos.length), tapa = esc_.classList.contains('tapa');
      E.poner = i => {
        const cuantos = i < 0 ? 0 : Math.ceil((i + 1) * N / P);
        d.orden.forEach((n, j) => fig.porN[n].classList.toggle('fuera', j >= cuantos));
        pie.textContent = cuantos ? `${cuantos} de ${N} Nombres` : '';
      };
      if (tapa) {   // la tapa del libro: aparecen todos, en el orden de trazado, en unos segundos
        pie.remove();
        d.orden.forEach(n => fig.porN[n].classList.add('fuera'));
        d.orden.forEach((n, j) => setTimeout(() => fig.porN[n].classList.remove('fuera'), quieto ? 0 : 300 + j * 22));
        E.poner = () => {};
      }
    } else if (d.tipo === 'resaltar') {
      const anillos = el('g', {}, fig.extra);
      E.poner = i => {
        anillos.innerHTML = '';
        fig.svg.classList.toggle('foco', i >= 0);
        if (i < 0) { todas.forEach(p => p.classList.remove('tenue')); marcarLetras(fig, []); enfocar(fig, null); pie.textContent = ''; return; }
        const g = d.grupos[i], celdas = [];
        todas.forEach(p => p.classList.add('tenue'));
        for (const n of g.ns) { fig.porN[n].classList.remove('tenue'); celdas.push(...camino(fig, n)); }
        for (const [r, k] of g.cs) { const [x, y] = fig.c(r, k); el('circle', {cx: x, cy: y, r: S * .5, class: 'anillo', 'stroke-width': .9}, anillos); celdas.push([r, k]); }
        marcarLetras(fig, celdas);
        enfocar(fig, celdas);
        const nombres = g.ns.map(n => (Object.entries(DATOS.nombres).find(([, v]) => v[0] === n) || [''])[0]).filter(Boolean);
        pie.textContent = nombres.concat(g.cs.map(([r, k]) => `${r + 1}·${fig.t.lado - k}`)).join(' · ');
      };
    }
  }
  ESCENAS.push(E);
}
$$('.escena[data-tipo]').forEach(montar);

/* ── Las láminas del libro, dibujadas con sus datos (libro.py: lamina_viva) ── */
const leyenda = items => `<p class="leyenda">${items.join('')}</p>`;
const VIVAS = {
  tablillas(caja, d) {   // una o varias tablillas enteras (los 99, las planetarias, las de los elementos)
    caja.classList.add(d.ids.length > 1 ? 'varias' : 'una');
    for (const id of d.ids) {
      const t = DATOS.tablillas[id], item = document.createElement('div');
      item.className = 'mini';
      if (d.ids.length > 1) item.innerHTML = `<a class="tit" href="../tablilla.html${id === 'principal' ? '' : '?t=' + id}">${esc(t.corto)} · ${t.lado} × ${t.lado}</a>`;
      const fig = dibujar(id);
      if (id !== 'principal') for (const [n, [cam, color]] of Object.entries(t.nombres)) {
        const [x, y] = fig.c(...cam[0]);
        el('circle', {cx: x, cy: y, r: S * .17, fill: `var(--c${color})`}, fig.extra);
        el('text', {x: x - S * .26, y: y - S * .3, class: 'num-n', fill: `var(--c${color})`}, fig.extra).textContent = n;
      }
      item.appendChild(fig.svg);
      caja.appendChild(item);
    }
  },
  todos(caja) {   // los 156 caminos, sin las letras
    const fig = dibujar('principal');
    fig.svg.classList.add('sin-letras');
    caja.appendChild(fig.svg);
  },
  elemental(caja) {   // las cuatro piezas, teñidas; solo las letras
    const fig = dibujar('elemental', {tinte: true});
    fig.svg.classList.add('solo-letras');
    caja.appendChild(fig.svg);
    caja.insertAdjacentHTML('beforeend', leyenda(['fuego', 'aire', 'agua', 'tierra'].map(e => `<span><i class="sw t-${e}"></i>${e}</span>`)));
  },
  nudos(caja) {   // cada casilla compartida, más intensa cuantos más Nombres pasan; en las de cuatro o más, el número
    const fig = dibujar('principal'), cuenta = {};
    fig.svg.classList.add('solo-letras');
    for (const [cam] of Object.values(fig.t.nombres)) for (const [r, k] of cam) cuenta[r + ',' + k] = (cuenta[r + ',' + k] || 0) + 1;
    for (const [rk, v] of Object.entries(cuenta)) {
      if (v < 2) continue;
      const [r, k] = rk.split(',').map(Number);
      el('rect', {x: fig.M + k * S, y: fig.M + r * S, width: S, height: S, class: `nudo n${v}`}, fig.extra);
      if (v >= 4) el('text', {x: fig.M + k * S + 1.1, y: fig.M + r * S + 2.6, class: 'nudo-num'}, fig.extra).textContent = v;
    }
    caja.appendChild(fig.svg);
    caja.insertAdjacentHTML('beforeend', leyenda([2, 3, 4, 5, 6].map(v => `<span><i class="sw nudo n${v}"></i>${v} Nombres</span>`)));
  },
  trazado(caja, d) {   // al-Muhaymin con el número de cada letra; al-Mannān a trazos
    const fig = dibujar('principal'), mu = camino(fig, d.n), ma = camino(fig, d.otro);
    for (const [n, p] of Object.entries(fig.porN)) p.classList.toggle('tenue', +n !== d.n && +n !== d.otro);
    fig.porN[d.n].classList.add('destacado');
    fig.porN[d.n].style.stroke = 'var(--rojo)';
    fig.porN[d.otro].classList.add('a-trazos');
    fig.porN[d.otro].style.stroke = 'var(--c0)';
    mu.forEach(([r, k], i) => {
      const [x, y] = fig.c(r, k);
      el('circle', {cx: x + S * .34, cy: y - S * .3, r: S * .2, class: 'paso-n'}, fig.extra);
      el('text', {x: x + S * .34, y: y - S * .3 + .1, class: 'paso-t'}, fig.extra).textContent = i + 1;
    });
    fig.svg.classList.add('foco');
    marcarLetras(fig, [...mu, ...ma], mu);
    enfocar(fig, [...mu, ...ma], 2.6);
    caja.appendChild(fig.svg);
    const v = DATOS.nombres[TR[d.n]];
    caja.insertAdjacentHTML('beforeend', leyenda([`<span><i class="sw" style="background: var(--rojo)"></i>${esc(TR[d.n])} · ${v ? v[3] : ''}</span>`,
      `<span><i class="sw sw-trazos" style="--sw: var(--c0)"></i>${esc(TR[d.otro])}, a trazos</span>`]));
  },
  parejas(caja, d) {   // las doce parejas, cada una en su color; tocar una en la leyenda la deja sola
    const fig = dibujar('principal'), en = new Set(d.pares.flatMap(p => p.slice(0, 2)));
    const color = i => `var(--c${[0, 1, 2, 3, 4, 6][i % 6]})`;
    for (const [n, p] of Object.entries(fig.porN)) p.classList.toggle('fuera', !en.has(+n));
    d.pares.forEach(([a, b], i) => { for (const n of [a, b]) { fig.porN[n].style.stroke = color(i); fig.porN[n].classList.add('destacado'); fig.porN[n].classList.toggle('a-trazos', i >= 6); } });
    fig.svg.classList.add('foco');
    marcarLetras(fig, d.pares.flatMap(([a, b]) => [...camino(fig, a), ...camino(fig, b)]), []);
    caja.appendChild(fig.svg);
    const ley = document.createElement('div');
    ley.className = 'pares';
    ley.innerHTML = d.pares.map(([a, b, dist], i) => `<button type="button" data-i="${i}" aria-pressed="false"><i class="sw${i >= 6 ? ' sw-trazos' : ''}" style="--sw: ${color(i)}"></i>` +
      `<i>${esc(TR[a] || a)}</i> y <i>${esc(TR[b] || b)}</i> <small>· ${dist}</small></button>`).join('');
    caja.appendChild(ley);
    ley.addEventListener('click', e => {
      const bt = e.target.closest('button[data-i]');
      if (!bt) return;
      const on = bt.getAttribute('aria-pressed') !== 'true';
      $$('button', ley).forEach(x => x.setAttribute('aria-pressed', x === bt && on));
      const [a, b] = d.pares[+bt.dataset.i];
      for (const [n, p] of Object.entries(fig.porN)) if (en.has(+n)) p.classList.toggle('tenue', on && +n !== a && +n !== b);
    });
  },
  raices(caja, d) {   // la sopa de letras: las lecturas en línea recta, sobre las letras
    const fig = dibujar('principal'), L = fig.t.lado;
    fig.svg.classList.add('solo-letras');
    for (const cs of d.rectas) el('polyline', {points: cs.map(i => fig.c(Math.floor(i / L), i % L).join(',')).join(' '), class: 'recta'}, fig.extra);
    caja.appendChild(fig.svg);
  },
  sellos(caja, d) {   // los 156 sellos por familias; cada uno abre su ficha
    const P = DATOS.tablillas.principal.nombres;
    caja.classList.add('sellos-viva');
    caja.innerHTML = d.familias.map(([f, ns]) => `<h4 class="fam">${f[0].toUpperCase() + f.slice(1)} <small>${ns.length}</small></h4><div class="sellos">` +
      ns.map(n => `<button type="button" class="nombre sello-b" data-tr="${esc(TR[n])}" title="${esc(TR[n])}">${sello(...P[n])}` +
        `<span lang="ar" dir="rtl">${DATOS.nombres[TR[n]][1]}</span></button>`).join('') + '</div>').join('');
  },
};
for (const f of $$('figure.viva-fig')) {
  const d = JSON.parse($('script.datos', f).textContent), caja = $('.viva', f);
  VIVAS[d.tipo](caja, d);
  if (d.tipo !== 'sellos') $('figcaption', f).insertAdjacentHTML('afterbegin', '<button type="button" class="ampliar ampliar-v" aria-label="Ver a pantalla completa">⤢</button>');
}
function escenas() {
  const ancho = innerWidth >= 1000, lim = innerHeight * (ancho ? .62 : .74);
  for (const E of ESCENAS) {
    if (!E.pasos.length) { if (E.i === null) { E.i = 0; E.poner(0); } continue; }
    const r = E.el.getBoundingClientRect();
    if (r.bottom < -innerHeight || r.top > 2 * innerHeight) continue;
    let i = -1;
    E.pasos.forEach((p, j) => { if ($('p', p).getBoundingClientRect().top < lim) i = j; });
    if (i !== E.i) { E.i = i; E.poner(i); }
  }
}
let pendiente = false;
addEventListener('scroll', () => { if (!pendiente) { pendiente = true; requestAnimationFrame(() => { pendiente = false; alDesplazar(); escenas(); }); } }, {passive: true});
addEventListener('resize', () => { alDesplazar(); escenas(); });
alDesplazar(); escenas();
window.libroEscenas = escenas;   // para arte/prueba_libro.py: actualizar sin esperar al siguiente fotograma

/* ── La voz (como voz.ts del sitio de estudio del Corán) ── */
const sintesis = 'speechSynthesis' in window && typeof SpeechSynthesisUtterance !== 'undefined' ? speechSynthesis : null;
const botonVoz = $('#voz');
if (sintesis && botonVoz && $('#texto') && !document.body.classList.contains('portada-libro')) {
  botonVoz.hidden = false;
  const ICO = {
    ant: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 5h2v14H6zM20 5v14L9 12z"/></svg>',
    sig: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M16 5h2v14h-2zM4 5v14l11-7z"/></svg>',
    play: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4v16l13-8z"/></svg>',
    pausa: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 4h4v16H6zM14 4h4v16h-4z"/></svg>',
    fin: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6.4 5 12 10.6 17.6 5 19 6.4 13.4 12l5.6 5.6-1.4 1.4L12 13.4 6.4 19 5 17.6 10.6 12 5 6.4z"/></svg>',
  };
  const repro = document.createElement('div');
  repro.className = 'repro'; repro.inert = true;
  repro.innerHTML = `<button type="button" class="repro__etq" data-r="etq" title="Ir a lo que suena"></button><div class="repro__fila">
    <button type="button" class="repro__b" data-r="ant" aria-label="Anterior">${ICO.ant}</button>
    <button type="button" class="repro__b repro__b--p" data-r="pp" aria-label="Pausa">${ICO.pausa}</button>
    <button type="button" class="repro__b" data-r="sig" aria-label="Siguiente">${ICO.sig}</button>
    <button type="button" class="repro__t" data-r="vel" aria-label="Velocidad">1×</button>
    <button type="button" class="repro__t" data-r="mas" aria-expanded="false" aria-label="Más opciones">⋯</button>
    <button type="button" class="repro__b" data-r="fin" aria-label="Detener">${ICO.fin}</button></div><div class="repro__mas" hidden></div>`;
  document.body.appendChild(repro);
  const etq = $('[data-r=etq]', repro), pp = $('[data-r=pp]', repro), mas = $('.repro__mas', repro);
  const VEL = [1, 1.15, 1.3, 1.5, 0.85];
  let vel = 1, vozId = '';
  try { vel = +(localStorage.getItem('libro:vel') || 1); vozId = localStorage.getItem('libro:voz') || ''; } catch (e) {}
  if (!VEL.includes(vel)) vel = 1;
  const SALTA = 'button.marca, button.nota, [lang="ar"], sup';
  const limpiar = t => t.replace(/\bn\.º\s*/g, 'número ').replace(/\bn\.os\s*/g, 'números ').replace(/(\d+):(\d+)/g, '$1, $2').replace(/(\d+)·(\d+)/g, '$1 $2').replace(/§§?\s*/g, 'sección ')
    .normalize('NFD').replace(/[̀̂̄-̇̉-ͯ]/g, '').normalize('NFC')
    .replace(/\[[EDPOX]\]/g, '').replace(/[ʿʾʻʼ‘’`´]/g, '').replace(/[←↑→↓↖↗↘↙✦]/g, '').replace(/\s+([,.;:!?)])/g, '$1').replace(/\s{2,}/g, ' ').trim();
  // Las frases de un elemento: lo que se dice y el trozo del documento que se resalta
  function frases(e) {
    const nodos = [], w = document.createTreeWalker(e, NodeFilter.SHOW_TEXT);
    let todo = '';
    for (let n; (n = w.nextNode());) { if (n.parentElement.closest(SALTA)) continue; nodos.push([n, todo.length]); todo += n.data; }
    const rango = (a, b) => {
      const r = document.createRange(); let ok = false;
      for (const [n, o] of nodos) {
        if (!ok && a < o + n.data.length) { r.setStart(n, Math.max(0, a - o)); ok = true; }
        if (ok && b <= o + n.data.length) { r.setEnd(n, Math.max(0, b - o)); return r; }
      }
      return r;
    };
    // corta tras . ! ? ; : salvo entre cifras (7:180, 1.5) y tras el punto de una abreviatura: lo que sigue va en
    // minúscula, en cifra o es º (n.º 33, n.os 17, cap. 3, p. 348)
    const sig = j => { while (/\s/.test(todo[j] || '')) j++; return todo[j] || ''; };
    const corta = i => /[.!?;:]/.test(todo[i]) && !(/\d/.test(todo[i - 1] || '') && /\d/.test(todo[i + 1] || ''))
      && !(todo[i] === '.' && /[\p{Ll}\dºª]/u.test(sig(i + 1)));
    const out = [], cortes = [];
    for (let i = 0; i < todo.length; i++) if (corta(i)) { let b = i + 1; while (/[.!?;:]/.test(todo[b] || '')) b++; cortes.push(b); i = b - 1; }
    if (cortes[cortes.length - 1] !== todo.length) cortes.push(todo.length);
    let a0 = 0;
    for (const b of cortes) {
      let a = a0; a0 = b;
      while (a < b && /\s/.test(todo[a])) a++;
      if (a >= b) continue;
      let dicho = limpiar(todo.slice(a, b));
      // los motores cortan los enunciados muy largos: se parten por las comas
      const trozos = dicho.length > 260 ? dicho.split(/(?<=,)\s+/) : [dicho];
      trozos.forEach((x, j) => { if (/\p{L}/u.test(x)) out.push({dicho: x, rango: j === 0 ? rango(a, b) : null}); });
    }
    return out;
  }
  const refs = $('#referencias');
  const recoger = () => $$('#texto h2, #texto h3, #texto p, #texto li').filter(e => !e.closest('.notas, .tabla, figure, .escena.cita, .fija') &&
    !(refs && (refs === e || refs.compareDocumentPosition(e) & Node.DOCUMENT_POSITION_FOLLOWING)) && !(e.matches('li') && e.querySelector('p')) &&
    limpiar(e.textContent).length > 1);
  let unidades = [], ui = -1, fr = [], fi = 0, gen = 0, activo = false, pausado = false, cerrojo = null, vivo;
  const resaltar = r => { if (window.CSS && CSS.highlights) { if (r) CSS.highlights.set('voz', new Highlight(r)); else CSS.highlights.delete('voz'); } };
  const vocesEs = () => sintesis.getVoices().filter(v => /^es([-_]|$)/i.test(v.lang))
    .sort((a, b) => (b.localService - a.localService) || a.name.localeCompare(b.name));
  const vozElegida = () => { const vs = vocesEs(); return vs.find(v => v.voiceURI === vozId) || vs.find(v => /es-(ES|MX|US|419)/i.test(v.lang) && v.localService) || vs[0]; };
  async function pantallaEncendida(on) {
    try {
      if (on && !cerrojo && 'wakeLock' in navigator) { cerrojo = await navigator.wakeLock.request('screen'); cerrojo.addEventListener('release', () => { cerrojo = null; }); }
      if (!on && cerrojo) { await cerrojo.release(); cerrojo = null; }
    } catch (e) {}
  }
  document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'visible' && activo && !pausado) pantallaEncendida(true); });
  function seguir(u) {
    const r = u.getBoundingClientRect(), barra = 52, abajo = 150, paso = u.closest('.paso');
    let meta = barra + (innerHeight - barra - abajo) / 2 - r.height / 2;
    if (paso && innerWidth >= 1000) meta = innerHeight * .5 - r.height / 2;
    else if (paso) {   // en el móvil la figura queda fija arriba: la tarjeta, justo debajo de ella (y antes de la línea que cambia el paso)
      const fija = paso.closest('.escena').querySelector('.fija');
      meta = Math.min(parseFloat(getComputedStyle(fija).top) + fija.offsetHeight + 14, innerHeight * .7);
    }
    if (u.closest('.paso') || r.top < barra + 10 || r.bottom > innerHeight - abajo) scrollBy({top: r.top - meta, behavior: quieto ? 'auto' : 'smooth'});
  }
  function marcar() {
    $$('.voz-actual').forEach(e => e.classList.remove('voz-actual'));
    const u = unidades[ui]; if (!u) return;
    u.classList.add('voz-actual'); seguir(u); pintar();
  }
  function decir() {
    if (!activo || pausado) return;
    const g = ++gen, f = fr[fi];
    if (!f) { irA(ui + 1); return; }
    if (f.rango) resaltar(f.rango);
    const u = new SpeechSynthesisUtterance(f.dicho), v = vozElegida();
    if (v) u.voice = v;
    u.lang = v ? v.lang : 'es-ES'; u.rate = vel;
    u.onend = () => { if (g !== gen) return; fi++; decir(); };
    u.onerror = e => { if (g !== gen || e.error === 'interrupted' || e.error === 'canceled') return; fi++; decir(); };
    sintesis.speak(u);
  }
  function irA(i) {
    gen++; sintesis.cancel();
    if (i < 0) i = 0;
    if (i >= unidades.length) { detener(); return; }
    ui = i; fr = frases(unidades[ui]); fi = 0; marcar(); decir();
  }
  function primeraVisible() {
    const i = unidades.findIndex(u => u.getBoundingClientRect().bottom > 52 + 24);
    return i < 0 ? 0 : i;
  }
  function iniciar() {
    unidades = recoger();
    if (!unidades.length) return;
    activo = true; pausado = false; pantallaEncendida(true);
    botonVoz.setAttribute('aria-pressed', 'true'); repro.classList.add('on'); repro.inert = false;
    irA(primeraVisible());
    clearInterval(vivo);   // Chrome de escritorio calla a los ~15 s con algunas voces si no se le «despierta»
    if (!/Android|iPhone|iPad/i.test(navigator.userAgent)) vivo = setInterval(() => { if (sintesis.speaking && !sintesis.paused) { sintesis.pause(); sintesis.resume(); } }, 10000);
  }
  function pausar() {
    if (!activo) return;
    if (!pausado) { pausado = true; gen++; sintesis.cancel(); pantallaEncendida(false); } else { pausado = false; pantallaEncendida(true); decir(); }
    pintar();
  }
  function detener() {
    activo = false; pausado = false; gen++; sintesis.cancel(); pantallaEncendida(false); clearInterval(vivo); resaltar(null);
    $$('.voz-actual').forEach(e => e.classList.remove('voz-actual'));
    botonVoz.setAttribute('aria-pressed', 'false'); repro.classList.remove('on'); repro.inert = true; mas.hidden = true;
  }
  function pintar() {
    pp.innerHTML = activo && !pausado ? ICO.pausa : ICO.play;
    pp.setAttribute('aria-label', activo && !pausado ? 'Pausa' : 'Seguir');
    etq.innerHTML = `${botonVoz.innerHTML}Voz · párrafo ${ui + 1} de ${unidades.length}`;
    $('[data-r=vel]', repro).textContent = `${String(vel).replace('.', ',')}×`;
  }
  function listaVoces() {
    const vs = vocesEs(), act = (vozElegida() || {}).voiceURI;
    mas.innerHTML = '<button type="button" class="repro__op" data-r="aqui">Desde aquí <small>empezar por lo que se ve en pantalla</small></button><p class="repro__sub">Voz</p>' +
      (vs.length ? vs.map(v => `<button type="button" class="voz__voz" data-uri="${esc(v.voiceURI)}" aria-pressed="${v.voiceURI === act}">${esc(v.name)} <small>${esc(v.lang)}${v.localService ? '' : ' · en línea'}</small></button>`).join('')
        : '<p class="voz__nada">Este dispositivo no tiene voces en español. En Android: Ajustes › Idioma › Salida de texto a voz; en Windows: Configuración › Hora e idioma › Voz.</p>');
  }
  botonVoz.addEventListener('click', () => { activo ? pausar() : iniciar(); });
  repro.addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    const r = b.dataset.r;
    if (r === 'pp') pausar();
    else if (r === 'ant') { pausado = false; pantallaEncendida(true); irA(ui - 1); }
    else if (r === 'sig') { pausado = false; pantallaEncendida(true); irA(ui + 1); }
    else if (r === 'fin') detener();
    else if (r === 'etq') seguir(unidades[ui]);
    else if (r === 'vel') {
      vel = VEL[(VEL.indexOf(vel) + 1) % VEL.length]; try { localStorage.setItem('libro:vel', vel); } catch (x) {}
      pintar(); if (!pausado) { const i = fi; gen++; sintesis.cancel(); fi = i; decir(); }
    } else if (r === 'mas') { mas.hidden = !mas.hidden; b.setAttribute('aria-expanded', !mas.hidden); if (!mas.hidden) listaVoces(); }
    else if (r === 'aqui') { pausado = false; mas.hidden = true; unidades = recoger(); irA(primeraVisible()); }
    else if (b.dataset.uri) { vozId = b.dataset.uri; try { localStorage.setItem('libro:voz', vozId); } catch (x) {} listaVoces(); if (!pausado) irA(ui); }
  });
  sintesis.addEventListener('voiceschanged', () => { if (!mas.hidden) listaVoces(); });
  addEventListener('pagehide', () => sintesis.cancel());
}
