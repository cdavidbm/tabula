// El mapa de los Nombres (grafo.html): dibuja GRAFO (grafo_datos.js, de grafo.py) y deja elegir un Nombre (sus relaciones
// y a cuántos pasos quedan los demás) o buscar el camino más corto entre dos, con las relaciones que estén encendidas.
// Dos mapas: los 99 de la tablilla, el primero, y los 265 de la lista (?m=265), cada uno con su disposición, que viene calculada; aquí
// solo se acerca, se aleja y se arrastra. ?a=Nombre (y &b=Nombre) abre uno o un camino.
'use strict';
const NS = 'http://www.w3.org/2000/svg', $ = id => document.getElementById(id);
const svg = $('grafo'), gA = $('aristas'), gN = $('nodos'), ficha = $('ficha');
const N = GRAFO.nodos, A = GRAFO.aristas, n = N.length;
const ETIQUETA = Object.fromEntries(GRAFO.tipos.map(([k, et]) => [k, et]));
const activos = new Set(GRAFO.tipos.filter(t => t[2]).map(t => t[0]));
const estado = {sel: null, camino: null, solo99: true};
const dentro = i => !estado.solo99 || !!N[i].t;   // el Nombre está en el mapa que se ve
const X = i => estado.solo99 ? N[i].x99 : N[i].x, Y = i => estado.solo99 ? N[i].y99 : N[i].y;

// el tema, como en la tablilla
const botonTema = $('tema');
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

function el(tag, attrs, padre) {
  const e = document.createElementNS(NS, tag);
  for (const k in attrs) e.setAttribute(k, attrs[k]);
  padre.append(e);
  return e;
}
const lineas = A.map(() => el('line', {}, gA));
const grupos = N.map((x, i) => {
  const g = el('g', {class: 'n' + (x.t ? ' n99' : ''), 'data-i': i}, gN);
  el('title', {}, g).textContent = `${x.tr}, ${x.glosa}`;
  el('circle', {class: 'toque'}, g); el('circle', {class: 'punto'}, g);
  el('text', {x: 7, y: 4}, g).textContent = x.tr;
  return g;
});

function colocar() {   // los Nombres y las aristas del mapa que se ve, en su sitio
  grupos.forEach((g, i) => { g.classList.toggle('oculto', !dentro(i)); if (dentro(i)) g.setAttribute('transform', `translate(${X(i)} ${Y(i)})`); });
  A.forEach(([i, j], e) => { if (dentro(i) && dentro(j)) for (const [a, v] of [['x1', X(i)], ['y1', Y(i)], ['x2', X(j)], ['y2', Y(j)]]) lineas[e].setAttribute(a, v); });
}

// las aristas: el color, del primer tipo encendido que tienen; sin ninguno, o con un Nombre fuera del mapa, no se ven
const tipoDe = e => dentro(A[e][0]) && dentro(A[e][1]) ? A[e][2].find(([k]) => activos.has(k)) : undefined;
function pintarAristas() {
  lineas.forEach((l, e) => { const t = tipoDe(e); l.setAttribute('class', t ? 'ar-' + t[0] : 'apagada'); });
  for (const lab of $('tipos').querySelectorAll('label'))   // cuántas de cada tipo hay en este mapa
    lab.querySelector('small').textContent = A.filter(([i, j, ts]) => dentro(i) && dentro(j) && ts.some(([k]) => k === lab.firstChild.dataset.tipo)).length;
}
function vecinos() {
  const V = N.map(() => []);
  A.forEach(([i, j], e) => { if (tipoDe(e)) { V[i].push([j, e]); V[j].push([i, e]); } });
  return V;
}
function anchura(s) {   // distancias en pasos desde s, y de dónde se llega a cada uno
  const V = vecinos(), d = Array(n).fill(Infinity), prev = Array(n).fill(null), cola = [s];
  d[s] = 0;
  for (let h = 0; h < cola.length; h++)
    for (const [v, e] of V[cola[h]]) if (d[v] === Infinity) { d[v] = d[cola[h]] + 1; prev[v] = [cola[h], e]; cola.push(v); }
  return {d, prev};
}

