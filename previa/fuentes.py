# Las fuentes de la página, en WOFF2 y recortadas a los alfabetos que usa, para que se vea igual en cualquier equipo
# (sin ellas, un móvil la mostraría con las suyas). EB Garamond y Noto Naskh Arabic: SIL OFL 1.1 sin nombre reservado, así
# que se pueden recortar con el mismo nombre. Gentium Plus no se lleva: su nombre es reservado y no se podría recortar.
# Las toma del sistema (Debian: fonts-ebgaramond-extra, fonts-noto-core). Uso: python3 fuentes.py (si el texto añade letras)
import glob, os
from fontTools import subset

AQUI = os.path.dirname(os.path.abspath(__file__))
SAL = os.path.join(AQUI, 'fuentes')
FUENTES = {
    'EBGaramond-Regular': '/usr/share/fonts/truetype/ebgaramond/EBGaramond12-Regular.ttf',
    'EBGaramond-Italic': '/usr/share/fonts/truetype/ebgaramond/EBGaramond12-Italic.ttf',
    'NotoNaskhArabic-Regular': '/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf',
    'NotoNaskhArabic-Bold': '/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf',
}
LICENCIA = '/usr/share/doc/fonts-ebgaramond-extra/copyright'  # trae el texto de la OFL 1.1

texto = ''.join(open(os.path.join(AQUI, f), encoding='utf-8').read() for f in
               ['tablilla.html', 'tabla.js', 'ficha.js', 'datos.js', 'grafo.html', 'grafo.js', 'grafo_datos.js', 'esfera.html', 'esfera.js', 'esfera_datos.js', 'libro/libro.js', 'libro/escenas.js', 'imprimir.py'] + sorted(glob.glob('libro/*.html', root_dir=AQUI)))
usados = {ord(c) for c in texto}
es_arabe = lambda c: 0x600 <= c < 0x700
# los alfabetos enteros (latino con sus extensiones y signos; árabe básico), y además cualquier otro carácter del texto
LATIN = {*range(0x20, 0x7F), *range(0xA0, 0x250), *range(0x2B0, 0x370), *range(0x1E00, 0x1F00), *range(0x2000, 0x2070)}
ARABE = {*range(0x600, 0x700), 0x20, 0x200C, 0x200D, 0x200E, 0x200F}

os.makedirs(SAL, exist_ok=True)
for nombre, origen in FUENTES.items():
    arabe = 'Naskh' in nombre
    cps = ARABE | {c for c in usados if es_arabe(c)} if arabe else LATIN | {c for c in usados if not es_arabe(c)}
    opt = subset.Options()
    opt.flavor, opt.layout_features, opt.name_IDs, opt.name_languages = 'woff2', ['*'], ['*'], ['*']
    opt.notdef_outline, opt.hinting = True, False
    f = subset.load_font(origen, opt)
    if nombre == 'EBGaramond-Italic':  # la cursiva toma la ʿ por signo combinante: sin ancho y encima de la letra vecina («rafʿ es»)
        f['GDEF'].table.GlyphClassDef.classDefs['uni02BF'] = 1
        for l in f['GPOS'].table.LookupList.Lookup:
            for st in (getattr(x, 'ExtSubTable', x) for x in l.SubTable):
                if l.LookupType == 4 or getattr(st, 'LookupType', 0) == 4:
                    if 'uni02BF' in st.MarkCoverage.glyphs:
                        i = st.MarkCoverage.glyphs.index('uni02BF')
                        del st.MarkCoverage.glyphs[i], st.MarkArray.MarkRecord[i]
                        st.MarkArray.MarkCount -= 1
    s = subset.Subsetter(opt)
    s.populate(unicodes=cps)
    s.subset(f)
    # el recorte deja fuera lo que la fuente no tiene: lo que el texto usa y falta, que lo diga
    falta = sorted(c for c in usados & cps if c not in f.getBestCmap() and c > 0x20 and (arabe == es_arabe(c)))
    destino = os.path.join(SAL, nombre + '.woff2')
    subset.save_font(f, destino, opt)
    print(f'{nombre}.woff2: {os.path.getsize(destino) // 1024} KB' + (f"; sin glifo: {''.join(map(chr, falta))}" if falta else ''))

ofl = open(LICENCIA, encoding='utf-8').read().split('License: OFL-1.1\n', 1)[1].split('\nFiles:', 1)[0]
ofl = '\n'.join('' if l.strip() == '.' else l[4:] if l.startswith('    ') else l.strip() for l in ofl.splitlines())
with open(os.path.join(SAL, 'LICENCIA.txt'), 'w', encoding='utf-8') as f:
    f.write('EB Garamond: Copyright 2010-2012 Georg Duffner (http://www.georgduffner.at).\n'
            'Noto Naskh Arabic: Copyright 2010, 2012-2020 Google Inc.; 2015-2020 Google LLC.\n'
            'Las dos, recortadas y en WOFF2, se distribuyen con la SIL Open Font License, versión 1.1:\n\n' + ofl.strip() + '\n')
