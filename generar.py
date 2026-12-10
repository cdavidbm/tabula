# Datos de la visualización (index.html): lee ../build/tabula.json, da a cada Nombre uno de COLORES colores de modo que dos
# Nombres que comparten casilla nunca coincidan y dos que se tocan (casillas vecinas) coincidan lo menos posible, le añade
# lo que el texto lee en él (sello, ecos, contrario, planeta) y arma las «lecturas» de la segunda parte. Hace lo mismo con
# las otras tablillas: las planetarias y la de los Nombres sin esfera (../build/septenario.json, capítulo 7) y las de los elementos, de
# 7 y de 9, juntas en sus cuadrantes (../datos/elementos.json, capítulo 8), y con el reverso (el lado B) y los que no caben
# en cada cara, solos (../build/reverso.json, capítulos 13, 16 y 17), con sus lecturas. Escribe datos.js: TABLILLAS, cada
# una con sus caminos, y TEXTOS, lo que se lee de cada Nombre y en qué tablillas está. Cada Nombre lleva su número en el
# cuaderno (nombres.numero, el orden alfabético); las parejas de Physicians se dicen por su número en la lista (`lista`).
# Uso: python3 generar.py (tras build/compile.sh, si la tablilla cambia).
import itertools, json, os, random, re, sys, unicodedata
from collections import Counter, defaultdict

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', 'scripts'))
from sellos import FAMILIAS, analizar, familia, pasos, canon, relacion  # familias y semejantes (capítulo 5)
from ecos import ecos                                                   # capítulo 6 y Apéndice D
from septenario import PLANETAS                                         # el cielo de Nomina Dei (capítulos 7 y 14)
from tabula import celda, coord, letras, ABJAD, senala
from elementos import DE, elemento, CUADRANTES, SUMA, sumas, grande, datos as de_elementos  # capítulo 8
from nombres import leer, resto, numero

COLORES = 5   # con 4, un 16 % de los contactos entre vecinos repite color; con 5, un 7 %
D = json.load(open(os.path.join(AQUI, '..', 'build', 'tabula.json'), encoding='utf-8'))
nom = D['nombres']
por = {x['n']: x for x in nom}
cas = {x['n']: {tuple(p) for p in x['camino']} for x in nom}


def colores(cas, ncol=COLORES):
    """Un color por Nombre: compartir casilla pesa 1000 (no debe repetir color); cada contacto de vecindad, 1. Búsqueda
    local desde 40 semillas: cada Nombre toma el color que menos choca con sus vecinos, hasta que nadie cambia."""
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
    assert all(col[a] != col[b] for (a, b), w in peso.items() if w == 1000), 'dos Nombres que se cruzan tienen el mismo color'
    return col, choques, peso


def semejantes(ns):
    """El grupo de semejantes de cada Nombre (numerado como en las láminas) y cómo se obtiene su sello del primero."""
    A = analizar(ns)
    return A, {n: (i + 1, r if j else None) for i, g in enumerate(A['grupos'])
               for j, (n, r) in enumerate(zip(g['nombres'], g['relacion']))}


col, choques, peso = colores(cas)
A, grupo = semejantes(nom)


def llano(s):
    # como investigacion/segunda_parte.py: las series escriben al-Waliyy / al-Walī y al-ʿAfuww / al-ʿAfuw
    return unicodedata.normalize('NFC', s.replace('iyy', 'ī').replace('uww', 'uw')).lower()


def n_de(tr):
    return next(x['n'] for x in nom if llano(x['tr']) == llano(tr))


traza = sorted(nom, key=lambda x: x['traza'])   # en el orden en que se trazaron (regla 1)


def dist(a, b):
    """Pasos de casilla en casilla, también en diagonal, entre las casillas más próximas de dos Nombres (0: se cruzan)."""
    return min(max(abs(p[0] - q[0]), abs(p[1] - q[1])) for p in cas[a] for q in cas[b])


planeta = {llano(t): [p, s] for p, s, l in PLANETAS for t in l}
# las parejas de contrarios (capítulo 11; las mismas que en dibujar.py y verificar.py) y el Nombre que las reúne en Physicians
PAREJAS = [(1, 2), (20, 21), (22, 23), (24, 25), (58, 59), (60, 61), (70, 71), (72, 73), (74, 75), (80, 81), (89, 90), (91, 92)]
TERCERO = {(24, 25): ['Mālik al-Mulk'], (60, 61): ['al-Ḥayy'], (80, 81): ['al-ʿAdl'], (91, 92): ['al-Malik', 'Mālik al-Mulk'],
           (20, 21): ['al-Wāsiʿ']}
de_l = {x['lista']: x['n'] for x in nom}          # su número en la lista → su número en el cuaderno
enteras = [(de_l[a], de_l[b]) for a, b in PAREJAS if a in de_l and b in de_l]
contrario = {a: b for p in enteras for a, b in (p, p[::-1])}

