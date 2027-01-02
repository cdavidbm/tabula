// El adorno del capítulo 12: dos celosías iguales, una sobre otra. Una gira: con muy poco giro salen ruedas grandes que no están en ninguna de las dos;
// a los treinta grados, rosas de doce puntas; a los sesenta vuelven a ser una sola.
'use strict';
{
  const {tramo, suave, color} = ADORNO, PI = Math.PI;
  ADORNO.monta({
  pausa: {
    largo: 440,
    pinta(c, w, h, k) {
      const u = Math.max(27, Math.min(w, h) / 19), D = Math.hypot(w, h) / 2 + u, [azul, oro, rojo] = ['--lapis', '--oro', '--rojo'].map(color);
      // tres haces de rectas paralelas: hexágonos y triángulos, con un hexágono en el centro
      const celosia = (a, tinta, f) => {
        c.strokeStyle = tinta; c.lineWidth = Math.max(1.8, u / 15); c.beginPath();
        for (let g = 0; g < 3; g++) { const s = Math.sin(a + g * PI / 3), o = Math.cos(a + g * PI / 3); for (let n = .5; n * u < D; n++) for (const l of [n * u, -n * u]) { const m = Math.sqrt(D * D - l * l) * f; if (m <= 0) continue; c.moveTo(-s * l - o * m, o * l - s * m); c.lineTo(-s * l + o * m, o * l + s * m); } }
        c.stroke();
      };
      const sube = Math.pow(tramo(k, .16, .56), 1.9), baja = 1 - Math.pow(1 - tramo(k, .68, .97), 1.9), giro = PI / 6 * (sube + baja), doce = suave(tramo(sube, .93, 1)) * (1 - suave(tramo(baja, 0, .08)));
      c.translate(w / 2, h / 2); c.globalCompositeOperation = raiz.dataset.tema === 'oscuro' ? 'screen' : 'multiply';
      c.globalAlpha = .85; celosia(0, azul, suave(tramo(k, 0, .14)));
      if (k > .12) { c.globalAlpha = .85 * suave(tramo(k, .12, .17)); celosia(giro, oro, 1); }
      if (doce) { c.globalCompositeOperation = 'source-over'; c.fillStyle = rojo; c.globalAlpha = .9 * doce; c.beginPath(); for (let i = 0; i < 12; i++) { const r = .5 * u / Math.cos(PI / 12), a = (i + .5) * PI / 6; c.lineTo(r * Math.cos(a), r * Math.sin(a)); } c.fill(); }
    },
  },
  });
}
