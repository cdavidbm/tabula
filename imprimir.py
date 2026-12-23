# La tablilla de los 99 para imprimir (2026-12-22, a petición del usuario: «una versión super artística de la tabula…
# que se pueda imprimir como cuadro decorativo»; «una variante de impresión, adicional, distinta… una lista de cómo se
# pronuncia el nombre y cómo se traducen… y en qué parte del Corán o en dónde se encuentran»; elegida la de los caminos
# curvos y sin dobles; en el afiche, «los sellos de los nombres… y la coordenada donde se encuentran»).
#
# Una figura, la šamsa: la tablilla de 14 × 14 con su orla, las letras sueltas sobre el fondo y los caminos curvos, cada
# pieza del trazo una sola vez; alrededor, en un anillo, como rayos, los 166 Nombres de la lista que no están en ella, en
# el orden de la lista (sin jerarquía entre ellos). Escribe en arte/imprimir/:
#   cuadro.pdf (60 × 60 cm, vectorial): lapislázuli y oro, para enmarcar; cuadro.jpg, su vista previa. Desde el
#   2026-12-23 (el usuario: «que las 28 letras son algo incluso externo a los nombres, y que podrían formar muchos
#   nombres»), la orla es el marco de toda la lámina, por fuera del anillo, y en las esquinas, entre el marco y el
#   anillo, unas constelaciones: las letras como estrellas que, esquina tras esquina en el orden de la orla, se unen
#   hasta formar Allāh.
#   afiche.pdf (A0, 84,1 × 118,9 cm): en papel, la figura con los 99 a los lados (con su sello y sus casillas) y debajo
#   los 166 (su árabe, cómo se lee, qué significa y dónde se encuentra), una clave de pronunciación y la leyenda;
#   afiche.jpg, su vista previa. Los enseña el apéndice H del libro web, «Para imprimir» (libro.py).
# Datos: build/noventa.json, build/lista.json, arte/datos.js (el color de cada camino), datos/coran_nombres.json y
# datos/umbral.json. Fuentes: Amiri, del sistema, y EB Garamond, de arte/fuentes (OFL), que van dentro del PDF.
# Uso: python3 arte/imprimir.py   (necesita google-chrome y Pillow)
import html, json, math, os, random, re, subprocess, tempfile

AQUI = os.path.dirname(os.path.abspath(__file__))
PROY = os.path.join(AQUI, '..')
SAL = os.path.join(AQUI, 'imprimir')
NV = json.load(open(os.path.join(PROY, 'build', 'noventa.json'), encoding='utf-8'))
LI = json.load(open(os.path.join(PROY, 'build', 'lista.json'), encoding='utf-8'))['nombres']
UMB = json.load(open(os.path.join(PROY, 'datos', 'umbral.json'), encoding='utf-8'))
COR = json.load(open(os.path.join(PROY, 'datos', 'coran_nombres.json'), encoding='utf-8'))['nombres']
_dj = open(os.path.join(PROY, 'arte', 'datos.js'), encoding='utf-8').read()
COLOR = {x['tr']: x['color'] for x in json.loads(re.search(r'^const TABLILLAS = (.*);$', _dj, re.M)[1])['noventa']['nombres']}

L = NV['lado']
DENTRO = sorted((x for x in LI if x['tradicion']), key=lambda x: x['tradicion'])
FUERA = sorted((x for x in LI if not x['tradicion']), key=lambda x: x['num'])
assert L == 14 and len(DENTRO) == 99 and len(FUERA) == 166 and len(NV['orla']) == 4
assert {x['tr'] for x in DENTRO} == {x['tr'] for x in NV['nombres']} == set(COLOR)

