// Los adornos del capítulo 7: un solo cordón, doblado en dos, que baja por el margen y se anuda. Un cabo es el espejo del otro; en cada nudo rebotan
// entre los lados un número distinto de veces, y en cada cruce el cordón pasa por turno por encima y por debajo, como en una estera.
'use strict';
{
  const {color, sello} = ADORNO, PI = Math.PI, P = 310, F = .86, N = 700, K = .965, GIRO = 1.6;   // P: lo que baja cada nudo; F: la parte que no es atadura
  const NUDOS = [[2, 3, 98], [4, 3, 76], [3, 5, 106], [2, 1, 62], [5, 3, 84], [2, 5, 110], [4, 5, 100], [3, 1, 74]];   // vaivenes de lado, de arriba abajo, y media altura
  const tri = v => Math.asin(K * v) / Math.asin(K), LADO = K / Math.asin(K);
  const nudo = j => NUDOS[((j % NUDOS.length) + NUDOS.length) % NUDOS.length];
  function punto(s, A) {   // el cabo de la derecha; el otro es su espejo
    const j = Math.floor(s), t = s - j, [a, b, B] = nudo(j), L = P - 2 * B;
    if (t < F) {
      const u = t / F * PI, d = Math.min(u, PI - u), w = Math.exp(-Math.pow(d / (.55 / b), 2)), y = B - B * tri(Math.cos(b * d)), z = y + (A * a * LADO / GIRO * d - y) * w;   // en las ataduras, los cabos se cruzan en aspa
      return [A * tri(Math.sin(a * u)), P * j + (u < PI / 2 ? z : 2 * B - z)];
    }
    const v = (t - F) / (1 - F); return [(a % 2 ? -1 : 1) * L * GIRO / (2 * PI) * Math.sin(2 * PI * v), P * j + 2 * B + L * v];
  }
  /* En cada cruce del nudo j, el trozo de cabo que va por encima: [cabo, s, el otro s]. */
  const visto = new Map();
  function encima(j, A) {
    const q = ((j % NUDOS.length) + NUDOS.length) % NUDOS.length; if (visto.has(q)) return visto.get(q);
    const p = Array.from({length: N + 1}, (_, i) => punto(q + i / N * .99999, A)), X = Float64Array.from(p, v => v[0]), Y = Float64Array.from(p, v => v[1]), x = [];
    const lejos = (a, b, c, d) => (a > b ? a : b) < (c < d ? c : d) || (c > d ? c : d) < (a < b ? a : b);
    for (let i = 0; i < N; i++) for (const g of [1, -1]) for (let k = g > 0 ? i + 3 : 0; k < N; k++) {
      if (lejos(Y[i], Y[i + 1], Y[k], Y[k + 1]) || lejos(X[i], X[i + 1], g * X[k], g * X[k + 1])) continue;
      const [a, b] = [p[i], p[i + 1]], c = [g * X[k], Y[k]], d = [g * X[k + 1], Y[k + 1]];
      const f = (u, v, w) => (v[0] - u[0]) * (w[1] - u[1]) - (v[1] - u[1]) * (w[0] - u[0]), u = f(a, b, c), v = f(a, b, d), w = f(c, d, a), z = f(c, d, b);
      if (u * v >= 0 || w * z >= 0) continue;
      const r = w / (w - z), e = {x: a[0] + (b[0] - a[0]) * r, uno: [1, (i + r) / N], dos: [g, (k + u / (u - v)) / N], sube: (b[0] - a[0]) * (b[1] - a[1]) > 0};
      x.push(e); if (g > 0) x.push({x: -e.x, uno: [-1, e.uno[1]], dos: [-1, e.dos[1]], sube: !e.sube});
    }
    const cols = []; for (const v of x.map(e => Math.abs(e.x)).concat(0).sort((a, b) => a - b)) if (!cols.length || v - cols.at(-1) > 3) cols.push(v);
    const r = [[1, 0, 0], ...x.map(e => { const par = cols.findIndex(v => Math.abs(Math.abs(e.x) - v) <= 3) % 2 === 0, [o, d] = par === e.sube ? [e.uno, e.dos] : [e.dos, e.uno]; return [o[0], o[1], d[1]]; })];
    visto.set(q, r); return r;
  }
  ADORNO.monta({
  fondo: {
    op: [.15, .9], cerca: 340,
    medir({ancho, col, inicio}) {
      const ancha = ancho >= 900, m = (col.left - 20) / 2;
      Object.assign(this, {inicio, g: 7, A: ancha ? Math.min(100, m * .7) : 100, x: ancha ? [[m, 0], [ancho - m, 3]] : [[ancho / 2, 0]], oro: color('--oro'), rojo: color('--rojo')}); visto.clear(); this.hechos = {};
    },
    pinta(c, {y0, ALTO, frente}) {
      const {A, g, x, oro, rojo, inicio} = this, cabo = (frente - inicio) / P;
      const cordon = (c, l, a, b, hueco) => {
        c.lineJoin = 'round';
        const n = Math.max(3, Math.ceil((b - a) * 420)); c.beginPath(); for (let i = 0; i <= n; i++) { const [p, q] = punto(a + (b - a) * i / n, A); c.lineTo(l * p, q); }
        if (hueco) { c.globalCompositeOperation = 'destination-out'; c.lineWidth = g + 5; c.stroke(); }
        c.globalCompositeOperation = 'source-over'; c.strokeStyle = oro; c.lineWidth = g; c.stroke();
        c.globalCompositeOperation = 'destination-out'; c.lineWidth = g - 2.4; c.stroke();
        c.globalCompositeOperation = 'source-over'; c.strokeStyle = rojo; c.globalAlpha = .55; c.lineWidth = 1.2; c.stroke(); c.globalAlpha = 1;
      };
      for (const [cx, mas] of x) {
        c.save(); c.translate(cx, inicio - y0 - P * mas);
        for (let j = Math.max(0, Math.floor((y0 - inicio - 20) / P)); j * P + inicio < y0 + ALTO + 20 && j < cabo; j++) {
          const k = j + mas, hasta = Math.min(1, cabo - j);
          // un nudo terminado se copia; el cruce con el anterior, que es de los dos, se pinta siempre
          const q = k % NUDOS.length, W = 2 * A + 30, H = P + 40, nudo = (c, k) => { for (const l of [1, -1]) cordon(c, l, k, k + hasta); for (const [l, s, otro] of encima(k, A).slice(1)) if (Math.max(s, otro) < hasta) cordon(c, l, k + s - .009, k + s + .009, true); };
          if (hasta < 1) nudo(c, k); else c.drawImage(this.hechos[q] ??= sello(W, H, c => { c.translate(0, -P * (q + .5)); nudo(c, q); }), -W / 2, P * (k + .5) - H / 2, W, H);
          cordon(c, 1, k - .009, k + Math.min(.009, hasta), true);
        }
        c.restore();
      }
    },
  },
  });
}
