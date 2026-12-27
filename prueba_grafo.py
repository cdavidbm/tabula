# Prueba de arte/grafo.html (el mapa de los Nombres) en Chrome sin cabeza: dibuja los 265, abre un Nombre con sus relaciones
# y la cuenta de distancias, halla un camino de dos pasos y dice cuando no lo hay; sin errores de consola. La portada del
# libro lleva el botón. Uso: python3 arte/prueba_grafo.py
import os, re, subprocess, sys, tempfile, time
from prueba_datos import abrir, libre

AQUI = os.path.dirname(os.path.abspath(__file__))


def main():
    puerto = libre()
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(puerto), '--bind', '127.0.0.1'], cwd=AQUI,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    fallos = []
    try:
        time.sleep(.8)
        url = f'http://127.0.0.1:{puerto}/grafo.html'
        with tempfile.TemporaryDirectory() as perfil:
            casos = {
                '?a=al-Ḥayy': [r'<h2>al-Ḥayy</h2>', r'al-Qayyūm</button> <span class="nota">— juntos en 3 aleyas', r'Qué tan lejos quedan los demás',
                               r'data-d="0"'],
                '?a=al-Gafūr&b=al-Muntaqim': [r'<h2>De al-Gafūr a al-Muntaqim</h2><p>Dos pasos\.', r'class="n[^"]*paso'],
                '?a=al-Gafūr&b=Dayyān': [r'No hay camino entre los dos'],
            }
            for q, pide in casos.items():
                dom, errores = abrir(url + q, perfil)
                n = len(re.findall(r'<g class="n', dom))
                mal = [p for p in pide if not re.search(p, dom)] + ([f'{n} Nombres'] if n != 265 else []) + errores
                print(('ok   ' if not mal else 'MAL  ') + q + ('' if not mal else f': {mal}'))
                fallos += mal
    finally:
        srv.terminate()
    portada = open(os.path.join(AQUI, 'libro', 'index.html'), encoding='utf-8').read()
    if 'href="../grafo.html"' not in portada:
        fallos.append('la portada del libro no lleva el botón del mapa'); print('MAL  portada')
    print('todo bien' if not fallos else 'falla')
    sys.exit(1 if fallos else 0)


if __name__ == '__main__':
    main()
