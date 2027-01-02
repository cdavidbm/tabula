# Prueba de arte/grafo.html (el mapa de los Nombres) en Chrome sin cabeza: dibuja los 270, abre un Nombre con sus relaciones
# y la cuenta de distancias, halla un camino de dos pasos y dice cuando no lo hay; el mapa de los 99, el primero (y ?m=lista, el de la lista; ?m=265, su dirección vieja); el buscador no exige la ortografía exacta;
# sin errores de consola. La tablilla lleva el botón, junto a sus capas. Uso: python3 arte/prueba_grafo.py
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
            # el buscador no exige la ortografía exacta: sin tildes ni artículo, kh/sh/dh/th/gh, j por ŷ o por ḫ, una errata
            for q, tr in [('hayy', 'al-Ḥayy'), ('jabbar', 'al-Ŷabbār'), ('Yabbar', 'al-Ŷabbār'), ('khaliq', 'al-Jāliq'),
                          ('Jaliq', 'al-Jāliq'), ('ar-rahman', 'al-Raḥmān'), ('ghafur', 'al-Gafūr'), ('ash-shakur', 'al-Šakūr'),
                          ('dhul jalal', 'Ḏū l-Ŷalāl wa-l-Ikrām'), ('mumin', 'al-Muʾmin'), ('muhaimin', 'al-Muhaymin'),
                          ('zahir', 'al-Ẓāhir'), ('allah', 'Allāh'), ('baith', 'al-Bāʿiṯ'), ('qayyoum', 'al-Qayyūm'),
                          ('viviente', 'al-Ḥayy'), ('الحي', 'al-Ḥayy'),
                          ('al-Muḏill', 'al-Muḏill'), ('al-Muḍill', 'al-Muḍill')]:
                casos[f'?a={q}'] = [f'<h2>{re.escape(tr)}</h2>']
            # el mapa de los 99 (?m=99): solo los de la tablilla, con su disposición; uno de fuera no se abre en él
            casos[''] = [r'data-vista="99" aria-pressed="true"', ('oculto', 171)]
            casos['?m=265'] = casos['?m=lista'] = [r'data-vista="lista" aria-pressed="true"', ('oculto', 0)]
            casos['?m=99&a=hayy'] = [r'<h2>al-Ḥayy</h2>', r'data-vista="99" aria-pressed="true"', ('oculto', 171)]
            casos['?m=99&a=al-Gafūr&b=al-Muntaqim'] = [r'<h2>De al-Gafūr a al-Muntaqim</h2>']
            casos['?m=99&a=Dayyān'] = [r'data-vista="99" aria-pressed="true"', ('<h2>', 0)]
            for q, pide in casos.items():
                dom, errores = abrir(url + q, perfil)
                n = len(re.findall(r'<g class="n', dom))
                mal = [p for p in pide if isinstance(p, str) and not re.search(p, dom)] + ([f'{n} Nombres'] if n != 270 else []) + errores
                mal += [f'{p[0]}: {c}' for p in pide if isinstance(p, tuple) and (c := len(re.findall(
                    r'<g class="n[^"]*oculto' if p[0] == 'oculto' else re.escape(p[0]), dom))) != p[1]]
                print(('ok   ' if not mal else 'MAL  ') + q + ('' if not mal else f': {mal}'))
                fallos += mal
    finally:
        srv.terminate()
    tablilla = open(os.path.join(AQUI, 'tablilla.html'), encoding='utf-8').read()
    if not re.search(r'<nav class="capas"[^>]*>.*<a href="grafo.html">Mapa</a>.*</nav>', tablilla, re.S):
        fallos.append('la tablilla no lleva el botón del mapa junto a sus capas'); print('MAL  botón en la tablilla')
    print('todo bien' if not fallos else 'falla')
    sys.exit(1 if fallos else 0)


if __name__ == '__main__':
    main()
