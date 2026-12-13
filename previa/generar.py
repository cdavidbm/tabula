# Datos de la visualización (tablilla.html): lee ../build/tabula.json (la principal), ../build/noventa.json (la de los 99 de
# la tradición), ../build/septenario.json (las siete
# planetarias) y ../build/elementos.json (las cuatro de los elementos). Da a cada Nombre un color de modo que dos Nombres
# que comparten casilla nunca coincidan y dos que se tocan (casillas vecinas) coincidan lo menos posible, le añade lo que
# se lee en él (sello, ecos, contrario, planeta, cartas) y arma las «lecturas» de la principal. Escribe datos.js:
# TABLILLAS, cada una con sus caminos y sus textos, y TEXTOS, lo que se lee de cada Nombre (una vez) y en qué tablillas
# está. Cada Nombre lleva su número (nombres.numero, el orden alfabético); las parejas de Physicians se dicen por su número
# en la lista (`lista`). Uso: python3 generar.py (tras scripts/tabula.py, septenario.py y elementos.py).
import glob, itertools, json, os, random, re, sys, unicodedata
from collections import Counter, defaultdict

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', 'scripts'))
from sellos import FAMILIAS, analizar, familia, pasos, canon, relacion  # familias y semejantes
from ecos import ecos
from septenario import PLANETAS                                         # el cielo de Nomina Dei
from tabula import coord, letras, senala as senala_l
from elementos import DE, elemento, FILAS, CUALIDADES, predomina, elemento_y_escalon, SENTIDO
from nombres import leer, resto, numero

COLORES = 5   # al menos cinco; donde una casilla junta a más Nombres, tantos como ellos (tabla.js y estilo.css tienen siete)
BUILD = os.path.join(AQUI, '..', 'build')
D = json.load(open(os.path.join(BUILD, 'tabula.json'), encoding='utf-8'))
nom = D['nombres']
por = {x['n']: x for x in nom}
cas = {x['n']: {tuple(p) for p in x['camino']} for x in nom}
LISTA = leer() + resto()
assert len(nom) == len(LISTA) and not D['fuera'] and not D['alfabeto']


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
PAREJAS = [(1, 2), (20, 21), (22, 23), (24, 25), (58, 59), (60, 61), (70, 71), (72, 73), (74, 75), (80, 81), (89, 90), (91, 92),
           (41, 163)]   # al-Ŷalīl y al-Ŷamīl, la majestad y la belleza (decisión del usuario, 2026-12-13)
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
    # en la cabecera, en lugar del subtítulo: la aleya 2:115, en castellano (traducción propia, cotejada con el texto de
    # Tanzil, quran-simple)
    'aleya': {'es': 'De Dios son el oriente y el occidente: adondequiera que os volváis, allí está el rostro de Dios. '
                    'Dios es inmenso y lo sabe todo.',
              'ref': 'Corán 2:115'},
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
def llano_cita(t):
    return re.sub(r'\s+', ' ', re.sub(r'[*_]|\[\^\d+\]', '', t)).lower().strip()


AWRAD_ES = llano_cita(' '.join(open(f, encoding='utf-8').read() for f in sorted(glob.glob(os.path.join(
    AQUI, '..', 'investigacion', 'siete_dias', 'fuente', 'es', '*.md')))))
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
    x['elemento'], x['escalon'] = elemento_y_escalon(x)   # el que le da la regla de los tres escalones (capítulo 5, §2)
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
    # tercer párrafo, en algunos: Ibn ʿArabī en los Awrād (Beneito y Hirtenstein, 2000); sus citas, tal cual en la traducción
    for par in re.split(r'\n\s*\n', let.strip())[2:]:
        assert re.search(r'\((Ibn ʿArabī, en )?Beneito y Hirtenstein, (apéndice D|notas|víspera del \w+)', par), f"nombres.md, {x['tr']}: tercer párrafo sin Beneito y Hirtenstein"
        for c in re.findall(r'«([^«»]{12,})»', par):
            assert llano_cita(c) in AWRAD_ES, f"nombres.md, {x['tr']}: «{c}» no está en los Awrād"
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

# ---- lecturas del libro (2026-12-10): las esquinas y el centro (cap. 8), la Tabla y el Cálamo (cap. 10), las rimas del
# número y el 786 de la basmala (cap. 12), figuras de los sellos (cap. 15). Todo se calcula aquí; los asserts guardan que
# los textos digan lo que dan los datos (las mismas cifras las comprueba scripts/verificar.py para el libro).
LADO = D['lado']
G = D['tablilla']
ntr = {x['tr']: x['n'] for x in nom}
celda = lambda s: (int(s.split('·')[0]) - 1, LADO - int(s.split('·')[1]))   # «f·c» → (fila, columna)
cuenta = lambda p: (LADO - 1 - p[1]) * LADO + (LADO - 1 - p[0])                # la casilla de la regla 2, de 0 a 360
pasan_por = lambda p: sorted(duenos[p], key=lambda n: por[n]['tr'])
V = {x['tr']: x['valor'] for x in nom}
ABJ = dict(zip('ابجدهوزحطيكلمنسعفصقرشتثخذضظغ', [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 200,
                                               300, 400, 500, 600, 700, 800, 900, 1000]))
vb = lambda w: sum(ABJ[c] for c in w)
BASM = D['basmala']
VB = vb(BASM)


def leer_en(pal):
    """Las lecturas de una palabra en la tablilla terminada: sus letras, en su orden, en casillas vecinas."""
    res = []

    def ir(cam):
        if len(cam) == len(pal):
            res.append(cam)
            return
        f, c = cam[-1]
        for i, j in itertools.product((-1, 0, 1), repeat=2):
            q = (f + i, c + j)
            if (i or j) and 0 <= q[0] < LADO and 0 <= q[1] < LADO and q not in cam and G[q[0]][q[1]] == pal[len(cam)]:
                ir(cam + [q])
    for f, c in itertools.product(range(LADO), repeat=2):
        if G[f][c] == pal[0]:
            ir([(f, c)])
    return res


def it_libro(titulo, ns, nota, casilla=None, traza=None, largo=''):
    return item(titulo, ns, nota, list(casilla) if casilla else None) | {'traza': [list(p) for p in traza or []], 'largo': largo}


i_ = lambda t: f'<i>{t}</i>'
coma1 = lambda x: f'{x:.1f}'.replace('.', ',')
NOTAS = {}   # lo que la ficha de una casilla dice de ella, además de sus Nombres

# las esquinas y el centro
esq = {'1·1': celda('1·1'), '19·1': celda('19·1'), '1·19': celda('1·19'), '19·19': celda('19·19'), '10·10': celda('10·10')}
assert pasan_por(esq['1·1']) == [ntr['al-Ḥayy']] and cuenta(esq['1·1']) == V['al-Ḥayy'] == 18
assert pasan_por(esq['19·1']) == [ntr['al-Wadūd']] and cuenta(esq['19·1']) == 0 and por[ntr['al-Wadūd']]['camino'][-1] == list(esq['19·1'])
assert pasan_por(esq['1·19']) == [ntr['al-Rafīʿ']] and cuenta(esq['1·19']) == V['al-Rafīʿ'] == 360
assert set(pasan_por(esq['19·19'])) == {ntr['al-Qādir'], ntr['al-Muqaddir']}
assert pasan_por(esq['10·10']) == [ntr['al-Samīʿ']] and cuenta(esq['10·10']) == V['al-Samīʿ'] == 180
ESQ = [('1·1', 'La primera que se lee', f"La ح de {i_('al-Ḥayy')}, el Viviente, que vale 18 y está en la casilla 18. "
        f"Al-Tilimsānī da al Viviente el Cálamo: la escritura empieza por la vida."),
       ('19·1', 'La casilla cero', f"Donde empieza la cuenta de la regla 2: la última letra de {i_('al-Wadūd')}, el Amoroso. "
        f"<i>Physicians</i> da a su raíz el sentido de la estaca que sostiene la tienda."),
       ('1·19', 'La última casilla de la cuenta', f"La 360, y en ella {i_('al-Rafīʿ')}, el Sublime, que vale exactamente 360: "
        f"lo más alto cierra el círculo."),
       ('19·19', 'La última que se lee', f"La comparten {i_('al-Qādir')}, el Capaz, y {i_('al-Muqaddir')}, el Determinador: el poder y la medida: "
        f"la lectura acaba en lo que está decretado."),
       ('10·10', 'El centro', f"La casilla 180, la mitad de la cuenta, es una س de {i_('al-Samīʿ')}, el que Oye, que vale 180. "
        f"En el centro de la figura, el oído.")]
