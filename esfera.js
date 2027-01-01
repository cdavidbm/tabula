// La esfera de los Nombres (esfera.html): dibuja ESFERA (esfera_datos.js, de esfera.py) con three.js (three/three.min.js).
// 28 meridianos × 28 paralelos y dos polos: 786 nodos, cada uno con su letra; el nodo v está en el paralelo v/28 (de arriba
// abajo) y el meridiano v%28 (hacia la derecha, vista desde fuera); el 784 y el 785 son los polos. Se elige un Nombre (su
// camino, sus cruces y su contrario) o una letra (los Nombres que pasan por ella). Tres miradas (estado.vista): desde fuera, desde
// el centro y abierta en dos hemisferios, cada uno visto desde su polo. ?a=Nombre abre uno; ?v=centro y ?v=hemisferios, las otras dos.
'use strict';
const $ = id => document.getElementById(id);
const M = 28, NP = M * M, N = ESFERA.nombres, LETRAS = [...ESFERA.letras], lienzo = $('esfera'), ficha = $('ficha');
const LETRA = {ا: 'alif', ب: 'bāʾ', ج: 'ŷīm', د: 'dāl', ه: 'hāʾ', و: 'wāw', ز: 'zāy', ح: 'ḥāʾ', ط: 'ṭāʾ', ي: 'yāʾ', ك: 'kāf', ل: 'lām', م: 'mīm', ن: 'nūn',
  س: 'sīn', ع: 'ʿayn', ف: 'fāʾ', ص: 'ṣād', ق: 'qāf', ر: 'rāʾ', ش: 'šīn', ت: 'tāʾ', ث: 'ṯāʾ', خ: 'jāʾ', ذ: 'ḏāl', ض: 'ḍād', ظ: 'ẓāʾ', غ: 'gayn'};
const QUIETO = matchMedia('(prefers-reduced-motion: reduce)').matches;
const estado = {nombre: null, nodo: null, vista: 'fuera', caminos: false};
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

// ---- los dos hemisferios: cada punto de la esfera, en el círculo de su polo, a la distancia que le da su paralelo. Los dos círculos se miran como
// en un espejo: cada meridiano queda a la misma altura en los dos. El primer paralelo, a BOCA del centro, para que sus letras quepan
const BOCA = .22, ENTRE = 1.04, MEDIA = Math.PI / 2, dePie = () => camara.aspect < 1.05;   // en una pantalla más alta que ancha, uno sobre otro
function plano(p, sur, z = 0) {
  const n = p.clone().normalize(), t = Math.acos(Math.min(Math.abs(n.y), 1)), a = Math.atan2(n.x, n.z) + Math.PI / M;
  const r = t < TAPA ? t / TAPA * BOCA : BOCA + (t - TAPA) / (MEDIA - TAPA) * (1 - BOCA);
  const x = sur ? ENTRE - r * Math.cos(a) : r * Math.cos(a) - ENTRE, y = r * Math.sin(a);
  return dePie() ? new V3(y, -x, z) : new V3(x, y, z);
}
const alSur = (p, q) => p.y + q.y < 0;                    // el hemisferio de un tramo corto; los que cruzan el ecuador se parten justo en él
const enMapa = v => plano(PUNTO[v], PUNTO[v].y < 0);
const abierta = () => estado.vista === 'hemisferios';

// ---- la escena
let pintor, camara, mando, escena, niebla, letras, mallas = [], donde = [], red, todos, eje, borde, elegido, pide = true, vuelo = null, apertura = 0;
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
// lo lejano se vuelve transparente, y no del color de la niebla, que sobre el fondo se ve como una mancha; resto: cuánto queda de lo más lejano
function desvanecer(mat, resto = 0, antes = '') {
  mat.onBeforeCompile = p => { p.fragmentShader = p.fragmentShader.replace('#include <fog_fragment>',
    `${antes}\n#ifdef USE_FOG\n gl_FragColor.a *= mix(1.0, ${resto.toFixed(2)}, smoothstep(fogNear, fogFar, vFogDepth));\n#endif`); };
  mat.customProgramCacheKey = () => resto + antes;
  return mat;
}
const lineas = (pts, mat) => {                            // pares de puntos
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(pts.flatMap(p => [p.x, p.y, p.z])), 3));
  return new THREE.LineSegments(g, mat);
};
const pares = s => s.slice(1).flatMap((p, k) => [s[k], p]);
const enPlano = pts => pts.flatMap((p, k) => { const sur = alSur(pts[k & ~1], pts[k | 1]); return plano(p, sur, -.01).toArray(); });
const circulo = (r, sur) => pares(Array.from({length: 121}, (_, k) => {   // a la distancia r del centro de un hemisferio
  const x = (sur ? ENTRE : -ENTRE) + r * Math.cos(k * Math.PI / 60), y = r * Math.sin(k * Math.PI / 60);
  return dePie() ? new V3(y, -x, -.01) : new V3(x, y, -.01);
}));