// acercar, alejar y arrastrar: con el viewBox; --k (unidades por píxel) mantiene fijo en pantalla el tamaño de puntos y letras
const vb = {x: 0, y: 0, w: 1, h: 1};
const BASE = 1080;
function ajustar() {
  const r = svg.clientWidth / svg.clientHeight || 1;
  Object.assign(vb, r > 1 ? {w: BASE * r, h: BASE} : {w: BASE, h: BASE / r});
  vb.x = 500 - vb.w / 2; vb.y = 500 - vb.h / 2;
  aplicar();
}
function aplicar() {
  svg.setAttribute('viewBox', `${vb.x} ${vb.y} ${vb.w} ${vb.h}`);
  const k = vb.w / (svg.clientWidth || 1), z = BASE / Math.min(vb.w, vb.h);
  svg.style.setProperty('--k', k);
  svg.classList.toggle('cerca', z >= 1.8);
  svg.classList.toggle('muy-cerca', z >= 3.5);
  grupos.forEach((g, i) => {
    g.lastChild.setAttribute('x', 7 * k); g.lastChild.setAttribute('y', 4 * k);
    g.children[1].setAttribute('r', 11 * k);
    g.children[2].setAttribute('r', (N[i].t ? 4.5 : 3.4) * k);
  });
}
function acercar(f, cx = vb.x + vb.w / 2, cy = vb.y + vb.h / 2) {
  const w = Math.min(Math.max(vb.w / f, 80), BASE * 4);
  f = vb.w / w;
  vb.x = cx - (cx - vb.x) / f; vb.y = cy - (cy - vb.y) / f; vb.w = w; vb.h /= f;
  aplicar();
}
function encuadrar(is) {   // que se vean todos esos Nombres, con margen
  const xs = is.map(X), ys = is.map(Y), r = svg.clientWidth / svg.clientHeight || 1;
  const cx = (Math.min(...xs) + Math.max(...xs)) / 2, cy = (Math.min(...ys) + Math.max(...ys)) / 2;
  let w = Math.max(Math.max(...xs) - Math.min(...xs) + 160, 300), h = Math.max(Math.max(...ys) - Math.min(...ys) + 160, 300);
  if (w / h < r) w = h * r; else h = w / r;
  Object.assign(vb, {x: cx - w / 2, y: cy - h / 2, w, h});
  aplicar();
}
const vecindad = i => { const {d} = anchura(i); return N.map((_, j) => j).filter(j => d[j] <= 1); };
const enMapa = (cx, cy) => { const r = svg.getBoundingClientRect(), k = vb.w / r.width; return [vb.x + (cx - r.left) * k, vb.y + (cy - r.top) * k]; };
svg.addEventListener('wheel', e => { e.preventDefault(); acercar(e.deltaY < 0 ? 1.15 : 1 / 1.15, ...enMapa(e.clientX, e.clientY)); }, {passive: false});
document.querySelector('.zoom').addEventListener('click', e => {
  const f = +e.target.closest('button')?.dataset.zoom;
  if (f) acercar(f); else if (f === 0) ajustar();
});
const punteros = new Map();
let movido = 0;
svg.addEventListener('pointerdown', e => {
  svg.setPointerCapture(e.pointerId);
  punteros.set(e.pointerId, [e.clientX, e.clientY]);
  if (punteros.size === 1) movido = 0;
  svg.classList.add('arrastra');
});
svg.addEventListener('pointermove', e => {
  if (!punteros.has(e.pointerId)) return;
  const [px, py] = punteros.get(e.pointerId), k = vb.w / svg.clientWidth;
  if (punteros.size === 1) {
    vb.x -= (e.clientX - px) * k; vb.y -= (e.clientY - py) * k;
    movido += Math.abs(e.clientX - px) + Math.abs(e.clientY - py);
    punteros.set(e.pointerId, [e.clientX, e.clientY]);
    aplicar();
  } else {   // dos dedos: acercar o alejar alrededor del punto medio
    const [[ax, ay], [bx, by]] = [...punteros.values()], antes = Math.hypot(ax - bx, ay - by);
    punteros.set(e.pointerId, [e.clientX, e.clientY]);
    const [[cx, cy], [dx, dy]] = [...punteros.values()];
    movido += 99;
    acercar(Math.hypot(cx - dx, cy - dy) / (antes || 1), ...enMapa((cx + dx) / 2, (cy + dy) / 2));
  }
});
function soltar(e) {
  if (!punteros.delete(e.pointerId)) return;
  if (!punteros.size) svg.classList.remove('arrastra');
  if (e.type === 'pointerup' && movido < 6 && !punteros.size) {   // un toque, no un arrastre
    const g = document.elementFromPoint(e.clientX, e.clientY)?.closest('.n');
    g ? elegir(+g.dataset.i) : soltarTodo();
  }
}
svg.addEventListener('pointerup', soltar);
svg.addEventListener('pointercancel', soltar);
document.addEventListener('keydown', e => { if (e.key === 'Escape') soltarTodo(); });

