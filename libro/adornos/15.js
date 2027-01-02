// El adorno del capítulo 15: una cúpula de mocárabes vista desde abajo. La planta es una rosa de rombos de dieciséis; cada rombo es un nicho, con dos
// caras y su arco, y la luz entra por dieciséis ventanas y da la vuelta con la lectura.
'use strict';
{
  const {tramo, suave, azar, sello} = ADORNO, PI = Math.PI, N = 16, D = 2 * PI / N;
  const u = (j, i) => { let x = 0, y = 0; for (let m = 0; m < j; m++) { x += Math.cos((i + m) * D); y += Math.sin((i + m) * D); } return [x, y]; }, RADIO = 1 / Math.sin(D / 2);
  const mez = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
  const tono = ([r, g, b], l) => `rgb(${Math.round(r * l)} ${Math.round(g * l)} ${Math.round(b * l)})`, YESO = [236, 205, 146], AZUL = [44, 86, 160], SOMBRA = [150, 116, 70];
  const poli = P => { const p = new Path2D(); P.forEach(([x, y], i) => i ? p.lineTo(x, y) : p.moveTo(x, y)); p.closePath(); return p; };
  /* El primer nicho de cada corona; los otros quince son el mismo, girado. */
  const NICHOS = Array.from({length: N / 2 - 1}, (_, j) => {
    const [I, A, O, B] = [u(j, 0), u(j + 1, 0), u(j + 2, -1), u(j + 1, -1)], M = mez(I, O, .44), a1 = mez(A, O, .12), b1 = mez(B, O, .12), p = mez(O, M, .42);
    const lado = X => mez(mez(X, M, .45), I, .16), hueco = X => { const h = new Path2D(); h.moveTo(...M); h.quadraticCurveTo(...lado(X), ...X); h.lineTo(...O); h.closePath(); return h; }, cara = (P, Q) => [poli([I, P === I ? Q : P, O]), Math.atan2(Q[1] - P[1], Q[0] - P[0]) + PI / 2];
    const filo = new Path2D(); filo.moveTo(...a1); filo.quadraticCurveTo(...lado(a1), ...M); filo.quadraticCurveTo(...lado(b1), ...b1);
    let g; const sombra = c => { if (!g) { g = c.createLinearGradient(...M, ...O); g.addColorStop(0, 'rgb(0 0 0 / 0)'); g.addColorStop(1, 'rgb(0 0 0 / .72)'); } return g; };
    return {caras: [cara(I, A), cara(B, I)], huecos: [hueco(a1), hueco(b1)], filo, fondos: [poli([O, mez(O, A, .4), p]), poli([O, p, mez(O, B, .4)])], borde: poli([I, A, O, B]), sombra};
  });
  let halo;
  ADORNO.monta({
  pausa: {
    largo: 440,
    pinta(c, w, h, k) {
      const s = Math.min(w * .97, (h - 60) * .98) / 2 / (RADIO * 1.2), luz = -PI / 2 + 2 * PI * (tramo(k, .1, 1) * .8 - .3);
      c.translate(w / 2, h / 2 + 20); c.scale(s, s); c.lineJoin = 'round';
      halo ??= sello(256, 256, c => { const g = c.createRadialGradient(0, 0, 0, 0, 0, 128); g.addColorStop(0, 'rgb(255 222 150)'); g.addColorStop(1, 'rgb(255 222 150 / 0)'); c.fillStyle = g; c.fillRect(-128, -128, 256, 256); }, 1);
      // las ventanas, en el tambor
      for (let i = 0; i < N; i++) {
        const e = suave(tramo(k, .004 * i, .1 + .004 * i)); if (!e) continue;
        const a = (i + .5) * D, da = .5 + .5 * Math.cos(a - luz), r0 = RADIO * 1.035, r1 = RADIO * 1.175, b = .3;
        c.save(); c.rotate(a); c.globalAlpha = e * (.1 + .5 * da); c.drawImage(halo, r1 - 1.5, -1.5, 3, 3); c.globalAlpha = e;
        c.fillStyle = `rgb(255 ${Math.round(214 + 30 * da)} ${Math.round(140 + 70 * da)} / ${.35 + .65 * da})`; c.beginPath(); c.moveTo(r1, -b); c.lineTo(r0 + .32, -b); c.quadraticCurveTo(r0 + .06, -b, r0, 0); c.quadraticCurveTo(r0 + .06, b, r0 + .32, b); c.lineTo(r1, b); c.closePath(); c.fill(); c.restore();
      }
      // los nichos, de fuera adentro: cada corona sube y se cierra sobre la anterior
      for (let j = NICHOS.length - 1; j >= 0; j--) {
        const t0 = .06 + .085 * (NICHOS.length - 1 - j), e = suave(tramo(k, t0, t0 + .16)); if (!e) continue;
        const alto = .5 + .5 * (j / (NICHOS.length - 1)), giro = (1 - e) * D * (j % 2 ? 1 : -1);
        c.save(); c.rotate(giro); c.scale(1 + .22 * (1 - e), 1 + .22 * (1 - e));
        const {caras, huecos, filo, fondos, borde, sombra} = NICHOS[j];
        for (let i = 0; i < N; i++) {
          const q = suave(tramo(e, .35 * azar(i * 5 + j), 1)); if (!q) continue;
          const [la, lb] = caras.map(([, a]) => .22 + .78 * alto * Math.pow(.5 + .5 * Math.cos(a + i * D - luz + giro), 1.25)), t = j % 2 ? AZUL : SOMBRA, pon = (f, x) => { c.fillStyle = x; c.fill(f); };
          c.save(); c.rotate(i * D); c.globalAlpha = q;
          pon(caras[0][0], tono(YESO, la)); pon(caras[1][0], tono(YESO, lb));
          pon(huecos[0], tono(t, .2 + .8 * lb)); pon(huecos[1], tono(t, .2 + .8 * la));   // el hueco: un arco apuntado que se abre hacia fuera y se ahonda
          c.fillStyle = sombra(c); c.fill(huecos[0]); c.fill(huecos[1]);
          c.strokeStyle = `rgb(255 226 160 / ${.25 + .5 * Math.max(la, lb)})`; c.lineWidth = .022; c.stroke(filo);
          pon(fondos[0], tono(YESO, .2 + .5 * la)); pon(fondos[1], tono(YESO, .2 + .5 * lb));
          c.strokeStyle = 'rgb(20 12 4 / .55)'; c.lineWidth = .018; c.stroke(borde);
          c.restore();
        }
        c.restore();
      }
      const z = suave(tramo(k, .8, .96)); if (!z) return;   // en lo alto, una estrella de luz
      const g = c.createRadialGradient(0, 0, 0, 0, 0, 2.6); g.addColorStop(0, 'rgb(255 240 200 / .95)'); g.addColorStop(.25, 'rgb(255 222 150 / .45)'); g.addColorStop(1, 'rgb(255 222 150 / 0)'); c.globalAlpha = z; c.fillStyle = g; c.fillRect(-3, -3, 6, 6);
      c.fillStyle = '#fff6dc'; c.beginPath(); for (let i = 0; i < 32; i++) { const r = z * (i % 2 ? .3 : .52); c.lineTo(r * Math.cos(i * PI / 16), r * Math.sin(i * PI / 16)); } c.fill();
    },
  },
  });
}
