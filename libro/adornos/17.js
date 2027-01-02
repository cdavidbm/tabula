// Los adornos del capítulo 17: como en los márgenes y los comienzos de un Corán iluminado, una vid que baja por la página y abre sus hojas a medida que se
// lee, y un medallón de oro sobre azul (investigacion/adornos/vegetal.mjs).
'use strict';
{
  const {cl, tramo, suave, azar, color, sello, dpr} = ADORNO, PI = Math.PI, {vid, medallon} = ADORNOS;
  const tallo = (c, p, f) => { const n = p.length / 2, t = f * (n - 1), m = Math.floor(t), r = t - m; c.beginPath(); for (let j = 0; j <= m; j++) c.lineTo(p[2 * j], p[2 * j + 1]); if (r && m < n - 1) c.lineTo(p[2 * m] + (p[2 * m + 2] - p[2 * m]) * r, p[2 * m + 1] + (p[2 * m + 3] - p[2 * m + 1]) * r); c.stroke(); };
  const figura = (c, [x, y], ls, v) => { c.beginPath(); for (const l of ls) for (let j = 0; j < l.length; j += 2) { const a = x + (l[j] - x) * v, b = y + (l[j + 1] - y) * v; j ? c.lineTo(a, b) : c.moveTo(a, b); } };
  ADORNO.monta({
  fondo: {
    op: [.17, .85], cerca: 420,
    medir({ancho, col, inicio}) { const a = ancho >= 900, m = col.left - 14; Object.assign(this, {inicio, u: a ? Math.min(210, m * .72) : 250, x: a ? [[m / 2, 1, 0], [ancho - m / 2, -1, .5]] : [[ancho / 2, 1, 0]], t: ['--oro', '--turquesa', '--papel', '--rojo'].map(color), hechos: {}}); },
    pinta(c, {y0, ALTO, frente}) {
      const {inicio, u, x, t: [oro, verde, papel, rojo]} = this, {periodo: T, tallos, figuras} = vid, P = T * u, W = T + .8, H = 1.3;
      for (const [cx, lado, mas] of x) for (let m = Math.max(0, Math.floor((y0 - inicio - u) / P - 1)); ; m++) {
        const y = inicio + (m + mas + .5) * P; if (y - P > y0 + ALTO) break; if (y + P < y0) continue;
        const tramoDeVid = (c, f, m) => {   // f(X, d): cuánto ha pasado la lectura de ese punto
        c.lineCap = c.lineJoin = 'round';
        const s = tallos.map(([, p]) => cl(f(Math.min(p[0], p.at(-2)))));
        c.strokeStyle = oro; tallos.forEach(([g, p], i) => { if (s[i]) { c.lineWidth = g * .8; tallo(c, p, s[i]); } });
        figuras.forEach(([tono, i, a, o, ls], n) => {
          const v = suave(cl(Math.min(f(o[0], .45) / .6, i < 0 ? 1 : (s[i] - a * .9) / .1))); if (!v) return;
          figura(c, o, ls, v); if (tono < 0) { c.strokeStyle = papel; c.lineWidth = .01; c.stroke(); } else { c.fillStyle = azar(i * 7 + n + m * 13) < .09 ? rojo : azar(n + m * 5) < .5 ? verde : oro; c.fill(); }
        });
        };
        const f = (X, d = 0) => (frente - y - X * u) / 170 - d, q = m % 4;
        c.save(); c.translate(cx, y - y0); c.scale(u, u); c.transform(0, 1, lado, 0, 0, 0);   // la franja, de pie
        if (f(W / 2) < 1.1) tramoDeVid(c, f, q); else c.drawImage(this.hechos[q] ??= sello(W * u, H * u, c => { c.scale(u, u); tramoDeVid(c, () => 9, q); }), -W / 2, -H / 2, W, H);
        c.restore();
      }
    },
  },
  medallon: {
    alto: w => Math.min(430, w),
    pinta(c, w, h, k) {
      const {orden, gajo, rosa} = medallon, R = Math.min(w, h) / 2 * .86, oro = '#d9b04f', claro = '#f3dfa6', e = suave(tramo(k, 0, .3)), frente = -.1 + 1.25 * tramo(k, .12, .95);
      c.translate(w / 2, h / 2); c.scale(R, R); c.lineCap = c.lineJoin = 'round';
      // el disco, su borde de ondas y las puntas
      c.fillStyle = '#16305f'; c.beginPath(); for (let i = 0; i <= 320; i++) { const a = i * PI / 160; const r = e * (1.03 + .035 * Math.abs(Math.cos(a * 16))); c.lineTo(r * Math.cos(a), r * Math.sin(a)); } c.fill();
      c.strokeStyle = color('--oro'); c.lineWidth = .012; c.stroke(); c.strokeStyle = oro; c.beginPath(); c.arc(0, 0, e, 0, 2 * PI); c.stroke();
      c.strokeStyle = color('--lapis'); c.fillStyle = color('--lapis'); for (let i = 0; i < 32; i++) { const a = i * PI / 16, l = suave(tramo(k, .7, .95)) * (i % 2 ? .035 : .075); if (!l) break; c.lineWidth = .006; c.beginPath(); c.moveTo(1.075 * Math.cos(a), 1.075 * Math.sin(a)); c.lineTo((1.075 + l) * Math.cos(a), (1.075 + l) * Math.sin(a)); c.stroke(); c.beginPath(); c.arc((1.08 + l) * Math.cos(a), (1.08 + l) * Math.sin(a), .009, 0, 2 * PI); c.fill(); }
      const TONOS = {0: oro, 1: '#e9c565', 2: '#c0392b', 3: claro, 4: '#c0392b'}, s = gajo.tallos.map(([, p]) => cl((frente - Math.min(Math.hypot(p[0], p[1]), Math.hypot(p.at(-2), p.at(-1)))) / .2));
      const uno = sello(2.2 * R, 1.2 * R, c => {   // un gajo, y se copia ocho veces
        c.scale(R, R); c.lineCap = c.lineJoin = 'round'; c.strokeStyle = oro;
        gajo.tallos.forEach(([q, p], i) => { if (s[i]) { c.lineWidth = q; tallo(c, p, s[i]); } });
        for (const [tono, , , o, ls] of gajo.figuras) { const v = suave(cl((frente - .06 - Math.hypot(...o)) / .14)); if (!v || tono < 0) continue; figura(c, o, ls, v); c.fillStyle = TONOS[tono] ?? oro; c.fill(); }
      }, 1.5 * dpr());
      for (let g = 0; g < orden; g++) { c.save(); c.rotate(g * 2 * PI / orden); c.drawImage(uno, -1.1, -.6, 2.2, 1.2); c.restore(); }
      const z = suave(tramo(k, .1, .35)); if (z) for (const [tono, , , , ls] of rosa) { figura(c, [0, 0], ls, z); if (tono < 0) { c.strokeStyle = '#16305f'; c.lineWidth = .006; c.stroke(); } else { c.fillStyle = TONOS[tono] ?? oro; c.fill(); } }
    },
  },
  });
}
