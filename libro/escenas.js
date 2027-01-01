// Las escenas del 2027-01-01 (docs/2027-01-01-escenas-nuevas-diseno.md): cada función prepara su figura en la parte fija y le da a la escena
// E.poner(i), lo que se ve en el párrafo i (-1: antes del primero), y, si hace falta, E.mover(k), cuánto se ha leído de él (0 a 1).
// Se carga antes que libro.js, que las llama y pone lo que usan ($, el, esc, quieto, abrirNombre…).
'use strict';
const NUEVAS = {
  // La lámina que se explica sola: el dibujo entero, fijo; cada párrafo enciende las partes de las que habla y acerca la vista a ellas.
  // d.partes[i] = {v: [[nombres de parte], …], z}: lo que se enciende, un paso detrás de otro según se lee; z, dónde mira: sin ella, a lo
  // encendido; «todos», a lo que se encenderá en todo el párrafo; «entera», a la lámina entera. Las partes las marca scripts/dibujar.py (data-p).
  lamina(E, fija, d, pie) {
    const marco = $('.marco', fija), svg = $('svg', marco), vb = svg.viewBox.baseVal, zoom = el('g', {class: 'zoom'});
    zoom.append(...svg.childNodes); svg.append(zoom); svg.classList.add('lam');
    fija.append(pie);
    const todas = $$('[data-p]', zoom), de = {};
    for (const p of todas) for (const n of p.dataset.p.split(';')) (de[n] ??= []).push(p);
    const caja = p => { if (p.dataset.caja) { const [x, y, w, h] = p.dataset.caja.split(' ').map(Number); return [x, y, x + w, y + h]; }
      const b = p.getBBox(); return b.width + b.height ? [b.x, b.y, b.x + b.width, b.y + b.height] : null; };
    function acercar(ps) {
      // donde una parte dice adónde acercarse (data-caja), eso manda sobre su contorno
      const con = ps.filter(p => p.dataset.caja), cs = (con.length ? con : ps).map(caja).filter(Boolean);
      if (!cs.length || !marco.clientWidth) { zoom.style.transform = ''; return; }
      const [x0, y0, x1, y1] = cs.reduce((a, b) => [Math.min(a[0], b[0]), Math.min(a[1], b[1]), Math.max(a[2], b[2]), Math.max(a[3], b[3])]);
      const e = Math.min(marco.clientWidth / vb.width, marco.clientHeight / vb.height), W = marco.clientWidth / e, H = marco.clientHeight / e;   // lo que se ve, en unidades del dibujo
      const s = Math.max(1, Math.min(d.max, W / (x1 - x0 + 40), H / (y1 - y0 + 40)));
      // centrada en la parte, sin enseñar más vacío del que hay con el dibujo entero
      const eje = (c, a, b, V) => { const o = (a + b) / 2, t = o - s * c, m = Math.max(0, (s * (b - a) - V) / 2); return Math.max(o - s * o - m, Math.min(o - s * o + m, t)); };
      const tx = eje((x0 + x1) / 2, vb.x, vb.x + vb.width, W), ty = eje((y0 + y1) / 2, vb.y, vb.y + vb.height, H);
      zoom.style.transform = s < 1.03 ? '' : `translate(${tx.toFixed(1)}px, ${ty.toFixed(1)}px) scale(${s.toFixed(3)})`;
    }
    let g = null, k0 = -1;
    const mira = () => acercar(!g || g.z === 'entera' ? [] : (g.z ? g.v.flat() : g.v[Math.max(k0, 0)]).flatMap(n => de[n]));
    const encender = ns => {
      const on = new Set(ns.flatMap(n => de[n]));
      svg.classList.toggle('foco', on.size > 0);
      todas.forEach(p => p.classList.toggle('on', on.has(p)));
      const pies = [...new Set([...on].map(p => p.dataset.pie).filter(Boolean))];
      pie.textContent = !ns.length ? d.pie : pies.length === 1 ? pies[0] : '';
      return [...on];
    };
    E.poner = i => {
      g = i < 0 ? {v: [[]]} : d.partes[i]; k0 = -1;
      E.mover(0);
    };
    E.mover = k => {
      const n = Math.min(g.v.length - 1, Math.floor(k * g.v.length));
      if (n !== k0) { k0 = n; encender(g.v[n]); mira(); }
    };
    addEventListener('resize', mira);
  },
};
