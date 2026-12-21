# La capa de raíces (arte/raices.html): las raíces coránicas de tres letras que se leen en la tablilla principal, cada
# lectura un camino de tres casillas vecinas distintas, con los Nombres que pasan por cada casilla. Solo cuentan las 361
# letras de dentro (la basmala de la orla es adorno). Tres maneras de leer, cada raíz en la primera en que se lee
# (investigacion/raices_capa/ las mide todas):
#   0 letra a letra   sus tres letras, tal cual, en tres casillas vecinas (raices: 912)
#   1 como se escribe como escriben los Nombres: la letra doble, con una sola (ربب → ر ب, como al-Rabb); la hamza, en
#                     cualquier soporte (ا و ي); la débil (و, ي), como ا, و o ي (جوب → جيب, como al-Muŷīb)
#   2 como palabra    lo mismo, con a lo sumo una vocal larga (ا و ي) entre dos radicales, y dos en toda la palabra
#                     (رحيم, غفور, كاتب)
# Lee
# datos/raices_coranicas.json (fase 1, de investigacion/raices_coranicas/exportar.py) y build/tabula.json; lo comprueba
# y escribe arte/raices.js. Se rehace después de tabula.py:  python3 arte/raices.py
# Con «noventa» (python3 arte/raices.py noventa) hace lo mismo con la de los 99 (build/noventa.json; la orla de las
# letras solares y lunares tampoco cuenta) y escribe arte/raices_noventa.js; raices.js no cambia.
import itertools, json, os, random, sys
from multiprocessing import Pool
from collections import defaultdict

AQUI = os.path.dirname(os.path.abspath(__file__))
NOVENTA = sys.argv[1:] == ['noventa']
R = json.load(open(os.path.join(AQUI, '..', 'datos', 'raices_coranicas.json'), encoding='utf-8'))['raices']
T = json.load(open(os.path.join(AQUI, '..', 'build', 'noventa.json' if NOVENTA else 'tabula.json'), encoding='utf-8'))
G, L = T['tablilla'], T['lado']
V = [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1) if (a, b) != (0, 0)]
pasan = defaultdict(set)
for x in T['nombres']:
    for r, c in x['camino']:
        pasan[r * L + c].add(x['n'])


def lecturas(t):
    """[[i1, i2, i3, 'd' (dentro de un Nombre) | 'e' (entre Nombres), recta (0/1), [Nombres de cada casilla]]]."""
    out = []
    for i1 in range(L * L):
        r, c = divmod(i1, L)
        if G[r][c] != t[0]:
            continue
        for a, b in V:
            r2, c2 = r + a, c + b
            if not (0 <= r2 < L and 0 <= c2 < L) or G[r2][c2] != t[1]:
                continue
            for a2, b2 in V:
                r3, c3 = r2 + a2, c2 + b2
                if 0 <= r3 < L and 0 <= c3 < L and (r3, c3) != (r, c) and G[r3][c3] == t[2]:
                    i2, i3 = r2 * L + c2, r3 * L + c3
                    tipo = 'd' if pasan[i1] & pasan[i2] & pasan[i3] else 'e'
                    out.append([i1, i2, i3, tipo, int((a, b) == (a2, b2)), [sorted(pasan[i]) for i in (i1, i2, i3)]])
    return out


raices = []
for x in R:
    lec = lecturas(x['letras'])
    if lec:
        raices.append({'r': x['raiz'], 'l': x['letras'], 'v': x['veces'], 'suras': x['suras'], 's': x['sentido'],
                       'e': x['explicacion'], 'lemas': [[m['ar'], m['glosa'], m['veces']] for m in x['lemas'][:3]],
                       'k': int(bool(x['sinai'])), 'lec': lec})   # k: tiene términos clave de Sinai



def leibles(g):
    """Cuántas de las raíces se leen en una tablilla g (lista de filas), por caminos de tres casillas vecinas."""
    triples = set()
    for r in range(L):
        for c in range(L):
            for a, b in V:
                r2, c2 = r + a, c + b
                if 0 <= r2 < L and 0 <= c2 < L:
                    for a2, b2 in V:
                        r3, c3 = r2 + a2, c2 + b2
                        if 0 <= r3 < L and 0 <= c3 < L and (r3, c3) != (r, c):
                            triples.add(g[r][c] + g[r2][c2] + g[r3][c3])
    return sum(x['letras'] in triples for x in R)


# ---- las maneras 1 y 2: las raíces que no se leen letra a letra
MATRES = set('اوي')