datos = {
    'lado': D['lado'],
    'basmala': D['basmala'],
    'tablilla': D['tablilla'],
    'alfabeto': D['alfabeto'],
    # los que no caben (Apéndice A), con la casilla que señala su valor (regla 2)
    'fuera': [{k: x[k] for k in ('ar', 'tr', 'glosa', 'valor')} | {'senala': coord(senala(x['valor'])),
               'rc': senala(x['valor']), 'planeta': planeta.get(llano(x['tr'])), 'seccion': 'fuera',
               'porque': 'Desde ninguna casilla encontró un camino; está en la Gran Tabla del capítulo 7 y en el lado B.'} for x in D['fuera']],
    'secciones': {'fuera': {'titulo': f"Los {len(D['fuera'])} que no caben",
                            'aviso': 'Desde ninguna casilla encontraron un camino de vecinas libres o con su misma letra, y no '
                                     'se leen en la tablilla ni por casualidad. Todos están en la Gran Tabla del capítulo 7, en el '
                                     '<a class="enlace" href="?t=lado-b">lado B</a> de la principal, que traza la lista en su orden, '
                                     'y solos en <a class="enlace" href="?t=veinte">su tablilla</a>. Junto a cada uno, la casilla '
                                     'que señala su valor.'}},
    'corto': 'Principal lado A', 'titulo': 'La tabla de los Nombres de Dios',
    'sub': f"Principal, lado A: {len(nom)} Nombres trazados sobre {D['lado'] ** 2} casillas, con la basmala alrededor",
    'vacia': 'Ningún Nombre pasa por ella: su letra la pone la regla 5, con el alfabeto.',
    'familias': FAMILIAS,
    'grupos': [{'familia': g['familia'], 'nombres': g['nombres']} for g in A['grupos']],
    'nombres': [{k: x[k] for k in ('n', 'ar', 'tr', 'glosa', 'camino', 'valor', 'toca')} |
                {'color': col[x['n']], 'familia': familia(pasos(x)), 'grupo': grupo.get(x['n'], (None,))[0],
                 'relacion': grupo.get(x['n'], (None, None))[1], 'ecos': ecos(x), 'contrario': contrario.get(x['n']),
                 'planeta': planeta.get(llano(x['tr']))} for x in nom],
}
assert sum(1 for x in datos['nombres'] if not x['grupo']) == len(A['unicos'])
assert len(datos['fuera']) == 20 and not any(x['veces'] for x in D['fuera'])         # capítulo 13: ni por casualidad
assert sum(len(x['ecos']) for x in datos['nombres']) == 239                         # capítulo 6
assert sum(1 for x in datos['nombres'] if x['planeta']) == 72                       # capítulo 14
JUP = [[4, 14, 15, 1], [9, 7, 6, 12], [5, 11, 10, 8], [16, 2, 3, 13]]               # grupos.md, Júpiter: Agrippa, II, 22
BUNI = [[25, 45, 47, 19], [35, 31, 29, 41], [27, 39, 37, 33], [49, 21, 23, 43]]     # y al-Būnī (Coullaut, p. 879)
assert {sum(f) for f in JUP + [list(c) for c in zip(*JUP)]} == {34} and sum(map(sum, JUP)) == 136 == len(nom)
assert BUNI == [[2 * k + 17 for k in f] for f in JUP] and next(x['valor'] for x in nom if x['tr'] == 'al-Muʾmin') == 136

# ---- las lecturas: lo que la segunda parte lee en la tablilla, cada cosa con los Nombres (y la casilla) que señala
# `fuera`: los que no caben en la tablilla (sus índices en datos['fuera']), solo para el cielo
item = lambda titulo, ns, nota='', casilla=None, fuera=(): ({'titulo': titulo, 'nota': nota, 'ns': ns, 'casilla': casilla} |
                                                             ({'fuera': fuera} if fuera else {}))
duenos = defaultdict(list)
for x in nom:
    for p in x['camino']:
        duenos[tuple(p)].append(x['n'])
NUDOS = {'18·17': 'cinco: el nudo del poder, de Marte; en el lado B, la misma casilla junta el poder con el Veraz',
         '8·9': 'cinco: la primera que se completó; el nudo de la seguridad', '2·13': 'cinco: el Rico y el que Enriquece, '
         'con el que Enumera', '6·4': 'cinco: la ternura y la severidad en la misma <i>alif</i>',
         '16·8': '<i>Allāh</i> y <i>al-Wakīl</i>, que valen lo mismo', '15·8': '<i>Allāh</i> sobre las letras de '
         '<i>al-Ilāh al-Wāḥid</i>', '9·9': 'junto a la 8·9: vuelven <i>al-Muʾmin</i> y <i>al-Qayyūm</i>'}
nudos = sorted((p for p, d in duenos.items() if len(d) >= 4), key=lambda p: (-len(duenos[p]), p[0], -p[1]))
maximo = max(len(x['toca']) for x in nom)
solitarios = [x['n'] for x in nom if not x['toca']]
escritas, sin_nueva = set(), []
for x in traza:
    if cas[x['n']] <= escritas:
        sin_nueva.append(x['n'])
    escritas |= cas[x['n']]
alif = tuple(D['alfabeto'][0][0])
assert (len(nudos), len(solitarios), len(sin_nueva), maximo) == (16, 11, 30, 8)    # capítulos 6 y 10
assert all(dist(a, b) for a, b in enteras)                                          # ninguna pareja comparte casilla


def pareja(la, lb):
    """Una pareja de Physicians, por su número en la lista; si uno de los dos no cabe, va entre los que no caben."""
    t = TERCERO.get((la, lb))
    ns = [n_de(s) for s in t or [] if any(llano(s) == llano(x['tr']) for x in nom)]
    if not (la in de_l and lb in de_l):
        esta, falta = (la, lb) if la in de_l else (lb, la)
        trf = (leer() + resto())[falta - 1]['tr']
        return item(f"<i>{por[de_l[esta]]['tr']}</i> · <i>{trf}</i>", [de_l[esta]] + ns,
                    'el que da no cabe en esta cara; la pareja está entera en el lado B',
                    fuera=[i for i, x in enumerate(D['fuera']) if x['tr'] == trf])
    a, b = de_l[la], de_l[lb]
    d = dist(a, b)
    sello = relacion(pasos(por[b]), pasos(por[a])) if canon(pasos(por[a])) == canon(pasos(por[b])) else None
    return item(f"<i>{por[a]['tr']}</i> · <i>{por[b]['tr']}</i>", [a, b] + ns,
                f"a {d} paso{'s' * (d != 1)}" + ('; el mismo sello' if sello == 'igual' else f'; sellos semejantes ({sello})' if sello else '') +
                (f"; los reúne {' y '.join(f'<i>{x}</i>' for x in t)}" if t else ''))


valores = defaultdict(list)
for x in nom:
    valores[x['valor']].append(x['n'])
parientes = [v for _, v in sorted(valores.items()) if len(v) > 1]
assert len(parientes) == 14                                                         # capítulo 12
def del_cielo(p):
    """Los Nombres del planeta p: los de la tablilla y, aparte, los que no caben en ella."""
    return ([x['n'] for x in datos['nombres'] if x['planeta'] and x['planeta'][0] == p],
            [i for i, x in enumerate(D['fuera']) if (planeta.get(llano(x['tr'])) or [None])[0] == p])


cielo = {p: del_cielo(p) for p, _, _ in PLANETAS}
assert sum(len(f) for _, f in cielo.values()) == 5                                  # los que no caben con planeta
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
    for campo, rol in ((reg, 'regente'), (pol, 'polaridad'), (trasc, 'trascendente'), (corte, 'corte'), (temple, 'temple')):
        # Yaqīn (corte del Colgado) va sin artículo; no está en la lista, así que no cambia las cuentas de verificar.py
        for t in re.findall(r"(?:al-|Ḏū l-|Mālik al-)[^;,→\[\]|()]+|Yaqīn", campo):
            papel.setdefault(llano(t.strip()), (t.strip(), rol))
    arcanos.append((m.group(1), m.group(2), papel))
