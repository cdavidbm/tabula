# Datos de la visualización (index.html): lee ../build/tabula.json (la principal), ../build/noventa.json (la de los 99 de
# la tradición), ../build/septenario.json (las siete
# planetarias) y ../build/elementos.json (las cuatro de los elementos). Da a cada Nombre un color de modo que dos Nombres
# que comparten casilla nunca coincidan y dos que se tocan (casillas vecinas) coincidan lo menos posible, le añade lo que
# se lee en él (sello, ecos, contrario, planeta, cartas) y arma las «lecturas» de la principal. Escribe datos.js:
# TABLILLAS, cada una con sus caminos y sus textos, y TEXTOS, lo que se lee de cada Nombre (una vez) y en qué tablillas
# está. Cada Nombre lleva su número (nombres.numero, el orden alfabético); las parejas de Physicians se dicen por su número
# en la lista (`lista`). Uso: python3 generar.py (tras scripts/tabula.py, septenario.py y elementos.py).
import itertools, json, os, random, re, sys, unicodedata
from collections import Counter, defaultdict

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', 'scripts'))
from sellos import FAMILIAS, analizar, familia, pasos, canon, relacion  # familias y semejantes
from ecos import ecos
from septenario import PLANETAS                                         # el cielo de Nomina Dei
from tabula import coord, letras
from elementos import DE, elemento, FILAS, CUALIDADES, predomina, elemento_y_escalon, SENTIDO
from nombres import leer, resto, numero

COLORES = 5   # al menos cinco; donde una casilla junta a más Nombres, tantos como ellos (tabla.js y estilo.css tienen siete)
BUILD = os.path.join(AQUI, '..', 'build')
D = json.load(open(os.path.join(BUILD, 'tabula.json'), encoding='utf-8'))
nom = D['nombres']
por = {x['n']: x for x in nom}
cas = {x['n']: {tuple(p) for p in x['camino']} for x in nom}
LISTA = leer() + resto()
assert len(nom) == len(LISTA) == 156 and not D['fuera'] and not D['alfabeto']


def colores(cas, ncol=COLORES):
    """Un color por Nombre: compartir casilla pesa 1000 (no debe repetir color); cada contacto de vecindad, 1. Búsqueda
    local desde 40 semillas: cada Nombre toma el color que menos choca con sus vecinos, hasta que nadie cambia. Si así
    no se evita que dos Nombres que se cruzan compartan color, se prueba con un color más."""
    peso = {}
    for a, b in itertools.combinations(cas, 2):
        if cas[a] & cas[b]:
            peso[a, b] = 1000
        else:
            k = sum(max(abs(p[0] - q[0]), abs(p[1] - q[1])) == 1 for p in cas[a] for q in cas[b])
            if k:
                peso[a, b] = k
    vecinos = {n: [] for n in cas}
    for (a, b), w in peso.items():
        vecinos[a].append((b, w))
        vecinos[b].append((a, w))

    def colorear(semilla):
        rnd = random.Random(semilla)
        col = {n: rnd.randrange(ncol) for n in cas}
        cambio = True
        while cambio:
            cambio = False
            for n in rnd.sample(list(cas), len(cas)):
                coste = [sum(w for m, w in vecinos[n] if col[m] == c) for c in range(ncol)]
                if coste[col[n]] > min(coste):
                    col[n], cambio = coste.index(min(coste)), True
        return sum(w for (a, b), w in peso.items() if col[a] == col[b]), col

    choques, col = min((colorear(s) for s in range(40)), key=lambda t: t[0])
    if any(col[a] == col[b] for (a, b), w in peso.items() if w == 1000):
        # sin coloreo con esos colores (la de los 99): uno más, hasta los siete de tabla.js y estilo.css
        assert ncol < 7, 'dos Nombres que se cruzan tienen el mismo color'
        return colores(cas, ncol + 1)
    return col, choques, peso


def ncolores(ns):
    """Tantos colores como Nombres juntos en una casilla, y al menos COLORES."""
    return max(COLORES, max(Counter(tuple(p) for x in ns for p in x['camino']).values()))


def semejantes(ns):
    """El grupo de semejantes de cada Nombre (numerado) y cómo se obtiene su sello del primero."""
    A = analizar(ns)
    return A, {n: (i + 1, r if j else None) for i, g in enumerate(A['grupos'])
               for j, (n, r) in enumerate(zip(g['nombres'], g['relacion']))}


