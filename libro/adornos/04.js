// Los adornos del capítulo 4: compás y regla. En el margen se ve cada paso a la altura en que va: abajo, los círculos; luego, los polígonos; arriba,
// las estrellas ya trazadas, con sus líneas de construcción (en rojo, como las retículas de puntos del Rollo de Topkapı). El patrón sale del método de
// los polígonos en contacto (Hankin, 1925) sobre dodecágonos y triángulos.
'use strict';
{
  const {cl, tramo, suave, color, sello} = ADORNO, PI = Math.PI, AP = 1 / (2 * Math.tan(PI / 12)), RC = 1 / (2 * Math.sin(PI / 12)), D = 2 * AP, F = D * Math.sqrt(3) / 2;
  const ANG = 68 * PI / 180, pt = (r, a) => [r * Math.cos(a), r * Math.sin(a)];
  const corte = ([x, y], a, [p, q], b) => { const u = Math.cos(a), v = Math.sin(a), m = Math.cos(b), n = Math.sin(b), t = ((p - x) * n - (q - y) * m) / (u * n - v * m); return [x + t * u, y + t * v]; };
  // desde la mitad de cada lado, dos líneas a ANG de él; cada una cruza a la de su vecino y llega a la del siguiente
  const rayos = (n, ap, g) => Array.from({length: n}, (_, i) => [1, -1].map(s => { const a = g + 2 * PI * i / n, d = a + s * (PI / 2 + PI / 2 - (PI / 2 - ANG)) , m = pt(ap, a), b = a + s * (n > 6 ? 4 : 2) * PI / n; return [m, corte(m, a + s * PI / 2 + s * ANG, [0, 0], b)]; })).flat();
  const DOCE = rayos(12, AP, 0), TRES = [PI / 2, -PI / 2].map(g => rayos(3, 1 / (2 * Math.sqrt(3)), g));
  const raya = (c, [a, b], f) => { c.moveTo(a[0], a[1]); c.lineTo(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f); };
  /* Un trazado suelto: el círculo, sus n partes, los polígonos {n/k} y la estrella. */
  function trazado(c, n, saltos, k, u, oro, rojo) {
    const v = (a, b) => suave(tramo(k, a, b)), P = i => pt(1, 2 * PI * i / n - PI / 2);
    c.lineWidth = .8 / u; c.strokeStyle = rojo; c.globalAlpha = .75;
    const a = 2 * PI * v(0, .2); if (a) { c.beginPath(); c.arc(0, 0, 1, -PI / 2, -PI / 2 + a); c.stroke(); }
    const e = v(.15, .35); if (e) { c.beginPath(); for (let i = 0; i < n; i++) { const [x, y] = P(i); c.moveTo(-x * .06, -y * .06); c.lineTo(x * 1.14 * e, y * 1.14 * e); } c.stroke(); }
    const o = v(.25, .45); if (o) { c.beginPath(); for (let i = 0; i < n; i++) { const [x, y] = P(i), r = Math.sin(PI / n); c.moveTo(x + r, y); c.arc(x, y, r, 0, 2 * PI * o); } c.globalAlpha = .4; c.stroke(); }
    c.strokeStyle = oro; c.globalAlpha = 1; c.lineWidth = 1.5 / u;
    saltos.forEach((s, j) => { const f = v(.42 + .2 * j, .7 + .2 * j); if (!f) return; c.beginPath(); for (let i = 0; i < n; i++) raya(c, [P(i), P(i + s)], f); c.stroke(); });
    c.fillStyle = oro; for (let i = 0; i < n; i++) if (e) { const [x, y] = P(i); c.beginPath(); c.arc(x, y, 2 / u, 0, 7); c.fill(); }
  }
  ADORNO.monta({
  fondo: {
    op: [.16, .62], cerca: 560,
    medir({ancho}) { this.u = ancho >= 900 ? 34 : 27; this.oro = color('--oro'); this.rojo = color('--rojo'); this.hecha = null; },
    pinta(c, {y0, ALTO, ancho, frente}) {
      const {u, oro, rojo} = this, n = Math.ceil(ancho / 2 / u / D) + 1, L = 2 * RC + 2;
      const celda = (c, s) => {
        const va = (a, b) => suave(tramo(s, a, b));
        c.strokeStyle = rojo; c.lineWidth = .7 / u;
        const a = va(-120, 20); c.globalAlpha = .55; c.beginPath(); c.arc(0, 0, RC, PI / 2 - PI * a, PI / 2 + PI * a); c.stroke();
        const r = va(-20, 110); if (r) { c.globalAlpha = .4; c.beginPath(); for (let g = 0; g < 6; g++) { const [p, q] = pt(AP * r, g * PI / 6); c.moveTo(-p, -q); c.lineTo(p, q); } c.stroke(); }
        const o = va(60, 200); if (o) { c.globalAlpha = .6; c.setLineDash([.12, .1]); c.beginPath(); for (let g = 0; g < 12; g++) raya(c, [pt(RC, (g - .5) * PI / 6), pt(RC, (g + .5) * PI / 6)], o); c.stroke(); c.setLineDash([]); }
        const f = va(170, 400); if (f) { c.globalAlpha = 1; c.strokeStyle = oro; c.lineWidth = 1.2 / u; c.beginPath(); DOCE.forEach(l => raya(c, l, f)); TRES.forEach((T, g) => T.forEach(([m, p]) => { const y = (g ? -1 : 1) * D / Math.sqrt(3); raya(c, [[m[0], m[1] + y], [p[0], p[1] + y]], f); })); c.stroke(); }
      };
      c.translate(ancho / 2, -y0); c.scale(u, u);
      for (let j = Math.floor((y0 / u - 3) / F); j * F < (y0 + ALTO) / u + 3; j++) for (let i = -n; i <= n; i++) {
        const x = (i + (j % 2 ? .5 : 0)) * D, y = j * F, s = frente - y * u; if (s < -120) continue;
        c.save(); c.translate(x, y);
        if (s < 400) celda(c, s); else c.drawImage(this.hecha ??= sello(L * u, L * u, c => { c.scale(u, u); celda(c, 400); }), -L / 2, -L / 2, L, L);
        c.restore();
      }
    },
  },
  trazados: {
    alto: w => w < 420 ? w * .36 : w * .33,
    pinta(c, w, h, k) {
      const u = w / 8.2, oro = color('--oro'), rojo = color('--rojo');
      [[6, [2]], [8, [2, 3]], [12, [4, 5]]].forEach(([n, s], i) => { c.save(); c.translate(w / 2 + (i - 1) * 2.75 * u, h / 2); c.scale(u, u); trazado(c, n, s, cl(k * 1.3 - .15 * i), u, oro, rojo); c.restore(); });
    },
  },
  });
}
