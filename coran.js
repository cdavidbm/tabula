// Dónde dice el Corán cada Nombre (CORAN, en datos.js; de ../datos/coran_nombres.json): el apartado «En el Corán» de su
// ficha (ficha.js le pone el título), en la tablilla (tabla.js) y en el libro web (libro.js, que pasa sus datos de fichas.json). Las aleyas, su raíz, su cuadrado mágico y su cúfico
// enlazan al sitio de estudio del Corán, que los tiene para cada Nombre.
'use strict';
function enElCoran(tr, d = CORAN.nombres[tr], S = CORAN.sitio) {
  if (!d) return '';
  const fuera = 'target="_blank" rel="noopener"';
  const aleya = (s, a, b = a, t = `${s}:${a}${b > a ? `–${b}` : ''}`) =>
    `<a href="${S}/sura/${String(s).padStart(3, '0')}/#v${a}" ${fuera}>${t}</a>`;
  const lista = txt => txt.split(' ').map(x => aleya(...x.split(':').map(Number))).join(' · ');
  const tal = d.tal ? d.tal.split(' ') : [], raiz = d.raiz ? d.raiz.split(' ') : [];
  const aleyas = k => (k === 1 ? 'una aleya' : `${k} aleyas`);
  const plegado = (que, txt) => `<details class="aleyas-coran"><summary>${que}</summary><p>${lista(txt)}</p></details>`;
  let html = '';
  if (tal.length) {
    html += `<p class="datos">${tr === 'Allāh' ? 'La palabra «Allāh» aparece' : 'Lo escribe tal cual, y lo dice de Dios,'} en ` +
      `${aleyas(tal.length)} del Corán.</p>` + plegado('Ver las aleyas', d.tal);
    if (raiz.length) html += `<p class="datos">${raiz.length === 1 ? 'Otra trae' : `Otras ${raiz.length} traen`} una palabra ` +
      `de su raíz dicha de Dios, o ${raiz.length === 1 ? 'la cita' : 'las cita'} al-Tilimsānī.</p>` + plegado('Ver las aleyas', d.raiz);
  } else if (raiz.length) {
    html += `<p class="datos">El Corán no lo escribe tal cual: ${raiz.length === 1 ? 'una aleya trae' : `${raiz.length} aleyas traen`} ` +
      `su verbo o una palabra de su raíz dicha de Dios, o ${raiz.length === 1 ? 'la cita' : 'las cita'} al-Tilimsānī.</p>` +
      plegado('Ver las aleyas', d.raiz);
  } else {
    html += '<p class="datos">El Corán no lo dice de Dios, ni con esta palabra ni con otra de su raíz: viene de la lista del ' +
      'hadiz.</p>';
  }
  if (d.libro.length) html += `<p class="datos">Al-Tilimsānī lo sitúa en ${d.libro.map(([s, a, b, t]) => aleya(s, a, b, t)).join(' · ')}.</p>`;
  html += `<p class="datos enlaces-coran"><a href="${S}/abjad/?nombre=${d.n}" ${fuera}>Su cuadrado mágico ›</a> · ` +
    `<a href="${S}/cufico/?f=nombre&amp;n=${d.n}" ${fuera}>Su cúfico cuadrado ›</a>` +
    (d.url_raiz ? ` · <a href="${d.url_raiz}" ${fuera}>Su raíz en el Corán ›</a>` : '') + '</p>';
  return `<div class="en-el-coran">${html}</div>`;
}

// el de una palabra del umbral (TEXTOS[tr].coran_u): su raíz en el Corán y las aleyas en que sale tal cual
function enElCoranUmbral(x, S = CORAN.sitio) {
  const d = x.coran_u;
  if (!d) return '';
  const fuera = 'target="_blank" rel="noopener"';
  const aleya = r => { const [s, a] = r.split(':'); return `<a href="${S}/sura/${s.padStart(3, '0')}/#v${a}" ${fuera}>${r}</a>`; };
  const tal = d.tal ? d.tal.split(' ') : [];
  let html = d.veces ? `<p class="datos">Su raíz, ${d.raiz}${d.sentido ? ` («${d.sentido}»)` : ''}, sale ${d.veces === 1 ? 'una vez' : `${d.veces} veces`} en el ` +
    `Corán, en ${d.suras === 1 ? 'una sura' : `${d.suras} suras`}.</p>` : `<p class="datos">Su raíz, ${d.raiz}, no está en el Corán.</p>`;
  if (tal.length) html += `<p class="datos">La palabra sale tal cual en ${tal.length === 1 ? 'una aleya' : `${tal.length} aleyas`}.</p>` +
    `<details class="aleyas-coran"><summary>Ver las aleyas</summary><p>${tal.map(aleya).join(' · ')}</p></details>`;
  else if (d.veces && !d.dice) html += '<p class="datos">La palabra misma no sale en el Corán.</p>';
  if (d.dice && d.veces) html += `<p class="datos">${d.dice}</p>`;
  return `<div class="en-el-coran">${html}</div>`;
}