pares = [(a, b) for *_, p in arcanos for a, b in itertools.combinations([en_tablilla[k] for k in p if k in en_tablilla], 2)]
assert len(arcanos) == 22 and (len(pares), sum(dist(a, b) == 0 for a, b in pares)) == (818, 23)  # capítulo 14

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
     'texto': f'{sum(len(d) > 1 for d in duenos.values())} casillas son de más de un Nombre; '
             f'{sum(len(duenos[p]) == 5 for p in nudos)} reúnen a cinco y {sum(len(duenos[p]) == 4 for p in nudos)}, a cuatro.',
     'items': [item(f'{coord(p)} · {D["tablilla"][p[0]][p[1]]}', duenos[p],
                    NUDOS.get(coord(p), ''), list(p)) for p in nudos] +
              [item('Los que más tocan', [x['n'] for x in nom if len(x['toca']) == maximo],
                    f'cada uno toca a {maximo} Nombres'),
               item('Los solitarios', solitarios, 'no comparten una sola casilla')]},
    {'titulo': 'Las parejas', 'cap': 11,
     'texto': 'Los contrarios que la lista de <i>Physicians</i> pone uno tras otro, y <i>al-Raḥmān</i> y <i>al-Raḥīm</i>, de '
              'una misma raíz. Ninguna pareja comparte casilla, y dos están rotas: no caben los que dan. Donde '
              '<i>Physicians</i> da un Nombre que reúne a los dos, va con ellos.',
     'items': [pareja(a, b) for a, b in PAREJAS] +
              [item('Las cuatro esquinas del Trono', [de_l[k] for k in (72, 73, 74, 75)],
                    '«Él es el Primero y el Último, el Manifiesto y el Oculto» (Corán 57:3). En esta cara, dispersas; en el '
                    'lado B, en un cuadrado de 6 × 6')]},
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
              'ella. Casi todos los planetas están dispersos; Saturno se reúne en el centro.',
     'items': [item(f'{s} {p}', d, f'{len(d)} en la tablilla' +
                    (f" y {len(f)} que no cabe{'n' * (len(f) != 1)}" if f else ''), fuera=f) |
               {'clave': p, 'largo': largo.get(p, '')} for p, s, _ in PLANETAS for d, f in [cielo[p]]]},
    {'titulo': 'Los arcanos', 'cap': 14,
     'texto': 'Las veintidós cartas de <i>De Nominibus</i> con sus Nombres (su Apéndice A): el regente, la polaridad y su '
              'trascendente, la corte y el temple. Primero los de la tablilla, luego los que no caben en ella y los que no '
              'están en la lista. Como la mayoría de los planetas, las cartas no se agrupan; en la 5·6 se tocan tres.',
     'items': [arcano(*a) for a in arcanos]},
    {'titulo': 'El círculo y la alif', 'cap': 13,
     'texto': f'Los {len(nom)} Nombres ocupan {len(escritas)} casillas, tantas como grados tiene el círculo.',
     'items': [item(f'{coord(alif)} · la casilla sin Nombre', [n_de(t) for t in ('al-Mubdiʾ', 'al-Sarīʿ al-Ḥisāb', 'al-Jāfiḍ')],
                    'la primera casilla, donde la basmala empieza y acaba; la regla 5 le da la <i>alif</i>. Junto a ella pasan '
                    '<i>al-Mubdiʾ</i>, el que Inicia, <i>al-Sarīʿ al-Ḥisāb</i> y <i>al-Jāfiḍ</i>', list(alif)),
               item('Los que caben sin ocupar sitio', sin_nueva, 'se trazan enteros sobre letras ya escritas')]},
]

LETRAS_PIE = ('Las letras de cada Nombre se reparten entre los cuatro elementos como en al-Būnī (capítulo 8); sus '
              'cualidades se leen con el Horologium Sapientiae (capítulos 10 a 12), la Tetractys Causarum (libro V) y la '
              'Gramática sencilla (técnica 1). Lo propio de cada letra viene de la ciencia de las letras: Sulamī, en Böwering '
              '(2012); Tustarī, en Garrido (2006), y al-Būnī, en Coullaut (2009).')
CAMINO_PIE = 'Cada Nombre es un camino de casilla en casilla; el banderín marca la letra por la que empieza, y sus ecos, a trazos, '
datos['pie'] = (CAMINO_PIE + 'son los otros sitios donde se lee. Dos Nombres que comparten casilla nunca llevan el mismo color. '
                f"Los {len(D['fuera'])} que no caben en esta tablilla están en la Gran Tabla del capítulo 7 y en el lado B "
                '(capítulo 16, «El reverso»). ' + LETRAS_PIE)

# ---- las otras tablillas, con los mismos datos que la principal. Lo que se lee de cada Nombre va una sola vez, en TEXTOS,
# con las tablillas en que está: [tablilla, 'n', su número] o [tablilla, 'f', su sitio entre los que no caben]
CAMPOS = ('glosa', 'planeta', 'cartas', 'significado', 'elementos', 'predomina', 'letras_txt', 'rel')
TEXTOS = {x['tr']: {k: x.pop(k) for k in CAMPOS} for x in datos['nombres'] + datos['fuera']}
contra_tr = {por[a]['tr']: por[b]['tr'] for a, b in contrario.items()}
de_lista = {llano(x['tr']): x for x in leer() + resto()}   # su árabe
NUM = {llano(t): n for t, n in numero().items()}           # su número en el cuaderno


def caminos_de(ns, grid, col=None, eco=None, ncol=COLORES):
    """Lo que la ficha y el trazado necesitan de cada Nombre de una tablilla: color, sello, cruces, ecos y contrario."""
    cas = {x['n']: {tuple(p) for p in x['camino']} for x in ns}
    col = col or colores(cas, ncol)[0]
    A, grupo = semejantes(ns)
    n_de_tr = {x['tr']: x['n'] for x in ns}
    out = [{k: x[k] for k in ('n', 'ar', 'tr', 'camino', 'valor')} |
           {'toca': sorted(m for m in cas if m != x['n'] and cas[m] & cas[x['n']]), 'color': col[x['n']],
            'familia': familia(pasos(x)), 'grupo': grupo.get(x['n'], (None,))[0],
            'relacion': grupo.get(x['n'], (None, None))[1], 'ecos': eco(x) if eco else ecos(x, grid),
            'contrario': n_de_tr.get(contra_tr.get(x['tr']))} for x in ns]
    return out, [{'familia': g['familia'], 'nombres': g['nombres']} for g in A['grupos']]