def llano(s):
    # las series escriben al-Waliyy / al-Walī y al-ʿAfuww / al-ʿAfuw
    return unicodedata.normalize('NFC', s.replace('iyy', 'ī').replace('uww', 'uw')).lower()


def n_de(tr):
    return next(x['n'] for x in nom if llano(x['tr']) == llano(tr))


def dist(a, b):
    """Pasos de casilla en casilla, también en diagonal, entre las casillas más próximas de dos Nombres (0: se cruzan)."""
    return min(max(abs(p[0] - q[0]), abs(p[1] - q[1])) for p in cas[a] for q in cas[b])


planeta = {llano(t): [p, s] for p, s, l in PLANETAS for t in l}
# las parejas de contrarios que Physicians pone una tras otra (y al-Raḥmān y al-Raḥīm), por su número en la lista, y el
# Nombre que las reúne en Physicians
PAREJAS = [(1, 2), (20, 21), (22, 23), (24, 25), (58, 59), (60, 61), (70, 71), (72, 73), (74, 75), (80, 81), (89, 90), (91, 92)]
TERCERO = {(24, 25): ['Mālik al-Mulk'], (60, 61): ['al-Ḥayy'], (80, 81): ['al-ʿAdl'], (91, 92): ['al-Malik', 'Mālik al-Mulk'],
           (20, 21): ['al-Wāsiʿ']}
de_l = {x['lista']: x['n'] for x in nom}          # su número en la lista → su número
contrario = {a: b for la, lb in PAREJAS for a, b in ((de_l[la], de_l[lb]), (de_l[lb], de_l[la]))}

col, choques, peso = colores(cas, ncolores(nom))
A, grupo = semejantes(nom)
datos = {
    'lado': D['lado'], 'basmala': D['basmala'], 'tablilla': D['tablilla'], 'alfabeto': [],
    'fuera': [], 'secciones': {},
    'corto': 'Principal', 'titulo': 'La tabla de los Nombres de Dios',
    'sub': f"Los {len(nom)} Nombres en las {D['lado'] ** 2} casillas, sin que sobre ninguna, con la basmala alrededor",
    'vacia': 'Aquí no hay casillas vacías: por cada una pasa al menos un Nombre.',
    'familias': FAMILIAS,
    'grupos': [{'familia': g['familia'], 'nombres': g['nombres']} for g in A['grupos']],
    'nombres': [{k: x[k] for k in ('n', 'ar', 'tr', 'glosa', 'camino', 'valor', 'toca')} |
                {'color': col[x['n']], 'familia': familia(pasos(x)), 'grupo': grupo.get(x['n'], (None,))[0],
                 'relacion': grupo.get(x['n'], (None, None))[1], 'ecos': ecos(x), 'contrario': contrario.get(x['n']),
                 'planeta': planeta.get(llano(x['tr']))} for x in nom],
}
assert sum(1 for x in datos['nombres'] if not x['grupo']) == len(A['unicos'])
assert sum(1 for x in datos['nombres'] if x['planeta']) == sum(len(l) for *_, l in PLANETAS)   # el cielo entero, dentro

# ---- las lecturas: lo que se lee en la principal, cada cosa con los Nombres (y la casilla) que señala
item = lambda titulo, ns, nota='', casilla=None: {'titulo': titulo, 'nota': nota, 'ns': ns, 'casilla': casilla}
duenos = defaultdict(list)
for x in nom:
    for p in x['camino']:
        duenos[tuple(p)].append(x['n'])
nudos = sorted((p for p, d in duenos.items() if len(d) >= 4), key=lambda p: (-len(duenos[p]), p[1], -p[0]))
maximo = max(len(x['toca']) for x in nom)
solitarios = [x['n'] for x in nom if not x['toca']]
escritas, sin_nueva = set(), []
for x in sorted(nom, key=lambda x: x['traza']):
    if cas[x['n']] <= escritas:
        sin_nueva.append(x['n'])
    escritas |= cas[x['n']]
NUM_ES = {2: 'dos', 3: 'tres', 4: 'cuatro', 5: 'cinco', 6: 'seis', 7: 'siete'}


