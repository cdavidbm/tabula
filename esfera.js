// La esfera de los Nombres (esfera.html): dibuja ESFERA (esfera_datos.js, de esfera.py) con three.js (three/three.min.js).
// 28 meridianos × 28 paralelos y dos polos: 786 nodos, cada uno con su letra; el nodo v está en el paralelo v/28 (de arriba
// abajo) y el meridiano v%28 (hacia la derecha, vista desde fuera); el 784 y el 785 son los polos. Se elige un Nombre (su
// camino, sus cruces y su contrario) o una letra (los Nombres que pasan por ella). Dos miradas: desde fuera y desde el centro.
// ?a=Nombre abre uno; ?v=centro, por dentro.
'use strict';
const $ = id => document.getElementById(id);
const M = 28, NP = M * M, N = ESFERA.nombres, LETRAS = [...ESFERA.letras], lienzo = $('esfera'), ficha = $('ficha');
const LETRA = {ا: 'alif', ب: 'bāʾ', ج: 'ŷīm', د: 'dāl', ه: 'hāʾ', و: 'wāw', ز: 'zāy', ح: 'ḥāʾ', ط: 'ṭāʾ', ي: 'yāʾ', ك: 'kāf', ل: 'lām', م: 'mīm', ن: 'nūn',
  س: 'sīn', ع: 'ʿayn', ف: 'fāʾ', ص: 'ṣād', ق: 'qāf', ر: 'rāʾ', ش: 'šīn', ت: 'tāʾ', ث: 'ṯāʾ', خ: 'jāʾ', ذ: 'ḏāl', ض: 'ḍād', ظ: 'ẓāʾ', غ: 'gayn'};
const QUIETO = matchMedia('(prefers-reduced-motion: reduce)').matches;
const estado = {nombre: null, nodo: null, centro: false, caminos: false};
const PASAN = LETRAS.map(() => []);                       // los Nombres que pasan por cada nodo
N.forEach((x, i) => x.c.forEach(v => PASAN[v].push(i)));
// el nodo que señala un número (1–784): de vuelta en vuelta, desde abajo y de derecha a izquierda
const cuenta = v => (M - 1 - Math.floor(v / M)) * M + M - v % M;
const numero = x => (x.valor - 1) % NP + 1;

const suyos = {exactas: ESFERA.cuentas.exactas, cruces: PASAN.filter(p => p.length > 1).length};
for (const s of document.querySelectorAll('[data-c]')) s.textContent = suyos[s.dataset.c];

// el tema, como en la tablilla
const botonTema = $('tema'), css = v => getComputedStyle(document.documentElement).getPropertyValue(v).trim();
function ponerTema(t) {
  document.documentElement.dataset.tema = t;
  botonTema.setAttribute('aria-pressed', t === 'oscuro');
  botonTema.textContent = t === 'oscuro' ? '☀' : '☾';
}
ponerTema(document.documentElement.dataset.tema === 'oscuro' ? 'oscuro' : 'claro');

// ---- la geometría
const TAPA = 13 * Math.PI / 180;                          // el primer paralelo, a 13° del polo: más cerca, sus 28 letras no se leen
const V3 = THREE.Vector3, ARRIBA = new V3(0, 1, 0);
const PUNTO = LETRAS.map((_, v) => {
  if (v >= NP) return new V3(0, v === NP ? 1 : -1, 0);
  const t = TAPA + Math.floor(v / M) * (Math.PI - 2 * TAPA) / (M - 1), l = v % M * 2 * Math.PI / M;
  return new V3(Math.sin(t) * Math.sin(l), Math.cos(t), Math.sin(t) * Math.cos(l));
});
function arco(a, b, n, r) {                               // de un nodo a otro por la superficie, sin el último punto
  const A = PUNTO[a], B = PUNTO[b], w = A.angleTo(B), s = Math.sin(w);
  return Array.from({length: n}, (_, k) => A.clone().multiplyScalar(Math.sin(w * (1 - k / n)) / s).addScaledVector(B, Math.sin(w * k / n) / s).multiplyScalar(r));
}
const senda = (c, n, r) => [...c.slice(1).flatMap((b, k) => arco(c[k], b, n, r)), PUNTO[c.at(-1)].clone().multiplyScalar(r)];

// ---- la escena
let pintor, camara, mando, escena, niebla, letras, mallas = [], donde = [], red, todos, eje, elegido, pide = true, vuelo = null;
const pedir = () => { pide = true; };