def variantes(x):
    """Las grafías de la raíz x como las escriben los Nombres: de tres letras (la hamza y la débil, como ا, و o ي) y, si
    lleva una letra doble seguida, de dos (con una sola)."""
    eq = lambda ch: ['ا', 'و', 'ي'] if ch in 'أإآؤئءوي' else [ch]
    rad = x['raiz']
    tres = {''.join(t) for t in itertools.product(*(eq(c) for c in rad))}
    dos = set()
    if rad[0] == rad[1]:
        dos |= {a + b for a in eq(rad[0]) for b in eq(rad[2])}
    if rad[1] == rad[2]:
        dos |= {a + b for a in eq(rad[0]) for b in eq(rad[1])}
    return sorted(tres | dos)


def caminos(g, obj, kmax):
    """Todos los caminos de casillas vecinas distintas de g que leen las letras de obj, con hasta kmax vocales largas
    (ا و ي) entre dos radicales seguidas y no más de dos en total: [(casillas, posiciones de las vocales)]."""
    out = []

    def dfs(cam, voc, i, hueco):
        if i == len(obj):
            out.append((list(cam), list(voc)))
            return
        r, c = cam[-1]
        for a, b in V:
            q = (r + a, c + b)
            if not (0 <= q[0] < L and 0 <= q[1] < L) or q in cam:
                continue
            l = g[q[0]][q[1]]
            if l == obj[i]:
                dfs(cam + [q], voc, i + 1, 0)
            if hueco < kmax and len(voc) < 2 and l in MATRES:
                dfs(cam + [q], voc + [len(cam)], i, hueco + 1)
    for r in range(L):
        for c in range(L):
            if g[r][c] == obj[0]:
                dfs([(r, c)], [], 1, 0)
    return out


def lectura(cam, voc):
    """[casillas, 'd' | 'e', recta (0/1), [Nombres de cada casilla], posiciones de las vocales]: 'd' si todas las casillas
    son del camino de un mismo Nombre; recta, si son tres o más en línea."""
    ix = [r * L + c for r, c in cam]
    tipo = 'd' if set.intersection(*(pasan[i] for i in ix)) else 'e'
    pasos = {(b[0] - a[0], b[1] - a[1]) for a, b in zip(cam, cam[1:])}
    return [ix, tipo, int(len(cam) >= 3 and len(pasos) == 1), [sorted(pasan[i]) for i in ix], voc]


leidas0 = {x['r'] for x in raices}
mas = []
for x in R:
    if x['raiz'] in leidas0:
        continue
    for m, kmax in ((1, 0), (2, 1)):
        cams = [c for v in variantes(x) for c in caminos(G, v, kmax) if m == 1 or c[1]]
        if cams:
            mas.append({'r': x['raiz'], 'l': x['letras'], 'v': x['veces'], 'suras': x['suras'], 's': x['sentido'],
                        'e': x['explicacion'], 'lemas': [[m_['ar'], m_['glosa'], m_['veces']] for m_ in x['lemas'][:3]],
                        'm': m, 'k': int(bool(x['sinai'])), 'lec': [lectura(*c) for c in cams]})
            break


def por_manera(g):
    """Cuántas raíces se leen en g letra a letra, hasta como se escribe y hasta como palabra (acumulado): con conjuntos
    de cadenas, sin enumerar caminos (lo mismo que caminos(), más deprisa; se comprueba abajo con la real)."""
    vec = {(r, c): [(r + a, c + b) for a, b in V if 0 <= r + a < L and 0 <= c + b < L] for r in range(L) for c in range(L)}
    letra = lambda p: g[p[0]][p[1]]
    c2, c3 = set(), set()
    for p, vs in vec.items():
        for q in vs:
            c2.add(letra(p) + letra(q))
            for t in vec[q]:
                if t != p:
                    c3.add(letra(p) + letra(q) + letra(t))
    salto = {}                         # p → [(q, la vocal en medio, o None)]
    for p, vs in vec.items():
        salto[p] = [(q, None) for q in vs] + [(t, q) for q in vs if letra(q) in MATRES for t in vec[q] if t != p]
    p2, p3 = set(), set()
    for p in vec:
        for q, v1 in salto[p]:
            if v1:
                p2.add(letra(p) + letra(q))
            for t, v2 in salto[q]:
                if (v1 or v2) and t != p and t != v1 and v2 not in (p, v1):
                    p3.add(letra(p) + letra(q) + letra(t))
    cuenta = [0, 0, 0]
    for x in R:
        vs = variantes(x)
        if x['letras'] in c3: m = 0
        elif any(v in (c3 if len(v) == 3 else c2) for v in vs): m = 1
        elif any(v in (p3 if len(v) == 3 else p2) for v in vs): m = 2
        else: continue
        for k in range(m, 3):
            cuenta[k] += 1
    return cuenta