def pareja(la, lb):
    """Una pareja de Physicians, por su número en la lista."""
    t = TERCERO.get((la, lb))
    ns = [n_de(s) for s in t or []]
    a, b = de_l[la], de_l[lb]
    d = dist(a, b)
    sello = relacion(pasos(por[b]), pasos(por[a])) if canon(pasos(por[a])) == canon(pasos(por[b])) else None
    return item(f"<i>{por[a]['tr']}</i> · <i>{por[b]['tr']}</i>", [a, b] + ns,
                ('comparten casilla' if not d else f"a {d} paso{'s' * (d != 1)}") +
                ('; el mismo sello' if sello == 'igual' else f'; sellos semejantes ({sello})' if sello else '') +
                (f"; los reúne {' y '.join(f'<i>{x}</i>' for x in t)}" if t else ''))


valores = defaultdict(list)
for x in nom:
    valores[x['valor']].append(x['n'])
parientes = [v for _, v in sorted(valores.items()) if len(v) > 1]

# los arcanos de De Nominibus, de su Apéndice A: regente, polaridad (y, tras «→», su trascendente), corte y temple; cada
# Nombre una vez por carta, con el primero de sus papeles
TAROT = os.path.join(AQUI, '..', '..', '08. De Nominibus et Imaginibus - Los 22 arcanos y los Nombres divinos', '02_libro',
                     '31_Apendice_A_Tabla_general.md')
en_tablilla = {llano(x['tr']): x['n'] for x in nom}
arcanos = []
for linea in open(TAROT, encoding='utf-8'):
    m = re.match(r'\| ([IVXL]+) · ([^|]+?) \|(.*)', linea)
    if not m:
        continue
    reg, pol, corte, temple = m.group(3).split('|')[:4]
    pol, _, trasc = pol.partition('→')
    papel = {}
    for campo, rol in ((reg, 'regente'), (pol, 'polaridad'), (trasc, 'trascendente'), (corte, 'corte'), (temple, 'temple')):
        # Yaqīn (corte del Colgado) va sin artículo; no está en la lista
        for t in re.findall(r"(?:al-|Ḏū l-|Mālik al-)[^;,→\[\]|()]+|Yaqīn", campo):
            papel.setdefault(llano(t.strip()), (t.strip(), rol))
    arcanos.append((m.group(1), m.group(2), papel))
assert len(arcanos) == 22


# ---- los textos (arte/significados/): el significado de cada Nombre y lo que aporta a su planeta y a sus cartas
# (nombres.md), y el de cada planeta y cada carta (grupos.md). Se escriben a mano desde las fuentes que reúne
# investigacion/significados/fuentes.py.
def html(s, parrafos=True):
    """El poco markdown de los textos: párrafos y *cursiva*."""
    s = re.sub(r'\*([^*\n]+)\*', r'<i>\1</i>', s.strip())
    return ''.join(f'<p>{p.strip()}</p>' for p in re.split(r'\n\s*\n', s) if p.strip()) if parrafos else s


def apartados(nombre):
    ruta = os.path.join(AQUI, 'significados', nombre)
    partes = re.split(r'^## (.+)$', open(ruta, encoding='utf-8').read(), flags=re.M) if os.path.exists(ruta) else []
    return {t.strip(): c for t, c in zip(partes[1::2], partes[2::2])}


largo = {t.split(' · ')[0]: html(c) for t, c in apartados('grupos.md').items()}   # 'Saturno', 'I', …
assert set(largo) == {p for p, _, _ in PLANETAS} | {a[0] for a in arcanos}, 'grupos.md: un apartado por planeta y por carta'
de_carta = {}
for num, carta, papel in arcanos:
    for k, (t, rol) in papel.items():
        de_carta.setdefault(k, []).append([num, carta, rol])
