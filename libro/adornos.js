// Los adornos de la web (docs/2027-01-01-adornos-diseno.md): no dicen nada del texto, lo acompañan. Nada se mueve solo: todo avanza, y se deshace,
// con la lectura; con el movimiento reducido, quedan terminados y quietos. Aquí, lo común; lo de cada capítulo, en adornos/NN.js, que llama a
// ADORNO.monta({fondo, pausa, …}). Se carga después de libro.js, del que usa $, $$, quieto y raiz.
'use strict';
const ADORNO = (() => {
  const cl = x => Math.max(0, Math.min(1, x)), tramo = (k, a, b) => cl((k - a) / (b - a)), suave = x => x * x * (3 - 2 * x);
  const azar = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
  const color = v => getComputedStyle(raiz).getPropertyValue(v).trim();
  const dpr = () => Math.min(2, devicePixelRatio || 1);
  const hace = (tag, clase) => { const e = document.createElement(tag); if (clase) e.className = clase; return e; };
  function lienzo(cv, w, h, d = dpr()) { const W_ = Math.round(w * d), H_ = Math.round(h * d), c = cv.getContext('2d');
    if (cv.width !== W_ || cv.height !== H_) { cv.width = W_; cv.height = H_; } else { c.setTransform(1, 0, 0, 1, 0, 0); c.globalCompositeOperation = 'source-over'; c.globalAlpha = 1; c.clearRect(0, 0, W_, H_); }
    c.setTransform(d, 0, 0, d, 0, 0); return c; }
  /* Lo que se repite igual muchas veces se pinta una vez aparte y luego se copia: f pinta con el origen en el centro, en una caja de w × h. */
  function sello(w, h, f, d = Math.max(2, dpr())) { const cv = hace('canvas'), c = lienzo(cv, w, h, d); c.translate(w / 2, h / 2); f(c); return cv; }
  const todos = [];

  /* ── En el fondo: debajo del texto, más presente en los márgenes. `t.pinta(c, p)` pinta el trozo de página que empieza en p.y0;
     p.frente, hasta dónde se ha llegado; lo que queda a más de `t.cerca` del frente ya no cambia. Los trozos
     a medias se turnan, uno por cuadro, salvo con `t.junto`. `t.op`: opacidad en el teléfono y en la pantalla ancha ── */
  function fondo(t) {
    const ALTO = 420, caja = hace('div', 'tejido'), pool = [], cerca = t.cerca ?? 300;
    caja.setAttribute('aria-hidden', 'true');
    if (t.op) { caja.style.setProperty('--op', t.op[0]); caja.style.setProperty('--op-ancha', t.op[1]); }
    if (t.plena) caja.classList.add('plena');   // sin velo en la columna: ya la deja libre
    document.body.prepend(caja);
    let ancho = 0, fin = 0, zonas = [], turno = 0, otra = false;
    function medir() {
      ancho = raiz.clientWidth;
      const y = e => e.getBoundingClientRect().top + scrollY, hasta = $(t.hasta ?? '#referencias');
      fin = hasta ? y(hasta) : document.body.scrollHeight;
      zonas = $$('.portada, .escena, .pausa, .adorno').map(e => [y(e), y(e) + e.offsetHeight]);
      caja.style.height = fin + 'px';
      t.medir?.({ancho, fin, ALTO, dpr: dpr(), col: $('#texto').getBoundingClientRect(), inicio: zonas[0]?.[1] ?? 0});
      const n = Math.ceil(innerHeight / ALTO) + 2;
      while (pool.length < n) { const cv = hace('canvas'); caja.appendChild(cv); pool.push({cv}); }
      pool.forEach(c => { c.i = null; });
    }
    function pinta(c, frente) {
      const x = lienzo(c.cv, ancho, ALTO), y0 = c.i * ALTO;
      x.save(); t.pinta(x, {y0, ALTO, ancho, fin, frente}); x.restore();
      // se disuelve antes de cada figura y al final
      const d = dpr(); x.setTransform(d, 0, 0, d, 0, 0); x.globalCompositeOperation = 'destination-out'; x.globalAlpha = 1;
      for (const [a, b] of [...zonas, [fin, fin + 1e5]]) {
        const g0 = a - 150 - y0, g1 = b + 150 - y0;
        if (g1 < 0 || g0 > ALTO) continue;
        for (const [de, hasta] of [[g0, a - y0], [g1, b - y0]]) { const g = x.createLinearGradient(0, de, 0, hasta); g.addColorStop(0, 'rgb(0 0 0 / 0)'); g.addColorStop(1, '#000'); x.fillStyle = g; x.fillRect(0, Math.min(de, hasta), ancho, 150); }
        x.fillStyle = '#000'; x.fillRect(0, a - y0, ancho, b - a);
      }
    }
    function mover() {
      if (!ancho) return;
      const frente = quieto ? 1e9 : scrollY + innerHeight * .9, medias = [];
      for (let i = Math.max(0, Math.floor((scrollY - 200) / ALTO)); i * ALTO < Math.min(fin, scrollY + innerHeight + 200); i++) {
        const c = pool[i % pool.length], hecho = frente - cerca > (i + 1) * ALTO ? 1 : frente + 110 < i * ALTO ? -1 : 0;   // 1, terminado; -1, aún nada
        if (c.i === i && hecho && c.hecho === hecho) continue;
        if (c.i === i && !hecho && !c.hecho && !t.junto) { if (c.frente !== frente) medias.push(c); continue; }
        if (c.i !== i) { c.i = i; c.cv.style.top = i * ALTO + 'px'; }
        c.hecho = hecho; c.frente = frente; pinta(c, frente);
      }
      if (!medias.length) return;
      const c = medias[turno++ % medias.length]; c.frente = frente; pinta(c, frente);
      if (medias.length > 1 && !otra) { otra = true; requestAnimationFrame(() => { otra = false; mover(); }); }
    }
    return {medir, mover};
  }

  /* ── La pausa: una pantalla entera, sin texto. `t.pinta(c, w, h, k, dia)`: k, de 0 a 1 con la lectura; dia, 0 cuando la página ya es de noche
     (las pausas de día no la oscurecen) ── */
  function pausa(t, caja) {
    const d = Math.min(1.5, dpr());   // a pantalla entera, más puntos no se notan y van a saltos
    if (t.largo && !quieto) caja.style.height = t.largo + 'svh';
    if (t.suelta) caja.classList.add('suelta');   // una figura en medio, que no llega a los bordes
    const cv = hace('canvas'), fija = hace('div', 'vidriera'); fija.appendChild(cv); caja.appendChild(fija);
    let w, h, ult;
    return {
      medir() { w = raiz.clientWidth; h = innerHeight; caja.style.setProperty('--ancho', w + 'px'); t.medir?.(w, h, d); ult = -1; },
      mover() {
        const r = caja.getBoundingClientRect();
        if (r.bottom < -50 || r.top > h + 50) return;
        const k = quieto ? 1 : cl((.55 * h - r.top) / (caja.offsetHeight - 1.3 * h)), dia = 1 - cl(parseFloat(raiz.style.getPropertyValue('--noche')) || 0);
        const firma = k + 9 * dia; if (firma === ult) return; ult = firma;
        caja.dataset.k = k.toFixed(3);
        t.pinta(lienzo(cv, w, h, d), w, h, k, dia);
      },
    };
  }

  /* ── Entre secciones: un adorno que se dibuja mientras sube por la pantalla. `t.alto(w)`; `t.ancha`: de lado a lado de la página ── */
  function pequeno(t, caja) {
    const cv = hace('canvas'); caja.appendChild(cv);
    if (t.ancha) caja.classList.add('ancha');
    let w, h, ult;
    return {
      medir() { if (t.ancha) caja.style.setProperty('--ancho', raiz.clientWidth + 'px'); w = caja.clientWidth; h = t.alto(w); cv.style.height = h + 'px'; t.medir?.(w, h); ult = null; },
      mover() {
        const r = cv.getBoundingClientRect(); if (r.bottom < -50 || r.top > innerHeight + 50) return;
        const k = quieto ? 1 : cl((innerHeight * .97 - r.top) / (innerHeight * .5 + h * .4)); if (k === ult) return;
        ult = k; caja.dataset.k = k.toFixed(3); t.pinta(lienzo(cv, w, h), w, h, k);
      },
    };
  }

  const medir = () => { todos.forEach(a => a.medir()); mover(); }, mover = () => todos.forEach(a => a.mover());
  let espera = false, reloj = 0;
  addEventListener('scroll', () => { if (!espera) { espera = true; requestAnimationFrame(() => { espera = false; mover(); }); } }, {passive: true});
  let anchoPrevio = 0, altoPrevio = 0;   // en el teléfono la barra del navegador cambia el alto al bajar: por menos de 130 px no se mide de nuevo
  const cambia = () => { clearTimeout(reloj); reloj = setTimeout(() => { const a = document.body.scrollHeight; if (raiz.clientWidth !== anchoPrevio || Math.abs(a - altoPrevio) > 130) { anchoPrevio = raiz.clientWidth; altoPrevio = a; medir(); } }, 120); };
  function monta(t) {
    todos.push(...$$('.pausa').map(e => pausa(t.pausa, e)), ...$$('.adorno').map(e => pequeno(t[e.dataset.tipo], e)), ...(document.body.dataset.fondo ? [fondo(t.fondo)] : []));
    medir();
    new ResizeObserver(cambia).observe(document.body);
    new MutationObserver(medir).observe(raiz, {attributes: true, attributeFilter: ['data-tema']});
  }
  return {cl, tramo, suave, azar, color, dpr, hace, sello, medir, mover, todos, monta};
})();