function montar() {
  pintor = new THREE.WebGLRenderer({canvas: lienzo, antialias: true, alpha: true});
  pintor.setPixelRatio(Math.min(devicePixelRatio, 2));
  escena = new THREE.Scene();
  escena.fog = niebla = new THREE.Fog(0, 1, 4);
  camara = new THREE.PerspectiveCamera(38, 1, .005, 20);
  mando = new THREE.OrbitControls(camara, lienzo);
  Object.assign(mando, {enablePan: false, enableDamping: !QUIETO, dampingFactor: .08, autoRotate: !QUIETO, autoRotateSpeed: .35});
  mando.addEventListener('change', pedir);
  mando.addEventListener('start', () => { mando.autoRotate = false; if (!vuelo?.abre) vuelo = null; lienzo.classList.add('arrastra'); });
  mando.addEventListener('end', () => lienzo.classList.remove('arrastra'));

  const mat = desvanecer(new THREE.MeshBasicMaterial({map: letrero(), transparent: true, depthWrite: false, side: THREE.DoubleSide}), .16);
  letras = new THREE.Group();
  Object.keys(LETRA).forEach((l, i) => {                  // una malla por letra, con un ejemplar en cada uno de sus nodos
    const suyos = LETRAS.flatMap((x, v) => x === l ? [v] : []), g = new THREE.PlaneGeometry(1, 1), uv = g.attributes.uv;
    for (let k = 0; k < 4; k++) uv.setXY(k, (i % 8 + uv.getX(k)) / 8, 1 - (Math.floor(i / 8) + 1 - uv.getY(k)) / 4);
    const m = new THREE.InstancedMesh(g, mat, suyos.length);
    m.frustumCulled = false;
    suyos.forEach((v, k) => { donde[v] = [m, k]; });
    mallas.push(m); letras.add(m);
  });
  const tenue = o => desvanecer(new THREE.LineBasicMaterial({transparent: true, opacity: o, depthWrite: false}), .1);
  const grados = [];
  for (let m = 0; m < M; m++) grados.push(...pares(senda([NP, ...Array.from({length: M}, (_, p) => p * M + m), NP + 1], 4, .995)));
  for (let p = 0; p < M; p++) for (let m = 0; m < M; m++) {   // los paralelos, por su círculo y no por el arco más corto
    const a = PUNTO[p * M + m], r = Math.hypot(a.x, a.z), q = k => { const l = (m + k / 4) * 2 * Math.PI / M; return new V3(r * Math.sin(l), a.y, r * Math.cos(l)).multiplyScalar(.995); };
    for (let k = 0; k < 4; k++) grados.push(q(k), q(k + 1));
  }
  red = lineas(grados, tenue(.3)); red.esfera = grados;
  const pasos = [...new Map(N.flatMap(x => x.c.slice(1).map((b, k) => [Math.min(x.c[k], b) * 1000 + Math.max(x.c[k], b), [x.c[k], b]]))).values()];
  todos = new THREE.Group();                              // todos los caminos, cada paso una vez: un trazo con cuerpo y, debajo, su resplandor
  todos.esfera = pasos.flatMap(c => pares(senda(c, 4, 1)));
  const g = new THREE.LineSegmentsGeometry();
  g.setPositions(new Float32Array(todos.esfera.flatMap(p => p.toArray())));
  // vFogDepth, norm: del sombreador de LineMaterial; norm va de 0, en medio del trazo, a 0,5, en el borde
  for (const [ancho, opacity, filo] of [[.042, .5, 'gl_FragColor.a *= pow(max(1.0 - 2.0 * norm, 0.0), 2.0);'], [.0085, 1, 'gl_FragColor.a *= 1.0 - smoothstep(0.5 - fwidth(norm), 0.5, norm);']]) {
    const l = new THREE.LineSegments2(g, desvanecer(new THREE.LineMaterial({worldUnits: true, transparent: true, opacity, depthWrite: false, fog: true}), 0, filo));
    if (opacity < 1) Object.assign(l.material, {blending: THREE.CustomBlending, blendEquation: THREE.MaxEquation, premultipliedAlpha: true});   // donde se juntan dos tramos, que no brille el doble
    Object.assign(l, {frustumCulled: false, renderOrder: 1, ancho}); todos.add(l);
  }
  eje = lineas([PUNTO[NP], PUNTO[NP + 1]], tenue(.35));
  borde = lineas([], tenue(.7));
  elegido = new THREE.Group();
  red.frustumCulled = false;
  for (const m of mallas) m.renderOrder = 2;              // las letras, encima de los trazos
  escena.add(red, todos, eje, borde, letras, elegido);
}

