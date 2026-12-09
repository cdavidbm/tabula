# Datos de la visualización (index.html): lee ../build/tabula.json, da a cada Nombre uno de COLORES colores de modo que dos
# Nombres que comparten casilla nunca coincidan y dos que se tocan (casillas vecinas) coincidan lo menos posible, le añade
# lo que el texto lee en él (sello, ecos, contrario, planeta) y arma las «lecturas» de la segunda parte; escribe datos.js.
# Uso: python3 generar.py (tras build/compile.sh, si la tablilla cambia).
import itertools, json, os, random, re, sys, unicodedata
from collections import defaultdict

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', 'scripts'))
from sellos import FAMILIAS, analizar, familia, pasos, canon, relacion  # familias y semejantes (capítulo 5)
from ecos import ecos                                                   # capítulo 6 y Apéndice D
from septenario import PLANETAS                                         # el cielo de Nomina Dei (capítulos 7 y 14)
from tabula import celda, coord, letras
from elementos import DE, elemento                                     # las letras de los elementos (capítulo 8)

COLORES = 5   # con 4, un 16 % de los contactos entre vecinos repite color; con 5, un 7 %
D = json.load(open(os.path.join(AQUI, '..', 'build', 'tabula.json'), encoding='utf-8'))
nom = D['nombres']
por = {x['n']: x for x in nom}
cas = {x['n']: {tuple(p) for p in x['camino']} for x in nom}

# peso de cada par: compartir casilla pesa 1000 (no debe repetir color); cada contacto de vecindad, 1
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
    """Búsqueda local: cada Nombre toma el color que menos choca con sus vecinos, hasta que nadie cambia."""
    rnd = random.Random(semilla)
    col = {n: rnd.randrange(COLORES) for n in cas}
    cambio = True
    while cambio:
        cambio = False
        for n in rnd.sample(list(cas), len(cas)):
            coste = [sum(w for m, w in vecinos[n] if col[m] == c) for c in range(COLORES)]
            if coste[col[n]] > min(coste):
                col[n], cambio = coste.index(min(coste)), True
    return sum(w for (a, b), w in peso.items() if col[a] == col[b]), col


choques, col = min((colorear(s) for s in range(40)), key=lambda t: t[0])
assert all(col[a] != col[b] for (a, b), w in peso.items() if w == 1000), 'dos Nombres que se cruzan tienen el mismo color'

# el grupo de semejantes de cada Nombre (numerado como en las láminas) y cómo se obtiene su sello del primero del grupo
A = analizar(nom)
grupo = {n: (i + 1, r if j else None) for i, g in enumerate(A['grupos'])
         for j, (n, r) in enumerate(zip(g['nombres'], g['relacion']))}


def llano(s):
    # como investigacion/segunda_parte.py: las series escriben al-Waliyy / al-Walī y al-ʿAfuww / al-ʿAfuw
    return unicodedata.normalize('NFC', s.replace('iyy', 'ī').replace('uww', 'uw')).lower()


def n_de(tr):
    return next(x['n'] for x in nom if llano(x['tr']) == llano(tr))


def dist(a, b):
    """Pasos de casilla en casilla, también en diagonal, entre las casillas más próximas de dos Nombres (0: se cruzan)."""
    return min(max(abs(p[0] - q[0]), abs(p[1] - q[1])) for p in cas[a] for q in cas[b])


planeta = {llano(t): [p, s] for p, s, l in PLANETAS for t in l}
# las parejas de contrarios (capítulo 11; las mismas que en dibujar.py y verificar.py) y el Nombre que las reúne en Physicians
PAREJAS = [(1, 2), (20, 21), (22, 23), (24, 25), (58, 59), (60, 61), (70, 71), (72, 73), (74, 75), (80, 81), (89, 90), (91, 92)]
TERCERO = {(24, 25): ['Mālik al-Mulk'], (60, 61): ['al-Ḥayy'], (80, 81): ['al-ʿAdl'], (91, 92): ['al-Malik', 'Mālik al-Mulk'],
           (20, 21): ['al-Wāsiʿ']}
contrario = {a: b for p in PAREJAS for a, b in (p, p[::-1])}

