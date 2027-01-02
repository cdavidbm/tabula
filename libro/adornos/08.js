// Los adornos del capítulo 8: en el margen, las veintiocho lunas de un mes, de la nueva a la menguante, una por mansión; en la pausa, un astrolabio
// para la latitud de Sevilla (37,39°), donde Ibn ʿArabī creció, con las estrellas donde estaban en el año 1200. Se calcula con la proyección
// estereográfica, como los antiguos: nada está puesto a ojo salvo la forma de la araña.
'use strict';
{
  const {cl, tramo, suave, azar, color} = ADORNO, PI = Math.PI, G = PI / 180, LAT = 37.39 * G, EPS = 23.54 * G;
  const R = Math.tan((90 * G - EPS) / 2), r = d => R * Math.tan((PI / 2 - d) / 2);   // el trópico de Capricornio, el borde, mide 1
  // ascensión recta (horas) y declinación en el año 2000
  const ESTRELLAS = [[4.599, 16.51], [5.278, 46], [5.242, -8.2], [5.919, 7.41], [6.752, -16.72], [7.655, 5.22], [10.139, 11.97], [14.261, 19.18], [13.42, -11.16], [18.616, 38.78], [19.846, 8.87], [20.69, 45.28], [15.578, 26.71], [.14, 29.09], [3.136, 40.96], [17.582, 12.56], [9.46, -8.66], [23.079, 15.21], [13.792, 49.31]].map(([h, d]) => {
    const e0 = 23.44 * G, a = h * 15 * G, b = d * G, la = Math.asin(Math.sin(b) * Math.cos(e0) - Math.cos(b) * Math.sin(e0) * Math.sin(a));
    const lo = Math.atan2(Math.sin(a) * Math.cos(e0) + Math.tan(b) * Math.sin(e0), Math.cos(a)) - 11.18 * G;   // ochocientos años de precesión
    const q = Math.asin(Math.sin(la) * Math.cos(EPS) + Math.cos(la) * Math.sin(EPS) * Math.sin(lo)), p = Math.atan2(Math.sin(lo) * Math.cos(EPS) - Math.tan(la) * Math.sin(EPS), Math.cos(lo));
    return [r(q), p];
  });
  const ecl = l => { const d = Math.asin(Math.sin(EPS) * Math.sin(l)), a = Math.atan2(Math.sin(l) * Math.cos(EPS), Math.cos(l)); return [r(d) * Math.cos(a), r(d) * Math.sin(a)]; };
  const RC = r(EPS), ER = (1 + RC) / 2, EC = (1 - RC) / 2;   // la eclíptica: su radio y cuánto se aparta su centro, hacia Capricornio
  const circulo = (c, x, y, q) => { c.beginPath(); c.arc(x, y, q, 0, 2 * PI); };
  ADORNO.monta({
  fondo: {
    op: [.8, .9], plena: true, cerca: 320,
    medir({ancho, col, inicio, fin}) { const a = ancho >= 900; Object.assign(this, {a, inicio, paso: (fin - inicio) / 28, col, t: ['--oro', '--lapis', '--tinta-3'].map(color), q: a ? 24 : 7}); },
    pinta(c, {y0, ALTO, ancho, frente}) {
      const {a, inicio, paso, col, t: [oro, lapis, gris], q} = this;
      for (let i = 0; i < 28; i++) {
        const y = inicio + (i + .5) * paso - y0, k = suave(tramo(frente - y0 - y, 20, 260)); if (!k || y < -80 || y > ALTO + 80) continue;
        const x = a ? (col.right + ancho) / 2 + (ancho - col.right) * .2 * Math.sin(i * 2 * PI / 28 * 2) : ancho - 11;
        const f = i / 28 * k, m = Math.cos(2 * PI * f), s = f < .5 ? 1 : -1;   // la fase crece hasta la suya
        c.globalAlpha = k; c.fillStyle = lapis; circulo(c, x, y, q); c.fill();
        c.fillStyle = oro; c.beginPath(); c.arc(x, y, q * .94, -PI / 2, PI / 2, s < 0); c.ellipse(x, y, q * .94 * Math.abs(m), q * .94, 0, PI / 2, -PI / 2, s > 0 ? m > 0 : m < 0); c.fill();
        c.strokeStyle = oro; c.lineWidth = .8; circulo(c, x, y, q + 3); c.stroke();
        if (a) { c.globalAlpha = .5 * k; c.beginPath(); c.moveTo(x, y + q + 9); c.lineTo(x, y + q + 9 + Math.max(0, paso - 2 * q - 18) * .25 * k); c.stroke(); }
      }
      c.fillStyle = gris;   // y unas estrellas
      for (let j = Math.floor(y0 / 70) - 1; j * 70 < Math.min(y0 + ALTO, frente); j++) for (let i = 0; i < (a ? 7 : 2); i++) {
        const s = i * 7 + j * 31, x = a ? azar(s) * (col.left - 30) : (i ? ancho - 17 : 5) + 12 * azar(s), y = (j + azar(s + 3)) * 70 - y0, e = (.6 + 2.2 * Math.pow(azar(s + 5), 3)) * (a ? 1 : .7) * cl((frente - y0 - y) / 200); if (e < .1) continue;
        c.globalAlpha = .75; c.beginPath(); for (let g = 0; g < 8; g++) { const z = e * (g % 2 ? .7 : 2.1); c.lineTo(x + z * Math.cos(g * PI / 4), y + z * Math.sin(g * PI / 4)); } c.fill();
      }
    },
  },
  pausa: {
    largo: 460,
    pinta(c, w, h, k) {
      const u = Math.min(w * .9, (h - 70) * .94) / 2 / 1.19, v = (a, b) => suave(tramo(k, a, b)), ORO = '#d2a94f', CLARO = '#f3dfa6', p = 1 / u;
      for (let i = 0; i < 150; i++) { c.globalAlpha = .55 * v(.1 * azar(i), .1 + .2 * azar(i + 1)) * azar(i + 9); c.fillStyle = '#cfd8ee'; circulo(c, w * azar(i + 300), h * azar(i + 600), .5 + azar(i + 2)); c.fill(); }
      c.translate(w / 2, h / 2 + 22); c.scale(u, -u); c.strokeStyle = ORO;   // arriba, el sur
      // el cuerpo: el borde, con sus grados
      const b = v(0, .14); c.globalAlpha = 1; c.lineWidth = 1.4 * p;
      for (const q of [1.03, 1.15]) { c.beginPath(); c.arc(0, 0, q, PI / 2, PI / 2 - 2 * PI * b, true); c.stroke(); }
      c.lineWidth = .8 * p; c.beginPath(); for (let i = 0; i < 360 * b; i += 2) { const a = PI / 2 - i * G, l = i % 30 ? i % 10 ? .022 : .045 : .1; c.moveTo(1.15 * Math.cos(a), 1.15 * Math.sin(a)); c.lineTo((1.15 - l) * Math.cos(a), (1.15 - l) * Math.sin(a)); } c.stroke();
      // la lámina: los trópicos y el ecuador, y los círculos de altura y de acimut del cielo de Sevilla
      c.save(); circulo(c, 0, 0, 1); c.clip(); c.globalAlpha = .6; c.lineWidth = p;
      [1, R, RC].forEach((q, i) => { const a = v(.08 + .04 * i, .2 + .04 * i); c.beginPath(); c.arc(0, 0, q, 0, 2 * PI * a); c.stroke(); });
      const alt = a => [R * Math.cos(LAT) / (Math.sin(LAT) + Math.sin(a)), R * Math.cos(a) / (Math.sin(LAT) + Math.sin(a))], [hy, hr] = alt(0);
      const e = v(.14, .42);
      for (let a = 0; a < 90; a += w < 700 ? 10 : 6) { const t = cl(e * 1.6 - (1 - a / 90) * .6); if (!t) continue; const [y, q] = alt(a * G); c.globalAlpha = (a ? .34 : .95) * t; circulo(c, 0, y, q); c.stroke(); }
      circulo(c, 0, hy, hr); c.globalAlpha = .05 * e; c.fillStyle = ORO; c.fill(); c.clip();
      const cen = (R * Math.tan((PI / 2 - LAT) / 2) - R / Math.tan((PI / 2 - LAT) / 2)) / 2, ro = R / Math.cos(LAT), z = v(.28, .48); c.globalAlpha = .26 * z;
      if (z) for (let a = -75; a <= 90; a += 15) { if (a === 90) { c.beginPath(); c.moveTo(0, -1); c.lineTo(0, 1); } else circulo(c, ro * Math.tan(a * G), cen, ro / Math.cos(a * G)); c.stroke(); }
      c.restore();
      // la araña: la eclíptica con sus doce signos y las puntas que señalan las estrellas; gira como el cielo
      const n = v(.42, .6); if (!n) return;
      c.save(); c.rotate(-2 * PI * (.05 + .72 * tramo(k, .46, 1))); c.globalAlpha = n; c.scale(1 + .25 * (1 - n), 1 + .25 * (1 - n));
      c.fillStyle = ORO; c.strokeStyle = ORO;
      const anillo = (x, y, a, d) => { c.beginPath(); c.arc(x, y, a, 0, 2 * PI); c.arc(x, y, d, 0, 2 * PI, true); c.fill('evenodd'); };
      c.globalAlpha = .92 * n; anillo(0, -EC, ER, ER - .075); c.globalAlpha = .8 * n; anillo(0, 0, R * .5, R * .5 - .018);
      c.lineWidth = .022; c.beginPath(); for (const a of [0, PI / 2, PI, -PI / 2]) { c.moveTo(.05 * Math.cos(a), .05 * Math.sin(a)); let q = .05; while (q < 1 && Math.abs(Math.hypot(q * Math.cos(a), q * Math.sin(a) + EC) - ER) > .04) q += .01; c.lineTo(q * Math.cos(a), q * Math.sin(a)); } c.stroke();
      c.strokeStyle = '#1a140a'; c.lineWidth = 1.2 * p; c.globalAlpha = .8 * n; c.beginPath();
      for (let i = 0; i < 72; i++) { const [x, y] = ecl(i * 5 * G), a = Math.atan2(y + EC, x), l = i % 6 ? .02 : .075; c.moveTo(ER * Math.cos(a), ER * Math.sin(a) - EC); c.lineTo((ER - l) * Math.cos(a), (ER - l) * Math.sin(a) - EC); } c.stroke();
      ESTRELLAS.forEach(([q, a], i) => {   // cada punta, una llama que sale de la eclíptica o del anillo de dentro
        const x = q * Math.cos(a), y = q * Math.sin(a), d = Math.hypot(x, y + EC), t = Math.atan2(y + EC, x), deDentro = Math.abs(d - ER) > Math.abs(q - R * .5);
        const [bx, by] = deDentro ? [(R * .5 - .009) * Math.cos(a + .34), (R * .5 - .009) * Math.sin(a + .34)] : [(ER - .04) * Math.cos(t + .2), (ER - .04) * Math.sin(t + .2) - EC];
        const s = v(.5 + .006 * i, .6 + .006 * i), X = bx + (x - bx) * s, Y = by + (y - by) * s, nx = -(y - by), ny = x - bx, m = Math.hypot(nx, ny) || 1, o = .3 * m;
        c.globalAlpha = .95 * n; c.fillStyle = ORO; c.beginPath(); c.moveTo(bx + nx / m * .03, by + ny / m * .03); c.quadraticCurveTo((bx + X) / 2 + nx / m * (o + .012), (by + Y) / 2 + ny / m * (o + .012), X, Y); c.quadraticCurveTo((bx + X) / 2 + nx / m * (o - .016), (by + Y) / 2 + ny / m * (o - .016), bx - nx / m * .03, by - ny / m * .03); c.fill();
        c.fillStyle = CLARO; c.globalAlpha = s; c.beginPath(); for (let g = 0; g < 8; g++) { const z = g % 2 ? .011 : .034; c.lineTo(x + z * Math.cos(g * PI / 4 + a), y + z * Math.sin(g * PI / 4 + a)); } c.fill();
      });
      c.restore(); c.globalAlpha = n; c.fillStyle = ORO; circulo(c, 0, 0, .035); c.fill();
    },
  },
  });
}