textos = {llano(t): c for t, c in apartados('nombres.md').items()}
assert set(textos) == {llano(x['tr']) for x in nom}, 'nombres.md: un apartado por cada Nombre de la lista'
for x in datos['nombres']:
    k = llano(x['tr'])
    x['cartas'] = de_carta.get(k, [])
    sig, _, let = re.split(r'^- \*\*', textos[k], maxsplit=1, flags=re.M)[0].partition('### Las letras')
    x['significado'] = html(sig)
    # las letras como se trazan, con su elemento; el texto que las lee solo cita letras del Nombre y nombra el que predomina
    x['elementos'] = [[l, DE[l]] for l in letras(x['ar'])]
    x['predomina'] = predomina(x)                  # el de sus letras (escalón 1), o None si empatan
    x['elemento'], x['escalon'] = elemento_y_escalon(x)   # el que le da la regla de los tres escalones (capítulo 4, §2)
    x['razon_elemento'] = SENTIDO[x['tr']]['razon'] if x['escalon'] == 'sentido' else ''
    assert let.strip(), f"nombres.md, {x['tr']}: falta «### Las letras»"
    x['letras_txt'] = html(let)
    sueltas = set(re.findall(r'(?<![؀-ۿ])[ء-ي](?![؀-ۿ])', let))
    propias = set(letras(x['ar'])) | set(x['ar'].replace(' ', ''))   # también las del artículo que no se traza
    assert sueltas <= propias, f"nombres.md, {x['tr']}: «Las letras» cita {sueltas - propias}"
    assert not x['predomina'] or x['predomina'] in let.lower(), f"nombres.md, {x['tr']}: «Las letras» no nombra el {x['predomina']}"
    # segundo párrafo: lo propio de cada letra, con su página (Sulamī en Böwering, Tustarī en Garrido, al-Būnī en Coullaut)
    assert len(re.split(r'\n\s*\n', let.strip())) >= 2, f"nombres.md, {x['tr']}: «Las letras» sin el párrafo de lo propio de cada letra"
    for fuente, a, b in (('Böwering', 348, 365), ('Garrido', 93, 97), ('Coullaut', 580, 598)):
        for cita in re.findall(rf'{fuente}, pp?\. ([^);]*)', let):
            assert all(a <= int(n) <= b for n in re.findall(r'\d+', cita)), f"nombres.md, {x['tr']}: {fuente}, p. {cita} fuera de {a}–{b}"
    x['rel'] = {r.split(' · ')[0]: html(t, False) for r, t in re.findall(r'^- \*\*([^*]+?):\*\* (.+)$', textos[k], re.M)}
    esperado = ({x['planeta'][0]} if x['planeta'] else set()) | {c[0] for c in x['cartas']}
    assert set(x['rel']) == esperado, f"nombres.md, {x['tr']}: sobra o falta {set(x['rel']) ^ esperado}"


def arcano(num, carta, papel):
    ns = [en_tablilla[k] for k in papel if k in en_tablilla]
    otros = [list(v) for k, v in papel.items() if k not in en_tablilla]
    regente = ', '.join(f'<i>{t}</i>' for t, r in papel.values() if r == 'regente')
    return item(f'{num} · {carta}', ns, f'regente {regente}; {len(ns)} en la tablilla') | {
        'papel': {n: papel[k][1] for k, n in en_tablilla.items() if k in papel}, 'otros': otros,
        'clave': num, 'largo': largo.get(num, '')}


