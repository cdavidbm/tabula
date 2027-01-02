# Prueba de arte/libro/ en Chrome sin cabeza: cada página carga sin errores de consola; cada escena dibuja su figura y
# cambia al bajar; las notas y los Nombres abren su ficha y las marcas [E]…[X] no se ven; el tema cambia; la voz (con una síntesis simulada:
# el Chrome sin cabeza no tiene voces) recorre el texto sin leer el árabe ni las marcas y mueve las escenas.
# Uso: python3 arte/prueba_libro.py [página …]   (sin argumentos, todas; QUIETO=1: con movimiento reducido)
import os, re, subprocess, sys, tempfile, time

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from prueba_datos import libre   # noqa: E402

SONDA = """<!DOCTYPE html><html><head><meta charset="utf-8"></head><body>
<iframe id="f" src="libro/PAGINA.html" width="390" height="844"></iframe><pre id="o"></pre>
<script>
const f = document.getElementById('f'), out = [], espera = ms => new Promise(r => setTimeout(r, ms));
f.addEventListener('load', async () => {
  const W = f.contentWindow, D = W.document, errores = [];
  W.addEventListener('error', e => errores.push(e.message));
  const vz = D.getElementById('voz');   // sin texto que leer, el botón de la voz no se ve
  if (vz && vz.hidden && W.getComputedStyle(vz).display !== 'none') errores.push('la voz se ve sin texto');
  try {
    const escenas = [...D.querySelectorAll('.escena[data-tipo]')];
    let dibujadas = 0, cambian = 0; const quietas = [];
    for (const e of escenas) {
      if (e.classList.contains('cita')) { dibujadas++; cambian++; continue; }
      const fija = e.querySelector('.fija');
      // como un lector: primero se llega a la escena (se prepara en su estado inicial), luego se baja hasta su último párrafo
      W.scrollTo(0, e.getBoundingClientRect().top + W.scrollY - 300); W.libroEscenas();
      await espera(700);
      if (fija.querySelector('svg.tab, svg.lam, .grande, .letra-grande, .contra b, .palabra b, .fila-l, .contesta, .callan span')) dibujadas++;
      const antes = fija.innerHTML.length + '|' + fija.textContent;
      const pasos = e.querySelectorAll('.paso');
      if (!pasos.length) { cambian++; continue; }
      const ult = pasos[pasos.length - 1].querySelector('p');
      W.scrollTo(0, ult.getBoundingClientRect().top + W.scrollY - 200); W.libroEscenas();
      await espera(1600);
      const g = fija.querySelector('.zoom'), despues = fija.innerHTML.length + '|' + fija.textContent;
      const sola = e.dataset.tipo === 'cifras' && pasos.length === 1 && W.matchMedia('(prefers-reduced-motion: reduce)').matches;   // sin movimiento, ya está en su cifra final
      if (despues !== antes || sola || (g && g.style.transform)) cambian++; else quietas.push(e.dataset.tipo + '@' + Math.round(ult.getBoundingClientRect().top));
    }
    out.push(`escenas=${escenas.length} dibujadas=${dibujadas} cambian=${cambian}` + (quietas.length ? ` quietas=${quietas.join(',')}` : ''));
    // las láminas que se explican solas: en cada párrafo, encendidas las partes que pide (todas, al acabar una cascada) y ninguna más
    const lams = escenas.filter(e => e.dataset.tipo === 'lamina'), mal_ = [];
    for (const e of lams) {
      const ds = JSON.parse(e.querySelector('script.datos').textContent).partes, ps = [...e.querySelectorAll('.paso p')];
      for (let i = 0; i < ps.length; i++) {
        const fin = ps[i].getBoundingClientRect().bottom - W.innerHeight * .74;   // al final de su lectura
        W.scrollTo(0, fin + W.scrollY); W.libroEscenas(); await espera(30);
        const on = [...e.querySelectorAll('.zoom [data-p].on')], pide = ds[i].v.at(-1), nombres = new Set(on.flatMap(p => p.dataset.p.split(';')));
        if (!pide.every(n => nombres.has(n)) || !on.every(p => p.dataset.p.split(';').some(n => pide.includes(n)))) mal_.push(`${lams.indexOf(e)}.${i}`);
      }
    }
    if (lams.length) out.push(`lamina=${mal_.length ? 'MAL ' + mal_.join(',') : 'bien'} (${lams.length})`);
    // las otras que se mueven con la lectura: al acabar cada párrafo, lo que pide su grupo
    const ACABA = {
      contrarios: (e, d, i) => [...e.querySelectorAll('.noche > span')].map(x => x.dataset.tr).join() === [d.parejas[i].a[0], d.parejas[i].b[0]].join(),
      palabra: (e, d, i) => [...e.querySelectorAll('.fila b')].map(b => b.dataset.l).join('') === d.formas[i].at(-1)[0].join('').replace(/[(),+]/g, '') && e.querySelector('.pie-fig').textContent === d.formas[i].at(-1)[1],
      linea: (e, d, i) => [...e.querySelectorAll('.fila-l.on')].map(x => x.dataset.q).sort().join() === [...d.grupos[i]].sort().join(),
      lenguas: (e, d) => e.querySelectorAll('.llama').length === d.voces.at(-1)[0].length && e.querySelector('.contesta').textContent === d.voces.at(-1)[1],
      callan: e => !e.querySelector('.callan span:not(.calla)'),
    };
    for (const [tipo, bien] of Object.entries(ACABA)) {
      const es = escenas.filter(e => e.dataset.tipo === tipo), malas = [];
      for (const e of es) {
        const d = JSON.parse(e.querySelector('script.datos').textContent), ps = [...e.querySelectorAll('.paso p')];
        for (let i = 0; i < ps.length; i++) {
          W.scrollTo(0, ps[i].getBoundingClientRect().bottom - W.innerHeight * .74 + W.scrollY); W.libroEscenas(); await espera(30);
          if (!bien(e, d, i)) malas.push(`${es.indexOf(e)}.${i}`);
        }
      }
      if (es.length) out.push(`${tipo}=${malas.length ? 'MAL ' + malas.join(',') : 'bien'} (${es.length})`);
    }
    // los juegos: lo que toca el lector
    for (const j of D.querySelectorAll('.juego')) {
      const caja = j.querySelector('.caja'), tipo = j.dataset.juego, d = JSON.parse(j.querySelector('script.datos').textContent), fallos = [];
      if (tipo === 'presencias') {
        const tira = caja.querySelector('.salas'); tira.style.scrollBehavior = 'auto';   // sin ventana, Chrome no siempre avisa del desplazamiento: se avisa aquí
        W.scrollTo(0, j.getBoundingClientRect().top + W.scrollY - 70);
        for (const k of [1, d.salas.length - 1]) { tira.scrollLeft = k * tira.clientWidth; await espera(200); tira.dispatchEvent(new W.Event('scroll')); if (!caja.querySelector('.pasa span').textContent.startsWith(k + 1 + ' de ')) fallos.push('sala ' + k); }
        if (!caja.querySelectorAll('.pasa button')[1].disabled) fallos.push('la última');
      } else if (tipo === 'traza') {   // las reglas de escenas.js llevan a los 99 por su camino, y lo que se contesta en el ejemplo del texto
        const g = caja.traza, dice = () => caja.querySelector('.dice').textContent;
        d.orden.forEach((_, n) => { g.empezar(n); while (g.quedan().length) { const ops = g.opciones(); if (ops && !ops.includes(g.quedan()[0].join())) { fallos.push('Nombre ' + n); break; } g.tocar(g.quedan()[0]); } if (!/Escrito/.test(dice())) fallos.push('sin acabar ' + n); });
        g.empezar(d.primeros[0]);
        for (const [c, debe] of [[[0, 0], 'Esa es la 195'], [[8, 3], 'es la 145, la 9·11'], [[9, 2], 'el cruce va antes'], [[9, 3], 'Cruce: la 10·11'], [[10, 4], 'vuelve atrás'], [[9, 2], 'giro de cuatro octavos'], [[8, 3], 'Por esa ya pasó'], [[8, 2], 'en su dirección'], [[9, 1], 'giro de tres octavos']]) { g.tocar(c); if (!dice().includes(debe)) fallos.push(`«${debe}»: ${dice()}`); }
      } else if (tipo === 'baraja') {   // las cuentas del 2 §6: huwa, cuatro de cada cinco; kun, tres de cada cinco; kawn, una de cada tres
        const cien = caja.querySelectorAll('.mandos button')[1]; for (let i = 0; i < 10; i++) cien.click();
        const q = [...caja.querySelectorAll('.tanteo small')].map(x => parseInt(x.textContent) / 1000);
        [.8, .6, .333].forEach((m, i) => { if (!(Math.abs(q[i] - m) < .07)) fallos.push(`${q[i]} por ${m}`); });
      }
      out.push(`juego_${tipo}=${fallos.length ? 'MAL ' + fallos.slice(0, 4).join('; ') : 'bien'}`);
    }
    // la escena de las letras: en cada tarjeta, la letra grande es la de su párrafo; ninguna ficha con huecos; tarjetas opacas
    const el_ = D.querySelector('.escena[data-tipo="letras"]');
    if (el_) {
      const ps_ = [...el_.querySelectorAll('.paso p')], fija = el_.querySelector('.fija');
      let n = 0, vacios = 0, opaca = 'bien';
      for (const q of ps_) {
        W.scrollTo(0, q.getBoundingClientRect().top + W.scrollY - W.innerHeight * .4); W.libroEscenas();
        await espera(80);
        const l = (q.textContent.match(/\\(([\u0600-\u06FF])/) || [])[1], g = fija.querySelector('.letra-grande');
        if (g && l && g.textContent.trim() === l) n++;
        if (/undefined|NaN|null/.test(fija.textContent)) vacios++;
        const m = W.getComputedStyle(q).backgroundColor.match(/rgba?\\(([^)]+)\\)/), a = m ? +(m[1].split(',')[3] ?? 1) : 0;
        if (a < 1) opaca = 'MAL';
      }
      out.push(`letras=${n}/${ps_.length} vacios=${vacios} opaca=${opaca}`);
      // el enlace a la ficha de la letra, el final de cada tarjeta: lleva a la de esa letra, y la voz no lo lee
      const abc = JSON.parse((await (await fetch('datos.js')).text()).match(/^const TABLILLAS = (.*);$/m)[1]).noventa.lecturas[0].items;
      const malos = ps_.filter(q => {
        const a = q.querySelector('a.ficha-letra'), j = a && (a.getAttribute('href').match(/^\.\.\/tablilla\.html\?l=0\.(\d+)$/) || [])[1];
        return !j || abc[j].letra !== q.textContent.match(/\(([\u0600-\u06FF])/)[1] || /ficha/.test(W.eval('Voz').frases(q).pop().dicho);
      });
      out.push(`fichas_letra=${malos.length ? 'MAL ' + malos.length : 'bien'}`);
      // el fondo: sobre una letra de fuego (no la hamza), el bucle anda y el canvas pinta; pasada la escena, se para.
      // (el coste por fotograma no se puede medir aquí: con el tiempo virtual los relojes no avanzan; lo mide
      // investigacion/libro_web/medir_fondo.py en tiempo real)
      const dd = JSON.parse(el_.querySelector('script.datos').textContent);
      const j = dd.letras.findIndex(x => x.fut.length === 1 && x.fut[0] === 'fuego' && x.l !== 'ء');
      W.scrollTo(0, ps_[j].getBoundingClientRect().top + W.scrollY - W.innerHeight * .4); W.libroEscenas(); await espera(300);
      const cv = el_.querySelector('canvas.fondo'), px = cv.getContext('2d').getImageData(0, 0, cv.width, cv.height).data;
      let pintados = 0; for (let k = 3; k < px.length; k += 28) if (px[k] > 8) pintados++;
      const anda = W.libroLetras.estado().animando;
      W.scrollTo(0, el_.getBoundingClientRect().bottom + W.scrollY + W.innerHeight * 1.5); W.libroEscenas(); await espera(100);
      const parado = !W.libroLetras.estado().animando;
      // las partículas que se van, se van: del umbral (estrellas) a una letra de agua no queda ninguna estrella; con
      // movimiento reducido, de una letra de fuego a una de agua no queda ninguna chispa: sobre el agua, solo agua
      const ja = dd.letras.findIndex(x => x.fut.length === 1 && x.fut[0] === 'agua'), quieto_ = W.matchMedia('(prefers-reduced-motion: reduce)').matches;
      const ir_ = y => { W.scrollTo(0, y); W.libroEscenas(); };
      ir_(el_.querySelector('.umbral.entrada').getBoundingClientRect().bottom + W.scrollY - W.innerHeight * .3);
      if (!quieto_) W.libroLetras.medir(30);
      ir_(ps_[j].getBoundingClientRect().top + W.scrollY - W.innerHeight * .4);
      ir_(ps_[ja].getBoundingClientRect().top + W.scrollY - W.innerHeight * .4);
      if (!quieto_) W.libroLetras.medir(90);   // un segundo y medio
      const quedan = W.libroLetras.cuenta ? W.libroLetras.cuenta() : {noche: -1, fuego: -1}, limpio = quedan.agua > 0 && Object.keys(quedan).every(k => k === 'agua');
      out.push(`se_van=${limpio ? 'bien' : 'MAL'} (${JSON.stringify(quedan)})`);
      // en una pantalla baja (un móvil pequeño, uno apaisado), al cambiar de letra la tarjeta asoma bajo el escenario
      // (40 px al menos) o está a su lado
      const asoma = async (w, h) => {
        const fr = document.createElement('iframe'); fr.width = w; fr.height = h; document.body.append(fr);
        await new Promise(r => { fr.onload = r; fr.src = 'libro/02.html'; }); await espera(400);
        const W2 = fr.contentWindow, e2 = fr.contentDocument.querySelector('.escena[data-tipo=letras]'), q = e2.querySelectorAll('.paso p')[5];
        const lim2 = h * (w >= 1000 ? .62 : .74);
        W2.scrollTo(0, q.getBoundingClientRect().top + W2.scrollY - lim2 + 2); W2.libroEscenas();
        const fb = e2.querySelector('.fija').getBoundingClientRect(), qb = q.getBoundingClientRect();
        const aLado = fb.right <= qb.left + 1 || fb.left >= qb.right - 1, ok = aLado || fb.bottom <= qb.top - 40;
        fr.remove();
        return ok ? '' : `${w}x${h}:${Math.round(qb.top - fb.bottom)}`;
      };
      const tapadas = [await asoma(375, 548), await asoma(844, 360), await asoma(390, 844)].filter(Boolean);
      out.push(`asoma=${tapadas.length ? 'MAL ' + tapadas.join(',') : 'bien'}`);
      // la noche (tema claro): papel antes del umbral de entrada, noche en la escena, papel pasado el de salida; a media
      // luz, el texto se lee (contraste ≥ 4); entrar de golpe a la tarjeta 20 la da ya de noche y con su letra; cambiar el
      // tema dentro no aclara el escenario
      // cualquier color css (Chrome da las mezclas en oklab) a rgb, por un canvas de un píxel
      const cx_ = D.createElement('canvas').getContext('2d', {willReadFrequently: true});
      const rgb = c => { cx_.clearRect(0, 0, 1, 1); cx_.fillStyle = '#000'; cx_.fillStyle = c; cx_.fillRect(0, 0, 1, 1); return [...cx_.getImageData(0, 0, 1, 1).data].slice(0, 3); };
      const lum = c => { const v = rgb(c).map(x => { x /= 255; return x <= .03928 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4; });
        return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]; };
      const fondoLum = () => lum(W.getComputedStyle(D.body).backgroundColor);
      // las transiciones del tema no avanzan con el tiempo virtual: se terminan antes de medir
      const ir = y => { W.scrollTo(0, y); W.libroEscenas(); D.getAnimations().forEach(a => { try { a.finish(); } catch (x) {} }); };
      const top_ = el_.getBoundingClientRect().top + W.scrollY, bot_ = el_.getBoundingClientRect().bottom + W.scrollY;
      if (D.documentElement.dataset.tema === 'oscuro') D.getElementById('tema').click();
      ir(top_ - W.innerHeight * 1.5); const antes = fondoLum();
      ir(ps_[14].getBoundingClientRect().top + W.scrollY - W.innerHeight * .4); const dentro = fondoLum();
      D.getElementById('tema').click(); const osc = fondoLum(); D.getElementById('tema').click(); const cla = fondoLum();
      ir(bot_ + 10); const despues = fondoLum();
      let lo = top_ - W.innerHeight * 1.5, hi = top_ + W.innerHeight;   // el punto de media noche, por bisección
      for (let k = 0; k < 24; k++) { const m = (lo + hi) / 2; ir(m); if (W.libroLetras.estado().noche < .5) lo = m; else hi = m; }
      ir(hi); const a_ = lum(W.getComputedStyle(D.getElementById('texto')).color), b_ = fondoLum(), contraste = (Math.max(a_, b_) + .05) / (Math.min(a_, b_) + .05);
      ir(0); ir(ps_[20].getBoundingClientRect().top + W.scrollY - W.innerHeight * .4);
      const golpe = W.libroLetras.estado(), bienGolpe = golpe.noche > .95 && golpe.letra === dd.letras[20].l;
      const bienNoche = antes > .6 && dentro < .1 && osc < .1 && cla < .1 && despues > .6 && contraste >= 4 && bienGolpe;
      out.push(`noche=${bienNoche ? 'bien' : 'MAL'} (antes=${antes.toFixed(2)} dentro=${dentro.toFixed(3)} tema=${osc.toFixed(3)},${cla.toFixed(3)} despues=${despues.toFixed(2)} contraste=${contraste.toFixed(1)} golpe=${bienGolpe})`);
      const reducido = W.matchMedia('(prefers-reduced-motion: reduce)').matches;   // entonces, un solo cuadro quieto
      out.push(`fondo=${(reducido ? !anda : anda) && pintados > 20 && parado ? 'bien' : 'MAL'} (anda=${anda} pinta=${pintados} parado=${parado}${reducido ? ' reducido' : ''})`);
    }
    // las láminas: todas vivas (dibujadas con los datos, ninguna imagen del PDF), y una casilla tocada abre su ficha
    const vivas = [...D.querySelectorAll('figure.viva-fig')], estaticas = D.querySelectorAll('figure.lamina:not(.viva-fig)').length;
    const vacias = vivas.filter(v => !v.querySelector('.viva svg.tab, .viva .sello-b, .viva.figura svg text')).length;
    let casilla = 'sin';
    const tv = vivas.map(v => v.querySelector('.viva svg.tab')).find(Boolean);
    if (tv) {
      const cam = tv.querySelector('.camino:not(.fuera)'), z = tv.querySelector('.zoom');
      const [x, y] = cam.getAttribute('points').split(' ')[0].split(',').map(Number);
      const p = new DOMPoint(x, y).matrixTransform(z.getScreenCTM());
      tv.dispatchEvent(new W.MouseEvent('click', {bubbles: true, clientX: p.x, clientY: p.y}));
      const h = D.getElementById('hoja');
      casilla = !h.hidden && h.querySelector('h3') ? 'bien' : 'MAL'; if (!h.hidden) h.querySelector('.cerrar').click();
    }
    if (vivas.length || estaticas) out.push(`laminas=${vivas.length} casilla=${casilla}` + (estaticas || vacias ? ` estaticas=${estaticas} vacias=${vacias} MAL` : ''));
    const abre = sel => { const b = D.querySelector(sel); if (!b) return 'sin'; b.dispatchEvent(new W.MouseEvent('click', {bubbles: true})); const h = D.getElementById('hoja');
      const ok = !h.hidden && h.textContent.trim().length > 8; h.querySelector('.cerrar').click(); return ok ? 'bien' : 'MAL'; };
    out.push(`nota=${abre('button.nota')} marca=${D.querySelector('button.marca') || /\\[[EDPOX]\\]/.test(D.body.innerText) ? 'MAL' : 'invisible'} nombre=${abre('button.nombre')} figura=${abre('.figura .nombre')} indice=${abre('button.ind')}`);
    // el índice con secciones: los 18 capítulos con su flecha; en el ☰, el capítulo de la página desplegado; otro se
    // despliega y su primera sección lleva a NN.html#s1; en la portada, la lista de capítulos también
    {
      const pag = W.location.pathname.split('/').pop().replace('.html', ''), bi = D.querySelector('button.ind');
      let ok = !!bi;
      if (bi) {
        bi.click(); const h = D.getElementById('hoja'), bs = [...h.querySelectorAll('button.desplegar')];
        const act = h.querySelector('li.actual'), ba = act && act.querySelector('button.desplegar');
        const actOk = !ba || (ba.getAttribute('aria-expanded') === 'true' && !act.querySelector('ol.secciones').hidden);
        const otro = bs.find(b => b.getAttribute('aria-expanded') === 'false');
        otro?.click();
        const ol = otro?.closest('li').querySelector('ol.secciones');
        const otroOk = !!ol && !ol.hidden && otro.getAttribute('aria-expanded') === 'true' && /\\d\\d\\.html#s1$/.test(ol.querySelector('a')?.getAttribute('href') || '');
        ok = bs.length === 18 && actOk && otroOk;
        h.querySelector('.cerrar').click();
        // al abrir el ☰, el capítulo de la página queda a la vista (en la mitad de arriba de la hoja); tocar una de sus
        // secciones, que está en la misma página, cierra la hoja
        if (ba) {
          bi.click();
          const a2 = h.querySelector('li.actual'), r = a2.getBoundingClientRect(), hr = h.getBoundingClientRect();
          const visto = r.top >= hr.top && r.top <= hr.top + h.clientHeight * .5;
          a2.querySelector('ol.secciones a').click(); await espera(50);
          const cierra = h.hidden;
          if (!h.hidden) h.querySelector('.cerrar').click();
          ok = ok && visto && cierra;
          if (!visto || !cierra) out.push(`indice_actual=MAL (visto=${visto} cierra=${cierra})`);
        }
      }
      if (pag === 'index') ok = ok && D.querySelectorAll('main ol.capitulos button.desplegar').length === 18;
      out.push(`secciones=${ok ? 'bien' : 'MAL'}`);
      // la portada del libro: sin «Empezar a leer»; la tablilla, el botón destacado; abajo, «Desliza»
      if (pag === 'index') {
        const empezar = [...D.querySelectorAll('a')].some(a => /Empezar a leer/.test(a.textContent));
        const tab = D.querySelector('.botones a[href="../tablilla.html"]'), desliza = D.querySelector('header.tapa-libro .baja');
        out.push(`portada=${!empezar && tab?.classList.contains('destacado') && /Desliza/.test(desliza?.textContent || '') ? 'bien' : 'MAL'}`);
      }
    }
    // la ficha entera de un Nombre (fichas.json): su sello y su significado
    const bn = D.querySelector('button.nombre');
    if (bn) {
      bn.click(); await espera(1500);
      // los de la extensión no tienen camino: su ficha lo dice, sin sello
      const h = D.getElementById('hoja'), ok = (h.querySelector('.sello svg') || /no está en la tablilla/.test(h.querySelector('.ficha-n').textContent))
        && h.querySelector('.ficha-n').textContent.length > 100;
      out.push(`ficha=${ok ? 'bien' : 'MAL'}`);
      // sus lecturas de la tablilla (2026-12-27): cada una, un enlace a su entrada en la de los 99
      out.push(`lecturas=${h.querySelector('.ficha-n a[href^="../tablilla.html?t=noventa&l="]') ? 'bien' : 'MAL'}`);
      // de una ficha a otra (un Nombre que se cruza o cercano), y ← vuelve a la primera
      const t1 = h.querySelector('h3').textContent, otro = h.querySelector('.ficha-n button.nombre'), at = h.querySelector('.atras');
      if (otro) {
        otro.click(); await espera(100);
        const pasa = !at.hidden && h.querySelector('h3').textContent !== t1;
        at.click(); await espera(100);
        out.push(`atras=${pasa && h.querySelector('h3').textContent === t1 && at.hidden ? 'bien' : 'MAL'}`);
      }
      h.querySelector('.cerrar').click();
    }
    // los adornos (2027-01-01): avanzan y se deshacen con la lectura, no dicen nada a quien escucha, no ensanchan la página
    const ads = [...D.querySelectorAll('.pausa, .adorno')];
    if (ads.length || D.body.dataset.fondo) {
      const A = W.eval('ADORNO'), mal = [], va = y => { W.scrollTo({top: y, behavior: 'instant'}); W.libroEscenas(); A.mover(); }, sin = W.matchMedia('(prefers-reduced-motion: reduce)').matches;
      await espera(500);   // que se midan
      for (const e of ads) {
        const y = e.getBoundingClientRect().top + W.scrollY, ks = [];
        for (const f of [-.9, .05, .9]) { va(y + (f < .9 ? f * W.innerHeight : e.offsetHeight * .7 - W.innerHeight * .3)); ks.push(+e.dataset.k); }
        va(y - .9 * W.innerHeight); const vuelve = +e.dataset.k;
        const cv = e.querySelector('canvas'), q = e.dataset.tipo || 'pausa';
        if (sin ? ks.some(k => k !== 1) : !(ks[0] < .2 && ks[0] < ks[1] && ks[1] <= ks[2] && ks[2] === 1 && vuelve === ks[0])) mal.push(q + ':' + ks + ',' + vuelve);
        va(y); if (!cv.width || !cv.getContext('2d').getImageData(0, 0, cv.width, cv.height).data.some(v => v)) mal.push(q + ':en blanco');
        if (e.getAttribute('aria-hidden') !== 'true' || e.textContent.trim()) mal.push(q + ':se lee');
      }
      if (D.body.dataset.fondo && !(D.querySelector('.tejido[aria-hidden=true] canvas') && W.getComputedStyle(D.querySelector('.tejido')).pointerEvents === 'none')) mal.push('fondo');
      if (D.body.dataset.fondo) {   // en alguna de doce alturas, el fondo ha pintado algo
        let pinta = false; for (let i = 1; i < 12 && !pinta; i++) { va(D.body.scrollHeight * i / 12); pinta = [...D.querySelectorAll('.tejido canvas')].some(cv => cv.width && cv.getContext('2d').getImageData(0, 0, cv.width, cv.height).data.some(v => v)); }
        if (!pinta) mal.push('fondo:en blanco');
      }
      if (D.documentElement.scrollWidth > W.innerWidth) mal.push('ancho');
      out.push(`adornos=${mal.length ? 'MAL[' + mal + ']' : 'bien'}`);
    }
    const t0 = D.documentElement.dataset.tema; D.getElementById('tema').click();
    out.push(`tema=${D.documentElement.dataset.tema !== t0 ? 'bien' : 'MAL'}`); D.getElementById('tema').click();
    // la voz, con una síntesis simulada que «dice» cada frase en 5 ms
    if (D.getElementById('voz') && !D.getElementById('voz').hidden) {
      const dichas = [];
      W.speechSynthesis.getVoices = () => []; W.speechSynthesis.cancel = () => {};
      W.speechSynthesis.speak = u => { dichas.push(u.text); setTimeout(() => u.onend && u.onend(), 5); };
      W.scrollTo(0, 0); await espera(200);
      D.getElementById('voz').click();
      await espera(5000);
      const arabe = dichas.some(t => /[\\u0600-\\u06FF]/.test(t)), marcas = dichas.some(t => /\\[[EDPOX]\\]/.test(t));
      // una cita de aleya se dice entera («7, 180»), nunca partida en «7:» y «180»; el pie de la figura no se lee
      const partida = dichas.some((t, i) => /\\d:$/.test(t) && /^\\d/.test(dichas[i + 1] || '') || /^(º|os )/.test(t) || /(^|\\s)(n|cap|p|pp)\\.$/.test(t)), pie = dichas.some(t => / · · /.test(t));
      out.push(`voz=${dichas.length} arabe=${arabe} marcas=${marcas} partida=${partida} pie=${pie}`);
      // leyendo una tarjeta de escena, la tarjeta queda por debajo de la figura fija
      const paso = D.querySelector('.escena[data-tipo] .paso p');
      if (paso) {
        const us = [...D.querySelectorAll('#texto h2, #texto h3, #texto p, #texto li')];
        W.scrollBy = o => W.scrollTo(0, W.scrollY + o.top);   // sin el desplazamiento suave
        W.scrollTo(0, paso.getBoundingClientRect().top + W.scrollY - 60); await espera(300);
        D.querySelector('.repro [data-r=mas]').click(); D.querySelector('.repro [data-r=aqui]').click();
        await espera(400);
        const leida = D.querySelector('.voz-actual');
        if (leida && leida.closest('.paso')) {
          W.speechSynthesis.speak = () => {};
          const fija = leida.closest('.escena').querySelector('.fija');
          W.document.querySelector('.repro [data-r=etq]').click(); await espera(1200);
          out.push(`tapada=${leida.getBoundingClientRect().top < fija.getBoundingClientRect().bottom - 2}`);
        }
      }
      // la voz de una ficha (2026-12-30): al empezar, el capítulo queda en pausa; al cerrar la hoja, se calla
      if (bn) {
        dichas.length = 0;
        let ms = 1e6;   // el capítulo no acaba mientras tanto: hay apéndices de cuatro frases
        W.speechSynthesis.speak = u => { dichas.push(u.text); setTimeout(() => u.onend && u.onend(), ms); };
        const h = D.getElementById('hoja'), pp = D.querySelector('.repro [data-r=pp]');
        if (D.getElementById('voz').getAttribute('aria-pressed') !== 'true') { W.scrollTo(0, 0); D.getElementById('voz').click(); }
        else if (pp.getAttribute('aria-label') === 'Seguir') pp.click();
        bn.click(); await espera(400);
        const v = h.querySelector('.voz'), antes = pp.getAttribute('aria-label');
        dichas.length = 0; ms = 40;
        v?.querySelector('path').dispatchEvent(new W.MouseEvent('click', {bubbles: true}));   // donde toca el dedo: en el dibujo, no en el botón
        await espera(300);
        const lee = !h.hidden && v?.getAttribute('aria-pressed') === 'true' && dichas.length > 1 && !dichas.some(t => /tablilla|ficha/.test(t)), cede = antes === 'Pausa' && pp.getAttribute('aria-label') === 'Seguir';
        h.querySelector('.cerrar').click(); await espera(100);
        const n = dichas.length; await espera(300);
        D.getElementById('ind')?.click(); await espera(50);
        const indice = !v || v.hidden; h.querySelector('.cerrar').click();   // el índice no se lee
        out.push(`voz_ficha=${lee && cede && dichas.length === n && v.getAttribute('aria-pressed') === 'false' && indice ? 'bien' : `MAL[lee=${lee} cede=${cede} calla=${dichas.length === n} indice=${indice} ${dichas.slice(0, 3)}]`}`);
      }
      W.document.querySelector('.repro [data-r=fin]').click();
    } else out.push('voz=sin');
  } catch (x) { errores.push(String(x)); }
  out.push(`errores=${JSON.stringify(errores)}`);
  document.getElementById('o').textContent = 'RESULTADO ' + out.join(' ');
});
</script></body></html>"""


