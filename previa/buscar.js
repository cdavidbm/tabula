// Buscar un Nombre sin exigir la ortografía exacta (la tablilla y el mapa). Lo escrito y cada Nombre se pasan a una clave
// llana: sin tildes, apóstrofos ni guiones; kh, sh, dh, th y gh como ḫ, š, ḏ, ṯ y ġ; la j vale por la ŷ del libro (Jabbar,
// en inglés) y por su J, que es ḫ (Jaliq, en español); z y ẓ con d y ḏ, q y c con k, e con i, o con u; sin letras dobles. El
// artículo se puede escribir o no (al-, el-, ar-Rahman…). Si nada casa, se admite una errata (dos en lo largo).
// Buscar.preparar(lista de {tr, glosa, ar}) da una función: lo escrito → índices de la lista, del más cercano al menos.
'use strict';
const Buscar = (() => {
  const llano = s => s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
  function letras(s) {   // sin colapsar las dobles: así se reconoce el artículo asimilado (ar-r…, as-s…)
    return llano(s).replace(/[ʿʾʻʼ‘’'`´\-\s.·_]/g, '')
      .replace(/kh/g, 'y').replace(/sh/g, 's').replace(/dh/g, 'd').replace(/th/g, 't').replace(/gh/g, 'g')
      .replace(/[jx]/g, 'y').replace(/z/g, 'd').replace(/[qc]/g, 'k').replace(/e/g, 'i').replace(/o/g, 'u');
  }
  const simple = s => s.replace(/(.)\1+/g, '$1');
  const arabe = s => s.replace(/[\u064b-\u0652\u0670\u0640]/g, '').replace(/[أإآٱ]/g, 'ا').replace(/ى/g, 'ي').replace(/ة/g, 'ه');
  function distancia(a, b) {
    let fila = [...Array(b.length + 1).keys()];
    for (let i = 1; i <= a.length; i++) {
      const otra = [i];
      for (let j = 1; j <= b.length; j++) otra[j] = Math.min(fila[j] + 1, otra[j - 1] + 1, fila[j - 1] + (a[i - 1] !== b[j - 1]));
      fila = otra;
    }
    return fila[b.length];
  }
  function preparar(lista) {
    const claves = lista.map(x => [...new Set([letras(x.tr), letras(x.tr.replace(/^al-/, ''))].map(simple))]);
    const glosas = lista.map(x => llano(x.glosa || '')), arabes = lista.map(x => arabe(x.ar || ''));
    return escrito => {
      const q = (escrito || '').trim();
      if (!q) return [];
      if (/[\u0600-\u06ff]/.test(q)) {   // en árabe: la palabra igual, luego la que empieza así, luego la que la contiene
        const a = arabe(q), p = s => s === a ? 0 : s.startsWith(a) ? 1 : s.includes(a) ? 2 : 9;
        return lista.map((_, i) => i).filter(i => p(arabes[i]) < 9).sort((i, j) => p(arabes[i]) - p(arabes[j]) || i - j);
      }
      const l = letras(q), k = simple(l);
      const sinArt = simple(l.replace(/^(?:[aiu]l|a([tdrsln])\1)/, ''));   // por si escribió el artículo
      const g = llano(q), nota = [];
      claves.forEach((cs, i) => {
        let p = lista[i].tr === q ? -1 : cs.some(c => c === k) ? 0 : cs.some(c => c.startsWith(k)) ? 1
          : sinArt.length >= 3 && cs.some(c => c === sinArt) ? 1 : sinArt.length >= 3 && cs.some(c => c.startsWith(sinArt)) ? 2
          : k.length >= 2 && cs.some(c => c.includes(k)) ? 3 : g.length >= 3 && glosas[i].includes(g) ? 4 : null;
        if (p !== null) nota.push([p, i]);
      });
      if (!nota.length && k.length >= 4) {   // una errata, o dos si lo escrito es largo
        const tope = k.length >= 7 ? 2 : 1;
        claves.forEach((cs, i) => {
          const d = Math.min(...cs.flatMap(c => [-1, 0, 1].map(m => distancia(k, c.slice(0, k.length + m)))));
          if (d <= tope) nota.push([5 + d, i]);
        });
      }
      return nota.sort((a, b) => a[0] - b[0] || a[1] - b[1]).map(([, i]) => i);
    };
  }
  // las sugerencias bajo una casilla (el mapa y la esfera): buscarN, lo escrito → índices de N; alElegir(i), al tomar una
  function sugerir(input, N, buscarN, alElegir) {
    const ul = document.createElement('ul');
    ul.className = 'sugerencias'; ul.hidden = true;
    input.after(ul);
    const tomar = i => { input.value = N[i].tr; ul.hidden = true; alElegir(i); };
    input.addEventListener('input', () => {
      const r = buscarN(input.value).slice(0, 8);
      ul.innerHTML = r.map(i => `<li><button type="button" data-i="${i}">${N[i].tr} <small>${N[i].glosa}</small></button></li>`).join('');
      ul.hidden = !r.length;
    });
    ul.addEventListener('click', e => { const b = e.target.closest('button'); if (b) tomar(+b.dataset.i); });
    input.addEventListener('keydown', e => {
      if (e.key === 'Escape') ul.hidden = true;
      else if (e.key === 'ArrowDown' && !ul.hidden) { e.preventDefault(); ul.querySelector('button').focus(); }
      else if (e.key === 'Enter' && !ul.hidden) { e.preventDefault(); tomar(+ul.querySelector('button').dataset.i); }
    });
    ul.addEventListener('keydown', e => {
      const li = e.target.closest('li');
      if (e.key === 'ArrowDown') { e.preventDefault(); li.nextElementSibling?.querySelector('button').focus(); }
      else if (e.key === 'ArrowUp') { e.preventDefault(); (li.previousElementSibling?.querySelector('button') || input).focus(); }
      else if (e.key === 'Escape') { ul.hidden = true; input.focus(); }
    });
    input.closest('.panel').addEventListener('focusout', () => setTimeout(() => { if (!ul.contains(document.activeElement) && document.activeElement !== input) ul.hidden = true; }));
  }
  return {preparar, sugerir};
})();
