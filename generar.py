# Datos de la visualización (tablilla.html): lee ../build/tabula.json (la principal) y ../build/noventa.json (la de los 99
# de la tradición). Da a cada Nombre un color de modo que dos Nombres
# que comparten casilla nunca coincidan y dos que se tocan (casillas vecinas) coincidan lo menos posible, le añade lo que
# se lee en él (sello, ecos, contrario, planeta, cartas) y arma las «lecturas» de la principal. Escribe datos.js:
# TABLILLAS, cada una con sus caminos y sus textos, y TEXTOS, lo que se lee de cada Nombre (una vez) y en qué tablillas
# está. Cada Nombre lleva su número (nombres.numero, el orden alfabético); las parejas de Physicians se dicen por su número
# en la lista (`lista`). Uso: python3 generar.py (tras scripts/tabula.py y noventa.py).
import glob, itertools, json, os, random, re, sys, unicodedata
from collections import Counter, defaultdict

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', 'scripts'))
from sellos import FAMILIAS, analizar, familia, pasos, canon, relacion, flechas  # familias y semejantes
from ecos import ecos
from septenario import PLANETAS                                         # el cielo de Nomina Dei
from tabula import coord, letras, senala as senala_l
from elementos import DE, elemento, FILAS, elemento_y_escalon, SENTIDO, MAYOR, mayores, empatados, predomina
import importlib.util as _ilu
_s = _ilu.spec_from_file_location('comprobar_letras', os.path.join(AQUI, '..', 'investigacion', 'elementos_ibn_arabi', 'comprobar.py'))
_CL = _ilu.module_from_spec(_s)
_s.loader.exec_module(_CL)   # «Las letras» de cada ficha, desde Ibn ʿArabī (2026-12-18): la misma comprobación que los borradores
CUAL_F = {'fuego': 'cálido y seco', 'aire': 'cálido y húmedo', 'agua': 'fría y húmeda', 'tierra': 'fría y seca'}
EL_ART = {'fuego': 'el fuego', 'aire': 'el aire', 'agua': 'el agua', 'tierra': 'la tierra'}
DE_ART = {'fuego': 'del fuego', 'aire': 'del aire', 'agua': 'del agua', 'tierra': 'de la tierra'}


def datos_letras(x):
    """La línea de la ficha bajo las letras: la cuenta por el elemento mayor de cada letra (Ibn ʿArabī), el elemento del
    Nombre y el escalón que lo da (capítulo 5, §2), y la cuenta de al-Būnī."""
    ls, (e, esc) = letras(x['ar']), (x['elemento'], x['escalon'])
    cuenta = lambda c: ' · '.join(f'{k} {c[k]}' for k in FILAS if c[k])
    t = ' y '.join(EL_ART[k] for k in empatados(x))
    s = {'mayor': f'predomina {EL_ART[e]}, {CUAL_F[e]}',
         'menor': f'empatan {t}; por el elemento menor de sus letras, es {DE_ART[e]}, {CUAL_F[e]}',
         'al-Būnī': f'empatan {t}; con al-Būnī, que da a cada letra un solo elemento, es {DE_ART[e]}, {CUAL_F[e]}',
         'sentido': f'empatan {t}; por su sentido, es {DE_ART[e]}, {CUAL_F[e]}: '
                    + re.sub(r'\*([^*]+)\*', r'<i>\1</i>', SENTIDO.get(x['tr'], {}).get('razon', ''))}[esc]
    return (f'Por el elemento mayor de cada letra (Ibn ʿArabī): {cuenta(Counter(k for l in ls for k in mayores(l)))}; {s}. '
            f'Con al-Būnī: {cuenta(Counter(DE[l] for l in ls))}.')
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
    'corto': 'Extensión', 'titulo': 'La extensión',
    'sub': f"Los {len(nom)} Nombres de todas las listas en las {D['lado'] ** 2} casillas de {D['lado']} × {D['lado']}, sin que "
           "sobre ninguna, con la basmala alrededor",
    'vacia': 'Aquí no hay casillas vacías: por cada una pasa al menos un Nombre.',
    'familias': FAMILIAS,
    'grupos': [{'familia': g['familia'], 'nombres': g['nombres']} for g in A['grupos']],
    'nombres': [{k: x[k] for k in ('n', 'ar', 'tr', 'glosa', 'camino', 'valor', 'toca')} |
                {'color': col[x['n']], 'familia': familia(pasos(x)), 'grupo': grupo.get(x['n'], (None,))[0],
                 'relacion': grupo.get(x['n'], (None, None))[1], 'ecos': ecos(x), 'contrario': contrario.get(x['n']),
                 'planeta': planeta.get(llano(x['tr'])), 'num': x['n']} for x in nom],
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
# el significado: su glosa, las de los otros, las citas en el corpus, la página de su presencia del cap. 558, estilo y largo
sys.path.insert(0, os.path.join(AQUI, '..', 'investigacion', 'significados', 'reescritura'))
from comprobar import fallos as _fallos, significado as _significado
_mal = {t: f for t, c in apartados('nombres.md').items() if (f := _fallos(t, _significado(c)))}
assert not _mal, f'nombres.md: {_mal}'
for x in datos['nombres']:
    k = llano(x['tr'])
    x['cartas'] = de_carta.get(k, [])
    sig, _, let = re.split(r'^- \*\*', textos[k], maxsplit=1, flags=re.M)[0].partition('### Las letras')
    x['significado'] = html(sig)
    # las letras como se trazan, con su elemento en Ibn ʿArabī (el mayor y el menor; la alif, ninguno), y el elemento del
    # Nombre por los cuatro escalones (capítulo 5, §2); el texto, primero Ibn ʿArabī y luego al-Būnī (_CL.fallos_letras)
    x['elementos'] = [[l, ' y '.join(MAYOR[l]) or 'ninguno'] for l in letras(x['ar'])]
    x['elemento'], x['escalon'] = elemento_y_escalon(x)
    x['letras_datos'] = datos_letras(x)
    assert let.strip(), f"nombres.md, {x['tr']}: falta «### Las letras»"
    x['letras_txt'] = html(let)
    assert not (_f := _CL.fallos_letras(x, let)), f"nombres.md, {x['tr']}: «Las letras»: {_f}"
    # lo propio de alguna letra, con su página (Sulamī en Böwering, Tustarī en Garrido, al-Būnī en Coullaut)
    for fuente, a, b in (('Böwering', 348, 365), ('Garrido', 93, 97), ('Coullaut', 580, 598)):
        for cita in re.findall(rf'{fuente}, pp?\. ([^);]*)', let):
            assert all(a <= int(n) <= b for n in re.findall(r'\d+', cita)), f"nombres.md, {x['tr']}: {fuente}, p. {cita} fuera de {a}–{b}"
    # tercer párrafo, en algunos: Ibn ʿArabī en los Awrād (Beneito y Hirtenstein, 2000); sus citas, tal cual en la traducción
    for par in _CL.partes(let)[2]:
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
     'texto': 'Los contrarios que la lista de Meyer et al. pone uno tras otro, y <i>al-Raḥmān</i> y <i>al-Raḥīm</i>, de '
              'una misma raíz. Donde Meyer et al. dan un Nombre que reúne a los dos, va con ellos.',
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
     'texto': 'Los Nombres a los que este libro da un planeta (capítulo 5, §1), cada planeta con los suyos, y al final los que no tienen ninguno.',
     'items': [item(f'{s} {p}', d, f'{len(d)} Nombres') | {'clave': p, 'largo': largo.get(p, '')}
               for p, s, _ in PLANETAS for d in [[x['n'] for x in datos['nombres'] if x['planeta'] and x['planeta'][0] == p]]] +
              [item('Sin planeta', sin_planeta, f'{len(sin_planeta)} Nombres: el reparto no les da ninguna esfera')]},
    {'titulo': 'Los arcanos',
     'texto': 'Las veintidós cartas con los Nombres que este libro da a cada una (capítulo 8, §6): el regente, la polaridad y su '
              'trascendente, la corte y el temple; al final de cada una, los que no están en la lista. '
              'Cada carta se lee con las <i>Meditaciones sobre los 22 arcanos mayores del tarot</i>, de autor anónimo.',
     'items': [arcano(*a) for a in arcanos]},
]

# ---- lecturas del libro (2026-12-10): las esquinas y el centro (cap. 15), la Tabla y el Cálamo (cap. 17), las rimas del
# número y el 786 de la basmala (cap. 11), figuras de los sellos (cap. 7). Todo se calcula aquí; los asserts guardan que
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


def leer_en(pal, G_=None):
    """Las lecturas de una palabra en la tablilla terminada (la principal, o G_): sus letras, en su orden, en casillas vecinas."""
    G_ = G_ or G
    LADO = len(G_)
    res = []

    def ir(cam):
        if len(cam) == len(pal):
            res.append(cam)
            return
        f, c = cam[-1]
        for i, j in itertools.product((-1, 0, 1), repeat=2):
            q = (f + i, c + j)
            if (i or j) and 0 <= q[0] < LADO and 0 <= q[1] < LADO and q not in cam and G_[q[0]][q[1]] == pal[len(cam)]:
                ir(cam + [q])
    for f, c in itertools.product(range(LADO), repeat=2):
        if G_[f][c] == pal[0]:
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
        f"Meyer et al. dan a su raíz el sentido de la estaca que sostiene la tienda."),
       ('1·19', 'La última casilla de la cuenta', f"La 360, y en ella {i_('al-Rafīʿ')}, el Sublime, que vale exactamente 360: "
        f"lo más alto cierra el círculo."),
       ('19·19', 'La última que se lee', f"La comparten {i_('al-Qādir')}, el Capaz, y {i_('al-Muqaddir')}, el Determinador: el poder y la medida: "
        f"la lectura acaba en lo que está decretado."),
       ('10·10', 'El centro', f"La casilla 180, la mitad de la cuenta, es una س de {i_('al-Samīʿ')}, el que Oye, que vale 180. "
        f"En el centro de la figura, el oído.")]
for f, t, txt in ESQ:
    NOTAS[f] = f'<b>{t}.</b> {txt}'
