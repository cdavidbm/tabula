# La lista de los Nombres (arte/nombres.html): lee arte/datos.js (ya generado), el Apéndice G de Nomina Dei y los textos
# a mano de arte/significados/, lo comprueba todo y escribe arte/lista.js. Se rehace después de generar.py:
#   python3 arte/lista.py
import json, os, re, sys, unicodedata

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', 'investigacion', 'lista'))
import familias_ph
sys.path.insert(0, os.path.join(AQUI, '..', 'scripts'))
from tabula import letras, ABJAD, ALFABETO   # la ortografía de la regla 1, los valores y el orden abjad


APENDICE_G = os.path.join(AQUI, '..', '..', '05. Nomina Dei - Los Nombres divinos y los siete planetas', '02_libro',
                          '17_Apendice_G_Raices.md')
PLANETAS = ['Saturno', 'Júpiter', 'Marte', 'Sol', 'Venus', 'Mercurio', 'Luna']       # el orden caldeo
ELEMENTOS = ['fuego', 'aire', 'agua', 'tierra']                                     # el del capítulo 4, §2
ROMANOS = {r: i for i, r in enumerate('I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI XVII XVIII XIX XX XXI XXII'.split(), 1)}


def leer_datos():
    """(TABLILLAS.principal, TEXTOS) del datos.js que ya hizo generar.py."""
    s = open(os.path.join(AQUI, 'datos.js'), encoding='utf-8').read()
    var = {m.group(1): json.loads(m.group(2)) for m in re.finditer(r'^const (\w+) = (.*);$', s, flags=re.M)}
    return var['TABLILLAS']['principal'], var['TEXTOS']


def clave(tr):
    """La transliteración para casar las del Apéndice G con las de la tablilla: sin el artículo inicial, que el apéndice
    omite a veces, y con j por ŷ (el apéndice escribe Maʿārij). Lo demás, letra por letra: al-Muḍill y al-Muḏill son
    dos raíces."""
    return re.sub(r'^al-', '', tr.replace('Ŷ', 'J').replace('ŷ', 'j'))


def raices(P):
    """{n: 'ر ح م' | None}: la raíz que da el Apéndice G de Nomina Dei; None si la deja en blanco o no está."""
    filas = {}
    for linea in open(APENDICE_G, encoding='utf-8'):
        c = [x.strip() for x in linea.strip().strip('|').split('|')]
        tr = next((x.strip('*') for x in c if x.startswith('*') and x.endswith('*')), None)
        if tr and len(c) >= 3:
            r = c[c.index('*' + tr + '*') + 1]
            filas[clave(tr)] = None if r in ('—', '') else r
    return {x['n']: filas.get(clave(x['tr'])) for x in P['nombres']}


def raices_del_sitio(P):
    """{n: 'ق ب ض'}: la raíz que el sitio de estudio del Corán da a cada Nombre (datos/raices_nombres.json, de
    investigacion/raices_nombres/exportar.py). Completa las que el Apéndice G deja en blanco."""
    s = json.load(open(os.path.join(AQUI, '..', 'datos', 'raices_nombres.json'), encoding='utf-8'))['raices']
    return {x['n']: ' '.join(s[x['tr']]) for x in P['nombres'] if x['tr'] in s}


def grupo(titulo, ns, texto='', nota=None):
    return {'titulo': titulo, 'texto': texto, 'aparte': [],
            'nombres': [{'n': n, 'propuesta': False, 'nota': (nota or {}).get(n, '')} for n in sorted(ns)]}


def html(t):
    """El poco markdown de los textos: párrafos, **negrita** y *cursiva*."""
    t = re.sub(r'\*\*([^*\n]+)\*\*', r'<b>\1</b>', t.strip())
    t = re.sub(r'\*([^*\n]+)\*', r'<i>\1</i>', t)
    return ''.join(f'<p>{p.strip()}</p>' for p in re.split(r'\n\s*\n', t) if p.strip())


def secciones(nombre):
    """[(título, cuerpo)] de un texto de arte/significados/, sin el comentario del principio."""
    s = re.sub(r'<!--.*?-->', '', open(os.path.join(AQUI, 'significados', nombre), encoding='utf-8').read(), flags=re.S)
    partes = re.split(r'^## (.+)$', s, flags=re.M)
    return list(zip(partes[1::2], partes[2::2]))


