// Los adornos del capítulo 16: figura y fondo. En la pausa, la pajarita nazarí de la Alhambra: un triángulo al que se le curvan los lados, tanto hacia
// dentro como hacia fuera; las de un color y las del otro son iguales y encajan sin dejar hueco, y a mitad de camino se cambian los papeles. Entre
// secciones, una franja de almenas en que las de arriba y las de abajo son la misma.
'use strict';
{
  const {tramo, suave, color} = ADORNO, PI = Math.PI, Q = Math.sqrt(3);
  ADORNO.monta({
  pausa: {
    largo: 420,
    pinta(c, w, h, k) {
      const L = Math.max(88, Math.min(w, h) / 5.4), t = ['--lapis', '--turquesa', '--rojo'].map(color), hoja = color('--hoja'), oro = color('--oro'), D = w / 2 + h / 2;
      const lejos = (x, y) => (x + w / 2 + y + h / 2) / (2 * D);   // la ola va de arriba a la izquierda abajo a la derecha
      const curva = (x, y) => { const l = lejos(x, y); return suave(tramo(k, .12 + .16 * l, .3 + .16 * l)) - 2 * suave(tramo(k, .5 + .2 * l, .7 + .2 * l)); };
      const lado = (a, b) => {   // medio lado hacia un lado y medio hacia el otro
        const M = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], g = .3 * curva(...M), nx = -(b[1] - a[1]) * g, ny = (b[0] - a[0]) * g, q = (p, r, s) => [p[0] + (r[0] - p[0]) * s, p[1] + (r[1] - p[1]) * s];
        for (const [p, r, s] of [[a, M, 1], [M, b, -1]]) { const d = q(p, r, .22), e = q(p, r, .78); c.bezierCurveTo(d[0] + nx * s, d[1] + ny * s, e[0] + nx * s, e[1] + ny * s, r[0], r[1]); }
      };
      c.translate(w / 2, h / 2); c.lineJoin = 'round';
      const m = Math.ceil(h / L / Q) + 2, n = Math.ceil(w / L / 2) + m + 2;
      for (let j = -m; j <= m; j++) for (let i = -n; i <= n; i++) for (const s of [0, 1]) {
        const V = (s ? [[1, 0], [1, 1], [0, 1]] : [[0, 0], [1, 0], [0, 1]]).map(([a, b]) => [(i + a + (j + b) / 2) * L, (j + b) * Q / 2 * L]), x = (V[0][0] + V[1][0] + V[2][0]) / 3, y = (V[0][1] + V[1][1] + V[2][1]) / 3;
        if (Math.abs(x) > w / 2 + L || Math.abs(y) > h / 2 + L) continue;
        const l = lejos(x, y), ver = suave(tramo(k, .1 * l, .06 + .1 * l)), paso = suave(tramo(k, .5 + .2 * l, .7 + .2 * l)), tinta = s ? paso : 1 - paso; if (!ver) continue;
        c.beginPath(); c.moveTo(...V[0]); for (let g = 0; g < 3; g++) lado(V[g], V[(g + 1) % 3]); c.closePath();
        c.globalAlpha = ver; c.fillStyle = hoja; c.fill(); c.globalAlpha = ver * tinta; c.fillStyle = t[(((i - j) % 3) + 3) % 3]; c.fill(); c.globalAlpha = ver * .9; c.strokeStyle = hoja; c.lineWidth = 2; c.stroke();
        const e = L * .115; c.fillStyle = tinta > .5 ? hoja : oro; c.globalAlpha = ver * Math.abs(2 * tinta - 1) * suave(tramo(k, .3, .42));   // en medio, una estrella de seis
        c.beginPath(); for (let g = 0; g < 12; g++) { const r = g % 2 ? e / Q : e, a = g * PI / 6 + curva(x, y) * PI / 6; c.lineTo(x + r * Math.cos(a), y + r * Math.sin(a)); } c.fill();
      }
    },
  },
  almenas: {
    ancha: true, alto: w => w < 700 ? 96 : 128,
    pinta(c, w, h, k) {
      const [azul, oro, hoja] = ['--lapis', '--oro', '--hoja'].map(color), P = w < 700 ? 56 : 76, E = 5, n = Math.ceil(w / P / 2) + 1, H = h * .36;
      c.translate(w / 2, h / 2);
      /* La raya entre las dos: almenas escalonadas; a cada altura, lo que mide la de abajo le falta a la de arriba. */
      const raya = () => { for (let i = -n; i < n; i++) { const v = suave(tramo(k, .1 + .35 * Math.abs(i + .5) / n, .5 + .35 * Math.abs(i + .5) / n)) * H; const x = i * P;
        for (let l = 0; l < E; l++) { const z = v * (1 - 2 * l / E), q = (1 - (l + .5) / E) * P / 2; c.lineTo(x + P / 2 - q, z); c.lineTo(x + P / 2 - q, z - 2 * v / E); }
        for (let l = E - 1; l >= 0; l--) { const z = v * (1 - 2 * l / E), q = (1 - (l + .5) / E) * P / 2; c.lineTo(x + P / 2 + q, z - 2 * v / E); c.lineTo(x + P / 2 + q, z); } } };
      const X = n * P, a = suave(tramo(k, 0, .15)); c.globalAlpha = a;
      c.fillStyle = oro; c.beginPath(); raya(); c.lineTo(X, -H * 1.12); c.lineTo(-X, -H * 1.12); c.closePath(); c.fill();
      c.fillStyle = azul; c.beginPath(); raya(); c.lineTo(X, H * 1.12); c.lineTo(-X, H * 1.12); c.closePath(); c.fill();
      c.strokeStyle = hoja; c.lineWidth = 1.6; c.beginPath(); raya(); c.stroke();
      c.lineWidth = 2; for (const [s, t] of [[-1, oro], [1, azul]]) { c.strokeStyle = t; c.beginPath(); c.moveTo(-X, s * H * 1.26); c.lineTo(X, s * H * 1.26); c.stroke(); }
    },
  },
  });
}
