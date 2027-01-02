// Los adornos del capítulo 3: los azulejos de estrella y cruz de Kashan (siglo XIII), que se ponen uno a uno hasta llenar la pared. Cada estrella
// lleva un dibujo distinto.
'use strict';
{
  const {tramo, suave, azar, color} = ADORNO, PI = Math.PI, q = Math.cos(PI / 4) / Math.cos(PI / 8);   // q: del centro a los rincones de la estrella
  const punta = (r, i) => [r * Math.cos(i * PI / 8), r * Math.sin(i * PI / 8)];
  const poli = (c, P) => { c.beginPath(); P.forEach(([x, y], i) => i ? c.lineTo(x, y) : c.moveTo(x, y)); c.closePath(); };
  const estrella = r => Array.from({length: 16}, (_, i) => punta(i % 2 ? r * q : r, i));
  const CRUZ = [[-1, -1, 0], [1, -1, 4], [1, 1, 8], [-1, 1, 12]].flatMap(([a, b, g]) => [4, 3, 2, 1, 0].map(j => { const [x, y] = punta(j % 2 ? q : 1, g + j); return [a + x, b + y]; }));
  function dibujo(c, s, oro, azul) {   // dentro de la estrella, en reflejo metálico
    const t = Math.floor(azar(s) * 5), n = [4, 6, 8, 5, 7][Math.floor(azar(s + 3) * 5)], g = azar(s + 7);
    c.strokeStyle = oro; c.fillStyle = oro; c.lineWidth = .035; c.globalAlpha *= .9;
    poli(c, estrella(.86)); c.stroke();
    for (let i = 0; i < n; i++) {
      c.save(); c.rotate(2 * PI * (i + g) / n);
      if (t === 0) { c.beginPath(); c.ellipse(0, -.33, .09 + .5 / n * .5, .24, 0, 0, 7); c.fill(); }
      if (t === 1) { c.beginPath(); c.moveTo(0, -.08); c.bezierCurveTo(.45, -.2, .3, -.62, 0, -.6); c.bezierCurveTo(-.16, -.58, -.16, -.38, 0, -.38); c.stroke(); c.beginPath(); c.arc(0, -.4, .05, 0, 7); c.fill(); }
      if (t === 2) { poli(c, estrella(.64 - .11 * i)); if (i < 5) c.stroke(); }
      if (t === 3) { c.beginPath(); c.moveTo(0, 0); c.lineTo(0, -.55); c.stroke(); for (const e of [-1, 1]) for (const y of [.2, .36]) { c.beginPath(); c.ellipse(e * .09, -y, .035, .1, e * .7, 0, 7); c.fill(); } }
      if (t === 4) { for (let j = 1; j < 4; j++) { c.beginPath(); c.arc(0, -.17 * j, .03 + .015 * j, 0, 7); c.fill(); } }
      c.restore();
    }
    c.fillStyle = azul; c.beginPath(); c.arc(0, 0, .08, 0, 7); c.fill();
  }
  const pared = (semilla, filas) => ({
    ancha: true, alto: w => filas * (w < 700 ? 66 : 92),
    pinta(c, w, h, k) {
      const u = w < 700 ? 33 : 46, n = Math.ceil(w / u / 4) + 1, [oro, azul, turquesa, hoja, rojo] = ['--oro', '--lapis', '--turquesa', '--hoja', '--rojo'].map(color);
      c.translate(w / 2, h / 2); c.scale(u, u);
      const pon = (i, j, x, y, cruz) => {
        const s = semilla + 31 * i + 97 * j + (cruz ? 500 : 0), a = .75 * azar(s + 1), v = suave(tramo(k, a, a + .2)); if (!v) return;
        c.save(); c.translate(x, y - .5 * (1 - v)); c.rotate((1 - v) * (azar(s + 2) - .5)); c.scale(.965, .965); c.globalAlpha = v;
        if (cruz) { poli(c, CRUZ); c.fillStyle = azar(s + 4) < .72 ? turquesa : azul; c.fill(); c.scale(.8, .8); poli(c, CRUZ); c.strokeStyle = hoja; c.globalAlpha = .45 * v; c.lineWidth = .03; c.stroke(); }
        else { poli(c, estrella(1)); c.fillStyle = hoja; c.fill(); dibujo(c, s, azar(s + 6) < .78 ? oro : rojo, azul); }
        c.restore();
      };
      for (let i = -n; i <= n; i++) for (let j = -filas; j <= filas; j++) {
        const x = 2 * i, y = 2 * j - (filas % 2 ? 0 : 1);
        if (Math.abs(y) < filas) pon(i, j, x, y, false);
        if (Math.abs(y + 1) < filas) pon(i, j, x + 1, y + 1, true);
      }
    },
  });
  ADORNO.monta({
  azulejos: {...pared(3, 2)},
  muro: {...pared(1200, 3)},
  });
}