datos = {
    'lado': D['lado'],
    'basmala': D['basmala'],
    'tablilla': D['tablilla'],
    'alfabeto': D['alfabeto'],
    # los que no caben (Apéndice A), con la casilla que señala su valor (regla 2)
    'fuera': [{k: x[k] for k in ('ar', 'tr', 'glosa', 'valor')} | {'senala': coord(celda(x['valor'] % D['lado'] ** 2)),
               'rc': celda(x['valor'] % D['lado'] ** 2), 'planeta': planeta.get(llano(x['tr']))} for x in D['fuera']],
    'familias': FAMILIAS,
    'grupos': [{'familia': g['familia'], 'nombres': g['nombres']} for g in A['grupos']],
    'nombres': [{k: x[k] for k in ('n', 'ar', 'tr', 'glosa', 'camino', 'valor', 'toca')} |
                {'color': col[x['n']], 'familia': familia(pasos(x)), 'grupo': grupo.get(x['n'], (None,))[0],
                 'relacion': grupo.get(x['n'], (None, None))[1], 'ecos': ecos(x), 'contrario': contrario.get(x['n']),
                 'planeta': planeta.get(llano(x['tr']))} for x in nom],
}
assert sum(1 for x in datos['nombres'] if not x['grupo']) == len(A['unicos'])
assert len(datos['fuera']) == 24 and not any(x['veces'] for x in D['fuera'])         # capítulo 13: ni por casualidad
assert datos['fuera'][0]['senala'] == '7·4'                                         # Apéndice A
assert sum(len(x['ecos']) for x in datos['nombres']) == 298                         # capítulo 6
assert sum(1 for x in datos['nombres'] if x['planeta']) == 71                       # capítulo 14

# ---- las lecturas: lo que la segunda parte lee en la tablilla, cada cosa con los Nombres (y la casilla) que señala
# `fuera`: los que no caben en la tablilla (sus índices en datos['fuera']), solo para el cielo
item = lambda titulo, ns, nota='', casilla=None, fuera=(): ({'titulo': titulo, 'nota': nota, 'ns': ns, 'casilla': casilla} |
                                                             ({'fuera': fuera} if fuera else {}))
duenos = defaultdict(list)
for x in nom:
    for p in x['camino']:
        duenos[tuple(p)].append(x['n'])
NUDOS = {'2·9': 'la primera de cuatro que se completó; en ella se tocan tres arcanos', '5·10': 'otro nudo del amparo',
         '13·3': 'se toca por la esquina con la 14·4', '14·4': 'se toca por la esquina con la 13·3',
         '16·16': 'la <i>mīm</i> de <i>al-Raḥmān</i>', '16·8': 'el nudo del amparo', '17·3': 'el nudo del poder, de Marte',
         '17·2': 'el nudo del poder, de Marte'}
nudos = sorted((p for p, d in duenos.items() if len(d) == 4), key=lambda p: (p[0], -p[1]))
maximo = max(len(x['toca']) for x in nom)
solitarios = [x['n'] for x in nom if not x['toca']]
escritas, sin_nueva = set(), []
for x in nom:
    if cas[x['n']] <= escritas:
        sin_nueva.append(x['n'])
    escritas |= cas[x['n']]
alif = tuple(D['alfabeto'][0][0])
assert (len(nudos), len(solitarios), len(sin_nueva), maximo) == (10, 14, 16, 7)    # capítulos 6 y 10
assert all(dist(a, b) for a, b in PAREJAS)                                          # ninguna pareja comparte casilla


def pareja(a, b):
    d = dist(a, b)
    sello = relacion(pasos(por[b]), pasos(por[a])) if canon(pasos(por[a])) == canon(pasos(por[b])) else None
    t = TERCERO.get((a, b))
    return item(f"<i>{por[a]['tr']}</i> · <i>{por[b]['tr']}</i>", [a, b] + [n_de(s) for s in t or []],
                f"a {d} paso{'s' * (d != 1)}" + ('; el mismo sello' if sello == 'igual' else f'; sellos semejantes ({sello})' if sello else '') +
                (f"; los reúne {' y '.join(f'<i>{x}</i>' for x in t)}" if t else ''))


valores = defaultdict(list)
for x in nom:
    valores[x['valor']].append(x['n'])
parientes = [v for _, v in sorted(valores.items()) if len(v) > 1]
assert len(parientes) == 17                                                         # capítulo 12
def del_cielo(p):
    """Los Nombres del planeta p: los de la tablilla y, aparte, los que no caben en ella."""
    return ([x['n'] for x in datos['nombres'] if x['planeta'] and x['planeta'][0] == p],
            [i for i, x in enumerate(D['fuera']) if (planeta.get(llano(x['tr'])) or [None])[0] == p])


