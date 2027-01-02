# Los datos de la lista de los Nombres (las «Lecturas» de la tablilla y libro/datos.html): lee arte/datos.js (ya generado), el Apéndice G de Nomina Dei y los textos
# a mano de arte/significados/, lo comprueba todo y escribe arte/lista.js. Se rehace después de generar.py:
#   python3 arte/lista.py
import json, os, re, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', 'investigacion', 'lista'))
import familias_ph
sys.path.insert(0, os.path.join(AQUI, '..', 'scripts'))
from tabula import letras, ABJAD, ALFABETO   # la ortografía de la regla 1, los valores y el orden abjad
import formas   # arte/formas.py: el patrón de cada Nombre


APENDICE_G = os.path.join(AQUI, '..', '..', '05. Nomina Dei - Los Nombres divinos y los siete planetas', '02_libro',
                          '17_Apendice_G_Raices.md')
PLANETAS = ['Saturno', 'Júpiter', 'Marte', 'Sol', 'Venus', 'Mercurio', 'Luna']       # el orden caldeo
ELEMENTOS = ['fuego', 'aire', 'agua', 'tierra']                                     # el del capítulo 5, §2
ROMANOS = {r: i for i, r in enumerate('I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI XVII XVIII XIX XX XXI XXII'.split(), 1)}


def leer_datos():
    """(la lista, TEXTOS, la tablilla de los 99). La lista: los 166 de las listas de Nombres (los que tienen `n`), de
    ../build/lista.json (scripts/la_lista.py); sus agrupaciones se completan con los demás de los 270 en `completos`. La
    tablilla, la de los 99 del datos.js que ya hizo generar.py (la única desde el 2026-12-22): las letras, las cifras y las
    curiosidades se cuentan en ella."""
    s = open(os.path.join(AQUI, 'datos.js'), encoding='utf-8').read()
    var = {m.group(1): json.loads(m.group(2)) for m in re.finditer(r'^const (\w+) = (.*);$', s, flags=re.M)}
    LI = json.load(open(os.path.join(AQUI, '..', 'build', 'lista.json'), encoding='utf-8'))['nombres']
    return {'nombres': sorted((x for x in LI if x.get('n')), key=lambda x: x['n'])}, var['TEXTOS'], var['TABLILLAS']['noventa']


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


def raices_futuhat(P):
    """{n: 'ح ي ي'}: la raíz de los Nombres del cap. 558 (datos/futuhat558.json), que no están en el Apéndice G ni en el
    sitio; la fija el cuaderno con el Corpus Árabe Coránico (datos/raices_coranicas.json; la de al-Sajī no está en él)."""
    f = {x['tr']: x['raiz'] for x in json.load(open(os.path.join(AQUI, '..', 'datos', 'futuhat558.json'), encoding='utf-8'))}
    return {x['n']: ' '.join(f[x['tr']]) for x in P['nombres'] if x['tr'] in f}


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


# la presentación de cada agrupación de la lista: «## La lista · …» de significados/tablilla.md (las de las lecturas las lee
# generar.py; esta, aquí). Un salto de línea solo es un espacio
FIJO = {t.strip()[len('La lista · '):]: re.sub(r'(?<!\n)\n(?!\n)', ' ', c.strip()) for t, c in secciones('tablilla.md')
        if t.startswith('La lista · ')}
USADOS_FIJO = set()


def fijo(clave):
    """Un texto de una línea: solo la cursiva."""
    USADOS_FIJO.add(clave)
    return re.sub(r'\*([^*\n]+)\*', r'<i>\1</i>', FIJO[clave])


def familias(P):
    """El sistema de las familias de Physicians, de familias.md."""
    porTr = {x['tr']: x['n'] for x in P['nombres']}
    # los de la lista sin número de las listas de Nombres (los del Ŷawšan y del Corán): un «fuera» que es uno de ellos va
    # con su ficha, como en las agrupaciones completas (Meyer et al. escriben al-Dāʾim; la lista, Dāʾim)
    sin_n = {re.sub(r'^al-', '', x['tr']): x['tr'] for x in
             json.load(open(os.path.join(AQUI, '..', 'build', 'lista.json'), encoding='utf-8'))['nombres'] if not x.get('n')}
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
        en_lista = [[sin_n[re.sub(r'^al-', '', f)], ''] for f in fuera if re.sub(r'^al-', '', f) in sin_n]
        fuera = [f for f in fuera if re.sub(r'^al-', '', f) not in sin_n]
        aparte = [f"Meyer et al. tratan también aquí a {', '.join(f'<i>{f}</i>' for f in fuera)}, que no "
                  f"{'está' if len(fuera) == 1 else 'están'} en la lista."] if fuera else []
        grupos.append({'titulo': titulo, 'cap': int(cap), 'texto': html(texto + f' (Meyer et al., 2011, cap. {cap}.)'),
                       'nombres': sorted(miembros, key=lambda m: m['n']), 'aparte': aparte, 'fuera': en_lista})
    return {'id': 'familias', 'titulo': 'Familias de Meyer et al.',
            'nota': fijo('Familias de Meyer et al.'), 'grupos': grupos}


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
                        html(fijo('Sin semejante cercano'))))
    return {'id': 'semejantes', 'titulo': 'Semejantes',
            'nota': fijo('Semejantes'), 'grupos': grupos}


def cuentas(P, T):
    """Las letras: cuántas veces sale cada una en las casillas de la tablilla y en los Nombres (con su repetición), en
    orden abjad, con su valor y los elementos con que cuenta en Ibn ʿArabī (el mayor; la qāf, los dos; la alif, ninguno)."""
    from collections import Counter
    from elementos import mayores
    elemento = {l: mayores(l) for l in ALFABETO}
    return {'orden': list(ALFABETO), 'tablilla': dict(Counter(c for f in P['tablilla'] for c in f)),
            'nombres': dict(Counter(l for x in P['nombres'] for l in letras(x['ar']))),
            'casillas': len(P['tablilla']) ** 2, 'cuantos': len(P['nombres']),
            'valor': {l: ABJAD[l] for l in ALFABETO}, 'elemento': elemento}


def curiosidades():
    """(entrada, [{id, titulo, texto}]) de curiosidades.md."""
    texto = re.sub(r'<!--.*?-->', '', open(os.path.join(AQUI, 'significados', 'curiosidades.md'), encoding='utf-8').read(), flags=re.S)
    entrada = re.split(r'^## ', texto, maxsplit=1, flags=re.M)[0].split('\n', 1)[1]
    return html(entrada), [{'id': t.split(' · ')[0], 'titulo': t.split(' · ', 1)[1], 'texto': html(c)}
                           for t, c in secciones('curiosidades.md')]