function letrero() {                                      // las 28 letras en una sola textura, 8 × 4
  const L = 128, c = document.createElement('canvas'), g = c.getContext('2d');
  c.width = 8 * L; c.height = 4 * L;
  g.font = `700 ${L * .62}px "Noto Naskh Arabic"`; g.fillStyle = '#fff'; g.textAlign = 'center'; g.direction = 'rtl';
  Object.keys(LETRA).forEach((l, i) => {
    const m = g.measureText(l), x = (i % 8 + .5) * L, y = (Math.floor(i / 8) + .5) * L;
    g.fillText(l, x + (m.actualBoundingBoxLeft - m.actualBoundingBoxRight) / 2, y + (m.actualBoundingBoxAscent - m.actualBoundingBoxDescent) / 2);
  });
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = 4;
  return t;
}
const lineas = (pts, mat) => {                            // pares de puntos
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(pts.flatMap(p => [p.x, p.y, p.z])), 3));
  return new THREE.LineSegments(g, mat);
};
const pares = s => s.slice(1).flatMap((p, k) => [s[k], p]);

function montar() {
  pintor = new THREE.WebGLRenderer({canvas: lienzo, antialias: true, alpha: true});
  pintor.setPixelRatio(Math.min(devicePixelRatio, 2));
  escena = new THREE.Scene();
  escena.fog = niebla = new THREE.Fog(0, 1, 4);
  camara = new THREE.PerspectiveCamera(38, 1, .005, 20);
  mando = new THREE.OrbitControls(camara, lienzo);
  Object.assign(mando, {enablePan: false, enableDamping: !QUIETO, dampingFactor: .08, autoRotate: !QUIETO, autoRotateSpeed: .35});
  mando.addEventListener('change', pedir);
  mando.addEventListener('start', () => { mando.autoRotate = false; vuelo = null; lienzo.classList.add('arrastra'); });
  mando.addEventListener('end', () => lienzo.classList.remove('arrastra'));

  const mat = new THREE.MeshBasicMaterial({map: letrero(), transparent: true, depthWrite: false, side: THREE.DoubleSide});
  letras = new THREE.Group();
  Object.keys(LETRA).forEach((l, i) => {                  // una malla por letra, con un ejemplar en cada uno de sus nodos
    const suyos = LETRAS.flatMap((x, v) => x === l ? [v] : []), g = new THREE.PlaneGeometry(1, 1), uv = g.attributes.uv;
    for (let k = 0; k < 4; k++) uv.setXY(k, (i % 8 + uv.getX(k)) / 8, 1 - (Math.floor(i / 8) + 1 - uv.getY(k)) / 4);
    const m = new THREE.InstancedMesh(g, mat, suyos.length);
    m.frustumCulled = false;
    suyos.forEach((v, k) => { donde[v] = [m, k]; });
    mallas.push(m); letras.add(m);
  });
  const tenue = o => new THREE.LineBasicMaterial({transparent: true, opacity: o, depthWrite: false});
  const grados = [];
  for (let m = 0; m < M; m++) grados.push(...pares(senda([NP, ...Array.from({length: M}, (_, p) => p * M + m), NP + 1], 3, .995)));
  for (let p = 0; p < M; p++) for (let m = 0; m < M; m++) {   // los paralelos, por su círculo y no por el arco más corto
    const a = PUNTO[p * M + m], r = Math.hypot(a.x, a.z), q = k => { const l = (m + k / 4) * 2 * Math.PI / M; return new V3(r * Math.sin(l), a.y, r * Math.cos(l)).multiplyScalar(.995); };
    for (let k = 0; k < 4; k++) grados.push(q(k), q(k + 1));
  }
  red = lineas(grados, tenue(.3));
  todos = lineas(N.flatMap(x => pares(senda(x.c, 4, 1.002))), tenue(.5));
  eje = lineas([PUNTO[NP], PUNTO[NP + 1]], tenue(.35));
  elegido = new THREE.Group();
  for (const m of mallas) m.renderOrder = 2;              // las letras, encima de los trazos
  escena.add(red, todos, eje, letras, elegido);
}

function colocar() {                                      // cada letra en su nodo, mirando hacia fuera o, desde el centro, hacia dentro
  const m4 = new THREE.Matrix4(), paso = (Math.PI - 2 * TAPA) / (M - 1);
  LETRAS.forEach((_, v) => {
    const n = PUNTO[v], polo = v >= NP;
    const y = polo ? new V3(0, 0, -n.y) : ARRIBA.clone().addScaledVector(n, -n.y).normalize(), z = estado.centro ? n.clone().negate() : n;
    const ancho = 2 * Math.PI / M * Math.hypot(n.x, n.z), t = polo ? .2 : Math.min(paso * 1.3, ancho * 1.25);
    const x = new V3().crossVectors(y, z);
    m4.makeBasis(x.multiplyScalar(t), y.clone().multiplyScalar(t), z).setPosition(n);
    donde[v][0].setMatrixAt(donde[v][1], m4);
  });
  for (const m of mallas) m.instanceMatrix.needsUpdate = true;
}