esquinas = {'titulo': 'Las esquinas y el centro', 'cap': 15,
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
tabla_calamo = {'titulo': 'La Tabla y el Cálamo', 'cap': 17,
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
rimas = {'titulo': 'Las rimas del número', 'cap': 11,
         'texto': 'Lo que el valor abŷad de cada Nombre rima con su sentido: una segunda lengua, hecha de sumas.',
         'items': [it_libro('La lista vale aḥad', porv(lambda v: v == cifras), f'ninguno vale {len(nom)}, los Nombres de la lista; sus cifras suman {cifras}, el valor del Único, el menor de todos'),
                   it_libro('Múltiplos de diecinueve', m19, '19 son las letras de la basmala y el lado de la tablilla; ' +
                            ', '.join(f"{por[n]['valor']}" for n in m19)),
                   it_libro('Los primos', primos, f'{len(primos)} Nombres de valor indivisible, entre ellos el Único (13), el Uno (19) y el Primero (37)'),
                   it_libro('La Luz, un cuadrado', cuad, '256 = 16 × 16: el único valor que se dibuja como una tablilla llena'),
                   it_libro('La tabla de Júpiter', [ntr['al-Muʾmin']], '136, la suma del cuadrado de Júpiter (1 a 16); de Júpiter también en el reparto de los planetas'),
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
basmala = {'titulo': 'La basmala, 786', 'cap': 11,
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
# las X del Dios Único y de al-Muqtadir (cap. 7, §4): sus cuatro casillas son las letras de Allāh y de al-Muqaddir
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
sellos_lect = {'titulo': 'Figuras de los sellos', 'cap': 7,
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

# la semana de los Awrād (cap. 8, §5; scripts/semana.py, de datos/awrad.json): cada oración con los Nombres de la lista que
# invoca; las vísperas con sus dos letras, las mañanas con su profeta y su planeta
import semana as SEM
let_tr = {x['tr']: set(x['letras']) for x in nom}
v_ = SEM.prueba_letras('vispera', let_tr)
pl_ = SEM.prueba_planeta()
SIMB = {p: s for p, s, _ in PLANETAS}
TIT_OR = {'apertura': 'la oración de apertura'} | {f'{m}-{d}': f'{"la víspera" if m == "vispera" else "la mañana"} del {d}'
                                                    for d in SEM.DIAS for m in ('vispera', 'manana')}


def it_oracion(o, ntr_=ntr, let_=let_tr, de_su_=None):
    """Una oración de los Awrād con los Nombres de la tablilla que invoca (ntr_, let_: los de la tablilla; de_su_: los del
    planeta de cada día que están en ella)."""
    ns = [ntr_[t] for t in o['nombres'] if t in ntr_]
    if o['id'] == 'apertura':
        return it_libro('La apertura', ns, 'antes de las catorce') | {'clave': o['id']}
    d = o['dia']
    if o['momento'] == 'víspera':
        par = SEM.LETRAS[d]
        con = [t for t in o['nombres'] if t in let_ and let_[t] & set(par)]
        nota = (f'sus letras, <span lang="ar">{par[0]} {par[1]}</span>: las llevan {len(con)} de sus {len(ns)} Nombres')
        tit = f'Víspera del {d} · <span lang="ar">{par[0]} {par[1]}</span>'
    else:
        pl = SEM.PLANETA[d]
        de_su = (de_su_ or pl_[4])[d]
        del_ = {'Sol': 'del Sol', 'Luna': 'de la Luna'}.get(pl, f'de {pl}')
        nota = (f'{SEM.PROFETA[d]}, {SIMB[pl]} {pl}; ' + (f'{del_} en el reparto de base: ' + ', '.join(i_(t) for t in de_su)
                                                         if de_su else f'ninguno es {del_} en el reparto de base'))
        tit = f'Mañana del {d}'
    return it_libro(tit, ns, nota) | {'clave': o['id']}


semana_lect = {'titulo': 'La semana', 'cap': 8,
               'texto': (f'Las oraciones de Ibn ʿArabī para las noches y los días de la semana, los <i>Awrād</i>: una para la '
                         f'víspera y otra para la mañana de cada día, y una de apertura. Invocan {len({t for o in SEM.AW["oraciones"] for t in o["nombres"]})} '
                         f'de los {len(nom)} Nombres. Cada víspera llama con dos letras del abŷad, las de la columna de su día, y '
                         f'{v_[0]} de sus {v_[1]} Nombres llevan una de ellas; con las letras repartidas al azar entre las '
                         f'noches, {coma1(v_[2])} de media. Los días son de los profetas, y sus Nombres no siguen al planeta '
                         f'que les da el reparto de base (el del capítulo 5, §1, sin la ampliación): {pl_[0]}, frente a {coma1(pl_[1])} al azar.'),
               'items': [it_oracion(SEM.ORACION[k]) for k in ['apertura'] + [f'{m}-{d}' for d in SEM.DIAS for m in ('vispera', 'manana')]]}
assert len(semana_lect['items']) == 15 and (v_[0], v_[1], pl_[0]) == (22, 49, 7)

# el Ŷawšan al-kabīr (cap. 3, §4; apéndice F; datos/jawshan.json, de investigacion/jawshan/leer.py): cada sección de
# Nombres con los de la lista que invoca; los Nombres de la lista al frente de un compuesto, y los que no invoca
JW = json.load(open(os.path.join(AQUI, '..', 'datos', 'jawshan.json'), encoding='utf-8'))
JW_SOLO, JW_COMP = defaultdict(list), defaultdict(list)     # Nombre → secciones
for it in JW['items']:
    if it['lista'] and it['tipo'] == 'nombre':
        JW_SOLO[it['lista']].append(it['sec'])
    elif it['lista'] or it['cabeza']:
        JW_COMP[it['lista'] or it['cabeza']].append(it['sec'])
JW_FUERA = [x['tr'] for x in nom if x['tr'] not in JW_SOLO and x['tr'] not in JW_COMP]
secs_ = lambda ss: ', '.join(map(str, dict.fromkeys(ss)))
# En el umbral (2026-12-21; datos/umbral.json, de investigacion/umbral/palabras.py): las 95 palabras del Ŷawšan de raíz
# nueva, que esperan casilla mientras la búsqueda intenta trazarlas en 19 × 19 con los 166, sin dar prioridad a ninguno
# (investigacion/jawshan/encaje/afinar19.py). En la principal son los de fuera: al final de la lista, con su ficha; su texto,
# de significados/umbral.md (mientras falte, el sentido de su raíz en el sitio de estudio del Corán)
UMB = json.load(open(os.path.join(AQUI, '..', 'datos', 'umbral.json'), encoding='utf-8'))
assert len(UMB) == 95
UMB_I = {w['tr']: i for i, w in enumerate(UMB)}
UMB_DE = lambda t: UMB_I.get({'Sayyidanā': 'Sayyid'}.get(t, t))      # en la oración, «nuestro Soberano»
datos['secciones']['umbral'] = {
    'titulo': 'En el umbral',
    'aviso': f'{len(UMB)} Nombres del <i>Ŷawšan al-kabīr</i>, de raíz que no está en la lista, esperan su casilla: la '
             'búsqueda que intenta trazarlos en la tablilla con los otros, sin dar prioridad a ninguno, sigue en marcha.'}
for w in UMB:
    datos['fuera'].append({'tr': w['tr'], 'ar': w['llano'], 'glosa': w['glosa'], 'valor': w['valor'], 'senala': w['senala'],
                           'rc': list(senala_l(w['valor'])), 'seccion': 'umbral', 'nota': f"secc. {w['sec']} del Ŷawšan",
                           'porque': f"Lo invoca el <i>Ŷawšan al-kabīr</i> en la sección {w['sec']}. Espera casilla: la "
                                     'búsqueda que intenta trazarlo con los otros sigue en marcha.'})
assert all(datos['fuera'][i]['senala'] == coord(senala_l(w['valor'])) for i, w in enumerate(UMB))


def it_seccion(s, ntr_=ntr, de_='de la lista', umbral=True):
    """Una sección del Ŷawšan con los Nombres de la tablilla que invoca (ntr_); las demás invocaciones, con su glosa."""
    its = [i for i in JW['items'] if i['sec'] == s]
    ns = list(dict.fromkeys(ntr_[i['lista']] for i in its if i['lista'] in ntr_))
    nota = '; '.join(i_(i['lista']) if i['lista'] in ntr_ else f"{i_(i['lista'] or i['tr'])}, {i.get('glosa') or por[ntr[i['lista']]]['glosa']}"
                     for i in its)
    umb = [UMB_DE(i['tr']) for i in its if umbral and i.get('tr') and UMB_DE(i['tr']) is not None]
    return (it_libro(f'Sección {s}', ns, f'{len(ns)} {de_}: {nota}') | {'clave': f'jawshan-{s}'}
            | ({'fuera': umb, 'fuera_t': 'En el umbral:'} if umb else {}))


jawshan_lect = {'titulo': 'El Ŷawšan al-kabīr', 'cap': 3,
                'texto': (f'La súplica de la Gran Cota de Malla, en el texto de al-Kafʿamī: cien secciones y '
                          f'{len(JW["items"])} invocaciones. Las de una palabra están en las {len(JW["asaluka"])} secciones '
                          f'que piden a Dios por Su Nombre, y ahí se invocan {len(JW_SOLO)} de los {len(nom)} Nombres de la '
                          f'lista; otros {len(set(JW_COMP) - set(JW_SOLO))} solo salen al frente de un compuesto, y '
                          f'{len(JW_FUERA)} no se invocan. Cada sección, con sus diez invocaciones: las que no están en la '
                          f'lista, con una glosa propia (apéndice F).'),
                'items': [it_seccion(s) for s in JW['asaluka']] +
                         [it_libro('Al frente de un compuesto', [ntr[t] for t in JW_COMP],
                                   '; '.join(f'{i_(t)} (secc. {secs_(ss)})' for t, ss in sorted(JW_COMP.items())))
                          | {'clave': 'jawshan-compuestos'},
                          it_libro('Los que no invoca', [ntr[t] for t in JW_FUERA],
                                   f'{len(JW_FUERA)} de los {len(nom)}: ni solos ni al frente de un compuesto')]}
assert (len(JW['items']), len(JW_SOLO), len(set(JW_COMP) - set(JW_SOLO)), len(JW_FUERA)) == (1001, 111, 13, 42)
# En el umbral, en la pestaña de las lecturas (el usuario, 2026-12-21): las 95, por su sección del Ŷawšan; cada palabra
# abre su ficha (datos['fuera'])
_secs_u = list(dict.fromkeys(w['sec'] for w in UMB))
umbral_lect = {'titulo': 'En el umbral', 'cap': 3,
               'texto': (f'{len(UMB)} palabras del <i>Ŷawšan al-kabīr</i>, de {len({w["raiz"] for w in UMB})} raíces que no '
                         'están en la lista, esperan su casilla: la búsqueda que intenta trazarlas en la tablilla con los otros, '
                         'sin dar prioridad a ninguno, sigue en marcha. Cada una tiene su ficha, con su raíz en el Corán, lo que '
                         'dicen de ella Lane y Sabzawārī, su sección de la súplica y sus letras. Van por la sección en que se '
                         'invocan.'),
               'items': [it_libro(f'Sección {s}', [], ', '.join(i_(w['tr']) for w in UMB if w['sec'] == s))
                         | {'fuera': [UMB_I[w['tr']] for w in UMB if w['sec'] == s], 'fuera_t': 'En el umbral:'}
                         for s in _secs_u]}
assert sum(len(it['fuera']) for it in umbral_lect['items']) == len(UMB)

# las Futūḥāt de Ibn ʿArabī (caps. 17, §7; 2, §4; 9, §§4–5): las letras del capítulo 2 (datos/letras_futuhat.json, de
# investigacion/futuhat/letras.py) y el registro claro del 22. Un ítem con `celdas` enciende esas casillas, sin Nombres.
FU = json.load(open(os.path.join(AQUI, '..', 'datos', 'letras_futuhat.json'), encoding='utf-8'))['letras']
mayor_fu = lambda l: (FU[l]['elementos'] or [None])[0]
celdas_en = lambda G_, cond: [[f, c] for f in range(len(G_)) for c in range(len(G_)) if cond(G_[f][c])]
celdas_si = lambda cond: celdas_en(G, cond)
ar_ = lambda ls: f'<bdi lang="ar">{" ".join(ls)}</bdi>'   # bdi: que el árabe no descoloque la frase
ORD_AB = 'ابجدهوزحطيكلمنسعفصقرشتثخذضظغ'
RANGOS = [('Presencia divina', 'la Presencia divina', 'Siete'), ('hombre', 'el hombre', 'Ocho'),
          ('genios', 'los genios', 'Nueve'), ('ángeles', 'los ángeles', 'Diez')]
N_ALIF = ['Allāh', 'al-Mubdiʾ', 'al-Bāʿiṯ', 'al-Wāsiʿ', 'al-Ḥāfiẓ', 'al-Jāliq', 'al-Bāriʾ', 'al-Muṣawwir', 'al-Wahhāb',
          'al-Razzāq', 'al-Fattāḥ', 'al-Bāsiṭ', 'al-Muʿizz', 'al-Muʿīd', 'al-Rāfiʿ', 'al-Muḥyī', 'al-Wālī', 'al-Ŷāmiʿ',
          'al-Mugnī', 'al-Nāfiʿ', 'al-Rabb', 'al-Ẓāhir', 'al-Wāḥid', 'al-Awwal', 'al-Ājir', 'al-Ṣamad', 'al-Ganī',
          'al-Raqīb', 'al-Mubīn', 'al-Ḥaqq']           # Fut. I 65 (Marconi, 2022): el Nombre, los de los actos y los de la esencia
N_HAMZA = ['al-Qahhār', 'al-Qāhir', 'al-Muqtadir', 'al-Qawiyy', 'al-Qādir']   # I 66: además de los de la alif, la wāw y la yāʾ
assert all(t in ntr for t in N_ALIF + N_HAMZA)
y_ = lambda ts: ', '.join(ts[:-1]) + ' y ' + ts[-1] if len(ts) > 1 else ts[0]
en_ext = lambda ts: f"; {y_([i_(t) for t in ts])} {'están' if len(ts) > 1 else 'está'} en la extensión" if ts else ''


def letras_fut_de(G_, ntr_):
    """Las letras en las Futūḥāt (cap. 2, §4) sobre las casillas de una tablilla, con los Nombres de la alif y de la hamza
    que están en ella; los que no, se dicen."""
    it_rango = []
    for r, quien, esf in RANGOS:
        ls = [l for l in ORD_AB if FU[l].get('rango') == r]
        cs = celdas_en(G_, lambda l: FU.get(l, {}).get('rango') == r)
        it_rango.append(it_libro(f'{esf} esferas · {quien}', [], f'{ar_(ls) if len(ls) < 5 else "las otras dieciocho letras"}: '
                                 f'{len(cs)} casillas de {len(G_) ** 2}' + ('; escriben <i>azal</i>, la eternidad sin principio'
                                                                           if r == 'Presencia divina' else '')) | {'celdas': cs})
    return {'titulo': 'Las letras en las Futūḥāt', 'cap': 2,
            'texto': ('El capítulo 2 de <i>al-Futūḥāt al-makkiyya</i>, el de las letras, las reparte en cuatro rangos por el '
                      'número de esferas de que procede cada una: siete, las de la Presencia divina; ocho, las del hombre; '
                      'nueve, las de los genios; diez, las de los ángeles. Las tres de la Presencia divina, <bdi lang="ar">ا ز ل</bdi>, '
                      '«significan la negación de la primacía, es decir, la eternidad sin principio (<i>azal</i>)», y '
                      'puestas en fila escriben <bdi lang="ar">أزل</bdi>. Cada letra tiene además sus Nombres de Dios.'),
            'items': it_rango + [
                it_libro('Los Nombres de la alif', [ntr_[t] for t in N_ALIF if t in ntr_], 'la alif, «la que subsiste por sí en las '
                         'letras», tiene el Nombre <i>Allāh</i>, el atributo de la autosubsistencia y estos Nombres de los '
                         'actos y de la esencia' + en_ext([t for t in N_ALIF if t not in ntr_])),
                it_libro('Los Nombres de la hamza', [ntr_[t] for t in N_HAMZA if t in ntr_], 'los de la alif, la wāw y la yāʾ, y estos '
                         'cinco de los atributos, los de la fuerza' + en_ext([t for t in N_HAMZA if t not in ntr_]))]}


letras_fut = letras_fut_de(G, ntr)
assert [len(i['celdas']) for i in letras_fut['items'][:4]] == [68, 19, 36, 238]
it_elem = []
for e in FILAS:
    ls = [l for l in ORD_AB + 'ء' if mayor_fu(l) == e]
    cs = celdas_si(lambda l: mayor_fu(l) == e)
    it_elem.append(it_libro(f"{'La' if e == 'tierra' else 'El'} {e}", [], f'{ar_(ls)}: {len(cs)} casillas; con al-Būnī, '
                            f'{sum(DE[l] == e for r_ in G for l in r_)}') | {'celdas': cs})
sin_el = celdas_si(lambda l: mayor_fu(l) is None)
coinc = celdas_si(lambda l: mayor_fu(l) == DE[l])


def pred_(ls, el):
    c = Counter(el(l) for l in ls if el(l)).most_common(2)
    return c[0][0] if c and (len(c) == 1 or c[0][1] > c[1][1]) else None


conserva = sorted((ntr[x['tr']] for x in nom if pred_(x['letras'], DE.get) and pred_(x['letras'], DE.get) == pred_(x['letras'], mayor_fu)),
                  key=lambda n: por[n]['tr'])
assert (len(sin_el), len(coinc), len(conserva)) == (40, 59, 16)
elem_fut = {'titulo': 'Los elementos en las Futūḥāt', 'cap': 9,
            'texto': ('El reparto de las letras entre los elementos que da Ibn ʿArabī en el capítulo 2 de las <i>Futūḥāt</i>, '
                      'por el elemento mayor de cada letra, sobre las casillas de la principal. No cuenta el abŷad de cuatro en '
                      'cuatro, como al-Būnī, cuyo reparto el libro sigue ahora solo para desempatar: los dos coinciden en cinco letras de veintisiete, '
                      '<bdi lang="ar">ق د ص ظ و</bdi>. La alif no es de ningún elemento: «es el punto central del círculo y su circunferencia».'),
            'items': it_elem + [
                it_libro('La alif, sin elemento', [], f'{len(sin_el)} casillas') | {'celdas': sin_el},
                it_libro('Donde coinciden', [], f'{len(coinc)} casillas tienen el mismo elemento en los dos repartos') | {'celdas': coinc},
                it_libro('Los Nombres en que coinciden', conserva, 'el elemento que predomina en sus letras es el mismo en '
                         'los dos repartos')]}
registro = {'titulo': 'El registro claro', 'cap': 17,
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
def mundos_de(G_):
    """Los mundos y las clases de las letras (cap. 2, §§2–3 y 8) sobre las casillas de una tablilla."""
    cs = lambda cond: celdas_en(G_, cond)
    con_p = cs(lambda x: x in ALF.PUNTOS)
    return {'titulo': 'Los mundos y las clases', 'cap': 2,
            'texto': ('Para Ibn ʿArabī las letras son «una comunidad» con sus mundos y sus clases (<i>Futūḥāt</i>, I 58). '
                      'Los mundos siguen al punto de articulación; la wāw y la yāʾ se cuentan en el de sus consonantes, '
                      'porque la tablilla no lleva vocales. Las clases van de las seis comunes, que no abren ni cierran '
                      'ninguna sura, a las catorce letras sueltas que abren algunas.'),
            'items': [it_libro(f'{m[0].upper() + m[1:]}', [], f'{ar_(list(ls))}: {len(c)} casillas') | {'celdas': c}
                      for m, ls in ALF.MUNDOS if (c := cs(lambda x, ls=ls: x in ls))] + [
                it_libro('Las catorce letras sueltas', [], f'{ar_(list(ALF.APERTURA))}: la mitad del alfabeto, '
                         f'{len(cs(lambda x: x in ALF.APERTURA))} casillas') | {'celdas': cs(lambda x: x in ALF.APERTURA)},
                it_libro('Las seis comunes', [], f'{ar_(list(ALF.COMUNES))}: {len(cs(lambda x: x in ALF.COMUNES))} '
                         f'casillas') | {'celdas': cs(lambda x: x in ALF.COMUNES)},
                it_libro('Con punto', [], f'quince letras, {len(con_p)} casillas, '
                         f'{sum(ALF.PUNTOS.get(x, 0) for r_ in G_ for x in r_)} puntos') | {'celdas': con_p},
                it_libro('Sin punto', [], f'trece letras, {len(G_) ** 2 - len(con_p)} casillas') |
                {'celdas': cs(lambda x: x not in ALF.PUNTOS)}]}


mundos_lect = mundos_de(G)
assert [len(i['celdas']) for i in mundos_lect['items']] == [7, 37, 197, 68, 12, 40, 244, 37, 134, 227]


def it_aliento(x, G_=None, ntr_=None, falta=lambda t: '; no está en la lista'):
    G_, ntr_ = G_ or G, ntr_ or ntr
    ns = [ntr_[x['tr']]] if x['tr'] in ntr_ else []
    return it_libro(f'<bdi lang="ar">{x["letra"]}</bdi> · {i_(x["tr"])}', ns, x['grado'] +
                    ('' if ns else falta(x['tr'])) + ('' if x['letra'] != 'ء' else
                                                      '; la hamza no tiene casilla propia')) | {'celdas': celdas_en(G_, lambda l: l == x['letra'])}


def aliento_de(G_=None, ntr_=None, falta=lambda t: '; no está en la lista'):
    """El Aliento del Misericordioso (cap. 2, §7): cada letra con su Nombre y sus casillas en una tablilla."""
    return {'titulo': 'El Aliento del Misericordioso', 'cap': 2,
            'texto': ('En el capítulo 198 de las <i>Futūḥāt</i>, cada letra sale del Aliento del Misericordioso con un '
                      'Nombre que se orienta a producirla y un grado del cosmos: del Cálamo y la Tabla al hombre, de la '
                      'garganta a los labios. Cada una, con sus casillas y su Nombre.'),
            'items': [it_aliento(x, G_, ntr_, falta) for x in ALF.ALIENTO.values()]}


aliento_lect = aliento_de()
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

# ---- las mansiones de la Luna (2026-12-22, a petición del usuario; libro, cap. 8, §8): datos/mansiones.json, de
# investigacion/mansiones/mansiones.py. Cada mansión con su Nombre en Ibn ʿArabī (cap. 198) y los que propone el libro por su
# sentido [P], encendidos si están en la tablilla; su letra y su juicio en al-Būnī
MANS = json.load(open(os.path.join(AQUI, '..', 'datos', 'mansiones.json'), encoding='utf-8'))['mansiones']
_JUICIO = {'propicia': 'propicia', 'mixta': 'mixta', 'maligna': 'maligna', '—': 'sin juicio'}


def mansiones_de(ntr_):
    """Las veintiocho mansiones en una tablilla (ntr_: transliteración → n de sus Nombres): los que no están en ella, de la
    extensión o del umbral."""
    fuera = lambda t: '' if t in ntr_ else ' (fuera de esta tablilla)'
    items = []
    for m in MANS:
        ia, b_ = m['ibn_arabi'], m['buni']
        ns = [ntr_[t] for t in [ia['tr']] + [x['tr'] for x in m['propuesta']] if t in ntr_]
        desc = (f"<i>{m['tr']}</i>, {m['sentido']} ({m['estrellas']}). Ibn ʿArabī le da la <bdi lang=\"ar\">{ia['letra']}</bdi> "
                f"y {i_(ia['tr'])}{fuera(ia['tr'])}, el Nombre que produce {ia['grado']}. En al-Būnī, la "
                f"<bdi lang=\"ar\">{b_['letra']}</bdi>, {_JUICIO[b_['juicio']]}: {b_['uso']}.")
        cursiva = lambda z: re.sub(r'\*([^*]+)\*', r'<i>\1</i>', z)
        largo = f'<p>{desc}</p>' + ''.join(f"<p>{i_(x['tr'])}{fuera(x['tr'])}: {cursiva(x['razon'])}</p>" for x in m['propuesta'])
        nota = f"{m['sentido']}; {i_(ia['tr'])}"
        items.append(it_libro(f"{m['n']} · {m['tr']}", ns, nota, largo=largo))
    return {'titulo': 'Las mansiones de la Luna', 'cap': 8,
            'texto': ('La Luna se aloja cada noche en una de las veintiocho mansiones. Ibn ʿArabī da a cada una un Nombre, '
                      'una letra y un grado del mundo; al-Būnī, una letra del <i>abŷad</i> y un juicio. Con ellos, los '
                      'Nombres que el libro le propone por su sentido, cada uno con su razón.'),
            'items': items}


assert len(MANS) == 28 and [m['ibn_arabi']['letra'] for m in MANS] == list(ALF.ALIENTO)
import importlib.util as _ilu                        # hay otros comprobar.py: este se carga por su ruta
_spec = _ilu.spec_from_file_location('comprobar_mansiones', os.path.join(AQUI, '..', 'investigacion', 'mansiones', 'comprobar.py'))
_comp_mans = _ilu.module_from_spec(_spec)
_spec.loader.exec_module(_comp_mans)                 # las aleyas, las citas y las páginas de propuesta.tsv
assert _comp_mans.main(), 'investigacion/mansiones/propuesta.tsv no pasa comprobar.py'
mansiones_lect = mansiones_de(ntr)
assert sum(1 for it in mansiones_lect['items'] if MANS[mansiones_lect['items'].index(it)]['ibn_arabi']['tr'] in ntr) == 27

# ---- la explicación propia de cada entrada de las lecturas (petición del usuario, 2026-12-16: «la explicación es genérica
# para todos los miembros de una categoría»): a mano, en significados/lecturas.md, «## Lectura · entrada» (la entrada como
# se lee, sin marcas); en la de los 99, «## Los 99 · Lectura · entrada» si difiere. Las letras del alfabeto toman su entrada
# del capítulo 2, §9. Quedan sin ella las lecturas cuya nota ya es la explicación de cada entrada (EXENTAS), y el planeta y
# la carta la tienen de grupos.md. Las agrupaciones de la lista («Por el valor · …») las lee lista.py.
EXPL = {re.sub(r'\s+', ' ', t): c for t, c in apartados('lecturas.md').items()}
DE_SU_TABLILLA = {'Los encuentros', 'Los parientes por el número', 'Los ecos'}
SIN_TEXTO = set()   # (lectura, entrada) que van sin texto propio en lecturas.md: los parientes nuevos de la de los 99
EXENTAS = {'Las esquinas y el centro', 'La Tabla y el Cálamo', 'El registro claro', 'Las rimas del número', 'La basmala, 786',
           'El Ŷawšan al-kabīr', 'En el umbral', 'Las mansiones de la Luna', 'Las coordenadas de la orla'}
sin_marcas = lambda s: re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', s)).strip()
from comprobar import esta as _esta, VICIOS as _VICIOS


def _entrada_cap2():
    """Las entradas de «Letra por letra» (capítulo 2, §9), por su letra: «**La alif** (ا, I 65). …»."""
    cap = open(os.path.join(AQUI, '..', 'libro', '02_Las_letras.md'), encoding='utf-8').read()
    sec = cap.split('## 9. Letra por letra', 1)[1].split('\n## ', 1)[0]
    out = {}
    for p in re.split(r'\n\s*\n', sec):
        m = re.match(r'\*\*La [^*]+\*\* \((\S)', p.strip())
        if m:
            p = re.sub(r'\s*\*\*\[[EDPOX]\]\*\*|\[\^[^\]]+\]', '', p.strip())
            out[m[1]] = html(re.sub(r'\*\*([^*\n]+)\*\*', r'<b>\1</b>', p))
    return out


CAP2 = _entrada_cap2()
assert len(CAP2) == 29, f'capítulo 2, §9: {len(CAP2)} entradas'
USADAS = set()


def explicar(lecturas, prefijo=''):
    for s in lecturas:
        for it in s['items']:
            if s['titulo'] == 'El alfabeto':
                it['largo'] = CAP2[re.search(r'lang="ar">(.)<', it['titulo'])[1]]
                continue
            k = f"{s['titulo']} · {sin_marcas(it['titulo'])}"
            # en la de los 99, los encuentros, los parientes y los ecos son otros: siempre con su prefijo
            k = prefijo + k if prefijo and (prefijo + k in EXPL or s['titulo'] in DE_SU_TABLILLA) else k
            if k in EXPL:
                USADAS.add(k)
                t = EXPL[k]
                for c in citas_l(t):
                    assert len(c) < 12 or _esta(c), f'lecturas.md, {k}: cita que no está en el corpus: «{c[:100]}»'
                for v in _VICIOS:
                    assert not re.search(v, t, re.I), f'lecturas.md, {k}: estilo: {re.search(v, t, re.I)[0]}'
                assert 15 <= len(re.findall(r'\w+', t)) <= 220, f'lecturas.md, {k}: largo'
                it['largo'] = html(t) + it.get('largo', '')
            assert it.get('largo') or s['titulo'] in EXENTAS or (s['titulo'], it['titulo']) in SIN_TEXTO, f'lecturas.md: falta «## {k}»'


def citas_l(t):
    out, nivel, ini = [], 0, 0
    for i, c in enumerate(t):
        if c == '«':
            ini, nivel = (i + 1 if nivel == 0 else ini), nivel + 1
        elif c == '»' and nivel:
            nivel -= 1
            if not nivel:
                out.append(t[ini:i])
    return out


CAPS = {'Los encuentros': 15, 'Las parejas': 16, 'Los parientes por el número': 11, 'Los ecos': 11, 'El cielo': 8, 'Los arcanos': 8}
for s in datos['lecturas']:
    s['cap'] = CAPS[s['titulo']]
por_titulo = {s['titulo']: s for s in datos['lecturas'] + [esquinas, tabla_calamo, rimas, basmala, sellos_lect, kun_lect, semana_lect,
                                                           jawshan_lect, umbral_lect, mansiones_lect,
                                                           registro, letras_fut, elem_fut, alfabeto_lect, mundos_lect, aliento_lect]}
datos['lecturas'] = [por_titulo[t] for t in ('Los encuentros', 'Las esquinas y el centro', 'Las parejas', 'La Tabla y el Cálamo',
                                             'El registro claro', 'El alfabeto', 'Los mundos y las clases',
                                             'Las letras en las Futūḥāt', 'Kun, kawn y huwa', 'El Aliento del Misericordioso',
                                             'Los parientes por el número', 'Las rimas del número', 'La basmala, 786', 'Los ecos',
                                             'Figuras de los sellos', 'El cielo', 'La semana', 'Los arcanos',
                                             'Los elementos en las Futūḥāt',
                                             'El Ŷawšan al-kabīr', 'En el umbral', 'Las mansiones de la Luna')]   # al final: los índices ?l=i.j no cambian
# los apartados de la lista de lecturas (docs/2026-12-13-lecturas-indice-portada-diseno.md): las que se leen casilla a
# casilla (las letras) y las de los Nombres; las agrupaciones de lista.js son el tercero («La lista agrupada», tabla.js)
DE_LETRAS = {'El alfabeto', 'Los mundos y las clases', 'Las letras en las Futūḥāt', 'El Aliento del Misericordioso',
             'Kun, kawn y huwa', 'La Tabla y el Cálamo', 'El registro claro', 'Las esquinas y el centro',
             'Los elementos en las Futūḥāt'}
assert DE_LETRAS <= {x['titulo'] for x in datos['lecturas']}
for x in datos['lecturas']:
    x['grupo'] = 'letras' if x['titulo'] in DE_LETRAS else 'umbral' if x['titulo'] == 'En el umbral' else 'nombres'
explicar(datos['lecturas'])
datos['notas'] = NOTAS
datos['basmala_lectura'] = 'La basmala, 786'

LETRAS_PIE = ('Las letras de cada Nombre se leen como las lee Ibn ʿArabī en las <i>Futūḥāt</i>: la raíz y las letras que se le '
              'añaden, las vocales, que la tablilla no escribe, y el elemento de cada letra (capítulo 2). El del Nombre es el que '
              'predomina en ellas; si empatan, deciden el elemento menor de sus letras, el reparto de al-Būnī y, al final, su '
              'sentido. Después, la lectura breve de al-Būnī; de alguna letra, Sulamī, en Böwering (2012), o Tustarī, en Garrido '
              '(2006), y, en algunos, los <i>Awrād</i>, en Beneito y Hirtenstein (2000).')
CAMINO_PIE = 'Cada Nombre es un camino de casilla en casilla; el banderín marca la letra por la que empieza, y sus ecos, a trazos, '
COLOR_PIE = 'Dos Nombres que comparten casilla nunca llevan el mismo color. '
REGLAS_PIE = ('Las reglas: cada Nombre parte de la casilla que señala su valor (o salta a la siguiente), va de vecina en vecina '
              'y cruza a otro donde la letra coincide; el orden en que se trazan lo da una búsqueda. ')
datos['pie'] = CAMINO_PIE + 'son los otros sitios donde se lee. ' + COLOR_PIE + REGLAS_PIE + LETRAS_PIE

# ---- las otras tablillas, con los mismos datos que la principal. Lo que se lee de cada Nombre va una sola vez, en TEXTOS,
# con las tablillas en que está: [tablilla, 'n', su número]
CAMPOS = ('glosa', 'planeta', 'cartas', 'significado', 'elementos', 'elemento', 'escalon', 'letras_datos', 'letras_txt', 'rel')
TEXTOS = {x['tr']: {k: x.pop(k) for k in CAMPOS} for x in datos['nombres']}
for o in SEM.AW['oraciones']:   # en qué oraciones de los Awrād está: [clave de su lectura, título]
    for t in o['nombres']:
        TEXTOS[t].setdefault('awrad', []).append([o['id'], TIT_OR[o['id']]])
for t, ss in JW_SOLO.items():   # en qué secciones del Ŷawšan se invoca, solo o al frente de un compuesto: [clave, texto]
    TEXTOS[t]['jawshan'] = [[f'jawshan-{s}', f'sección {s}'] for s in dict.fromkeys(ss)]
for t, ss in JW_COMP.items():
    TEXTOS[t].setdefault('jawshan', []).append(['jawshan-compuestos', f'en un compuesto, secc. {secs_(ss)}'])
JW_RAIZ = defaultdict(dict)   # las invocaciones de su raíz que no están en la lista (nuevos.tsv, «pariente»): tr → [glosa, secc.]
for it in JW['items']:
    for t in it.get('pariente') or []:
        JW_RAIZ[t].setdefault(it['tr'], [it['glosa'], []])[1].append(it['sec'])
assert set(JW_RAIZ) <= set(TEXTOS), set(JW_RAIZ) - set(TEXTOS)
for t, vs in JW_RAIZ.items():
    TEXTOS[t]['jawshan_raiz'] = [f'<i>{tr}</i>, {g} (secc. {secs_(ss)})' for tr, (g, ss) in vs.items()]
assert (sum(1 for it in JW['items'] if it.get('pariente')), len(JW_RAIZ)) == (36, 45), (len(JW_RAIZ),)
# las fichas del umbral: como las de la lista, sin planeta ni cartas; el elemento por la misma regla (los cinco que decide
# el sentido, en palabras.py); En el Corán, la raíz y las aleyas en que sale la palabra tal cual
_RC = {r['raiz'].translate(str.maketrans({'أ': 'ء', 'إ': 'ء', 'آ': 'ء', 'ؤ': 'ء', 'ئ': 'ء'})): r
       for r in json.load(open(os.path.join(AQUI, '..', 'datos', 'raices_coranicas.json'), encoding='utf-8'))['raices']}
txt_u = {llano(t): c for t, c in apartados('umbral.md').items()}
# el planeta o la carta que propone investigacion/umbral/cielo_arcanos.json, con su línea en umbral.md
_CA = json.load(open(os.path.join(AQUI, '..', 'investigacion', 'umbral', 'cielo_arcanos.json'), encoding='utf-8'))
SIMBOLO = {p: s_ for p, s_, _ in PLANETAS}
for w in UMB:
    v = _CA[w['tr']]
    esperado = {v['planeta']} if v['planeta'] else set()
    esperado |= {f"{v['carta'][0]} · {v['carta'][1]}"} if v['carta'] else set()
    dado = {k for k, _ in re.findall(r'^- \*\*([^*]+?) \(propuesta\):\*\* (.+)$', txt_u.get(llano(w['tr']), ''), re.M)}
    assert dado == esperado, f"umbral.md, {w['tr']}: la propuesta dice {dado}, cielo_arcanos.json {esperado}"
_su = _ilu.spec_from_file_location('comprobar_umbral', os.path.join(AQUI, '..', 'investigacion', 'umbral', 'comprobar.py'))
_CU = _ilu.module_from_spec(_su); _su.loader.exec_module(_CU)   # la misma comprobación que los borradores (ENCARGO.md)
_mal = {w['tr']: f for w in UMB if llano(w['tr']) in txt_u and (f := _CU.fallos(w, txt_u[llano(w['tr'])]))}
assert not _mal, f'umbral.md: {_mal}'
assert set(txt_u) <= {llano(w['tr']) for w in UMB}, f'umbral.md: sobra {set(txt_u) - {llano(w["tr"]) for w in UMB}}'
for w in UMB:
    x = {'tr': w['tr'], 'ar': w['llano'], 'elemento': w['elemento'], 'escalon': w['escalon']}
    assert (w['elemento'], w['escalon']) == (elemento_y_escalon(x) if w['escalon'] != 'sentido' else (w['elemento'], 'sentido'))
    if w['escalon'] == 'sentido':
        SENTIDO.setdefault(w['tr'], {'elemento': w['elemento'], 'razon': w['razon']})
    rc = _RC.get(w['raiz_ar'])
    prop = dict(re.findall(_CU.PROP, txt_u.get(llano(w['tr']), ''), re.M))   # planeta o carta propuestos
    sig, _, let = re.sub(_CU.PROP, '', txt_u.get(llano(w['tr']), ''), flags=re.M).partition('### Las letras')
    if not sig.strip() and rc:
        sig = f"*{w['tr']}*, {w['glosa']}. Su raíz, {w['raiz']}, es la de «{rc['sentido']}». {rc['explicacion']}"
    TEXTOS[w['tr']] = {'glosa': w['glosa'], 'planeta': None, 'cartas': [], 'rel': {}, 'significado': html(sig),
                       'elementos': [[l, ' y '.join(MAYOR[l]) or 'ninguno'] for l in w['letras']],
                       'elemento': w['elemento'], 'escalon': w['escalon'], 'letras_datos': datos_letras(x),
                       'letras_txt': html(let) if let.strip() else '',
                       'jawshan': [[f"jawshan-{w['sec']}", f"sección {w['sec']}"]],
                       'cielo_prop': [[k, SIMBOLO.get(k, ''), html(v, False)] for k, v in prop.items()],
                       'coran_u': {'raiz': w['raiz'], 'sentido': rc['sentido'] if rc else '', 'veces': w['coran']['raiz_veces'],
                                   'suras': w['coran']['raiz_suras'], 'tal': ' '.join(w['coran']['aleyas'])}}
# en qué presencia del capítulo 558 de las Futūḥāt está (investigacion/futuhat/cap558/presencias.json): la del Nombre del
# encabezado o, si el encabezado no nombra ninguno de la lista, la de su siervo, y la de los otros siervos que nombra
# (`tambien`: los que no encabezan ninguna; cap. 15, §1); su título, de la traducción, y su página
_PRES = json.load(open(os.path.join(AQUI, '..', 'investigacion', 'futuhat', 'cap558', 'presencias.json'), encoding='utf-8'))
_ENC = re.findall(r'^## (\d+)\. (.+)$', open(os.path.join(AQUI, '..', 'investigacion', 'futuhat', 'fuente', 'es', 'cap558.md'),
                                             encoding='utf-8').read(), re.M)
assert [int(k) for k, _ in _ENC] == list(range(len(_PRES))), 'la traducción y presencias.json no tienen las mismas presencias'
_NTR = {x['n']: x['tr'] for x in D['nombres']}
for p_, (_, enc) in zip(_PRES, _ENC):
    tit = re.search(r'la presencia[^(]*\([^)]*\)', enc, re.I)[0]
    tit = re.sub(r'\*(.+?)\*', r'<i>\1</i>', tit[0].upper() + tit[1:])
    for n_ in (p_['encabezado'] or [h['n'] for h in p_['tabula']]) + p_['tambien']:
        TEXTOS[_NTR[n_]].setdefault('futuhat', []).append(f"{tit}, IV {p_['pagina']}")
assert sum('futuhat' in v for v in TEXTOS.values()) >= 100, 'faltan presencias en las fichas'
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


# Una sola tablilla en la web, la de los 99 de la tradición (la lista de al-Tirmiḏī con al-Aḥad); la de 19 × 19 salió del
# proyecto el 2026-12-22 (el usuario: «solamente centrar todo el proyecto en la tabula de 99 nombres»; mapa en
# docs/2026-12-22-solo-99-mapa.md). `datos` sigue armando aquí los Nombres de la lista y lo que se lee de cada uno (TEXTOS).
TABLILLAS = {}
NOV = json.load(open(os.path.join(BUILD, 'noventa.json'), encoding='utf-8'))
L = NOV['lado']
ns, grupos = caminos_de(NOV['nombres'], NOV['tablilla'])
trad = {x['n']: x['tradicion'] for x in NOV['nombres']}
ns.sort(key=lambda x: trad[x['n']])   # en la lista, en el orden de la tradición
for x in ns:
    x['num'] = trad[x['n']]           # el número que se muestra: el de la tradición (`n` es interno, el de las direcciones)
assert len(ns) == 99 and len({tuple(p) for x in ns for p in x['camino']}) == L * L
TABLILLAS['noventa'] = {
    'lado': L, 'basmala': [], 'orla': NOV['orla'], 'tablilla': NOV['tablilla'], 'alfabeto': [], 'sombra': [],
    'nombres': ns, 'fuera': [], 'secciones': {}, 'familias': FAMILIAS, 'grupos': grupos, 'clave': None,
    'corto': '99', 'titulo': 'La tabla de los Nombres de Dios',
    # en la cabecera, en lugar del subtítulo: la aleya 2:115, en castellano (traducción propia, cotejada con el texto de
    # Tanzil, quran-simple)
    'aleya': {'es': 'De Dios son el oriente y el occidente: adondequiera que os volváis, allí está el rostro de Dios. '
                    'Dios es inmenso y lo sabe todo.',
              'ref': 'Corán 2:115'},
    'sub': f"Los 99 Nombres de la tradición en las {L * L} casillas de {L} × {L}, sin que sobre ninguna: "
           f"{NOV['letras']} letras, {NOV['cruces']} casillas compartidas",
    'vacia': 'Aquí no hay casillas vacías: por cada una pasa al menos un Nombre.',
    'intro': "<p>Los noventa y nueve Nombres de la lista más difundida, la de al-Tirmiḏī completada con <i>al-Aḥad</i> "
             "(la de Meyer et al. con <i>al-Māŷid</i> en lugar de <i>al-Muʿṭī</i>), cada uno con su número en la tradición, "
             f"trazados con las reglas del libro en la tablilla más pequeña en que caben todos sin que sobre ninguna casilla: "
             f"{L} × {L}. {NOV['en_su_casilla']} parten de la casilla exacta de su valor. Alrededor, las catorce letras solares, "
             "arriba y abajo, y las catorce lunares, a los lados. Los demás Nombres de la lista, hasta 265, son su extensión: "
             "no están en la tablilla, y cada uno tiene su ficha en la lectura «Fuera de esta tablilla».</p>",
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
         'texto': 'Los contrarios que la lista de Meyer et al. pone uno tras otro, y <i>al-Raḥmān</i> y <i>al-Raḥīm</i>, de '
                  'una misma raíz, con su distancia en esta tablilla. Donde Meyer et al. dan un Nombre que reúne a los dos, va con ellos.',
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
         'texto': 'Los Nombres de esta tablilla a los que este libro da un planeta (capítulo 5, §1), cada planeta con los suyos, y al final los que no tienen ninguno.',
         'items': [item(f'{s_} {p_}', d, f'{len(d)} Nombres') | {'clave': p_, 'largo': largo.get(p_, '')}
                   for p_, s_, _ in PLANETAS if (d := con_pl(p_))] +
                  ([item('Sin planeta', sin_pl, f'{len(sin_pl)} Nombres: el reparto no les da ninguna esfera')] if sin_pl else [])},
        {'titulo': 'Los arcanos',
         'texto': 'Las cartas que tienen algún Nombre de esta tablilla (capítulo 8, §6), cada una con los suyos. '
                  'Cada carta se lee con las <i>Meditaciones sobre los 22 arcanos mayores del tarot</i>, de autor anónimo.',
         'items': arc_},
    ]
    for x in out:
        x.setdefault('grupo', 'nombres')
    return out


def lecturas_libro99(T, info):
    """Las lecturas del libro sobre la de los 99, que el libro reescrito pone en el centro (2026-12-21; el usuario: «ambas
    deben seguir siendo super completas»): las esquinas y el centro (cap. 15), la Tabla y el Cálamo (cap. 17), las letras
    de Ibn ʿArabī (cap. 2), las rimas del número y el 786 (cap. 11), los sellos (cap. 7), la semana (cap. 8), los elementos
    de las Futūḥāt (cap. 9) y el Ŷawšan (cap. 3). Las mismas preguntas que en la principal, con lo que dan sus casillas;
    los asserts guardan que los textos digan lo que dan los datos y lo que dice el libro (scripts/verificar.py comprueba las
    mismas cifras en el libro). No llevan «El registro claro» ni «En el umbral», que son de la extensión. Devuelve las
    lecturas y las notas de las casillas."""
    G9, L9, ns9 = T['tablilla'], T['lado'], T['nombres']
    por9, n9 = {x['n']: x for x in ns9}, {x['tr']: x['n'] for x in ns9}
    inf = {x['tr']: x for x in info['nombres']}            # salto, traza, letras, tradición
    du9 = defaultdict(list)
    for x in ns9:
        for q in x['camino']:
            du9[tuple(q)].append(x['n'])
    cel9 = lambda s_: (int(s_.split('·')[0]) - 1, L9 - int(s_.split('·')[1]))
    co9 = lambda q: coord(q, L9)
    trs = lambda q: sorted(por9[n]['tr'] for n in du9[q])
    pasan9 = lambda q: sorted(du9[q], key=lambda n: por9[n]['tr'])
    nombres9 = lambda cam: sorted({n for q in cam for n in du9[q]}, key=lambda n: por9[n]['tr'])
    cuenta9 = lambda q: (L9 - 1 - q[1]) * L9 + (L9 - 1 - q[0])
    cam9 = lambda t: [tuple(q) for q in por9[n9[t]]['camino']]
    V9 = {x['tr']: x['valor'] for x in ns9}
    gl = lambda t: por[ntr[t]]['glosa']
    ig = lambda t: f'{i_(t)}, {gl(t)}'
    ns_ = lambda *ts: [n9[t] for t in ts]
    notas = {}

    # las esquinas y el centro (cap. 15, §§3–4): en una tablilla de lado par, el centro son cuatro casillas
    E = {k: cel9(k) for k in ('1·1', '14·1', '1·14', '14·14', '7·7', '7·8', '8·7', '8·8')}
    mq, sa, qu, ga, ma = (inf[t] for t in ('al-Muqsiṭ', 'al-Samīʿ', 'al-Quddūs', 'al-Gaffār', 'al-Malik'))
    assert L9 == 14 and trs(E['1·1']) == sorted(['al-Muqsiṭ', 'al-Muḏill', 'al-Māniʿ']) and all(cam9(t)[0] == E['1·1'] for t in trs(E['1·1']))
    assert mq['salto'] == 0 and mq['valor'] == 209 and cuenta9(E['1·1']) == mq['valor'] % L9 ** 2 == 13 and G9[0][L9 - 1] == 'م'
    assert trs(E['14·1']) == ['al-Jabīr'] and cuenta9(E['14·1']) == 0 and [co9(q) for q in cam9('al-Jabīr')] == ['14·3', '14·2', '14·1', '13·1']
    assert trs(E['1·14']) == ['al-Samīʿ'] and cuenta9(E['1·14']) == L9 ** 2 - 1 and cam9('al-Samīʿ')[-1] == E['1·14']
    assert sa['salto'] == 0 and sa['valor'] == 180 and co9(cam9('al-Samīʿ')[0]) == '2·13'
    assert trs(E['14·14']) == ['al-Quddūs'] and cam9('al-Quddūs')[-1] == E['14·14'] and qu['salto'] == 0 and qu['valor'] == 170
    assert ga['salto'] == 0 and ga['valor'] == 1281 and cuenta9(E['7·8']) == ga['valor'] % L9 ** 2 and cam9('al-Gaffār')[:2] == [E['7·8'], E['7·7']]
    assert trs(E['7·7']) == trs(E['7·8']) == ['al-Gaffār'] and ma['salto'] == 0 and cuenta9(E['8·7']) == ma['valor'] == 90
    assert [co9(q) for q in cam9('al-Malik')] == ['8·7', '9·7', '8·6'] and cam9('Mālik al-Mulk')[-1] == cel9('8·6') and G9[7][L9 - 6] == 'ك'
    fin88 = sorted(['al-Baṣīr', 'al-Muṣawwir', 'al-Šakūr', 'al-Ṣabūr'])
    assert trs(E['8·8']) == fin88 and all(cam9(t)[-1] == E['8·8'] for t in fin88) and inf['al-Ṣabūr']['tradicion'] == 99
    ESQ9 = [('1·1', 'La primera que se lee', pasan9(E['1·1']),
             f"Una م, la primera letra de tres Nombres: {ig('al-Muqsiṭ')}; {ig('al-Muḏill')}, y {ig('al-Māniʿ')}. "
             f"{i_('Al-Muqsiṭ')} vale {mq['valor']} y empieza en su sitio: dada la vuelta a las {L9 ** 2} casillas, {mq['valor']} "
             f"cae en la casilla {mq['valor'] % L9 ** 2}, que es esta. Meyer et al. ven en su raíz los platillos de la balanza, "
             "que Dios inclina y eleva: lo primero que se lee es la balanza."),
            ('14·1', 'La casilla cero', pasan9(E['14·1']),
             f"Donde empieza la cuenta de la regla 2: una ي de {ig('al-Jabīr')}, que corre por la fila de abajo y sube por la "
             "columna de la derecha. La cuenta empieza en lo más hondo."),
            ('1·14', 'La última casilla de la cuenta', pasan9(E['1·14']),
             f"La {L9 ** 2 - 1}, donde acaba {ig('al-Samīʿ')}, que vale {sa['valor']} y empieza en su casilla, la 2·13. La "
             "cuenta, que sube por las columnas, termina en el oído."),
            ('14·14', 'La última que se lee', pasan9(E['14·14']),
             f"La última letra de {ig('al-Quddūs')}, que vale {qu['valor']} y empieza en su casilla. La lectura acaba en la "
             "santidad."),
            ('7·8', 'El centro: el perdón', pasan9(E['7·8']),
             f"Las cuatro casillas del centro son la 7·7, la 7·8, la 8·7 y la 8·8. {i_('Al-Gaffār')}, {gl('al-Gaffār')}, vale "
             f"{ga['valor']}, que señala esta: escribe aquí su غ y en la 7·7 su ف, y tiene dos de las cuatro. Meyer et al. lo "
             "llaman el perdón inagotable: en el corazón de la figura está el perdón que no cesa."),
            ('8·7', 'El centro: el Rey', ns_('al-Malik', 'Mālik al-Mulk'),
             f"{i_('Al-Malik')}, {gl('al-Malik')}, vale {ma['valor']} y empieza aquí, en la casilla {ma['valor']}. Acaba en la ك "
             f"de la 8·6, la misma en que acaba {ig('Mālik al-Mulk')}: el Rey empieza en el centro y termina en la última "
             "letra del reino."),
            ('8·8', 'El centro: donde acaban cuatro', pasan9(E['8·8']),
             f"Una ر en que terminan {ig('al-Baṣīr')}; {ig('al-Muṣawwir')}; {ig('al-Šakūr')}, y {ig('al-Ṣabūr')}, el último "
             "de la lista de la tradición. El centro junta el perdón y el reino con la vista, la forma, el agradecimiento y la "
             "paciencia.")]
    for k, t, _, txt in ESQ9:
        notas[k] = f'<b>{t}.</b> {txt}'
    esquinas9 = {'titulo': 'Las esquinas y el centro', 'cap': 15,
                 'texto': 'Las cuatro esquinas y las cuatro casillas del medio: dónde empieza y acaba la lectura, y dónde la cuenta.',
                 'items': [it_libro(f'{k} · {t}', ns, txt, E[k]) for k, t, ns, txt in ESQ9]}

    # la Tabla y el Cálamo (cap. 17, §1 y §4.3): las palabras, de las tres maneras de la capa de raíces (raices_noventa.js)
    rj = open(os.path.join(AQUI, 'raices_noventa.js'), encoding='utf-8').read()
    rj = json.loads(rj[rj.index('=') + 1:rj.rindex(';')])
    assert rj['tablilla'] == G9, 'raices_noventa.js no es de esta tablilla: python3 raices.py noventa'
    RZ9, MAS9 = {x['r']: x for x in rj['raices']}, {x['r']: x for x in rj['mas']}
    lec9 = lambda r: [([divmod(i, L9) for i in l[:3]], l[3]) for l in RZ9[r]['lec']] if r in RZ9 else \
        [([divmod(i, L9) for i in l[0]], l[1]) for l in MAS9[r]['lec']]
    qlm, ilm, lwh, rqm, ktb = (lec9(r) for r in ('قلم', 'علم', 'لوح', 'رقم', 'كتب'))
    halim, alim, mqt = cam9('al-Ḥalīm'), cam9('al-ʿAlīm'), cam9('al-Muqtadir')
    assert not {'قلم', 'علم', 'لوح'} & set(RZ9) and MAS9['قلم']['m'] == MAS9['علم']['m'] == 2 and MAS9['لوح']['m'] == 1
    assert len(qlm) == 6 and all(t == 'e' for _, t in qlm) and len(ilm) == 21 and len(lwh) == 2 and RZ9['كتب']['v'] == 319
    q_h = [c for c, _ in qlm if c[-3:] == halim[1:]]       # la que acaba en las tres últimas letras de al-Ḥalīm
    fin12 = [cel9(k) for k in ('12·10', '12·11', '12·12')]   # el otro sitio en que acaban lecturas de las dos (cap. 17, §4.3)
    assert len(q_h) == 1 and sum(c[-3:] == halim[1:] for c, _ in ilm) == 2 and [c for c, t in ilm if c == alim] == [alim]
    assert sum(c[-3:] == fin12 for c, _ in qlm) == 2 and sum(c[-3:] == fin12 for c, _ in ilm) == 1
    l_h = [c for c, t in lwh if t == 'd']
    assert len(l_h) == 1 and set(l_h[0]) <= set(halim) and l_h[0][-1] == cam9('al-Fattāḥ')[-1] and inf['al-Fattāḥ']['traza'] == 1
    r_m = [c for c, _ in rqm if set(c) & set(mqt)]
    assert len(rqm) == 4 and all(t == 'e' for _, t in rqm) and len(r_m) == 3 and {c[0] for c in r_m} == {cel9('13·12')}
    assert len(ktb) == 1 and ktb[0][1] == 'd' and set(ktb[0][0]) <= set(cam9('al-Mutakabbir'))
    bm = {co9(q) for q in set(cam9('al-Baṣīr')) & set(cam9('al-Muḥṣī'))}
    assert bm == {'8·10', '9·9'} and G9[7][L9 - 10] == 'ص' and G9[8][L9 - 9] == 'ي'
    hy, c18 = inf['al-Ḥayy'], cel9('10·2')
    assert hy['valor'] == 18 and hy['salto'] == 0 and cam9('al-Ḥayy')[0] == c18 == tuple(senala_l(18, L9)) and G9[9][L9 - 2] == 'ح'
    assert trs(c18) == sorted(['al-Ḥayy', 'al-Aḥad', 'al-Wāḥid', 'al-Ḥafīẓ']) and cam9('al-Ḥafīẓ')[0] == c18
    r_mq = max(r_m, key=lambda c: len(set(c) & set(mqt)))
    raiz9 = lambda r, t: f'<p><a class="enlace" href="?t=raices99&r={r}">{t}</a>.</p>'
    notas['10·2'] = (f"<b>El Cálamo y la Tabla.</b> Aquí empieza {ig('al-Ḥayy')}, el Nombre que al-Tilimsānī da al Cálamo, en la "
                     f"casilla de su valor, 18, y también {ig('al-Ḥafīẓ')}, de la raíz de la Tabla preservada.")
    tabla9 = {'titulo': 'La Tabla y el Cálamo', 'cap': 17,
              'texto': ('La Tabla Preservada y el Cálamo, que escribe en ella lo decretado, leídos en las letras de la tablilla, de '
                        'las tres maneras de la capa de raíces: letra a letra, como se escribe y como palabra.'),
              'items': [it_libro(f"{i_('al-Baṣīr')} y {i_('al-Muḥṣī')}", ns_('al-Baṣīr', 'al-Muḥṣī'),
                                 f"los dos Nombres bajo los que se expone la cadena del Cálamo y la Tabla, {i_('al-Baṣīr')} en "
                                 f"al-Tilimsānī y {i_('al-Muḥṣī')} en Ibn ʿArabī, se cruzan: comparten la ص de la 8·10 y la ي de la 9·9"),
                        it_libro('10·2 · el Cálamo y la Tabla', pasan9(c18),
                                 f"{ig('al-Ḥayy')}, el Nombre del Cálamo, empieza en la casilla de su valor, 18: una ح que comparte "
                                 f"con {i_('al-Aḥad')}, {i_('al-Wāḥid')} y {ig('al-Ḥafīẓ')}, de la raíz de la Tabla preservada, que "
                                 "también empieza en ella", c18),
                        it_libro('<i>qalam</i>, el cálamo', nombres9(q_h[0]),
                                 'no se lee letra a letra ni como se escribe; como palabra, seis veces, todas entre Nombres. Esta '
                                 f"acaba en la ل, la ي y la م de {ig('al-Ḥalīm')}, donde acaban también dos de <i>ʿilm</i>; en la 12·10, "
                                 "la 12·11 y la 12·12 acaban otras dos de <i>qalam</i> y una de <i>ʿilm</i>",
                                 traza=q_h[0], largo=raiz9('قلم', 'La raíz q-l-m en la capa de raíces')),
                        it_libro('<i>ʿilm</i>, el saber', ns_('al-ʿAlīm'),
                                 f"no se lee letra a letra; como palabra, veintiuna veces, y una de ellas es el camino de "
                                 f"{ig('al-ʿAlīm')}, el Nombre que al-Tilimsānī da a la Tabla", traza=alim,
                                 largo=raiz9('علم', 'La raíz ʿ-l-m en la capa de raíces')),
                        it_libro('<i>lawḥ</i>, la tabla', nombres9(l_h[0]),
                                 f"no se lee letra a letra; como se escribe, ل ي ح, dos veces. Esta va dentro de {ig('al-Ḥalīm')}, y "
                                 f"acaba en la ح de la 1·4, que es también la última letra de {ig('al-Fattāḥ')}, el primer Nombre "
                                 "que se trazó", traza=l_h[0], largo=raiz9('لوح', 'La raíz l-w-ḥ en la capa de raíces')),
                        it_libro('<i>r-q-m</i>, lo escrito', nombres9(r_mq),
                                 f"de donde <i>kitābun marqūm</i>, un libro escrito (83:9): cuatro veces, todas entre Nombres; tres "
                                 f"parten de la ر de la 13·12 y pasan por casillas de {ig('al-Muqtadir')}, de la raíz de "
                                 f"{ig('al-Qādir')}", traza=r_mq, largo=raiz9('رقم', 'La raíz r-q-m en la capa de raíces')),
                        it_libro('<i>k-t-b</i>, escribir', ns_('al-Mutakabbir'),
                                 f"{RZ9['كتب']['v']} veces en el Corán, y una sola en la tablilla, dentro de {ig('al-Mutakabbir')}, "
                                 "que lleva esas tres letras en su camino", traza=ktb[0][0],
                                 largo=raiz9('كتب', 'La raíz k-t-b en la capa de raíces'))]}

    # las letras (cap. 2): los mundos y las clases, los rangos de las Futūḥāt, kun, kawn y huwa, y el Aliento
    cc9 = Counter(l for r_ in G9 for l in r_)
    mundos9 = mundos_de(G9)
    assert [len(i['celdas']) for i in mundos9['items']] == [3, 23, 102, 44, 6, 18, 124, 18, 78, 118]
    letras9 = letras_fut_de(G9, n9)
    assert [len(i['celdas']) for i in letras9['items'][:4]] == [32, 11, 21, 132]
    assert len(letras9['items'][4]['ns']) == 26 and len(letras9['items'][5]['ns']) == 4
    kun9, kawn9, huwa9 = leer_en('كن', G9), leer_en('كون', G9), leer_en('هو', G9)
    assert not kun9 and not kawn9 and len(huwa9) == 1 and [co9(q) for q in huwa9[0]] == ['8·2', '9·2']
    assert cam9('al-Wahhāb')[:2] == huwa9[0][::-1] and trs(huwa9[0][1]) == sorted(['al-Wadūd', 'al-Wahhāb', 'al-Wāḥid'])
    assert cam9('al-Hādī')[0] == huwa9[0][0] and cc9['ا'] == cc9['م'] == max(cc9.values()) == 18
    # el testigo, como scripts/verificar.py: 200 tablillas con las mismas letras barajadas (semilla 19)
    rnd, todas, k_ = random.Random(19), [l for r_ in G9 for l in r_], Counter()
    for _ in range(200):
        rnd.shuffle(todas)
        B = [todas[i * L9:(i + 1) * L9] for i in range(L9)]
        k_['sin kun'] += not leer_en('كن', B)
        k_['kawn'] += bool(leer_en('كون', B))
        k_['huwa'] += bool(leer_en('هو', B))
    assert (round(5 * k_['sin kun'] / 200), round(3 * (200 - k_['kawn']) / 200), round(5 * k_['huwa'] / 200)) == (2, 2, 4)
    notas['8·2'] = (f"<b>La ه de <i>huwa</i>.</b> Desde esta ه, la segunda letra de {ig('al-Wahhāb')}, se lee <i>huwa</i>, «Él», "
                    f"hacia la و de la 9·2, la primera: el Dador leído al revés. Aquí empieza también {ig('al-Hādī')}.")
    kun_9 = {'titulo': 'Kun, kawn y huwa', 'cap': 2,
             'texto': ('Palabras de la ciencia de las letras de Ibn ʿArabī leídas en las casillas de la tablilla: <i>kun</i>, la '
                       'orden creadora, «¡sé!»; <i>kawn</i>, el ser que resulta de ella, y <i>huwa</i>, «Él», hecho de la ه y '
                       'la و. <i>Kun</i> no se lee: ninguna ك toca una ن. <i>Kawn</i> tampoco, y <i>huwa</i> se lee una vez. En '
                       'tablillas con las mismas letras barajadas, las tres cosas son corrientes: falta <i>kun</i> en dos de cada '
                       'cinco, falta <i>kawn</i> en dos de cada tres y sale <i>huwa</i> en cuatro de cada cinco. La alif, «raíz '
                       'subsistente por sí de las letras», comparte con la mīm el primer sitio: dieciocho casillas cada una.'),
             'items': [it_libro('<i>huwa</i>', nombres9(huwa9[0]), f"{co9(huwa9[0][0])} y {co9(huwa9[0][1])}: las dos primeras "
                                f"letras de {ig('al-Wahhāb')}, leídas al revés", traza=huwa9[0]),
                       it_libro('<i>kun</i> y <i>kawn</i>', [], f"las {cc9['ك']} ك y las {cc9['ن']} ن de la tablilla: ninguna "
                                'ك toca una ن') | {'celdas': celdas_en(G9, lambda l: l in 'كن')}]}
    aliento9 = aliento_de(G9, n9, lambda t: '; no está entre los noventa y nueve' if t in ntr else '; no está en ninguna lista')
    assert len(aliento9['items']) == 28 and sum(1 for i in aliento9['items'] if i['ns']) == 22

    # las rimas del número y el 786 (cap. 11, §§3–4 y 7)
    porv9 = lambda cond: sorted((n9[t] for t, v in V9.items() if cond(v)), key=lambda n: (por9[n]['valor'], por9[n]['tr']))
    cif9 = sum(map(int, str(len(ns9))))
    m19_, pr_, cu_ = porv9(lambda v: v % 19 == 0), porv9(primo), porv9(lambda v: int(v ** .5) ** 2 == v)
    mn9, mx9 = min(V9, key=V9.get), max(V9, key=V9.get)
    assert len(ns9) not in V9.values() and [t for t, v in V9.items() if v == cif9] == ['al-Ḥayy'] and cif9 == 18
    assert [por9[n]['tr'] for n in m19_] == ['al-Wāḥid', 'al-Maŷīd', 'al-Ŷāmiʿ', 'al-Muqsiṭ', 'al-Mutaʿālī'] and V9['al-Ŷāmiʿ'] == 114
    assert len(pr_) == 10 and {'al-Aḥad', 'al-Wāḥid', 'al-Awwal'} <= {por9[n]['tr'] for n in pr_} and (V9['al-Aḥad'], V9['al-Awwal']) == (13, 37)
    assert [por9[n]['tr'] for n in cu_] == ['al-Nūr'] and V9['al-Nūr'] == 256 and primo(info['total_letras']) and info['total_letras'] == 397
    assert V9['al-Muʾmin'] == 136 == sum(range(1, 17)) and planeta[llano('al-Muʾmin')][0] == 'Júpiter'
    assert (mn9, mx9) == ('al-Aḥad', 'al-Jāfiḍ') and primo(V9[mx9])
    rimas9 = {'titulo': 'Las rimas del número', 'cap': 11,
              'texto': 'Lo que el valor abŷad de cada Nombre rima con su sentido: una segunda lengua, hecha de sumas.',
              'items': [it_libro('La lista vale <i>ḥayy</i>', ns_('al-Ḥayy'), f'la lista tiene {len(ns9)} Nombres, y ninguno vale {len(ns9)}; '
                                 f'las cifras de {len(ns9)} suman {cif9}, el valor del Viviente, el único que lo vale'),
                        it_libro('Múltiplos de diecinueve', m19_, '19 son las letras de la basmala; ' +
                                 ', '.join(str(por9[n]['valor']) for n in m19_) + f"; {i_('al-Ŷāmiʿ')}, 114, vale tantas como suras "
                                 'tiene el Corán'),
                        it_libro('Los primos', pr_, f'diez Nombres de valor indivisible, entre ellos el Único (13), el Uno (19) y el '
                                 f"Primero (37); la lista entera se escribe con {info['total_letras']} letras, y {info['total_letras']} "
                                 'también es primo'),
                        it_libro('La Luz, un cuadrado', cu_, '256 = 16 × 16: el único valor que se dibuja como una tablilla llena'),
                        it_libro('La tabla de Júpiter', ns_('al-Muʾmin'), '136, la suma del cuadrado de Júpiter (1 a 16); de Júpiter '
                                 'también en el reparto de los planetas'),
                        it_libro('Los extremos', ns_(mn9, mx9), f'el menor, {i_(mn9)}, {V9[mn9]}; el mayor, {i_(mx9)}, {V9[mx9]}, '
                                 'que también es primo')]}
    p786 = sorted((tuple(sorted((n9[a_], n9[b_]), key=lambda n: por9[n]['valor'])) for a_, b_ in itertools.combinations(V9, 2)
                   if V9[a_] + V9[b_] == VB), key=lambda q: [por9[n]['tr'] for n in q])
    c786 = tuple(senala_l(VB, L9))
    bism9 = leer_en('بسم', G9)
    assert len(p786) == 5 and VB not in V9.values() and co9(c786) == '12·1' and G9[c786[0]][c786[1]] == 'خ'
    assert trs(c786) == sorted(['al-Jāfiḍ', 'al-Ājir']) and cam9('al-Jāfiḍ')[0] == c786 and inf['al-Jāfiḍ']['salto'] > 0 and cam9('al-Ājir')[1] == c786
    assert len(bism9) == 1 and [co9(q) for q in bism9[0]] == ['1·13', '2·13', '3·14'] and cam9('al-Bāʿiṯ')[0] == bism9[0][0]
    assert (vb('الرحمن') + vb('الرحيم'), vb('بسم') + vb('الله'), vb('بسم'), len(dif)) == (618, 168, 102, 10)
    assert sum(ABJ[c] for c in dif) == sum(range(29)) == 406 and VB == 28 * 28 + 2 and len({l for lado in T['orla'] for l in lado}) == 28
    assert cam9('al-Samīʿ')[:2] == bism9[0][1:] and not leer_en('الله', G9) and 'Allāh' not in n9 and 6 * V9['al-Salām'] == VB
    P786 = [('al-Bāriʾ', 'al-Bāʿiṯ'), ('al-Mutakabbir', 'al-Muʿīd'), ('al-Jāliq', 'al-Muŷīb'), ('al-Muntaqim', 'al-ʿAfuww'),
            ('al-Muntaqim', 'al-Qayyūm')]                 # libro, cap. 11, §7.4, en su orden
    assert {frozenset((por9[a_]['tr'], por9[b_]['tr'])) for a_, b_ in p786} == {frozenset(q) for q in P786}
    assert V9['al-ʿAfuww'] == V9['al-Qayyūm'] == VB - V9['al-Muntaqim'] == 156
    notas[co9(c786)] = (f"<b>La casilla del 786.</b> La basmala vale 786; en esta tablilla, de {L9} de lado, señala esta casilla. Aquí "
                        f"empieza {i_('al-Jāfiḍ')}, el que Rebaja, y pasa {i_('al-Ājir')}, el Último: la fórmula con que se empieza cae en el "
                        "Nombre del final.")
    notas['1·13'] = (f"<b>La ب de <i>bism</i>.</b> Aquí empieza {ig('al-Bāʿiṯ')}, y aquí empieza la única lectura de «en el nombre»: "
                     f"1·13, 2·13, 3·14, con la س y la م de {ig('al-Samīʿ')}.")
    basmala9 = {'titulo': 'La basmala, 786', 'cap': 11,
                'texto': (f'La basmala vale {VB}: <i>bism</i> {vb("بسم")}, <i>Allāh</i> {vb("الله")}, <i>al-raḥmān</i> '
                          f'{vb("الرحمن")}, <i>al-raḥīm</i> {vb("الرحيم")}. Esta tablilla no la lleva alrededor: su orla es el '
                          'alfabeto, y el número cae en ella como cualquier otro. Lo que da en la lista y en la tablilla.'),
                'items': [it_libro('Los dos Nombres de la misericordia', ns_('al-Raḥmān', 'al-Raḥīm'),
                                   'las dos palabras de la misericordia suman 618, las cifras de la proporción áurea; las dos '
                                   'primeras, 168, las horas de una semana. <i>Allāh</i> no está entre los noventa y nueve',
                                   largo=f'<p>La basmala escribe diecinueve letras, pero solo diez distintas: '
                                         f'<span lang="ar">{" ".join(dif)}</span>. Suman 406, la suma de los números del 1 al 28: '
                                         f'el triángulo del alfabeto. La orla de esta tablilla escribe esas veintiocho letras una a '
                                         f'una. Y 786 es 28 × 28 + 2, el cuadrado del alfabeto y una <i>bāʾ</i>; escrito en base 28, '
                                         f'1·0·2, que es el valor de <i>bism</i>.</p>'),
                          it_libro(f'{co9(c786)} · donde cae el 786', pasan9(c786),
                                   f"una خ: aquí empieza {ig('al-Jāfiḍ')}, el de mayor valor de la lista, que llega saltando, y pasa "
                                   f"{ig('al-Ājir')}, con su segunda letra", c786),
                          it_libro('<i>bism</i>, una vez', ns_('al-Bāʿiṯ', 'al-Samīʿ'),
                                   f"en la 1·13, la 2·13 y la 3·14: la ب de {ig('al-Bāʿiṯ')}, y la س y la م de {ig('al-Samīʿ')}. "
                                   "<i>Allāh</i> no se lee", traza=bism9[0]),
                          it_libro('Seis veces la Paz', ns_('al-Salām'), f'786 = 6 × {V9["al-Salām"]}: la fórmula del comienzo vale '
                                   'seis veces la Paz, como los seis días de la obra')] +
                         [it_libro(f'{VB} = {V9[a_]} + {V9[b_]}', ns_(a_, b_), f'{ig(a_)}, y {ig(b_)}') for a_, b_ in P786[:3]] +
                         [it_libro(f"{VB} = {V9['al-Muntaqim']} + {V9['al-Qayyūm']}", ns_('al-Muntaqim', 'al-ʿAfuww', 'al-Qayyūm'),
                                   f"{ig('al-Muntaqim')}, con {ig('al-ʿAfuww')}, o con {ig('al-Qayyūm')}, que valen lo mismo")]}

    # figuras de los sellos (cap. 7)
    A9 = analizar(info['nombres'])
    fl9 = {x['tr']: pasos(x) for x in info['nombres']}
    col9 = lambda t: {L9 - q[1] for q in cam9(t)}
    fila9 = lambda t: {q[0] + 1 for q in cam9(t)}
    grupo9 = lambda t: sorted(por9[n]['tr'] for g in A9['grupos'] if n9[t] in g['nombres'] for n in g['nombres'])
    rect = sorted(por9[n]['tr'] for n in A9['familias']['rectas'])
    vert, hor = sorted(t for t in rect if fl9[t][0][1] == 0), sorted(t for t in rect if fl9[t][0][0] == 0)
    diag = sorted(set(rect) - set(vert) - set(hor))
    assert vert == ['al-Barr', 'al-Ŷabbār'] and hor == sorted(['al-Fattāḥ', 'al-Muŷīb', 'al-Muḏill']) and diag == ['al-Ḥaqq', 'al-Ḥayy']
    assert col9('al-Barr') == col9('al-Ŷabbār') == {1} and flechas(fl9['al-Barr']) == '↑' and flechas(fl9['al-Ŷabbār']) == '↓↓↓'
    assert cam9('al-Barr')[-1] == cam9('al-Ŷabbār')[-1] == cel9('7·1') and 'al-Ḍārr' in trs(cel9('7·1'))
    assert fila9('al-Fattāḥ') == fila9('al-Muḏill') == {1} and fila9('al-Muŷīb') == {L9} and len(fl9['al-Fattāḥ']) == len(fl9['al-Muŷīb']) == 3
    assert flechas(fl9['al-Fattāḥ']) == '→→→' and flechas(fl9['al-Muŷīb']) == '←←←' and len(fl9['al-Muḏill']) == 2 and cam9('al-Muḏill')[0] == E['1·1'] and canon(fl9['al-Ḥaqq']) == canon(fl9['al-Ḥayy'])
    assert sorted(t for t in fl9 if len(fl9[t]) == 1) == ['al-Barr', 'al-Ḥaqq', 'al-Ḥayy']
    adl = grupo9('al-ʿAdl')
    assert flechas(fl9['al-ʿAdl']) == '↙↑' and len(adl) == 7 == max(len(g['nombres']) for g in A9['grupos'])
    assert sum(len(g['nombres']) == 7 for g in A9['grupos']) == 1
    assert flechas(fl9['al-Bāṭin']) == '↗↗↖' and cam9('al-Bāṭin')[-1] == cam9('al-Nūr')[0] == cel9('10·5')
    assert grupo9('al-Raḥīm') == sorted(['al-Raḥīm', 'al-Ḥalīm', 'al-Šahīd']) and flechas(fl9['al-Raḥīm']) == '↓↘↑'
    N3 = ['al-Wahhāb', 'al-Nāfiʿ', 'al-Bāriʾ']
    assert len({canon(fl9[t]) for t in N3}) == 1 and all(len(fila9(t)) == len(col9(t)) == 2 for t in N3)
    assert flechas(fl9['al-Muhaymin']) == '↓←↑↙' and familia(fl9['al-Muhaymin']) == 'compuestas'
    tw, mt, mq_, dj = (cam9(t) for t in ('al-Tawwāb', 'al-Muntaqim', 'al-Muqtadir', 'Ḏū l-Ŷalāl wa-l-Ikrām'))
    assert tw[0][0] == tw[-1][0] == 12 and {q[0] for q in tw} == {11, 12} and flechas(fl9['al-Wadūd']) == '↗→↘'
    assert max(abs(mt[0][0] - mt[-1][0]), abs(mt[0][1] - mt[-1][1])) == 1 and familia(fl9['al-Muntaqim']) == 'compuestas'
    assert flechas(fl9['al-Muqtadir']) == '←↑←↑' and L9 in col9('al-Muqtadir') and co9(mq_[-1]) == '10·14' and L9 in col9('Ḏū l-Ŷalāl wa-l-Ikrām')
    assert max(len(cam9(t)) for t in n9) == len(dj) and [len(cam9(t)) for t in n9].count(len(dj)) == 1
    assert 1 in col9('Mālik al-Mulk') and len(inf['Mālik al-Mulk']['toca']) == 14 and sum(len(x['toca']) >= 14 for x in ns9) == 1
    X9 = sorted(x['tr'] for x in info['nombres'] if se_cruza(x))
    assert fila9('al-Gafūr') == {1, 2} and fila9('al-Qahhār') == {L9 - 1, L9} and len(fl9['al-Wadūd']) == 3 and cam9('al-Wadūd')[2] == huwa9[0][1]
    assert X9 == ['al-Gafūr', 'al-Qahhār'] and [(-a_, -b_) for a_, b_ in fl9['al-Gafūr']] == list(fl9['al-Qahhār'])
    gem9 = [[por9[n]['tr'] for n in v] for v in A9['gemelos']]
    uni9 = sorted(por9[n]['tr'] for n in A9['unicos'])
    assert len(gem9) == 6 and len(uni9) == 13 and {'Mālik al-Mulk', 'Ḏū l-Ŷalāl wa-l-Ikrām', 'al-Ṣamad'} <= set(uni9)
    sellos9 = {'titulo': 'Figuras de los sellos', 'cap': 7,
               'texto': 'El sello es el camino visto solo: el lugar del Nombre, hecho figura. Algunos dibujan figuras, y algunos se repiten.',
               'items': [it_libro('Las verticales', ns_('al-Barr', 'al-Ŷabbār', 'al-Ḍārr'),
                                  f"en la primera columna, junto al borde derecho: {ig('al-Barr')}, sube un paso; {ig('al-Ŷabbār')}, "
                                  f"baja tres. Los dos acaban en la ر de la 7·1, por la que pasa también {ig('al-Ḍārr')}", cel9('7·1')),
                         it_libro('Las horizontales', ns_('al-Fattāḥ', 'al-Muŷīb', 'al-Muḏill'),
                                  f"en el borde: {ig('al-Fattāḥ')}, el primero que se traza, va tres pasos por la fila de arriba; "
                                  f"{ig('al-Muŷīb')}, otros tres por la de abajo, en sentido contrario, y {ig('al-Muḏill')}, dos por "
                                  "la de arriba desde la 1·1"),
                         it_libro('Las diagonales', ns_('al-Ḥaqq', 'al-Ḥayy'),
                                  f"{ig('al-Ḥaqq')}, y {ig('al-Ḥayy')}: un solo paso cada uno, y semejantes. Con {i_('al-Barr')}, "
                                  "son los tres Nombres de dos letras"),
                         it_libro('La inclinación', ns_(*adl), f"el sello de {ig('al-ʿAdl')}: un paso en diagonal y otro recto. Es "
                                  "la figura más común de la tablilla: la tienen, en una u otra posición, siete Nombres"),
                         it_libro('Lo oculto sube a la luz', ns_('al-Bāṭin', 'al-Nūr'),
                                  f"{ig('al-Bāṭin')}, sube desde abajo en tres pasos y acaba en la ن de la 10·5, donde empieza "
                                  f"{ig('al-Nūr')}", cel9('10·5')),
                         it_libro('La copa', ns_('al-Raḥīm', 'al-Ḥalīm', 'al-Šahīd'),
                                  f"{ig('al-Raḥīm')}: baja, cruza el fondo en diagonal y sube. Tienen su figura, en otra posición, "
                                  f"{ig('al-Ḥalīm')}, y {ig('al-Šahīd')}"),
                         it_libro('La N', ns_(*N3), f"{ig('al-Wahhāb')}; {ig('al-Nāfiʿ')}, y {ig('al-Bāriʾ')}: la misma N, que "
                                  'llena un cuadrado de dos por dos'),
                         it_libro('El que vuelve', ns_('al-Tawwāb'), f"{ig('al-Tawwāb')}: sube una fila y vuelve a la suya; empieza "
                                  'y acaba en la fila 13'),
                         it_libro('El arco', ns_('al-Wadūd'), f"{ig('al-Wadūd')}: sube, se tiende y baja"),
                         it_libro('La custodia', ns_('al-Muhaymin'), f"{ig('al-Muhaymin')}: rodea por tres de sus lados un "
                                  'cuadrado de cuatro casillas y sale en diagonal'),
                         it_libro('La vuelta', ns_('al-Muntaqim'), f"{ig('al-Muntaqim')}: da una vuelta y acaba a un paso de donde "
                                  'empezó'),
                         it_libro('La escalera', ns_('al-Muqtadir'), f"{ig('al-Muqtadir')}: sube en escalera, dos peldaños, hasta "
                                  'el borde izquierdo'),
                         it_libro('El reino', ns_('Mālik al-Mulk'), f"{ig('Mālik al-Mulk')}: baja en zigzag desde el borde derecho "
                                  'hacia el centro y toca a catorce Nombres, más que ningún otro'),
                         it_libro('El tallo y su zarcillo', ns_('Ḏū l-Ŷalāl wa-l-Ikrām'), f"{ig('Ḏū l-Ŷalāl wa-l-Ikrām')}: llega al "
                                  'borde izquierdo, sube junto a él en zigzag y arriba se enrosca antes de acabar; es el más largo'),
                         it_libro('Los que se cruzan a sí mismos', ns_(*X9), f"{ig('al-Gafūr')}, y {ig('al-Qahhār')}: dos pasos de "
                                  'cada uno son las dos diagonales de un mismo cuadrado, y el trazo forma una X. Es la misma figura, '
                                  'girada media vuelta'),
                         it_libro('Los gemelos', [n9[t] for p_ in gem9 for t in p_], 'seis parejas con el mismo sello: ' +
                                  '; '.join(f'{i_(a_)} y {i_(b_)}' for a_, b_ in gem9)),
                         it_libro('Los únicos', ns_(*uni9), 'trece sellos que no se parecen a ningún otro, entre ellos los de los '
                                  f"dos compuestos y el de {ig('al-Ṣamad')}")]}

    # la semana de los Awrād (cap. 8, §5), con los Nombres de cada oración que están entre los 99
    let9 = {x['tr']: set(x['letras']) for x in info['nombres']}
    nsv = {d: [t for t in SEM.nombres('vispera', d) if t in let9] for d in SEM.DIAS}
    v9 = SEM._contra_permutaciones(lambda rep: sum(1 for d, par in rep.items() for t in nsv[d] if let9[t] & set(par)),
                                   [SEM.LETRAS[d] for d in SEM.DIAS])
    nsd = {d: {t for t in set(SEM.nombres('vispera', d)) | set(SEM.nombres('manana', d)) if t in let9} for d in SEM.DIAS}
    pl9 = SEM._contra_permutaciones(lambda rep: sum(1 for d, pl in rep.items() for t in nsd[d] if SEM.DE_PLANETA.get(t) == pl),
                                    [SEM.PLANETA[d] for d in SEM.DIAS])
    en_aw = {t for o in SEM.AW['oraciones'] for t in o['nombres']} & set(n9)
    tot_v = sum(map(len, nsv.values()))
    assert (len(en_aw), v9[0], tot_v, coma1(v9[1]), pl9[0], coma1(pl9[1])) == (48, 17, 39, '8,4', 6, '7,3')
    de_su9 = {d: [t for t in v if t in n9] for d, v in pl_[4].items()}
    semana9 = {'titulo': 'La semana', 'cap': 8,
               'texto': (f'Las oraciones de Ibn ʿArabī para las noches y los días de la semana, los <i>Awrād</i>: una para la '
                         f'víspera y otra para la mañana de cada día, y una de apertura. Invocan {len(en_aw)} de los noventa y '
                         f'nueve. Cada víspera llama con dos letras del abŷad, las de la columna de su día, y {v9[0]} de sus '
                         f'{tot_v} Nombres llevan una de ellas; con las letras repartidas al azar entre las noches, {coma1(v9[1])} '
                         f'de media. Los días son de los profetas, y sus Nombres no siguen al planeta que les da el reparto de '
                         f'base (el del capítulo 5, §1, sin la ampliación): {pl9[0]}, frente a {coma1(pl9[1])} al azar.'),
               'items': [it_oracion(SEM.ORACION[k], n9, let9, de_su9)
                         for k in ['apertura'] + [f'{m}-{d}' for d in SEM.DIAS for m in ('vispera', 'manana')]]}
    assert all(i['ns'] for i in semana9['items'])

    # los elementos en las Futūḥāt (cap. 9, §5): la qāf, de agua y de fuego a partes iguales, aparte, como en el libro; los
    # Nombres, por el escalón 1 del libro (elementos.predomina, que cuenta los dos de la qāf)
    assert FU['ق']['elementos'] == ['agua', 'fuego'] and FU['ق'].get('iguales') and DE['ق'] == 'agua'
    it_el = []
    for e in FILAS:
        ls = [l for l in ORD_AB + 'ء' if mayor_fu(l) == e and l != 'ق']
        cs = celdas_en(G9, lambda l: l in ls)
        it_el.append(it_libro(f"{'La' if e == 'tierra' else 'El'} {e}", [], f'{ar_(ls)}: {len(cs)} casillas; con al-Būnī, '
                              f'{sum(DE[l] == e for r_ in G9 for l in r_)}') | {'celdas': cs})
    assert [len(i['celdas']) for i in it_el] == [67, 34, 24, 46] and list(FILAS) == ['fuego', 'aire', 'agua', 'tierra']
    sin9, coin9 = celdas_en(G9, lambda l: mayor_fu(l) is None), celdas_en(G9, lambda l: mayor_fu(l) == DE[l])
    ambos = [x for x in info['nombres'] if pred_(x['letras'], DE.get) and predomina(x)]
    cons9 = sorted((n9[x['tr']] for x in ambos if pred_(x['letras'], DE.get) == predomina(x)), key=lambda n: por9[n]['tr'])
    assert (cc9['ق'], len(sin9), len(coin9), len(ambos), len(cons9)) == (7, 18, 35, 48, 11)
    elem9 = {'titulo': 'Los elementos en las Futūḥāt', 'cap': 9,
             'texto': ('El reparto de las letras entre los elementos que da Ibn ʿArabī en el capítulo 2 de las <i>Futūḥāt</i>, '
                       'por el elemento mayor de cada letra, sobre las casillas de esta tablilla; la qāf, que tiene dos a partes '
                       'iguales, va aparte. Ibn ʿArabī no cuenta el abŷad de cuatro en cuatro, como al-Būnī, cuyo reparto el libro '
                       'usa solo para desempatar: los dos coinciden en cinco letras de veintisiete, <bdi lang="ar">ق د ص ظ و</bdi>. '
                       'La alif no es de ningún elemento: «es el punto central del círculo y su circunferencia» (<i>Fut.</i> I 65).'),
             'items': it_el + [
                 it_libro('La qāf, de agua y de fuego', [], f"{cc9['ق']} casillas; con al-Būnī, de agua") |
                 {'celdas': celdas_en(G9, lambda l: l == 'ق')},
                 it_libro('La alif, sin elemento', [], f'{len(sin9)} casillas') | {'celdas': sin9},
                 it_libro('Donde coinciden', [], f'{len(coin9)} casillas tienen el mismo elemento en los dos repartos') | {'celdas': coin9},
                 it_libro('Los Nombres en que coinciden', cons9, f'de los {len(ambos)} Nombres en que un elemento predomina con '
                          f'los dos repartos, {len(cons9)} conservan el mismo')]}

    # el Ŷawšan al-kabīr (cap. 3, §4): las secciones de los Nombres con los de los 99 que invocan
    comp9 = {t: ss for t, ss in JW_COMP.items() if t in n9}
    fuera9 = [t for t in n9 if t not in JW_SOLO and t not in JW_COMP]
    solo9 = [t for t in JW_SOLO if t in n9]
    csolo9 = set(comp9) - set(solo9)                       # Mālik al-Mulk, tal cual en la sección 34, y los de un compuesto
    assert (len(set(solo9) | set(comp9)), len(solo9), len(csolo9), len(fuera9)) == (84, 75, 9, 15)
    assert 'Mālik al-Mulk' in csolo9 and comp9['Mālik al-Mulk'] == [34]
    jawshan9 = {'titulo': 'El Ŷawšan al-kabīr', 'cap': 3,
                'texto': (f'La súplica de la Gran Cota de Malla, en el texto de al-Kafʿamī: cien secciones y '
                          f'{len(JW["items"])} invocaciones. Las de una palabra están en las {len(JW["asaluka"])} secciones '
                          f'que piden a Dios por Su Nombre, y ahí se invocan {len(solo9)} de los noventa y nueve; <i>Mālik '
                          f'al-Mulk</i> está tal cual en la sección 34; otros {len(csolo9) - 1} solo salen al frente de un '
                          f'compuesto, y {len(fuera9)} no se invocan. Cada sección, '
                          f'con sus diez invocaciones: las que no están entre los noventa y nueve, con su glosa (apéndice F).'),
                'items': [it_seccion(s_, n9, 'de los noventa y nueve', umbral=False) for s_ in JW['asaluka']] +
                         [it_libro('Al frente de un compuesto', ns_(*comp9),
                                   '; '.join(f'{i_(t)} (secc. {secs_(ss)})' for t, ss in sorted(comp9.items())))
                          | {'clave': 'jawshan-compuestos'},
                          it_libro('Los que no invoca', ns_(*fuera9),
                                   f'{len(fuera9)} de los noventa y nueve: ni solos ni al frente de un compuesto')]}
    # las coordenadas de la orla (cap. 6, §4; 2026-12-22): cada casilla entre la solar de su columna y la lunar de su fila
    # (la orla lleva abajo y a la derecha las mismas letras); las que dan una raíz del Corán, leídas columna-casilla-fila o al revés
    sol9 = lambda q: info['orla'][0][L9 - 1 - q[1]]
    lun9 = lambda q: info['orla'][1][q[0]]
    RCL = {r['letras']: r for r in json.load(open(os.path.join(AQUI, '..', 'datos', 'raices_coranicas.json'), encoding='utf-8'))['raices']}
    def raiz9(q):
        a_, b2 = sol9(q) + G9[q[0]][q[1]] + lun9(q), lun9(q) + G9[q[0]][q[1]] + sol9(q)
        return a_ if a_ in RCL else b2 if b2 in RCL else None
    todas = [(f, c) for f in range(L9) for c in range(L9)]
    con_raiz = sorted((q for q in todas if raiz9(q)), key=lambda q: (q[0], L9 - q[1]))
    art = cel9('1·13')
    assert len(con_raiz) == 37 and (lun9(art), sol9(art), G9[art[0]][art[1]]) == ('ا', 'ل', 'ب') and trs(art) == ['al-Bāʿiṯ']
    assert raiz9(cel9('4·5')) == 'روح' and raiz9(cel9('6·7')) == 'سبع' and cam9('al-Wakīl')[0] == cel9('4·5')
    SOL_, LUN_ = set(info['orla'][0]), set(info['orla'][1])
    coord9 = {'titulo': 'Las coordenadas de la orla', 'cap': 6,
              'texto': ('Cada columna lleva arriba y abajo la misma letra solar, y cada fila la misma lunar a los dos lados: cada '
                        'casilla queda entre una solar y una lunar. Al-Būnī une las dos clases a las mansiones de la Luna: '
                        'catorce sobre la tierra y catorce debajo. Con la letra de la casilla son tres letras, y en treinta y '
                        'siete casillas hacen una raíz del Corán; el azar daría treinta y ocho.'),
              'items': [item('Las solares', [], 'Las catorce que se asimilan a la <i>l</i> del artículo, arriba y abajo de la '
                             'orla; al-Būnī las cuenta con las catorce mansiones que aparecen sobre la tierra.')
                        | {'celdas': [list(q) for q in todas if G9[q[0]][q[1]] in SOL_]},
                        item('Las lunares', [], 'Las catorce con que la <i>l</i> se oye, a los lados de la orla.')
                        | {'celdas': [list(q) for q in todas if G9[q[0]][q[1]] in LUN_]},
                        item('1·13 · La casilla del artículo', ns_('al-Bāʿiṯ'),
                             f"La fila de la ا y la columna de la ل: las letras del artículo, el que la tablilla no escribe. "
                             f"Aquí está la ب de <i>bism</i> y aquí empieza {ig('al-Bāʿiṯ')}, el Nombre que en el Aliento "
                             "del Misericordioso produce la Tabla Preservada.") | {'celdas': [list(art)]}]
                       + [item(f'<bdi lang="ar">{raiz9(q)}</bdi> · {co9(q)}', pasan9(q),
                               f"Columna <bdi lang=\"ar\">{sol9(q)}</bdi>, casilla <bdi lang=\"ar\">{G9[q[0]][q[1]]}</bdi>, "
                               f"fila <bdi lang=\"ar\">{lun9(q)}</bdi>: {RCL[raiz9(q)]['sentido']}.") | {'celdas': [list(q)]}
                          for q in con_raiz]}
    assert '4·5' not in notas and '6·7' not in notas
    notas['1·13'] += (" Es también la coordenada del artículo: la fila de la ا y la columna de la ل.")
    notas['4·5'] = f"<b>Rūḥ.</b> Entre la ر de su columna y la ح de su fila, una و: <i>rūḥ</i>, el espíritu. Aquí empieza {ig('al-Wakīl')}."
    notas['6·7'] = (f"<b>Sabʿ.</b> Entre la س de su columna y la ع de su fila, una ب: <i>sabʿ</i>, siete. Pasan {ig('al-Qābiḍ')}, "
                    f"y {ig('al-Mutakabbir')}.")
    mans9 = mansiones_de(n9)
    return [esquinas9, tabla9, mundos9, letras9, kun_9, aliento9, rimas9, basmala9, sellos9, semana9, elem9, jawshan9,
            coord9, mans9], notas


# la de los 99: las siete lecturas de lecturas_de (sus índices ?l=0.j a ?l=6.j no cambian) y, al final, las del libro
TABLILLAS['noventa']['lecturas'] = lecturas_de(TABLILLAS['noventa'], NOV)
for s in TABLILLAS['noventa']['lecturas']:
    s['cap'] = {**CAPS, 'El alfabeto': 2}[s['titulo']]
_nuevas, TABLILLAS['noventa']['notas'] = lecturas_libro99(TABLILLAS['noventa'], NOV)
TABLILLAS['noventa']['lecturas'] += _nuevas
# cada categoría de los 99, completa con los 265 (2026-12-22, a petición del usuario: «para que todas las categorias esten
# completas, aunque sus nombres no se vean en esta tablilla»): los 166 que no están en ella (de la lista, del Ŷawšan y los
# cuatro que el Corán dice de Dios tal cual, datos/coranicos.json, todos por igual) van en la lista «Fuera de esta tablilla» de
# cada entrada (`fuera`: índices de TABLILLAS['noventa']['fuera'], que abren su ficha). Las agrupaciones de la lista los
# toman de lista.js en tabla.js. Los parientes nuevos van sin texto propio en lecturas.md (SIN_TEXTO): su nota los nombra.
COR = json.load(open(os.path.join(AQUI, '..', 'datos', 'coranicos.json'), encoding='utf-8'))['nombres']
assert len(COR) == 4


def completar99(T):
    en99 = {x['tr'] for x in T['nombres']}
    # todos fuera, sin repartirlos por su fuente (el usuario, 2026-12-22: «simplemente todos estan fuera y ya»)
    F = [{'tr': x['tr'], 'ar': x['ar'], 'glosa': x['glosa'], 'valor': x['valor'], 'n': x['n'], 'senala': None, 'rc': None,
          'seccion': 'fuera', 'nota': '', 'porque': ''}
         for x in sorted(nom, key=lambda x: x['n']) if x['tr'] not in en99]
    F += [f | {'senala': None, 'rc': None, 'seccion': 'fuera', 'nota': '', 'porque': ''} for f in datos['fuera']]
    for c in COR:
        x = {'tr': c['tr'], 'ar': c['ar']}
        F.append(x | {'glosa': c['glosa'], 'valor': sum(ABJ[l] for l in letras(c['ar'])), 'elemento': elemento_y_escalon(x)[0],
                      'cartas': [], 'senala': None, 'rc': None, 'seccion': 'fuera', 'nota': '',
                      'porque': f"El Corán lo dice de Dios tal cual: {', '.join(c['aleyas'])}."})
    assert len(F) == 166 and len(F) + len(en99) == 265 and not en99 & {x['tr'] for x in F}
    NUM = {x['tr']: x['num'] for x in json.load(open(os.path.join(BUILD, 'lista.json'), encoding='utf-8'))['nombres']}
    for x in F:   # el usuario, 2026-12-22: «simplemente se comenta que son extensiones aunque no estén en la tabla»
        x['num'] = NUM[x['tr']]
        x['porque'] = (f"Es de la extensión de la lista (n.º {x['num']} de {len(NUM)}): no está en la tablilla. " + x['porque']).strip()
    assert next(x['valor'] for x in F if x['tr'] == 'al-Akram') == 261
    T['fuera'] = F
    T['secciones'] = {'fuera': {'titulo': 'Fuera de esta tablilla'}}
    FI = {x['tr']: i for i, x in enumerate(F)}
    lec = {s['titulo']: s for s in T['lecturas']}
    cuenta = lambda it: f"{len(it['ns'])} en esta tablilla; {len(it.get('fuera', []))} fuera"

    def poner(it, trs, papel=None):
        idx = list(dict.fromkeys(FI[t] for t in trs))
        if idx:
            it['fuera'], it['fuera_t'] = idx, 'Fuera de esta tablilla:'
            it.setdefault('papel', {}).update({f'f{FI[t]}': r for t, r in (papel or {}).items()})
        return it

    prop = lambda t, conplaneta: [k for k, sim, _ in TEXTOS.get(t, {}).get('cielo_prop') or [] if bool(sim) == conplaneta]
    pl_de = lambda t: (planeta.get(llano(t)) or prop(t, True) or [None])[0]
    papel_prop = lambda ts: {t: 'propuesta de este libro' for t in ts if prop(t, True) or prop(t, False)}
    # el cielo: cada planeta con los suyos de fuera (del umbral, los que propone este libro), y los que no tienen ninguno
    for it in lec['El cielo']['items']:
        p_ = it.get('clave')
        ts = [x['tr'] for x in F if pl_de(x['tr']) == p_]
        poner(it, ts, papel_prop(ts))
        it['nota'] = cuenta(it)
    assert {it.get('clave') for it in lec['El cielo']['items']} == {p for p, _, _ in PLANETAS} | {None}
    # los arcanos: los de su papel en la carta y los que propone este libro para el umbral; «no están en la lista», los demás
    trs_ll = {llano(x['tr']) for x in F} | {llano(t) for t in en99}
    for (num, carta, papel), it in zip(arcanos, lec['Los arcanos']['items']):
        assert it['clave'] == num
        ts = [x['tr'] for x in F if llano(x['tr']) in papel]
        pr = [x['tr'] for x in F if f'{num} · {carta}' in prop(x['tr'], False)]
        poner(it, ts + pr, {t: papel[llano(t)][1] for t in ts} | {t: 'propuesta de este libro' for t in pr})
        it['otros'] = [list(v) for k, v in papel.items() if k not in trs_ll]
        it['nota'] = cuenta(it)
    assert len(lec['Los arcanos']['items']) == len(arcanos)
    # los parientes por el número: todos los valores que comparten dos o más de los 265
    viejos = {it['titulo']: it for it in lec['Los parientes por el número']['items']}
    val = defaultdict(lambda: ([], []))
    for x in T['nombres']:
        val[x['valor']][0].append(x)
    for x in F:
        val[x['valor']][1].append(x['tr'])
    items = []
    for v, (dentro, fuera_) in sorted(val.items()):
        if len(dentro) + len(fuera_) < 2:
            continue
        it = viejos.pop(str(v), None)
        if not it:
            it = item(str(v), [x['n'] for x in dentro], ' · '.join(i_(t) for t in [x['tr'] for x in dentro] + fuera_))
            SIN_TEXTO.add(('Los parientes por el número', str(v)))
        items.append(poner(it, fuera_))
    assert not viejos and len(items) == 44
    lec['Los parientes por el número']['items'] = items
    # la semana: los Nombres de la lista que invoca cada oración
    for it in lec['La semana']['items']:
        poner(it, [t for t in SEM.ORACION[it['clave']]['nombres'] if t not in en99 and t in FI])
    # el Aliento: el Nombre de cada letra, si está fuera
    for x, it in zip(ALF.ALIENTO.values(), lec['El Aliento del Misericordioso']['items']):
        assert i_(x['tr']) in it['titulo']
        if x['tr'] not in en99 and x['tr'] in FI:
            poner(it, [x['tr']])
            it['nota'] = x['grado'] + '; fuera de esta tablilla'
    # las rimas: los múltiplos de diecinueve y los primos de fuera
    for it in lec['Las rimas del número']['items']:
        f_ = {'Múltiplos de diecinueve': lambda v: v % 19 == 0, 'Los primos': primo}.get(it['titulo'])
        if f_:
            poner(it, [x['tr'] for x in F if f_(x['valor'])])
    for t in ('El cielo', 'Los arcanos', 'Los parientes por el número', 'La semana', 'El Aliento del Misericordioso',
              'Las rimas del número'):
        lec[t]['texto'] += ' Con cada entrada van aparte los Nombres que no están en esta tablilla.'


completar99(TABLILLAS['noventa'])
# los apartados de la de los 99 (2026-12-22, a petición del usuario): lo que el lector busca, y en cada uno el orden del
# libro, por capítulo y sección (sec); el alfabeto abre las letras. tabla.js los pinta (APARTADOS) en este orden
GRUPO99 = {'El alfabeto': ('letras', 0), 'Los mundos y las clases': ('letras', 2), 'Las letras en las Futūḥāt': ('letras', 4),
           'Kun, kawn y huwa': ('letras', 6), 'El Aliento del Misericordioso': ('letras', 7),
           'Las coordenadas de la orla': ('letras', 4), 'Los elementos en las Futūḥāt': ('letras', 5),
           'La Tabla y el Cálamo': ('letras', 1),
           'Figuras de los sellos': ('lugares', 3), 'Los ecos': ('lugares', 6), 'Los encuentros': ('lugares', 2),
           'Las esquinas y el centro': ('lugares', 3), 'Las parejas': ('lugares', 3),
           'Los parientes por el número': ('numero', 2), 'Las rimas del número': ('numero', 3), 'La basmala, 786': ('numero', 7),
           'El cielo': ('cielo', 4), 'La semana': ('cielo', 5), 'Los arcanos': ('cielo', 6), 'Las mansiones de la Luna': ('cielo', 8),
           'El Ŷawšan al-kabīr': ('lista', 4)}
assert set(GRUPO99) == {s['titulo'] for s in TABLILLAS['noventa']['lecturas']}, 'GRUPO99 no cubre las lecturas de los 99'
for s in TABLILLAS['noventa']['lecturas']:
    s['grupo'], s['sec'] = GRUPO99[s['titulo']]
explicar(TABLILLAS['noventa']['lecturas'], 'Los 99 · ')
_sobran = {k for k in EXPL if not k.startswith('Por ')} - USADAS
assert not _sobran, f'lecturas.md: apartados sin entrada: {sorted(_sobran)[:5]}'
# las tablillas de los planetas, de los elementos y la elemental se archivaron el 2026-12-13 (decisión del usuario:
# la web se basta con la principal y la de los 99; ../investigacion/tablillas_archivadas/); sus repartos siguen en las
# lecturas («El cielo», «Por el elemento»)
for ident, T in TABLILLAS.items():
    for x in T['nombres']:
        TEXTOS[x['tr']].setdefault('en', []).append([ident, 'n', x['n'], x['num']])
assert sum(1 for v in TEXTOS.values() if v.get('en')) == 99 and all(len(v.get('en', [])) <= 1 for v in TEXTOS.values())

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
    f.write('// Generado por generar.py a partir de ../build/tabula.json y noventa.json: '
            'no se edita a mano.\n')
    f.write('const TABLILLAS = ' + json.dumps(TABLILLAS, ensure_ascii=False) + ';\n')
    f.write('const TEXTOS = ' + json.dumps(TEXTOS, ensure_ascii=False) + ';\n')
    f.write('const LETRAS = ' + json.dumps(LETRAS, ensure_ascii=False) + ';\n')
    f.write('const CORAN = ' + json.dumps(CORAN, ensure_ascii=False) + ';\n')
print(f'{len(nom)} Nombres en la principal, en {ncolores(nom)} colores; contactos de vecindad del mismo color: {choques} de '
      f'{sum(w for w in peso.values() if w < 1000)}; {sum(len(s["items"]) for s in datos["lecturas"])} lecturas; '
      f'{len(TABLILLAS)} tablillas')
