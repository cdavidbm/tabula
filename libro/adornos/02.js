// Los adornos del capítulo 2: la alif como medida. Siete puntos del cálamo dan su altura (la medida en puntos es de los comentaristas mamelucos);
// la alif es el diámetro de un círculo (los Ijwān al-Ṣafāʾ, siglo X), y alrededor salen veintiocho, tantas como letras.
'use strict';
{
  const {tramo, suave, color} = ADORNO, PI = Math.PI;
  const rombo = (c, x, y, a, b) => { c.beginPath(); c.moveTo(x, y - b); c.lineTo(x + a, y); c.lineTo(x, y + b); c.lineTo(x - a, y); c.closePath(); c.fill(); };
  /* La alif, de alto 7 y centrada: dos bordes casi rectos y los cortes oblicuos del cálamo. `f`, cuánto de ella se ha escrito. */
  function alif(c, f) {
    c.save(); c.beginPath(); c.rect(-2, -3.6, 4, 7.2 * f); c.clip(); c.beginPath();
    c.moveTo(-.36, -3.28); c.lineTo(.4, -3.5); c.bezierCurveTo(.26, -1.4, .22, 1, .34, 3.1); c.lineTo(.02, 3.5); c.bezierCurveTo(-.3, 1.6, -.2, -1.2, -.36, -3.28);
    c.closePath(); c.fill(); c.restore();
  }
  ADORNO.monta({
  pausa: {
    suelta: true, largo: 360,
    pinta(c, w, h, k) {
      const u = Math.min(w * .92, h * .8) / 14.4, oro = color('--oro'), rojo = color('--rojo'), tinta = color('--tinta'), v = (a, b) => suave(tramo(k, a, b));
      c.translate(w / 2, h / 2 + 12); c.scale(u, u); c.lineWidth = 1 / u;
      const aparta = -1.25 * v(.3, .44);
      c.fillStyle = rojo; c.globalAlpha = 1 - .45 * v(.6, .8);
      for (let i = 0; i < 7; i++) { const s = v(.02 + .035 * i, .07 + .035 * i); if (s) rombo(c, aparta, -3 + i, .5 * s, .5 * s); }
      c.globalAlpha = 1; c.fillStyle = tinta; alif(c, v(.28, .46));
      const giro = 2 * PI * v(.46, .66); c.strokeStyle = oro;
      if (giro) {
        c.beginPath(); c.arc(0, 0, 3.5, -PI / 2, -PI / 2 + giro); c.stroke();
        if (giro < 6.28) { c.globalAlpha = .5; c.beginPath(); c.moveTo(0, 0); c.lineTo(3.5 * Math.sin(giro), -3.5 * Math.cos(giro)); c.stroke(); c.globalAlpha = 1; }
      }
      for (let i = 0; i < 28; i++) {   // las veintiocho, de la primera en los dos sentidos
        const j = i > 14 ? 28 - i : i, s = v(.64 + .018 * j, .74 + .018 * j); if (!s) continue;
        c.save(); c.rotate(2 * PI * i / 28); c.translate(0, -3.5 - 1.45 * s); c.scale(.3, .3 * s); c.globalAlpha = s; c.fillStyle = i % 7 ? tinta : oro; alif(c, 1); c.restore();
        c.save(); c.rotate(2 * PI * (i + .5) / 28); c.globalAlpha = s; c.fillStyle = oro; rombo(c, 0, -3.82, .09 * s, .13 * s); rombo(c, 0, -6.5, .07 * s, .1 * s); c.restore();
      }
      const b = 2 * PI * v(.86, .98); c.beginPath(); c.arc(0, 0, 6.18, -PI / 2 - b / 2, -PI / 2 + b / 2); c.globalAlpha = .7; if (b) c.stroke();
    },
  },
  });
}
