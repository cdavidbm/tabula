// Los adornos del capítulo 6: la obra de ladrillo (bannāʾī). En los márgenes, rombos de ladrillo vidriado, hilada a hilada; en la pausa, un muro con
// el hadiz «Dios es bello y ama la belleza» en cúfico cuadrado, en espiral (investigacion/adornos/cufico.mjs): el muro gira un cuarto de vuelta en
// cada lado, para que lo que se está escribiendo quede siempre derecho.
'use strict';
{
  const {cl, tramo, suave, azar, color} = ADORNO, {lado, letras, banda, rects, centro} = ADORNOS;
  ADORNO.monta({
  fondo: {
    op: [.17, .55], cerca: 260,
    medir({ancho}) { this.u = ancho >= 900 ? 11 : 9; this.t = ['--turquesa', '--lapis', '--oro'].map(color); },
    pinta(c, {y0, ALTO, ancho, frente}) {
      const {u, t} = this, P = 28, n = Math.ceil(ancho / 2 / u);
      for (let j = Math.floor(y0 / u); j * u < Math.min(y0 + ALTO, frente + 20); j++) for (let i = -n; i < n; i++) {
        const d = Math.abs(((i % P) + P) % P - P / 2) + Math.abs(((j % P) + P) % P - P / 2), r = Math.abs(P / 2 - d);   // rombos dentro de rombos
        const q = d === 0 || r === 0 ? 2 : r % 4 === 0 ? 0 : (r % 4 === 2 && (i + j) % 4 === 0) ? 1 : -1; if (q < 0) continue;
        const s = frente - j * u - 150 * azar(i * 3 + j * 41); if (s < 0) continue;
        c.globalAlpha = cl(s / 60); c.fillStyle = t[q]; c.fillRect(ancho / 2 + i * u + .6, j * u - y0 + .6, u - 1.2, u - 1.2);
      }
    },
  },
  pausa: {
    suelta: true, largo: 480,
    pinta(c, w, h, k) {
      const u = Math.min(w, h) * (w < 700 ? .94 : .8) / (lado + 4) , va = tramo(k, .1, .86) * letras, g = Math.min(letras - 1, Math.floor(va)), v = (a, b) => suave(tramo(k, a, b));
      // el giro: un cuarto de vuelta al pasar de un lado al siguiente, y en las esquinas del teléfono el muro se encoge para no salirse
      let giro = 0; for (let i = 1; i < letras; i++) if (banda[i] !== banda[i - 1]) giro += suave(cl((va - i + 1.1) / 1.6)) * (banda[i] - banda[i - 1]);
      const fin = v(.88, .97); giro += fin * ((4 - giro % 4) % 4);
      const a = giro * Math.PI / 2, cabe = Math.min(1, Math.min(w, h - 60) / (u * (lado + 4) * (Math.abs(Math.cos(a)) + Math.abs(Math.sin(a)))));
      c.translate(w / 2, h / 2 + 14); c.rotate(a); c.scale(u * cabe, u * cabe); c.translate(-lado / 2, -lado / 2);
      const [t, l, o, tierra] = ['--turquesa', '--lapis', '--oro', '--rojo'].map(color);
      // el ladrillo sin vidriar, a soga
      const e = v(0, .12); c.fillStyle = tierra;
      for (let y = -2; y < lado + 2; y++) for (let x = -2 - (y & 1); x < lado + 2; x += 2) { const s = cl(e * 2.2 - azar(x * 7 + y * 13) - .2); if (s) { c.globalAlpha = .13 * s; const x0 = Math.max(x, -2), x1 = Math.min(x + 2, lado + 2); c.fillRect(x0 + .05, y + .05, x1 - x0 - .1, .9); } }
      for (const [x, y, p, q, i] of rects) {
        const s = suave(cl((va - i) * 1.3)); if (!s) continue;
        c.fillStyle = i === g && va < letras ? o : t; c.globalAlpha = s;
        for (let m = 0; m < p; m++) for (let n = 0; n < q; n++) c.fillRect(x + m + .05, y + n + .05 - .8 * (1 - s), .9, .9);
      }
      const z = v(.84, .94); c.fillStyle = l; if (z) for (const [x, y, p, q] of centro) for (let m = 0; m < p; m++) for (let n = 0; n < q; n++) { c.globalAlpha = z; c.fillRect(x + m + .05, y + n + .05, .9, .9); }
    },
  },
  });
}