def forma(P, R):
    """El sistema de la forma de la palabra (formas.md) y {n: patrón}: un grupo por cada patrón de dos o más Nombres, con
    su texto; «otros», los de un solo Nombre (la nota, su patrón); «sin», Allāh y los compuestos sin raíz."""
    from collections import Counter
    pat = {x['n']: formas.patron(x['tr'], R[x['n']]) for x in P['nombres']}
    c = Counter(p for p in pat.values() if p)
    grupos = []
    for titulo, cuerpo in secciones('formas.md'):
        k, t = titulo.split(' · ', 1)
        ns = ([n for n, p in pat.items() if p and c[p] == 1] if k == 'otros' else
              [n for n, p in pat.items() if not p] if k == 'sin' else [n for n, p in pat.items() if p == k])
        grupos.append(grupo(f'{k} · {t}' if k not in ('otros', 'sin') else t, ns, html(cuerpo),
                            nota={n: pat[n] for n in ns} if k == 'otros' else None))
    hechos = {t.split(' · ')[0] for t, _ in secciones('formas.md')}
    assert hechos - {'otros', 'sin'} == {p for p in c if c[p] > 1}, ('formas.md', hechos ^ {p for p in c if c[p] > 1})
    return ({'id': 'forma', 'titulo': 'Forma', 'nota': fijo('Forma'), 'grupos': grupos},
            {str(n): p for n, p in pat.items()})