// cada letra en su nodo, mirando hacia fuera, hacia el centro o, en los hemisferios, hacia quien lee; con la punta siempre hacia el polo de arriba
function puesto(v, vista) {
  const n = PUNTO[v], polo = v >= NP, paso = (Math.PI - 2 * TAPA) / (M - 1), vuelta = 2 * Math.PI / M;
  let p = n, y = polo ? new V3(0, 0, -n.y) : ARRIBA.clone().addScaledVector(n, -n.y).normalize(), z = vista === 'centro' ? n.clone().negate() : n;
  let t = polo ? .2 : Math.min(paso * 1.3, vuelta * Math.hypot(n.x, n.z) * 1.25);
  if (vista === 'hemisferios') {
    p = enMapa(v); z = new V3(0, 0, 1);
    const c = enMapa(n.y < 0 ? NP + 1 : NP), r = p.distanceTo(c);
    y = polo ? ARRIBA.clone() : p.clone().sub(c).multiplyScalar((n.y < 0 ? 1 : -1) / r);
    t = polo ? .17 : Math.min(paso / (MEDIA - TAPA) * (1 - BOCA) * 1.35, vuelta * r * 1.3);
  }
  return {p, t, q: new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(new V3().crossVectors(y, z), y, z))};
}
let posturas = null;                                      // las dos entre las que se abre y se cierra la esfera: letras y cuadrícula
function prepararApertura() {
  const llano = o => new Float32Array(enPlano(o.esfera)), redondo = (o, r) => new Float32Array(o.esfera.flatMap(p => [p.x * r, p.y * r, p.z * r]));
  posturas = {letras: LETRAS.map((_, v) => [puesto(v, 'fuera'), puesto(v, 'hemisferios')]), red: [redondo(red, 1), llano(red)], todos: [redondo(todos, 1), llano(todos)]};
}
function abrir(k) {                                       // k: 0, la esfera; 1, los dos hemisferios
  const m4 = new THREE.Matrix4(), mezcla = ([a, b], sale) => { for (let i = 0; i < a.length; i++) sale[i] = a[i] + (b[i] - a[i]) * k; };
  apertura = k;
  posturas.letras.forEach(([a, b], v) => {
    const t = a.t + (b.t - a.t) * k;
    donde[v][0].setMatrixAt(donde[v][1], m4.compose(a.p.clone().lerp(b.p, k), a.q.clone().slerp(b.q, k), new V3(t, t, t)));
  });
  for (const m of mallas) m.instanceMatrix.needsUpdate = true;
  const r = red.geometry.attributes.position, c = todos.children[0].geometry.attributes.instanceStart.data;
  mezcla(posturas.red, r.array); r.needsUpdate = true;
  mezcla(posturas.todos, c.array); c.needsUpdate = true;
  todos.scale.setScalar(k ? 1 : .99);                     // el trazo, por detrás de las letras
  pedir();
}
function colocar() {                                      // desde fuera o desde el centro
  const m4 = new THREE.Matrix4();
  LETRAS.forEach((_, v) => { const {p, t, q} = puesto(v, estado.vista); donde[v][0].setMatrixAt(donde[v][1], m4.compose(p, q, new V3(t, t, t))); });
  for (const m of mallas) m.instanceMatrix.needsUpdate = true;
  todos.scale.setScalar(estado.vista === 'centro' ? 1.012 : .99);
}