TABLILLAS = {'principal': datos}
OTRAS_PIE = 'Mismas reglas 1 a 4 que la tabla principal, sin la regla 5. '
SEPT = json.load(open(os.path.join(AQUI, '..', 'build', 'septenario.json'), encoding='utf-8'))['tablillas']
for t in SEPT:
    L, sin = t['lado'], t['id'] == 'sin_esfera'
    ns, grupos = caminos_de(t['nombres'], t['tablilla'])
    assert sum(1 for p in {tuple(p) for x in ns for p in x['camino']} if sum(p in map(tuple, y['camino']) for y in ns) > 1) == t['cruces']
    TABLILLAS[t['id']] = {
        'lado': L, 'basmala': [], 'tablilla': t['tablilla'], 'alfabeto': [], 'sombra': t['vacias'],
        'nombres': ns, 'fuera': [], 'secciones': {}, 'familias': FAMILIAS, 'grupos': grupos,
        'clave': None if sin else t['nombre'], 'corto': 'Sin esfera' if sin else f"{t['simbolo']} {t['nombre']}",
        'titulo': 'La tablilla de los Nombres sin esfera' if sin else f"La tablilla de {t['nombre']}",
        'sub': f"{len(ns)} Nombres en {L} × {L} casillas, {t['cruces']} de ellas compartidas y {len(t['vacias'])} vacías",
        'vacia': 'Ningún Nombre pasa por ella. En las otras tablillas no se aplica la regla 5: la casilla se queda vacía.',
        'intro': (f"<p>Los {len(ns)} Nombres de la lista que no tienen planeta, " if sin else
                  f"<p>Los {len(ns)} Nombres que <i>Nomina Dei</i> da a {t['nombre']} en sus cuadros de síntesis, ") +
                 f"trazados con las reglas 1 a 4 en la tablilla más pequeña en que caben todos: {L} × {L}. Las casillas que "
                 'sobran, sombreadas, se quedan vacías.' +
                 (' Con las siete planetarias forma la <a class="enlace" href="?t=gran">Gran Tabla</a> del capítulo 7, que '
                  'reúne la lista entera.</p>' if sin else ' Con las otras planetarias y la de los Nombres sin esfera forma la '
                  '<a class="enlace" href="?t=gran">Gran Tabla</a> del capítulo 7.</p>'),
        'pie': CAMINO_PIE + 'son los otros sitios donde se lee. ' + OTRAS_PIE + 'Capítulo 7. ' + LETRAS_PIE}

# ---- la Gran Tabla (capítulo 7): las ocho juntas, como en la lámina XXVIII (dibujar.gran_tabla): de derecha a
# izquierda, los superiores, el Sol con la de los Nombres sin esfera debajo y los inferiores; cada una con una fila encima para su nombre, y
# una columna libre entre las columnas. Los Nombres van con su número en el cuaderno
S7 = {t['id']: t for t in SEPT}
COLS = [['saturno', 'jupiter', 'marte'], ['sol', 'sin_esfera'], ['venus', 'mercurio', 'luna']]
anchos = [max(S7[k]['lado'] for k in col) for col in COLS]
altos = [sum(S7[k]['lado'] + 1 for k in col) for col in COLS]
GW, GH = sum(anchos) + len(COLS) - 1, max(altos)
celdas, piezas, gns, gsombra, c0 = [[' '] * GW for _ in range(GH)], [], [], [], GW
for col, ac, hc in zip(COLS, anchos, altos):
    c0 -= ac
    r = (GH - hc) // 2
    for k in col:
        t, r = S7[k], r + 1
        L, oc = t['lado'], c0 + (ac - t['lado']) // 2
        piezas.append({'id': k, 'r': r, 'c': oc, 'lado': L, 'marca': t['simbolo'] or 'Sin esfera', 'nombre': TABLILLAS[k]['corto']})
        for i, fila in enumerate(t['tablilla']):
            celdas[r + i][oc:oc + L] = fila
        gns += [x | {'n': NUM[llano(x['tr'])], 'camino': [[a + r, b + oc] for a, b in x['camino']]}
                for x in t['nombres']]
        gsombra += [[a + r, b + oc] for a, b in t['vacias']]
        r += L
    c0 -= 1
gns.sort(key=lambda x: x['n'])
assert [x['n'] for x in gns] == list(range(1, len(de_lista) + 1)), 'la Gran Tabla no reúne la lista entera'
gtab = [''.join(f) for f in celdas]
gnsd, ggrupos = caminos_de(gns, gtab)
casillas_g, letras_g = sum(t['lado'] ** 2 for t in SEPT), sum(t['letras'] for t in SEPT)
assert (casillas_g, letras_g, len(gsombra)) == (673, 683, 94)                         # capítulo 7, «La Gran Tabla»
TABLILLAS['gran'] = {
    'lado': GW, 'basmala': D['basmala'], 'tablilla': gtab, 'alfabeto': [], 'sombra': gsombra, 'piezas': piezas,
    'nombres': gnsd, 'fuera': [], 'secciones': {}, 'familias': FAMILIAS, 'grupos': ggrupos, 'clave': None,
    'corto': 'Gran Tabla', 'titulo': 'La Gran Tabla',
    'sub': f'Las ocho tablillas del capítulo 7 juntas: los {len(gnsd)} Nombres de la lista, cada uno una vez',
    'vacia': 'Ningún Nombre pasa por ella. En las otras tablillas no se aplica la regla 5: la casilla se queda vacía.',
    'intro': '<p>Las ocho tablillas del capítulo 7 juntas, en el orden caldeo leído como se lee el árabe, de derecha a '
             'izquierda. A la derecha, de arriba abajo, los planetas superiores: Saturno, Júpiter y Marte. En el centro, el '
             'Sol, que es el cuarto de los siete, y debajo de él la de los Nombres sin esfera. A la izquierda, los inferiores: Venus, Mercurio y '
             'la Luna. La basmala rodea el conjunto en una sola vuelta, con sus diecinueve letras repartidas a lo largo de '
             'cada lado.</p><p>Reúne la lista entera, cada Nombre una sola vez y con su número en el cuaderno: '
             f"{sum(len(t['nombres']) for t in SEPT if t['id'] != 'sin_esfera')} en las planetarias y "
             f"{len(S7['sin_esfera']['nombres'])} en la de los Nombres sin esfera, también los {len(D['fuera'])} que no caben en el lado A de la principal. "
             f'Las ocho suman {casillas_g} casillas para {letras_g} letras, y quedan {len(gsombra)} vacías, sombreadas. '
             'Cada tablilla se trazó por separado; los ecos, a trazos, se buscan en toda la Gran Tabla.</p>',
    'pie': CAMINO_PIE + 'son los otros sitios donde se lee en toda la Gran Tabla. ' + OTRAS_PIE + 'Las ocho tablillas, '
           'cada una en el lado mínimo en que caben sus Nombres, se juntan como en la lámina XXVIII. Capítulo 7. ' + LETRAS_PIE}