# las dos paletas: el cuadro (lapislázuli y oro) y el afiche (papel y tinta)
PALETAS = {
    'cuadro': dict(fondo=True, letra='#f4ead2', halo='#1e3471', sol=('url(#sol)', '#ffc24a'), luna=('url(#plata)', '#cfe0ff'), rayo='url(#oro)',
                   esquinas=True, orla_fuera=True, escala=.88, anillos=2, f_rayo=12.6, mezcla='normal', opacidad=.5, orla_op=.42,
                   caminos=['#4d8cff', '#ff5638', '#19d98a', '#ff5cb4', '#ffb21a', '#a46dff']),
    'afiche': dict(fondo=False, letra='#1c1610', halo='#f3ead6', sol=('url(#sol_p)', '#f2bf55'), luna=('url(#plata_p)', '#aebfd8'), rayo='#1d3466',
                   esquinas=False, orla_fuera=False, escala=1, anillos=1, f_rayo=11.2, mezcla='multiply', opacidad=.42, orla_op=.45,
                   caminos=['#1f5fd6', '#e0301e', '#109c5c', '#d6388c', '#ee9600', '#7a3fd0']),
}

C = 500                       # el centro; la figura mide 1000 × 1000
T = 37                        # una casilla
B = 34                        # la franja de la orla
PAD = 6                       # entre el marco y la orla
G = L * T                     # la cuadrícula
LADO = G + 2 * B + 2 * PAD    # el panel entero
P0 = C - LADO / 2             # su esquina
X0 = P0 + PAD + B             # la de la cuadrícula
R_RAYOS = 440                 # el anillo de los Nombres: cada uno, centrado en él
D_RAYOS = 7                   # con dos anillos (el cuadro, 2026-12-23, a petición del usuario: «dos anillos de 83 nombres,
                              # pero como intercruzados»), los impares tantos más afuera y los pares tantos más adentro; menos que
                              # el largo de un Nombre (22 de mediana), para que se metan uno en otro: con 21 se leían en parejas
M = 34                        # con la orla por fuera: la distancia de sus letras al borde
E0, E1 = 96, 904              # y el tramo de cada lado que ocupan


def f(v):
    return f'{v:.2f}'.rstrip('0').rstrip('.')


def centro(r, k):
    return X0 + (k + .5) * T, X0 + (r + .5) * T


def recto(pts):
    """Una línea quebrada por los puntos dados."""
    return 'M' + ' L'.join(f'{f(x)},{f(y)}' for x, y in pts)


def defs(p):
    return '''<defs>
  <linearGradient id="oro" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="1000" y2="1000">
    <stop offset="0" stop-color="#8f6b22"/><stop offset=".22" stop-color="#ecca7c"/><stop offset=".45" stop-color="#b88f3c"/>
    <stop offset=".62" stop-color="#f3da94"/><stop offset=".8" stop-color="#a98232"/><stop offset="1" stop-color="#e7c574"/>
  </linearGradient>
  <linearGradient id="sol" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#fff3c2"/><stop offset=".55" stop-color="#ffd46a"/><stop offset="1" stop-color="#f0a531"/>
  </linearGradient>
  <linearGradient id="plata" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#ffffff"/><stop offset=".5" stop-color="#dfe6f0"/><stop offset="1" stop-color="#9eabbe"/>
  </linearGradient>
  <linearGradient id="sol_p" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#d99a1e"/><stop offset="1" stop-color="#a8680e"/>
  </linearGradient>
  <linearGradient id="plata_p" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#8a97aa"/><stop offset="1" stop-color="#55606f"/>
  </linearGradient>
  <radialGradient id="lapis" cx="500" cy="500" r="720" gradientUnits="userSpaceOnUse">
    <stop offset="0" stop-color="#22397a"/><stop offset=".5" stop-color="#15275a"/><stop offset="1" stop-color="#091330"/>
  </radialGradient>
  <radialGradient id="halo" cx="500" cy="500" r="500" gradientUnits="userSpaceOnUse">
    <stop offset="0" stop-color="#efe2c4" stop-opacity=".9"/><stop offset=".72" stop-color="#f1e7d0" stop-opacity=".55"/>
    <stop offset="1" stop-color="#f5eedf" stop-opacity="0"/>
  </radialGradient>
</defs>'''


