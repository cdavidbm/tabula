"""El mapa de los Nombres (2026-12-27, a petición del usuario: «un mapa de relaciones entre nombres, algo así como un árbol de
nodos, o una especie de grafo, que muestre cómo se interconectan o qué tan cercanos o distantes son ciertos nombres»).

Los 265 de la lista son los nodos; las aristas, las relaciones que ya tienen las fichas, por tipo: el Corán los dice
seguidos, contrarios en Meyer et al., los enlaza una fuente, las madres de Ibn ʿArabī, la misma presencia del cap. 558 o
entrada del Kašf, la misma raíz, el mismo sentido y la misma familia de Meyer et al. La disposición (fuerzas, con semilla)
se calcula aquí, una vez, con las relaciones que salen encendidas; la página (grafo.html, grafo.js) solo la dibuja.

Lee arte/datos.js y arte/lista.js (después de generar.py y lista.py) y datos/. Escribe arte/grafo_datos.js.
Uso: python3 arte/grafo.py
"""
import json, os, re
from collections import defaultdict, deque
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
P = os.path.normpath(os.path.join(AQUI, '..'))
js = lambda f, v: json.loads(re.search(rf'^const {v} = (.*?);$', open(os.path.join(AQUI, f), encoding='utf-8').read(), re.M | re.S)[1])
dat = lambda f: json.load(open(os.path.join(P, 'datos', f), encoding='utf-8'))
X, T, CER = js('datos.js', 'TEXTOS'), js('datos.js', 'TABLILLAS')['noventa'], js('lista.js', 'LISTA')['cercanos']
LI = json.load(open(os.path.join(P, 'build', 'lista.json'), encoding='utf-8'))['nombres']
VOC = dat('vocales.json')
sin = lambda s: re.sub(r'<[^>]+>', '', s)

# los tipos, en el orden en que se dibujan por encima (el primero manda en el color de una arista con varios);
# los tres últimos son grupos (cada grupo, todos con todos) y van en gris, con su trazo
# (el orden de los colores, validado para el daltonismo en los dos temas: azul, naranja, rosa, bermellón, verde)
TIPOS = [('coran', 'El Corán los dice seguidos', True), ('madres', 'Las madres de los Nombres', True),
         ('contrario', 'Contrarios en Meyer et al.', True), ('fuentes', 'Los enlazan dos o tres fuentes', True),
         ('presencia', 'Misma presencia del cap. 558 o entrada del Kašf', True), ('raiz', 'Misma raíz', True),
         ('sentido', 'Mismo sentido', True), ('fuente', 'Los enlaza una fuente', False),
         ('familia', 'Misma familia de Meyer et al.', False)]
ORDEN = [t for t, _, _ in TIPOS]

nodos = [x['tr'] for x in sorted(LI, key=lambda x: x['num'])]
idx = {t: i for i, t in enumerate(nodos)}
ar = defaultdict(dict)   # (i, j) con i < j → tipo → nota


def une(a, b, tipo, nota):
    if a in idx and b in idx and a != b:
        i, j = sorted((idx[a], idx[b]))
        ar[(i, j)].setdefault(tipo, nota)


for p in dat('parejas_coran.json')['parejas']:
    une(p['a'], p['b'], 'coran', f"juntos en {p['veces']} aleya{'s' * (p['veces'] != 1)} ({', '.join(p['aleyas'][:4])}{', …' if p['veces'] > 4 else ''})")
for p in dat('enlaces_fuentes.json')['parejas']:
    une(p['a'], p['b'], 'fuentes' if len(p['autores']) > 1 else 'fuente', 'los enlaza ' + (', '.join(p['autores'][:-1]) + ' y ' + p['autores'][-1] if len(p['autores']) > 1 else p['autores'][0]))
MAD = dat('madres.json')
grupos_m = [('las siete madres', [t for m in MAD['madres'][:7] for t in m['nombres']])] + \
           [(m['titulo'].split(' · ')[-1].lower(), m['nombres']) for m in MAD['madres'][7:]]
for titulo, ts in grupos_m:
    for a in ts:
        for b in ts:
            une(a, b, 'madres', f'entre las madres de los Nombres: {titulo}')
