// El adorno del capítulo 18: ninguna figura, solo la luz de una ventana con celosía, que entra por un lado de la página, la cruza inclinándose, como al
// pasar el día, y se va.
'use strict';
{
  const {tramo, hace, dpr} = ADORNO, PI = Math.PI, Q = Math.sqrt(3);
  ADORNO.monta({
  fondo: {
    op: [1, 1], plena: true, junto: true, cerca: 1e12,   // la luz no se queda en ningún sitio: siempre se vuelve a pintar
    medir({ancho, inicio, fin}) {
      const a = ancho >= 900, W = a ? 520 : 270, H = W * 1.5, d = dpr() * .75, u = W / 8.5, oscuro = raiz.dataset.tema === 'oscuro', cv = hace('canvas'), c = cv.getContext('2d');
      cv.width = (W + 40) * d; cv.height = (H + 40) * d; c.scale(d, d); c.translate(20, 20);
      // los vanos: hexágonos y triángulos entre los listones, dentro de un arco
      const vanos = new Path2D(), poli = (x, y, r, n, g) => { for (let i = 0; i < n; i++) { const t = g + i * 2 * PI / n; i ? vanos.lineTo(x + r * Math.cos(t), y + r * Math.sin(t)) : vanos.moveTo(x + r * Math.cos(t), y + r * Math.sin(t)); } vanos.closePath(); };
      for (let j = -1; j < 24; j++) for (let i = -9; i < 18; i++) { const x = W / 2 + (i + j / 2 - 4) * u, y = j * u * Q / 2; poli(x, y, u * .5 / Q * 2 * .5 * 1.62, 6, PI / 6); for (const s of [1, -1]) poli(x + u / 2, y + s * u * Q / 6, u * .17, 3, s * PI / 2 + PI); }
      const arco = new Path2D(); arco.moveTo(0, H); arco.lineTo(0, H * .42); arco.bezierCurveTo(0, H * .2, W * .3, H * .1, W / 2, 0); arco.bezierCurveTo(W * .7, H * .1, W, H * .2, W, H * .42); arco.lineTo(W, H); arco.closePath();
      const tinta = oscuro ? 'rgb(255 214 140 / .02)' : 'rgb(255 252 240 / .16)';   // ocho veces, un poco corrida: los bordes salen blandos
      for (let i = 0; i < 8; i++) { c.save(); c.translate(2.4 * Math.cos(i * PI / 4), 2.4 * Math.sin(i * PI / 4)); c.clip(arco); c.fillStyle = tinta; c.fill(vanos); c.restore(); }
      if (!oscuro) { c.globalCompositeOperation = 'destination-over'; c.fillStyle = 'rgb(120 84 20 / .035)'; c.fill(arco); }
      Object.assign(this, {cv, W, H, inicio, paso: 1100, n: Math.max(1, Math.floor((fin - inicio) / 1100))});
    },
    pinta(c, {y0, ALTO, ancho, frente}) {
      const {cv, W, H, inicio, paso, n} = this;
      for (let i = 0; i < n; i++) {
        const y = inicio + (i + .5) * paso, p = quieto ? .5 : tramo(frente - y, -H * .4, innerHeight * .95); if (p <= 0 || p >= 1 || y + H < y0 || y - H > y0 + ALTO) continue;
        const l = i % 2 ? -1 : 1, x = ancho / 2 + l * (p - .5) * (ancho + W * .6);
        c.save(); c.globalAlpha = Math.min(1, 1.5 * Math.sin(PI * p)); c.translate(x, y - y0); c.transform(1, .16 * l * (p - .5), 1.1 * l * (.5 - p), 1, 0, 0); c.drawImage(cv, -W / 2 - 20, -H / 2 - 20, W + 40, H + 40); c.restore();
      }
    },
  },
  });
}