E = de_elementos()   # datos/elementos.json, con el número de cada Nombre en el cuaderno
COLOR_EL = {'agua': 0, 'fuego': 1, 'tierra': 2, 'aire': 4}         # como en las láminas del capítulo 8
DEL = {'fuego': 'del fuego', 'aire': 'del aire', 'agua': 'del agua', 'tierra': 'de la tierra'}
valor = lambda ar: sum(ABJAD[l] for l in letras(ar))
for t in E['tablillas']:
    L, C = t['lado'], t['cuadrados']
    assert all(sumas(c['tablilla']) == [SUMA] and not c['sin_camino'] and not c['sin_decidir'] for c in C.values())
    grid = grande({e: c['tablilla'] for e, c in C.items()})
    assert sumas(grid) == [2 * SUMA], 'las cuatro juntas no son mágicas'
    off = {e: (i * L, j * L) for i, fila in enumerate(CUADRANTES) for j, e in enumerate(fila)}
    mover = lambda e, cam: [[r + off[e][0], c + off[e][1]] for r, c in cam]
    # los que caben, por su número en el cuaderno
    todos = sorted(((e, x) for e, c in C.items() for x in c['nombres']), key=lambda ex: ex[1]['n'])
    ns = [x | {'camino': mover(e, x['camino']), 'cuadrante': e, 'propio': x} for e, x in todos]
    nsd, grupos = caminos_de(ns, grid, {x['n']: COLOR_EL[x['cuadrante']] for x in ns},
                             lambda x: [mover(x['cuadrante'], m) for m in ecos(x['propio'], C[x['cuadrante']]['tablilla'])])
    for y, x in zip(nsd, ns):
        y['elemento'] = x['cuadrante']
    fuera, secciones = [], {}
    for e in ('fuego', 'aire', 'agua', 'tierra'):
        secciones[e] = {'titulo': f"Los {len(C[e]['fuera'])} {DEL[e]} que no caben",
                        'aviso': 'Se trazaban, pero con cada uno las casillas libres ya no podían llenarse de modo que las '
                                 'cuatro tablillas fueran mágicas, y se deshizo. Junto a cada uno, la casilla que señala su valor.'}
        for tr in C[e]['fuera']:
            ar = de_lista[llano(tr)]['ar']
            rc = mover(e, [senala(valor(ar), L)])[0]
            fuera.append({'tr': tr, 'ar': ar, 'valor': valor(ar), 'rc': rc, 'senala': coord(rc, 2 * L), 'seccion': e,
                          'porque': f'Le toca la tablilla {DEL[e]}, pero con él las casillas libres ya no podían llenarse '
                                    'de modo que las cuatro fueran mágicas, y se deshizo.'})
    secciones['empate'] = {'titulo': f"Los {len(E['empates'])} sin elemento",
                           'aviso': 'Dos elementos o más tienen el mismo número de letras en ellos, y no van a ninguna tablilla.'}
    fuera += [{'tr': tr, 'ar': de_lista[llano(tr)]['ar'], 'valor': valor(de_lista[llano(tr)]['ar']), 'rc': None,
               'senala': None, 'seccion': 'empate', 'nota': 'sus letras empatan',
               'porque': 'Sus letras empatan entre dos elementos o más: no va a ninguna de las cuatro tablillas.'}
              for tr in E['empates']]
    cuenta = {e: sum(x['elemento'] == e for x in nsd) for e in DEL}
    relleno = [p for e, c in C.items() for p in mover(e, c['relleno'])]
    TABLILLAS[f'elementos{L}'] = {
        'lado': 2 * L, 'basmala': [], 'tablilla': grid, 'alfabeto': [[p, grid[p[0]][p[1]]] for p in relleno], 'sombra': relleno,
        'nombres': nsd, 'fuera': fuera, 'secciones': secciones, 'familias': FAMILIAS, 'grupos': grupos,
        'cuadrantes': CUADRANTES, 'colores_el': COLOR_EL, 'abjad': ABJAD, 'suma': SUMA, 'mitad': L,
        'etiquetas': {str(i): e for e, i in COLOR_EL.items()}, 'corto': f'Elementos {L} × {L}',
        'titulo': f'Las tablillas de los elementos, {L} × {L}',
        'sub': f'{len(nsd)} Nombres en cuatro tablillas mágicas de {L} × {L}: cada línea suma {SUMA}, y juntas, {2 * SUMA}',
        'vacia': 'Ningún Nombre pasa por ella: su letra la pone el relleno que hace mágicas las cuatro tablillas.',
        'intro': f'<p>Cuatro tablillas de {L} × {L}, una por elemento, mágicas con letras: cada fila, cada columna y las dos '
                 f'diagonales suman {SUMA}, el valor de la basmala, contando cada letra por su valor abŷad. Juntas forman una '
                 f'de {2 * L} × {2 * L} que suma {2 * SUMA}: arriba los cálidos, el aire y el fuego; abajo los fríos, el agua '
                 'y la tierra; los secos a la derecha, de modo que los contrarios quedan en diagonal. Cada Nombre va a la '
                 'tablilla del elemento que predomina en sus letras y se traza con las reglas 1 a 4; las casillas libres, '
                 'sombreadas, las llena el relleno que hace mágicas las cuatro.</p>'
                 f"<p class=\"datos\">Caben {len(nsd)}: " + ', '.join(f'{e} {cuenta[e]}' for e in DEL) +
                 f". No caben {len(fuera) - len(E['empates'])}, y {len(E['empates'])} no tienen elemento.</p>",
        'pie': CAMINO_PIE + 'son los otros sitios donde se leen en su tablilla. Cada camino lleva el color de su elemento. ' +
               OTRAS_PIE + 'En lugar de esa regla, el relleno hace mágicas las cuatro tablillas. Capítulo 8. ' + LETRAS_PIE}
assert len(E['empates']) == 52                                                        # capítulo 8

