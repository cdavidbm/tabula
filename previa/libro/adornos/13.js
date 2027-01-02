// Los adornos del capítulo 13: el rosario. En la pausa, noventa y nueve cuentas, tres veces treinta y tres, entran por el hilo una a una, y queda un
// lugar vacío. Entre secciones, un hilo con sus cuentas apartadas y el mismo hueco en medio.
'use strict';
{
  const {cl, tramo, suave, color, hace, dpr} = ADORNO, PI = Math.PI;
  /* Una cuenta, pintada una vez. */
  function cuenta(tinta, r, d) {
    const n = Math.ceil(r * 2 * d) + 4, cv = hace('canvas'), c = cv.getContext('2d'); cv.width = cv.height = n; c.translate(n / 2, n / 2); c.scale(r * d, r * d);
    c.beginPath(); c.arc(0, 0, 1, 0, 2 * PI); c.fillStyle = tinta; c.fill(); c.clip();
    let g = c.createRadialGradient(-.35, -.4, .1, 0, 0, 1.05); g.addColorStop(0, 'rgb(255 255 255 / .55)'); g.addColorStop(.35, 'rgb(255 255 255 / .08)'); g.addColorStop(.7, 'rgb(0 0 0 / .08)'); g.addColorStop(1, 'rgb(0 0 0 / .5)'); c.fillStyle = g; c.fillRect(-1, -1, 2, 2);
    c.beginPath(); c.ellipse(-.38, -.42, .17, .11, -.7, 0, 2 * PI); c.fillStyle = 'rgb(255 255 255 / .8)'; c.fill();
    return cv;
  }
  const pon = (c, cv, x, y, d, e = 1) => { const n = cv.width / d * e; c.drawImage(cv, x - n / 2, y - n / 2, n, n); };
  const TINTAS = ['--lapis', '--turquesa', '--rojo'];
  const hueco = (c, x, y, r, s, oro) => {   // el lugar que queda
    c.save(); c.translate(x, y); const g = c.createRadialGradient(0, 0, 0, 0, 0, r * 4.2); g.addColorStop(0, oro); g.addColorStop(1, oro + '00'); c.globalAlpha = .5 * s; c.fillStyle = g; c.beginPath(); c.arc(0, 0, r * 4.2, 0, 2 * PI); c.fill();
    c.globalAlpha = s; c.strokeStyle = oro; c.lineWidth = 1.4; c.setLineDash([3, 3.2]); c.beginPath(); c.arc(0, 0, r * 1.05, 0, 2 * PI); c.stroke(); c.restore();
  };
  ADORNO.monta({
  pausa: {
    suelta: true, largo: 440,
    medir(w, h, d) {   // un círculo partido en cien lugares iguales; el primero, arriba, es el que queda vacío
      this.R = Math.min(w * .46, (h - 110) * .5); this.r = this.R * PI / 100 * .96;
      this.c = TINTAS.map(t => cuenta(color(t), this.r, d)); this.g = cuenta(color('--oro'), this.r, d); this.d = d;
    },
    pinta(c, w, h, k) {
      const {R, r, d} = this, oro = color('--oro'), en = q => [R * Math.sin(2 * PI * q), -R * Math.cos(2 * PI * q)];
      c.translate(w / 2, h / 2 + 24); c.strokeStyle = oro; c.lineWidth = 1.2; c.globalAlpha = .7; c.beginPath(); c.arc(0, 0, R, -PI / 2, -PI / 2 + 2 * PI * suave(tramo(k, 0, .12))); c.stroke();
      c.globalAlpha = 1; const va = tramo(k, .1, .84) * 104;
      for (let i = 1; i <= 99; i++) {   // la primera llega más lejos; la última se queda a la puerta
        const s = cl((va - i + 1) / 5); if (!s) break;
        const lugar = 100 - i, e = 1 - Math.pow(1 - s, 2.2); pon(c, i % 11 === 0 ? this.g : this.c[Math.floor((i - 1) / 33)], ...en(lugar / 100 * e), d, i % 33 === 0 ? 1.28 : 1);
      }
      const z = suave(tramo(k, .86, .96)); if (z) hueco(c, ...en(0), r, z, oro);
    },
  },
  cuentas: {
    alto: w => Math.min(120, w * .24),
    medir(w, h) { this.r = Math.min(13, w / 46); const d = dpr(); this.c = TINTAS.map(t => cuenta(color(t), this.r, d)); this.d = d; },
    pinta(c, w, h, k) {
      const {r, d} = this, oro = color('--oro'), y = x => h * .2 + h * .5 * (1 - Math.pow(2 * x / w - 1, 2)), N = 9, a = suave(tramo(k, 0, .3));
      c.strokeStyle = oro; c.lineWidth = 1.2; c.globalAlpha = .8; c.beginPath(); for (let i = 0; i <= 60; i++) { const x = w / 2 + (i / 30 - 1) * w / 2 * a; c.lineTo(x, y(x)); } c.stroke(); c.globalAlpha = 1;
      for (const l of [-1, 1]) for (let i = 1; i <= N; i++) { const s = suave(tramo(k, .2 + .05 * (i - 1), .5 + .05 * (i - 1))); if (!s) continue; const x = w / 2 + l * (w / 2 + r - (w / 2 + r - i * 2.06 * r) * s); pon(c, this.c[Math.floor((i - 1) / 3)], x, y(x), d); }
      const z = suave(tramo(k, .8, 1)); if (z) hueco(c, w / 2, y(w / 2), r, z, oro);
    },
  },
  });
}