function tramos(c) {                                      // el camino, de una pieza en la esfera; en los hemisferios, una por cada lado del ecuador
  if (!abierta()) return [senda(c, 8, estado.vista === 'centro' ? 1.01 : .99)];
  const s = senda(c, 8, 1), t = [];
  let lado = null;
  s.slice(1).forEach((q, k) => { const sur = alSur(s[k], q); if (sur !== lado) t.push([plano(s[k], lado = sur, -.012)]); t.at(-1).push(plano(q, sur, -.012)); });
  return t;
}

// ---- lo que se ve: los colores de las letras y los caminos de lo elegido
const COLORES = ['--oro', '--c0', '--c1', '--c2', '--c3', '--c4', '--c6', '--c5'];
function pintarEscena() {
  const tinta = new THREE.Color(css('--tinta')), fondo = new THREE.Color(css('--niebla')), {nombre, nodo} = estado;
  niebla.color.copy(fondo);
  for (const [l, v] of [[red, '--tinta-3'], [borde, '--tinta-3'], [eje, '--oro'], ...todos.children.map(l => [l, '--luz'])]) l.material.color.set(css(v));
  const ver = nombre !== null ? [nombre, N[nombre].contra].filter(i => i !== null) : nodo !== null ? PASAN[nodo] : [];
  const color = {}, apagada = tinta.clone().lerp(fondo, ver.length ? .68 : .2);
  for (const c of elegido.children) c.geometry.dispose();
  elegido.clear();
  ver.forEach((i, k) => {
    const c = new THREE.Color(css(COLORES[k % COLORES.length]));
    for (const v of N[i].c) color[v] = tinta;
    for (const s of tramos(N[i].c))
      elegido.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(s), s.length * 2, abierta() ? .0085 : .011, 6), desvanecer(new THREE.MeshBasicMaterial({color: c, transparent: true, opacity: .8}), .2)));
  });
  if (nombre !== null && N[nombre].contra !== null) {     // de un contrario al otro, por dentro; en los hemisferios, los dos círculos iguales en que parten
    const [a, b] = [nombre, N[nombre].contra].map(i => N[i].c[0]), r = abierta() && enMapa(a).distanceTo(enMapa(PUNTO[a].y < 0 ? NP + 1 : NP));
    elegido.add(lineas(r ? [...circulo(r), ...circulo(r, true)] : [PUNTO[a], PUNTO[b]], new THREE.LineBasicMaterial({color: css('--oro'), transparent: true, opacity: .8})));
  }
  LETRAS.forEach((_, v) => donde[v][0].setColorAt(donde[v][1], color[v] || (v >= NP && !ver.length ? new THREE.Color(css('--oro')) : apagada)));
  for (const m of mallas) m.instanceColor.needsUpdate = true;
  todos.visible = estado.caminos;
  for (const l of todos.children) l.material.linewidth = l.ancho * (abierta() ? .68 : 1);
  if (ver.length) todos.children[1].material.color.lerp(fondo, .72);   // los demás, apagados: con color y no con transparencia, que marcaría las uniones
  todos.children[0].visible = !ver.length;
  red.material.opacity = estado.caminos ? .1 : .3;        // con los caminos encendidos, la cuadrícula se retira
  pedir();
}