def probar(pag, puerto, perfil):
    nombre = f'_sonda_libro_{os.getpid()}.html'   # con el número del proceso: se puede partir la prueba y correr las partes a la vez
    sonda = os.path.join(AQUI, nombre)
    open(sonda, 'w', encoding='utf-8').write(SONDA.replace('PAGINA', pag))
    try:
        r = subprocess.run(['google-chrome', '--headless=new', '--disable-gpu', '--no-sandbox', f'--user-data-dir={perfil}',
                            *(['--force-prefers-reduced-motion'] if os.environ.get('QUIETO') else []),
                            '--enable-logging=stderr', '--v=0', '--virtual-time-budget=120000', '--dump-dom',
                            f'http://127.0.0.1:{puerto}/{nombre}'], capture_output=True, text=True, timeout=240)
    finally:
        os.remove(sonda)
    m = re.search(r'RESULTADO ([^<]*)', r.stdout)
    errores_consola = [l for l in r.stderr.splitlines() if re.search(r'Uncaught|TypeError|ReferenceError|SyntaxError', l)]
    return (m[1] if m else 'SIN RESULTADO'), errores_consola


def main():
    pags = sys.argv[1:] or ['index'] + sorted(f[:-5] for f in os.listdir(os.path.join(AQUI, 'libro')) if re.fullmatch(r'(\d\d|[a-f]|imprimir)\.html', f))
    puerto = libre()
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(puerto), '--bind', '127.0.0.1'], cwd=AQUI,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1)
    fallan = []
    try:
        with tempfile.TemporaryDirectory() as perfil:
            for p in pags:
                res, err = probar(p, puerto, perfil)
                m = re.search(r'escenas=(\d+) dibujadas=(\d+) cambian=(\d+)', res)
                letras = 'data-tipo="letras"' in open(os.path.join(AQUI, 'libro', p + '.html'), encoding='utf-8').read()
                bien = (m and m[1] == m[2] == m[3] and 'MAL' not in res and 'errores=[]' in res and not err
                        and (not letras or 'letras=29/29 vacios=0 opaca=bien' in res and 'fondo=bien' in res and 'noche=bien' in res
                                         and 'se_van=bien' in res and 'asoma=bien' in res)
                        and 'secciones=bien' in res
                        and not re.search(r'(arabe|marcas|partida|pie|tapada)=true', res)
                        and (p == 'index' or re.search(r'voz=(\d+)', res) and int(re.search(r'voz=(\d+)', res)[1]) > 3))
                print(('ok   ' if bien else 'MAL  ') + p + ': ' + res + (f' consola={err[:2]}' if err else ''))
                if not bien:
                    fallan.append(p)
    finally:
        srv.terminate()
    print('todo bien' if not fallan else f'fallan: {fallan}')
    sys.exit(1 if fallan else 0)


if __name__ == '__main__':
    main()