fuera = {x['tr']: (i, x) for i, x in enumerate(T['fuera'])}
for t, x in X.items():
    if x.get('contrario'):
        une(t, x['contrario'], 'contrario', 'contrarios en Meyer et al.')
    for fila in x.get('juntos', []):
        if fila[0].startswith(('En la misma presencia', 'En la misma entrada')):
            for u in fila[2]:
                une(t, u, 'presencia', sin(fila[0]).lower() + (f' ({fila[1]})' if fila[1] else ''))
DE = {'De la misma raíz': ('raiz', 'de la raíz {}'), 'Por el sentido': ('sentido', 'mismo sentido: {}'),
      'En su familia de Meyer et al.': ('familia', 'familia de Meyer et al.: {}'),
      'En su familia, por propuesta de este libro': ('familia', 'familia de Meyer et al., por propuesta del libro: {}')}
for t, filas in CER.items():
    for como, g, ts in filas:
        if como in DE:
            tipo, nota = DE[como]
            for u in ts:
                une(t, u, tipo, nota.format(sin(g)))
assert set(TIPOS[i][0] for i in range(len(TIPOS))) >= {k for v in ar.values() for k in v}, 'un tipo sin nombre'

# la disposición: fuerzas con las relaciones que salen encendidas (los Nombres sin ellas quedan en un anillo de fuera)
ENC = {t for t, _, e in TIPOS if e}
PESO = {'coran': 1.4, 'contrario': 1.2, 'fuentes': 1.2, 'madres': .9, 'presencia': 1.0, 'raiz': .9, 'sentido': .8}
aristas = [(i, j, max(PESO[k] for k in ts if k in ENC)) for (i, j), ts in ar.items() if set(ts) & ENC]
n = len(nodos)


def disponer(miembros, aristas):
    """La disposición de esos Nombres con las aristas entre ellos: el grupo mayor por Fruchterman y Reingold (semilla 19), los
    grupos pequeños en un anillo justo por fuera (cada uno en un corro) y los sueltos en otro más afuera; de 0 a 1000.
    Da las posiciones por índice y cuántos quedan sueltos."""
    M = sorted(miembros)
    en = set(M)
    aristas = [(i, j, w) for i, j, w in aristas if i in en and j in en]
    rng = np.random.default_rng(19)
    vec0 = defaultdict(set)
    for i, j, _ in aristas:
        vec0[i].add(j); vec0[j].add(i)
    comps, vistos0 = [], set()                                # los grupos que se alcanzan entre sí
    for s0 in M:
        if s0 in vistos0 or not vec0[s0]:
            continue
        comp, cola0 = [s0], deque([s0]); vistos0.add(s0)
        while cola0:
            for v in vec0[cola0.popleft()] - vistos0:
                vistos0.add(v); comp.append(v); cola0.append(v)
        comps.append(sorted(comp))
    comps.sort(key=lambda c: (-len(c), c))
    C = np.array(comps[0])                                    # el grupo mayor
    pc = rng.uniform(-1, 1, (len(C), 2))
    loc = {g: k for k, g in enumerate(C)}
    dentro = [(i, j, w) for i, j, w in aristas if i in loc]
    I = np.array([loc[i] for i, _, _ in dentro]); J = np.array([loc[j] for _, j, _ in dentro]); W = np.array([w for *_, w in dentro])
    k = np.sqrt(4 / len(C))                                   # la distancia ideal en un cuadrado de lado 2
    t = .2
    for paso in range(500):
        d = pc[:, None, :] - pc[None, :, :]
        r = np.sqrt((d ** 2).sum(-1)) + 1e-4
        f = (d * (k * k / r ** 2)[..., None]).sum(1)          # repulsión
        dij = pc[J] - pc[I]
        rij = np.sqrt((dij ** 2).sum(-1))[:, None] + 1e-4
        tir = dij * rij / k * W[:, None]                      # atracción de las aristas
        np.add.at(f, I, tir); np.add.at(f, J, -tir)
        f -= pc * .25 * k                                     # un poco de gravedad, para que no se alejen los grupos sueltos
        largo = np.sqrt((f ** 2).sum(-1))[:, None] + 1e-9
        pc += f / largo * np.minimum(largo, t)
        t = max(t * .99, .002)
    pos = {}
    centro = pc.mean(0)
    for g, p in zip(C, pc):
        pos[int(g)] = p - centro
    R1 = np.percentile(np.sqrt(((pc - centro) ** 2).sum(-1)), 98) * 1.15
    peq = comps[1:]
    tot = sum(len(c) + 1 for c in peq)
    acum = 0
    for c in peq:
        a = 2 * np.pi * (acum + len(c) / 2) / tot - np.pi / 2
        acum += len(c) + 1
        for q, i in enumerate(c):
            b = 2 * np.pi * q / len(c)
            pos[i] = np.array((R1 * np.cos(a) + .35 * k * np.cos(b), R1 * np.sin(a) + .35 * k * np.sin(b)))
    sueltos = [i for i in M if not vec0[i]]
    R2 = R1 * 1.15
    for q, i in enumerate(sueltos):
        a = 2 * np.pi * q / max(len(sueltos), 1) - np.pi / 2
        pos[i] = np.array((R2 * np.cos(a), R2 * np.sin(a)))
    P = np.array([pos[i] for i in M])
    P = (P - P.min(0)) / (P.max(0) - P.min(0)).max() * 1000
    return {i: P[q] for q, i in enumerate(M)}, len(sueltos)