def las_cifras(P, T):
    """Los apartados de la vista «Las cifras» (libro/datos.html?s=cifras): [{id, titulo, texto, barras: [{titulo, total,
    filas: [[etiqueta, cuenta]]}]}], en el orden en que se muestran. Las frases se arman aquí con lo calculado; comprobar()
    exige que cada gráfico sume su total. P: la tablilla de los 99. Lee además build/noventa.json (los saltos),
    datos/coran_nombres.json y raices_noventa.js."""
    from collections import Counter
    import statistics
    import ejemplos
    from sellos import FAMILIAS, flechas, pasos
    PR = os.path.join(AQUI, '..')
    B = json.load(open(os.path.join(PR, 'build', 'noventa.json'), encoding='utf-8'))
    CO = json.load(open(os.path.join(PR, 'datos', 'coran_nombres.json'), encoding='utf-8'))['nombres']
    rz = open(os.path.join(AQUI, 'raices_noventa.js'), encoding='utf-8').read()
    RZ = json.loads(rz[rz.index('=') + 1:rz.rindex(';')])
    N = sorted(P['nombres'], key=lambda x: x['n'])
    CAS = len(P['tablilla']) ** 2
    nb = {x['tr']: x for x in B['nombres']}
    nom = lambda x: f'<a href="../tablilla.html?n={x["n"]}"><i>{x["tr"]}</i></a>'   # su ficha en la tablilla (desde libro/datos.html)
    y = lambda xs: ', '.join(xs[:-1]) + ' y ' + xs[-1] if len(xs) > 1 else ''.join(xs)
    mil = lambda k: f'{k:,}'.replace(',', ' ') if k >= 10000 else str(k)
    dec = lambda f: (str(int(f)) if f == int(f) else f'{f:.1f}'.replace('.', ','))
    def tramos(vals, cortes, nombres):   # cortes: el mayor de cada tramo; el último tramo, lo que queda
        c = Counter(next((i for i, k in enumerate(cortes) if v <= k), len(cortes)) for v in vals)
        return [[t, c.get(i, 0)] for i, t in enumerate(nombres)]
    def uno(xs, f):   # el que más: max(), y que no empate con otro (si empata, la frase tiene que cambiar)
        m = max(xs, key=f)
        assert sum(1 for x in xs if f(x) == f(m)) == 1, m
        return m
    barra = lambda titulo, filas, total: {'titulo': titulo, 'total': total, 'filas': filas}
    out = []

    v = {x['tr']: x['valor'] for x in N}
    amin, amax = min(N, key=lambda x: x['valor']), max(N, key=lambda x: x['valor'])
    cv = Counter(v.values())
    tres = sorted(k for k, c in cv.items() if c >= 3)
    out.append({'id': 'valores', 'titulo': 'Los valores', 'texto':
        f"<p>Del {amin['valor']} de {nom(amin)} al {amax['valor']} de {nom(amax)}. Los {len(N)} suman {mil(sum(v.values()))}; "
        f"la media es {dec(round(statistics.mean(v.values()), 1))} y la mediana, {dec(statistics.median(v.values()))}: "
        f"unos pocos valores muy altos tiran de la media hacia arriba. {sum(1 for k in v.values() if k % 2 == 0)} son pares. "
        f"{sum(1 for c in cv.values() if c > 1)} valores los comparten dos o más Nombres "
        f"({sum(c for c in cv.values() if c > 1)} en total), y {'dos' if len(tres) == 2 else len(tres)} los comparten tres: "
        + y([f"el {k} ({y([nom(x) for x in N if x['valor'] == k])})" for k in tres]) + '.</p>',
        'barras': [barra('Nombres por su valor', tramos(v.values(), [99, 199, 299, 399, 499, 599, 699, 799, 899, 999],
                   ['1–99'] + [f'{i}00–{i}99' for i in range(1, 10)] + ['1000 o más']), len(N))]})

    lon = Counter(len(x['camino']) for x in N)
    largo = uno(N, lambda x: len(x['camino']))
    out.append({'id': 'longitud', 'titulo': 'La longitud', 'texto':
        f"<p>Con la ortografía de la regla 1, {lon[4]} de los {len(N)} tienen cuatro letras. Los más cortos tienen dos: "
        f"{y([nom(x) for x in N if len(x['camino']) == 2])}; el más largo, {nom(largo)}, {len(largo['camino'])}. "
        f"Entre todos, {sum(len(x['camino']) for x in N)} letras.</p>",
        'barras': [barra('Nombres por su número de letras', [[f'{k} letras', lon[k]] for k in sorted(lon)], len(N))]})

    NC = [x for x in N if x['tr'] in CO]   # los doce del capítulo 558 no están en el sitio de estudio del Corán
    tal = {x['tr']: len(CO[x['tr']]['tal']) for x in NC}
    ninguna = [x for x in NC if not CO[x['tr']]['tal'] and not CO[x['tr']]['raiz']]
    orden = sorted(NC, key=lambda x: -tal[x['tr']])
    top = [x for x in orden if tal[x['tr']] >= tal[orden[4]['tr']]]
    out.append({'id': 'coran', 'titulo': 'En el Corán', 'texto':
        "<p>Se cuenta en cuántas aleyas escribe el Corán cada Nombre tal cual, dicho de Dios; la ficha de cada uno las da "
        + (f"todas, menos la de los {len(N) - len(NC)} del capítulo 558 de las <i>Futūḥāt</i>, que el sitio de estudio del Corán no tiene. "
           f"De los otros {len(NC)}, " if len(NC) < len(N) else f"todas. De los {len(NC)}, ")
        + f"{sum(1 for k in tal.values() if not k)} no salen nunca tal cual; de ellos, {len(ninguna)} tampoco con otra palabra "
        f"de su raíz dicha de Dios, y vienen de la lista del hadiz: {y([nom(x) for x in ninguna])}. Los que más: "
        + y([f"{nom(x)} ({tal[x['tr']]}{', contando la palabra «Allāh» en cualquier aleya' if x['tr'] == 'Allāh' else ''})"
             for x in top]) + '.</p>',
        'barras': [barra('Nombres por las aleyas que los dicen tal cual', tramos(tal.values(), [0, 1, 9, 99],
                   ['nunca', 'una', '2–9', '10–99', '100 o más']), len(NC))]})

    pasan = Counter(tuple(p) for x in N for p in x['camino'])
    cc = Counter(pasan.values())
    out.append({'id': 'casillas', 'titulo': 'Las casillas', 'texto':
        f"<p>De las {CAS} casillas, {cc[1]} son de un solo Nombre y {CAS - cc[1]} las comparten dos o más: "
        + y([f"{cc[k]} de {['', '', 'dos', 'tres', 'cuatro', 'cinco', 'seis', 'siete', 'ocho'][k]}" for k in sorted(cc) if k > 1])
        + f". Así caben en {CAS} casillas las {sum(pasan.values())} letras de los Nombres.</p>",
        'barras': [barra('Casillas por los Nombres que pasan por cada una', [[f"{k} {'Nombre' if k == 1 else 'Nombres'}", cc[k]]
                   for k in sorted(cc)], CAS)]})

    sal = {x['tr']: nb[x['tr']]['salto'] for x in N}
    assert sum(sal.values()) == B['saltos']
    mas = uno(N, lambda x: sal[x['tr']])
    en_su = sum(1 for k in sal.values() if not k)
    out.append({'id': 'salto', 'titulo': 'La casilla de su valor', 'texto':
        f"<p>La regla 2 da a cada Nombre la casilla que señala su valor. {en_su} parten de ella; los otros {len(N) - en_su}, de "
        f"una de las siguientes en la cuenta, y entre todos saltan {B['saltos']} casillas. El que más salta, {nom(mas)}, "
        f"{sal[mas['tr']]}.</p>",
        'barras': [barra('Nombres por las casillas que saltan', tramos(sal.values(), [0, 9, 49, 99],
                   ['ninguna', '1–9', '10–49', '50–99', '100 o más']), len(N))]})

    mot = Counter()
    for x in N:
        for q in ejemplos.pasos(x['n'])['pasos']:
            mot['giro' if q['motivo'].startswith('giro') else q['motivo']] += 1
    fl = Counter(f for x in N for f in flechas(pasos(x)))
    FL = '↑↗→↘↓↙←↖'
    fo = sorted(FL, key=lambda f: -fl[f])
    assert fl[fo[0]] > fl[fo[1]] and fl[fo[-1]] < fl[fo[-2]]
    out.append({'id': 'pasos', 'titulo': 'Los pasos', 'texto':
        f"<p>Las {sum(len(x['camino']) for x in N)} letras dan {sum(mot.values())} pasos de casilla en casilla, uno menos "
        f"que letras en cada Nombre. La regla 3 los decide así: {mot['cruce']} van a una vecina que ya tenía su letra (un "
        f"cruce), {mot['su dirección']} toman la dirección que da el valor de la letra y {mot['giro']}, una de las siguientes "
        f"en el giro. La flecha más frecuente es {fo[0]} ({fl[fo[0]]}); la que menos, {fo[-1]} ({fl[fo[-1]]}).</p>",
        'barras': [barra('Los pasos, por lo que los decide', [['un cruce', mot['cruce']], ['su dirección', mot['su dirección']],
                   ['un giro', mot['giro']]], sum(mot.values())),
                   barra('Los pasos, por su flecha', [[f, fl[f]] for f in FL], sum(fl.values()))]})

    to = Counter(len(x['toca']) for x in N)
    mt = max(len(x['toca']) for x in N)
    mas_ = [x for x in N if len(x['toca']) == mt]   # pueden empatar (con la lista de 166, al-Ḥamīd y al-Muŷīb)
    out.append({'id': 'cruces', 'titulo': 'Los cruces', 'texto':
        f"<p>Dos Nombres se tocan si comparten una casilla. Cada uno toca de media a "
        f"{dec(round(sum(len(x['toca']) for x in N) / len(N), 1))} otros. {to[0]} no tocan a ninguno: "
        f"{y([nom(x) for x in N if not x['toca']])}; " + (f"el que más, {nom(mas_[0])}, a {mt}.</p>" if len(mas_) == 1 else
        f"los que más, {y([nom(x) for x in mas_])}, a {mt} cada uno.</p>"),
        'barras': [barra('Nombres por los Nombres que tocan', [[str(k), to[k]] for k in range(max(to) + 1)], len(N))]})

    ec = Counter(len(x['ecos']) for x in N)
    mas = uno(N, lambda x: len(x['ecos']))
    out.append({'id': 'ecos', 'titulo': 'Los ecos', 'texto':
        f"<p>Un eco es otra lectura del Nombre en la tablilla terminada, fuera de su camino. {len(N) - ec[0]} Nombres tienen "
        f"alguno, {sum(len(x['ecos']) for x in N)} entre todos; {ec[0]} no tienen ninguno. El que más, {nom(mas)}, "
        f"{len(mas['ecos'])}.</p>",
        'barras': [barra('Nombres por sus ecos', [[str(k), ec[k]] for k in sorted(ec)], len(N))]})

    fa = Counter(x['familia'] for x in N)
    con = sum(1 for x in N if x['grupo'])
    out.append({'id': 'sellos', 'titulo': 'Los sellos', 'texto':
        "<p>El sello es la figura del camino, paso a paso. Por cómo dobla el trazo: "
        + y([f"{fa[f]} {f}" for f in FAMILIAS]) + f". {con} comparten su figura con otro, salvo un giro, un espejo o el "
        f"sentido de la marcha, en {len(P['grupos'])} grupos de semejantes (el mayor, de "
        f"{max(len(g['nombres']) for g in P['grupos'])}); {len(N) - con} son únicos.</p>",
        'barras': [barra('Nombres por la familia de su sello', [[f, fa[f]] for f in FAMILIAS], len(N))]})

    pl = Counter((T[x['tr']]['planeta'] or [None])[0] for x in N)
    el = Counter(T[x['tr']]['elemento'] for x in N)
    ca = Counter(c[1] for x in N for c in T[x['tr']]['cartas'] or [])
    rom = {c[1]: c[0] for x in N for c in T[x['tr']]['cartas'] or []}
    sin_carta = sum(1 for x in N if not T[x['tr']]['cartas'])
    varias = sum(1 for x in N if len(T[x['tr']]['cartas'] or []) > 1)
    po = sorted(PLANETAS, key=lambda p: -pl[p])
    cmax = max(ca.values())
    cos = sorted((c for c in ca if ca[c] == cmax), key=lambda c: ROMANOS[rom[c]])   # pueden empatar
    art = lambda p: {'Sol': 'el Sol', 'Luna': 'la Luna'}.get(p, p)
    extremo = lambda k: [art(p) for p in PLANETAS if pl[p] == k]
    pmax, pmin = extremo(pl[po[0]]), extremo(pl[po[-1]])
    out.append({'id': 'grupos', 'titulo': 'El cielo, los elementos y los arcanos', 'texto':
        f"<p>En el reparto de los planetas, {y(pmax)} {'es el planeta' if len(pmax) == 1 else 'son los planetas'} que "
        f"más Nombres reúne{'' if len(pmax) == 1 else 'n'} ({pl[po[0]]}) y {y(pmin)} {'el' if len(pmin) == 1 else 'los'} que "
        f"menos ({pl[po[-1]]}); {pl[None]} no tienen planeta. Por el elemento: "
        + y([f"{e} {el[e]}" for e in sorted(ELEMENTOS, key=lambda e: -el[e])]) + ". En los arcanos, "
        f"{len(N) - sin_carta} tienen al menos una carta y {varias}, más de una; " + (f"la carta con más Nombres es {rom[cos[0]]} · {cos[0]} ({cmax})" if len(cos) == 1 else
        f"las cartas con más Nombres son {y([f'{rom[c]} · {c}' for c in cos])}, con {cmax} cada una") + ".</p>",
        'barras': [barra('Nombres por planeta', [[p, pl[p]] for p in PLANETAS] + [['sin planeta', pl[None]]], len(N)),
                   barra('Nombres por elemento', [[e, el[e]] for e in ELEMENTOS], len(N)),
                   barra('Nombres por carta', [[f'{rom[c]} · {c}', ca[c]] for c in sorted(ca, key=lambda c: ROMANOS[rom[c]])]
                         + [['sin carta', sin_carta]], len(N))]})

    AG, SI, FU = raices(P), raices_del_sitio(P), raices_futuhat(P)
    R = {x['n']: AG[x['n']] or SI.get(x['n']) or FU.get(x['n']) for x in N}
    cr = Counter(r for r in R.values() if r)
    tam = Counter(cr[R[x['n']]] if R[x['n']] else 0 for x in N)
    tops = [r for r in cr if cr[r] == max(cr.values())]
    m = [len(RZ['raices'])] + [sum(1 for x in RZ['mas'] if x['m'] == k) for k in (1, 2)]
    out.append({'id': 'raices', 'titulo': 'Las raíces', 'texto':
        f"<p>La raíz de cada Nombre es la que da este libro, completada donde faltaba con la del sitio de "
        f"estudio del Corán. {sum(1 for k in cr.values() if k == 1)} raíces dan un solo Nombre y "
        f"{sum(1 for k in cr.values() if k > 1)} las comparten dos o más; "
        + (f"las que más, con {cr[tops[0]]} cada una, " if len(tops) > 1 else f"la que más, con {cr[tops[0]]}, ")
        + y([f"<bdi lang=\"ar\">{r}</bdi> ({y([nom(x) for x in N if R[x['n']] == r])})" for r in tops])
        + f". {tam[0]} compuestos "
        f"quedan sin raíz. En la tablilla se leen además {sum(m)} de las {RZ['total']} raíces de tres letras del Corán: "
        f"{m[0]} letra a letra, {m[1]} más como se escriben y {m[2]} más como palabra "
        f"(<a href=\"../tablilla.html?t=raices99\">la capa de raíces</a>).</p>",
        'barras': [barra('Nombres por los que comparten su raíz', [['raíz propia', tam[1]]] +
                         [[f'la comparten {k}', tam[k]] for k in sorted(tam) if k > 1] + [['sin raíz', tam[0]]], len(N)),
                   barra('Raíces del Corán que se leen en la tablilla', [['letra a letra', m[0]], ['además, como se escribe', m[1]],
                         ['además, como palabra', m[2]]], sum(m))]})
    return out


