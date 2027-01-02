// Los adornos del capítulo 5: las cometas giratorias de Isfahán (Cromwell y Beltrami, 2011). Cada cuadrado se parte en cuatro cometas iguales, en
// molinete: aquí, una por elemento. Cada molinete gira hasta su sitio cuando se llega a él.
'use strict';
{
  const {tramo, suave, color, sello} = ADORNO, a = 1 - Math.SQRT1_2, b = 1 - a, K = 2 * a * b / (a * a + b * b), COMETA = [[0, 0], [a, 0], [K * b, K * a], [0, b]].map(([x, y]) => [x - .5, y - .5]);
  ADORNO.monta({
  fondo: {
    op: [.15, .55], cerca: 460,
    medir({ancho}) { this.u = ancho >= 900 ? 74 : 60; this.t = ['--rojo', '--oro', '--lapis', '--turquesa'].map(color); this.lleno = raiz.dataset.tema === 'oscuro' ? .5 : .34; this.hechos = {}; },
    pinta(c, {y0, ALTO, ancho, frente}) {
      const {u, t} = this, n = Math.ceil(ancho / 2 / u) + 1;
      const molinete = (c, v, sentido) => {
        c.lineJoin = 'round'; c.lineWidth = 1.1 / u; c.scale(sentido, 1); c.rotate((1 - v) * Math.PI / 2); c.scale(.35 + .65 * v, .35 + .65 * v);
        t.forEach((tinta, g) => {
          c.save(); c.rotate(g * Math.PI / 2); c.beginPath(); COMETA.forEach(([x, y], q) => q ? c.lineTo(x, y) : c.moveTo(x, y)); c.closePath();
          c.globalAlpha = this.lleno * v; c.fillStyle = tinta; c.fill(); c.globalAlpha = .9 * v; c.strokeStyle = tinta; c.stroke(); c.restore();
        });
      };
      c.translate(ancho / 2, -y0); c.scale(u, u);
      for (let j = Math.floor(y0 / u) - 1; j * u < y0 + ALTO + u; j++) for (let i = -n; i <= n; i++) {
        const s = frente - (j + .5) * u - 46 * Math.sin(i * 1.7 + j * .6), v = suave(tramo(s, 20, 330)); if (!v) continue;
        const sentido = (i + j) % 2 ? 1 : -1;
        c.save(); c.translate(i, j + .5);
        if (v < 1) molinete(c, v, sentido); else c.drawImage(this.hechos[sentido] ??= sello(1.1 * u, 1.1 * u, c => { c.scale(u, u); molinete(c, 1, sentido); }), -.55, -.55, 1.1, 1.1);
        c.restore();
      }
    },
  },
  });
}