for f, t, txt in ESQ:
    NOTAS[f] = f'<b>{t}.</b> {txt}'
esquinas = {'titulo': 'Las esquinas y el centro', 'cap': 8,
            'texto': 'Las cuatro esquinas y la casilla del medio: dónde empieza y acaba la lectura, y dónde la cuenta.',
            'items': [it_libro(f'{f} · {t}', pasan_por(esq[f]), txt, esq[f]) for f, t, txt in ESQ]}

# la Tabla y el Cálamo: q-l-m sobre la ل y la م de al-ʿAlīm (la Tabla, para al-Tilimsānī), donde se lee ʿ-l-m;
# l-w-ḥ, que solo se lee como se escribe (ل ي ح), una vez sobre las dos letras de al-Ḥayy (el Cálamo) en la 1·1
qlm, lyh, ilm = leer_en('قلم'), leer_en('ليح'), leer_en('علم')
q_alim = [l for l in qlm if set(l[1:]) <= set(map(tuple, por[ntr['al-ʿAlīm']]['camino']))]
i_alim = [l for l in ilm if all(ntr['al-ʿAlīm'] in duenos[p] for p in l)]
l_hayy = [l for l in lyh if l[1:] == [celda('2·2'), celda('1·1')]]
assert not leer_en('لوح') and len(qlm) == 6 and len(q_alim) == 1 and q_alim[0][1:] == [celda('3·9'), celda('4·8')]
assert len(i_alim) == 1 and i_alim[0][1:] == q_alim[0][1:] and len(l_hayy) == 1 and duenos[celda('1·1')] == [ntr['al-Ḥayy']]
NOTAS['3·9'] = (f"<b>El cálamo y el saber.</b> Por esta ل y la م de la 4·8 pasan una de las seis lecturas de <i>qalam</i>, "
                f"cálamo, y la de <i>ʿilm</i>, saber, dentro de {i_('al-ʿAlīm')}, el Nombre que al-Tilimsānī da a la Tabla.")
raiz = lambda r, t: f'<a class="enlace" href="?t=raices&r={r}">{t}</a>'
nombres_de = lambda cam: sorted({n for p in cam for n in duenos[p]}, key=lambda n: por[n]['tr'])
tabla_calamo = {'titulo': 'La Tabla y el Cálamo', 'cap': 10,
                'texto': 'La Tabla Preservada y el Cálamo, que escribe en ella lo decretado, leídos en las letras de la tablilla.',
                'items': [it_libro('<i>qalam</i>, el cálamo', nombres_de(q_alim[0]), f'seis veces, todas entre Nombres; una acaba en la ل '
                                   f"de la 3·9 y la م de la 4·8, que son de {i_('al-ʿAlīm')}", traza=q_alim[0],
                                   largo='<p>' + raiz('قلم', 'La raíz q-l-m en la capa de raíces') + '.</p>'),
                          it_libro('<i>ʿilm</i>, el saber', [ntr['al-ʿAlīm']], f"dentro de {i_('al-ʿAlīm')}, por las mismas dos casillas: "
                                   f'el cálamo escribe con las letras del que sabe', traza=i_alim[0]),
                          it_libro('<i>lawḥ</i>, la tabla', nombres_de(l_hayy[0]), f'no se lee letra a letra; como se escribe, ل ي ح, '
                                   f"una vez acaba en la 1·1, sobre las dos letras de {i_('al-Ḥayy')}, el Nombre del Cálamo", traza=l_hayy[0],
                                   largo='<p>' + raiz('لوح', 'La raíz l-w-ḥ en la capa de raíces') + '.</p>')]}

# las rimas del número
primo = lambda n: n > 1 and all(n % k for k in range(2, int(n ** .5) + 1))
porv = lambda cond: sorted((ntr[t] for t, v in V.items() if cond(v)), key=lambda n: (por[n]['valor'], por[n]['tr']))
m19, primos, cuad = porv(lambda v: v % 19 == 0), porv(primo), porv(lambda v: int(v ** .5) ** 2 == v)
assert len(m19) == 7 and len(primos) == 23 and [por[n]['tr'] for n in cuad] == ['al-Nūr'] and V['al-Muʾmin'] == 136
cifras = sum(map(int, str(len(nom))))   # 1 + 6 + 6
assert len(nom) not in V.values() and V['al-Aḥad'] == cifras == min(V.values())
mn, mx = min(V, key=V.get), max(V, key=V.get)
rimas = {'titulo': 'Las rimas del número', 'cap': 12,
         'texto': 'Lo que el valor abŷad de cada Nombre rima con su sentido: una segunda lengua, hecha de sumas.',
         'items': [it_libro('La lista vale aḥad', porv(lambda v: v == cifras), f'ninguno vale {len(nom)}, los Nombres de la lista; sus cifras suman {cifras}, el valor del Único, el menor de todos'),
                   it_libro('Múltiplos de diecinueve', m19, '19 son las letras de la basmala y el lado de la tablilla; ' +
                            ', '.join(f"{por[n]['valor']}" for n in m19)),
                   it_libro('Los primos', primos, f'{len(primos)} Nombres de valor indivisible, entre ellos el Único (13), el Uno (19) y el Primero (37)'),
                   it_libro('La Luz, un cuadrado', cuad, '256 = 16 × 16: el único valor que se dibuja como una tablilla llena'),
                   it_libro('La tabla de Júpiter', [ntr['al-Muʾmin']], '136, la suma del cuadrado de Júpiter (1 a 16); de Júpiter también en <i>Nomina Dei</i>'),
                   it_libro('Los extremos', [ntr[mn], ntr[mx]], f'el menor, {i_(mn)}, {V[mn]}; el mayor, {i_(mx)}, {V[mx]}')]}

# el 786 de la basmala
p786 = sorted((tuple(sorted((ntr[a], ntr[b]), key=lambda n: por[n]['valor'])) for a, b in itertools.combinations(V, 2)
               if V[a] + V[b] == VB), key=lambda p: [por[n]['tr'] for n in p])