def construir(P, T, P99):
    N = sorted(P['nombres'], key=lambda x: x['n'])
    AG, SI, FU = raices(P), raices_del_sitio(P), raices_futuhat(P)
    R = {n: AG[n] or SI.get(n) or FU.get(n) for n in AG}   # el Apéndice G manda; lo que deja en blanco, del sitio; los del cap. 558, del cuaderno
    del_sitio = sorted(n for n in R if not AG[n] and SI.get(n))
    por = lambda f: {k: [x['n'] for x in N if f(x) == k] for k in dict.fromkeys(f(x) for x in N)}
    rz = por(lambda x: R[x['n']])
    solos = [v[0] for k, v in rz.items() if k and len(v) == 1]
    raiz = [grupo(k, v) for k, v in sorted(rz.items(), key=lambda kv: kv[0] or '') if k and len(v) > 1]
    marca = lambda n: ' (del sitio)' if n in del_sitio else ' (de este libro)' if n in FU else ''
    for g in raiz:
        for m in g['nombres']:
            m['nota'] = ('raíz del sitio de estudio del Corán' if m['n'] in del_sitio else
                         'raíz fijada por este libro (capítulo 558)' if m['n'] in FU else '')
    raiz += [grupo('Raíces de un solo Nombre', solos, nota={n: R[n] + marca(n) for n in solos}),
             grupo('Raíz pendiente', rz.get(None, []), fijo('Raíz pendiente'))]
    pl = por(lambda x: (T[x['tr']]['planeta'] or [None])[0])
    el = por(lambda x: T[x['tr']]['elemento'])
    cartas = {}
    for x in N:
        for num, carta, papel in T[x['tr']]['cartas'] or []:
            cartas.setdefault((ROMANOS[num], f'{num} · {carta}'), {})[x['n']] = papel
    sin_carta = [x['n'] for x in N if not T[x['tr']]['cartas']]
    cifras = por(lambda x: len(str(x['valor'])))
    nl = por(lambda x: len(letras(x['ar'])))
    out = {
        'sistemas': [
            {'id': 'alfabetico', 'titulo': 'Alfabético', 'nota': '', 'grupos': [grupo('', [x['n'] for x in N])]},
            familias(P),
            semejantes(P),
            {'id': 'raiz', 'titulo': 'Raíz', 'nota': fijo('Raíz'), 'grupos': raiz},
            forma(P, R)[0],
            {'id': 'planeta', 'titulo': 'Planeta', 'nota': fijo('Planeta'),
             'grupos': [grupo(p, pl[p]) for p in PLANETAS] + [grupo('Sin planeta', pl.get(None, []))]},
            {'id': 'elemento', 'titulo': 'Elemento', 'nota': fijo('Elemento'),
             'grupos': [grupo(e.capitalize(), el[e]) for e in ELEMENTOS]},
            {'id': 'carta', 'titulo': 'Carta', 'nota': fijo('Carta'),
             'grupos': [grupo(t, v, nota=v) for (_, t), v in sorted(cartas.items())] + [grupo('Sin carta', sin_carta)]},
            {'id': 'valor', 'titulo': 'Valor', 'nota': fijo('Valor'),
             'grupos': [dict(grupo(t, []), nombres=[{'n': n, 'propuesta': False, 'nota': ''} for n in
                        sorted(cifras.get(k, []), key=lambda n: (N[n - 1]['valor'], n))])
                        for k, t in ((2, 'Decenas'), (3, 'Centenas'), (4, 'Millares')) if cifras.get(k)]},
            {'id': 'letras_n', 'titulo': 'Número de letras', 'nota': fijo('Número de letras'),
             'grupos': [grupo(f'{k} letras', nl[k]) for k in sorted(nl)]},
        ],
        'raiz': {str(n): r for n, r in R.items()}, 'raiz_sitio': del_sitio, 'forma': forma(P, R)[1],
        'letras': cuentas(P99, T), 'cifras': las_cifras(P99, T), 'curiosidades': curiosidades()[1], 'entrada_curiosidades': curiosidades()[0],
    }
    explicar(out['sistemas'])
    out['completos'] = completos(out['sistemas'], R, N)
    out['cercanos'] = cercanos(out, N)
    assert USADOS_FIJO == set(FIJO), f'significados/tablilla.md: apartados sin uso: {sorted(set(FIJO) - USADOS_FIJO)}'
    return out


