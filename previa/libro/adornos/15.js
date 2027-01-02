// El adorno del capítulo 15: una cúpula de mocárabes vista desde abajo. La planta es una rosa de rombos de dieciséis; cada rombo es un nicho, con dos
// caras y su arco, y la luz entra por dieciséis ventanas y da la vuelta con la lectura.
'use strict';
{
  const {tramo, suave, azar} = ADORNO, PI = Math.PI, N = 16, D = 2 * PI / N;
  const u = (j, i) => { let x = 0, y = 0; for (let m = 0; m < j; m++) { x += Math.cos((i + m) * D); y += Math.sin((i + m) * D); } return [x, y]; };
  const ROMBOS = Array.from({length: N / 2 - 1}, (_, j) => Array.from({length: N}, (_, i) => [u(j, i), u(j + 1, i), u(j + 2, i - 1), u(j + 1, i - 1)])), RADIO = 1 / Math.sin(D / 2);
  const mez = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
  const tono = ([r, g, b], l) => `rgb(${Math.round(r * l)} ${Math.round(g * l)} ${Math.round(b * l)})`, YESO = [236, 205, 146], AZUL = [44, 86, 160], SOMBRA = [150, 116, 70];
  ADORNO.monta({
  pausa: {
    largo: 440,
    pinta(c, w, h, k) {
      const s = Math.min(w * .97, (h - 60) * .98) / 2 / (RADIO * 1.2), luz = -PI / 2 + 2 * PI * (tramo(k, .1, 1) * .8 - .3);
      c.translate(w / 2, h / 2 + 20); c.scale(s, s); c.lineJoin = 'round';
      const pinta = (P, f) => { c.beginPath(); for (const [x, y] of P) c.lineTo(x, y); c.closePath(); c.fillStyle = f; c.fill(); };
      // las ventanas, en el tambor
      for (let i = 0; i < N; i++) {
        const e = suave(tramo(k, .004 * i, .1 + .004 * i)); if (!e) continue;
        const a = (i + .5) * D, da = .5 + .5 * Math.cos(a - luz), r0 = RADIO * 1.035, r1 = RADIO * 1.175, b = .3;
        c.save(); c.rotate(a); c.globalAlpha = e; const g = c.createRadialGradient(r1, 0, 0, r1, 0, 1.5); g.addColorStop(0, `rgb(255 222 150 / ${.1 + .5 * da})`); g.addColorStop(1, 'rgb(255 222 150 / 0)'); c.fillStyle = g; c.fillRect(r1 - 1.5, -1.5, 3, 3);
        c.fillStyle = `rgb(255 ${Math.round(214 + 30 * da)} ${Math.round(140 + 70 * da)} / ${.35 + .65 * da})`; c.beginPath(); c.moveTo(r1, -b); c.lineTo(r0 + .32, -b); c.quadraticCurveTo(r0 + .06, -b, r0, 0); c.quadraticCurveTo(r0 + .06, b, r0 + .32, b); c.lineTo(r1, b); c.closePath(); c.fill(); c.restore();
      }
      // los nichos, de fuera adentro: cada corona sube y se cierra sobre la anterior
      for (let j = ROMBOS.length - 1; j >= 0; j--) {
        const t0 = .06 + .085 * (ROMBOS.length - 1 - j), e = suave(tramo(k, t0, t0 + .16)); if (!e) continue;
        const alto = .5 + .5 * (j / (ROMBOS.length - 1)), giro = (1 - e) * D * (j % 2 ? 1 : -1);
        c.save(); c.rotate(giro); c.scale(1 + .22 * (1 - e), 1 + .22 * (1 - e));
        ROMBOS[j].forEach(([I, A, O, B], i) => {
          const q = suave(tramo(e, .35 * azar(i * 5 + j), 1)); if (!q) return; c.globalAlpha = q;
          const cara = (P, Q) => { const a = Math.atan2(Q[1] - P[1], Q[0] - P[0]) + PI / 2; return .22 + .78 * alto * Math.pow(.5 + .5 * Math.cos(a - luz + giro), 1.25); };
          const la = cara(I, A), lb = cara(B, I), M = mez(I, O, .44);
          pinta([I, A, O], tono(YESO, la)); pinta([I, O, B], tono(YESO, lb));
          // el hueco del nicho: un arco apuntado que se abre hacia fuera
          const a1 = mez(A, O, .12), b1 = mez(B, O, .12), lado = (P, t) => mez(mez(P, M, t), I, .16), hueco = (X, l) => { c.beginPath(); c.moveTo(...M); c.quadraticCurveTo(...lado(X, .45), ...X); c.lineTo(...O); c.closePath(); const g = c.createLinearGradient(...M, ...O), t = j % 2 ? AZUL : SOMBRA; g.addColorStop(0, tono(t, l)); g.addColorStop(1, tono(t, l * .28)); c.fillStyle = g; c.fill(); };
          hueco(a1, .2 + .8 * lb); hueco(b1, .2 + .8 * la);
          c.strokeStyle = `rgb(255 226 160 / ${.25 + .5 * Math.max(la, lb)})`; c.lineWidth = .022; c.beginPath(); c.moveTo(...a1); c.quadraticCurveTo(...lado(a1, .45), ...M); c.quadraticCurveTo(...lado(b1, .45), ...b1); c.stroke();
          const p = mez(O, M, .42); pinta([O, mez(O, A, .4), p], tono(YESO, .2 + .5 * la)); pinta([O, p, mez(O, B, .4)], tono(YESO, .2 + .5 * lb));
          c.strokeStyle = 'rgb(20 12 4 / .55)'; c.lineWidth = .018; c.beginPath(); for (const P of [I, A, O, B]) c.lineTo(...P); c.closePath(); c.stroke();
        });
        c.restore();
      }
      const z = suave(tramo(k, .8, .96)); if (!z) return;   // en lo alto, una estrella de luz
      const g = c.createRadialGradient(0, 0, 0, 0, 0, 2.6); g.addColorStop(0, 'rgb(255 240 200 / .95)'); g.addColorStop(.25, 'rgb(255 222 150 / .45)'); g.addColorStop(1, 'rgb(255 222 150 / 0)'); c.globalAlpha = z; c.fillStyle = g; c.fillRect(-3, -3, 6, 6);
      c.fillStyle = '#fff6dc'; c.beginPath(); for (let i = 0; i < 32; i++) { const r = z * (i % 2 ? .3 : .52); c.lineTo(r * Math.cos(i * PI / 16), r * Math.sin(i * PI / 16)); } c.fill();
    },
  },
  });
}