c786 = (LADO - 1 - VB % (LADO * LADO) % LADO, LADO - 1 - VB % (LADO * LADO) // LADO)
bism = leer_en('بسم')
dif = sorted(set(BASM), key=lambda c: ABJ[c])
assert VB == 786 and len(p786) == 8 and VB not in V.values() and cuenta(c786) == 64 and coord(c786) == '12·4'
assert {por[n]['tr'] for n in duenos[c786]} == {'Ḏū l-Ŷalāl wa-l-Ikrām', 'al-Sarīʿ al-Ḥisāb'} and len(bism) == 2
assert len(dif) == 10 and sum(ABJ[c] for c in dif) == 406 == sum(range(1, 29)) and VB == 28 * 28 + 2 == 6 * V['al-Salām']
assert vb('الرحمن') + vb('الرحيم') == 618 and vb('بسم') + vb('الله') == 168
sh, dj = por[ntr['al-Sarīʿ al-Ḥisāb']], por[ntr['Ḏū l-Ŷalāl wa-l-Ikrām']]
b786 = next(l for l in bism if tuple(sh['camino'][0]) in l)   # la bism junto a la casilla del 786
assert sh['camino'][1] == list(c786) and b786 == [celda('12·6'), celda('13·5'), celda('13·4')] and list(b786[2]) in dj['camino']
NOTAS['12·4'] = (f"<b>La casilla del 786.</b> La basmala vale 786, y 786 señala esta casilla, la 64. Pasan por ella "
                 f"{i_('al-Sarīʿ al-Ḥisāb')}, el Rápido en el Cómputo, y {i_('Ḏū l-Ŷalāl wa-l-Ikrām')}, que ponen, a su lado, "
                 f"la س y la م de una de las dos lecturas de <i>bism</i>.")
NOTAS['12·6'] = "<b>La ب de <i>bism</i>.</b> Aquí empieza una de las dos lecturas de «en el nombre»: 12·6, 13·5, 13·4, junto a la casilla del 786."
bism_ns = sorted({n for p in b786 for n in duenos[p]}, key=lambda n: por[n]['tr'])
basmala = {'titulo': 'La basmala, 786', 'cap': 12,
           'texto': (f'La basmala vale {VB}: <i>bism</i> {vb("بسم")}, <i>Allāh</i> {vb("الله")}, <i>al-raḥmān</i> '
                     f'{vb("الرحمن")}, <i>al-raḥīm</i> {vb("الرحيم")}. Lo que ese número da en la lista y en la tablilla.'),
           'items': [it_libro('Los tres Nombres de la basmala', [ntr['Allāh'], ntr['al-Raḥmān'], ntr['al-Raḥīm']],
                              'las dos palabras de la misericordia suman 618, las cifras de la proporción áurea; las dos '
                              'primeras, 168, las horas de una semana',
                              largo=f'<p>La basmala escribe diecinueve letras, pero solo diez distintas: '
                                    f'<span lang="ar">{" ".join(dif)}</span>. Suman 406, la suma de los números del 1 al 28: '
                                    f'el triángulo del alfabeto. Y 786 es 28 × 28 + 2, el cuadrado del alfabeto y una '
                                    f'<i>bāʾ</i>; escrito en base 28, 1·0·2, que es el valor de <i>bism</i>.</p>'),
                     it_libro('12·4 · donde cae el 786', pasan_por(c786), 'la casilla 64, una ر: la segunda letra del Rápido en el '
                              'Cómputo, que pasa también por el Poseedor de la Majestad y la Munificencia', c786),
                     it_libro('<i>bism</i>, junto al 786', bism_ns, 'en la 12·6, 13·5 y 13·4: la ب del que Inicia y del que Origina, la '
                              'س con que empieza el que cuenta y la م del Poseedor de la Majestad', traza=b786),
                     it_libro('Seis veces la Paz', [ntr['al-Salām']], f'786 = 6 × {V["al-Salām"]}: la fórmula del comienzo '
                              'vale seis veces la Paz, como los seis días de la obra')] +
                    [it_libro(f'{VB} = {por[a]["valor"]} + {por[b]["valor"]}', [a, b],
                              f'{i_(por[a]["tr"])} y {i_(por[b]["tr"])}') for a, b in p786]}

# figuras de los sellos
def se_cruza(x):
    c = [tuple(p) for p in x['camino']]
    s_ = list(zip(c, c[1:]))
    return any({(a[0], b[1]), (b[0], a[1])} == {p, q} for i, (a, b) in enumerate(s_) for (p, q) in s_[i + 2:]
               if abs(a[0] - b[0]) == abs(a[1] - b[1]) == 1)
cruzados = sorted((x['n'] for x in nom if se_cruza(x)), key=lambda n: por[n]['tr'])
fl = {x['tr']: pasos(x) for x in nom}
assert [por[n]['tr'] for n in cruzados] == sorted(['al-Ilāh al-Wāḥid', 'al-Kāfī', 'al-Mubīn', 'al-Muqtadir', 'al-Ṭāhir', 'al-Wāsiʿ'])
assert len(set(fl['al-Nūr'])) == 1 and all(len(set(fl[t])) == 1 and fl[t][0] == (-fl['al-Nūr'][0][0], 0) for t in ('al-ʿAfuww', 'al-Ganī'))
assert por[ntr['al-Barr']]['camino'] == por[ntr['al-Rabb']]['camino'][::-1] and fl['al-Ḥayy'] == fl['al-Rabb']
assert fl['al-Ḥāfiẓ'] == fl['al-Wāḥid'] and fl['al-Qarīb'] == fl['al-Rafīq'] and fl['al-Ṣāḥib'] == fl['al-Bāriʾ'] == fl['al-Muqaddim']
# las X del Dios Único y de al-Muqtadir (cap. 15, §4): sus cuatro casillas son las letras de Allāh y de al-Muqaddir
def cuadro_x(x):
    c = [tuple(p) for p in x['camino']]
    for i in range(len(c) - 1):
        for j in range(i + 2, len(c) - 1):
            a_, b_ = c[i], c[i + 1]
            if abs(a_[0] - b_[0]) == abs(a_[1] - b_[1]) == 1 and {c[j], c[j + 1]} == {(a_[0], b_[1]), (b_[0], a_[1])}:
                return {a_, b_, c[j], c[j + 1]}
xw, xm = cuadro_x(por[ntr['al-Ilāh al-Wāḥid']]), cuadro_x(por[ntr['al-Muqtadir']])
cam_allah = [tuple(p) for p in por[ntr['Allāh']]['camino']]
allah_x = [l_ for l_ in leer_en('الله') if set(map(tuple, l_)) == xw and [tuple(p) for p in l_] != cam_allah and l_[0][0] > l_[1][0] and l_[0][1] != l_[1][1]]
muqaddir_x = [l_ for l_ in leer_en(''.join(por[ntr['al-Muqaddir']]['letras'])) if set(map(tuple, l_)) == xm]
assert sorted(G[r][c] for r, c in xw) == sorted('الله') and len(xw & set(cam_allah)) == 3 and len(allah_x) == 1 and len(muqaddir_x) == 1
assert [por[n]['tr'] for n in por[ntr['al-Rafīʿ']]['toca']] == ['al-Fātiq'] and len(por[ntr['al-Rabb']]['toca']) == 4
sellos_lect = {'titulo': 'Figuras de los sellos', 'cap': 15,
               'texto': 'El sello es el camino visto solo: el lugar del Nombre, hecho figura. Algunos dibujan figuras, y algunos se repiten.',
               'items': [it_libro('La Luz sube', [ntr['al-Nūr']], 'la única recta vertical que sube'),
                         it_libro('Los que bajan', [ntr['al-ʿAfuww'], ntr['al-Ganī']], 'el que Borra y el Rico, gemelos: '
                                  'dos rectas que descienden'),
                         it_libro('El Señor y el Bondadoso', [ntr['al-Rabb'], ntr['al-Barr']], f"las mismas dos letras en orden "
                                  f"inverso, y un mismo paso recorrido en los dos sentidos: {i_('al-Barr')} sube, {i_('al-Rabb')} baja"),
                         it_libro('El Señor y el Viviente', [ntr['al-Rabb'], ntr['al-Ḥayy']], 'gemelos: el mismo paso en diagonal, '
                                  'hacia abajo'),
                         it_libro('Los que se cruzan a sí mismos', cruzados, 'seis sellos cuyo trazo forma una X, entre ellos el '
                                  'del Dios Único'),
                         it_libro('El Dios Único y Allāh', [ntr['al-Ilāh al-Wāḥid'], ntr['Allāh']], f"las cuatro casillas de la X "
                                  f"del Dios Único son las letras de {i_('Allāh')}, que se lee recorriéndola: sube por un trazo, cruza "
                                  f"por arriba y baja por el otro", traza=allah_x[0]),
                         it_libro('El designio y la medida', [ntr['al-Muqtadir'], ntr['al-Muqaddir']], f"la X de "
                                  f"{i_('al-Muqtadir')}, el que Cumple su designio, está hecha con las letras de {i_('al-Muqaddir')}, "
                                  f"el Determinador, que se lee en ella", traza=muqaddir_x[0]),
                         it_libro('La inclinación', [ntr['al-ʿAdl']], 'el Justo: un tejado de dos aguas iguales, que se inclina a un '
                                  'lado y al otro en la misma medida; su sello no se parece a ningún otro'),
                         it_libro('La vuelta', [ntr['al-Tawwāb']], 'el que siempre Vuelve traza tres lados de un rombo y queda a un '
                                  'paso de donde empezó'),
                         it_libro('El primero', [ntr['al-Ṣāḥib'], ntr['al-Bāriʾ'], ntr['al-Muqaddim']], 'el Compañero, el primero que '
                                  'se traza, tiene el sello del Hacedor y del que Adelanta'),
                         it_libro('La cercanía y la compañía', [ntr['al-Qarīb'], ntr['al-Rafīq']], 'el mismo sello; el Amable no toca '
                                  'a ningún Nombre'),
                         it_libro('El Preservador y el Uno', [ntr['al-Ḥāfiẓ'], ntr['al-Wāḥid']], 'el mismo sello')]}

# kun, kawn y huwa (cap. 2, §6): las palabras de las letras de Ibn ʿArabī, leídas en la tablilla; la alif, la que más sale
kun, kawn, huwa = leer_en('كن'), leer_en('كون'), leer_en('هو')
nun_kawn = kawn[0][-1]
assert not kun and len(kawn) == 1 and ntr['al-Mubīn'] in duenos[nun_kawn]
h_allah = [l for l in huwa if ntr['Allāh'] in duenos[l[0]]]
assert len(huwa) == 4 and len(h_allah) == 1 and Counter(l for r in G for l in r).most_common(1)[0] == ('ا', 40)
de_cam = lambda l: sorted({n for p in l for n in duenos[p]}, key=lambda n: por[n]['tr'])
NOTAS[coord(nun_kawn)] = (f"<b>La nūn de <i>kawn</i>.</b> La única lectura de <i>kawn</i>, lo creado, acaba en esta ن, "
                          f"que es de {i_('al-Mubīn')}, {por[ntr['al-Mubīn']]['glosa']}. <i>Kun</i>, «¡sé!», no se lee en la "
                          f"tablilla: ninguna ك toca una ن.")
NOTAS[coord(h_allah[0][0])] = (f"<b>La ه de <i>huwa</i>.</b> Desde esta ه de {i_('Allāh')} se lee <i>huwa</i>, «Él», hacia "
                               f"la و del Dios Único.")
kun_lect = {'titulo': 'Kun, kawn y huwa', 'cap': 2,
            'texto': ('Palabras de la ciencia de las letras de Ibn ʿArabī leídas en las casillas de la tablilla: <i>kun</i>, la '
                      'orden creadora, «¡sé!»; <i>kawn</i>, el ser que resulta de ella, y <i>huwa</i>, «Él», hecho de la ه y '
                      'la و. <i>Kun</i> no se lee: ninguna ك toca una ن. En tablillas con las mismas letras barajadas, '
                      'eso es corriente, y también salir <i>kawn</i> una vez y <i>huwa</i> cuatro. La alif, «raíz '
                      'subsistente por sí de las letras», es la letra que más casillas ocupa: cuarenta.'),
            'items': [it_libro('<i>kawn</i>', de_cam(kawn[0]), ', '.join(coord(p) for p in kawn[0]) + '; acaba en la ن de '
                               f'{i_("al-Mubīn")}', traza=kawn[0])] +
                     [it_libro(f'<i>huwa</i> · {i + 1}', de_cam(l), f'{coord(l[0])} y {coord(l[1])}' +
                               (f'; desde la ه de {i_("Allāh")}' if l in h_allah else ''), traza=l) for i, l in enumerate(huwa)]}

# la semana de los Awrād (cap. 16, §5; scripts/semana.py, de datos/awrad.json): cada oración con los Nombres de la lista que
# invoca; las vísperas con sus dos letras, las mañanas con su profeta y su planeta
import semana as SEM
let_tr = {x['tr']: set(x['letras']) for x in nom}
v_ = SEM.prueba_letras('vispera', let_tr)
pl_ = SEM.prueba_planeta()
SIMB = {p: s for p, s, _ in PLANETAS}
TIT_OR = {'apertura': 'la oración de apertura'} | {f'{m}-{d}': f'{"la víspera" if m == "vispera" else "la mañana"} del {d}'
                                                    for d in SEM.DIAS for m in ('vispera', 'manana')}


def it_oracion(o):
    ns = [ntr[t] for t in o['nombres']]
    if o['id'] == 'apertura':
        return it_libro('La apertura', ns, 'antes de las catorce') | {'clave': o['id']}
    d = o['dia']
    if o['momento'] == 'víspera':
        par = SEM.LETRAS[d]
        con = [t for t in o['nombres'] if let_tr[t] & set(par)]
        nota = (f'sus letras, <span lang="ar">{par[0]} {par[1]}</span>: las llevan {len(con)} de sus {len(ns)} Nombres')
        tit = f'Víspera del {d} · <span lang="ar">{par[0]} {par[1]}</span>'
    else:
        pl = SEM.PLANETA[d]
        de_su = pl_[4][d]
        del_ = {'Sol': 'del Sol', 'Luna': 'de la Luna'}.get(pl, f'de {pl}')
        nota = (f'{SEM.PROFETA[d]}, {SIMB[pl]} {pl}; ' + (f'{del_} en <i>Nomina Dei</i>: ' + ', '.join(i_(t) for t in de_su)
                                                         if de_su else f'ninguno es {del_} en <i>Nomina Dei</i>'))
        tit = f'Mañana del {d}'
    return it_libro(tit, ns, nota) | {'clave': o['id']}


semana_lect = {'titulo': 'La semana', 'cap': 16,
               'texto': (f'Las oraciones de Ibn ʿArabī para las noches y los días de la semana, los <i>Awrād</i>: una para la '
                         f'víspera y otra para la mañana de cada día, y una de apertura. Invocan {len({t for o in SEM.AW["oraciones"] for t in o["nombres"]})} '
                         f'de los {len(nom)} Nombres. Cada víspera llama con dos letras del abŷad, las de la columna de su día, y '
                         f'{v_[0]} de sus {v_[1]} Nombres llevan una de ellas; con las letras repartidas al azar entre las '
                         f'noches, {coma1(v_[2])} de media. Los días son de los profetas, y sus Nombres no siguen al planeta '
                         f'que <i>Nomina Dei</i> da a cada uno: {pl_[0]}, frente a {coma1(pl_[1])} al azar.'),
               'items': [it_oracion(SEM.ORACION[k]) for k in ['apertura'] + [f'{m}-{d}' for d in SEM.DIAS for m in ('vispera', 'manana')]]}
assert len(semana_lect['items']) == 15 and (v_[0], v_[1], pl_[0]) == (22, 49, 7)

# las Futūḥāt de Ibn ʿArabī (caps. 10, §7; 2, §4; 17, §7): las letras del capítulo 2 (datos/letras_futuhat.json, de
# investigacion/futuhat/letras.py) y el registro claro del 22. Un ítem con `celdas` enciende esas casillas, sin Nombres.
FU = json.load(open(os.path.join(AQUI, '..', 'datos', 'letras_futuhat.json'), encoding='utf-8'))['letras']
mayor_fu = lambda l: (FU[l]['elementos'] or [None])[0]
celdas_si = lambda cond: [[f, c] for f in range(LADO) for c in range(LADO) if cond(G[f][c])]
ar_ = lambda ls: f'<bdi lang="ar">{" ".join(ls)}</bdi>'   # bdi: que el árabe no descoloque la frase
ORD_AB = 'ابجدهوزحطيكلمنسعفصقرشتثخذضظغ'
RANGOS = [('Presencia divina', 'la Presencia divina', 'Siete'), ('hombre', 'el hombre', 'Ocho'),
          ('genios', 'los genios', 'Nueve'), ('ángeles', 'los ángeles', 'Diez')]
it_rango = []
for r, quien, esf in RANGOS:
    ls = [l for l in ORD_AB if FU[l].get('rango') == r]
    cs = celdas_si(lambda l: FU.get(l, {}).get('rango') == r)
    it_rango.append(it_libro(f'{esf} esferas · {quien}', [], f'{ar_(ls) if len(ls) < 5 else "las otras dieciocho letras"}: '
                             f'{len(cs)} casillas de {LADO * LADO}' + ('; escriben <i>azal</i>, la eternidad sin principio'
                                                                      if r == 'Presencia divina' else '')) | {'celdas': cs})
assert [len(i['celdas']) for i in it_rango] == [68, 19, 36, 238]
N_ALIF = ['Allāh', 'al-Mubdiʾ', 'al-Bāʿiṯ', 'al-Wāsiʿ', 'al-Ḥāfiẓ', 'al-Jāliq', 'al-Bāriʾ', 'al-Muṣawwir', 'al-Wahhāb',
          'al-Razzāq', 'al-Fattāḥ', 'al-Bāsiṭ', 'al-Muʿizz', 'al-Muʿīd', 'al-Rāfiʿ', 'al-Muḥyī', 'al-Wālī', 'al-Ŷāmiʿ',
          'al-Mugnī', 'al-Nāfiʿ', 'al-Rabb', 'al-Ẓāhir', 'al-Wāḥid', 'al-Awwal', 'al-Ājir', 'al-Ṣamad', 'al-Ganī',
          'al-Raqīb', 'al-Mubīn', 'al-Ḥaqq']           # Fut. I 65 (Marconi, 2022): el Nombre, los de los actos y los de la esencia
N_HAMZA = ['al-Qahhār', 'al-Qāhir', 'al-Muqtadir', 'al-Qawiyy', 'al-Qādir']   # I 66: además de los de la alif, la wāw y la yāʾ
assert all(t in ntr for t in N_ALIF + N_HAMZA)
letras_fut = {'titulo': 'Las letras en las Futūḥāt', 'cap': 2,
              'texto': ('El capítulo 2 de <i>al-Futūḥāt al-makkiyya</i>, el de las letras, las reparte en cuatro rangos por el '
                        'número de esferas de que procede cada una: siete, las de la Presencia divina; ocho, las del hombre; '
                        'nueve, las de los genios; diez, las de los ángeles. Las tres de la Presencia divina, <bdi lang="ar">ا ز ل</bdi>, '
                        '«significan la negación de la primacía, es decir, la eternidad sin principio (<i>azal</i>)», y '
                        'puestas en fila escriben <bdi lang="ar">أزل</bdi>. Cada letra tiene además sus Nombres de Dios.'),
              'items': it_rango + [
                  it_libro('Los Nombres de la alif', [ntr[t] for t in N_ALIF], 'la alif, «la que subsiste por sí en las '
                           'letras», tiene el Nombre <i>Allāh</i>, el atributo de la autosubsistencia y estos Nombres de los '
                           'actos y de la esencia'),
                  it_libro('Los Nombres de la hamza', [ntr[t] for t in N_HAMZA], 'los de la alif, la wāw y la yāʾ, y estos '
                           'cinco de los atributos, los de la fuerza')]}
it_elem = []
for e in FILAS:
    ls = [l for l in ORD_AB + 'ء' if mayor_fu(l) == e]
    cs = celdas_si(lambda l: mayor_fu(l) == e)
    it_elem.append(it_libro(f'El {e}', [], f'{ar_(ls)}: {len(cs)} casillas; con al-Būnī, '
                            f'{sum(DE[l] == e for r_ in G for l in r_)}') | {'celdas': cs})
sin_el = celdas_si(lambda l: mayor_fu(l) is None)
coinc = celdas_si(lambda l: mayor_fu(l) == DE[l])


def pred_(ls, el):
    c = Counter(el(l) for l in ls if el(l)).most_common(2)
    return c[0][0] if c and (len(c) == 1 or c[0][1] > c[1][1]) else None


conserva = sorted((ntr[x['tr']] for x in nom if pred_(x['letras'], DE.get) and pred_(x['letras'], DE.get) == pred_(x['letras'], mayor_fu)),
                  key=lambda n: por[n]['tr'])
assert (len(sin_el), len(coinc), len(conserva)) == (40, 59, 16)
elem_fut = {'titulo': 'Los elementos en las Futūḥāt', 'cap': 17,
            'texto': ('El reparto de las letras entre los elementos que da Ibn ʿArabī en el capítulo 2 de las <i>Futūḥāt</i>, '
                      'por el elemento mayor de cada letra, sobre las casillas de la principal. No cuenta el abŷad de cuatro en '
                      'cuatro, como al-Būnī, cuyo reparto sigue el libro: los dos coinciden en cinco letras de veintisiete, '
                      '<bdi lang="ar">ق د ص ظ و</bdi>. La alif no es de ningún elemento: «es el punto central del círculo y su circunferencia».'),
            'items': it_elem + [
                it_libro('La alif, sin elemento', [], f'{len(sin_el)} casillas') | {'celdas': sin_el},
                it_libro('Donde coinciden', [], f'{len(coinc)} casillas tienen el mismo elemento en los dos repartos') | {'celdas': coinc},
                it_libro('Los que conservan su elemento', conserva, 'el elemento que predomina en sus letras es el mismo en '
                         'los dos repartos')]}
registro = {'titulo': 'El registro claro', 'cap': 10,
            'texto': ('En el capítulo 22 de las <i>Futūḥāt</i>, Ibn ʿArabī ordena las ciencias del mundo creado en diecinueve '
                      'moradas, y pone las letras de la basmala, que ciñen la tablilla, entre sus correspondencias, con los '
                      'diecinueve guardianes del Fuego y los doce signos y los siete astros. La morada que las reúne «es la que '
                      'se llama el registro claro (<i>al-imām al-mubīn</i>)»: todo lo hemos contado en un registro claro (36:12).'),
            'items': [it_libro('La ن del registro claro', [ntr['al-Mubīn']], f'la única lectura de <i>kawn</i>, lo creado, acaba en una ن de '
                               f'{i_("al-Mubīn")}, el Clarificador, que da su adjetivo al registro', nun_kawn),
                      it_libro('Cuatro de las moradas', [ntr[t] for t in ('al-Ḥayy', 'al-Baṣīr', 'al-Samīʿ', 'al-Nūr')],
                               'los Nombres de la lista que el capítulo pone al frente de cuatro de las diecinueve: la vida '
                               'de los seres, la vista, el oído, y las luces y las tinieblas')]}
# lo que la ficha de una casilla dice de su letra en las Futūḥāt y en al-Būnī
DEL_R = {'Presencia divina': 'de la Presencia divina (siete esferas)', 'hombre': 'del hombre (ocho esferas)',
         'genios': 'de los genios (nueve esferas)', 'ángeles': 'de los ángeles (diez esferas)'}


def letra_fut(l):
    x, el = FU[l], FU[l]['elementos']
    e = ('' if not el else f'de {el[0]}' + ('' if len(el) == 1 else (f' y de {el[1]}' if x.get('iguales')
                                                                                         else f', y menor, de {el[1]}')))
    if x.get('deducido'):
        e += ' (no lo nombra: su naturaleza es calor y humedad)'
    ser = f'no tiene elemento y es {DEL_R[x["rango"]]}' if not el else f'es {e}' + (f'{", y" if " y " in e else " y"} {DEL_R[x["rango"]]}' if 'rango' in x else '')
    return (f'En las <i>Futūḥāt</i> de Ibn ʿArabī, la <bdi lang="ar">{l}</bdi> {ser}' + (f'; en al-Būnī, de {DE[l]}.' if l in DE else '.'))



# capítulo 10, «Las letras» (scripts/alfabeto.py): el alfabeto, los mundos y las clases, el Aliento del Misericordioso, y la
# ficha de la letra de cada casilla
import alfabeto as ALF
MUNDO_TXT = {'la Inmensidad': 'del mundo de la Inmensidad', 'el Malakūt': 'del <i>Malakūt</i>', 'el mundo intermedio':
             'del mundo intermedio', 'el Mulk': 'del <i>Mulk</i>', 'la mezcla de lo sensible y lo intermedio':
             'de la mezcla de lo sensible y lo intermedio', 'las débiles': 'de las letras débiles'}
CLASE_TXT = {'común': 'una de las seis comunes', 'de la apertura': 'una de las catorce que abren las suras',
             'ni común ni de la apertura': ''}
PUNTOS_TXT = ['sin punto', 'con un punto', 'con dos puntos', 'con tres puntos']
cel_de = lambda l: celdas_si(lambda x: x == l)
alfabeto_lect = {'titulo': 'El alfabeto', 'cap': 2,
                 'texto': ('Las veintiocho letras de la tablilla, en el orden en que salen de la boca, de la garganta a los '
                           'labios, como las recorre el capítulo 2 de las <i>Futūḥāt</i>: cada una con sus casillas encendidas. '
                           'La hamza no tiene casilla propia: la tablilla la escribe por su soporte.'),
                 'items': [it_libro(f'{ALF.NOMBRE[l]} · <bdi lang="ar">{l}</bdi>', [],
                                    f'{len(cel_de(l))} casillas; vale {ALF.VALOR[l]}; {MUNDO_TXT[ALF.MUNDO[l]]}' +
                                    (f'; {CLASE_TXT[ALF.CLASE[l]]}' if CLASE_TXT[ALF.CLASE[l]] else '')) | {'celdas': cel_de(l)}
                           for l in ALF.ARTICULACION if l != 'ء']}
assert len(alfabeto_lect['items']) == 28 and sum(len(i['celdas']) for i in alfabeto_lect['items']) == LADO * LADO
it_mundo = [it_libro(f'{m[0].upper() + m[1:]}', [], f'{ar_(list(ls))}: {len(c)} casillas') | {'celdas': c}
            for m, ls in ALF.MUNDOS if (c := celdas_si(lambda x, ls=ls: x in ls))]
con_p = celdas_si(lambda x: x in ALF.PUNTOS)
mundos_lect = {'titulo': 'Los mundos y las clases', 'cap': 2,
               'texto': ('Para Ibn ʿArabī las letras son «una comunidad» con sus mundos y sus clases (<i>Futūḥāt</i>, I 58). '
                         'Los mundos siguen al punto de articulación; la wāw y la yāʾ se cuentan en el de sus consonantes, '
                         'porque la tablilla no lleva vocales. Las clases van de las seis comunes, que no abren ni cierran '
                         'ninguna sura, a las catorce letras sueltas que abren algunas.'),
               'items': it_mundo + [
                   it_libro('Las catorce letras sueltas', [], f'{ar_(list(ALF.APERTURA))}: la mitad del alfabeto, '
                            f'{len(celdas_si(lambda x: x in ALF.APERTURA))} casillas') | {'celdas': celdas_si(lambda x: x in ALF.APERTURA)},
                   it_libro('Las seis comunes', [], f'{ar_(list(ALF.COMUNES))}: {len(celdas_si(lambda x: x in ALF.COMUNES))} '
                            f'casillas') | {'celdas': celdas_si(lambda x: x in ALF.COMUNES)},
                   it_libro('Con punto', [], f'quince letras, {len(con_p)} casillas, '
                            f'{sum(ALF.PUNTOS.get(x, 0) for r_ in G for x in r_)} puntos') | {'celdas': con_p},
                   it_libro('Sin punto', [], f'trece letras, {LADO * LADO - len(con_p)} casillas') |
                   {'celdas': celdas_si(lambda x: x not in ALF.PUNTOS)}]}
assert [len(i['celdas']) for i in mundos_lect['items']] == [7, 37, 197, 68, 12, 40, 244, 37, 134, 227]


def it_aliento(x):
    ns = [ntr[x['tr']]] if x['tr'] in ntr else []
    return it_libro(f'<bdi lang="ar">{x["letra"]}</bdi> · {i_(x["tr"])}', ns, x['grado'] +
                    ('' if ns else '; no está en la lista') + ('' if x['letra'] != 'ء' else
                                                              '; la hamza no tiene casilla propia')) | {'celdas': cel_de(x['letra'])}


aliento_lect = {'titulo': 'El Aliento del Misericordioso', 'cap': 2,
                'texto': ('En el capítulo 198 de las <i>Futūḥāt</i>, cada letra sale del Aliento del Misericordioso con un '
                          'Nombre que se orienta a producirla y un grado del cosmos: del Cálamo y la Tabla al hombre, de la '
                          'garganta a los labios. Cada una, con sus casillas y su Nombre.'),
                'items': [it_aliento(x) for x in ALF.ALIENTO.values()]}
assert len(aliento_lect['items']) == 28 and sum(1 for i in aliento_lect['items'] if i['ns']) == 27


def ficha_letra(l):
    x = ALF.ALIENTO.get(l)
    clase = CLASE_TXT[ALF.CLASE[l]]
    nombre = re.sub(r'^(ʿ?)(.)', lambda m: m[1] + m[2].upper(), ALF.NOMBRE[l])
    return (f'<b>{nombre}</b>, que vale {ALF.VALOR[l]}: '
            f'{MUNDO_TXT[ALF.MUNDO[l]]}' + (f', {clase}' if clase else '') + f', {PUNTOS_TXT[ALF.PUNTOS.get(l, 0)]}. ' +
            (f'En el Aliento del Misericordioso la produce {i_(x["tr"])}, con {x["grado"]}. ' if x else
             'No está en la serie del Aliento: «no es una letra». ') + letra_fut(l))


LETRAS = {l: ficha_letra(l) for l in ORD_AB}

CAPS = {'Los encuentros': 8, 'Las parejas': 9, 'Los parientes por el número': 12, 'Los ecos': 12, 'El cielo': 16, 'Los arcanos': 16}
for s in datos['lecturas']:
    s['cap'] = CAPS[s['titulo']]
por_titulo = {s['titulo']: s for s in datos['lecturas'] + [esquinas, tabla_calamo, rimas, basmala, sellos_lect, kun_lect, semana_lect,
                                                           registro, letras_fut, elem_fut, alfabeto_lect, mundos_lect, aliento_lect]}
datos['lecturas'] = [por_titulo[t] for t in ('Los encuentros', 'Las esquinas y el centro', 'Las parejas', 'La Tabla y el Cálamo',
                                             'El registro claro', 'El alfabeto', 'Los mundos y las clases',
                                             'Las letras en las Futūḥāt', 'Kun, kawn y huwa', 'El Aliento del Misericordioso',
                                             'Los parientes por el número', 'Las rimas del número', 'La basmala, 786', 'Los ecos',
                                             'Figuras de los sellos', 'El cielo', 'La semana', 'Los arcanos',
                                             'Los elementos en las Futūḥāt')]
# los apartados de la lista de lecturas (docs/2026-12-13-lecturas-indice-portada-diseno.md): las que se leen casilla a
# casilla (las letras) y las de los Nombres; las agrupaciones de lista.js son el tercero («La lista agrupada», tabla.js)
DE_LETRAS = {'El alfabeto', 'Los mundos y las clases', 'Las letras en las Futūḥāt', 'El Aliento del Misericordioso',
             'Kun, kawn y huwa', 'La Tabla y el Cálamo', 'El registro claro', 'Las esquinas y el centro',
             'Los elementos en las Futūḥāt'}
assert DE_LETRAS <= {x['titulo'] for x in datos['lecturas']}
for x in datos['lecturas']:
    x['grupo'] = 'letras' if x['titulo'] in DE_LETRAS else 'nombres'
datos['notas'] = NOTAS
datos['basmala_lectura'] = 'La basmala, 786'

LETRAS_PIE = ('Las letras de cada Nombre se reparten entre los cuatro elementos como en al-Būnī; sus cualidades se leen con '
              'el Horologium Sapientiae (capítulos 10 a 12), la Tetractys Causarum (libro V) y la Gramática sencilla (técnica '
              '1). Lo propio de cada letra viene de la ciencia de las letras: Sulamī, en Böwering (2012); Tustarī, en Garrido '
              '(2006); al-Būnī, en Coullaut (2009), y, en algunos, Ibn ʿArabī, en Beneito y Hirtenstein (2000).')
CAMINO_PIE = 'Cada Nombre es un camino de casilla en casilla; el banderín marca la letra por la que empieza, y sus ecos, a trazos, '
COLOR_PIE = 'Dos Nombres que comparten casilla nunca llevan el mismo color. '
REGLAS_PIE = ('Las reglas: cada Nombre parte de la casilla que señala su valor (o salta a la siguiente), va de vecina en vecina '
              'y cruza a otro donde la letra coincide; el orden en que se trazan lo da una búsqueda. ')
datos['pie'] = CAMINO_PIE + 'son los otros sitios donde se lee. ' + COLOR_PIE + REGLAS_PIE + LETRAS_PIE

# ---- las otras tablillas, con los mismos datos que la principal. Lo que se lee de cada Nombre va una sola vez, en TEXTOS,
# con las tablillas en que está: [tablilla, 'n', su número]
CAMPOS = ('glosa', 'planeta', 'cartas', 'significado', 'elementos', 'predomina', 'elemento', 'escalon', 'razon_elemento', 'letras_txt', 'rel')
TEXTOS = {x['tr']: {k: x.pop(k) for k in CAMPOS} for x in datos['nombres']}
for o in SEM.AW['oraciones']:   # en qué oraciones de los Awrād está: [clave de su lectura, título]
    for t in o['nombres']:
        TEXTOS[t].setdefault('awrad', []).append([o['id'], TIT_OR[o['id']]])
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
trad = {x['n']: x['tradicion'] for x in NOV['nombres']}
ns.sort(key=lambda x: trad[x['n']])   # en la lista, en el orden de la tradición
assert len(ns) == 99 and len({tuple(p) for x in ns for p in x['camino']}) == L * L
TABLILLAS['noventa'] = {
    'lado': L, 'basmala': [], 'tablilla': NOV['tablilla'], 'alfabeto': [], 'sombra': [],
    'nombres': ns, 'fuera': [], 'secciones': {}, 'familias': FAMILIAS, 'grupos': grupos, 'clave': None,
    'corto': '99', 'titulo': 'La tablilla de los noventa y nueve',
    'sub': f"Los 99 Nombres de la tradición en las {L * L} casillas de {L} × {L}, sin que sobre ninguna: "
           f"{NOV['letras']} letras, {NOV['cruces']} casillas compartidas",
    'vacia': 'Aquí no hay casillas vacías: por cada una pasa al menos un Nombre.',
    'intro': "<p>Los noventa y nueve Nombres de la lista más difundida, la de al-Tirmiḏī completada con <i>al-Aḥad</i> "
             "(la de <i>Physicians of the Heart</i> con <i>al-Māŷid</i> en lugar de <i>al-Muʿṭī</i>), en su orden en la lista, trazados con las "
             f"reglas de la principal en la tablilla más pequeña en que caben todos sin que sobre ninguna casilla: {L} × {L}. "
             f"{NOV['en_su_casilla']} parten de la casilla exacta de su valor.</p>",
    'pie': CAMINO_PIE + 'son los otros sitios donde se lee. ' + COLOR_PIE + REGLAS_PIE + LETRAS_PIE}


def lecturas_de(T, info):
    """Las lecturas de una tablilla que no es la principal (la de los 99; petición del usuario, 2026-12-13): las mismas
    preguntas que en la principal, hechas a sus casillas y a sus caminos. info: su json de build/ (con la traza)."""
    ns, grid, L = T['nombres'], T['tablilla'], T['lado']
    cas_ = {x['n']: {tuple(p) for p in x['camino']} for x in ns}
    d_ = lambda a, b: min(max(abs(p[0] - q[0]), abs(p[1] - q[1])) for p in cas_[a] for q in cas_[b])
    pasos_ = lambda d: 'comparten casilla' if not d else f"a {d} paso{'s' * (d != 1)}"
    por_ = {x['n']: x for x in ns}
    du = defaultdict(list)
    for x in ns:
        for q in x['camino']:
            du[tuple(q)].append(x['n'])
    nud = sorted((q for q, d in du.items() if len(d) >= 4), key=lambda q: (-len(du[q]), q[1], -q[0]))
    mx = max(len(x['toca']) for x in ns)
    sol = [x['n'] for x in ns if not x['toca']]
    esc, sin_n = set(), []
    for x in sorted(info['nombres'], key=lambda x: x['traza']):
        if cas_[x['n']] <= esc:
            sin_n.append(x['n'])
        esc |= cas_[x['n']]
    encuentros = {'titulo': 'Los encuentros',
                  'texto': f'{sum(len(d) > 1 for d in du.values())} de las {L * L} casillas son de más de un Nombre; ' +
                           ', '.join(f"{sum(len(du[q]) == k for q in nud)} reúnen a {NUM_ES[k]}"
                                     for k in sorted({len(du[q]) for q in nud}, reverse=True)) + '.',
                  'items': [item(f'{coord(q, L)} · {grid[q[0]][q[1]]}', du[q], f'{NUM_ES[len(du[q])]} Nombres', list(q)) for q in nud] +
                           [item('Los que más tocan', [x['n'] for x in ns if len(x['toca']) == mx], f'cada uno toca a {mx} Nombres')] +
                           ([item('Los solitarios', sol, 'no comparten una sola casilla')] if sol else []) +
                           ([item('Los que caben sin ocupar sitio', sin_n, 'se trazan enteros sobre letras ya escritas')] if sin_n else [])}
    par_ = []
    for la, lb in PAREJAS:
        a, b = de_l[la], de_l[lb]
        if a in por_ and b in por_:
            t3 = [t for t in TERCERO.get((la, lb), []) if n_de(t) in por_]
            r_ = relacion(pasos(por_[b]), pasos(por_[a])) if canon(pasos(por_[a])) == canon(pasos(por_[b])) else None
            par_.append(item(f"<i>{por_[a]['tr']}</i> · <i>{por_[b]['tr']}</i>", [a, b] + [n_de(t) for t in t3],
                             pasos_(d_(a, b)) + ('; el mismo sello' if r_ == 'igual' else f'; sellos semejantes ({r_})' if r_ else '') +
                             (f"; los reúne {' y '.join(i_(t) for t in t3)}" if t3 else '')))
    tr_ = [de_l[k] for k in (72, 73, 74, 75) if de_l[k] in por_]
    if len(tr_) == 4:
        par_.append(item('Las cuatro esquinas del Trono', tr_, '«Él es el Primero y el Último, el Manifiesto y el Oculto» '
                         f'(Corán 57:3); los más alejados, a {max(d_(a, b) for a, b in itertools.combinations(tr_, 2))} pasos'))
    val_ = defaultdict(list)
    for x in ns:
        val_[x['valor']].append(x['n'])
    pari_ = [v for _, v in sorted(val_.items()) if len(v) > 1]
    mas_ = sorted((x for x in ns if len(x['ecos']) >= 5), key=lambda x: -len(x['ecos']))
    sin_e = [x['n'] for x in ns if not x['ecos']]
    con_pl = lambda p: [x['n'] for x in ns if (planeta.get(llano(x['tr'])) or [None])[0] == p]
    sin_pl = [x['n'] for x in ns if not planeta.get(llano(x['tr']))]
    arc_ = []
    for num, carta, papel in arcanos:
        k_ = {llano(por_[n]['tr']): n for n in por_}
        en_ = [k_[k] for k in papel if k in k_]
        if en_:
            arc_.append(item(f'{num} · {carta}', en_, f"{len(en_)} en esta tablilla") |
                        {'papel': {n: papel[k][1] for k, n in k_.items() if k in papel}, 'otros': [], 'clave': num, 'largo': largo.get(num, '')})
    cel_ = lambda l: [[f, c] for f in range(L) for c in range(L) if grid[f][c] == l]
    alf_ = [item(f'{ALF.NOMBRE[l]} · <bdi lang="ar">{l}</bdi>', [], f'{len(cel_(l))} casillas; vale {ALF.VALOR[l]}') | {'celdas': cel_(l)}
            for l in ALF.ARTICULACION if l != 'ء' and cel_(l)]
    assert sum(len(i['celdas']) for i in alf_) == L * L and sum(len(i['ns']) for i in arc_) <= sum(len(a[2]) for a in arcanos)
    out = [
        {'titulo': 'El alfabeto', 'grupo': 'letras',
         'texto': f'Las letras de esta tablilla, en el orden en que salen de la boca, de la garganta a los labios: cada una con '
                  f'sus casillas encendidas. Son {len(alf_)} de las veintiocho.', 'items': alf_},
        encuentros,
        {'titulo': 'Las parejas',
         'texto': 'Los contrarios que la lista de <i>Physicians</i> pone uno tras otro, y <i>al-Raḥmān</i> y <i>al-Raḥīm</i>, de '
                  'una misma raíz, con su distancia en esta tablilla. Donde <i>Physicians</i> da un Nombre que reúne a los dos, va con ellos.',
         'items': par_},
        {'titulo': 'Los parientes por el número',
         'texto': 'Nombres del mismo valor abŷad. La regla 2 les da la misma casilla de partida, y por eso suelen quedar cerca.',
         'items': [item(f"{por_[v[0]]['valor']}", v, ' · '.join(i_(por_[n]['tr']) for n in v) +
                        (f'; {pasos_(d_(*v))}' if len(v) == 2 else '')) for v in pari_]},
        {'titulo': 'Los ecos',
         'texto': f'{sum(1 for x in ns if x["ecos"])} Nombres se leen también fuera de su camino, con letras de otros. Al elegir '
                  'un Nombre, sus ecos se dibujan a trazos.',
         'items': [item(i_(x['tr']), [x['n']], f"{len(x['ecos'])} ecos") for x in mas_] +
                  ([item('Sin ecos', sin_e, 'solo se leen en su propio camino')] if sin_e else [])},
        {'titulo': 'El cielo',
         'texto': 'Los Nombres de esta tablilla a los que <i>Nomina Dei</i> da un planeta, cada planeta con los suyos, y al final los que no tienen ninguno.',
         'items': [item(f'{s_} {p_}', d, f'{len(d)} Nombres') | {'clave': p_, 'largo': largo.get(p_, '')}
                   for p_, s_, _ in PLANETAS if (d := con_pl(p_))] +
                  ([item('Sin planeta', sin_pl, f'{len(sin_pl)} Nombres: <i>Nomina Dei</i> no les da ninguna esfera')] if sin_pl else [])},
        {'titulo': 'Los arcanos',
         'texto': 'Las cartas de <i>De Nominibus</i> que tienen algún Nombre de esta tablilla (su Apéndice A), cada una con los suyos.',
         'items': arc_},
    ]
    for x in out:
        x.setdefault('grupo', 'nombres')
    return out


TABLILLAS['noventa']['lecturas'] = lecturas_de(TABLILLAS['noventa'], NOV)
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
assert sum(len(t['nombres']) for t in E['tablillas'].values()) == len(nom)                # cada Nombre, en una

# la tablilla elemental: una propuesta aparte de las cuatro (no las reemplaza): todos los Nombres en un 19 × 19 partido en
# cuatro piezas de forma libre, una por elemento (scripts/esferas.py)
S = json.load(open(os.path.join(BUILD, 'esferas.json'), encoding='utf-8'))
# shortcut: si esferas.json es de otra lista (la búsqueda de sus piezas con la de 166 está pendiente), la web va sin ella
ELEMENTAL = sorted(x['tr'] for x in S['nombres']) == sorted(x['tr'] for x in nom)
if not ELEMENTAL:
    print('AVISO: build/esferas.json no tiene los Nombres de la lista actual; la tablilla elemental queda fuera')
if ELEMENTAL:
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
        'intro': f"<p>Una propuesta, aparte de las cuatro tablillas de los elementos, que siguen como están: los {len(ns)} en un solo "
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

# el 786 de la basmala en las otras tablillas (libro, cap. 12, §7.6): la nota de la casilla que señala
for ident, txt in (('jupiter', f"Aquí empieza {i_('al-Ḥayy')}, el Viviente, que vale 18, lo mismo que deja el 786 en las tablillas de "
                               "ocho por ocho."),
                   ('tierra', f"Pasa por ella {i_('al-Raḥīm')}, la última palabra de la basmala."),
                   ('aire', f"En doce por doce, el 786 deja 66, el valor de {i_('Allāh')}, y aquí empieza {i_('al-Wakīl')}, el "
                            f"Fiduciario, que vale lo mismo que {i_('Allāh')}: la fórmula que pone un acto en manos de Dios cae "
                            "en aquel en cuyas manos se pone.")):
    T_ = TABLILLAS[ident]
    p_ = senala_l(VB, T_['lado'])
    quien = {x['tr'] for x in T_['nombres'] if list(p_) in x['camino']}
    empieza = {x['tr'] for x in T_['nombres'] if x['camino'][0] == list(p_)}
    # shortcut: las menores son provisionales (investigacion/mejor_cuadrado/l166/provisionales.py); si la casilla del 786 ya no
    # dice lo que dice el texto, la nota solo da quién pasa. Volver al assert cuando estén las de menores.py
    if not {'jupiter': 'al-Ḥayy' in empieza, 'tierra': 'al-Raḥīm' in quien, 'aire': empieza == {'al-Wakīl'}}[ident]:
        print(f'AVISO: la casilla del 786 en {ident} ya no dice lo del libro (cap. 12, §7.6)')
        txt = 'Pasan por ella ' + ', '.join(i_(t) for t in sorted(quien)) + '.' if quien else ''
    T_.setdefault('notas', {})[coord(p_, T_['lado'])] = (f"<b>La casilla del 786.</b> La basmala vale 786; en esta tablilla, de "
                                                         f"{T_['lado']} de lado, señala esta casilla. " + txt)

# dónde dice el Corán cada Nombre, del sitio de estudio del Corán (../datos/coran_nombres.json, de scripts/coran_nombres.py):
# por transliteración, su número en el sitio (para enlazar su cuadrado mágico y su cúfico), las aleyas que lo escriben tal
# cual y lo dicen de Dios, las de su raíz (o que cita al-Tilimsānī), las que cita al-Tilimsānī y su raíz en el sitio
CN = json.load(open(os.path.join(AQUI, '..', 'datos', 'coran_nombres.json'), encoding='utf-8'))
EN_TABLILLA = {x['tr'] for x in nom}
CORAN = {'sitio': CN['sitio'], 'nombres': {t: {'n': d['n'], 'tal': ' '.join(d['tal']), 'raiz': ' '.join(d['raiz']),
                                                'libro': d['libro'], 'url_raiz': d['url_raiz']} for t, d in CN['nombres'].items()
                                           if t in EN_TABLILLA}}
# shortcut: los doce del cap. 558 quedan sin «En el Corán» hasta correr scripts/coran_nombres.py donde está el sitio
FUT558 = {x['tr'] for x in json.load(open(os.path.join(AQUI, '..', 'datos', 'futuhat558.json'), encoding='utf-8'))}
assert EN_TABLILLA - set(CORAN['nombres']) <= FUT558, f"coran_nombres.json no da {EN_TABLILLA - set(CORAN['nombres']) - FUT558}"
assert len(CN['nombres']['Allāh']['tal']) > 1800 and CN['nombres']['al-Baṣīr']['tal'][:2] == ['2:96', '2:110']

with open(os.path.join(AQUI, 'datos.js'), 'w', encoding='utf-8') as f:
    f.write('// Generado por generar.py a partir de ../build/tabula.json, noventa.json, septenario.json, elementos.json y esferas.json: '
            'no se edita a mano.\n')
    f.write('const TABLILLAS = ' + json.dumps(TABLILLAS, ensure_ascii=False) + ';\n')
    f.write('const TEXTOS = ' + json.dumps(TEXTOS, ensure_ascii=False) + ';\n')
    f.write('const LETRAS = ' + json.dumps(LETRAS, ensure_ascii=False) + ';\n')
    f.write('const CORAN = ' + json.dumps(CORAN, ensure_ascii=False) + ';\n')
print(f'{len(nom)} Nombres en la principal, en {ncolores(nom)} colores; contactos de vecindad del mismo color: {choques} de '
      f'{sum(w for w in peso.values() if w < 1000)}; {sum(len(s["items"]) for s in datos["lecturas"])} lecturas; '
      f'{len(TABLILLAS)} tablillas')
