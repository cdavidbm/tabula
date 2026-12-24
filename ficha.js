// La ficha de un Nombre, la misma en la tablilla (tabla.js) y en el libro web (libro/libro.js): el significado, las letras
// con su elemento en Ibn ʿArabī (generar.py, datos_letras), el cielo y los arcanos (con lo que el Nombre aporta a cada
// uno), las propuestas, los Awrād, el Ŷawšan, el capítulo 558 de las Futūḥāt (y su presencia de las presencias), el Kašf y el ʿAbādila. x trae los campos de TEXTOS (datos.js, de
// generar.py); h es la etiqueta de los títulos; enlace(k, texto, destacado) dice qué hacer con lo que tiene lectura propia
// (en la tablilla, un botón que la abre; destacado, el planeta y las cartas).
function fichaNombre(x, {h = 'h3', enlace = (k, t) => t} = {}) {
  const tit = (t, extra = '') => `<${h}>${t}${extra}</${h}>`;
  const vinculo = (k, titulo, rol) => `<p class="rel">${enlace(k, titulo, true)}` +
    `${rol ? ` <span class="papel">(${rol})</span>` : ''}${x.rel?.[k] ? `. ${x.rel[k]}` : ''}</p>`;
  return (x.significado ? `<div class="significado">${x.significado}</div>` : '') +
    (x.letras_txt ? tit('Las letras') + `<p class="elems" lang="ar" dir="rtl">` +
      x.elementos.map(([l, e]) => `<span class="elem"><b>${l}</b><small lang="es" dir="ltr">${e}</small></span>`).join('') + '</p>' +
      `<p class="datos">${x.letras_datos}</p><div class="significado">${x.letras_txt}</div>` : '') +
    (x.planeta ? tit('En el cielo') + vinculo(x.planeta[0], `${x.planeta[1]} ${x.planeta[0]}`) : '') +
    (x.cielo_prop?.length ? x.cielo_prop.map(([k, sim, t]) => tit(sim ? 'En el cielo' : 'En los arcanos', ' <small>(propuesta)</small>') +
      `<p class="rel"><b>${sim ? sim + ' ' : ''}${k}</b>. ${t}</p>`).join('') : '') +
    (x.cartas?.length ? tit('En los arcanos') + x.cartas.map(([num, carta, rol]) => vinculo(num, `${num} · ${carta}`, rol)).join('') : '') +
    (x.awrad?.length ? tit('En los <i>Awrād</i> de Ibn ʿArabī') + '<p class="rel">' + x.awrad.map(([k, t]) => enlace(k, t)).join(' · ') + '</p>' : '') +
    (x.jawshan?.length || x.jawshan_raiz?.length ? tit('En el <i>Ŷawšan al-kabīr</i>') +
      (x.jawshan?.length ? '<p class="rel">' + x.jawshan.map(([k, t]) => enlace(k, t)).join(' · ') + '</p>' : '') +
      (x.jawshan_raiz?.length ? `<p class="rel">De su raíz: ${x.jawshan_raiz.join(' · ')}</p>` : '') : '') +
    (x.futuhat?.length || x.futuhat100 ? tit('En las <i>Futūḥāt</i>, capítulo 558') +
      (x.futuhat?.length ? `<p class="rel">${x.futuhat.join(' · ')}</p>` : '') +
      (x.futuhat100 ? `<p class="rel">En la presencia de las presencias: ${x.futuhat100}</p>` : '') : '') +
    (x.kasf ? tit('En el <i>Kašf al-maʿnā</i>', ` <small>(n.º ${x.kasf.n})</small>`) + `<p class="rel"><small>El tratado de Ibn ʿArabī sobre los Nombres (Damasco, 1224), en la edición y traducción de Beneito Arias (1996): de cada uno, la dependencia del siervo, la realización y la adopción o revestimiento.</small></p>` +
      (x.kasf.glosa ? `<p class="rel"><i>${x.kasf.glosa}</i></p>` : '') +
      x.kasf.secs.map(([t, p, s]) => `<p class="rel"><b>${t}.</b> ${s} (Ibn ʿArabī, 1224/1996, ${p})</p>`).join('') : '') +
    (x.abadila?.length ? tit('En el <i>Kitāb al-ʿAbādila</i>') + `<p class="rel">${x.abadila.join(' · ')}; según Beneito Arias (1996)</p>` : '');
}
