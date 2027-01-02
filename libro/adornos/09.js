// Los adornos del capítulo 9: el papel marmolado (ebru). Gotas de cuatro colores, uno por elemento, caen sobre el agua; cada una empuja a las demás sin
// mezclarse con ellas, y luego el punzón y el peine las arrastran. Las fórmulas son las de Lu, Jaffer, Jin, Zhao y Mao (2012), «Mathematical Marbling».
'use strict';
{
  const {cl, tramo, suave, azar, color} = ADORNO, PI = Math.PI;
  /* Una gota de radio r en (x, y): todo lo que ya flota se aparta lo justo para dejarle sitio. */
  const gota = (P, x, y, r) => { for (let i = 0; i < P.length; i += 2) { const a = P[i] - x, b = P[i + 1] - y, f = Math.sqrt(1 + r * r / (a * a + b * b || 1e-9)); P[i] = x + a * f; P[i + 1] = y + b * f; } };
  const aro = (x, y, r, n) => { const P = new Float32Array(2 * n); for (let i = 0; i < n; i++) { P[2 * i] = x + r * Math.cos(2 * PI * i / n); P[2 * i + 1] = y + r * Math.sin(2 * PI * i / n); } return P; };
  const llena = (c, P, tinta, borde) => { c.beginPath(); for (let i = 0; i < P.length; i += 2) c.lineTo(P[i], P[i + 1]); c.closePath(); c.fillStyle = tinta; c.fill(); if (borde) c.stroke(); };
  /* Puntos de sobra para que el peine no deje dientes: ningún tramo de más de m. */
  const fino = (P, m) => { const r = []; for (let i = 0; i < P.length; i += 2) { const j = (i + 2) % P.length, n = Math.ceil(Math.hypot(P[j] - P[i], P[j + 1] - P[i + 1]) / m) || 1; for (let k = 0; k < n; k++) r.push(P[i] + (P[j] - P[i]) * k / n, P[i + 1] + (P[j + 1] - P[i + 1]) * k / n); } return Float32Array.from(r); };
  const N = 54;
  ADORNO.monta({
  pausa: {
    largo: 420,
    medir(w, h) {
      this.g = Array.from({length: N}, (_, i) => [w * (.5 + (azar(i * 3 + 1) - .5) * 1.05), h * (.5 + (azar(i * 3 + 2) - .5) * 1.05), Math.sqrt(w * h) * (.05 + .065 * azar(i * 3 + 5))]);
      this.caidas = this.abiertas = null;
    },
    flota(n, f) {   // las n primeras gotas, y la siguiente a medio abrir
      const S = [];
      for (let i = 0; i <= Math.min(n, N - 1); i++) { const [x, y, r] = this.g[i], q = i < n ? r : r * f; if (q < 1) break; S.forEach(P => gota(P, x, y, q)); S.push(aro(x, y, q, 150)); }
      return S;
    },
    pinta(c, w, h, k) {
      const t = ['--lapis', '--oro', '--turquesa', '--rojo', '--hoja'].map(color), va = tramo(k, .02, .56) * N, n = Math.floor(va);
      let S;
      // el punzón va y viene de arriba abajo; después, el peine cruza de lado a lado
      const a = suave(tramo(k, .58, .76)), b = suave(tramo(k, .76, .97)), paso = Math.max(70, w / 11), pua = Math.max(20, h / 26), M = h * .3, m = pua * 2.6;
      const punzon = (S, a) => S.map(P => { const r = P.slice(); for (let i = 0; i < r.length; i += 2) { const l = Math.round(r[i] / paso); r[i + 1] += (l % 2 ? 1 : -1) * M * a * Math.pow(.955, Math.abs(r[i] - l * paso)); } return r; });
      if (n < N) S = this.flota(n, Math.sqrt(va - n));
      else {
        this.caidas ??= this.flota(N, 1).map(P => fino(P, 5));
        if (!b) S = a ? punzon(this.caidas, a) : this.caidas;
        else S = (this.abiertas ??= punzon(this.caidas, 1).map(P => fino(P, pua / 6))).map(P => { const r = P.slice(); for (let i = 0; i < r.length; i += 2) r[i] += m * cl((b * 1.25 * w - r[i]) / (.25 * w)) * Math.pow(.86, Math.abs(r[i + 1] - Math.round(r[i + 1] / pua) * pua)); return r; });
      }
      c.lineJoin = 'round'; c.strokeStyle = t[4]; c.lineWidth = .8;
      S.forEach((P, i) => llena(c, P, t[i * 7 % 5], true));
    },
  },
  flores: {   // las flores del marmolado (hatip): gotas una dentro de otra, y el punzón que las abre
    alto: w => Math.min(150, w / 3.9),
    pinta(c, w, h, k) {
      const t = ['--rojo', '--oro', '--lapis', '--turquesa'].map(color), hoja = color('--hoja'), q = w / 4, u = Math.min(h / 2, q / 2) * .93;
      for (let j = 0; j < 4; j++) {
        const z = cl(k * 1.35 - .12 * j), S = [], va = tramo(z, 0, .5) * 7;
        for (let i = 0; i < 7 && i < va; i++) { const r = .31 * Math.sqrt(cl(va - i)); S.forEach(P => gota(P, 0, 0, r)); S.push(aro(0, 0, r, 260)); }
        const f = suave(tramo(z, .5, 1)), n = [5, 4, 6, 8][j];
        if (f) S.forEach(P => { for (let i = 0; i < P.length; i += 2) { const d = Math.hypot(P[i], P[i + 1]), a = Math.atan2(P[i + 1], P[i]) + PI / 2, e = Math.abs(((a * n / (2 * PI)) % 1 + 1.5) % 1 - .5) * 2, g = Math.exp(-Math.pow(e * (1.5 + d * 2), 2)); const l = 1 - f * .62 * g * d; P[i] *= l * (1 + .1 * f); P[i + 1] *= l * (1 + .1 * f); } });
        c.save(); c.translate(q * (j + .5), h / 2); c.scale(u, u); S.forEach((P, i) => llena(c, P, i % 2 ? hoja : t[(j + (i % 4 ? 0 : 1)) % 4])); c.restore();
      }
    },
  },
  });
}