def cercanos(L, N):
    """Los Nombres cercanos de cada uno, para su ficha (2026-12-26, a petición del usuario: «nombres relacionados por
    significado o por la tradición»): los de su grupo de semejantes (por el sentido), los de su familia de Meyer et al. (si
    lo pone allí este libro, se dice) y los de su raíz, con los 270. {tr: [[cómo, el grupo, [tr…]]…]}"""
    tr = {x['n']: x['tr'] for x in N}
    sis = {s_['id']: s_ for s_ in L['sistemas']}
    out = {}
    for id_, como in (('semejantes', 'Por el sentido'), ('familias', 'En su familia de Meyer et al.')):
        for g in sis[id_]['grupos']:
            if g['titulo'] == 'Sin semejante cercano':
                continue
            ms = [tr[m['n']] for m in g['nombres']] + [t for t, _ in g.get('fuera', [])]
            for m in g['nombres']:
                c = 'En su familia, por propuesta de este libro' if m['propuesta'] else como
                if len(ms) > 1:
                    out.setdefault(tr[m['n']], []).append([c, g['titulo'], [t for t in ms if t != tr[m['n']]]])
    for g in L['completos']['raiz']:
        if g['titulo'] in ('Raíces de un solo Nombre', 'Raíz pendiente'):
            continue
        ms = [tr[m['n']] for m in g['nombres']] + [t for t, _ in g['fuera']]
        for t in ms:
            out.setdefault(t, []).append(['De la misma raíz', g['titulo'], [u for u in ms if u != t]])
    assert len(out) > 150 and all(t in out for t in ('al-Gaffār', 'al-Raḥmān')), len(out)
    return out


# la de los 99 lee cada agrupación con los 270 (265 hasta el 2027-01-01; 2026-12-22, a petición del usuario: «para que todas las categorias esten
# completas»): los del umbral, los cuatro que el Corán dice de Dios tal cual y los cinco de Meyer et al. (datos/umbral.json, coranicos.json y meyer_mas.json)
# entran por sus letras, su valor, su elemento, su raíz y su molde; tabla.js los pone aparte, «Fuera de esta tablilla».
# Por la raíz los grupos se rehacen con todos: los del umbral que comparten raíz hacen grupo, y al-Jallāq va con al-Jāliq.
def completos(S, R, N):
    from elementos import elemento_y_escalon
    umb = json.load(open(os.path.join(AQUI, '..', 'datos', 'umbral.json'), encoding='utf-8'))
    cor = [c for f in ('coranicos', 'meyer_mas') for c in json.load(open(os.path.join(AQUI, '..', 'datos', f'{f}.json'), encoding='utf-8'))['nombres']]
    E = [{'tr': w['tr'], 'ls': w['letras'], 'valor': int(w['valor']), 'elemento': w['elemento'],
          'raiz': ' '.join(w['raiz_ar'].replace('ء', 'أ'))} for w in umb]
    E += [{'tr': c['tr'], 'ls': letras(c['ar']), 'valor': sum(ABJAD[l] for l in letras(c['ar'])),
           'elemento': elemento_y_escalon({'tr': c['tr'], 'ar': c['ar']})[0], 'raiz': c['raiz_ar'].replace('ء', 'أ')} for c in cor]
    assert len(E) == 104 and len({x['tr'] for x in E}) == 104
    sis = {x['id']: x for x in S}
    por_titulo = lambda id_, f: {g['titulo']: [x for x in E if f(x) == g['titulo']] for g in sis[id_]['grupos']}
    out = {}
    for id_, f in (('valor', lambda x: {2: 'Decenas', 3: 'Centenas', 4: 'Millares'}[len(str(x['valor']))]),
                   ('letras_n', lambda x: f"{len(x['ls'])} letras"), ('elemento', lambda x: x['elemento'].capitalize())):
        de = por_titulo(id_, f)
        assert sum(map(len, de.values())) == len(E), f'{id_}: alguno de fuera sin grupo'
        out[id_] = [g | {'fuera': [[x['tr'], ''] for x in sorted(de[g['titulo']], key=lambda x: (x['valor'], x['tr']))]}
                    for g in sis[id_]['grupos']]
    for g in out['elemento']:      # el texto cuenta los 270 del grupo (lecturas.md, «Por el elemento»)
        assert f"Reúne {len(g['nombres']) + len(g['fuera'])} Nombres" in g['texto'], f"lecturas.md, Por el elemento · {g['titulo']}: la cifra"
    # la raíz: un grupo por cada raíz de dos o más de los 270; los demás, en «Raíces de un solo Nombre»
    rc = {r['raiz']: r for r in json.load(open(os.path.join(AQUI, '..', 'datos', 'raices_coranicas.json'), encoding='utf-8'))['raices']}
    viejos = {g['titulo']: g for g in sis['raiz']['grupos']}
    solos_l = {m['n']: m for m in viejos['Raíces de un solo Nombre']['nombres']}
    todos = {}
    for g in sis['raiz']['grupos']:
        if g['titulo'] not in ('Raíces de un solo Nombre', 'Raíz pendiente'):
            todos.setdefault(g['titulo'], ([], []))[0].extend(g['nombres'])
    for n, m in solos_l.items():
        todos.setdefault(R[n], ([], []))[0].append(m)
    for x in E:
        todos.setdefault(x['raiz'], ([], []))[1].append(x)
    raiz, solos, solos_f = [], [], []
    for r, (ls, fs) in sorted(todos.items()):
        if len(ls) + len(fs) == 1:
            solos += ls
            solos_f += [[x['tr'], x['raiz']] for x in fs]
            continue
        k = rc[r.replace(' ', '')] if r not in viejos else None
        texto = viejos[r]['texto'] if r in viejos else (
            html(f"**{k['sentido'][0].upper() + k['sentido'][1:]}.** {k['explicacion']} (sitio de estudio del Corán)"))
        raiz.append({'titulo': r, 'texto': texto, 'aparte': [],
                     'nombres': [m | {'nota': ''} if m['n'] in solos_l else m for m in sorted(ls, key=lambda m: m['n'])],
                     'fuera': [[x['tr'], ''] for x in sorted(fs, key=lambda x: x['tr'])]})
    raiz += [viejos['Raíces de un solo Nombre'] | {'nombres': sorted(solos, key=lambda m: m['n']), 'fuera': solos_f},
             viejos['Raíz pendiente'] | {'fuera': []}]
    assert sum(len(g['nombres']) for g in raiz) == len(N) and sum(len(g['fuera']) for g in raiz) == len(E)
    assert any(g['titulo'] == 'خ ل ق' for g in raiz) and sum(1 for g in raiz if g['titulo'] not in viejos) == 11
    n_solos = len(raiz[-2]['nombres']) + len(raiz[-2]['fuera'])
    multi = raiz[:-2]
    assert (f"De las {len(multi) + n_solos} raíces de la lista, {n_solos} dan un solo Nombre; las otras {len(multi)} reúnen a "
            f"{sum(len(g['nombres']) + len(g['fuera']) for g in multi)}") in raiz[-2]['texto'], 'lecturas.md, Raíces de un solo Nombre: las cifras'
    out['raiz'] = raiz
    # el molde: los de fuera que caen en un molde que tiene su texto (formas.md); los demás moldes, sin cotejar, se quedan fuera
    # shortcut: 9 del umbral con un molde que la lista no tiene (fuʿlān, fiʿlān, mustafʿal, fayʿil, mafʿūl, fuʿʿūl, faʿlal) y los
    # dos adjetivos de relación, al-Abadī y al-Azalī (-ī), no entran; escribir su texto en formas.md para que entren. Cuatro, a mano: la superficie de una raíz débil sobre su molde
    DEBILES = {'al-Aʿlā': 'afʿal', 'Dāʾim': 'fāʿil', 'Mujtār': 'muftaʿil', 'Murtāḥ': 'muftaʿil'}
    pat = {x['tr']: DEBILES.get(x['tr']) or formas.patron(x['tr'], x['raiz']) for x in E}
    out['forma'] = [g | {'fuera': [[t, ''] for t in sorted(pat) if pat[t] == g['titulo'].split(' · ')[0]]}
                    for g in next(s_ for s_ in S if s_['id'] == 'forma')['grupos']]
    assert sum(len(g['fuera']) for g in out['forma']) == 93, sum(len(g['fuera']) for g in out['forma'])
    return out