mas_ecos = sorted((x for x in datos['nombres'] if len(x['ecos']) >= 7), key=lambda x: -len(x['ecos']))
sin_ecos = [x['n'] for x in datos['nombres'] if not x['ecos']]
sin_planeta = [x['n'] for x in datos['nombres'] if not x['planeta']]
trono = [de_l[k] for k in (72, 73, 74, 75)]
datos['lecturas'] = [
    {'titulo': 'Los encuentros',
     'texto': f'{sum(len(d) > 1 for d in duenos.values())} casillas son de más de un Nombre; ' +
              ', '.join(f"{sum(len(duenos[p]) == k for p in nudos)} reúnen a {NUM_ES[k]}"
                        for k in sorted({len(duenos[p]) for p in nudos}, reverse=True)) + '.',
     'items': [item(f'{coord(p)} · {D["tablilla"][p[0]][p[1]]}', duenos[p], f'{NUM_ES[len(duenos[p])]} Nombres', list(p))
               for p in nudos] +
              [item('Los que más tocan', [x['n'] for x in nom if len(x['toca']) == maximo], f'cada uno toca a {maximo} Nombres')] +
              ([item('Los solitarios', solitarios, 'no comparten una sola casilla')] if solitarios else []) +
              ([item('Los que caben sin ocupar sitio', sin_nueva, 'se trazan enteros sobre letras ya escritas')]
               if sin_nueva else [])},
    {'titulo': 'Las parejas',
     'texto': 'Los contrarios que la lista de <i>Physicians</i> pone uno tras otro, y <i>al-Raḥmān</i> y <i>al-Raḥīm</i>, de '
              'una misma raíz. Donde <i>Physicians</i> da un Nombre que reúne a los dos, va con ellos.',
     'items': [pareja(a, b) for a, b in PAREJAS] +
              [item('Las cuatro esquinas del Trono', trono, '«Él es el Primero y el Último, el Manifiesto y el Oculto» '
                    f"(Corán 57:3); los más alejados, a {max(dist(a, b) for a, b in itertools.combinations(trono, 2))} pasos")]},
    {'titulo': 'Los parientes por el número',
     'texto': 'Nombres del mismo valor abŷad. La regla 2 les da la misma casilla de partida, y por eso suelen quedar cerca.',
     'items': [item(f"{por[v[0]]['valor']}", v, ' · '.join(f"<i>{por[n]['tr']}</i>" for n in v) +
                    (f'; a {dist(*v)} paso{"s" * (dist(*v) != 1)}' if len(v) == 2 and dist(*v) else
                     '; comparten casilla' if len(v) == 2 else '')) for v in parientes]},
    {'titulo': 'Los ecos',
     'texto': f'{sum(1 for x in datos["nombres"] if x["ecos"])} Nombres se leen también fuera de su camino, con letras de '
              'otros. Al elegir un Nombre, sus ecos se dibujan a trazos.',
     'items': [item(f"<i>{x['tr']}</i>", [x['n']], f"{len(x['ecos'])} ecos") for x in mas_ecos] +
              ([item('Sin ecos', sin_ecos, 'solo se leen en su propio camino')] if sin_ecos else [])},
    {'titulo': 'El cielo',
     'texto': 'Los Nombres a los que <i>Nomina Dei</i> da un planeta, cada planeta con los suyos, y al final los que no tienen ninguno.',
     'items': [item(f'{s} {p}', d, f'{len(d)} Nombres') | {'clave': p, 'largo': largo.get(p, '')}
               for p, s, _ in PLANETAS for d in [[x['n'] for x in datos['nombres'] if x['planeta'] and x['planeta'][0] == p]]] +
              [item('Sin planeta', sin_planeta, f'{len(sin_planeta)} Nombres: <i>Nomina Dei</i> no les da ninguna esfera')]},
    {'titulo': 'Los arcanos',
     'texto': 'Las veintidós cartas de <i>De Nominibus</i> con sus Nombres (su Apéndice A): el regente, la polaridad y su '
              'trascendente, la corte y el temple. Al final de cada una, los que no están en la lista.',
     'items': [arcano(*a) for a in arcanos]},
]

LETRAS_PIE = ('Las letras de cada Nombre se reparten entre los cuatro elementos como en al-Būnī; sus cualidades se leen con '
              'el Horologium Sapientiae (capítulos 10 a 12), la Tetractys Causarum (libro V) y la Gramática sencilla (técnica '
              '1). Lo propio de cada letra viene de la ciencia de las letras: Sulamī, en Böwering (2012); Tustarī, en Garrido '
              '(2006), y al-Būnī, en Coullaut (2009).')
CAMINO_PIE = 'Cada Nombre es un camino de casilla en casilla; el banderín marca la letra por la que empieza, y sus ecos, a trazos, '
COLOR_PIE = 'Dos Nombres que comparten casilla nunca llevan el mismo color. '
REGLAS_PIE = ('Las reglas: cada Nombre parte de la casilla que señala su valor (o salta a la siguiente), va de vecina en vecina '
              'y cruza a otro donde la letra coincide; el orden en que se trazan lo da una búsqueda. ')
datos['pie'] = CAMINO_PIE + 'son los otros sitios donde se lee. ' + COLOR_PIE + REGLAS_PIE + LETRAS_PIE

# ---- las otras tablillas, con los mismos datos que la principal. Lo que se lee de cada Nombre va una sola vez, en TEXTOS,
# con las tablillas en que está: [tablilla, 'n', su número]
CAMPOS = ('glosa', 'planeta', 'cartas', 'significado', 'elementos', 'predomina', 'elemento', 'escalon', 'razon_elemento', 'letras_txt', 'rel')
TEXTOS = {x['tr']: {k: x.pop(k) for k in CAMPOS} for x in datos['nombres']}
contra_tr = {por[a]['tr']: por[b]['tr'] for a, b in contrario.items()}


