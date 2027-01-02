// La ficha de un Nombre, la misma en la tablilla (tabla.js) y en el libro web (libro/libro.js). Desde el 2026-12-26, a
// petición del usuario, en este orden: lo que dice cada fuente (el capítulo 558 de las Futūḥāt, el Kašf al-maʿnā en la
// traducción de Beneito, al-Tilimsānī y Meyer et al., en síntesis fieles: arte/significados/fichas_*.md), la raíz y su
// etimología (desde el 2026-12-29: significados/etimologia.md, un texto por raíz y un párrafo de cada Nombre), las letras, el
// Corán, los Nombres cercanos, la tablilla, y la propuesta del libro y las otras obras (el cielo, los arcanos, los Awrād,
// el Ŷawšan, el ʿAbādila). Cada apartado se pliega; el primero va abierto. x trae los campos de TEXTOS (datos.js, de
// generar.py). Opciones: h, la etiqueta de los títulos; enlace(k, texto, destacado), qué hacer con lo que tiene lectura
// propia (en la tablilla, un botón que la abre); nombre(tr), el enlace a la ficha de otro Nombre; cercanos, los grupos de
// la lista (LISTA.cercanos, de lista.py); coran y tablilla, el html de esos dos apartados, que pinta quien llama;
// lectura(ref, texto), el enlace a la entrada 'i.j' de una lectura de la tablilla de los 99 (x.lecturas).
function fichaNombre(x, {h = 'h3', enlace = (k, t) => t, nombre = t => `<i>${t}</i>`, cercanos = x.cercanos || [],
                         coran = '', tablilla = '', lectura = (r, t) => t} = {}) {
  let primero = true;
  const sec = (titulo, cuerpo, lista) => {   // lista: solo datos y enlaces, que la voz (voz.js) no lee
    if (!cuerpo) return '';
    const abre = primero ? ' open' : '';
    primero = false;
    return `<details class="ficha-sec"${abre}${lista ? ' data-mudo' : ''}><summary><${h}>${titulo}</${h}></summary>${cuerpo}</details>`;
  };
  const vinculo = (k, titulo, rol) => `<p class="rel">${enlace(k, titulo, true)}` +
    `${rol ? ` <span class="papel">(${rol})</span>` : ''}${x.rel?.[k] ? `. ${x.rel[k]}` : ''}</p>`;
  const fuente = t => `<p class="fuente">${t}</p>`;
  // un Nombre, o [Nombre, nota, clave de la lectura que lo trae]: la nota abre esa lectura
  const nombres = ts => ts.map(t => typeof t === 'string' ? nombre(t)
    : nombre(t[0]) + (t[1] ? ` <span class="papel">(${t[2] ? enlace(t[2], t[1]) : t[1]})</span>` : '')).join(' · ');
  const porLectura = {};
  for (const [r, l, e] of x.lecturas || []) (porLectura[l] ||= []).push(lectura(r, e));
  const juntos = [...(x.contrario ? [['Su contrario, en Meyer et al.', '', [x.contrario]]] : []), ...(x.juntos || []), ...cercanos];
  return (x.significado ? `<div class="significado">${x.significado}</div>` : '') +
    sec('En las <i>Futūḥāt</i>, capítulo 558', (x.futuhat || []).map(([t, p, s]) =>
        fuente(`${t}, ${p}`) + (s ? `<div class="significado">${s}</div>` : '')).join('') +
      (x.futuhat100 ? `<p class="rel">En la presencia de las presencias: ${x.futuhat100}</p>` : '')) +
    sec('En el <i>Kašf al-maʿnā</i>', x.kasf && fuente(`El tratado de Ibn ʿArabī sobre los Nombres (Damasco, 1224), n.º ` +
        `${x.kasf.n}, en lenguaje claro sobre la traducción de Beneito Arias (Ibn ʿArabī, 1224/1996, ${x.kasf.pags}): lo que ` +
        `el siervo necesita de este Nombre (la dependencia), lo que el Nombre es y hace (la realización) y cómo hacerlo propio ` +
        `(la adopción).`) + (x.kasf.glosa ? `<p class="rel"><i>${x.kasf.glosa}</i></p>` : '') +
      `<div class="significado">${x.kasf.s}</div>`) +
    sec('En al-Tilimsānī', x.til && fuente(`Su comentario de los Nombres del Corán (al-Tilimsānī, ca. 1291/2023, ${x.til.secs}), ` +
        `en lenguaje claro. Al empezar dice cuáles de los tres sabios que consulta, al-Bayhaqī, al-Gazālī e Ibn Barraŷān, cuentan el Nombre entre los de Dios, y de qué aleya lo saca él, que a veces trae solo su verbo o su raíz.`) + `<div class="significado">${x.til.s}</div>`) +
    sec('En Meyer et al.', (x.meyer ? fuente(`<i>Physicians of the Heart</i> (Meyer et al., 2011${x.meyer.n ? `, n.º ${x.meyer.n}` : x.meyer.mas ? `, cap${/y/.test(x.meyer.mas) ? 's' : ''}. ${x.meyer.mas}` : ''}), ` +
        `en lenguaje claro.`) + `<div class="significado">${x.meyer.s}</div>` : '') +
      (x.meyer_raiz ? `<p class="rel">De su raíz, en su lista «Más de 99 Nombres»: ${x.meyer_raiz.join(' · ')}</p>` : '')) +
    sec('La raíz y su etimología', (x.etim || []).map(e => `<p class="elems" lang="ar" dir="rtl">` +
        e.r.split(' ').map((l, i) => `<span class="elem"><b>${l}</b><small dir="ltr">${e.l[i]}</small></span>`).join('') + '</p>' +
        `<p class="datos">${e.c}</p><div class="significado">${e.s}</div><div class="significado" data-propio>${e.n}</div>` +
        fuente(`Fuentes: ${e.f}`)).join('')) +
    sec('Las letras', x.letras_txt && `<p class="elems" lang="ar" dir="rtl">` +
      x.elementos.map(([l, e]) => `<span class="elem"><b>${l}</b><small lang="es" dir="ltr">${e}</small></span>`).join('') + '</p>' +
      `<p class="datos">${x.letras_datos}</p><div class="significado">${x.letras_txt}</div>`) +
    sec('En el Corán', coran, true) +
    sec('Nombres cercanos', juntos.map(([et, g, ts, k]) => `<p class="rel"><b>${k ? enlace(k, et) : et}</b>${g ? ` (${g})` : ''}` +
      `${ts.length ? `: ${nombres(ts)}` : ''}</p>`).join(''), true) +
    sec('En la tablilla', tablilla, true) +
    sec('En el cielo y en los arcanos', (x.planeta ? vinculo(x.planeta[0], `${x.planeta[1]} ${x.planeta[0]}`) : '') +
      (x.cartas || []).map(([num, carta, rol]) => vinculo(num, `${num} · ${carta}`, rol)).join('') +
      (x.cielo_prop || []).map(([k, sim, t]) => `<p class="rel"><b>${sim ? sim + ' ' : ''}${k}</b> <span class="papel">(propuesta)</span>. ${t}</p>`).join('')) +
    sec('En los <i>Awrād</i> de Ibn ʿArabī', x.awrad?.length && '<p class="rel">' + x.awrad.map(([k, t]) => enlace(k, t)).join(' · ') + '</p>', true) +
    sec('En el <i>Ŷawšan al-kabīr</i>', (x.jawshan?.length ? '<p class="rel">' + x.jawshan.map(([k, t]) => enlace(k, t)).join(' · ') + '</p>' : '') +
      (x.jawshan_raiz?.length ? `<p class="rel">De su raíz: ${x.jawshan_raiz.join(' · ')}</p>` : ''), true) +
    sec('En el <i>Kitāb al-ʿAbādila</i>', x.abadila?.length && `<p class="rel">${x.abadila.join(' · ')}; según Beneito Arias (1996)</p>`, true) +
    sec('En las lecturas de la tablilla', Object.entries(porLectura).map(([l, es]) => `<p class="rel"><b>${l}</b>: ${es.join(' · ')}</p>`).join(''), true);
}