# las constelaciones, en la esquina de arriba a la izquierda (las otras, en espejo): las cuatro letras de Allāh, como se
# escribe en la tablilla (ا ل ل ه), y sueltas, letras de al-Raḥmān y al-Raḥīm, que no llegan a unirse
ALLAH = [('ا', 104, 262), ('ل', 138, 182), ('ل', 204, 132), ('ه', 285, 96)]
SUELTAS = [('ح', 172, 90), ('م', 236, 140), ('ن', 84, 300), ('ي', 330, 88), ('ر', 150, 230)]
# en el orden de la orla: arriba a la derecha, arriba a la izquierda, abajo a la izquierda, abajo a la derecha;
# (espejo en x, espejo en y), y cuántos trazos de Allāh lleva cada una: ninguno, uno, dos y el Nombre entero
ESQUINAS = [((True, False), 0), ((False, False), 1), ((False, True), 2), ((True, True), 3)]
R_LIBRE = 440                 # ninguna estrella más cerca del centro: los dos anillos, reducidos, acaban antes


def constelacion(espejo, trazos):
    pon = lambda x, y: (1000 - x if espejo[0] else x, 1000 - y if espejo[1] else y)
    estrellas = [(l, *pon(x, y), k < trazos + 1 and trazos > 0) for k, (l, x, y) in enumerate(ALLAH)] + \
                [(l, *pon(x, y), False) for l, x, y in SUELTAS]
    for _, x, y, _ in estrellas:
        assert math.hypot(x - C, y - C) > R_LIBRE and 70 < x < 930 and 70 < y < 930, (x, y)
    o = []
    if trazos:
        o.append(f'<path d="{recto([pon(x, y) for _, x, y in ALLAH[:trazos + 1]])}" fill="none" stroke="url(#oro)" '
                 f'stroke-width="1.1" opacity=".8"/>')
    for l, x, y, unida in estrellas:
        r = 3 if unida else 2
        o.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r * 3.2)}" fill="#fff1c9" opacity="{".14" if unida else ".07"}"/>'
                 f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="#fff6dc" opacity="{".95" if unida else ".6"}"/>'
                 f'<text x="{f(x + (-10 if espejo[0] else 10))}" y="{f(y - 9)}" opacity="{".85" if unida else ".5"}">{l}</text>')
    if trazos == 3:   # entero, con su nombre, como en un atlas del cielo
        x, y = pon(112, 112)
        o.append(f'<text x="{f(x)}" y="{f(y)}" font-size="20" opacity=".9">الله</text>')
    return (f'<g fill="url(#plata)" font-family="Amiri" font-weight="700" font-size="14" text-anchor="middle" '
            f'dominant-baseline="central">' + ''.join(o) + '</g>')