// ---- la cámara
const LEJOS = 3.35, CERCA = 1.5, FRENTE = new V3(.3, .35, 1).normalize();
function lejos() {                                        // desde dónde cabe entera, según la forma de la pantalla
  if (!abierta()) return LEJOS / Math.min(1, camara.aspect * 1.02);
  const [w, h] = dePie() ? [1.06, 2.2] : [2.12, 1.1];
  return Math.max(w / camara.aspect, h) / Math.tan(19 * Math.PI / 180);
}
const desde = () => camara.position.clone().sub(mando.target);
const poner = (d, t = mando.target) => { mando.target.copy(t); camara.position.copy(t).add(d); mando.update(); pedir(); };
function ir(a, t, ya, abre) {                             // a: desde dónde, contado desde t, el punto que se mira
  mando.autoRotate = false; vuelo = null;
  if (ya || QUIETO) { if (abre) abrir(abre[1]); poner(a, t); return; }
  vuelo = {de: desde(), a, t0: mando.target.clone(), t, abre, desde: performance.now()};
}
function volar(ahora) {
  const k = Math.min((ahora - vuelo.desde) / (vuelo.abre ? 1500 : 900), 1), e = k < .5 ? 4 * k ** 3 : 1 - (2 - 2 * k) ** 3 / 2, {de, a, t0, t, abre} = vuelo;
  const r = de.length() + (a.length() - de.length()) * e, u = de.clone().normalize().lerp(a.clone().normalize(), e);
  if (u.length() < .05) u.add(new V3(.1, 0, .1));         // dos puntos opuestos: se rodea
  mando.target.lerpVectors(t0, t, e);
  camara.position.copy(u.normalize().multiplyScalar(r)).add(mando.target);
  if (abre) abrir(abre[0] + (abre[1] - abre[0]) * e);
  if (k === 1) { vuelo = null; if (abre) asentar(); }
  pedir();
}
function asentar() {                                      // al acabar de abrirse o de cerrarse
  mando.enabled = true;
  borde.visible = abierta(); elegido.visible = true; eje.visible = estado.vista === 'fuera';
  pintarEscena();
}
function mirar(i, ya = false) {                           // que el Nombre quede enfrente
  const c = N[i].c, O = new V3();
  if (abierta()) {                                        // si él y su contrario están en los dos círculos, se ven los dos
    const suyo = PUNTO[c[0]].y < 0, solo = N[i].contra === null && c.every(v => PUNTO[v].y < 0 === suyo);
    const t = solo ? c.reduce((s, v) => s.add(enMapa(v)), O).divideScalar(c.length) : O;
    return ir(new V3(0, 0, lejos() * (solo ? .5 : 1)), t, ya);
  }
  const n = c.reduce((s, v) => s.add(PUNTO[v]), new V3()).normalize();
  if (Math.abs(n.y) > .97) n.add(new V3(0, 0, .25)).normalize();
  ir(n.multiplyScalar(estado.vista === 'centro' ? -.01 : Math.min(ya ? 9 : desde().length(), 2.5)), O, ya);
}
function verDesde(vista, ya = false) {
  const antes = estado.vista, O = new V3(), d = desde(), frente = antes === 'hemisferios' || d.length() < 1e-4 ? FRENTE.clone() : d.normalize().multiplyScalar(antes === 'centro' ? -1 : 1);
  estado.vista = vista;
  const plana = abierta(), dentro = vista === 'centro';
  for (const b of document.querySelectorAll('[data-vista]')) b.setAttribute('aria-pressed', b.dataset.vista === vista);
  Object.assign(mando, dentro ? {minDistance: .01, maxDistance: .01, rotateSpeed: -.35, enableZoom: false} : {minDistance: plana ? .5 : CERCA, maxDistance: lejos() * 1.3, rotateSpeed: .8, enableZoom: true});
  Object.assign(mando, {enableRotate: !plana, enablePan: plana, zoomToCursor: plana});
  mando.mouseButtons.LEFT = plana ? 2 : 0; mando.touches.ONE = plana ? 1 : 0; mando.touches.TWO = plana ? 2 : 3;   // en los hemisferios se arrastra; en la esfera se gira
  camara.fov = dentro ? 68 : 38; camara.updateProjectionMatrix();
  const a = plana ? new V3(0, 0, lejos()) : frente.multiplyScalar(dentro ? -.01 : lejos());
  if (plana || apertura) {                                // se abre o se cierra; desde el centro o hacia él, sin el paso intermedio
    prepararApertura();
    borde.geometry.dispose(); borde.geometry = lineas([...circulo(1), ...circulo(1, true)]).geometry;
    const corte = ya || antes === 'centro' || dentro || antes === vista;
    if (!corte && !QUIETO) { mando.enabled = false; elegido.visible = borde.visible = eje.visible = false; }
    ir(a, O, corte, [apertura, plana ? 1 : 0]);
    if (dentro) colocar();
  } else { ir(a, O, true); colocar(); }
  if (!vuelo) asentar(); else pintarEscena();
  direccion();
}
function acercar(s) {
  if (vuelo?.abre) return;
  vuelo = null; mando.autoRotate = false;
  if (estado.vista === 'centro') { camara.fov = s ? Math.min(Math.max(camara.fov * (s > 0 ? .8 : 1.25), 20), 95) : 68; camara.updateProjectionMatrix(); pedir(); }
  else if (!s) poner((abierta() ? new V3(0, 0, 1) : FRENTE.clone()).multiplyScalar(lejos()), new V3());
  else { const d = desde(); poner(d.setLength(Math.min(Math.max(d.length() * (s > 0 ? .82 : 1.22), mando.minDistance), lejos() * 1.3))); }
}
lienzo.addEventListener('wheel', e => { if (estado.vista === 'centro') { e.preventDefault(); acercar(e.deltaY < 0 ? 1 : -1); } }, {passive: false});
document.querySelector('.zoom').addEventListener('click', e => { const b = e.target.closest('button'); if (b) acercar(+b.dataset.zoom); });