cielo = {p: del_cielo(p) for p, _, _ in PLANETAS}
assert sum(len(f) for _, f in cielo.values()) == 6                                  # los que no caben con planeta
assert all(len(d) + len(f) == len(l) for p, _, l in PLANETAS for d, f in [cielo[p]])  # el cielo entero de Nomina Dei
# los arcanos de De Nominibus, de su Apéndice A, leídos como en verificar.py: regente, polaridad (y, tras «→», su
# trascendente), corte y temple; cada Nombre una vez por carta, con el primero de sus papeles
TAROT = os.path.join(AQUI, '..', '..', '08. De Nominibus et Imaginibus - Los 22 arcanos y los Nombres divinos', '02_libro',
                     '31_Apendice_A_Tabla_general.md')
en_tablilla = {llano(x['tr']): x['n'] for x in nom}
en_fuera = {llano(x['tr']): i for i, x in enumerate(D['fuera'])}
arcanos = []
for linea in open(TAROT, encoding='utf-8'):
    m = re.match(r'\| ([IVXL]+) · ([^|]+?) \|(.*)', linea)
    if not m:
        continue
    reg, pol, corte, temple = m.group(3).split('|')[:4]
    pol, _, trasc = pol.partition('→')
    papel = {}
    for celda, rol in ((reg, 'regente'), (pol, 'polaridad'), (trasc, 'trascendente'), (corte, 'corte'), (temple, 'temple')):
        # Yaqīn (corte del Colgado) va sin artículo; no está en la lista, así que no cambia las cuentas de verificar.py
        for t in re.findall(r"(?:al-|Ḏū l-|Mālik al-)[^;,→\[\]|()]+|Yaqīn", celda):
            papel.setdefault(llano(t.strip()), (t.strip(), rol))
    arcanos.append((m.group(1), m.group(2), papel))
pares = [(a, b) for *_, p in arcanos for a, b in itertools.combinations([en_tablilla[k] for k in p if k in en_tablilla], 2)]
assert len(arcanos) == 22 and (len(pares), sum(dist(a, b) == 0 for a, b in pares)) == (711, 10)  # capítulo 14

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
assert set(textos) == {llano(x['tr']) for x in nom + D['fuera']}, 'nombres.md: un apartado por cada Nombre de la lista'
for x in datos['nombres'] + datos['fuera']:
    k = llano(x['tr'])
    x['cartas'] = de_carta.get(k, [])
    sig, _, let = re.split(r'^- \*\*', textos[k], maxsplit=1, flags=re.M)[0].partition('### Las letras')
    x['significado'] = html(sig)
    # las letras como se trazan, con su elemento; el texto que las lee solo cita letras del Nombre y nombra el que predomina
    x['elementos'] = [[l, DE[l]] for l in letras(x['ar'])]
    x['predomina'] = elemento(x)
    assert let.strip(), f"nombres.md, {x['tr']}: falta «### Las letras»"
    x['letras_txt'] = html(let)
    sueltas = set(re.findall(r'(?<![\u0600-\u06ff])[\u0621-\u064a](?![\u0600-\u06ff])', let))
    assert sueltas <= set(letras(x['ar'])), f"nombres.md, {x['tr']}: «Las letras» cita {sueltas - set(letras(x['ar']))}"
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
    fu = [en_fuera[k] for k in papel if k in en_fuera]
    otros = [list(v) for k, v in papel.items() if k not in en_tablilla and k not in en_fuera]
    regente = ', '.join(f'<i>{t}</i>' for t, r in papel.values() if r == 'regente')
    return item(f'{num} · {carta}', ns, f'regente {regente}; {len(ns)} en la tablilla' +
                (f" y {len(fu)} que no cabe{'n' * (len(fu) != 1)}" if fu else ''), fuera=fu) | {
        'papel': {**{n: papel[k][1] for k, n in en_tablilla.items() if k in papel},
                  **{f'f{i}': papel[k][1] for k, i in en_fuera.items() if k in papel}}, 'otros': otros,
        'clave': num, 'largo': largo.get(num, '')}


mas_ecos = sorted((x for x in datos['nombres'] if len(x['ecos']) >= 7), key=lambda x: -len(x['ecos']))
sin_ecos = [x['n'] for x in datos['nombres'] if not x['ecos']]