// buscar un Nombre sin exigir la ortografía exacta (buscar.js), con su lista de sugerencias bajo cada casilla
const buscarTodos = Buscar.preparar(N), buscarN = v => buscarTodos(v).filter(dentro), buscar = v => buscarN(v)[0] ?? -1;
function sugerir(input, alElegir) {
  const ul = document.createElement('ul');
  ul.className = 'sugerencias'; ul.hidden = true;
  input.after(ul);
  const tomar = i => { input.value = N[i].tr; ul.hidden = true; alElegir(i); };
  input.addEventListener('input', () => {
    const r = buscarN(input.value).slice(0, 8);
    ul.innerHTML = r.map(i => `<li><button type="button" data-i="${i}">${N[i].tr} <small>${N[i].glosa}</small></button></li>`).join('');
    ul.hidden = !r.length;
  });
  ul.addEventListener('click', e => { const b = e.target.closest('button'); if (b) tomar(+b.dataset.i); });
  input.addEventListener('keydown', e => {
    if (e.key === 'Escape') ul.hidden = true;
    else if (e.key === 'ArrowDown' && !ul.hidden) { e.preventDefault(); ul.querySelector('button').focus(); }
    else if (e.key === 'Enter' && !ul.hidden) { e.preventDefault(); tomar(+ul.querySelector('button').dataset.i); }
  });
  ul.addEventListener('keydown', e => {
    const li = e.target.closest('li');
    if (e.key === 'ArrowDown') { e.preventDefault(); li.nextElementSibling?.querySelector('button').focus(); }
    else if (e.key === 'ArrowUp') { e.preventDefault(); (li.previousElementSibling?.querySelector('button') || input).focus(); }
    else if (e.key === 'Escape') { ul.hidden = true; input.focus(); }
  });
  input.closest('.panel').addEventListener('focusout', () => setTimeout(() => { if (!ul.contains(document.activeElement) && document.activeElement !== input) ul.hidden = true; }));
}
sugerir($('busca'), i => { elegir(i); encuadrar(vecindad(i)); });
sugerir($('desde'), () => $('hasta').focus());
sugerir($('hasta'), () => {});
$('camino').addEventListener('submit', e => {
  e.preventDefault();
  const a = buscar($('desde').value), b = buscar($('hasta').value);
  if (a < 0 || b < 0 || a === b) { ficha.innerHTML = `<p>Escribe dos Nombres distintos ${estado.solo99 ? 'de los 99 de la tablilla' : 'de la lista'}.</p>`; return; }
  estado.sel = null; estado.camino = [a, b];
  pintar();
  encuadrar([...document.querySelectorAll('.n.paso')].map(g => +g.dataset.i).concat(a, b));
});

// las relaciones, encendidas o apagadas
$('tipos').insertAdjacentHTML('beforeend', GRAFO.tipos.map(([k, et, enc]) =>
  `<label><input type="checkbox" data-tipo="${k}"${enc ? ' checked' : ''}><span class="muestra ar-${k}"></span>${et}<small></small></label>`).join(''));
$('tipos').addEventListener('change', e => {
  const k = e.target.dataset.tipo;
  e.target.checked ? activos.add(k) : activos.delete(k);
  pintarAristas(); pintar();
});

const nom = i => `<button type="button" class="nom" data-i="${i}">${N[i].tr}</button>`;
const pal = c => ['ninguno', 'uno', 'dos', 'tres', 'cuatro', 'cinco', 'seis', 'siete', 'ocho', 'nueve', 'diez'][c] ?? c;
function elegir(i) { estado.sel = i; estado.camino = null; pintar(); }
function soltarTodo() { estado.sel = estado.camino = null; pintar(); }