def figura(nombre):
    p = PALETAS[nombre]
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000" class="figura" role="img" '
         'aria-label="La tablilla de los noventa y nueve Nombres y, alrededor, los ciento sesenta y seis de fuera">', defs(p)]
    if p['fondo']:
        o.append('<rect width="1000" height="1000" fill="url(#lapis)"/>')
        # el lapislázuli lleva motas de pirita
        rnd = random.Random(99)
        motas = []
        for _ in range(900):
            x, y = rnd.uniform(8, 992), rnd.uniform(8, 992)
            motas.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(rnd.uniform(.25, 1.05))}" opacity="{f(rnd.uniform(.12, .5))}"/>')
        o.append('<g fill="#e8c873">' + ''.join(motas) + '</g>')
        o.append('<rect x="9" y="9" width="982" height="982" fill="none" stroke="url(#oro)" stroke-width="1.6"/>'
                 '<rect x="14" y="14" width="972" height="972" fill="none" stroke="url(#oro)" stroke-width=".5"/>')
    else:
        o.append(f'<circle cx="{C}" cy="{C}" r="500" fill="url(#halo)"/>')
    if p['esquinas']:
        o.extend(constelacion(espejo, trazos) for espejo, trazos in ESQUINAS)
    # con la orla por fuera, lo de dentro (el anillo y la tablilla) se reduce para dejarle sitio
    o.append(f'<g transform="translate({C} {C}) scale({p["escala"]}) translate(-{C} -{C})">')

    # los rayos: los 166 de fuera, en el orden de la lista, desde arriba y hacia la izquierda, como se escribe el árabe;
    # en un anillo, cada uno centrado en él; o en dos, alternos y entrecruzados, que siguen el orden de la lista
    textos = []
    assert p['anillos'] in (1, 2) and len(FUERA) % p['anillos'] == 0
    for i, x in enumerate(FUERA):
        a = -90 - i * 360 / len(FUERA)
        ra = math.radians(a)
        dx = math.cos(ra)
        r = R_RAYOS + (0 if p['anillos'] == 1 else D_RAYOS if i % 2 == 0 else -D_RAYOS)
        texto = html.escape(x['ar'])
        if dx < -1e-9:   # a la izquierda: se lee hacia fuera
            textos.append(f'<text transform="rotate({f(a - 180)} {C} {C})" x="{f(C - r)}" y="{C}">{texto}</text>')
        else:            # a la derecha: se lee hacia dentro, para que no quede cabeza abajo
            textos.append(f'<text transform="rotate({f(a)} {C} {C})" x="{f(C + r)}" y="{C}">{texto}</text>')
    o.append(f'<g class="rayos" fill="{p["rayo"]}" font-family="Amiri" font-size="{p["f_rayo"]}" direction="rtl" '
             f'text-anchor="middle" dominant-baseline="central">' + ''.join(textos) + '</g>')

    # sin panel, marco ni cuadrícula: la orla y las letras flotan sobre el fondo
    # la orla: alrededor de la tablilla o, en el cuadro, por fuera de todo, como marco; en los dos, cada lado en el orden de
    # build/noventa.json (arriba de derecha a izquierda, a la izquierda de arriba abajo, abajo y a la derecha al revés)
    solares, lunares, ext = [], [], B / 2 + 1
    for s_, lado in enumerate(NV['orla']):
        for i, l in enumerate(lado):
            kk = (i + .5) / len(lado)
            if p['orla_fuera']:
                a_, b_ = E1 - kk * (E1 - E0), E0 + kk * (E1 - E0)
                x, y = [(a_, M), (M, b_), (b_, 1000 - M), (1000 - M, a_)][s_]
            else:
                x, y = [(X0 + (1 - kk) * G, X0 - ext), (X0 - ext, X0 + kk * G), (X0 + kk * G, X0 + G + ext),
                        (X0 + G + ext, X0 + (1 - kk) * G)][s_]
            (solares if s_ % 2 == 0 else lunares).append(f'<text x="{f(x)}" y="{f(y)}">{l}</text>')
    orla = []
    for letras_, (relleno, luz) in ((solares, p['sol']), (lunares, p['luna'])):
        t = ''.join(letras_)
        # el brillo, en capas de trazo (vectorial: se imprime nítido), y encima la letra
        for ancho, op in ((6, .035), (3, .06)):
            orla.append(f'<g fill="{luz}" stroke="{luz}" stroke-width="{ancho}" stroke-linejoin="round" opacity="{op}" '
                        f'font-family="Amiri" font-weight="700" font-size="23" text-anchor="middle" dominant-baseline="central">{t}</g>')
        orla.append(f'<g fill="{relleno}" opacity="{p["orla_op"]}" font-family="Amiri" font-weight="700" font-size="23" '
                    f'text-anchor="middle" dominant-baseline="central">{t}</g>')
    if not p['orla_fuera']:
        o.extend(orla)

    # los caminos, curvos: cada pieza del trazo (los cabos, de una punta al medio del tramo, y los codos de cada casilla)
    # una sola vez, del color del primero que la trazó; donde dos Nombres se separan, se abren en dos curvas
    piezas = {}
    medio = lambda a, b: ((centro(*a)[0] + centro(*b)[0]) / 2, (centro(*a)[1] + centro(*b)[1]) / 2)
    for x in sorted(NV['nombres'], key=lambda x: x['traza']):
        cam, col = [tuple(c) for c in x['camino']], COLOR[x['tr']]
        for a, b in ((cam[0], cam[1]), (cam[-1], cam[-2])):
            piezas.setdefault(('cabo', a, b), (recto([centro(*a), medio(a, b)]), col))
        for a, b, c in zip(cam, cam[1:], cam[2:]):
            (x1, y1), (cx, cy), (x2, y2) = medio(a, b), centro(*b), medio(b, c)
            piezas.setdefault(('codo', b, frozenset((a, c))), (f'M{f(x1)},{f(y1)} Q{f(cx)},{f(cy)} {f(x2)},{f(y2)}', col))
    o.append(f'<g fill="none" stroke-width="3.3" stroke-linecap="round" stroke-linejoin="round" opacity="{p["opacidad"]}" '
             f'style="mix-blend-mode: {p["mezcla"]}">' +
             ''.join(f'<path d="{d}" stroke="{p["caminos"][c]}"/>' for d, c in piezas.values()) + '</g>')

    # las letras, encima, con un halo del color del papel
    letras = []
    for r, fila in enumerate(NV['tablilla']):
        for k, l in enumerate(fila):
            x, y = centro(r, k)
            letras.append(f'<text x="{f(x)}" y="{f(y)}">{l}</text>')
    o.append(f'<g fill="{p["letra"]}" font-family="Amiri" font-weight="700" font-size="25" text-anchor="middle" '
             f'dominant-baseline="central" stroke="{p["halo"]}" stroke-width="4" stroke-linejoin="round" '
             f'paint-order="stroke">' + ''.join(letras) + '</g>')
    o.append('</g>')
    if p['orla_fuera']:
        o.extend(orla)
        o.append('<rect x="57" y="57" width="886" height="886" fill="none" stroke="url(#oro)" stroke-width=".5" opacity=".7"/>')
    if p['fondo']:
        o.append('<text x="936" y="934" fill="url(#oro)" font-family="EB Garamond" font-size="6.5" letter-spacing="2.2" '
                 'text-anchor="end">TABULA NOMINUM</text>')
    o.append('</svg>')
    return '\n'.join(o)


