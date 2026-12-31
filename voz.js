// La voz sintética del dispositivo, como la del sitio de estudio del Corán: lo que comparten el lector de los capítulos
// (libro/libro.js) y el icono que lee una ficha (desde el 2026-12-30, a petición del usuario), en la tablilla (tabla.js) y en
// el libro web. La voz y la velocidad se eligen en el reproductor del libro y valen para los dos (libro:voz, libro:vel).
// Voz es null si el dispositivo no tiene síntesis.
'use strict';
const Voz = 'speechSynthesis' in window && typeof SpeechSynthesisUtterance !== 'undefined' ? (() => {
  const sintesis = speechSynthesis;
  const VEL = [1, 1.15, 1.3, 1.5, 0.85], ajustes = {vel: 1, voz: ''};
  try { ajustes.vel = +(localStorage.getItem('libro:vel') || 1); ajustes.voz = localStorage.getItem('libro:voz') || ''; } catch (e) {}
  if (!VEL.includes(ajustes.vel)) ajustes.vel = 1;
  function ajustar(k, v) { ajustes[k] = v; try { localStorage.setItem('libro:' + k, v); } catch (e) {} }

  /* ── Lo que se dice ── */
  const SALTA = 'button.nota, [lang="ar"], sup, a.ir';
  const limpiar = t => t.replace(/\bn\.º\s*/g, 'número ').replace(/\bn\.os\s*/g, 'números ').replace(/(\d+):(\d+)/g, '$1, $2').replace(/(\d+)·(\d+)/g, '$1 $2').replace(/§§?\s*/g, 'sección ')
    .normalize('NFD').replace(/[̀̂̄-̇̉-ͯ]/g, '').normalize('NFC')
    .replace(/\[[EDPOX]\]/g, '').replace(/[ʿʾʻʼ‘’`´]/g, '').replace(/[←↑→↓↖↗↘↙✦☉☽☾☿♀♂♃♄]/g, '').replace(/[\u0600-\u06FF]+/g, '')
    .replace(/\s+([,.;:!?)])/g, '$1').replace(/\s{2,}/g, ' ').trim();
  // Las frases de un elemento: lo que se dice y el trozo del documento que se resalta. calla: lo que no se dice (con /g)
  function frases(e, calla) {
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
    // corta tras . ! ? ; : salvo entre cifras (7:180, 1.5), dentro de lo que se calla y tras el punto de una abreviatura:
    // lo que sigue va en minúscula, en cifra o es º (n.º 33, n.os 17, cap. 3, p. 348); tras «cap.», nunca (cap. VI)
    const mudo = calla ? [...todo.matchAll(calla)].map(m => [m.index, m.index + m[0].length]) : [];
    const sig = j => { while (/\s/.test(todo[j] || '')) j++; return todo[j] || ''; };
    const corta = i => /[.!?;:]/.test(todo[i]) && !(/\d/.test(todo[i - 1] || '') && /\d/.test(todo[i + 1] || ''))
      && !(todo[i] === '.' && (/[\p{Ll}\dºª]/u.test(sig(i + 1)) || /\bcap$/.test(todo.slice(Math.max(0, i - 5), i)))) && !mudo.some(([a, b]) => i >= a && i < b);
    const out = [], cortes = [];
    for (let i = 0; i < todo.length; i++) if (corta(i)) { let b = i + 1; while (/[.!?;:]/.test(todo[b] || '')) b++; cortes.push(b); i = b - 1; }
    if (cortes[cortes.length - 1] !== todo.length) cortes.push(todo.length);
    let a0 = 0;
    for (const b of cortes) {
      let a = a0; a0 = b;
      while (a < b && /\s/.test(todo[a])) a++;
      if (a >= b) continue;
      const trozo = todo.slice(a, b), dicho = limpiar(calla ? trozo.replace(calla, '') : trozo);
      // los motores cortan los enunciados muy largos: se parten por las comas
      const trozos = dicho.length > 260 ? dicho.split(/(?<=,)\s+/) : [dicho];
      trozos.forEach((x, j) => { if (/\p{L}/u.test(x)) out.push({dicho: x, rango: j === 0 ? rango(a, b) : null}); });
    }
    return out;
  }

  /* ── Decirlo ── */
  const voces = () => sintesis.getVoices().filter(v => /^es([-_]|$)/i.test(v.lang))
    .sort((a, b) => (b.localService - a.localService) || a.name.localeCompare(b.name));
  const elegida = () => { const vs = voces(); return vs.find(v => v.voiceURI === ajustes.voz) || vs.find(v => /es-(ES|MX|US|419)/i.test(v.lang) && v.localService) || vs[0]; };
  sintesis.getVoices();   // Chrome las carga al pedirlas: así están cuando se toca el icono
  const resaltar = r => { if (window.CSS && CSS.highlights) { if (r) CSS.highlights.set('voz', new Highlight(r)); else CSS.highlights.delete('voz'); } };
  let gen = 0;
  function callar() { gen++; sintesis.cancel(); }
  function decir(f, luego) {   // dice una frase y, si nadie la ha callado, sigue con luego
    const g = ++gen, u = new SpeechSynthesisUtterance(f.dicho), v = elegida();
    if (f.rango) resaltar(f.rango);
    if (v) u.voice = v;
    u.lang = v ? v.lang : 'es-ES'; u.rate = ajustes.vel;
    u.onend = () => { if (g === gen) luego(); };
    u.onerror = e => { if (g === gen && e.error !== 'interrupted' && e.error !== 'canceled') luego(); };
    sintesis.speak(u);
  }
  // Solo lee uno a la vez: quien empieza toma la voz y el que leía la cede (cede: la función con que se calla)
  let quien = null, cerrojo = null, vivo;
  async function pantallaEncendida(on) {
    try {
      if (on && !cerrojo && 'wakeLock' in navigator) { cerrojo = await navigator.wakeLock.request('screen'); cerrojo.addEventListener('release', () => { cerrojo = null; }); }
      if (!on && cerrojo) { await cerrojo.release(); cerrojo = null; }
    } catch (e) {}
  }
  document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'visible' && quien) pantallaEncendida(true); });
  function tomar(cede) {
    if (quien && quien !== cede) quien();
    quien = cede; pantallaEncendida(true);
    clearInterval(vivo);   // Chrome de escritorio calla a los ~15 s con algunas voces si no se le «despierta»
    if (!/Android|iPhone|iPad/i.test(navigator.userAgent)) vivo = setInterval(() => { if (sintesis.speaking && !sintesis.paused) { sintesis.pause(); sintesis.resume(); } }, 10000);
  }
  function soltar(cede) { if (quien !== cede) return; quien = null; callar(); clearInterval(vivo); pantallaEncendida(false); }
  addEventListener('pagehide', () => sintesis.cancel());

  /* ── El icono de una ficha ── */
  const ICO = 'M4 9v6h4l5 4V5L8 9zm11.5 3a3.5 3.5 0 0 0-2-3.2v6.4a3.5 3.5 0 0 0 2-3.2zM13.5 4.2v2.1a6 6 0 0 1 0 11.4v2.1a8 8 0 0 0 0-15.6z';
  const PARAR = 'M6 6h12v12H6z';
  const REFERENCIA = /\s*\([^()]*\d[^()]*\)/g;   // en las fichas, un paréntesis con cifras es una referencia: (Fut. IV 237), (Corán 6:1)
  const MUDO = '.fuente, .elems, .ayuda, .nombres-letra, .ficha-sec .datos, [data-mudo] *';   // las fuentes, los datos y las listas
  // caja: la que se desplaza y lleva el botón; cuerpo: donde se pinta la ficha. Lee desde lo que se ve hasta el final y
  // despliega cada apartado al llegar a él; se calla si la ficha cambia
  function ficha(caja, cuerpo) {
    const b = document.createElement('button');
    b.type = 'button'; b.className = 'voz'; b.hidden = true;
    b.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path/></svg>';
    caja.querySelector('.cerrar').after(b);
    let e = null, fr = [], fi = 0;
    // en la hoja del libro, data-tr vacío es una nota o el índice, que no son fichas; un párrafo que acaba en «:» abre una lista
    const unidades = () => cuerpo.dataset.tr === '' ? [] : [...cuerpo.querySelectorAll('h2, h3, h4, p')]
      .filter(x => !x.matches(MUDO) && !/:\s*$/.test(x.textContent) && /\p{L}/u.test(limpiar(x.textContent)));
    const rotulo = () => {
      // solo cambia el trazo: si se sustituyera el dibujo, el clic que lo tocó parecería venir de fuera de la ficha
      b.querySelector('path').setAttribute('d', e ? PARAR : ICO); b.setAttribute('aria-pressed', !!e);
      b.title = e ? 'Parar la lectura' : 'Leer la ficha en voz alta'; b.setAttribute('aria-label', b.title);
    };
    function seguir(rango) {   // la frase que suena, a la vista
      const r = rango.getBoundingClientRect(), c = caja.getBoundingClientRect();
      if (r.top < c.top + 44 || r.bottom > c.bottom - 8)
        caja.scrollTo({top: caja.scrollTop + r.top - c.top - 56, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth'});
    }
    function ir(u) {
      if (!u) { parar(); return; }
      e = u; fr = frases(u, REFERENCIA); fi = 0;
      for (let d = u.closest('details'); d; d = d.parentElement.closest('details')) d.open = true;
      sigue();
    }
    function sigue() {
      const f = fr[fi++];
      if (!f) { const us = unidades(); ir(us[us.indexOf(e) + 1]); return; }
      if (f.rango) seguir(f.rango);
      decir(f, sigue);
    }
    function parar() { if (!e) return; e = null; soltar(parar); resaltar(null); rotulo(); }
    b.addEventListener('click', () => {
      if (e) { parar(); return; }
      const arriba = caja.getBoundingClientRect().top + 44, us = unidades();
      tomar(parar);
      ir(us.find(u => u.getClientRects().length && u.getBoundingClientRect().bottom > arriba) || us[0]);
      rotulo();
    });
    new MutationObserver(() => { parar(); b.hidden = !unidades().length; }).observe(cuerpo, {childList: true});
    rotulo();
    return {parar, get leyendo() { return !!e; }};
  }
  return {VEL, ajustes, ajustar, limpiar, frases, voces, elegida, resaltar, callar, decir, tomar, soltar, ficha};
})() : null;
