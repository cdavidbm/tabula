// Los adornos del capítulo 1: el margen de un manuscrito. El marco del texto (ŷadwal), en oro, azul y rojo, se traza mientras se baja, y en los
// márgenes se abren medallones como los que marcan las aleyas en los coranes iluminados, cada uno distinto.
'use strict';
{
  const {tramo, suave, azar, color} = ADORNO, PI = Math.PI, PASO = 540;
  /* Un medallón de radio 1, del centro afuera; `s` decide sus pétalos, su estrella y sus colores. */
  function medallon(c, s, k, t) {
    const n = 6 + Math.floor(azar(s) * 7), tipo = Math.floor(azar(s + 9) * 3), v = (a, b) => suave(tramo(k, a, b));
    const [a, b] = azar(s + 5) < .5 ? [t.lapis, t.rojo] : [t.turquesa, t.lapis];
    const lobulos = (r, m, f) => { c.beginPath(); for (let i = 0; i < m; i++) { const g = 2 * PI * i / m, q = r * Math.sin(PI / m) * 1.06; c.arc(r * Math.cos(g), r * Math.sin(g), q, g - PI / 2 - PI / m * .6, g + PI / 2 + PI / m * .6); } c.closePath(); f(); };
    const g = v(.35, .7);
    if (g) { c.globalAlpha = .9; c.fillStyle = a; lobulos(.82 * g, 2 * n, () => c.fill()); c.strokeStyle = t.oro; c.lineWidth = .035; lobulos(.86 * g, 2 * n, () => c.stroke()); }
    const d = v(.1, .5); c.globalAlpha = 1;
    if (d) { c.fillStyle = t.papel; c.beginPath(); c.arc(0, 0, .66 * d, 0, 7); c.fill(); c.strokeStyle = t.oro; c.lineWidth = .05; c.stroke(); }
    const e = v(0, .45);
    for (let i = 0; i < n; i++) {
      c.save(); c.rotate(2 * PI * i / n); c.scale(e, e); c.fillStyle = c.strokeStyle = t.oro; c.lineWidth = .03;
      if (tipo === 0) { c.beginPath(); c.ellipse(0, -.36, .5 / n * 1.5, .22, 0, 0, 7); c.fill(); c.fillStyle = b; c.beginPath(); c.arc(0, -.36, .045, 0, 7); c.fill(); }
      if (tipo === 1) { c.beginPath(); c.moveTo(0, -.58); for (const j of [Math.floor((n - 1) / 2), 0]) { const w = 2 * PI * j / n; c.lineTo(.58 * Math.sin(w), -.58 * Math.cos(w)); } c.stroke(); }
      if (tipo === 2) { c.beginPath(); c.moveTo(0, 0); c.quadraticCurveTo(-.9 / n, -.34, 0, -.58); c.quadraticCurveTo(.9 / n, -.34, 0, 0); c.stroke(); c.beginPath(); c.arc(0, -.34, .035, 0, 7); c.fill(); }
      c.restore();
    }
    if (e) { c.fillStyle = b; c.beginPath(); c.arc(0, 0, .11 * e, 0, 7); c.fill(); }
    const r = v(.65, 1); if (!r) return;   // los remates, arriba y abajo
    c.strokeStyle = c.fillStyle = t.oro; c.lineWidth = .025;
    for (const y of [1, -1]) { c.beginPath(); c.moveTo(0, y); c.lineTo(0, y * (1 + .75 * r)); c.stroke(); c.beginPath(); c.ellipse(0, y * (1 + .4 * r), .06 * r, .15 * r, 0, 0, 7); c.fill(); c.beginPath(); c.arc(0, y * (1 + .78 * r), .04 * r, 0, 7); c.fill(); }
  }
  ADORNO.monta({
  fondo: {
    op: [.75, .85], plena: true, cerca: 340,
    medir({ancho, col, inicio}) {
      const ancha = ancho >= 900;
      Object.assign(this, {ancha, inicio, x: ancha ? [col.left - 34, col.right + 34] : [9, ancho - 9], r: ancha ? Math.min(54, (col.left - 34) * .2) : 7});
      this.t = Object.fromEntries(['oro', 'lapis', 'rojo', 'turquesa', 'papel'].map(k => [k, color('--' + k)]));
    },
    pinta(c, {y0, ALTO, ancho, frente}) {
      const {ancha, x, r, t, inicio} = this, hasta = Math.min(ALTO, frente - y0);
      c.beginPath(); c.rect(0, 0, ancho, Math.max(0, hasta)); c.save(); c.clip();
      x.forEach((q, i) => { const s = i ? 1 : -1; for (const [d, g, tinta] of ancha ? [[0, .8, t.rojo], [5, 3, t.oro], [11, 1.4, t.lapis]] : [[0, 1.6, t.oro], [3.5, .8, t.lapis]]) { c.fillStyle = tinta; c.fillRect(q + s * d - g / 2, 0, g, ALTO); } });
      c.restore();
      for (let j = Math.floor((y0 - inicio - 200) / PASO); j * PASO + inicio < y0 + ALTO + 200; j++) {
        const y = inicio + (j + .55) * PASO, k = tramo(frente - y, 30, 300); if (j < 0 || !k) continue;
        const lado = j % 2; c.save();
        c.translate(ancha ? (lado ? (x[1] + 11 + ancho) / 2 : (x[0] - 11) / 2) : x[lado], y - y0); c.scale(r, r); medallon(c, j + 1, k, t); c.restore();
      }
    },
  },
  });
}