# la explicación de cada grupo de cuatro agrupaciones (petición del usuario, 2026-12-16): a mano en
# significados/lecturas.md, «## Por el valor · Decenas», con el título que tabla.js da a la lectura; los grupos de una
# raíz, si no lo tienen a mano, con el sentido y la explicación que les da el sitio de estudio del Corán
TITULO_L = {'valor': 'Por el valor', 'letras_n': 'Por el número de letras', 'elemento': 'Por el elemento', 'raiz': 'Por la raíz'}


def explicar(sistemas):
    ex = {re.sub(r'\s+', ' ', t.strip()): c for t, c in secciones('lecturas.md') if t.startswith('Por ')}
    rc = {r['raiz']: r for r in json.load(open(os.path.join(AQUI, '..', 'datos', 'raices_coranicas.json'), encoding='utf-8'))['raices']}
    usadas = set()
    for s in sistemas:
        if s['id'] not in TITULO_L:
            continue
        for g in s['grupos']:
            k = f"{TITULO_L[s['id']]} · {g['titulo']}"
            r = rc.get(g['titulo'].replace(' ', '').replace('ء', 'أ'))
            if k in ex:
                usadas.add(k)
                g['texto'] = html(ex[k])
            elif s['id'] == 'raiz' and r:
                g['texto'] = html(f"**{r['sentido'][0].upper() + r['sentido'][1:]}.** {r['explicacion']} "
                                  f"(sitio de estudio del Corán)")
            assert g['texto'], f'lecturas.md: falta «## {k}»'
    assert usadas == set(ex), f'lecturas.md: apartados sin grupo: {sorted(set(ex) - usadas)}'