function pintar() {
  grupos.forEach(g => { g.removeAttribute('data-d'); g.classList.remove('ver', 'paso'); });
  lineas.forEach(l => l.classList.remove('toca', 'camino'));
  svg.classList.toggle('con-sel', estado.sel !== null);
  svg.classList.toggle('con-camino', !!estado.camino);
  const q = new URLSearchParams(estado.solo99 ? {} : {m: 265});
  if (estado.sel !== null) {
    const s = estado.sel, {d} = anchura(s), x = N[s];
    q.set('a', x.tr);
    grupos.forEach((g, i) => { g.dataset.d = d[i] === Infinity ? 'x' : Math.min(d[i], 3); if (d[i] <= 1) g.classList.add('ver'); });
    const porTipo = {};
    A.forEach(([i, j, ts], e) => {
      if (i !== s && j !== s) return;
      if (tipoDe(e)) lineas[e].classList.add('toca');
      for (const [k, nota] of ts) if (activos.has(k)) ((porTipo[k] ||= {})[nota] ||= []).push(i === s ? j : i);
    });
    const cuenta = c => d.filter((v, i) => dentro(i) && c(v)).length;
    ficha.innerHTML = `<h2>${x.tr}</h2><p class="ar" lang="ar" dir="rtl">${x.ar}</p>` +
      `<p>${x.glosa}. ${x.t ? `N.º ${x.t} de la tradición: está en la tablilla.` : `De la extensión de la lista (n.º ${x.num} de 265).`}</p>` +
      `<p><a href="tablilla.html?${x.f}">Abrir su ficha</a> · <button type="button" class="nom" data-desde="${s}">Buscar un camino desde aquí</button></p>` +
      (GRAFO.tipos.filter(([k]) => porTipo[k]).map(([k]) => `<h3><span class="muestra ar-${k}"></span>${ETIQUETA[k]}</h3>` +
        Object.entries(porTipo[k]).map(([nota, js]) => `<p>${js.map(nom).join(' · ')} <span class="nota">— ${nota}</span></p>`).join('')).join('') ||
       '<p class="nota">No tiene relaciones encendidas.</p>') +
      `<h3>Qué tan lejos quedan los demás</h3><p>A un paso, ${pal(cuenta(v => v === 1))}; a dos, ${pal(cuenta(v => v === 2))}; ` +
      `a tres o más, ${pal(cuenta(v => v >= 3 && v < Infinity))}; sin camino, ${pal(cuenta(v => v === Infinity))}.</p>`;
  } else if (estado.camino) {
    const [a, b] = estado.camino, {d, prev} = anchura(a);
    q.set('a', N[a].tr); q.set('b', N[b].tr);
    $('desde').value = N[a].tr; $('hasta').value = N[b].tr;
    if (d[b] === Infinity) {
      ficha.innerHTML = `<h2>De ${N[a].tr} a ${N[b].tr}</h2><p>No hay camino entre los dos con las relaciones encendidas. ` +
        'Prueba a encender «Misma familia de Meyer et al.».</p>';
    } else {
      const pasos = [];
      for (let v = b; v !== a; v = prev[v][0]) pasos.unshift([v, prev[v][1]]);
      [a, ...pasos.map(p => p[0])].forEach(i => grupos[i].classList.add('paso', 'ver'));
      pasos.forEach(([, e]) => lineas[e].classList.add('camino'));
      ficha.innerHTML = `<h2>De ${N[a].tr} a ${N[b].tr}</h2><p>${d[b] === 1 ? 'Un paso: tienen una relación directa.' : `${pal(d[b])[0].toUpperCase() + pal(d[b]).slice(1)} pasos.`}</p>` +
        `<ol><li>${nom(a)}</li>` + pasos.map(([v, e]) => { const [k, nota] = tipoDe(e);
          return `<li>${nom(v)} <span class="nota">— <span class="muestra ar-${k}"></span> ${nota}</span></li>`; }).join('') + '</ol>';
    }
  } else ficha.innerHTML = '';
  history.replaceState(null, '', q.size ? '?' + q : location.pathname);
}
ficha.addEventListener('click', e => {
  const b = e.target.closest('button.nom');
  if (!b) return;
  if (b.dataset.desde) { $('desde').value = N[+b.dataset.desde].tr; $('hasta').focus(); return; }
  elegir(+b.dataset.i); encuadrar(vecindad(+b.dataset.i));
});

// los dos mapas: al cambiar, lo elegido sigue si está en el nuevo
function verMapa(solo99) {
  estado.solo99 = solo99;
  for (const b of document.querySelectorAll('[data-vista]')) b.setAttribute('aria-pressed', (b.dataset.vista === '99') === solo99);
  svg.classList.toggle('v99', solo99);
  $('grafo-titulo').textContent = solo99 ? 'Los 99 Nombres de la tablilla y sus relaciones' : 'Los 265 Nombres de la lista y sus relaciones';
  colocar(); pintarAristas();
  if (estado.sel !== null && !dentro(estado.sel)) estado.sel = null;
  if (estado.camino && !estado.camino.every(dentro)) estado.camino = null;
  ajustar(); pintar();
  if (estado.sel !== null) encuadrar(vecindad(estado.sel));
  else if (estado.camino) encuadrar([...document.querySelectorAll('.n.paso')].map(g => +g.dataset.i));
}
document.querySelector('.vistas').addEventListener('click', e => { const b = e.target.closest('[data-vista]'); if (b) verMapa(b.dataset.vista === '99'); });

addEventListener('resize', aplicar);
{   // ?m=…, ?a=… y ?b=…: sin m, el de los 99, salvo que se pida un Nombre de fuera de la tablilla
  const Q = new URLSearchParams(location.search), pedidos = ['a', 'b'].map(p => buscarTodos(Q.get(p) || '')[0]).filter(i => i !== undefined);
  verMapa(Q.get('m') === '99' || (Q.get('m') !== '265' && pedidos.every(i => N[i].t)));
  const a = buscar(Q.get('a') || ''), b = buscar(Q.get('b') || '');
  if (a >= 0 && b >= 0 && a !== b) { estado.camino = [a, b]; pintar(); encuadrar([...document.querySelectorAll('.n.paso')].map(g => +g.dataset.i).concat(a, b)); }
  else if (a >= 0) { elegir(a); encuadrar(vecindad(a)); }
}