// ---- lo que se ve: los colores de las letras y los caminos de lo elegido
const COLORES = ['--oro', '--c0', '--c1', '--c2', '--c3', '--c4', '--c6', '--c5'];
function pintarEscena() {
  const tinta = new THREE.Color(css('--tinta')), fondo = new THREE.Color(css('--niebla')), {nombre, nodo} = estado;
  niebla.color.copy(fondo);
  for (const [l, v] of [[red, '--tinta-3'], [todos, '--oro'], [eje, '--oro']]) l.material.color.set(css(v));
  const ver = nombre !== null ? [nombre, N[nombre].contra].filter(i => i !== null) : nodo !== null ? PASAN[nodo] : [];
  const color = {}, apagada = tinta.clone().lerp(fondo, ver.length ? .68 : .2);
  for (const c of elegido.children) c.geometry.dispose();
  elegido.clear();
  ver.forEach((i, k) => {
    const c = new THREE.Color(css(COLORES[k % COLORES.length])), s = senda(N[i].c, 8, estado.centro ? 1.01 : .99);   // el trazo, por detrás de las letras
    for (const v of N[i].c) color[v] = tinta;
    elegido.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(s), s.length * 2, .011, 6), new THREE.MeshBasicMaterial({color: c, transparent: true, opacity: .75})));
  });
  if (nombre !== null && N[nombre].contra !== null)       // de un contrario al otro, por dentro
    elegido.add(lineas([PUNTO[N[nombre].c[0]], PUNTO[N[N[nombre].contra].c[0]]], new THREE.LineBasicMaterial({color: css('--oro'), transparent: true, opacity: .7})));
  LETRAS.forEach((_, v) => donde[v][0].setColorAt(donde[v][1], color[v] || (v >= NP && !ver.length ? new THREE.Color(css('--oro')) : apagada)));
  for (const m of mallas) m.instanceColor.needsUpdate = true;
  todos.visible = estado.caminos; todos.material.opacity = ver.length ? .16 : .5;
  pedir();
}

// ---- la cámara
const LEJOS = 3.35, CERCA = 1.5;
function mirar(dir, d = camara.position.length(), ya = false) {   // girar hasta que dir quede enfrente
  const n = dir.clone().normalize();
  if (Math.abs(n.y) > .97) n.add(new V3(0, 0, .25)).normalize();
  const a = estado.centro ? n.clone().multiplyScalar(-.01) : n.clone().multiplyScalar(d);
  mando.autoRotate = false;
  if (ya || QUIETO) { camara.position.copy(a); vuelo = null; mando.update(); pedir(); return; }
  vuelo = {de: camara.position.clone(), a, t0: performance.now()};
}
function volar(ahora) {
  const k = Math.min((ahora - vuelo.t0) / 900, 1), e = k < .5 ? 4 * k ** 3 : 1 - (2 - 2 * k) ** 3 / 2, {de, a} = vuelo;
  const r = de.length() + (a.length() - de.length()) * e, u = de.clone().normalize().lerp(a.clone().normalize(), e);
  if (u.length() < .05) u.add(new V3(.1, 0, .1));         // dos puntos opuestos: se rodea
  camara.position.copy(u.normalize().multiplyScalar(r));
  if (k === 1) vuelo = null;
  pedir();
}
function verDesde(centro, ya = false) {
  const dir = camara.position.length() > 1e-4 ? camara.position.clone().normalize().multiplyScalar(estado.centro ? -1 : 1) : new V3(.3, .35, 1);
  estado.centro = centro; vuelo = null;
  for (const b of document.querySelectorAll('[data-vista]')) b.setAttribute('aria-pressed', (b.dataset.vista === 'centro') === centro);
  Object.assign(mando, centro ? {minDistance: .01, maxDistance: .01, rotateSpeed: -.35, enableZoom: false} : {minDistance: CERCA, maxDistance: lejos() * 1.3, rotateSpeed: .8, enableZoom: true});
  camara.fov = centro ? 68 : 38; camara.updateProjectionMatrix();
  camara.position.copy(dir.normalize().multiplyScalar(centro ? -.01 : lejos()));
  eje.visible = !centro;
  colocar(); mando.update(); pintarEscena(); direccion();
}
const lejos = () => LEJOS / Math.min(1, camara.aspect * 1.02);   // en una pantalla estrecha, más atrás: que quepa entera
function acercar(s) {
  vuelo = null; mando.autoRotate = false;
  if (estado.centro) { camara.fov = s ? Math.min(Math.max(camara.fov * (s > 0 ? .8 : 1.25), 20), 95) : 68; camara.updateProjectionMatrix(); }
  else if (!s) camara.position.copy(new V3(.3, .35, 1).normalize().multiplyScalar(lejos()));
  else camara.position.setLength(Math.min(Math.max(camara.position.length() * (s > 0 ? .82 : 1.22), CERCA), lejos() * 1.3));
  mando.update(); pedir();
}
lienzo.addEventListener('wheel', e => { if (estado.centro) { e.preventDefault(); acercar(e.deltaY < 0 ? 1 : -1); } }, {passive: false});
document.querySelector('.zoom').addEventListener('click', e => { const b = e.target.closest('button'); if (b) acercar(+b.dataset.zoom); });

