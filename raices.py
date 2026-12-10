# La capa de raíces (arte/raices.html): las raíces coránicas de tres letras que se leen en la tablilla principal, cada
# lectura un camino de tres casillas vecinas distintas, con los Nombres que pasan por cada casilla. Lee
# datos/raices_coranicas.json (fase 1, de investigacion/raices_coranicas/exportar.py) y build/tabula.json; lo comprueba
# y escribe arte/raices.js. Se rehace después de tabula.py:  python3 arte/raices.py
import json, os, random
from collections import defaultdict

AQUI = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(AQUI, '..', 'datos', 'raices_coranicas.json'), encoding='utf-8'))['raices']
T = json.load(open(os.path.join(AQUI, '..', 'build', 'tabula.json'), encoding='utf-8'))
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
                       'lec': lec})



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


random.seed(19)
letras = [c for f in G for c in f]
azar = []
for _ in range(200):
    random.shuffle(letras)
    azar.append(leibles([letras[i * L:(i + 1) * L] for i in range(L)]))
testigo = {'n': 200, 'media': round(sum(azar) / len(azar)), 'min': min(azar), 'max': max(azar),
           'mayores': sum(a >= len(raices) for a in azar)}

# las comprobaciones (las cifras de la fase 2, medir.txt, y el testigo de estimar.txt)
todas = [l for x in raices for l in x['lec']]
assert len(raices) == 912, len(raices)
assert sum(l[3] == 'd' for l in todas) == 410 and sum(l[3] == 'e' for l in todas) == 2058
assert sum(l[4] for l in todas if l[3] == 'd') == 45 and sum(l[4] for l in todas if l[3] == 'e') == 310
for x in raices:
    for i1, i2, i3, *_ in x['lec']:
        assert ''.join(G[i // L][i % L] for i in (i1, i2, i3)) == x['l'], x['r']
        assert len({i1, i2, i3}) == 3 and all(max(abs(a // L - b // L), abs(a % L - b % L)) == 1 for a, b in ((i1, i2), (i2, i3)))
assert sum(any(l[3] == 'd' for l in x['lec']) for x in raices) == 912 - 638
assert leibles(G) == 912 and (testigo['media'], testigo['mayores']) == (836, 2), testigo

with open(os.path.join(AQUI, 'raices.js'), 'w', encoding='utf-8') as f:
    f.write('const RAICES = ' + json.dumps({'lado': L, 'tablilla': G, 'raices': raices, 'total': len(R), 'testigo': testigo,
                                            'veces_total': sum(x['veces'] for x in R)},
                                           ensure_ascii=False, separators=(',', ':')) + ';\n')
print(f'{len(raices)} raíces se leen (de {len(R)}), {len(todas)} lecturas; '
      f'{os.path.getsize(os.path.join(AQUI, "raices.js")) // 1024} KB')