def familias(P):
    """El sistema de las familias de Physicians, de familias.md."""
    porTr = {x['tr']: x['n'] for x in P['nombres']}
    grupos = []
    for titulo, cuerpo in secciones('familias.md'):
        cap, titulo = titulo.split(' · ', 1)
        lineas = [l for l in cuerpo.strip().splitlines()]
        texto = '\n'.join(l for l in lineas if not l.startswith('- '))
        miembros, fuera = [], []
        for l in (l for l in lineas if l.startswith('- ')):
            if m := re.fullmatch(r'- PH \*(.+?)\*', l):
                miembros.append({'n': porTr[m.group(1)], 'propuesta': False, 'nota': ''})
            elif m := re.fullmatch(r'- fuera: \*(.+?)\*', l):
                fuera.append(m.group(1))
            elif m := re.fullmatch(r'- \*(.+?)\*: (.+)', l):
                miembros.append({'n': porTr[m.group(1)], 'propuesta': True, 'nota': html(m.group(2))[3:-4]})
            else:
                raise ValueError(f'familias.md, línea que no se entiende: {l}')
        aparte = [f"<i>Physicians</i> trata también aquí a {', '.join(f'<i>{f}</i>' for f in fuera)}, que no "
                  f"{'está' if len(fuera) == 1 else 'están'} en la lista de la tablilla."] if fuera else []
        grupos.append({'titulo': titulo, 'cap': int(cap), 'texto': html(texto + f' (*Physicians*, cap. {cap}.)'),
                       'nombres': sorted(miembros, key=lambda m: m['n']), 'aparte': aparte})
    return {'id': 'familias', 'titulo': 'Familias de Physicians',
            'nota': 'Las familias de Nombres de <i>Physicians of the Heart</i> (caps. 6–24). Los que el capítulo trata '
                    'van con borde entero; los que añade este cuaderno, con borde a trazos y su razón.', 'grupos': grupos}


def semejantes(P):
    """El sistema de los semejantes, de semejantes.md: cada grupo con su texto; al final, los que no tienen."""
    porTr = {x['tr']: x['n'] for x in P['nombres']}
    grupos = []
    for titulo, cuerpo in secciones('semejantes.md'):
        primera, texto = cuerpo.strip().split('\n', 1)
        miembros = [porTr[t] for t in re.findall(r'\*(.+?)\*', primera)]
        grupos.append(grupo(titulo, miembros, html(texto)))
    en = {m['n'] for g in grupos for m in g['nombres']}
    grupos.append(grupo('Sin semejante cercano', [x['n'] for x in P['nombres'] if x['n'] not in en],
                        html('Los que no tienen en la lista un Nombre de sentido cercano. Varios tienen un contrario, '
                             'que es otra relación: el que contrae y el que expande, el que da la vida y el que da la muerte.')))
    return {'id': 'semejantes', 'titulo': 'Semejantes',
            'nota': 'Nombres de sentido cercano y lo que distingue a cada uno, según las fuentes.', 'grupos': grupos}


def cuentas(P, T):
    """Las letras: cuántas veces sale cada una en las casillas de la tablilla y en los Nombres (con su repetición), en
    orden abjad, con su valor y el elemento que les da al-Būnī (el de las fichas, TEXTOS[*].elementos)."""
    from collections import Counter
    elemento = {l: e for t in T.values() for l, e in t.get('elementos') or []}
    return {'orden': list(ALFABETO), 'tablilla': dict(Counter(c for f in P['tablilla'] for c in f)),
            'nombres': dict(Counter(l for x in P['nombres'] for l in letras(x['ar']))),
            'valor': {l: ABJAD[l] for l in ALFABETO}, 'elemento': {l: elemento.get(l) for l in ALFABETO}}


def curiosidades():
    """(entrada, [{id, titulo, texto}]) de curiosidades.md."""
    texto = re.sub(r'<!--.*?-->', '', open(os.path.join(AQUI, 'significados', 'curiosidades.md'), encoding='utf-8').read(), flags=re.S)
    entrada = re.split(r'^## ', texto, maxsplit=1, flags=re.M)[0].split('\n', 1)[1]
    return html(entrada), [{'id': t.split(' · ')[0], 'titulo': t.split(' · ', 1)[1], 'texto': html(c)}
                           for t, c in secciones('curiosidades.md')]