# ---- el afiche: la lista de los 265
FUENTE = {'sitio': 'al-Tilimsānī', 'futuhat558': '<i>Futūḥāt</i>, cap. 558', 'meyer': 'Meyer et al.'}


def aleyas(v, n=3):
    return ', '.join(v[:n]) + (f' y {len(v) - n} más' if len(v) > n else '')


def donde(x):
    """Dónde se encuentra: las aleyas en que está tal cual; si no, de dónde viene, y la primera aleya de su raíz."""
    if x['fuente'] == 'coran':
        return 'Corán ' + aleyas(x['aleyas'])
    if x['fuente'] == 'yawshan':
        u = UMB[x['umbral']]
        s = f"<i>Ŷawšan</i>, secc. {u['sec']}"
        return s + (' · Corán ' + aleyas(u['coran']['aleyas']) if u['coran']['aleyas'] else '')
    c = COR.get(x['tr'], {})
    if c.get('tal'):
        return 'Corán ' + aleyas(c['tal'])
    s = 'la lista de al-Tirmiḏī' if x['tradicion'] else FUENTE[x['fuente']]
    return s + (f" · su raíz, en {c['raiz'][0]}" if c.get('raiz') else '')


CAMINO = {x['tr']: x['camino'] for x in NV['nombres']}


def coord(p):
    """Una casilla como la nombran el libro y la tablilla: fila·columna, las filas desde arriba y las columnas desde la derecha."""
    return f'{p[0] + 1}·{L - p[1]}'


def sello(x, t=34):
    """El sello, como en la web (tabla.js): el camino, centrado en su caja, con un punto donde empieza."""
    cam, col = CAMINO[x['tr']], PALETAS['afiche']['caminos'][COLOR[x['tr']]]
    rs, cs = [r for r, _ in cam], [c for _, c in cam]
    e = min((t - 10) / max(max(rs) - min(rs), max(cs) - min(cs), 1), t / 4)
    pts = [(t / 2 + (c - (min(cs) + max(cs)) / 2) * e, t / 2 + (r - (min(rs) + max(rs)) / 2) * e) for r, c in cam]
    return (f'<svg class="sello" viewBox="0 0 {t} {t}" style="--c: {col}" aria-hidden="true"><polyline points="'
            + ' '.join(f'{f(a)},{f(b)}' for a, b in pts) + f'"/><circle cx="{f(pts[0][0])}" cy="{f(pts[0][1])}" r="{f(t / 13)}"/></svg>')