# ---- el reverso, el lado B (capítulos 16 y 17): la primera pasada de la regla 1, la lista en su orden, con las mismas
# reglas; y los que no caben en cada cara, solos. Sus lecturas, como las de la principal, con las cifras que comprueba
# verificar.py
RV = json.load(open(os.path.join(AQUI, '..', 'build', 'reverso.json'), encoding='utf-8'))
rns, rgrupos = caminos_de(RV['nombres'], RV['tablilla'])
assert sum(len(x['ecos']) for x in rns) == 298                                       # capítulo 16
rn = {x['tr']: x['n'] for x in rns}
rf = {x['tr']: i for i, x in enumerate(RV['fuera'])}
pasan_r = defaultdict(list)
for x in rns:
    for q in x['camino']:
        pasan_r[tuple(q)].append(x['n'])
anv = {x['tr']: x for x in nom}
iguales = [x['n'] for x in rns if x['tr'] in anv and x['camino'] == anv[x['tr']]['camino']]
sin_casilla = [x['n'] for x in rns if all(len(pasan_r[tuple(q)]) > 1 for q in x['camino'])]
alif_r = tuple(RV['alfabeto'][0][0])
vecinos = sorted({n for q, v in pasan_r.items() if max(abs(q[0] - alif_r[0]), abs(q[1] - alif_r[1])) == 1 for n in v})
allah = next(x for x in rns if x['tr'] == 'Allāh')
solo_b = [x['n'] for x in rns if x['tr'] not in anv]
trono = [rn[t] for t in ('al-Awwal', 'al-Ājir', 'al-Ẓāhir', 'al-Bāṭin')]
poder, garante = (17, 2), (11, 3)        # la 18·17 y la 12·16
assert (len(rns), len(iguales), len(sin_casilla), coord(alif_r), len(solo_b)) == (132, 8, 23, '16·19', 20)
assert (coord(poder), coord(garante)) == ('18·17', '12·16') and 'al-Ṣādiq' not in anv
assert pasan_r[alif] == [rn['al-Ḥayy']] and [x['tr'] for x in nom if list(alif_r) in x['camino']] == ['al-Māniʿ']
assert not allah['ecos'] and 'al-Ilāh al-Wāḥid' in rf
LECTURAS_R = [
    {'titulo': 'Lo que guarda el lado B', 'cap': 16,
     'texto': f'La primera pasada de la regla 1: la lista en su orden. Caben {len(rns)}, entre ellos los noventa y nueve de '
              '<i>Physicians</i>.',
     'items': [item('Los veinte que el lado A no tiene', solo_b, 'solo están en esta cara, y solos en '
                    '<a class="enlace" href="?t=veinte">su tablilla</a>'),
               item('Las cuatro esquinas del Trono', trono,
                    'en un cuadrado de 6 × 6, como solo 28 de veinte mil cuartetos al azar; en el lado A, dispersas'),
               item(f'{coord(poder)} · {RV["tablilla"][poder[0]][poder[1]]}', pasan_r[poder],
                    'el poder con el Veraz, <i>al-Ṣādiq</i>; en el lado A, la misma casilla reúne a cinco', list(poder)),
               item(f'{coord(garante)} · {RV["tablilla"][garante[0]][garante[1]]}', pasan_r[garante],
                    '<i>al-Kafīl</i>, el Garante, se traza entero sobre letras ya escritas; aquí se cruza con el Suficiente, '
                    'el Vigilante y el Defensor', list(garante))]},
    {'titulo': 'Las dos caras', 'cap': 16,
     'texto': f"El lado B tiene {len(rns)} Nombres; {sum(t in anv for t in rn)} están también en el lado A.",
     'items': [item('Iguales por las dos caras', iguales, 'las mismas casillas, en el mismo orden'),
               item('Sin casilla propia', sin_casilla, 'se trazan enteros sobre letras de otros; en el lado A, 43')]},
    {'titulo': 'Las parejas', 'cap': 17,
     'texto': 'El lado B tiene enteras las doce parejas de contrarios; en el lado A no caben los dos que dan.',
     'items': [item('<i>al-Ḍārr</i> · <i>al-Nāfiʿ</i>', [rn['al-Ḍārr'], rn['al-Nāfiʿ']],
                    '<i>Physicians</i> pide decirlos juntos; a 9 pasos'),
               item('<i>al-Māniʿ</i> · <i>al-Muʿṭī</i>', [rn['al-Māniʿ'], rn['al-Muʿṭī']],
                    'juntos estabilizan entre la fortificación y la apertura; a 5 pasos'),
               item('<i>Ḏū l-Ŷalāl</i> y <i>Ḏū l-Ŷalāl wa-l-Ikrām</i>', [rn['Ḏū l-Ŷalāl'], rn['Ḏū l-Ŷalāl wa-l-Ikrām']],
                    'la majestad se escribe sobre las ocho primeras letras del Nombre que la une a la honra; '
                    '<i>Ḏū l-Ikrām</i> no cabe en esta cara', fuera=[rf['Ḏū l-Ikrām']])]},
    {'titulo': 'Allāh', 'cap': 17,
     'texto': 'En el lado B tiene casillas propias y no se lee fuera de su camino.',
     'items': [item('<i>Allāh</i> y los que lo tocan', [allah['n']] + allah['toca'],
                    'en el lado A se escribe sobre las letras de <i>al-Ilāh al-Wāḥid</i>, que aquí no cabe',
                    fuera=[rf['al-Ilāh al-Wāḥid']])]},
    {'titulo': 'La alif de cada cara', 'cap': 17,
     'texto': 'Cada cara deja una casilla sin Nombre, y la regla 5 le da la alif.',
     'items': [item(f'{coord(alif_r)} · la casilla sin Nombre', vecinos,
                    'en el borde izquierdo; alrededor, sus vecinos. En el lado A es una <i>nūn</i> de <i>al-Māniʿ</i>', list(alif_r)),
               item(f'{coord(alif)} · la del lado A', [rn['al-Ḥayy']],
                    'aquí empieza <i>al-Ḥayy</i>, el Viviente; en el lado A es la <i>alif</i> sola de la primera casilla', list(alif))]},
]
TABLILLAS['lado-b'] = {
    'lado': RV['lado'], 'basmala': RV['basmala'], 'tablilla': RV['tablilla'], 'alfabeto': RV['alfabeto'],
    'nombres': rns, 'familias': FAMILIAS, 'grupos': rgrupos, 'clave': None, 'lecturas': LECTURAS_R,
    'fuera': [{k: x[k] for k in ('ar', 'tr', 'valor')} | {'rc': senala(x['valor']), 'senala': coord(senala(x['valor'])),
              'seccion': 'fuera', 'porque': 'Cuando le llega el turno, desde ninguna casilla encuentra un camino; está en el lado A.'}
             for x in RV['fuera']],
    'secciones': {'fuera': {'titulo': f"Los {len(RV['fuera'])} que no caben",
                            'aviso': 'Cuando les llega el turno, desde ninguna casilla encuentran un camino de vecinas libres o '
                                     'con su misma letra, y no se leen en el lado B ni por casualidad. Todos están en el '
                                     '<a class="enlace" href="?">lado A</a>, que los traza los primeros, y solos en '
                                     '<a class="enlace" href="?t=solos">su tablilla</a>. Junto a cada uno, la casilla que señala su valor.'}},
    'corto': 'Principal lado B', 'titulo': 'La tabla principal, lado B',
    'sub': f"La otra cara de la principal: la lista en su orden, {len(rns)} Nombres",
    'vacia': 'Ningún Nombre pasa por ella: su letra la pone la regla 5, con el alfabeto.',
    'intro': f"<p>La otra cara de la tabla principal, también de 19 × 19 y con las mismas reglas: es la primera pasada de la "
             f"regla 1, que traza la lista en su orden. Caben {len(rns)} Nombres, entre ellos los noventa y nueve de "
             f"<i>Physicians</i>, y no caben {len(RV['fuera'])}; el lado A los traza los primeros y los tiene todos. Entre las "
             'dos caras está la lista entera. Las dos se corresponden casilla a casilla. En el cuaderno, este lado es el reverso (capítulos 16 y 17).</p><p>También aquí sobra una sola '
             f"casilla, la {coord(alif_r)}, y la regla 5 le da la <i>alif</i>. El botón «Dar la vuelta» pasa a la otra cara "
             'con el Nombre que esté fijo.</p>',
    'pie': CAMINO_PIE + 'son los otros sitios donde se lee. Dos Nombres que comparten casilla nunca llevan el mismo color. '
           f"Los {len(RV['fuera'])} que no caben en el lado B están en el lado A. Capítulos 16 y 17. " + LETRAS_PIE}
