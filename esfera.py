"""La esfera de los Nombres (2027-01-01, a petición del usuario: «que esa superficie esférica sirviera como base para la
"tablilla" (esférica) para los 265 nombres [270 desde el mismo día], que fueran sigilos que se forman sobre una superficie esférica»; «pieza aparte
para la web, igual que el mapa»).

Lee datos/esfera.json (el camino de cada Nombre, que dio la búsqueda de investigacion/esfera/rigor.py), arte/grafo_datos.js
(los Nombres, con sus vocales y la dirección de su ficha) y datos/mansiones.json. Comprueba otra vez todo lo que la esfera
promete y escribe arte/esfera_datos.js.   Uso: python3 arte/esfera.py (después de grafo.py)
"""
import json, os, re, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
P = os.path.normpath(os.path.join(AQUI, '..'))
sys.path[:0] = [os.path.join(P, 'investigacion', 'esfera'), os.path.join(P, 'scripts')]
from rigor import NS, CONTRA, FIJOS, M, comprobar, exacto   # noqa: E402

dat = lambda f: json.load(open(os.path.join(P, 'datos', f), encoding='utf-8'))
nodos = {x['tr']: x for x in json.loads(re.search(r'^const GRAFO = (.*);$', open(os.path.join(AQUI, 'grafo_datos.js'), encoding='utf-8').read(), re.M)[1])['nodos']}
cam = dat('esfera.json')['caminos']
assert set(cam) == {x['tr'] for x in NS} == set(nodos)
caminos = [cam[x['tr']] for x in NS]
cuentas = comprobar(caminos)
for x, c in zip(NS, caminos):
    assert x['tr'] not in FIJOS or c[0] == exacto(x)[1] * M + exacto(x)[0], (x['tr'], 'fuera de su nodo')
letra = {v: l for x, c in zip(NS, caminos) for v, l in zip(c, x['letras'])}
nombres = []
for i, (x, c) in enumerate(zip(NS, caminos)):
    y, p = nodos[x['tr']], exacto(x)[1]
    nombres.append({k: y[k] for k in ('tr', 'ar', 'glosa', 'num', 'f')} | {'t': y.get('t'), 'valor': x['valor'], 'c': c,
                   'sube': (p - c[0] // M) % M, 'contra': CONTRA.get(i)})
mans = dat('mansiones.json')
mans = mans if isinstance(mans, list) else next(v for v in mans.values() if isinstance(v, list))
sale = {'letras': ''.join(letra[v] for v in range(M * M + 2)), 'nombres': nombres, 'mansiones': [m['tr'] for m in mans], 'cuentas': cuentas}
with open(os.path.join(AQUI, 'esfera_datos.js'), 'w', encoding='utf-8') as f:
    f.write('// Generado por esfera.py: no editar a mano\nconst ESFERA = ' + json.dumps(sale, ensure_ascii=False, separators=(',', ':')) + ';\n')
print(cuentas, os.path.getsize(os.path.join(AQUI, 'esfera_datos.js')) // 1024, 'KB')
