// El adorno del capítulo 10: una sola red de triángulos, que no cambia, leída de tres maneras: hexágonos y triángulos, estrellas de seis puntas y cubos.
// Lo que cambia es qué triángulos se toman juntos.
'use strict';
{
  const {tramo, suave, azar, color} = ADORNO, Q = Math.sqrt(3);
  /* Del centro más cercano de una red de base (a, b) al punto p: [distancia, ángulo]. */
  const cerca = (p, [a, b]) => {
    const det = a[0] * b[1] - a[1] * b[0], m = Math.round((p[0] * b[1] - p[1] * b[0]) / det), n = Math.round((a[0] * p[1] - a[1] * p[0]) / det); let r = [9, 0];
    for (const i of [-1, 0, 1]) for (const j of [-1, 0, 1]) { const x = p[0] - (m + i) * a[0] - (n + j) * b[0], y = p[1] - (m + i) * a[1] - (n + j) * b[1], d = Math.hypot(x, y); if (d < r[0]) r = [d, Math.atan2(y, x)]; }
    return r;
  };
  const LECTURAS = [   // de un triángulo, su tinta y cuánta
    p => cerca(p, [[2, 0], [1, Q]])[0] < 1 ? ['--lapis', .9] : ['--oro', .85],
    p => { const d = cerca(p, [[3, 0], [1.5, 1.5 * Q]])[0]; return d < .8 ? ['--oro', .95] : d < 1.3 ? ['--rojo', .92] : ['--turquesa', .16]; },
    p => { const a = cerca(p, [[1.5, Q / 2], [0, Q]])[1] / Math.PI * 180; return [['--turquesa', .95], ['--lapis', .95], ['--oro', .8]][Math.floor(((a + 360 + 120) % 360) / 120)]; },
  ];
  ADORNO.monta({
  pausa: {
    largo: 420,
    medir(w, h) {
      const u = this.u = Math.max(33, Math.min(w, h) / 13), n = Math.ceil(w / u) + Math.ceil(h / u), D = Math.hypot(w, h) / 2; this.t = [];
      for (let j = -n; j <= n; j++) for (let i = -n; i <= n; i++) for (const s of [0, 1]) {
        const V = (s ? [[1, 0], [1, 1], [0, 1]] : [[0, 0], [1, 0], [0, 1]]).map(([a, b]) => [i + a + (j + b) / 2, (j + b) * Q / 2]), p = [0, 1].map(k => (V[0][k] + V[1][k] + V[2][k]) / 3);
        if (Math.abs(p[1] * u) > w / 2 + u || Math.abs(p[0] * u) > h / 2 + u) continue;   // la red va de pie, para que los cubos se apoyen
        this.t.push({V: V.map(v => [(v[1] - p[1]) * u, (v[0] - p[0]) * u]), x: p[1] * u, y: p[0] * u, r: .8 * Math.hypot(p[0], p[1]) * u / D + .2 * azar(i * 7 + j * 31 + s), tintas: LECTURAS.map(f => f(p))});
      }
    },
    pinta(c, w, h, k) {
      const tinta = {}; for (const v of ['--lapis', '--oro', '--rojo', '--turquesa']) tinta[v] = color(v);
      const ts = [[.1, .3], [.4, .58], [.68, .86]].map(([a, b]) => tramo(k, a, b)), linea = tramo(k, 0, .14);
      c.translate(w / 2, h / 2); c.lineWidth = 1; c.lineJoin = 'round'; c.strokeStyle = tinta['--oro'];
      for (const t of this.t) {
        let n = -1, s = 0; ts.forEach((v, i) => { const q = suave(tramo(v, t.r * .62, t.r * .62 + .38)); if (q > 0) { n = i; s = q; } });
        const tri = e => { c.beginPath(); for (const [x, y] of t.V) c.lineTo(t.x + x * e, t.y + y * e); c.closePath(); };
        const de = s < .5 ? t.tintas[n - 1] : t.tintas[n], e = Math.abs(1 - 2 * s);   // cada pieza se cierra con una lectura y se abre con la siguiente
        if (n >= 0 && de) { c.globalAlpha = de[1]; c.fillStyle = tinta[de[0]]; tri(.97 * e); c.fill(); }
        const q = suave(tramo(linea, t.r * .7, t.r * .7 + .3)); if (q) { c.globalAlpha = .6 * q; tri(1); c.stroke(); }
      }
    },
  },
  });
}