def construir(P, T):
    N = sorted(P['nombres'], key=lambda x: x['n'])
    AG, SI = raices(P), raices_del_sitio(P)
    R = {n: AG[n] or SI.get(n) for n in AG}   # el Apéndice G manda; lo que deja en blanco, del sitio
    del_sitio = sorted(n for n in R if not AG[n] and SI.get(n))
    por = lambda f: {k: [x['n'] for x in N if f(x) == k] for k in dict.fromkeys(f(x) for x in N)}
    rz = por(lambda x: R[x['n']])
    solos = [v[0] for k, v in rz.items() if k and len(v) == 1]
    raiz = [grupo(k, v) for k, v in sorted(rz.items(), key=lambda kv: kv[0] or '') if k and len(v) > 1]
    marca = lambda n: ' (del sitio)' if n in del_sitio else ''
    for g in raiz:
        for m in g['nombres']:
            m['nota'] = 'raíz del sitio de estudio del Corán' if m['n'] in del_sitio else ''
    raiz += [grupo('Raíces de un solo Nombre', solos, nota={n: R[n] + marca(n) for n in solos}),
             grupo('Raíz pendiente', rz.get(None, []), 'Compuestos a los que ni el Apéndice G de <i>Nomina Dei</i> ni el '
                   'sitio de estudio del Corán dan raíz.')]
    pl = por(lambda x: (T[x['tr']]['planeta'] or [None])[0])
    el = por(lambda x: T[x['tr']]['elemento'])
    cartas = {}
    for x in N:
        for num, carta, papel in T[x['tr']]['cartas'] or []:
            cartas.setdefault((ROMANOS[num], f'{num} · {carta}'), {})[x['n']] = papel
    sin_carta = [x['n'] for x in N if not T[x['tr']]['cartas']]
    cifras = por(lambda x: len(str(x['valor'])))
    nl = por(lambda x: len(letras(x['ar'])))
    return {
        'sistemas': [
            {'id': 'alfabetico', 'titulo': 'Alfabético', 'nota': '', 'grupos': [grupo('', [x['n'] for x in N])]},
            familias(P),
            semejantes(P),
            {'id': 'raiz', 'titulo': 'Raíz', 'nota': 'Las raíces del Apéndice G de <i>Nomina Dei</i>; las que deja en blanco, '
             'del sitio de estudio del Corán (Corpus Árabe Coránico), marcadas. En <i>al-Muhaymin</i> el apéndice dice '
             '<span lang="ar">أ م ن</span> y el sitio, <span lang="ar">ه م ن</span>: se sigue al apéndice.', 'grupos': raiz},
            {'id': 'planeta', 'titulo': 'Planeta', 'nota': 'El reparto de <i>Nomina Dei</i> (capítulo 4, §1, del libro).',
             'grupos': [grupo(p, pl[p]) for p in PLANETAS] + [grupo('Sin planeta', pl.get(None, []))]},
            {'id': 'elemento', 'titulo': 'Elemento', 'nota': 'El elemento de cada Nombre (capítulo 4, §2, del libro): el que '
             'predomina en sus letras, según el reparto de al-Būnī; si empatan, el de sus cualidades; y si también empatan, '
             'el de su sentido.',
             'grupos': [grupo(e.capitalize(), el[e]) for e in ELEMENTOS]},
            {'id': 'carta', 'titulo': 'Carta', 'nota': 'Las cartas de <i>De Nominibus</i>, con el papel de cada Nombre.',
             'grupos': [grupo(t, v, nota=v) for (_, t), v in sorted(cartas.items())] + [grupo('Sin carta', sin_carta)]},
            {'id': 'valor', 'titulo': 'Valor', 'nota': 'De menor a mayor valor en el <i>abŷad</i>.',
             'grupos': [dict(grupo(t, []), nombres=[{'n': n, 'propuesta': False, 'nota': ''} for n in
                        sorted(cifras.get(k, []), key=lambda n: (N[n - 1]['valor'], n))])
                        for k, t in ((2, 'Decenas'), (3, 'Centenas'), (4, 'Millares')) if cifras.get(k)]},
            {'id': 'letras_n', 'titulo': 'Número de letras', 'nota': 'Con la ortografía de la regla 1.',
             'grupos': [grupo(f'{k} letras', nl[k]) for k in sorted(nl)]},
        ],
        'raiz': {str(n): r for n, r in R.items()}, 'raiz_sitio': del_sitio,
        'letras': cuentas(P, T), 'curiosidades': curiosidades()[1], 'entrada_curiosidades': curiosidades()[0],
    }