def caminos_de(ns, grid):
    """Lo que la ficha y el trazado necesitan de cada Nombre de una tablilla: color, sello, cruces, ecos y contrario."""
    cas = {x['n']: {tuple(p) for p in x['camino']} for x in ns}
    col = colores(cas, ncolores(ns))[0]
    A, grupo = semejantes(ns)
    n_de_tr = {x['tr']: x['n'] for x in ns}
    out = [{k: x[k] for k in ('n', 'ar', 'tr', 'camino', 'valor')} |
           {'toca': sorted(m for m in cas if m != x['n'] and cas[m] & cas[x['n']]), 'color': col[x['n']],
            'familia': familia(pasos(x)), 'grupo': grupo.get(x['n'], (None,))[0],
            'relacion': grupo.get(x['n'], (None, None))[1], 'ecos': ecos(x, grid),
            'contrario': n_de_tr.get(contra_tr.get(x['tr']))} for x in ns]
    return out, [{'familia': g['familia'], 'nombres': g['nombres']} for g in A['grupos']]


TABLILLAS = {'principal': datos}
# la de los 99 de la tradición (la lista de al-Tirmiḏī con al-Aḥad), tras la principal
NOV = json.load(open(os.path.join(BUILD, 'noventa.json'), encoding='utf-8'))
L = NOV['lado']
ns, grupos = caminos_de(NOV['nombres'], NOV['tablilla'])
assert len(ns) == 99 and len({tuple(p) for x in ns for p in x['camino']}) == L * L
TABLILLAS['noventa'] = {
    'lado': L, 'basmala': [], 'tablilla': NOV['tablilla'], 'alfabeto': [], 'sombra': [],
    'nombres': ns, 'fuera': [], 'secciones': {}, 'familias': FAMILIAS, 'grupos': grupos, 'clave': None,
    'corto': '99', 'titulo': 'La tablilla de los noventa y nueve',
    'sub': f"Los 99 Nombres de la tradición en las {L * L} casillas de {L} × {L}, sin que sobre ninguna: "
           f"{NOV['letras']} letras, {NOV['cruces']} casillas compartidas",
    'vacia': 'Aquí no hay casillas vacías: por cada una pasa al menos un Nombre.',
    'intro': "<p>Los noventa y nueve Nombres de la lista más difundida, la de al-Tirmiḏī completada con <i>al-Aḥad</i> "
             "(la de <i>Physicians of the Heart</i> con <i>al-Māŷid</i> en lugar de <i>al-Muʿṭī</i>), trazados con las "
             f"reglas de la principal en la tablilla más pequeña en que caben todos sin que sobre ninguna casilla: {L} × {L}. "
             f"{NOV['en_su_casilla']} parten de la casilla exacta de su valor.</p>",
    'pie': CAMINO_PIE + 'son los otros sitios donde se lee. ' + COLOR_PIE + REGLAS_PIE + LETRAS_PIE}
SEPT = json.load(open(os.path.join(BUILD, 'septenario.json'), encoding='utf-8'))['tablillas']
for t in SEPT:
    L, n = t['lado'], t['nombre']
    ns, grupos = caminos_de(t['nombres'], t['tablilla'])
    assert len({tuple(p) for x in ns for p in x['camino']}) + len(t['relleno']) == L * L
    de_, a_ = {'Sol': ('del Sol', 'al Sol'), 'Luna': ('de la Luna', 'a la Luna')}.get(n, (f'de {n}', f'a {n}'))
    k, r, num, le = L // t['numero'], len(t['relleno']), t['numero'], t['letra']
    TABLILLAS[t['id']] = {
        'lado': L, 'basmala': [], 'tablilla': t['tablilla'], 'alfabeto': t['relleno'], 'sombra': [p for p, _ in t['relleno']],
        'reticula': k if k > 1 else 0,
        'nombres': ns, 'fuera': [], 'secciones': {}, 'familias': FAMILIAS, 'grupos': grupos, 'clave': n,
        'corto': f"{t['simbolo']} {n}", 'titulo': f'La tablilla {de_}',
        'sub': f"{len(ns)} Nombres en las {L * L} casillas de {L} × {L}: {t['letras']} letras, "
               f"{t['cruces']} casillas compartidas" + (f" y {r} con la letra {de_}, {le}" if r else ', sin que sobre ninguna'),
        'vacia': f'Ningún Nombre pasa por ella: lleva la letra {de_}, <span lang="ar">{le}</span>, que vale {num}, el lado '
                 f'de su cuadrado en al-Būnī.' if r else 'Aquí no hay casillas vacías: por cada una pasa al menos un Nombre.',
        'intro': f"<p>Los {len(ns)} Nombres que <i>Nomina Dei</i> da {a_} en sus cuadros de síntesis, trazados con las "
                 f"reglas de la principal. Al-Būnī da {a_} la letra <span lang=\"ar\">{le}</span>, el número {num} y el "
                 f"cuadrado de {num} × {num}; la tablilla toma ese lado o, si sus Nombres no caben en él, el menor múltiplo "
                 f"en que caben todos: {L} × {L}" + (f", que las líneas fuertes dividen en el cuadrado de {num} × {num}" if k > 1 else '') +
                 f". {t['en_su_casilla']} parten de la casilla exacta de su valor." +
                 (f" Las {r} casillas que ningún Nombre ocupa, sombreadas, llevan la letra {de_}." if r else '') + "</p>",
        'pie': CAMINO_PIE + 'son los otros sitios donde se lee. ' + COLOR_PIE + REGLAS_PIE + LETRAS_PIE}