datos['lecturas'] = [
    {'titulo': 'Los encuentros', 'cap': 10,
     'texto': f'{sum(len(d) > 1 for d in duenos.values())} casillas son de más de un Nombre; {len(nudos)} reúnen a cuatro.',
     'items': [item(f'{coord(p)} · {D["tablilla"][p[0]][p[1]]}', duenos[p],
                    NUDOS.get(coord(p), ''), list(p)) for p in nudos] +
              [item('Los que más tocan', [x['n'] for x in nom if len(x['toca']) == maximo],
                    f'cada uno toca a {maximo} Nombres'),
               item('Los solitarios', solitarios, 'no comparten una sola casilla')]},
    {'titulo': 'Las parejas', 'cap': 11,
     'texto': 'Los contrarios que la lista de <i>Physicians</i> pone uno tras otro, y <i>al-Raḥmān</i> y <i>al-Raḥīm</i>, de '
              'una misma raíz. Ninguna pareja comparte casilla. Donde <i>Physicians</i> da un Nombre que reúne a los dos, va '
              'con ellos.',
     'items': [pareja(a, b) for a, b in PAREJAS] +
              [item('Las cuatro esquinas del Trono', [72, 73, 74, 75],
                    '«Él es el Primero y el Último, el Manifiesto y el Oculto» (Corán 57:3)')]},
    {'titulo': 'Los parientes por el número', 'cap': 12,
     'texto': 'Nombres del mismo valor abŷad. La regla 2 les da la misma casilla de partida, y por eso suelen quedar cerca.',
     'items': [item(f"{por[v[0]]['valor']}", v, ' · '.join(f"<i>{por[n]['tr']}</i>" for n in v) +
                    (f'; a {dist(*v)} paso{"s" * (dist(*v) != 1)}' if len(v) == 2 and dist(*v) else
                     '; comparten casilla' if len(v) == 2 else '')) for v in parientes]},
    {'titulo': 'Los ecos', 'cap': 12,
     'texto': f'{sum(1 for x in datos["nombres"] if x["ecos"])} Nombres se leen también fuera de su camino, con letras de '
              'otros. Al elegir un Nombre, sus ecos se dibujan a trazos.',
     'items': [item(f"<i>{x['tr']}</i>", [x['n']], f"{len(x['ecos'])} ecos") for x in mas_ecos] +
              [item('Sin ecos', sin_ecos, 'solo se leen en su propio camino')]},
    {'titulo': 'El cielo', 'cap': 14,
     'texto': 'Los Nombres a los que <i>Nomina Dei</i> da un planeta: primero los de la tablilla, luego los que no caben en '
              'ella. Los planetas no se agrupan en la tablilla.',
     'items': [item(f'{s} {p}', d, f'{len(d)} en la tablilla' +
                    (f" y {len(f)} que no cabe{'n' * (len(f) != 1)}" if f else ''), fuera=f) |
               {'clave': p, 'largo': largo.get(p, '')} for p, s, _ in PLANETAS for d, f in [cielo[p]]]},
    {'titulo': 'Los arcanos', 'cap': 14,
     'texto': 'Las veintidós cartas de <i>De Nominibus</i> con sus Nombres (su Apéndice A): el regente, la polaridad y su '
              'trascendente, la corte y el temple. Primero los de la tablilla, luego los que no caben en ella y los que no '
              'están en la lista. Como los planetas, las cartas no se agrupan en la tablilla.',
     'items': [arcano(*a) for a in arcanos]},
    {'titulo': 'El círculo y la alif', 'cap': 13,
     'texto': f'Los {len(nom)} Nombres ocupan {len(escritas)} casillas, tantas como grados tiene el círculo.',
     'items': [item(f'{coord(alif)} · la casilla sin Nombre', [n_de('al-Wāriṯ')],
                    'la regla 5 le da la <i>alif</i>; junto a ella empieza <i>al-Wāriṯ</i>, el Heredero', list(alif)),
               item('Los que caben sin ocupar sitio', sin_nueva, 'se trazan enteros sobre letras ya escritas')]},
]

with open(os.path.join(AQUI, 'datos.js'), 'w', encoding='utf-8') as f:
    f.write('// Generado por generar.py a partir de ../build/tabula.json: no se edita a mano.\n')
    f.write('const TABULA = ' + json.dumps(datos, ensure_ascii=False) + ';\n')
print(f'{len(nom)} Nombres en {COLORES} colores; contactos de vecindad del mismo color: {choques} de '
      f'{sum(w for w in peso.values() if w < 1000)}; {sum(len(s["items"]) for s in datos["lecturas"])} lecturas')