def citas_sin_fuente(*archivos):
    """Las citas «…» de los textos que no están en el corpus local: el del libro (verificacion/citas.py) más Physicians
    en español, al-Tilimsānī y Agrippa en español. Las cortas (menos de 12 caracteres) no se buscan."""
    sys.path.insert(0, os.path.join(AQUI, '..', 'investigacion', 'reescritura', '00_investigacion', 'verificacion'))
    import citas as C
    import glob
    B = os.path.normpath(os.path.join(AQUI, '..', '..', '..')) + os.sep   # la biblioteca, como en fuentes.py
    extra = (glob.glob(glob.escape(B + '[ESOTERISMO] Physicians of the Heart - A Sufi View of the 99 Names of Allah (Wali Ali Meyer et al.)') + '/es/*.md')
             + glob.glob(glob.escape(B + "[ESOTERISMO] The Divine Names - A Mystical Theology of the Names of God in the Qur'an (Afif al-Din al-Tilimsani, trad. Yousef Casewit)") + '/markdown/*.md')
             + glob.glob(glob.escape(B + '[ESOTERISMO] Three Books of Occult Philosophy (Cornelius Agrippa, Eric Purdue)') + '/es/*.md'))
    assert extra, 'no está el corpus de las fuentes'
    corpus = C.norma('\n'.join(open(f, encoding='utf-8').read() for f in C.CORPUS + extra)).replace('«', '').replace('»', '')
    fallan = []
    for a in archivos:
        for c in C.citas(re.sub(r'<!--.*?-->', '', open(os.path.join(AQUI, 'significados', a), encoding='utf-8').read(), flags=re.S)):
            tramos = [t for t in re.split(r'\[…\]|…', C.norma(c).replace('«', '').replace('»', '')) if len(t.strip()) >= 4]
            if len(c) >= C.CORTA and not all(t.strip(' .,;:') in corpus for t in tramos):
                fallan.append((a, c))
    return fallan