E = json.load(open(os.path.join(BUILD, 'elementos.json'), encoding='utf-8'))
DEL = {'fuego': 'del fuego', 'aire': 'del aire', 'agua': 'del agua', 'tierra': 'de la tierra'}
EL = {'fuego': 'el fuego', 'aire': 'el aire', 'agua': 'el agua', 'tierra': 'la tierra'}
for e, t in E['tablillas'].items():
    L = t['lado']
    ns, grupos = caminos_de(t['nombres'], t['tablilla'])
    for x in ns:
        x['elemento'] = e
    r = len(t['relleno'])
    esc_ = {e: {k: sum(1 for x in t['nombres'] if E['escalon'][x['tr']] == k) for k in ('letras', 'cualidades', 'sentido')}}
    TABLILLAS[e] = {
        'lado': L, 'basmala': [], 'tablilla': t['tablilla'], 'alfabeto': t['relleno'], 'sombra': [p for p, _ in t['relleno']],
        'reticula': L // 4 if L > 4 else 0,
        'nombres': ns, 'fuera': [], 'secciones': {}, 'familias': FAMILIAS, 'grupos': grupos, 'clave': None,
        'corto': e.capitalize(), 'titulo': f'La tablilla {DEL[e]}',
        'sub': f"{len(ns)} Nombres en {L} × {L} casillas: {t['letras']} letras, " +
               (f"{t['cruces']} casilla{'s' * (t['cruces'] != 1)} compartida{'s' * (t['cruces'] != 1)}" if t['cruces'] else 'ninguna casilla compartida') +
               (f' y {r} con las letras {DEL[e]}' if r else ', sin que sobre ninguna'),
        'vacia': f'Ningún Nombre pasa por ella: su letra es una de las siete {DEL[e]}, puestas en orden abŷad y una tras otra.',
        'intro': f"<p>Los {len(ns)} Nombres {DEL[e]}, elemento {CUALIDADES[e]}: {esc_[e]['letras']} porque {EL[e]} predomina en "
                 f"sus letras, según el reparto de las veintiocho letras de al-Būnī; {esc_[e]['cualidades']} porque, si sus "
                 f"letras empatan, sus cualidades lo dan; y {esc_[e]['sentido']} por su sentido, cuando también las cualidades "
                 f"empatan. Trazados con las reglas de la principal. La tablilla tiene cuatro casillas "
                 f"de lado, el número de los elementos, o el menor múltiplo de cuatro en que caben todos: {L} × {L}" +
                 (f", que las líneas fuertes dividen en cuatro por cuatro" if L > 4 else '') + ". "
                 f"{t['en_su_casilla']} parten de la casilla exacta de su valor.</p><p>" +
                 (f"Quedan {r} casillas sin Nombre, sombreadas: reciben las siete letras {DEL[e]}, "
                  f"<span lang=\"ar\">{' '.join(FILAS[e])}</span>, en orden abŷad y una tras otra, en el orden en que la "
                  "regla 2 cuenta las casillas." if r else 'Sus letras llenan las casillas sin que sobre ninguna.') +
                 "</p>",
        'pie': CAMINO_PIE + 'son los otros sitios donde se lee. ' + COLOR_PIE + REGLAS_PIE + LETRAS_PIE}
assert sum(len(t['nombres']) for t in E['tablillas'].values()) == 156                     # cada Nombre, en una

