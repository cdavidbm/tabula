// El adorno del capítulo 11: en los márgenes, estrellas de tres, cuatro, cinco… puntas: cada una tiene una más que la de antes, y todas salen de lo
// mismo, unir los puntos de un círculo contando siempre igual.
'use strict';
{
  const {tramo, suave, color} = ADORNO, PI = Math.PI;
  ADORNO.monta({
  fondo: {
    op: [.2, .85], cerca: 420,
    medir({ancho, col, inicio, fin}) {
      const a = ancho >= 900, m = col.left - 14;
      Object.assign(this, {inicio, paso: Math.max(a ? 215 : 330, (fin - inicio) / 44), R: a ? Math.min(118, m * .36) : 132, x: a ? [m / 2, ancho - m / 2] : [ancho / 2, ancho / 2], t: ['--oro', '--rojo', '--lapis'].map(color)});
    },
    pinta(c, {y0, ALTO, frente}) {
      const {inicio, paso, R, x, t: [oro, rojo, lapis]} = this;
      for (let i = Math.max(0, Math.floor((y0 - inicio - R - 9) / paso - .6)); ; i++) {
        const y = inicio + (i + .6) * paso - y0, n = i + 3, s = tramo(frente - y0 - y, -R, 330); if (y - R - 9 > ALTO) break; if (!s || y + R + 9 < 0) continue;
        const p = j => [R * Math.sin(2 * PI * j / n), -R * Math.cos(2 * PI * j / n)];
        /* De k en k: n cuerdas, seguidas una tras otra; si k y n tienen un divisor común, son varias vueltas. */
        const cuerdas = (k, f, tinta, grosor) => {
          const q = f * n; let hechas = 0; c.beginPath(); c.strokeStyle = tinta; c.lineWidth = grosor;
          for (let g = 0; g < k && hechas < q; g++) { let j = g, v = 0; if (Array.from({length: g}, (_, h) => h).some(h => { let z = h; do { if (z === g) return true; z = (z + k) % n; } while (z !== h); return false; })) break;
            c.moveTo(...p(j)); do { const a = p(j), b = p((j + k) % n), r = Math.min(1, q - hechas); c.lineTo(a[0] + (b[0] - a[0]) * r, a[1] + (b[1] - a[1]) * r); j = (j + k) % n; hechas++; v++; } while (j !== g && hechas < q); }
          c.stroke();
        };
        c.save(); c.translate(x[i % 2], y); c.lineJoin = 'round';
        c.globalAlpha = .7; c.strokeStyle = oro; c.lineWidth = .8; c.beginPath(); c.arc(0, 0, R, -PI / 2, -PI / 2 + 2 * PI * suave(tramo(s, 0, .35))); c.stroke();
        c.globalAlpha = .9; cuerdas(1, tramo(s, .2, .5), lapis, 1);
        if (n > 4) cuerdas(2, tramo(s, .35, .7), rojo, 1.3);
        if (n > 6) cuerdas(Math.floor((n - 1) / 2), tramo(s, .5, 1), oro, .9);
        c.fillStyle = rojo; for (let j = 0; j < n; j++) { const e = suave(tramo(s, .25 * j / n, .25 * j / n + .12)); if (e) { c.beginPath(); c.arc(...p(j), 2.6 * e, 0, 2 * PI); c.fill(); } }
        c.restore();
      }
    },
  },
  });
}
