// Los adornos de la web (docs/2027-01-01-adornos-diseno.md): no dicen nada del texto, lo acompañan. Nada se mueve solo: todo avanza, y se deshace,
// con la lectura; con el movimiento reducido, quedan terminados y quietos. La lacería es la de un púlpito de El Cairo de 1418 (investigacion/adornos/).
// Se carga después de libro.js, del que usa $, $$, quieto y raiz.
'use strict';
const ADORNO = (() => {
  const {W, H, piezas, huecos} = ADORNOS.lazo, AP = 2.1906;   // AP: del centro de la estrella de catorce a la mitad de sus lados
  const cl = x => Math.max(0, Math.min(1, x)), tramo = (k, a, b) => cl((k - a) / (b - a)), suave = x => x * x * (3 - 2 * x);
  const azar = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
  const color = v => getComputedStyle(raiz).getPropertyValue(v).trim();
  const dpr = () => Math.min(2, devicePixelRatio || 1);
  const hace = (tag, clase) => { const e = document.createElement(tag); if (clase) e.className = clase; return e; };
  function lienzo(cv, w, h, d = dpr()) { const W_ = Math.round(w * d), H_ = Math.round(h * d), c = cv.getContext('2d');
    if (cv.width !== W_ || cv.height !== H_) { cv.width = W_; cv.height = H_; } else { c.setTransform(1, 0, 0, 1, 0, 0); c.globalCompositeOperation = 'source-over'; c.globalAlpha = 1; c.clearRect(0, 0, W_, H_); }
    c.setTransform(d, 0, 0, d, 0, 0); return c; }

  /* Una cinta son dos bordes que avanzan a la vez: [izq, der] en cada punto. `f`, cuánto de ella está puesto; `rev`, desde el otro cabo. */
  function cinta(ruta, p, x, y, f, rev, cuerpo) {
    const n = p.length / 4, t = f * (n - 1), m = Math.min(n - 1, Math.floor(t)), r = t - m, idx = k => 4 * (rev ? n - 1 - k : k);
    for (const o of [0, 2]) {
      for (let k = 0; k <= m; k++) { const i = idx(k) + o; k ? ruta.lineTo(p[i] + x, p[i + 1] + y) : ruta.moveTo(p[i] + x, p[i + 1] + y); }
      if (r > 0 && m < n - 1) { const i = idx(m) + o, j = idx(m + 1) + o; ruta.lineTo(p[i] + (p[j] - p[i]) * r + x, p[i + 1] + (p[j + 1] - p[i + 1]) * r + y); }
    }
    if (!cuerpo) return;
    const fin = o => { if (r > 0 && m < n - 1) { const i = idx(m) + o, j = idx(m + 1) + o; return [p[i] + (p[j] - p[i]) * r, p[i + 1] + (p[j + 1] - p[i + 1]) * r]; } const i = idx(m) + o; return [p[i], p[i + 1]]; };
    for (let k = 0; k <= m; k++) { const i = idx(k); k ? cuerpo.lineTo(p[i] + x, p[i + 1] + y) : cuerpo.moveTo(p[i] + x, p[i + 1] + y); }
    const a = fin(0), b = fin(2); cuerpo.lineTo(a[0] + x, a[1] + y); cuerpo.lineTo(b[0] + x, b[1] + y);
    for (let k = m; k >= 0; k--) { const i = idx(k) + 2; cuerpo.lineTo(p[i] + x, p[i + 1] + y); }
    cuerpo.closePath();
  }
  const poli = (ruta, P, x, y) => { for (let i = 0; i < P.length; i += 2) i ? ruta.lineTo(P[i] + x, P[i + 1] + y) : ruta.moveTo(P[i] + x, P[i + 1] + y); ruta.closePath(); };
  const MEDIAS = piezas.map(p => { const i = 4 * Math.floor(p.length / 8); return [(p[i] + p[i + 2]) / 2, (p[i + 1] + p[i + 3]) / 2]; });
  /* La celda, pintada una vez y repetida como patrón (trazar mil cintas en cada cuadro va a saltos): `s`, puntos por lado; (x, y), su esquina. */
  function baldosa(s, x, y, pinta) {
    const cv = hace('canvas'), a = cv.width = Math.round(2 * W * s), b = cv.height = Math.round(2 * H * s), c = cv.getContext('2d');
    c.scale(a / (2 * W), b / (2 * H)); c.translate(W, H); c.lineJoin = 'round';
    const por9 = f => { for (const i of [-1, 0, 1]) for (const j of [-1, 0, 1]) f(2 * W * i, 2 * H * j); };   // con las vecinas, para que no quede costura
    pinta(c, por9);
    const t = c.createPattern(cv, 'repeat'); t.setTransform(new DOMMatrix().translate(x, y).scale(2 * W / a, 2 * H / b));
    return t;
  }
  const lineas = (c, por9, tinta, grosor) => { const r = new Path2D(); por9((x, y) => piezas.forEach(p => cinta(r, p, x, y, 1))); c.strokeStyle = tinta; c.lineWidth = grosor; c.stroke(r); };
  /* Las cintas y los huecos a menos de `radio` de la estrella de (W, 0), puesta en el origen. */
  function alrededor(radio) {
    const ps = [], hs = huecos.map(() => []), n = Math.ceil(radio / (2 * W)) + 1, m = Math.ceil(radio / (2 * H)) + 1;
    for (let i = -n; i <= n; i++) for (let j = -m; j <= m; j++) {
      const x = 2 * W * i - W, y = 2 * H * j;
      piezas.forEach((p, k) => { const r = Math.hypot(MEDIAS[k][0] + x, MEDIAS[k][1] + y); if (r < radio) ps.push({p, x, y, r, az: azar(k + 37 * i + 101 * j), rev: Math.hypot(p[0] + x, p[1] + y) > Math.hypot(p.at(-2) + x, p.at(-1) + y)}); });
      huecos.forEach((g, t) => g.forEach(P => { let a = 0, b = 0; for (let k = 0; k < P.length; k += 2) { a += P[k]; b += P[k + 1]; } const r = Math.hypot(a * 2 / P.length + x, b * 2 / P.length + y); if (r < radio) hs[t].push({P, x, y, r}); }));
    }
    return {ps, hs};
  }

  /* ── En el fondo: la lacería que se teje debajo del texto, más presente en los márgenes ── */
  function fondo() {
    const ALTO = 420, caja = hace('div', 'tejido'), pool = [];
    caja.setAttribute('aria-hidden', 'true');
    document.body.prepend(caja);
    let ancho = 0, u = 0, fin = 0, zonas = [], tinta = '', losa;
    function medir() {
      ancho = raiz.clientWidth; u = ancho >= 900 ? 31 : 27; tinta = color('--oro');
      losa = baldosa(u * dpr(), -W, -H, (c, por9) => lineas(c, por9, tinta, .9 / u));
      const y = e => e.getBoundingClientRect().top + scrollY;
      fin = $('#referencias') ? y($('#referencias')) : document.body.scrollHeight;
      zonas = $$('.portada, .escena, .pausa, .adorno').map(e => [y(e), y(e) + e.offsetHeight]);
      caja.style.height = fin + 'px';
      const n = Math.ceil(innerHeight / ALTO) + 2;
      while (pool.length < n) { const cv = hace('canvas'); caja.appendChild(cv); pool.push({cv}); }
      pool.forEach(c => { c.i = null; });
    }
    function pinta(c, frente) {   // el trozo i; frente: hasta dónde está tejido, en la página (unos hilos, un poco antes que otros)
      const x = lienzo(c.cv, ancho, ALTO), y0 = c.i * ALTO, cx = ancho / 2;
      x.strokeStyle = tinta; x.lineWidth = .9 / u; x.lineJoin = 'round';
      x.translate(cx, -y0); x.scale(u, u);
      const ruta = new Path2D(), n = Math.ceil(cx / u / (2 * W) + .5), listo = Math.floor((frente - 160) / u / (2 * H) - .5) * 2 * H + H;   // hasta aquí, celdas enteras
      if (listo * u > y0) { x.fillStyle = losa; x.fillRect(-cx / u, y0 / u, ancho / u, Math.min(ALTO / u, listo - y0 / u)); }
      for (let j = Math.floor((y0 / u - 2 * H) / (2 * H)); j <= Math.ceil((y0 + ALTO) / u / (2 * H)) + 1; j++) for (let i = -n; i <= n; i++) {
        const a = 2 * W * i, b = 2 * H * j;
        if (b + H <= listo + 1e-6 || (b - H - 1) * u > frente + 110) continue;
        piezas.forEach((p, k) => {
          const q = p[0] + a, onda = 46 * Math.sin(q * 1.9 + 1) + 34 * Math.sin(q * .83) + 26 * Math.sin(q * 4.3 + b) - 20;   // un borde desigual, como el de un tejido a medio hacer
          const f = (frente + onda - (p[1] + b) * u) / (Math.abs(p.at(-1) - p[1]) * u + 16);
          if (f > 0) cinta(ruta, p, a, b, cl(f), false);
        });
      }
      x.stroke(ruta);
      // se disuelve antes de cada figura y al final
      const d = dpr(); x.setTransform(d, 0, 0, d, 0, 0); x.globalCompositeOperation = 'destination-out';
      for (const [a, b] of [...zonas, [fin, fin + 1e5]]) {
        const g0 = a - 150 - y0, g1 = b + 150 - y0;
        if (g1 < 0 || g0 > ALTO) continue;
        for (const [de, hasta] of [[g0, a - y0], [g1, b - y0]]) { const g = x.createLinearGradient(0, de, 0, hasta); g.addColorStop(0, 'rgb(0 0 0 / 0)'); g.addColorStop(1, '#000'); x.fillStyle = g; x.fillRect(0, Math.min(de, hasta), ancho, 150); }
        x.fillStyle = '#000'; x.fillRect(0, a - y0, ancho, b - a);
      }
    }
    function mover() {
      if (!ancho) return;
      const frente = quieto ? 1e9 : scrollY + innerHeight * .9;
      for (let i = Math.max(0, Math.floor((scrollY - 200) / ALTO)); i * ALTO < Math.min(fin, scrollY + innerHeight + 200); i++) {
        const c = pool[i % pool.length], hecho = frente - 300 > (i + 1) * ALTO ? 1 : frente + 110 < i * ALTO ? -1 : 0;   // 1, tejido del todo; -1, aún nada
        if (c.i === i && hecho && c.hecho === hecho) continue;
        if (c.i !== i) { c.i = i; c.cv.style.top = i * ALTO + 'px'; }
        c.hecho = hecho; pinta(c, frente);
      }
    }
    return {medir, mover, tejido: () => pool.filter(c => c.i !== null).length};
  }

  /* ── La pausa: una pantalla entera, sin texto. Un círculo, catorce puntos, la estrella que nace de ellos, y de ella la celosía, que deja pasar la luz ── */
  const VIDRIO = ['255 236 190', '255 196 92', '236 138 52', '255 205 110', '92 150 232', '255 214 140', '70 128 214', '120 176 240', '255 186 84', '208 70 52'];
  const ORO = '#d2a94f';
  function pausa(caja) {
    const d = Math.min(1.5, dpr());   // a pantalla entera, más puntos no se notan y van a saltos
    const cv = hace('canvas'), fija = hace('div', 'vidriera'); fija.appendChild(cv); caja.appendChild(fija);
    let w, h, c, u0, u1, lim, red, losaL, losaV, ult = -1;
    function medir() {
      w = raiz.clientWidth; h = innerHeight; caja.style.setProperty('--ancho', w + 'px'); c = lienzo(cv, w, h, d);
      const m = Math.min(w, h); u0 = .37 * m / AP; u1 = Math.max(33, m * .078); lim = Math.hypot(w, h) / 2 / u1 + .6;
      red = alrededor(lim);
      for (const q of red.ps) q.n = q.r < AP ? .17 + .2 * (1 - q.r / AP) + .02 * q.az : .4 + .44 * (q.r - AP) / (lim - AP) + .012 * q.az;
      for (const q of red.ps) {
        q.m = q.n + (q.r < AP ? .07 : .035); q.al = q.rev !== (q.r < AP);
        q.r0 = 1e9; q.r1 = 0; for (let i = 0; i < q.p.length; i += 2) { const r = Math.hypot(q.p[i] + q.x, q.p[i + 1] + q.y); q.r0 = Math.min(q.r0, r); q.r1 = Math.max(q.r1, r); }
      }
      const s = Math.min(180, u0 * d);
      losaL = baldosa(s, -2 * W, -H, (c, por9) => lineas(c, por9, ORO, 1 / u1));
      losaV = baldosa(s, -2 * W, -H, (c, por9) => {
        huecos.forEach((g, t) => { c.beginPath(); g.forEach(P => por9((x, y) => poli(c, P, x, y))); c.fillStyle = `rgb(${VIDRIO[t]})`; c.fill(); });
        c.globalCompositeOperation = 'destination-out'; c.beginPath(); por9((x, y) => piezas.forEach(p => cinta(new Path2D(), p, x, y, 1, false, c))); c.fill();
      });
      ult = -1;
    }
    function mover() {
      const r = caja.getBoundingClientRect();
      if (r.bottom < -50 || r.top > h + 50) return;
      const k = quieto ? 1 : cl((.55 * h - r.top) / (caja.offsetHeight - 1.3 * h)), dia = 1 - cl(parseFloat(raiz.style.getPropertyValue('--noche')) || 0);
      const firma = k + 9 * dia; if (firma === ult) return; ult = firma;
      caja.dataset.k = k.toFixed(3);
      const z = suave(tramo(k, .3, .92)), u = u0 * Math.pow(u1 / u0, z), giro = -(1 - suave(tramo(k, .1, .92))) * Math.PI / 7;
      c.setTransform(d, 0, 0, d, 0, 0); c.clearRect(0, 0, w, h); c.translate(w / 2, h / 2); c.scale(u, u); c.rotate(giro);
      const R = Math.hypot(w, h) / 2 / u;
      // la luz, detrás, desde el centro
      const luz = tramo(k, .42, 1) * (1 - dia);
      if (luz > 0) {
        const L = Math.min(R, .3 + 1.25 * luz * lim), g = c.createRadialGradient(0, 0, 0, 0, 0, L * 1.0001);
        for (const [a, v] of [[0, .95 * cl(luz * 3)], [.45, .62 * cl(luz * 2)], [1, L < R ? 0 : .62 * cl(luz * 2) * (1 - (R / (.3 + 1.25 * luz * lim) - .45) / .55)]]) g.addColorStop(a, `rgb(0 0 0 / ${cl(v)})`);
        c.fillStyle = losaV; c.beginPath(); c.arc(0, 0, L, 0, 7); c.fill();
        c.globalCompositeOperation = 'destination-in'; c.fillStyle = g; c.fillRect(-R, -R, 2 * R, 2 * R); c.globalCompositeOperation = 'source-over';
      }
      // las cintas: las ya puestas, del patrón; las del borde que avanza, una a una
      let lleno = R; for (const q of red.ps) if (q.m > k && q.r0 < lleno) lleno = q.r0;
      c.strokeStyle = ORO; c.lineJoin = 'round'; c.lineWidth = 1 / u1;
      if (lleno > 0) { c.fillStyle = losaL; c.beginPath(); c.arc(0, 0, lleno, 0, 7); c.fill(); }
      if (lleno < R) { const borde = new Path2D(); for (const q of red.ps) if (q.n < k && q.r1 > lleno && q.r0 < R) cinta(borde, q.p, q.x, q.y, tramo(k, q.n, q.m), q.al); c.stroke(borde); }
      // el compás: el círculo, el radio que lo traza y los catorce puntos
      const guia = 1 - tramo(k, .36, .5), arco = suave(tramo(k, .0, .11));
      if (guia > 0 && arco > 0) {
        const a0 = -Math.PI / 2, a = a0 + 2 * Math.PI * arco;
        c.globalAlpha = guia; c.lineWidth = 1 / u; c.beginPath(); c.arc(0, 0, AP, a0, a); c.stroke();
        c.fillStyle = ORO; c.beginPath(); c.arc(0, 0, 2.2 / u, 0, 7); c.fill();
        c.globalAlpha = guia * (1 - tramo(k, .11, .15)); c.beginPath(); c.moveTo(0, 0); c.lineTo(AP * Math.cos(a), AP * Math.sin(a)); c.stroke();
        for (let i = 0; i < 14; i++) {
          const v = tramo(k, .09 + .005 * i, .11 + .005 * i), b = (i + .5) * Math.PI / 7; if (!v) continue;
          c.globalAlpha = guia * v; c.beginPath(); c.arc(AP * Math.cos(b), AP * Math.sin(b), 3 * v / u, 0, 7); c.fill();
          c.globalAlpha = guia * .35 * v; c.beginPath(); c.moveTo(0, 0); c.lineTo(AP * v * Math.cos(b), AP * v * Math.sin(b)); c.stroke();
        }
        c.globalAlpha = 1;
      }
    }
    return {medir, mover};
  }

  /* ── Entre secciones: un adorno pequeño, cada uno distinto, que se dibuja mientras sube por la pantalla ── */
  const PEQUENOS = {
    cenefa: {   // un roleo que brota del centro hacia los dos lados
      alto: w => w / 5.3,
      pinta(c, w, h, k) {
        const {periodo, tallos, figuras} = ADORNOS.cenefa, u = w / (3 * periodo), oro = color('--oro'), tono = {0: oro, 1: color('--lapis'), 2: color('--rojo'), 3: color('--hoja'), 4: color('--rojo')};
        const frente = -.25 + 1.5 * k;   // de 0, el centro, a 1, las puntas
        c.translate(w / 2, h / 2); c.scale(u, -u); c.lineCap = c.lineJoin = 'round';
        for (let m = -2; m <= 1; m++) for (const s of [1, -1]) {
          const X = v => m * periodo + (s > 0 ? v : periodo - v);
          if (X(periodo / 4) < -1.5 * periodo || X(periodo / 4) > 1.5 * periodo) continue;
          const f = tallos.map(([, p]) => cl((frente - Math.abs(X(p[0])) / (1.5 * periodo)) / .15));
          tallos.forEach(([g, p], i) => {
            const n = p.length / 2, t = f[i] * (n - 1); if (!t) return;
            c.beginPath(); c.moveTo(X(p[0]), p[1]);
            for (let j = 1; j <= t; j++) c.lineTo(X(p[2 * j]), p[2 * j + 1]);
            c.strokeStyle = oro; c.lineWidth = g * .8; c.stroke();
          });
          for (const [t, i, a, [x, y], ls] of figuras) {   // cada hoja se abre cuando el tallo llega a ella
            const v = suave(Math.min(cl((f[i] - a * .85) / .15), cl((frente - .06 - Math.abs(X(x)) / (1.5 * periodo)) / .12))); if (!v) continue;
            c.beginPath();
            for (const l of ls) for (let j = 0; j < l.length; j += 2) { const q = X(x + (l[j] - x) * v), r = y + (l[j + 1] - y) * v; j ? c.lineTo(q, r) : c.moveTo(q, r); }
            if (t < 0) { c.strokeStyle = color('--papel'); c.lineWidth = .008; c.stroke(); } else { c.fillStyle = tono[t]; c.fill(); }
          }
        }
      },
    },
    sol: {   // una šamsa: la estrella de catorce en lapislázuli y oro, con sus rayos
      alto: w => Math.min(w * .86, 330),
      pinta(c, w, h, k) {
        const {ps, hs} = this.red ??= alrededor(4.3), u = h / 2 / 4.35, oro = color('--oro'), azul = color('--lapis'), rojo = color('--rojo');
        c.translate(w / 2, h / 2); c.scale(u, u); c.lineJoin = 'round';
        const tinte = [oro, oro, azul, azul, azul, oro, rojo, azul, oro, rojo], R = 3.52;
        c.save(); c.beginPath(); c.arc(0, 0, R, 0, 7); c.clip();
        hs.forEach((g, t) => g.forEach(q => { const v = suave(tramo(k, .25 + .12 * q.r, .5 + .12 * q.r)); if (!v) return; c.beginPath(); poli(c, q.P, q.x, q.y); c.globalAlpha = v * (tinte[t] === oro ? .5 : .82); c.fillStyle = tinte[t]; c.fill(); }));
        c.globalAlpha = 1;
        const borde = new Path2D(), cuerpo = new Path2D();
        ps.forEach(q => { const f = tramo(k, .17 * q.r, .17 * q.r + .2); if (f > 0) cinta(borde, q.p, q.x, q.y, f, q.rev, cuerpo); });
        c.globalCompositeOperation = 'destination-out'; c.fill(cuerpo); c.globalCompositeOperation = 'source-over';
        c.strokeStyle = oro; c.lineWidth = .9 / u; c.stroke(borde); c.restore();
        const a = suave(tramo(k, .55, .85)); c.strokeStyle = c.fillStyle = oro;
        for (const [r, g] of [[R, .05], [R + .1, .014]]) { c.lineWidth = g; c.beginPath(); c.arc(0, 0, r, -Math.PI / 2 - Math.PI * a, -Math.PI / 2 + Math.PI * a); if (a) c.stroke(); }
        for (let i = 0; i < 56; i++) {
          const v = suave(tramo(k, .72 + .1 * azar(i), .9 + .1 * azar(i))), b = i * Math.PI / 28, l = [.66, .2, .38, .2][i % 4] * v, x = Math.cos(b), y = Math.sin(b), r = R + .16; if (!v) continue;
          c.lineWidth = .016; c.beginPath(); c.moveTo(x * r, y * r); c.lineTo(x * (r + l), y * (r + l)); c.stroke();
          if (i % 2 === 0) { c.beginPath(); c.arc(x * (r + l), y * (r + l), i % 4 ? .025 : .04, 0, 7); c.fill(); }
        }
      },
    },
    dentro: {   // una estrella que lleva dentro la celosía entera
      alto: w => Math.min(w * .72, 290),
      pinta(c, w, h, k) {
        this.red ??= alrededor(3.2); this.chica ??= alrededor(18);
        const R = 2.36, u = h / 2 / (R + .2), oro = color('--oro');
        c.translate(w / 2, h / 2); c.scale(u, u); c.lineJoin = 'round'; c.strokeStyle = oro;
        const marco = new Path2D(); this.red.hs.forEach(g => g.forEach(q => { if (q.r < 2.5) poli(marco, q.P, q.x, q.y); }));
        const e = .137, f2 = tramo(k, .4, 1) * 19, orbe = new Path2D(); orbe.arc(0, 0, R, 0, 7);
        c.save(); c.clip(orbe); c.save(); c.clip(marco); c.scale(e, e);
        const fina = new Path2D(); this.chica.ps.forEach(q => { const f = cl((f2 - q.r) / 1.5); if (f > 0) cinta(fina, q.p, q.x, q.y, f, q.rev); });
        c.lineWidth = .6 / (u * e); c.globalAlpha = .85; c.stroke(fina); c.restore();
        const borde = new Path2D(), cuerpo = new Path2D();
        this.red.ps.forEach(q => { const f = tramo(k, .05 + .15 * q.r, .25 + .15 * q.r); if (f > 0) cinta(borde, q.p, q.x, q.y, f, q.rev, cuerpo); });
        c.globalCompositeOperation = 'destination-out'; c.fill(cuerpo); c.globalCompositeOperation = 'source-over';
        c.lineWidth = 1.2 / u; c.stroke(borde); c.restore();
        const a = Math.PI * suave(tramo(k, .45, .8)); if (!a) return;
        for (const [r, g] of [[R, .045], [R + .09, .013]]) { c.lineWidth = g; c.beginPath(); c.arc(0, 0, r, -Math.PI / 2 - a, -Math.PI / 2 + a); c.stroke(); }
      },
    },
  };
  function pequeno(caja) {
    const t = PEQUENOS[caja.dataset.tipo], cv = hace('canvas'); caja.appendChild(cv);
    let w, h, ult;
    return {
      medir() { w = caja.clientWidth; h = t.alto(w); cv.style.height = h + 'px'; ult = null; },
      mover() {
        const r = cv.getBoundingClientRect(); if (r.bottom < -50 || r.top > innerHeight + 50) return;
        const k = quieto ? 1 : cl((innerHeight * .97 - r.top) / (innerHeight * .5 + h * .4)); if (k === ult) return;
        ult = k; caja.dataset.k = k.toFixed(3); t.pinta(lienzo(cv, w, h), w, h, k);
      },
    };
  }

  const todos = [...$$('.pausa').map(pausa), ...$$('.adorno').map(pequeno), ...(document.body.dataset.fondo ? [fondo()] : [])];
  const medir = () => { todos.forEach(a => a.medir()); mover(); }, mover = () => todos.forEach(a => a.mover());
  let espera = false, t = 0;
  addEventListener('scroll', () => { if (!espera) { espera = true; requestAnimationFrame(() => { espera = false; mover(); }); } }, {passive: true});
  let anchoPrevio = 0, altoPrevio = 0;   // en el teléfono la barra del navegador cambia el alto al bajar: por menos de 130 px no se mide de nuevo
  const cambia = () => { clearTimeout(t); t = setTimeout(() => { const a = document.body.scrollHeight; if (raiz.clientWidth !== anchoPrevio || Math.abs(a - altoPrevio) > 130) { anchoPrevio = raiz.clientWidth; altoPrevio = a; medir(); } }, 120); };
  new ResizeObserver(cambia).observe(document.body);
  new MutationObserver(medir).observe(raiz, {attributes: true, attributeFilter: ['data-tema']});
  medir();
  return {medir, mover, todos};
})();