function ajustar() {
  const w = lienzo.clientWidth, h = lienzo.clientHeight;
  if (!w || !h) return;
  const antes = lejos();
  pintor.setSize(w, h, false);
  camara.aspect = w / h; camara.updateProjectionMatrix();
  if (!estado.centro) { mando.maxDistance = lejos() * 1.3; camara.position.multiplyScalar(lejos() / antes); }   // al cambiar la forma de la pantalla, que siga cabiendo
  pedir();
}
function cuadro(ahora) {
  requestAnimationFrame(cuadro);
  if (vuelo) volar(ahora);
  mando.update();
  if (!pide) return;
  pide = false;
  const d = camara.position.length();                     // lo de detrás se pierde en la niebla; desde el centro todo está igual de cerca
  Object.assign(niebla, estado.centro ? {near: 5, far: 9} : {near: d - .85, far: d + .75});
  pintor.render(escena, camara);
  document.documentElement.dataset.esfera = 'lista';
}

// ---- tocar una letra: dónde corta la esfera el rayo del dedo, y el nodo más cercano
let baja = null;
lienzo.addEventListener('pointerdown', e => { baja = e.isPrimary ? [e.clientX, e.clientY] : null; });
lienzo.addEventListener('pointermove', e => { if (baja && Math.hypot(e.clientX - baja[0], e.clientY - baja[1]) > 6) baja = null; });
lienzo.addEventListener('pointerup', e => {
  if (!baja) return;
  baja = null;
  const r = lienzo.getBoundingClientRect(), rayo = new THREE.Raycaster();
  rayo.setFromCamera(new THREE.Vector2((e.clientX - r.left) / r.width * 2 - 1, 1 - (e.clientY - r.top) / r.height * 2), camara);
  const {origin: o, direction: u} = rayo.ray, b = o.dot(u), q = b * b - o.lengthSq() + 1;
  if (q < 0) return elegir({});                           // fuera de la esfera: se suelta lo elegido
  const p = o.clone().addScaledVector(u, -b + (estado.centro ? 1 : -1) * Math.sqrt(q));
  let v = 0;
  PUNTO.forEach((a, k) => { if (a.dot(p) > PUNTO[v].dot(p)) v = k; });
  elegir({nodo: v});
});