def CIFRAS(P):
    """{id de la curiosidad: (lo calculado, lo que dice el texto)}. Cada número y cada Nombre de «lo que dice el texto»
    tiene que aparecer en el párrafo de curiosidades.md con ese id."""
    from collections import defaultdict
    import itertools
    ns = sorted(P['nombres'], key=lambda x: x['n'])
    v = {x['tr']: x['valor'] for x in ns}
    ls = {x['tr']: ''.join(letras(x['ar'])) for x in ns}
    pasan = defaultdict(set)
    for x in ns:
        for r, c in x['camino']:
            pasan[(r, c)].add(x['tr'])
    f = lambda r, c: (P['tablilla'][r][c], sorted(pasan[(r, c)]))
    anagramas = defaultdict(list)
    for t in ls:
        anagramas[''.join(sorted(ls[t]))].append(t)
    primo = lambda k: k > 1 and all(k % i for i in range(2, int(k ** .5) + 1))
    AGRIPPA = [[4, 14, 15, 1], [9, 7, 6, 12], [5, 11, 10, 8], [16, 2, 3, 13]]           # Agrippa, II, 22
    BUNI = [[25, 45, 47, 19], [35, 31, 29, 41], [27, 39, 37, 33], [49, 21, 23, 43]]     # Coullaut, 2009, p. 879
    rz = open(os.path.join(AQUI, 'raices.js'), encoding='utf-8').read()   # la capa de raíces (raices.py va antes)
    RZ = json.loads(rz[rz.index('=') + 1:rz.rindex(';')])
    leidas = len(RZ['raices'])
    pct = round(100 * sum(x['v'] for x in RZ['raices']) / RZ['veces_total'])
    return {
        'extremos': ([min(v, key=v.get), min(v.values()), max(v, key=v.get), max(v.values())], ['al-Aḥad', 13, 'Ḏū l-Faḍl', 1647]),
        'suma': (sum(v.values()), 61290),
        'uno': ([v['al-Wāḥid'], len(P['basmala']), P['lado']], [19, 19, 19]),
        'allah': ([t for t in v if v[t] == v['Allāh']], ['Allāh', 'al-Wakīl']),
        'cuenta': ([t for t in v if v[t] == len(ns)] + [len(ns), 12 * 13], ['al-ʿAfuww', 'al-Qayyūm', 156, 156]),
        'luz': ([t for t in v if int(v[t] ** .5) ** 2 == v[t]] + [v['al-Nūr'], 16], ['al-Nūr', 256, 16]),
        'diecinueve': ([t for t in sorted(v, key=v.get) if v[t] % 19 == 0], ['al-Wāḥid', 'al-Maŷīd', 'al-Ŷāmiʿ', 'al-Muqsiṭ', 'al-Mutaʿālī', 'al-Mufḍil']),
        'suras': ([v['al-Ŷāmiʿ'], v['al-Ŷāmiʿ'] // 19], [114, 6]),
        'anagramas': (sorted(sorted(g) for g in anagramas.values() if len(g) > 1),
                      sorted(sorted(g) for g in [['al-Barr', 'al-Rabb'], ['al-Gaffār', 'al-Gāfir'], ['al-Qahhār', 'al-Qāhir'],
                                                 ['al-Qarīb', 'al-Raqīb'], ['al-Rāziq', 'al-Razzāq'], ['al-ʿAllām', 'al-ʿĀlim']])),
        'dentro': (sorted((a, b) for a, b in itertools.permutations(ls, 2) if len(ls[a]) >= 3 and ls[a] in ls[b]),
                   sorted([('al-Aḥad', 'al-Wāḥid'), ('al-Aḥad', 'al-Ilāh al-Wāḥid'), ('al-Wāḥid', 'al-Ilāh al-Wāḥid'), ('al-ʿAlī', 'al-ʿAlīm'),
                           ('Ḏū l-Ŷalāl', 'Ḏū l-Ŷalāl wa-l-Ikrām'), ('al-Ganī', 'al-Mugnī'), ('al-Malik', 'Mālik al-Mulk'), ('al-Walī', 'al-Mawlā')])),
        'dobles': ([v['al-Muʾmin'], v['al-Ḥakam'], v['al-Muḥyī'], v['al-Raḥīm'], v['al-Laṭīf'], v['al-Muʿṭī']], [136, 68, 68, 258, 129, 129]),
        'jupiter': ([v['al-Muʾmin'], sum(map(sum, AGRIPPA)), {sum(r) for r in AGRIPPA} == {34}, {sum(r) for r in BUNI} == {136},
                     BUNI == [[2 * k + 17 for k in r] for r in AGRIPPA]], [136, 136, True, True, True]),
        'primos': ([sum(primo(k) for k in v.values()), primo(673)], [21, True]),
        'basmala': ([sum(ABJAD[l] for l in P['basmala']), len(P['basmala'])], [786, 19]),
        'esquinas': ([f(0, P['lado'] - 1), f(P['lado'] - 1, P['lado'] - 1), f(0, 0), f(P['lado'] - 1, 0)],
                     [('ح', ['al-Ḥayy']), ('د', ['al-Wadūd']), ('ر', ['al-Rafīʿ']), ('د', ['al-Muqaddir', 'al-Qādir'])]),
        'centro': (f(9, 9), ('س', ['al-Samīʿ'])),
        'raices': ([leidas, RZ['total'], pct, RZ['testigo']['n'], RZ['testigo']['media'], RZ['testigo']['mayores']],
                   [912, 1608, 70, 200, 836, 2]),
        'seis': (sorted(sorted(g) for g in pasan.values() if len(g) == 6),
                 sorted(sorted(g) for g in [['al-Ḥakīm', 'al-Ḥamīd', 'al-Mubdiʾ', 'al-Muḥīṭ', 'al-Wakīl', 'al-Wālī'],
                                            ['al-Ḥannān', 'al-Mannān', 'al-Matīn', 'al-Muhaymin', 'al-Muʾmin', 'al-Māniʿ']])),
    }


def numeros_y_nombres(dicho):
    """Los números (int) y las transliteraciones (str con al-/Ḏū/Allāh/Mālik) que hay en «lo que dice el texto»."""
    if isinstance(dicho, (list, tuple, set)):
        return [y for x in dicho for y in numeros_y_nombres(x)]
    if isinstance(dicho, bool):
        return []
    if isinstance(dicho, int):
        return [dicho]
    return [dicho] if re.match(r'(al-|Ḏū |Allāh|Mālik)', str(dicho)) else []


def comprobar(L, P):
    """Las comprobaciones de la lista: si una falla, no se escribe lista.js."""
    ns = {x['n'] for x in P['nombres']}
    porTr = {x['tr']: x['n'] for x in P['nombres']}
    porN = {x['n']: x['tr'] for x in P['nombres']}
    assert len(ns) == 156, len(ns)
    S = {s['id']: s for s in L['sistemas']}
    for k in ('alfabetico', 'raiz', 'planeta', 'elemento', 'carta', 'valor', 'letras_n'):
        vistos = [m['n'] for g in S[k]['grupos'] for m in g['nombres']]
        assert set(vistos) == ns, (k, ns - set(vistos))
        if k in ('alfabetico', 'valor', 'letras_n'):
            assert len(vistos) == 156, (k, len(vistos))
    assert set(L['raiz']) == {str(n) for n in ns}
    tit = [g['titulo'] for g in S['raiz']['grupos']]
    assert tit[-2:] == ['Raíces de un solo Nombre', 'Raíz pendiente'], tit[-2:]
    assert len(L['raiz_sitio']) == 25 and len(S['raiz']['grupos'][-1]['nombres']) == 3   # el sitio completa 25; quedan 3 compuestos
    assert len({t for v in familias_ph.familias().values() for t in v}) == 90
    F = S['familias']   # las familias de Physicians (familias.md)
    assert len(F['grupos']) == 18, len(F['grupos'])
    ph = familias_ph.familias()
    for g in F['grupos']:
        suyos = {m['n'] for m in g['nombres'] if not m['propuesta']}
        faltan = {porTr[t] for t in ph[g['cap']]} - suyos
        assert not faltan, (g['titulo'], faltan)
        assert all(m['nota'] for m in g['nombres'] if m['propuesta']), g['titulo']
    assert {m['n'] for g in F['grupos'] for m in g['nombres']} == ns, ns - {m['n'] for g in F['grupos'] for m in g['nombres']}
    G = S['semejantes']   # los semejantes y sus diferencias (semejantes.md)
    FUENTE = re.compile(r'TIL §|PH n\.|PH, cap|Physicians|Kašf|Nomina Dei|De Nominibus|al-Tilimsānī')
    vistos = []
    for g in G['grupos'][:-1]:
        assert 2 <= len(g['nombres']) <= 5, g['titulo']
        for m in g['nombres']:
            assert f"<i>{porN[m['n']]}</i>".lower() in g['texto'].lower(), (g['titulo'], porN[m['n']])   # al-/Al-
        assert all(FUENTE.search(p) for p in re.findall(r'<p>(.*?)</p>', g['texto'])), g['titulo']
        vistos += [m['n'] for m in g['nombres']]
    assert len(vistos) == len(set(vistos)), [n for n in vistos if vistos.count(n) > 1]   # cada Nombre, en un grupo
    assert G['grupos'][-1]['titulo'] == 'Sin semejante cercano'
    assert set(vistos) | {m['n'] for m in G['grupos'][-1]['nombres']} == ns
    assert not (f := citas_sin_fuente('familias.md', 'semejantes.md', 'curiosidades.md')), f
    Le = L['letras']   # las letras de la tablilla y de los Nombres
    assert len(Le['orden']) == 28 and set(Le['tablilla']) <= set(Le['orden']) and set(Le['nombres']) <= set(Le['orden'])
    assert sum(Le['tablilla'].values()) == 361 and sum(Le['nombres'].values()) == 673
    assert all(Le['valor'][l] and Le['elemento'][l] for l in Le['orden'])
    C = {c['id']: c for c in L['curiosidades']}   # las curiosidades: cada cifra calculada, y dicha en su párrafo
    K = CIFRAS(P)
    assert set(C) == set(K), (set(C) ^ set(K))
    for k, (calculado, dicho) in K.items():
        assert calculado == (list(dicho) if isinstance(dicho, list) and not isinstance(calculado, list) else dicho), (k, calculado, dicho)
        texto = C[k]['texto'].replace('\u202f', ' ').replace('\xa0', ' ')
        for y in numeros_y_nombres(dicho):
            assert (f'<i>{y}</i>'.lower() in texto.lower()) if isinstance(y, str) else re.search(
                r'(?<!\d)(?<!\d )' + re.sub(r'(\d)(?=(\d{3})+$)', r'\1 ?', str(y)) + r'(?!\d)', texto), (k, y)
    for x in P['nombres']:   # cada raíz se lee en su Nombre: sin las débiles ni la hamza, y la geminada una vez
        r = [c for c in (L['raiz'][str(x['n'])] or '').split() if c not in 'وياأإؤئءآى']
        r = [c for i, c in enumerate(r) if i == 0 or c != r[i - 1]]
        it = iter(letras(x['ar']))
        assert all(c in it for c in r), (x['tr'], L['raiz'][str(x['n'])])


if __name__ == '__main__':
    P, T = leer_datos()
    L = construir(P, T)
    comprobar(L, P)
    with open(os.path.join(AQUI, 'lista.js'), 'w', encoding='utf-8') as f:
        f.write('const LISTA = ' + json.dumps(L, ensure_ascii=False) + ';\n')
    print(', '.join(f"{s['id']}: {len(s['grupos'])}" for s in L['sistemas']))