def entrada(x, num):
    en = x['tr'] in CAMINO   # los 99: con su sello y sus casillas, de la primera a la última
    return (f'<li><span class="num">{num}</span>' + (sello(x) if en else '') + f'<span class="tr">{html.escape(x["tr"])}</span>'
            + (f'<span class="cas">{coord(CAMINO[x["tr"]][0])} → {coord(CAMINO[x["tr"]][-1])}</span>' if en else '')
            + f'<span class="ar" lang="ar" dir="rtl">{html.escape(x["ar"])}</span>'
            f'<span class="gl">{html.escape(x["glosa"])}<span class="donde"> · {donde(x)}</span></span></li>')


def _woff2(nombre):
    import base64
    return base64.b64encode(open(os.path.join(PROY, 'arte', 'fuentes', nombre), 'rb').read()).decode()


# EB Garamond, la de la web (arte/fuentes): la del sistema no tiene la ʾ; van dentro, porque desde file:// no se cargan
ESTILO_COMUN = '''
@font-face { font-family: 'EB Garamond'; font-style: normal; src: url(data:font/woff2;base64,''' + _woff2('EBGaramond-Regular.woff2') + ''') format('woff2'); }
@font-face { font-family: 'EB Garamond'; font-style: italic; src: url(data:font/woff2;base64,''' + _woff2('EBGaramond-Italic.woff2') + ''') format('woff2'); }
* { box-sizing: border-box; }
html, body { margin: 0; }
'''

CUADRO = '''<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><title>Tabula Nominum · cuadro</title>
<style>''' + ESTILO_COMUN + '''
@page { size: 60cm 60cm; margin: 0; }
body { background: #050a18; display: grid; place-items: center; min-height: 100vh; }
.figura { display: block; width: 100vmin; height: 100vmin; }
@media print { body { background: none; min-height: 0; } .figura { width: 60cm; height: 60cm; } }
</style></head><body>
FIGURA
</body></html>
'''