// ---- el panel
const nom = (i, c) => `<button type="button" class="nom" data-i="${i}">${c ? `<span class="color" style="--c: var(${c})"></span>` : ''}${N[i].tr}</button>`;
const vueltas = n => n === 1 ? 'una vuelta' : `${n} vueltas`;
function direccion() {
  const q = new URLSearchParams();
  if (estado.nombre !== null) q.set('a', N[estado.nombre].tr);
  if (estado.centro) q.set('v', 'centro');
  history.replaceState(null, '', q.size ? '?' + q : location.pathname);
}
function elegir({nombre = null, nodo = null}, girar = false) {
  Object.assign(estado, {nombre, nodo});
  if (nombre !== null) {
    const x = N[nombre], n = numero(x), v0 = x.c[0], m = ESFERA.mansiones[M - 1 - v0 % M];
    const cruces = x.c.flatMap((v, k) => { const o = PASAN[v].filter(i => i !== nombre); return o.length ? [`<p>En su ${LETRA[LETRAS[v]]}: ${o.map(i => nom(i)).join(' · ')}</p>`] : []; });
    ficha.innerHTML = `<h2>${x.tr}</h2><p class="ar" lang="ar" dir="rtl">${x.ar}</p><p>${x.glosa}. <a href="tablilla.html?${x.f}">Abrir su ficha</a></p>` +
      `<h3>Su lugar</h3><p>Vale ${x.valor}${x.valor > NP ? `; contados los 784 nodos y vuelto a empezar, le toca el ${n}` : ''}. ` +
      (x.sube ? `Ese nodo está en su meridiano, y el Nombre parte ${vueltas(x.sube)} más arriba${cuenta(v0) < n ? ', volviendo a empezar por abajo' : ''}.` : 'Parte justo de ese nodo.') +
      `</p><p>Su meridiano es el ${M - v0 % M}, el de la mansión de la Luna que lleva ese número, ${m}.</p>` +
      (x.contra !== null ? `<h3>${/^al-Raḥ/.test(x.tr) ? 'Su pareja' : 'Su contrario'}</h3><p>${nom(x.contra, COLORES[1])}, a la misma altura en el otro hemisferio.</p>` : '') +
      (cruces.length ? `<h3>Con quién se cruza</h3>${cruces.join('')}` : '<h3>Con quién se cruza</h3><p>Con ninguno: sus letras son solo suyas.</p>');
    if (girar) mirar(x.c.reduce((s, v) => s.add(PUNTO[v]), new V3()), Math.min(camara.position.length(), 2.5));
  } else if (nodo !== null) {
    const l = LETRAS[nodo], n = nodo < NP ? cuenta(nodo) : null, aqui = n ? N.flatMap((x, i) => numero(x) === n ? [i] : []) : [];
    ficha.innerHTML = `<h2>${nodo >= NP ? `La alif del polo ${nodo === NP ? 'de arriba' : 'de abajo'}` : `Una ${LETRA[l]}`}</h2><p class="ar letra" lang="ar" dir="rtl">${l}</p>` +
      (n ? `<p>El nodo ${n}: vuelta ${Math.ceil(n / M)}, meridiano ${M - nodo % M}.</p>` : '<p>El eje de la esfera pasa por ella.</p>') +
      `<h3>${PASAN[nodo].length === 1 ? 'Es de un Nombre' : `La comparten ${PASAN[nodo].length} Nombres`}</h3>` + PASAN[nodo].map((i, k) => `<p>${nom(i, COLORES[k % COLORES.length])}, ${N[i].glosa}</p>`).join('') +
      (aqui.length ? `<h3>Lo señala el número de</h3><p>${aqui.map(i => nom(i)).join(' · ')}</p>` : '');
  } else ficha.innerHTML = '';
  pintarEscena(); direccion();
}
ficha.addEventListener('click', e => { const b = e.target.closest('button.nom'); if (b) elegir({nombre: +b.dataset.i}, true); });
document.addEventListener('keydown', e => { if (e.key === 'Escape') elegir({}); });
document.querySelector('.vistas').addEventListener('click', e => { const b = e.target.closest('[data-vista]'); if (b) verDesde(b.dataset.vista === 'centro'); });
$('caminos').addEventListener('click', e => { estado.caminos = !estado.caminos; e.target.setAttribute('aria-pressed', estado.caminos); pintarEscena(); });
botonTema.addEventListener('click', () => {
  const t = document.documentElement.dataset.tema === 'oscuro' ? 'claro' : 'oscuro';
  ponerTema(t);
  try { localStorage.setItem('tema', t); } catch (e) {}
  pintarEscena();
});

document.fonts.load('700 80px "Noto Naskh Arabic"', 'ابجد').catch(() => {}).then(() => {
  try { montar(); } catch (e) {
    console.warn(e);
    lienzo.replaceWith(Object.assign(document.createElement('p'), {className: 'sin-3d', textContent: 'Este navegador no puede dibujar en tres dimensiones. En otro más reciente la esfera se verá aquí.'}));
    return;
  }
  const q = new URLSearchParams(location.search), buscar = Buscar.preparar(N), pedido = buscar(q.get('a') || '')[0];
  Buscar.sugerir($('busca'), N, buscar, i => elegir({nombre: i}, true));
  ajustar();
  camara.position.set(.3, .35, 1);
  verDesde(q.get('v') === 'centro');
  new ResizeObserver(ajustar).observe(lienzo);
  if (pedido !== undefined) { elegir({nombre: pedido}); mirar(N[pedido].c.reduce((s, v) => s.add(PUNTO[v]), new V3()), 2.5, true); }
  else elegir({});
  requestAnimationFrame(cuadro);
});