# los que no caben en cada cara, solos, con su número en el cuaderno
SOLOS = [('veinte', 'Los 20', 'Los veinte solos', 'en el lado A', 'Capítulo 13.'),
         ('solos', 'Los 24', 'Los veinticuatro solos', 'en el lado B', 'Capítulo 16.')]
for clave, corto, titulo, donde, cap in SOLOS:
    S = RV[clave]
    sns, sgrupos = caminos_de(S['nombres'], S['tablilla'])
    TABLILLAS[clave] = {
        'lado': S['lado'], 'basmala': [], 'tablilla': S['tablilla'], 'alfabeto': [], 'sombra': S['vacias'],
        'nombres': sns, 'fuera': [], 'secciones': {}, 'familias': FAMILIAS, 'grupos': sgrupos, 'clave': None,
        'corto': corto, 'titulo': titulo,
        'sub': f"Los {len(sns)} que no caben {donde}, solos: {S['lado']} × {S['lado']} casillas, {S['cruces']} de ellas "
               f"compartidas y {len(S['vacias'])} vacías",
        'vacia': 'Ningún Nombre pasa por ella. En las otras tablillas no se aplica la regla 5: la casilla se queda vacía.',
        'intro': f"<p>Los {len(sns)} Nombres que no caben {donde} de la principal, sin los demás, trazados con las reglas 1 a 4 "
                 f"en la tablilla más pequeña en que caben todos: {S['lado']} × {S['lado']}, con {S['letras']} letras. Las "
                 "casillas que sobran, sombreadas, se quedan vacías.</p>",
        'pie': CAMINO_PIE + 'son los otros sitios donde se lee. ' + OTRAS_PIE + cap + ' ' + LETRAS_PIE}
assert sorted(x['tr'] for x in TABLILLAS['veinte']['nombres']) == sorted(x['tr'] for x in D['fuera'])
assert sorted(x['tr'] for x in TABLILLAS['solos']['nombres']) == sorted(x['tr'] for x in RV['fuera'])
assert [(RV[k]['lado'], len(RV[k]['vacias'])) for k in ('veinte', 'solos')] == [(9, 2), (13, 44)]    # capítulos 13 y 16

# ---- en examen, no está en la obra: la tablilla plena, los 156 en las 361 casillas sin que sobre ninguna, con las reglas
# 2 a 4 y otro orden de trazado, el que dio una búsqueda (investigacion/mejor_cuadrado/, plena.py escribe plena.json)
PLENA = os.path.join(AQUI, '..', 'investigacion', 'mejor_cuadrado', 'plena.json')
if os.path.exists(PLENA):
    P = json.load(open(PLENA, encoding='utf-8'))
    pmax = max(len(c['nombres']) for c in P['cruces'])
    # tantos colores como Nombres juntos en una casilla (al menos los cinco de siempre; tabla.js y estilo.css tienen siete)
    pns, pgrupos = caminos_de(P['nombres'], P['tablilla'], ncol=max(COLORES, pmax))
    pcas = {tuple(p) for x in pns for p in x['camino']}
    assert len(pns) == 156 and len(pcas) == P['lado'] ** 2 and not P['fuera'] and not P['alfabeto']
    TABLILLAS['plena'] = {
        'lado': P['lado'], 'basmala': P['basmala'], 'tablilla': P['tablilla'], 'alfabeto': [],
        'nombres': pns, 'fuera': [], 'secciones': {}, 'familias': FAMILIAS, 'grupos': pgrupos, 'clave': None,
        'corto': 'Plena · 156', 'titulo': 'La tablilla plena (en examen)',
        'sub': f"Los {len(pns)} Nombres en las {P['lado'] ** 2} casillas, sin que sobre ninguna: "
               f"{P['total_letras']} letras, {len(P['cruces'])} casillas compartidas",
        'vacia': 'Aquí no hay casillas vacías: por cada una pasa al menos un Nombre.',
        'intro': f"<p><b>En examen; todavía no está en el cuaderno.</b> La misma tablilla de 19 × 19, con la basmala "
                 f"alrededor y las mismas reglas 2 a 4 que la principal: cada Nombre parte de la casilla de su valor (o salta "
                 f"a la siguiente), va de vecina en vecina y cruza a otro donde la letra coincide. Solo cambia el orden en que "
                 f"se trazan, y la ortografía es la coherente: sin el artículo inicial, también en los compuestos (<i>Ilāh "
                 f"al-Wāḥid</i>, <i>Šadīd al-ʿAḏāb</i>…). Con este orden caben los {len(pns)}, sus {P['total_letras']} letras ocupan las "
                 f"{P['lado'] ** 2} casillas y no queda ninguna para la regla 5: no hace falta el alfabeto ni la <i>alif</i> "
                 f"sola.</p><p>{len(P['cruces'])} casillas son de dos Nombres o más (hasta {pmax}); {P['en_su_casilla']} "
                 f"Nombres parten de la casilla exacta de su valor (en el lado A, 46 de 136).</p><p>Hay miles de plenas "
                 f"posibles, y ningún orden que se diga en una frase (la lista, el alfabético, por largo, por valor…, con "
                 f"pasadas como las de la regla 1, ni cambiando el giro o el abjad) llega a ella: el orden lo da una búsqueda. "
                 f"Entre las plenas halladas, esta es la más fiel a la regla 2, la que más Nombres deja en la casilla que "
                 f"señala su valor y, luego, la que menos casillas les hace saltar ({P['saltos']} en total).</p>",
        'pie': CAMINO_PIE + 'son los otros sitios donde se lee. Dos Nombres que comparten casilla nunca llevan el mismo color. '
               'Reglas 2 a 4 de la principal, con otro orden de trazado; sin regla 5, porque no sobra ninguna casilla. '
               'En examen: no está en el cuaderno. ' + LETRAS_PIE}