AFICHE = '''<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><title>Tabula Nominum · afiche</title>
<style>''' + ESTILO_COMUN + '''
@page { size: 84.1cm 118.9cm; margin: 0; }
:root { --tinta: #1c1610; --tinta-2: #5b4c3a; --tinta-3: #7a6a52; --rojo: #a32f1a; --oro: #a8812f; --lapis: #1d3466; --papel: #f5eedf; }
body { background: var(--papel); color: var(--tinta); font-family: 'EB Garamond', serif; }
.afiche { width: 84.1cm; height: 118.9cm; padding: 3cm 3.3cm 2.4cm; display: flex; flex-direction: column; overflow: hidden;
  background: radial-gradient(ellipse at 50% 32%, #fbf7ee 0%, var(--papel) 55%, #eadfc8 100%); }
header { text-align: center; }
.rubrica { margin: 0; color: var(--rojo); font-variant: small-caps; letter-spacing: .45em; font-size: 30pt; }
h1 { margin: .12em 0 .08em; font-weight: 400; font-size: 96pt; line-height: 1; letter-spacing: -.01em; }
.sub { margin: .2em auto 0; font-style: italic; font-size: 25pt; color: var(--tinta-2); max-width: 34em; line-height: 1.3; }
h2 { margin: 0; font-weight: 400; font-size: 34pt; text-align: center; line-height: 1.1; }
h2 small { display: block; font-size: 15pt; font-style: italic; color: var(--tinta-2); margin-top: .12cm; }
.centro { margin-top: 1.4cm; display: grid; grid-template-columns: 1fr 49cm 1fr; column-gap: 1.1cm; align-items: center; }
.centro > h2 { grid-column: 1 / -1; margin-bottom: .6cm; }
figure { margin: 0; }
.figura { display: block; width: 49cm; height: 49cm; }
.pie-fig { margin: .5cm auto 0; max-width: 46cm; text-align: center; font-style: italic; font-size: 15.5pt; line-height: 1.35; color: var(--tinta-2); }
.filete { height: 0; border: 0; border-top: 1.5pt solid var(--oro); margin: 1cm 0 .7cm; position: relative; overflow: visible; }
.filete::after { content: '◆'; position: absolute; left: 50%; top: -.62em; transform: translateX(-50%); background: var(--papel);
  color: var(--oro); padding: 0 .5em; font-size: 14pt; }
ol { list-style: none; margin: 0; padding: 0; }
.lado li { padding: .04cm 0 .07cm; border-bottom: .5pt solid #e3d5b4; }
.lado li:last-child { border-bottom: 0; }
.lado li { grid-template-columns: 1.05cm 1.05cm auto 1fr auto; }
.lado .gl { grid-column: 3 / -1; }
.sello { grid-row: span 2; align-self: center; width: .95cm; height: .95cm; }
.sello polyline { fill: none; stroke: var(--c); stroke-width: 2.2; stroke-linejoin: round; stroke-linecap: round; }
.sello circle { fill: var(--papel); stroke: var(--c); stroke-width: 1.6; }
.cas { margin-left: .3cm; font-size: 10.5pt; color: var(--tinta-3); font-variant-numeric: lining-nums tabular-nums; white-space: nowrap; }
.cols { margin-top: .5cm; columns: 6; column-gap: .9cm; column-rule: .5pt solid #d8c7a0; }
li { break-inside: avoid; display: grid; grid-template-columns: 1.05cm 1fr auto; column-gap: .22cm; align-items: baseline;
  padding: .05cm 0 .09cm; line-height: 1.1; }
.num { color: var(--rojo); font-size: 11pt; text-align: right; font-variant-numeric: lining-nums tabular-nums; }
.tr { font-style: italic; font-size: 13.5pt; }
.ar { font-family: Amiri, serif; font-size: 16.5pt; color: var(--lapis); line-height: 1; }
.gl { grid-column: 2 / 4; font-size: 10pt; color: var(--tinta-2); }
.donde { color: var(--tinta-3); }
footer { margin-top: auto; display: grid; grid-template-columns: 2.1fr 1fr; gap: 1.6cm; font-size: 13pt; line-height: 1.42;
  color: var(--tinta-2); border-top: 1.5pt solid var(--oro); padding-top: .6cm; }
footer h3 { margin: 0 0 .15cm; font-weight: 400; font-variant: small-caps; letter-spacing: .12em; font-size: 16pt; color: var(--rojo); }
footer p { margin: 0 0 .2cm; }
.colofon { margin-top: .35cm; font-variant: small-caps; letter-spacing: .2em; color: var(--oro); font-size: 12.5pt; }
</style></head><body><main class="afiche">
<header>
  <p class="rubrica">Tabula Nominum</p>
  <h1>La tabla de los Nombres de Dios</h1>
  <p class="sub">Los noventa y nueve Nombres de la tradición en la tablilla de 14 × 14 y, a su alrededor, los 166 de la lista que están fuera de ella</p>
</header>
<section class="centro">
  <h2>Los noventa y nueve<small>En la tablilla, con su número en la tradición, su sello y sus casillas, de la primera a la última (fila·columna: las filas desde arriba, las columnas desde la derecha)</small></h2>
  <ol class="lado">IZQUIERDA</ol>
  <figure>
FIGURA
  </figure>
  <ol class="lado">DERECHA</ol>
</section>
<p class="pie-fig">En el centro, la tablilla: cada Nombre es un camino de casilla en casilla, y los caminos se cruzan donde comparten
letra. La rodean las catorce letras solares, arriba y abajo, y las catorce lunares, a los lados. Fuera, como rayos, los Nombres que no están en la tablilla, en el orden de la lista, desde arriba y hacia la
izquierda.</p>
<hr class="filete">
<section>
  <h2>Fuera de la tablilla<small>Los 166, con su número en la lista, por orden alfabético</small></h2>
  <ol class="cols">FUERA</ol>
</section>
<footer>
  <div>
    <h3>Cómo se lee</h3>
    <p>Las vocales con raya, <i>ā ī ū</i>, son largas. <i>ʿ</i> es la ʿayn, una consonante de la garganta sin equivalente en
    español, y <i>ʾ</i>, la hamza, un corte de la voz. <i>ḥ</i> es una h fuerte y áspera; <i>j</i>, como la j española;
    <i>g</i>, una g de la garganta, como la r francesa; <i>q</i>, una k del fondo de la boca; <i>š</i>, como sh;
    <i>ŷ</i>, como la y de «yo»; <i>ṯ</i>, como la z de «zapato»; <i>ḏ</i>, como la d de «nada»; <i>ḍ ṣ ṭ ẓ</i>, una d,
    una s, una t y una z más graves; <i>w</i>, como la u de «huevo»; <i>h</i>, aspirada. Ante las letras solares, las de
    arriba y abajo de la orla, la l del artículo se asimila: <i>al-Raḥmān</i> se dice <i>ar-Raḥmān</i>.</p>
  </div>
  <div>
    <h3>Dónde se encuentra</h3>
    <p>Las aleyas del Corán en que el Nombre está tal cual: las tres primeras, y cuántas más. Si no lo está, de dónde
    viene: la lista de al-Tirmiḏī, la de al-Tilimsānī, el capítulo 558 de las <i>Futūḥāt</i> de Ibn ʿArabī o una sección
    del <i>Ŷawšan al-kabīr</i>, y la primera aleya de su raíz.</p>
    <p class="colofon">La tablilla y el libro: cdavidbm.github.io/tabula</p>
  </div>
</footer>
</main>
<script>/* imprimir.py lo lee con --dump-dom: si algo no cabe en la página, lo dice */
document.fonts.ready.then(() => { const m = document.querySelector('.afiche');
  document.body.dataset.desborda = Math.max(0, m.scrollHeight - m.clientHeight, ...[...m.querySelectorAll('ol')].map(o => o.scrollWidth - o.clientWidth)); });
</script></body></html>
'''


