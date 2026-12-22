# Prueba de la capa de las raíces (arte/tablilla.html?t=raices99, raices_capa.js) en Chrome sin cabeza: carga sin errores, dibuja las 196 letras, abre una raíz con ?r= y una
# casilla con ?c=, y lista las raíces en grupos plegables. Lo esperado sale de arte/raices_noventa.js (la tablilla de los 99).
#   python3 arte/prueba_raices.py
import json, os, re, sys, tempfile, subprocess, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prueba_datos import libre, abrir, AQUI


def datos():
    s = open(os.path.join(AQUI, 'raices_noventa.js'), encoding='utf-8').read()
    return json.loads(s[s.index('=') + 1:s.rindex(';')])


def main():
    R = datos()
    porR = {x['r']: x for x in R['raices']}
    L = R['lado']
    celda = lambda i: f'{i // L + 1}·{L - i % L}'
    por_celda = {}
    for x in R['raices']:
        for lec in x['lec']:
            for i in lec[:3]:
                por_celda.setdefault(celda(i), set()).add(x['r'])
    for x in R['mas']:   # las que se leen como se escriben o como palabra: sus casillas, vocales incluidas
        porR[x['r']] = x
        for lec in x['lec']:
            for i in lec[0]:
                por_celda.setdefault(celda(i), set()).add(x['r'])
    iniciales = {x['l'][0] for x in R['raices'] + R['mas']}
    casos = [('', None), ('?r=رحم', ('raiz', 'رحم')), ('?r=ربب', ('raiz', 'ربب')), ('?r=ذكر', ('raiz', 'ذكر')),
             ('?c=10·10', ('celda', '10·10')), ('?r=xyz', None)]
    puerto, fallos = libre(), []
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(puerto), '--bind', '127.0.0.1'], cwd=AQUI,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        time.sleep(1)
        with tempfile.TemporaryDirectory() as perfil:
            for q, que in casos:
                dom, errores = abrir(f'http://127.0.0.1:{puerto}/tablilla.html?t=raices99{q.replace("?", "&")}', perfil)
                letras = len(re.findall(r'<text[^>]*>[^<]</text>', dom.split('class="letras"', 1)[1].split('</g>', 1)[0]))
                lista_r = dom.split('id="listas-raices"', 1)[1] if 'id="listas-raices"' in dom else ''
                grupos = len(re.findall(r'<details name="raices"', lista_r))   # en acordeón, como las «Lecturas»
                # 5 grupos fijos (los de los Nombres, Sinai, las cien más frecuentes, como se escriben, como palabra) y uno por inicial
                bien = (not errores and letras == L * L and grupos == 5 + len(iniciales)
                        and 'id="solo-rectas"' in dom and 'Los términos clave de Sinai' in dom and 'Las cien más frecuentes' in dom)
                detalle = f'{letras} letras, {grupos} grupos'
                if que and que[0] == 'raiz':
                    x = porR[que[1]]
                    lecturas = len(re.findall(r'class="trazo-raiz[ "]', dom))
                    vocales = len(re.findall(r'class="vocal-raiz"', dom))
                    esperadas_v = sum(len(l[4]) for l in x['lec']) if 'm' in x else 0
                    bien = bien and lecturas == len(x['lec']) and vocales == esperadas_v and x['s'] in dom and 'id="ficha-raiz"' in dom
                    detalle += f', {vocales} vocales (esperadas {esperadas_v})'
                    detalle += f', {lecturas} lecturas resaltadas (esperadas {len(x["lec"])})'
                if que and que[0] == 'celda':
                    ficha_c = dom.split('class="ficha-raiz"', 1)[1].split('</article>', 1)[0] if 'class="ficha-raiz"' in dom else ''
                    n = len(re.findall(r'class="fila-raiz[ "]', ficha_c))   # las raíces de la casilla, una por fila, en su ficha
                    bien = bien and n == len(por_celda.get(que[1], ()))
                    detalle += f', {n} raíces en la casilla (esperadas {len(por_celda.get(que[1], ()))})'
                if q == '?r=xyz':   # una raíz que no se lee: lo dice
                    bien = bien and 'id="ficha-vacia"' in dom
                    detalle += ', avisa que no se lee' if 'id="ficha-vacia"' in dom else ', NO avisa'
                print(f"{'ok ' if bien else 'MAL'} tablilla.html?t=raices{q}: {detalle}, errores {errores[:2]}")
                if not bien:
                    fallos.append(q)
    finally:
        srv.terminate()
    print('todo bien' if not fallos else f'fallan: {fallos}')
    return not fallos


if __name__ == '__main__':
    sys.exit(0 if main() else 1)
