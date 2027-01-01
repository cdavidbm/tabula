// Las escenas del 2027-01-01 (docs/2027-01-01-escenas-nuevas-diseno.md): cada función prepara su figura en la parte fija y le da a la escena
// E.poner(i), lo que se ve en el párrafo i (-1: antes del primero), y, si hace falta, E.mover(k), cuánto se ha leído de él (0 a 1).
// Se carga antes que libro.js, que las llama y pone lo que usan ($, el, esc, quieto, abrirNombre…).
'use strict';
// Los contrarios (16 §2). Cada gesto dice, para la lectura k (0 a 1), dónde está cada Nombre, [x %, y %, tamaño, cuánto se ve en la luz, cuánto en la
// noche], y qué parte del escenario es de la luz (un clip-path). El gesto sale de lo que el párrafo dice de esa pareja.
const GESTOS = (() => {
  const va = (k, a, b) => a + (b - a) * k, seno = (k, f) => Math.sin(2 * Math.PI * (k + f));
  return {
    // la contracción sale siempre de una expansión: todo es luz, y la noche la va cerrando
    encoge: k => [[50, 84, 1, 0, k], [50, va(k, 46, 34), va(k, 1.5, .8), 1, 0], `circle(${va(k, 110, 29)}% at 50% ${va(k, 46, 33)}%)`],
    // el siervo baja, Dios está en lo alto
    separa: k => [[va(k, 27, 50), va(k, 50, 77), va(k, .75, 1.1), 1, 1], [va(k, 73, 50), va(k, 50, 25), va(k, .75, 1.1), 1, 1], 'inset(0 0 50% 0)'],
    // el que humilla es el mismo que ennoblece: un solo lugar, y la luz que pasa
    mismo: k => [[50, 50, 1.35, 1, 0], [50, 50, 1.35, 0, 1], `inset(0 0 0 ${va(k, 0, 100)}%)`],
    // cada vez que termina, comienza
    vuelve: k => [[50 + 24 * seno(k, 0), 50 - 27 * seno(k, .25), .95, 1, 1], [50 - 24 * seno(k, 0), 50 + 27 * seno(k, .25), .95, 1, 1], 'inset(0 0 50% 0)'],
    // la muerte es cambiar de casa: la noche se retira y los dos quedan en la luz
    muda: k => [[50, 30, 1.1, 1, 1], [50, 72, 1.1, 1, 1], `inset(0 0 ${va(k, 50, 0)}% 0)`],
    // solo se mueve el que va delante, y el otro queda detrás
    adelanta: k => [[va(k, 74, 26), 32, 1, 1, 1], [74, 70, 1, 1, 1], `inset(0 ${va(k, 0, 50)}% 0 0)`],
    // entre el primero y el último se manifiestan los demás
    abre: k => [[50, va(k, 36, 15), .95, 1, 1], [50, va(k, 64, 85), .95, 1, 1], `inset(${va(k, 50, 29)}% 0)`],
    // lo que está oculto para uno es claro para otro
    vela: k => [[50, 30, 1.1, 1, .07], [50, 70, 1.1, 1, .07], `circle(29% at 50% ${va(k, 24, 77)}%)`],
    // la misma lluvia daña a uno y beneficia a otro
    llueve: k => [[50, 27, 1, 1, 1], [50, 74, 1, 1, 1], `polygon(0 ${va(k, 100, 62)}%, 100% ${va(k, 62, 38)}%, 100% 100%, 0 100%)`],
  };
})();
// Lo que el lector toca: no sigue el texto.
const JUEGOS = {
  // La presencia de las presencias (15 §1.1; Fut. IV 322–326): una sala por Nombre, con su frase; se pasa de lado
  presencias(caja, d) {
    caja.innerHTML = `<div class="que">La presencia de las presencias: por qué se llama así, Nombre por Nombre</div><div class="tira"><div class="salas" tabindex="0">` + d.salas.map(([ns, frase], i) => `<article class="sala${ns.length > 1 ? ' dos' : ''}"><div class="arco">` +
      ns.map(([tr, voc, glosa]) => `<button type="button" class="nombre" data-tr="${esc(tr)}"><b lang="ar" dir="rtl">${voc}</b><i>${esc(tr)}</i><span>${esc(glosa)}</span></button>`).join('') +
      `</div><div class="frase">${frase}</div></article>`).join('') + `</div><div class="pasa"><button type="button" aria-label="La sala anterior">‹</button>` +
      `<span aria-live="polite"></span><button type="button" aria-label="La sala siguiente">›</button></div></div>`;
    const tira = $('.salas', caja), [atras, adelante] = $$('.pasa button', caja), cuenta = $('.pasa span', caja), n = d.salas.length;
    let i = -1;
    const mirar = () => {
      const j = Math.max(0, Math.min(n - 1, Math.round(tira.scrollLeft / tira.clientWidth)));
      if (j === i) return;
      i = j; cuenta.textContent = `${i + 1} de ${n}`; atras.disabled = !i; adelante.disabled = i === n - 1;
      $$('.sala', tira).forEach((s, k) => s.classList.toggle('dentro', k === i));
    };
    const ir = p => tira.scrollTo({left: (i + p) * tira.clientWidth, behavior: quieto ? 'auto' : 'smooth'});
    atras.onclick = () => ir(-1); adelante.onclick = () => ir(1);
    tira.addEventListener('scroll', mirar, {passive: true}); addEventListener('resize', mirar);
    tira.addEventListener('keydown', e => { const p = {ArrowLeft: -1, ArrowRight: 1}[e.key]; if (p) { e.preventDefault(); ir(p); } });
    mirar();
  },
  // La mano del lector (4 §4): un Nombre, letra por letra, sobre lo que ya estaba escrito cuando le llegó el turno; cada toque contesta
  // con la regla. Las reglas 2 y 3 están aquí; prueba_libro.py las pasa por los 99.
  traza(caja, d) {
    const t = DATOS.tablillas.noventa, L = t.lado, FLECHA = '↑↗→↘↓↙←↖', OCTAVO = ['un octavo', 'dos octavos', 'tres octavos', 'cuatro octavos', 'cinco octavos', 'seis octavos', 'siete octavos'];
    const RUMBO = [[-1, 0], [-1, 1], [0, 1], [1, 1], [1, 0], [1, -1], [0, -1], [-1, -1]];
    const fc = ([r, k]) => `${r + 1}·${L - k}`, num = ([r, k]) => (L - 1 - r) + L * (L - 1 - k), letra = ([r, k]) => [...t.grid[r]][k];
    const ar = l => `<b lang="ar" dir="rtl">${l}</b>`;
    caja.innerHTML = `<div class="que">A mano: toca la casilla donde va cada letra</div><div class="tablero"></div><div class="escribe" lang="ar" dir="rtl"></div>` +
      `<div class="dice" aria-live="polite"></div><div class="mandos"><button type="button">Enséñamela</button><button type="button">Otro Nombre</button></div>`;
    const tablero = $('.tablero', caja), escribe = $('.escribe', caja), dice = $('.dice', caja), [ensena, otro] = $$('.mandos button', caja);
    let fig, cam, tr, glosa, valor, paso, escritas, toca = 0;
    // las casillas que admiten la letra l desde la última, por el orden de la regla 3: los cruces, y luego las libres, en el sentido del reloj
    const opciones = (hechas, l) => {
      const v = d.valor[l] % 8, [r0, k0] = hechas.at(-1);
      const ve = [...RUMBO.keys()].map(i => { const [a, b] = RUMBO[(v + i) % 8], c = [r0 + a, k0 + b]; return {c, giro: i, ya: escritas.get(c.join())}; })
        .filter(o => o.c[0] >= 0 && o.c[1] >= 0 && o.c[0] < L && o.c[1] < L && !hechas.some(h => h.join() === o.c.join()) && (!o.ya || o.ya === l));
      return ve.filter(o => o.ya).concat(ve.filter(o => !o.ya));
    };
    const pide = () => {
      const l = letra(cam[paso]), v = d.valor[l];
      if (!paso) return `Vale ${valor}${valor > L * L - 1 ? `, que entre ${L * L} deja ${valor % (L * L)}` : ''}. Busca la casilla ${valor % (L * L)}: debajo de cada columna está su primer número, y la cuenta sube.`;
      return `Ahora la ${ar(l)}, que vale ${v}${v > 7 ? ` y entre ocho deja ${v % 8}` : ''}: pide ${FLECHA[v % 8]}.`;
    };
    const di = motivo => {
      escribe.innerHTML = cam.map((c, i) => `<span class="${i < paso ? 'ya' : i === paso ? 'va' : ''}">${letra(c)}</span>`).join('');
      dice.innerHTML = (motivo ? motivo + ' ' : '') + (paso < cam.length ? pide() : `Escrito: <button type="button" class="nombre" data-tr="${esc(tr)}">${esc(tr)}</button>, ${esc(glosa)}.`);
    };
    function porque(c) {   // por qué la casilla c sí, o por qué no
      const buena = c.join() === cam[paso].join(), l = letra(cam[paso]), n = num(c), ya = escritas.get(c.join());
      if (!paso) {
        const s = valor % (L * L), meta = num(cam[0]), salto = (meta - s + L * L) % (L * L);
        if (buena) return salto ? `Ahí: la ${n}. Ha dado un salto de ${salto}.` : `Ahí: es la ${n}, la ${fc(c)}.`;
        if ((n - s + L * L) % (L * L) < salto) return `Es la ${n}, y no sirve: ${ya && ya !== l ? `tiene ya una ${ar(ya)}` : 'desde ella el Nombre no cabe entero'}. Sigue la cuenta.`;
        return `Esa es la ${n}.`;
      }
      const ops = opciones(cam.slice(0, paso), l), i = ops.findIndex(o => o.c.join() === c.join()), meta = ops.findIndex(o => o.c.join() === cam[paso].join());
      if (buena) return (ops[meta].ya ? `Cruce: la ${fc(c)} ya tenía una ${ar(l)}.` : ops[meta].giro ? `La ${fc(c)}, con un giro de ${OCTAVO[ops[meta].giro - 1]}.` : `La ${fc(c)}, en su dirección.`) +
        (meta ? ` Antes probó la ${fc(ops[0].c)}, y desde ella no podía acabar.` : '');
      const [r0, k0] = cam[paso - 1];
      if (c.join() === cam[paso - 1].join()) return 'Ahí está ahora.';
      if (Math.max(Math.abs(c[0] - r0), Math.abs(c[1] - k0)) > 1) return 'Esa no es vecina de la última.';
      if (i < 0) return cam.slice(0, paso).some(h => h.join() === c.join()) ? 'Por esa ya pasó.' : `Esa tiene ya otra letra, una ${ar(ya)}.`;
      if (i < meta) return `${ops[i].ya ? 'Es un cruce' : 'Está libre'}, y el Nombre la probó; pero desde ella no puede acabar, y vuelve atrás (regla 4).`;
      return ops[meta].ya && !ops[i].ya ? `Está libre, pero hay una vecina que ya tiene la ${ar(l)}: el cruce va antes.` : 'Podría ser, pero en el sentido del reloj hay otra antes.';
    }
    function tocar(c) {
      if (paso >= cam.length) return;
      const motivo = porque(c);
      if (c.join() === cam[paso].join()) {
        if (paso) { const [x1, y1] = fig.c(...cam[paso - 1]), [x2, y2] = fig.c(...c); el('line', {x1, y1, x2, y2, class: 'tramo', 'stroke-width': 1.5}, fig.extra); }
        const e = fig.porC[c.join()]; e.style.display = ''; e.classList.add('en', 'lit'); escritas.set(c.join(), letra(c));
        $('.cuentas', fig.svg)?.remove();
        paso++; fig.svg.classList.add('foco');
        enfocar(fig, paso < cam.length ? [[c[0] - 1, c[1] - 1], [c[0] + 1, c[1] + 1]] : cam, 2.6);
        const vecina = ([r, k]) => Math.max(Math.abs(r - c[0]), Math.abs(k - c[1])) < 2;
        for (const [q, e_] of Object.entries(fig.porC)) e_.classList.toggle('en', vecina(q.split(',').map(Number)) || cam.slice(0, paso).some(h => h.join() === q));
        ensena.disabled = paso >= cam.length;
      }
      di(motivo);
    }
    function empezar(j) {
      const [n, v] = d.orden[j];
      tr = TR[n]; glosa = DATOS.nombres[tr][2]; valor = v; cam = t.nombres[n][0]; paso = 0;
      escritas = new Map(d.orden.slice(0, j).flatMap(([m]) => t.nombres[m][0].map(c => [c.join(), letra(c)])));
      fig = dibujar('noventa'); tablero.replaceChildren(fig.svg);
      fig.svg.classList.add('solo-letras'); $('.orla-b', fig.svg).style.display = 'none';
      for (const [q, e] of Object.entries(fig.porC)) e.style.display = escritas.has(q) ? '' : 'none';
      const g = el('g', {class: 'cuentas'}, fig.zoom);
      for (let k = 0; k < L; k++) { const [x, y] = fig.c(L - 1, k); el('text', {x, y: y + S, 'font-size': S * .46}, g).textContent = num([L - 1, k]); }
      fig.svg.addEventListener('click', e => {
        e.stopImmediatePropagation();
        const p = new DOMPoint(e.clientX, e.clientY).matrixTransform(fig.zoom.getScreenCTM().inverse()), k = Math.floor((p.x - fig.M) / S), r = Math.floor((p.y - fig.M) / S);
        if (r >= 0 && k >= 0 && r < L && k < L) tocar([r, k]);
      }, true);
      ensena.disabled = false;
      di(`<button type="button" class="nombre" data-tr="${esc(tr)}">${esc(tr)}</button>, ${esc(glosa)}.`);
    }
    ensena.onclick = () => tocar(cam[paso]);
    otro.onclick = () => { toca++; empezar(toca < d.primeros.length ? d.primeros[toca] : Math.floor(Math.random() * d.orden.length)); };
    caja.traza = {empezar, tocar, quedan: () => cam.slice(paso), opciones: () => paso && paso < cam.length ? opciones(cam.slice(0, paso), letra(cam[paso])).map(o => o.c.join()) : null};   // para prueba_libro.py
    empezar(d.primeros[0]);
  },
  // El azar, a mano (10 §4): las 196 letras en otro orden, y lo que se lee entonces de las tres palabras del 2 §6
  baraja(caja) {
    const t = DATOS.tablillas.noventa, L = t.lado, fig = dibujar('noventa'), suya = t.grid.flatMap(f => [...f]), nodos = Object.values(fig.porC);
    const PALABRAS = [['هو', 'huwa', '«Él»'], ['كن', 'kun', '«¡Sé!»'], ['كون', 'kawn', 'lo creado']], salen = [0, 0, 0];
    caja.innerHTML = `<div class="que">Las mismas 196 letras, en otro orden: ¿se leen las tres palabras del capítulo 2, §6?</div><div class="tablero"></div><div class="tanteo" aria-live="polite"></div>` +
      `<div class="mandos"><button type="button">Barajar</button><button type="button">Cien veces</button><button type="button">La tablilla</button></div>`;
    $('.tablero', caja).append(fig.svg); fig.svg.classList.add('solo-letras');
    fig.svg.addEventListener('click', e => e.stopImmediatePropagation(), true);
    let veces = 0, reloj;
    const leer = (g, p, cam = []) => {   // el primer camino que lee p en casillas vecinas, sin repetir
      if (cam.length === p.length) return cam;
      const [r0, k0] = cam.length ? [Math.floor(cam.at(-1) / L), cam.at(-1) % L] : [];
      for (let i = 0; i < g.length; i++) {
        if (g[i] !== p[cam.length] || cam.includes(i) || (cam.length && Math.max(Math.abs(Math.floor(i / L) - r0), Math.abs(i % L - k0)) > 1)) continue;
        const c = leer(g, p, cam.concat(i));
        if (c) return c;
      }
      return null;
    };
    const mezcla = () => { const o = suya.map((_, i) => i); for (let i = o.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [o[i], o[j]] = [o[j], o[i]]; } return o; };
    function pinta(orden, cuenta) {   // orden[i]: la letra de la tablilla que cae en la casilla i
      const g = orden.map(i => suya[i]), ls = PALABRAS.map(([p]) => leer(g, [...p]));
      if (cuenta) { veces++; ls.forEach((c, i) => salen[i] += !!c); }
      orden.forEach((de, a) => { nodos[de].style.transform = `translate(${(a % L - de % L) * S}px, ${(Math.floor(a / L) - Math.floor(de / L)) * S}px)`; nodos[de].classList.toggle('lit', ls.some(c => c?.includes(a))); nodos[de].classList.toggle('en', ls.some(c => c?.includes(a))); });
      fig.svg.classList.toggle('foco', ls.some(Boolean));
      fig.extra.replaceChildren(); clearTimeout(reloj);
      reloj = setTimeout(() => ls.forEach(c => c && el('polyline', {points: c.map(i => fig.c(Math.floor(i / L), i % L).join()).join(' '), class: 'tramo', fill: 'none', 'stroke-width': 1.5}, fig.extra)), quieto ? 0 : 900);
      $('.tanteo', caja).innerHTML = PALABRAS.map(([p, tr, glosa], i) => `<div><b lang="ar" dir="rtl">${p}</b> <span><i>${tr}</i>, ${glosa}</span><strong>${ls[i] ? 'se lee' : 'no se lee'}</strong>` +
        `<small>${veces ? `${salen[i]} de ${fmt(veces)}` : ''}</small></div>`).join('');
    }
    const [una, cien, vuelve] = $$('.mandos button', caja);
    una.onclick = () => pinta(mezcla(), true);
    cien.onclick = () => { for (let i = 0; i < 99; i++) { const o = mezcla(), g = o.map(j => suya[j]); veces++; PALABRAS.forEach(([p], j) => salen[j] += !!leer(g, [...p])); } pinta(mezcla(), true); };
    vuelve.onclick = () => pinta(suya.map((_, i) => i), false);
    vuelve.onclick();
  },
};
// Las letras que se escriben igual y solo cambian en los puntos: la palabra las trata como la misma letra, y el punto aparece o se va
const RASGO = {غ: 'ع', ج: 'ح', خ: 'ح', ذ: 'د', ز: 'ر', ش: 'س', ض: 'ص', ظ: 'ط'};
const NUEVAS = {
  // La palabra que se arma: sus letras, grandes y sueltas, se juntan, cambian de sitio o se van, de una forma a la siguiente, según se lee.
  // d.formas[i] = [[letras, rótulo], …]; una letra «(x)» no se escribe, y «+x» es la que se añade a la raíz
  palabra(E, fija, d, pie) {
    const caja = $('.palabra', fija), fila = document.createElement('div'), junta = document.createElement('div');
    fila.className = 'fila'; fila.lang = junta.lang = 'ar'; fila.dir = junta.dir = 'rtl'; junta.className = 'junta';
    caja.append(fila, junta); fija.append(pie);
    const vivas = new Map();
    const mover = (n, pasos, ms = 800) => { if (!quieto) return n.animate(pasos, {duration: ms, easing: 'cubic-bezier(.5,0,.2,1)'}); };
    function forma([todas, rotulo]) {
      const letras = todas.filter(t => t !== ',');
      const antes = new Map([...vivas].map(([k, n]) => [k, n.offsetLeft])), veces = {}, quedan = new Set();
      fila.style.setProperty('--n', Math.max(3, letras.length));
      const nodos = letras.map(t => {
        const l = t.replace(/[()+]/g, ''), r = RASGO[l] || l, k = r + (veces[r] = (veces[r] || 0) + 1);
        let n = vivas.get(k);
        if (!n) { n = document.createElement('b'); vivas.set(k, n); }
        if (n.dataset.l !== l) {
          const vieja = n.firstElementChild, s = document.createElement('span');
          s.textContent = n.dataset.l = l;
          if (vieja) { vieja.classList.add('vieja'); const a = mover(vieja, [{opacity: 1}, {opacity: 0}]); if (a) a.onfinish = () => vieja.remove(); else vieja.remove(); mover(s, [{opacity: 0}, {opacity: 1}]); }
          n.prepend(s);
        }
        n.className = t[0] === '(' ? 'callada' : t[0] === '+' ? 'puesta' : '';
        quedan.add(k);
        return n;
      });
      for (const [k, n] of vivas) if (!quedan.has(k)) { vivas.delete(k); n.remove(); }
      fila.replaceChildren(...nodos);
      for (const [k, n] of vivas) {
        if (antes.has(k)) mover(n, [{transform: `translateX(${antes.get(k) - n.offsetLeft}px)`}, {transform: 'none'}]);
        else mover(n, [{opacity: 0, transform: 'translateY(-24px)'}, {opacity: 1, transform: 'none'}]);
      }
      junta.textContent = letras.length > 1 && !todas.includes(',') ? letras.filter(t => t[0] !== '(').map(t => t.replace('+', '')).join('') : '';
      pie.textContent = rotulo;
    }
    let g = d.formas[0], j = -1;
    E.poner = i => { g = d.formas[Math.max(i, 0)]; j = -1; E.mover(0); };
    E.mover = k => { const n = Math.min(g.length - 1, Math.floor(k * g.length)); if (n !== j) { j = n; forma(g[n]); } };
  },
  // Quiénes hablan y qué contestan: una fila por voz, en su sitio de la línea (el año, o entre dos respuestas); cada párrafo enciende las suyas
  linea(E, fija, d, pie) {
    const caja = $('.linea', fija), x = v => 100 * (v - d.de) / (d.a - d.de), n = d.filas.length;
    caja.classList.toggle('postura', !!d.polos);
    caja.innerHTML = (d.polos ? `<div class="polos"><span>${d.polos[0]}</span><span>${d.polos[1]}</span></div>` : '') +
      `<div class="filas">${(d.marcas || []).map(m => `<i class="marca" style="left:${x(m).toFixed(1)}%"><span>${m}</span></i>`).join('')}` +
      d.filas.map(([quien, de, a, nota], i) => { const der = (x(de) + x(a)) / 2 > 52;
        return `<div class="fila-l${der ? ' der' : ''}" data-q="${esc(quien)}" style="top:${(100 * i / n).toFixed(2)}%;height:${(100 / n).toFixed(2)}%"><u style="left:${x(de).toFixed(1)}%;width:${(x(a) - x(de)).toFixed(1)}%"></u>` +
          `<span style="${der ? `right:${(100 - x(de)).toFixed(1)}%` : `left:${x(a).toFixed(1)}%`}"><b>${esc(quien)}</b>${d.polos ? '' : ` <small>${nota}</small>`}</span></div>`; }).join('') + '</div>';
    if (d.polos) fija.append(pie);
    E.poner = i => {
      const g = d.grupos[Math.max(i, 0)];
      $$('.fila-l', caja).forEach(f => f.classList.toggle('on', i < 0 || g.includes(f.dataset.q)));
      pie.innerHTML = i < 0 || g.length === n ? '' : d.filas.filter(f => g.includes(f[0])).map(f => `<b>${esc(f[0])}</b>: ${f[3]}`).join('<br>');
    };
  },
  // Cada uno Lo llama con su palabra, desde su sitio, y le contestan (18 §9; Fut. II 360)
  lenguas(E, fija, d, pie) {
    const caja = $('.lenguas', fija);
    fija.append(pie);
    let j = -1;
    E.poner = () => {};
    E.mover = k => {
      const n = Math.min(d.voces.length - 1, Math.floor(k * d.voces.length));
      if (n === j || j >= 0 && JSON.stringify(d.voces[n]) === JSON.stringify(d.voces[j])) return;
      j = n;
      const [vs, resp] = d.voces[n], uno = vs.length === 1;
      pie.textContent = uno ? '' : 'Las palabras, como las transcribe la traducción de las Futūḥāt (II 360); algunas son de lectura insegura';
      caja.innerHTML = vs.map(([quien, que], i) => {
        const a = (i / vs.length) * 2 * Math.PI - Math.PI / 2, x = uno ? 50 : 50 + 36 * Math.cos(a), y = uno ? 20 : 51 + 38 * Math.sin(a);
        return `<span class="llama" style="left:${x.toFixed(1)}%;top:${y.toFixed(1)}%;animation-delay:${i * 160}ms"><b>${esc(que)}</b><small>${esc(quien)}</small></span>`;
      }).join('') + `<span class="contesta" style="animation-delay:${vs.length * 160 + 500}ms">${esc(resp)}</span>`;
    };
    E.mover(0);
  },
  // El silencio (18 §10): los noventa y nueve se van callando según se lee, y queda la luz que tapaban
  callan(E, fija, d) {
    const caja = $('.callan', fija), N = d.nombres.length;
    caja.innerHTML = d.nombres.map(n => `<span lang="ar" dir="rtl">${n}</span>`).join('');
    const ns = $$('span', caja), turno = ns.map((_, i) => (i * 37) % N);   // salteados: 37 y 99 no tienen divisores comunes
    E.poner = i => E.mover(i < 0 ? 0 : 0);
    E.mover = k => { const c = Math.min(1, k * 1.1) * N; ns.forEach((n, i) => n.classList.toggle('calla', turno[i] < c)); caja.style.setProperty('--luz', Math.min(1, k * 1.1).toFixed(3)); };
  },
  // Los contrarios: dos capas iguales, la noche y la luz; la luz se recorta, y un Nombre cambia de color al pasar de una a otra
  contrarios(E, fija, d, pie) {
    const caja = $('.contra', fija), uno = (c, [tr, voc]) => `<span class="${c}" data-tr="${esc(tr)}"><b lang="ar" dir="rtl">${voc}</b><i>${esc(tr)}</i></span>`;
    fija.append(pie);
    let g = null;
    E.poner = i => {
      g = d.parejas[Math.max(i, 0)];
      const dos = uno('a', g.a) + uno('b', g.b);
      caja.dataset.gesto = g.gesto;
      caja.innerHTML = `<div class="noche">${dos}</div><div class="luz">${g.gesto === 'abre' ? `<p class="medio" lang="ar" dir="rtl" aria-hidden="true">${d.medio.join(' ')}</p>` : ''}${dos}</div>`;
      $('.luz', caja).setAttribute('aria-hidden', 'true');
      pie.textContent = `${g.a[0]}, ${g.a[2]} · ${g.b[0]}, ${g.b[2]}`;
      E.mover(0);
    };
    E.mover = k => {
      if (quieto) k = k < .5 ? 0 : 1;   // los dos extremos, sin lo de en medio
      const [a, b, luz] = GESTOS[g.gesto](k);
      $('.luz', caja).style.clipPath = luz;
      for (const [c, [x, y, s, enLuz, enNoche]] of [['a', a], ['b', b]])
        for (const [capa, o] of [['luz', enLuz], ['noche', enNoche]]) {
          const n = $(`.${capa} > .${c}`, caja);
          n.style.transform = `translate(-50%, -50%) scale(${s.toFixed(3)})`; n.style.left = x + '%'; n.style.top = y + '%'; n.style.opacity = o;
        }
    };
  },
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