function ajustar() {
  const w = lienzo.clientWidth, h = lienzo.clientHeight;
  if (!w || !h) return;
  const antes = lejos(), pie = dePie();
  pintor.setSize(w, h, false);
  camara.aspect = w / h; camara.updateProjectionMatrix();
  if (abierta() && pie !== dePie()) verDesde('hemisferios', true);   // los círculos pasan de estar lado a lado a uno sobre otro
  else if (estado.vista !== 'centro') { mando.maxDistance = lejos() * 1.3; if (!vuelo) poner(desde().multiplyScalar(lejos() / antes)); }   // que siga cabiendo
  pedir();
}
function cuadro(ahora) {
  requestAnimationFrame(cuadro);
  if (vuelo) volar(ahora);
  mando.update();
  if (!pide) return;
  pide = false;
  if (abierta() && !vuelo) { const t = mando.target.clone().clampLength(0, 2).sub(mando.target); mando.target.add(t); camara.position.add(t); }   // sin perder de vista los círculos
  const d = desde().length(), llana = Math.max(apertura, estado.vista === 'centro' ? 1 : 0);   // en la esfera, lo de detrás se pierde en la niebla
  Object.assign(niebla, {near: d - .85 + 6 * llana, far: d + .75 + 9 * llana});
  pintor.render(escena, camara);
  document.documentElement.dataset.esfera = 'lista';
}

// ---- tocar una letra: dónde corta el rayo del dedo la esfera (o el plano de los hemisferios), y el nodo más cercano
let baja = null;
lienzo.addEventListener('pointerdown', e => { baja = e.isPrimary ? [e.clientX, e.clientY] : null; });
lienzo.addEventListener('pointermove', e => { if (baja && Math.hypot(e.clientX - baja[0], e.clientY - baja[1]) > 6) baja = null; });
lienzo.addEventListener('pointerup', e => {
  if (!baja) return;
  baja = null;
  const r = lienzo.getBoundingClientRect(), rayo = new THREE.Raycaster();
  rayo.setFromCamera(new THREE.Vector2((e.clientX - r.left) / r.width * 2 - 1, 1 - (e.clientY - r.top) / r.height * 2), camara);
  const {origin: o, direction: u} = rayo.ray, cerca = (de, p) => LETRAS.reduce((m, _, v) => de(v).distanceToSquared(p) < de(m).distanceToSquared(p) ? v : m, 0);
  if (abierta()) {
    const p = o.clone().addScaledVector(u, -o.z / u.z), v = cerca(enMapa, p);
    return elegir(enMapa(v).distanceTo(p) < .1 ? {nodo: v} : {});
  }
  const b = o.dot(u), q = b * b - o.lengthSq() + 1;
  if (q < 0) return elegir({});                           // fuera de la esfera: se suelta lo elegido
  const p = o.clone().addScaledVector(u, -b + (estado.vista === 'centro' ? 1 : -1) * Math.sqrt(q));
  elegir({nodo: cerca(v => PUNTO[v], p)});
});

// ---- el panel
const nom = (i, c) => `<button type="button" class="nom" data-i="${i}">${c ? `<span class="color" style="--c: var(${c})"></span>` : ''}${N[i].tr}</button>`;
const vueltas = n => n === 1 ? 'una vuelta' : `${n} vueltas`;
function direccion() {
  const q = new URLSearchParams();
  if (estado.nombre !== null) q.set('a', N[estado.nombre].tr);
  if (estado.vista !== 'fuera') q.set('v', estado.vista);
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
    if (girar && !vuelo?.abre) mirar(nombre);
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
document.querySelector('.vistas').addEventListener('click', e => { const b = e.target.closest('[data-vista]'); if (b && b.dataset.vista !== estado.vista && !vuelo?.abre) verDesde(b.dataset.vista); });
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
  verDesde(['centro', 'hemisferios'].find(v => v === q.get('v')) || 'fuera', true);
  new ResizeObserver(ajustar).observe(lienzo);
  elegir({nombre: pedido ?? null});
  if (pedido !== undefined) mirar(pedido, true);
  requestAnimationFrame(cuadro);
});