def chrome(*args):
    subprocess.run(['google-chrome', '--headless=new', '--disable-gpu', '--hide-scrollbars', '--no-pdf-header-footer',
                    *args], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=600)


def main():
    from PIL import Image
    os.makedirs(SAL, exist_ok=True)
    afiche = AFICHE.replace('FIGURA', figura('afiche'))
    for k, v in {'IZQUIERDA': ''.join(entrada(x, x['tradicion']) for x in DENTRO[:50]),
                 'DERECHA': ''.join(entrada(x, x['tradicion']) for x in DENTRO[50:]),
                 'FUERA': ''.join(entrada(x, x['num']) for x in FUERA)}.items():
        afiche = afiche.replace(k, v)
    with tempfile.TemporaryDirectory() as tmp:
        url = {}
        for nom, h in (('cuadro', CUADRO.replace('FIGURA', figura('cuadro'))), ('afiche', afiche)):
            open(os.path.join(tmp, nom + '.html'), 'w', encoding='utf-8').write(h)
            url[nom] = 'file://' + os.path.join(tmp, nom + '.html')
        dom = subprocess.run(['google-chrome', '--headless=new', '--disable-gpu', '--virtual-time-budget=10000', '--dump-dom',
                              url['afiche']], capture_output=True, text=True, timeout=600, check=True).stdout
        m = re.search(r'data-desborda="(\d+)"', dom)
        assert m and m[1] == '0', f'imprimir: el afiche no cabe en la página ({m[1] if m else "sin medir"} px de más)'
        for nom, ventana, escala, ancho in (('cuadro', '1000,1000', '1.6', 1600), ('afiche', '3179,4494', '1', 1400)):
            chrome('--print-to-pdf=' + os.path.join(SAL, nom + '.pdf'), url[nom])
            png = os.path.join(tmp, nom + '.png')
            chrome('--window-size=' + ventana, '--force-device-scale-factor=' + escala, '--screenshot=' + png, url[nom])
            im = Image.open(png).convert('RGB')
            im.resize((ancho, round(im.height * ancho / im.width)), Image.LANCZOS).save(
                os.path.join(SAL, nom + '.jpg'), quality=86, optimize=True, progressive=True)
    for nom in ('cuadro', 'afiche'):   # una sola página cada uno
        assert len(re.findall(rb'/Type\s*/Page[^s]', open(os.path.join(SAL, nom + '.pdf'), 'rb').read())) == 1, nom
    print('imprimir: cuadro.pdf, cuadro.jpg, afiche.pdf y afiche.jpg en', os.path.relpath(SAL))


if __name__ == '__main__':
    main()