random.seed(19)
letras = [c for f in G for c in f]
barajadas = []
for _ in range(200):
    random.shuffle(letras)
    barajadas.append([letras[i * L:(i + 1) * L] for i in range(L)])
with Pool() as pool:
    maneras = pool.map(por_manera, barajadas)
azar = [m[0] for m in maneras]
testigo = {'n': 200, 'media': round(sum(azar) / len(azar)), 'min': min(azar), 'max': max(azar),
           'mayores': sum(a >= len(raices) for a in azar)}
real = por_manera(G)
testigo_maneras = [{'real': real[k], 'media': round(sum(m[k] for m in maneras) / 200, 1), 'max': max(m[k] for m in maneras),
                    'mayores': sum(m[k] >= real[k] for m in maneras)} for k in range(3)]

# las comprobaciones (las cifras de la fase 2, medir.txt, y el testigo de estimar.txt)
todas = [l for x in raices for l in x['lec']]
for x in raices:
    for i1, i2, i3, *_ in x['lec']:
        assert ''.join(G[i // L][i % L] for i in (i1, i2, i3)) == x['l'], x['r']
        assert len({i1, i2, i3}) == 3 and all(max(abs(a // L - b // L), abs(a % L - b % L)) == 1 for a, b in ((i1, i2), (i2, i3)))
assert leibles(G) == len(raices) and real == [len(raices), len(raices) + sum(x['m'] == 1 for x in mas), len(raices) + len(mas)], real
# las cifras de cada tablilla (las del libro; si cambian, cambia el cap. 17 y su comprobación en verificar.py)
CIFRAS = {'noventa': (698, 242, 1122, 21, 170, 180, (597, 0), [698, 900, 1310], [(597.3, 694, 0), (814.8, 896, 0), (1117.3, 1250, 0)]),
          'principal': (948, 453, 2081, 54, 304, 296, (843, 0), [948, 1132, 1433], [(843.0, 929, 0), (1051.4, 1135, 1), (1337.2, 1402, 0)])}
assert (len(raices), sum(l[3] == 'd' for l in todas), sum(l[3] == 'e' for l in todas), sum(l[4] for l in todas if l[3] == 'd'),
        sum(l[4] for l in todas if l[3] == 'e'), sum(any(l[3] == 'd' for l in x['lec']) for x in raices),
        (testigo['media'], testigo['mayores']), real, [(t['media'], t['max'], t['mayores']) for t in testigo_maneras]) \
    == CIFRAS['noventa' if NOVENTA else 'principal'], (len(raices), testigo, real, testigo_maneras)
for x in mas:
    vs = variantes(next(y for y in R if y['raiz'] == x['r']))
    for ix, tipo, recta, ns, voc in x['lec']:
        cam = [divmod(i, L) for i in ix]
        assert len(set(ix)) == len(ix) and all(max(abs(a[0] - b[0]), abs(a[1] - b[1])) == 1 for a, b in zip(cam, cam[1:]))
        assert (x['m'] == 1) == (not voc) and all(G[cam[k][0]][cam[k][1]] in MATRES for k in voc)
        assert ''.join(G[r][c] for k, (r, c) in enumerate(cam) if k not in voc) in vs, x['r']

SALIDA = os.path.join(AQUI, 'raices_noventa.js' if NOVENTA else 'raices.js')
with open(SALIDA, 'w', encoding='utf-8') as f:
    f.write('const RAICES = ' + json.dumps({'lado': L, 'tablilla': G, 'raices': raices, 'mas': mas, 'total': len(R),
                                            'testigo': testigo, 'testigo_maneras': testigo_maneras,
                                            'veces_total': sum(x['veces'] for x in R),
                                            'cien': [x['raiz'] for x in sorted(R, key=lambda x: -x['veces'])[:100]]},   # las cien más frecuentes
                                           ensure_ascii=False, separators=(',', ':')) + ';\n')
print('por manera (acumulado), real · barajadas:', testigo_maneras)
print(f'{len(raices)} raíces se leen letra a letra, {sum(x["m"] == 1 for x in mas)} más como se escriben y '
      f'{sum(x["m"] == 2 for x in mas)} como palabra (de {len(R)}); {len(todas)} + {sum(len(x["lec"]) for x in mas)} lecturas; '
      f'{os.path.getsize(SALIDA) // 1024} KB')