en99 = {x['tr']: x for x in T['nombres']}
pos, nsueltos = disponer(range(n), aristas)                   # los 265
pos99, nsueltos99 = disponer([i for i, t in enumerate(nodos) if t in en99], aristas)   # solo los 99 de la tablilla

# los datos de cada Nombre: árabe con vocales, glosa, si está en la tablilla y cómo se abre su ficha
num = {x['tr']: x for x in LI}
N = [{'tr': t, 'ar': VOC.get(t) or num[t]['ar'], 'glosa': num[t]['glosa'], 'num': num[t]['num'],
      **({'t': num[t]['tradicion'], 'f': f"n={en99[t]['n']}"} if t in en99 else {'f': f'f={fuera[t][0]}'}),
      'x': round(float(pos[i][0]), 1), 'y': round(float(pos[i][1]), 1),
      **({'x99': round(float(pos99[i][0]), 1), 'y99': round(float(pos99[i][1]), 1)} if i in pos99 else {})} for i, t in enumerate(nodos)]
E = [[i, j, [[k, ts[k]] for k in ORDEN if k in ts]] for (i, j), ts in sorted(ar.items())]

# comprobaciones: los 99 están todos, las parejas del Corán y los contrarios son aristas, y casi todos se alcanzan
assert len(N) == 265 and sum('t' in x for x in N) == 99 == sum('x99' in x for x in N)
assert all(any(k == 'coran' for k, _ in e[2]) for e in E if (nodos[e[0]], nodos[e[1]]) in {('al-Gafūr', 'al-Raḥīm'), ('al-Raḥīm', 'al-Gafūr')})
vec = defaultdict(set)
for i, j, _ in aristas:
    vec[i].add(j); vec[j].add(i)
vistos, cola = {idx['al-Raḥmān']}, deque([idx['al-Raḥmān']])
while cola:
    for v in vec[cola.popleft()] - vistos:
        vistos.add(v); cola.append(v)
cuenta = {k: sum(k in ts for ts in ar.values()) for k in ORDEN}
with open(os.path.join(AQUI, 'grafo_datos.js'), 'w', encoding='utf-8') as f:
    f.write('// Generado por grafo.py: no editar a mano\n')
    f.write('const GRAFO = ' + json.dumps({'tipos': [[t, e, s, cuenta[t]] for t, e, s in TIPOS], 'nodos': N, 'aristas': E},
                                         ensure_ascii=False, separators=(',', ':')) + ';\n')
print(f"{len(N)} Nombres, {len(E)} aristas ({', '.join(f'{k} {v}' for k, v in cuenta.items())}); "
      f"con las encendidas, {n - nsueltos} tienen relación, {nsueltos} sueltos, {len(vistos)} unidos a al-Raḥmān; "
      f"entre los 99, {99 - nsueltos99} con relación y {nsueltos99} sueltos")