def citas_sin_fuente(*archivos):
    """Las citas «…» de los textos que no están en el corpus local: el del libro (scripts/citas.py) más Physicians
    en español, al-Tilimsānī y Agrippa en español. Las cortas (menos de 12 caracteres) no se buscan."""
    sys.path.insert(0, os.path.join(AQUI, '..', 'scripts'))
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
    tiene que aparecer en el párrafo de curiosidades.md con ese id. P: la tablilla de los 99 (desde el 2026-12-22, la
    única del libro); lo que mira la lista entera, de ../build/lista.json."""
    from collections import defaultdict, Counter
    import itertools
    import ejemplos
    from sellos import flechas, pasos as spasos
    from tabula import coord
    ns = sorted(P['nombres'], key=lambda x: x['n'])
    L = P['lado']
    LI = json.load(open(os.path.join(AQUI, '..', 'build', 'lista.json'), encoding='utf-8'))['nombres']
    VL = {x['tr']: x['valor'] for x in LI}
    BASM = json.load(open(os.path.join(AQUI, '..', 'datos', 'basmala.json'), encoding='utf-8'))
    v = {x['tr']: x['valor'] for x in ns}
    ls = {x['tr']: ''.join(letras(x['ar'])) for x in ns}
    pasan = defaultdict(set)
    for x in ns:
        for r, c in x['camino']:
            pasan[(r, c)].add(x['tr'])
    f = lambda r, c: (P['tablilla'][r][c], sorted(pasan[(r, c)]))
    anagramas = defaultdict(list)   # en la lista entera
    for x in LI:
        anagramas[''.join(sorted(letras(x['ar'])))].append(x['tr'])
    ana = [g for g in anagramas.values() if len(g) > 1]
    primo = lambda k: k > 1 and all(k % i for i in range(2, int(k ** .5) + 1))
    AGRIPPA = [[4, 14, 15, 1], [9, 7, 6, 12], [5, 11, 10, 8], [16, 2, 3, 13]]           # Agrippa, II, 22
    BUNI = [[25, 45, 47, 19], [35, 31, 29, 41], [27, 39, 37, 33], [49, 21, 23, 43]]     # Coullaut, 2009, p. 879
    rz = open(os.path.join(AQUI, 'raices_noventa.js'), encoding='utf-8').read()   # la capa de raíces de los 99 (raices.py noventa va antes)
    RZ = json.loads(rz[rz.index('=') + 1:rz.rindex(';')])
    tm = RZ['testigo_maneras']   # las tres maneras de leer, cada una con su testigo
    pct = round(100 * sum(x['v'] for x in RZ['raices'] + RZ['mas']) / RZ['veces_total'])
    mot = Counter('giro' if q['motivo'].startswith('giro') else q['motivo'] for x in ns for q in ejemplos.pasos(x['n'])['pasos'])
    fl = Counter(fx for x in ns for fx in flechas(spasos(x)))
    CO = json.load(open(os.path.join(AQUI, '..', 'datos', 'coran_nombres.json'), encoding='utf-8'))['nombres']
    tal = {x['tr']: len(CO[x['tr']]['tal']) for x in ns if x['tr'] in CO}
    toca = sorted(ns, key=lambda x: -len(x['toca']))
    porl = sorted(ns, key=lambda x: -len(x['toca']) / len(x['camino']))   # los que más tocan para sus letras
    cv = Counter(v.values())
    tl = sum(len(ls[t]) for t in ls)
    return {
        'extremos': ([min(v, key=v.get), min(v.values()), max(v, key=v.get), max(v.values())], ['al-Aḥad', 13, 'al-Jāfiḍ', 1481]),
        'suma': (sum(v.values()), 33801),
        'uno': ([v['al-Wāḥid'], len(BASM)], [19, 19]),
        'allah': ([VL['Allāh'], [t for t in v if v[t] == VL['Allāh']], 'Allāh' in v, [x['tr'] for x in LI if x['valor'] == VL['Allāh']]],
                  [66, ['al-Wakīl'], False, ['Allāh', 'Nāhī', 'al-Wakīl']]),
        'cuenta': ([t for t in v if v[t] == len(ns)] + [len(ns), sum(map(int, str(len(ns))))] + [t for t in v if v[t] == sum(map(int, str(len(ns))))],
                   [99, 18, 'al-Ḥayy']),
        'luz': ([t for t in v if int(v[t] ** .5) ** 2 == v[t]] + [v['al-Nūr'], 16], ['al-Nūr', 256, 16]),
        'diecinueve': ([t for t in sorted(v, key=v.get) if v[t] % 19 == 0], ['al-Wāḥid', 'al-Maŷīd', 'al-Ŷāmiʿ', 'al-Muqsiṭ', 'al-Mutaʿālī']),
        'suras': ([v['al-Ŷāmiʿ'], v['al-Ŷāmiʿ'] // 19], [114, 6]),
        'mismo': ([sum(1 for c in cv.values() if c > 1), max(cv.values()) == 2] + [sorted(t for t in v if v[t] == k) for k in (298, 1100)],
                  [7, True, ['al-Raḥmān', 'al-Ṣabūr'], ['al-Mugnī', 'Ḏū l-Ŷalāl wa-l-Ikrām']]),
        'anagramas': ([len(ana), sum(1 for g in ana if any(t in v for t in g)), max(sum(t in v for t in g) for g in ana) == 1] + sorted(sorted(g) for g in ana),
                      [12, 7, True] + sorted(sorted(g) for g in [['al-Abadī', 'al-Bādiʾ'], ['al-Mulhim', 'Mumhil'], ['al-Barr', 'al-Rabb'], ['al-Gaffār', 'al-Gāfir'], ['al-Ḥalīm', 'Muḥīl'],
                                                              ['al-Jāliq', 'al-Jallāq'], ['al-Qahhār', 'al-Qāhir'], ['al-Qarīb', 'al-Raqīb'],
                                                              ['al-Rāziq', 'al-Razzāq'], ['al-ʿĀlim', 'al-ʿAllām'], ['Qāsim', 'Sāmiq'], ['Sātir', 'Sattār']])),
        'dentro': (sorted((a, b) for a, b in itertools.permutations(ls, 2) if len(ls[a]) >= 3 and ls[a] in ls[b]),
                   sorted([('al-Aḥad', 'al-Wāḥid'), ('al-Ganī', 'al-Mugnī'), ('al-Malik', 'Mālik al-Mulk'), ('al-ʿAlī', 'al-ʿAlīm')])),
        'dobles': ([v['al-Muʾmin'], v['al-Ḥakam'], v['al-Muḥyī'], v['al-Raḥīm'], v['al-Laṭīf'], v['al-Kabīr'], v['al-Qawiyy']],
                   [136, 68, 68, 258, 129, 232, 116]),
        'jupiter': ([v['al-Muʾmin'], sum(map(sum, AGRIPPA)), {sum(r) for r in AGRIPPA} == {34}, {sum(r) for r in BUNI} == {136},
                     BUNI == [[2 * k + 17 for k in r] for r in AGRIPPA]], [136, 136, True, True, True]),
        'primos': ([sum(primo(k) for k in v.values()), len(ns), min((t for t in v if primo(v[t])), key=v.get), v['al-Aḥad'], tl, primo(tl)],
                   [10, 99, 'al-Aḥad', 13, 397, True]),
        'basmala': ([sum(ABJAD[l] for l in BASM), len(BASM), [t for t in v if v[t] == 786]] + sorted(sorted(p) for p in itertools.combinations(v, 2) if v[p[0]] + v[p[1]] == 786),
                    [786, 19, []] + sorted(sorted(p) for p in [('al-Bāʿiṯ', 'al-Bāriʾ'), ('al-Jāliq', 'al-Muŷīb'), ('al-Muntaqim', 'al-Qayyūm'),
                                                               ('al-Muʿīd', 'al-Mutakabbir'), ('al-ʿAfuww', 'al-Muntaqim')])),
        'esquinas': ([f(0, L - 1), f(L - 1, L - 1), f(0, 0), f(L - 1, 0)],
                     [('م', ['al-Muqsiṭ', 'al-Muḏill', 'al-Māniʿ']), ('ي', ['al-Jabīr']), ('ع', ['al-Samīʿ']), ('س', ['al-Quddūs'])]),
        'centro': ([f(L // 2 - 1, L // 2), f(L // 2 - 1, L // 2 - 1), f(L // 2, L // 2), f(L // 2, L // 2 - 1)],   # la 7·7, la 7·8, la 8·7 y la 8·8
                   [('ف', ['al-Gaffār']), ('غ', ['al-Gaffār']), ('م', ['al-Malik']), ('ر', ['al-Baṣīr', 'al-Muṣawwir', 'al-Šakūr', 'al-Ṣabūr'])]),
        'seis': (sorted((len(g), coord(p, L), sorted(g)) for p, g in pasan.items() if len(g) >= 5),
                 [(5, '11·10', ['al-Bāqī', 'al-Mutaʿālī', 'al-Rašīd', 'al-Šahīd', 'al-ʿAlī']),
                  (6, '6·5', ['al-Kabīr', 'al-Karīm', 'al-Wakīl', 'al-Wālī', 'al-Ḥakīm', 'al-Ḥasīb']),
                  (6, '9·3', ['al-Aḥad', 'al-Māŷid', 'al-Wadūd', 'al-Wāŷid', 'al-Wāḥid', 'al-Ḥamīd'])]),
        'mitad': ([sum(mot.values()), len(ns), mot['cruce'], sum(len(x['camino']) for x in ns), L ** 2, mot['su dirección'], mot['giro']],
                  [298, 99, 160, 397, 196, 56, 82]),
        'escritura': ([fl.most_common(1)[0][0], fl.most_common(1)[0][1], fl.most_common(2)[1][1] < fl.most_common(1)[0][1],
                       min(fl, key=fl.get), min(fl.values()), sum(fl.values())], ['↓', 45, True, '↙', 31, 298]),
        'solos': ([x['tr'] for x in ns if not x['toca']], ['al-Bāʿiṯ']),
        'majestad': ([toca[0]['tr'], len(toca[0]['toca']), len(toca[0]['camino']), len(toca[1]['toca']) < len(toca[0]['toca']),
                      porl[0]['tr'], len(porl[0]['toca']), len(porl[0]['camino']), len(porl[1]['toca']) / len(porl[1]['camino']) < 3],
                     ['Mālik al-Mulk', 14, 9, True, 'al-Aḥad', 9, 3, True]),
        'hadiz': ([len(tal), sum(1 for k in tal.values() if not k)] + [t for t in tal if not CO[t]['tal'] and not CO[t]['raiz']]
                  + [max(tal, key=tal.get), max(tal.values())], [99, 27, 'al-Jāfiḍ', 'al-Rašīd', 'al-Ṣabūr', 'al-ʿAlīm', 153]),
        'raices': ([tm[0]['real'], tm[1]['real'], tm[2]['real'], RZ['total'], pct, RZ['testigo']['n'], RZ['testigo']['media'],
                    RZ['testigo']['mayores'] == 0, tm[0]['max'], tm[2]['max'], tm[2]['max'] < tm[2]['real']],
                   [698, 900, 1310, 1608, 89, 200, 597, True, 694, 1250, True]),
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


def comprobar(L, P, P99):
    """Las comprobaciones de la lista: si una falla, no se escribe lista.js."""
    ns = {x['n'] for x in P['nombres']}
    porTr = {x['tr']: x['n'] for x in P['nombres']}
    porN = {x['n']: x['tr'] for x in P['nombres']}
    assert len(ns) == len(P['nombres']) == 166, len(ns)
    S = {s['id']: s for s in L['sistemas']}
    for k in ('alfabetico', 'raiz', 'planeta', 'elemento', 'carta', 'valor', 'letras_n'):
        vistos = [m['n'] for g in S[k]['grupos'] for m in g['nombres']]
        assert set(vistos) == ns, (k, ns - set(vistos))
        if k in ('alfabetico', 'valor', 'letras_n'):
            assert len(vistos) == len(ns), (k, len(vistos))
    assert set(L['raiz']) == {str(n) for n in ns}
    tit = [g['titulo'] for g in S['raiz']['grupos']]
    assert tit[-2:] == ['Raíces de un solo Nombre', 'Raíz pendiente'], tit[-2:]
    assert len(L['raiz_sitio']) == 4 and len(S['raiz']['grupos'][-1]['nombres']) == 2   # el sitio completa 4 (el Apéndice G de Nomina Dei, las demás desde el 2027-01-01); quedan 2 compuestos
    assert len({t for v in familias_ph.familias().values() for t in v}) == 91   # con al-Dahr (cap. 15), desde la lista de 166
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
    FUENTE = re.compile(r'TIL §|Meyer et al\.|Kašf|al-Tilimsānī|Futūḥāt')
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
    assert not (f := citas_sin_fuente('familias.md', 'semejantes.md', 'curiosidades.md', 'lecturas.md')), f
    Le = L['letras']   # las letras de la tablilla y de los Nombres
    assert len(Le['orden']) == 28 and set(Le['tablilla']) <= set(Le['orden']) and set(Le['nombres']) <= set(Le['orden'])
    assert sum(Le['tablilla'].values()) == Le['casillas'] == len(P99['tablilla']) ** 2 and sum(Le['nombres'].values()) == sum(len(x['camino']) for x in P99['nombres'])
    assert all(Le['valor'][l] and (Le['elemento'][l] or l == 'ا') for l in Le['orden'])
    Fo = S['forma']   # la forma de la palabra: cada Nombre en un grupo; cada molde con su texto y su fuente; y el Corpus de acuerdo
    vistos = [m['n'] for g in Fo['grupos'] for m in g['nombres']]
    assert sorted(vistos) == sorted(ns), 'forma: cada Nombre, una vez'
    assert all(re.search(r'sitio de estudio|Corpus', g['texto']) for g in Fo['grupos']), 'forma: un texto sin fuente'
    otros = next(g for g in Fo['grupos'] if g['titulo'].startswith('Moldes de un solo'))
    assert all(f"<i>{L['forma'][str(m['n'])]}</i>".lower() in otros['texto'].lower() for m in otros['nombres']), 'forma: molde sin nombrar'
    assert len(otros['nombres']) == 15 and len(Fo['grupos'][-1]['nombres']) == 3   # formas.md dice «Quince moldes» y «los dos compuestos» (más Allāh)
    PART = {'mufʿil': '4', 'mufaʿʿil': '2', 'muftaʿil': '8', 'mutafaʿʿil': '5', 'mutafāʿil': '6'}
    LE = json.load(open(os.path.join(AQUI, '..', 'datos', 'lemas_nombres.json'), encoding='utf-8'))['lemas']
    for n, f in L['forma'].items():
        le = LE.get(porN[int(n)])
        assert not le or not (f in PART or le['forma'] not in ('', '1')) or PART.get(f, '4' if f == 'ifʿāl' else None) == le['forma'], \
            ('forma y Corpus', porN[int(n)], f, le)
    Ci = L['cifras']   # las cifras: once apartados, y cada gráfico suma su total (las cartas no: un Nombre en varias)
    assert [c['id'] for c in Ci] == ['valores', 'longitud', 'coran', 'casillas', 'salto', 'pasos', 'cruces', 'ecos',
                                     'sellos', 'grupos', 'raices'], [c['id'] for c in Ci]
    NN = len(P99['nombres'])   # las cifras, de la tablilla de los 99
    PS = sum(len(x['camino']) - 1 for x in P99['nombres'])   # los pasos de todos los caminos
    totales = {'valores': [NN], 'longitud': [NN], 'coran': [None], 'casillas': [Le['casillas']], 'salto': [NN], 'pasos': [PS, PS],
               'cruces': [NN], 'ecos': [NN], 'sellos': [NN], 'grupos': [NN, NN, None], 'raices': [NN, None]}
    Cx = {c['id']: c['texto'] for c in Ci}   # el Corán solo cuenta lo dicho de Dios; las raíces de la capa se suman
    assert 'su raíz dicha de Dios' in Cx['coran'] and 'más como palabra' in Cx['raices']
    for c in Ci:
        assert c['texto'] and [b['total'] for b in c['barras']][:len(totales[c['id']])] == [t or b['total'] for t, b in
               zip(totales[c['id']], c['barras'])], c['id']
        for t, b in zip(totales[c['id']], c['barras']):
            assert t is None or sum(k for _, k in b['filas']) == t, (c['id'], b['titulo'], sum(k for _, k in b['filas']), t)
    C = {c['id']: c for c in L['curiosidades']}   # las curiosidades: cada cifra calculada, y dicha en su párrafo
    K = CIFRAS(P99)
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
    P, T, P99 = leer_datos()
    L = construir(P, T, P99)
    comprobar(L, P, P99)
    with open(os.path.join(AQUI, 'lista.js'), 'w', encoding='utf-8') as f:
        f.write('const LISTA = ' + json.dumps(L, ensure_ascii=False) + ';\n')
    print(', '.join(f"{s['id']}: {len(s['grupos'])}" for s in L['sistemas']))