# ---- en examen, no está en la obra: las siete planetarias plenas, cada una en su lado mínimo y sin casillas vacías, con el
# orden de trazado de una búsqueda y el reparto revisado (investigacion/mejor_cuadrado/planetas_plenas.py)
PPLENAS = os.path.join(AQUI, '..', 'investigacion', 'mejor_cuadrado', 'planetas_plenas.json')
PLENAS_P = []
if os.path.exists(PPLENAS):
    for t in json.load(open(PPLENAS, encoding='utf-8'))['tablillas']:
        L = t['lado']
        pmax = max(Counter(tuple(p) for x in t['nombres'] for p in x['camino']).values())
        ns, grupos = caminos_de(t['nombres'], t['tablilla'], ncol=max(COLORES, pmax))
        assert len({tuple(p) for x in ns for p in x['camino']}) == L * L and not t['vacias']
        ident = 'plena-' + t['id']
        PLENAS_P.append(ident)
        a = t['antes']
        de_, a_ = {'Sol': ('del Sol', 'al Sol'), 'Luna': ('de la Luna', 'a la Luna')}.get(t['nombre'], (f"de {t['nombre']}", f"a {t['nombre']}"))
        TABLILLAS[ident] = {
            'lado': L, 'basmala': [], 'tablilla': t['tablilla'], 'alfabeto': [], 'sombra': [],
            'nombres': ns, 'fuera': [], 'secciones': {}, 'familias': FAMILIAS, 'grupos': grupos, 'clave': None,
            'corto': f"{t['simbolo']} Plena", 'titulo': f"La tablilla plena {de_} (en examen)",
            'sub': f"{len(ns)} Nombres en las {L * L} casillas de {L} × {L}, sin que sobre ninguna: {t['letras']} letras, "
                   f"{t['cruces']} casillas compartidas",
            'vacia': 'Aquí no hay casillas vacías: por cada una pasa al menos un Nombre.',
            'intro': f"<p><b>En examen; todavía no está en el cuaderno.</b> Los {len(ns)} Nombres que <i>Nomina Dei</i> da "
                     f"{a_} en sus cuadros de síntesis"
                     + (", con <i>al-Qadīr</i>, que el Apéndice B trata en una sola entrada con <i>al-Qādir</i>"
                        if t['id'] == 'marte' else '') +
                     f", trazados con las reglas 2 a 4 de la principal y la ortografía coherente, en la tablilla más "
                     f"pequeña en que caben todos sin que quede ninguna casilla vacía: {L} × {L}. La de antes era de "
                     f"{a['lado']} × {a['lado']} y dejaba {a['vacias']} vacías.</p><p>Solo cambia el orden en que se "
                     f"trazan, que lo da una búsqueda: entre las plenas halladas, la que más Nombres deja en la casilla "
                     f"que señala su valor ({t['en_su_casilla']} de {len(ns)}) y, luego, la que menos casillas les hace "
                     f"saltar ({t['saltos']}).</p>",
            'pie': CAMINO_PIE + 'son los otros sitios donde se lee. Dos Nombres que comparten casilla nunca llevan el mismo '
                   'color. Reglas 2 a 4 de la principal, con otro orden de trazado; no sobra ninguna casilla. En examen: no '
                   'está en el cuaderno. ' + LETRAS_PIE}

# en la navegación, los dos lados de la principal juntos, con los que no caben en cada uno; luego las demás
PRIMERAS = ['principal', 'lado-b', 'veinte', 'solos'] + (['plena'] if 'plena' in TABLILLAS else []) + PLENAS_P
TABLILLAS = {k: TABLILLAS[k] for k in PRIMERAS + [k for k in TABLILLAS if k not in PRIMERAS]}
for ident, T in TABLILLAS.items():
    for x in T['nombres']:
        TEXTOS[x['tr']].setdefault('en', []).append([ident, 'n', x['n']])
    for i, x in enumerate(T['fuera']):
        if x['seccion'] != 'empate':
            TEXTOS[x['tr']].setdefault('en', []).append([ident, 'f', i])
SEPTENARIO = [t['id'] for t in SEPT]
assert all(sum(e[0] == 'principal' for e in v['en']) == 1 for v in TEXTOS.values())   # cada uno, una vez en la principal
assert all(sum(e[0] in SEPTENARIO for e in v['en']) == 1 for v in TEXTOS.values())    # y en una sola de las del capítulo 7
assert all(sum(e[0] == 'gran' for e in v['en']) == 1 for v in TEXTOS.values())       # y en la Gran Tabla
assert all(sum(e[0] == 'lado-b' for e in v['en']) == 1 for v in TEXTOS.values())     # y en el lado B (el reverso)

with open(os.path.join(AQUI, 'datos.js'), 'w', encoding='utf-8') as f:
    f.write('// Generado por generar.py a partir de ../build/tabula.json, ../build/septenario.json, ../datos/elementos.json '
            'y ../build/reverso.json: '
            'no se edita a mano.\n')
    f.write('const TABLILLAS = ' + json.dumps(TABLILLAS, ensure_ascii=False) + ';\n')
    f.write('const TEXTOS = ' + json.dumps(TEXTOS, ensure_ascii=False) + ';\n')
print(f'{len(nom)} Nombres en {COLORES} colores; contactos de vecindad del mismo color: {choques} de '
      f'{sum(w for w in peso.values() if w < 1000)}; {sum(len(s["items"]) for s in datos["lecturas"])} lecturas')