# la tablilla elemental: una propuesta aparte de las cuatro (no las reemplaza): los 156 en un 19 × 19 partido en cuatro
# piezas de forma libre, una por elemento (scripts/esferas.py)
S = json.load(open(os.path.join(BUILD, 'esferas.json'), encoding='utf-8'))
L = S['lado']
ns, grupos = caminos_de(S['nombres'], S['tablilla'])
el_de = {x['n']: x['elemento'] for x in S['nombres']}
for x in ns:
    x['elemento'] = el_de[x['n']]
assert len({tuple(p) for x in ns for p in x['camino']}) == L * L
pe = S['por_elemento']
TABLILLAS['elemental'] = {
    'lado': L, 'basmala': datos['basmala'], 'tablilla': S['tablilla'], 'alfabeto': [], 'sombra': [],
    'regiones': S['piezas'], 'nombres': ns, 'fuera': [], 'secciones': {}, 'familias': FAMILIAS, 'grupos': grupos,
    'clave': None, 'corto': 'Elemental', 'titulo': 'La tablilla elemental',
    'sub': f"Propuesta: los {len(ns)} Nombres en las {L * L} casillas de {L} × {L}, en cuatro piezas, una por elemento, "
           f"sin que sobre ninguna: {S['letras']} letras, {S['cruces']} casillas compartidas",
    'vacia': 'Aquí no hay casillas vacías: por cada una pasa al menos un Nombre.',
    'intro': "<p>Una propuesta, aparte de las cuatro tablillas de los elementos, que siguen como están: los 156 en un solo "
             f"cuadrado de {L} × {L}, como la principal y con la basmala alrededor, partido en cuatro piezas de forma libre, "
             "una por elemento, cada una con los Nombres de su elemento. Las piezas siguen los lugares naturales de los "
             f"elementos: la tierra en el centro ({pe['tierra']['nombres']} Nombres en {pe['tierra']['casillas']} casillas), "
             f"el agua sobre ella ({pe['agua']['nombres']} en {pe['agua']['casillas']}), el aire alrededor "
             f"({pe['aire']['nombres']} en {pe['aire']['casillas']}) y el fuego por fuera "
             f"({pe['fuego']['nombres']} en {pe['fuego']['casillas']}), junto a la basmala.</p>"
             "<p>Cada pieza se traza como una tablilla aparte, con las reglas de la principal: la regla 2 cuenta solo sus "
             "casillas, en el orden de siempre, y ningún camino sale de su pieza. Las cuatro quedan llenas, sin una casilla "
             f"vacía; {S['en_su_casilla']} Nombres parten de la casilla exacta de su valor. La forma de las piezas y el orden "
             "de trazado los dio una búsqueda.</p>",
    'pie': CAMINO_PIE + 'son los otros sitios donde se lee. ' + COLOR_PIE + REGLAS_PIE + LETRAS_PIE}

for ident, T in TABLILLAS.items():
    for x in T['nombres']:
        TEXTOS[x['tr']].setdefault('en', []).append([ident, 'n', x['n']])
PLANETARIAS, CUATRO = [t['id'] for t in SEPT], list(E['tablillas'])
assert all(sum(e[0] == 'principal' for e in v['en']) == 1 for v in TEXTOS.values())          # todos, en la principal
assert all(sum(e[0] in PLANETARIAS for e in v['en']) == bool(v['planeta']) for v in TEXTOS.values())   # con su planeta
assert all(sum(e[0] in CUATRO for e in v['en']) == 1 for v in TEXTOS.values())                       # y su elemento

with open(os.path.join(AQUI, 'datos.js'), 'w', encoding='utf-8') as f:
    f.write('// Generado por generar.py a partir de ../build/tabula.json, noventa.json, septenario.json, elementos.json y esferas.json: '
            'no se edita a mano.\n')
    f.write('const TABLILLAS = ' + json.dumps(TABLILLAS, ensure_ascii=False) + ';\n')
    f.write('const TEXTOS = ' + json.dumps(TEXTOS, ensure_ascii=False) + ';\n')
print(f'{len(nom)} Nombres en la principal, en {ncolores(nom)} colores; contactos de vecindad del mismo color: {choques} de '
      f'{sum(w for w in peso.values() if w < 1000)}; {sum(len(s["items"]) for s in datos["lecturas"])} lecturas; '
      f'{len(TABLILLAS)} tablillas')
