# El libro en la web (docs/2026-12-12-libro-web-diseno.md): genera arte/libro/ desde libro/*.md, los mismos archivos que
# el PDF. Cada capítulo y apéndice, una página: su portada (arte/significados/portadas.md), su texto (pandoc), las
# escenas marcadas en el markdown con «::: {.escena tipo=…}» (el PDF las atraviesa sin cambiar nada) y las láminas en
# línea. Enlaza los Nombres en cursiva, las aleyas, los capítulos y las notas. Falla si una escena, una
# portada o una cita no casa con los datos o con el texto. Uso: python3 arte/libro.py (después de generar.py).
import hashlib, html, json, os, re, subprocess, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
PROY = os.path.normpath(os.path.join(AQUI, '..'))
LIBRO, SAL = os.path.join(PROY, 'libro'), os.path.join(AQUI, 'libro')
AR = re.compile(r'[\u0600-\u06FF]+(?:[ \u00A0]+[\u0600-\u06FF]+)*')   # el árabe, como en build/compile.sh


def leer_datos():
    s = open(os.path.join(AQUI, 'datos.js'), encoding='utf-8').read()
    T = json.loads(re.search(r'^const TABLILLAS = (.*);$', s, re.M).group(1))
    C = json.loads(re.search(r'^const CORAN = (.*);$', s, re.M).group(1))
    X = json.loads(re.search(r'^const TEXTOS = (.*);$', s, re.M).group(1))
    return T, C, X


T, CORAN, TEXTOS = leer_datos()
SITIO = CORAN['sitio']
# los Nombres cercanos de cada uno (por el sentido, la familia, la raíz), de ../lista.js (lista.py, que corre antes)
CERCANOS = json.loads(re.search(r'^const LISTA = (.*);$', open(os.path.join(AQUI, 'lista.js'), encoding='utf-8').read(), re.M).group(1))['cercanos']
LI = json.load(open(os.path.join(PROY, 'build', 'lista.json'), encoding='utf-8'))['nombres']   # la lista entera, los 270
GLOSA = {x['tr']: x['glosa'] for x in LI}
TRAZA = {'noventa': {x['tr']: x['traza'] for x in json.load(open(os.path.join(PROY, 'build', 'noventa.json'), encoding='utf-8'))['nombres']}}
llano = lambda tr: tr[:1].lower() + tr[1:]   # «Al-Muhaymin» a principio de frase es al-Muhaymin (y allāh, Allāh)
PRINCIPAL = {llano(x['tr']): x for x in LI}   # cada Nombre de la lista, en cursiva en el texto, es un botón con su ficha
FUERA = {x['tr']: i for i, x in enumerate(T['noventa']['fuera'])}   # los de fuera de la tablilla: su ficha, ?f=i


def nombre_de(tab, tr):
    """El Nombre tr en la tablilla tab, o un error que dice cuál falta."""
    for x in T[tab]['nombres']:
        if llano(x['tr']) == llano(tr.strip()):
            return x
    raise SystemExit(f'libro: el Nombre «{tr}» no está en la tablilla «{tab}»')


def casilla(tab, fc):
    """«f·c» (fila de arriba abajo, columna de derecha a izquierda) → [r, k] del dibujo."""
    m = re.fullmatch(r'\s*(\d+)·(\d+)\s*', fc)
    L = T[tab]['lado']
    if not m or not (1 <= int(m[1]) <= L and 1 <= int(m[2]) <= L):
        raise SystemExit(f'libro: la casilla «{fc}» no está en la tablilla «{tab}» ({L} × {L})')
    return [int(m[1]) - 1, L - int(m[2])]


sys.path.insert(0, os.path.join(PROY, 'build'))
from md_a_tex import partes   # los capítulos de cada parte, de libro/partes.txt: {número de capítulo: (parte, título)}


def paginas():
    """[(id, archivo, número, título, tipo)]: los capítulos (01…18) y los apéndices (a…f), en orden."""
    out = []
    for f in sorted(os.listdir(LIBRO)):
        if not re.match(r'\d\d_.*\.md$', f):
            continue
        k = int(f[:2])
        tit = next(l[2:].strip() for l in open(os.path.join(LIBRO, f), encoding='utf-8') if l.startswith('# '))
        if k < 90:
            out.append((f'{k:02d}', f, k, tit.split(' · ', 1)[1], 'capitulo'))
        else:
            m = re.match(r'Apéndice (\w) · (.+)', tit)
            out.append((m[1].lower(), f, m[1], m[2], 'apendice'))
    return out


# «Algunos datos» (datos.html, que no sale de un .md) es el último apéndice del libro web, el G (decisión del usuario,
# 2026-12-16; fue el H mientras hubo un apéndice del Ŷawšan, 2026-12-21 y 22)
DATOS = ('datos', None, 'G', 'Algunos datos', 'apendice')
# «Para imprimir» (imprimir.html), el H: el cuadro y el afiche de la tablilla de los 99, que hace imprimir.py (2026-12-22)
IMPRIMIR = ('imprimir', None, 'H', 'Para imprimir', 'apendice')


def portadas():
    """arte/significados/portadas.md: «## 03» y, debajo, «gigante: …» y «entrada: …» (una frase del capítulo)."""
    s = open(os.path.join(AQUI, 'significados', 'portadas.md'), encoding='utf-8').read()
    out = {}
    for m in re.finditer(r'^## (\w+)\n(.*?)(?=^## |\Z)', s, re.M | re.S):
        campos = dict(re.findall(r'^(\w+): (.+)$', m[2], re.M))
        out[m[1].lower()] = campos
    return out


def plano(md):
    """El texto del markdown sin marcas de énfasis ni espacios dobles, para buscar en él frases tal cual."""
    t = re.sub(r'\*\*|\*|`', '', md)
    return re.sub(r'\s+', ' ', t)


def pandoc(md):
    return subprocess.run(['pandoc', '-f', 'markdown', '-t', 'html5', '--wrap=none'], input=md, capture_output=True,
                          text=True, check=True).stdout


def num(c):
    return int(c) if re.fullmatch(r'\d+', c) else None


# ── El texto: lo que se hace en los trozos de texto (fuera de etiquetas, enlaces, botones y títulos) ──
def aleyas(t):
    def a(m):
        s, v = int(m[1]), int(m[2])
        if not (1 <= s <= 114 and v >= 1):
            return m[0]
        return f'<a class="aleya" href="{SITIO}/sura/{s:03d}/#v{v}" target="_blank" rel="noopener">{m[0]}</a>'
    return re.sub(r'(?<![\d·:/])(\d{1,3}):(\d{1,3})(?:[–-]\d{1,3})?(?![\d:])', a, t)


def capitulos(t, ids):
    def una(n, sec=''):
        return f'{n}' if f'{int(n):02d}' not in ids else f'<a class="cap" href="{int(n):02d}.html{sec}">{n}</a>'
    # no parte un número mayor («capítulo 198») ni enlaza el de otra obra, cuyo título en cursiva sigue tras «de»
    t = re.sub(r'(capítulo )(\d{1,2})(?!\d)(?! de (?:las |la |los |el )?$)(, §§?(\d+))?',
               lambda m: m[1] + una(m[2], f'#s{m[4]}' if m[4] else '') + (m[3] or ''), t)
    return re.sub(r'(capítulos )(\d{1,2})( y | a )(\d{1,2})(?!\d)', lambda m: m[1] + una(m[2]) + m[3] + una(m[4]), t)


def arabe(t):
    return AR.sub(lambda m: f'<span lang="ar" dir="rtl">{m[0]}</span>', t)


def por_texto(h, ids):
    """Aplica aleyas, capítulos y árabe solo a los trozos de texto que no están dentro de un enlace, un botón, un título,
    un svg o un script."""
    trozos = re.split(r'(<[^>]+>)', h)
    dentro = []
    for i, x in enumerate(trozos):
        if x.startswith('<'):
            m = re.match(r'<(/?)([a-zA-Z0-9]+)', x)
            if m and m[2].lower() in ('a', 'button', 'h1', 'h2', 'h3', 'svg', 'script', 'span'):
                if m[1]:
                    if dentro and dentro[-1] == m[2].lower():
                        dentro.pop()
                elif not x.endswith('/>'):
                    dentro.append(m[2].lower())
            continue
        if not dentro:
            trozos[i] = arabe(capitulos(aleyas(x), ids))
        elif dentro and all(d in ('h2', 'h3') for d in dentro):
            trozos[i] = arabe(x)
    return ''.join(trozos)


def nombres_y_marcas(h, usados):
    """Los Nombres en cursiva → botón con su ficha (fuera de los títulos)."""
    partes_ = re.split(r'(<h[1-3][^>]*>.*?</h[1-3]>)', h, flags=re.S)
    for i in range(0, len(partes_), 2):
        def em(m):
            x = PRINCIPAL.get(llano(html.unescape(m[1])))
            if not x:
                return m[0]
            usados.add(x['tr'])
            return f'<button type="button" class="nombre" data-tr="{html.escape(x["tr"])}"><i>{m[1]}</i></button>'
        partes_[i] = re.sub(r'<em>([^<]+)</em>', em, partes_[i])
    return ''.join(partes_)


def notas(h):
    """Las llamadas de nota → botón; las notas, al final, con su número (sin la flecha de vuelta)."""
    h = re.sub(r'<a href="#fn(\d+)" class="footnote-ref" id="fnref\d+" role="doc-noteref"><sup>\d+</sup></a>',
               r'<button type="button" class="nota" data-nota="\1" aria-label="Nota \1">\1</button>', h)
    h = re.sub(r'<a href="#fnref\d+" class="footnote-back" role="doc-backlink">↩︎</a>', '', h)
    return h.replace('<aside id="footnotes" class="footnotes footnotes-end-of-document" role="doc-endnotes">\n<hr />',
                     '<aside class="notas" id="notas"><h2>Notas</h2>')


FAMILIAS = ['rectas', 'quiebres', 'zigzags', 'ganchos', 'compuestas']   # como scripts/sellos.py


def lamina_viva(nombre):
    """La lámina del PDF (diagramas/<nombre>, de scripts/dibujar.py) dibujada en la página desde los datos, con el estilo
    del libro: (lo que necesita libro.js, las tablillas que usa), o None si aún no tiene versión viva. Las lamina99_* son
    de la tablilla de los 99, la única del libro desde el 2026-12-22."""
    tab = 'noventa'
    nombre = nombre.replace('lamina99_', 'lamina_')
    P = T[tab]
    if nombre == 'lamina_tablilla':
        return {'tipo': 'tablillas', 'ids': [tab], 'limpia': True}, {tab}
    if nombre == 'lamina_noventa':
        return {'tipo': 'tablillas', 'ids': ['noventa']}, {'noventa'}
    if nombre in ('lamina_todos', 'lamina_nudos'):
        return {'tipo': nombre[7:], 'tab': tab}, {tab}
    if nombre == 'lamina_trazado':   # al-Muhaymin con el número de cada letra; a trazos, el que comparte casillas con él (como dibujar.py)
        otro = 'al-Mumīt'
        return {'tipo': 'trazado', 'tab': tab, 'n': nombre_de(tab, 'al-Muhaymin')['n'], 'otro': nombre_de(tab, otro)['n']}, {tab}
    if nombre == 'lamina_parejas':   # las parejas (build/lecturas*.json), con su distancia
        L_ = json.load(open(os.path.join(PROY, 'build', 'lecturas_noventa.json'), encoding='utf-8'))
        pares = [[q['a'], q['b'], q['dist']] for q in L_['parejas']['lista']]
        assert len(pares) == 11 and all(str(n) in datos_tablilla(tab)['nombres'] for p in pares for n in p[:2])
        return {'tipo': 'parejas', 'tab': tab, 'pares': pares}, {tab}
    if nombre == 'lamina_sellos':   # por familias; dentro, los semejantes juntos y al final los únicos (como dibujar.py)
        fam = [[f, [n for g in P['grupos'] if g['familia'] == f for n in g['nombres']] +
                [x['n'] for x in P['nombres'] if x['familia'] == f and not x['grupo']]] for f in FAMILIAS]
        assert sorted(n for _, ns in fam for n in ns) == sorted(x['n'] for x in P['nombres'])
        return {'tipo': 'sellos', 'tab': tab, 'familias': fam}, {tab}
    if nombre == 'lamina_raices':   # las lecturas en línea recta de las tres maneras (arte/raices.js o raices_noventa.js; índice = fila · lado + columna)
        rj = open(os.path.join(AQUI, 'raices_noventa.js'), encoding='utf-8').read()
        rj = json.loads(rj[rj.index('=') + 1:rj.rindex(';')])
        assert rj['lado'] == P['lado']
        rectas = [l[:3] for x in rj['raices'] for l in x['lec'] if l[4]] + [l[0] for x in rj['mas'] for l in x['lec'] if l[2]]
        return {'tipo': 'raices', 'tab': tab, 'rectas': rectas}, {tab}
    if nombre in ('lamina_voz', 'lamina_cuenta', 'lamina_bordado', 'lamina_geometria', 'lamina_sumas', 'lamina_moldes', 'lamina_mansiones', 'lamina_esferas', 'lamina_trono'):   # su dibujo es el del PDF: lo pone figura()
        return {'tipo': 'figura'}, set()
    return None


# los colores de scripts/dibujar.py → los del tema
TEMA = {'#1a1a1a': '--tinta', '#8b1e1e': '--rojo', '#a0750c': '--oro', '#6e6150': '--tinta-2', '#cbbd9f': '--tinta-3',
        '#f7f1e4': '--banda', '#ecd9a6': '--resalte', '#fff': '--hoja', '#1f4e79': '--c0', '#3d6b35': '--c2', '#6a3d7a': '--c6', '#b5532a': '--c1'}


def figura(nombre):
    """El SVG de una lámina del PDF para la página: con los colores del tema, sin fondo, y tocables los Nombres que tienen ficha."""
    svg = open(os.path.join(PROY, 'diagramas', nombre + '.svg'), encoding='utf-8').read()
    svg = re.sub(r'<rect [^>]*fill="#fff"/>', '', svg, count=1)
    svg = re.sub(r'<tspan font-family="Gentium Plus">(.)</tspan>', r'\1', svg)   # la cursiva de la página ya trae esos signos (fuentes.py)
    svg = re.sub(r'"(#[0-9a-f]+)"', lambda m: f'"var({TEMA[m[1]]})"', svg)
    con_ficha = todos_los_nombres()
    return re.sub(r'<g class="nombre" data-tr="([^"]*)">', lambda m: m[0] if html.unescape(m[1]) in con_ficha else '<g>', svg)


def laminas(h, n_lam, usadas):
    """Las figuras del libro (../diagramas/X.png) → la lámina viva (lamina_viva), o, si no la tiene, el SVG del PDF en línea."""
    def fig(m):
        nombre = m[1]
        viva = lamina_viva(nombre)
        if viva:
            d, tabs = viva
            usadas.update(tabs)
            return (f'<figure class="lamina viva-fig" data-lamina="{d["tipo"]}"><div class="viva" role="img" aria-label="'
                    + html.escape(re.sub('<[^>]+>', '', m[2])) + f'">{figura(nombre) if d["tipo"] == "figura" else ""}</div><figcaption>{m[3]}</figcaption>'
                    f'<script type="application/json" class="datos">{json.dumps(d, ensure_ascii=False, separators=(",", ":"))}</script></figure>')
        print(f'libro: aviso: {nombre} no tiene versión viva; va el SVG del PDF', file=sys.stderr)
        svg = open(os.path.join(PROY, 'diagramas', nombre + '.svg'), encoding='utf-8').read()
        svg = re.sub(r'<\?xml[^>]*>\s*', '', svg)
        n_lam[0] += 1
        pre = f'l{n_lam[0]}-'
        svg = re.sub(r'id="([^"]+)"', lambda x: f'id="{pre}{x[1]}"', svg)
        svg = re.sub(r'(url\(#|href="#)([^)"]+)', lambda x: f'{x[1]}{pre}{x[2]}', svg)
        svg = svg.replace('<svg ', '<svg role="img" aria-label="' + html.escape(re.sub('<[^>]+>', '', m[2])) + '" ', 1)
        return (f'<figure class="lamina"><button type="button" class="ampliar" aria-label="Ver a pantalla completa">'
                f'{svg}</button><figcaption>{m[3]}</figcaption></figure>')
    return re.sub(r'<figure>\s*<img src="\.\./diagramas/([\w]+)\.png" alt="([^"]*)" />\s*<figcaption[^>]*>(.*?)</figcaption>\s*</figure>',
                  fig, h, flags=re.S)


def tablas(h):
    return re.sub(r'(<table.*?</table>)', r'<div class="tabla">\1</div>', h, flags=re.S)


def secciones(h):
    """Ids s1, s2… en los títulos numerados; un filete con estrella entre secciones; capitular en el primer párrafo."""
    h = re.sub(r'<h2 id="[^"]*">(\d+)\. ', lambda m: f'<h2 id="s{m[1]}">{m[1]}. ', h)
    h = re.sub(r'<h2 id="[^"]*">Referencias del capítulo', '<h2 id="referencias">Referencias del capítulo', h)
    primero = [True]

    def orla(m):
        if primero[0]:
            primero[0] = False
            return m[0]
        return '<div class="orla" aria-hidden="true">✦</div>\n' + m[0]
    h = re.sub(r'<h2 ', orla, h)
    h = re.sub(r'(</h2>\s*)<p>(?=[A-Za-zÁÉÍÓÚÑ¿¡«]|<em>|<button type="button" class="nombre")', r'\1<p class="capitular">', h)
    return re.sub(r'^\s*<p>(?=[A-Za-zÁÉÍÓÚÑ¿¡«])', '<p class="capitular">', h, count=1)


# ── Las escenas ──
def atributos(s):
    return {k: html.unescape(v) for k, v in re.findall(r'data-([\w-]+)="([^"]*)"', s)}


def grupos_de(txt):
    return [g.strip() for g in txt.split('|')]


def pasos_de_parte(g):
    """Un grupo de `partes`: «a; b», encendidas juntas; «a > b; c», primero una cosa y luego otra, y la vista va detrás; «> a; b; c», se van
    sumando; «+» delante, con la vista en todo lo que se encenderá; «=», sin acercarse; «-», la lámina entera."""
    z, g = {'=': 'entera', '+': 'todos'}.get(g[:1]), g.lstrip('=+ ')
    suman = g.startswith('>')
    z = z or ('todos' if suman else None)
    v = [[n.strip() for n in p.split(';') if n.strip() not in ('', '-')] for p in g.lstrip('> ').split('>')]
    if suman:
        v = [v[0][:k + 1] for k in range(len(v[0]))]
    return {'v': v} | ({'z': z} if z else {})


def rotulo_de(tr):
    """Un Nombre de la lista como lo enseña una escena: [transliteración, árabe con vocales, glosa]."""
    x = PRINCIPAL.get(llano(tr))
    if not x:
        raise SystemExit(f'libro: «{tr}» no está en la lista')
    voc = next(y['voc'] for y in T['noventa']['nombres'] + T['noventa']['fuera'] if y['tr'] == x['tr'])
    return [x['tr'], voc, TEXTOS[x['tr']]['glosa']]


def salas():
    """Las salas de la galería del 15 §1.1: cada Nombre de la presencia de las presencias con su frase, los 99 primero y en el orden de la
    tradición; los que comparten frase, en la misma sala."""
    orden = {x['tr']: x['num'] for x in T['noventa']['nombres']}
    de = {}
    for tr in sorted((t for t in TEXTOS if 'futuhat100' in TEXTOS[t]), key=lambda t: (orden.get(t, 999), t)):
        de.setdefault(TEXTOS[tr]['futuhat100'], []).append(rotulo_de(tr))
    return [[ns, frase] for frase, ns in de.items()]


# las escenas que no siguen el texto: el lector las toca (sin párrafos dentro; escenas.js las arma)
def mano():
    """La mano del lector (4 §4): los 99 en el orden de trazado, con su valor, y los tres del texto primero."""
    sys.path.insert(0, os.path.join(PROY, 'scripts'))
    import alfabeto as A
    xs = sorted(T['noventa']['nombres'], key=lambda x: TRAZA['noventa'][x['tr']])
    return {'orden': [[x['n'], x['valor']] for x in xs], 'valor': A.VALOR,
            'primeros': [[x['tr'] for x in xs].index(tr) for tr in ('al-Muhaymin', 'al-Fattāḥ', 'al-Aḥad')]}


JUEGOS = {'presencias': ('Las presencias, de sala en sala', lambda: {'salas': salas()}),
          'traza': ('Traza un Nombre con las reglas', mano),
          'baraja': ('Baraja las letras de la tablilla', lambda: {})}
# las líneas de la escena «linea»: quién habla y cuándo (1 §5), y qué contesta (13 §5; el orden entre los extremos es del libro [P])
LINEAS = {
    'tiempo': {'de': 480, 'a': 2040, 'marcas': [500, 1000, 1500, 2000], 'filas': [
        ['Dionisio Areopagita', 490, 510, 'h. 500'], ['al-Kindī', 800, 870, 'm. h. 870'], ['Picatrix', 900, 1000, 's. X'],
        ['al-Gazālī', 1058, 1111, 'm. 1111'], ['Ibn ʿArabī', 1165, 1240, '1165–1240'], ['al-Būnī', 1165, 1225, 'm. 1225'],
        ['al-Tilimsānī', 1213, 1291, 'h. 1213–1291'], ['Agripa', 1486, 1535, '1486–1535'], ['Guénon y Burckhardt', 1900, 1999, 's. XX'],
        ['McGrath', 2000, 2027, 'hoy'], ['Meyer et al.', 2000, 2027, 'hoy'], ['los estudiosos', 1990, 2027, 'hoy']]},
    'postura': {'de': 0, 'a': 100, 'polos': ['solo lo que Dios ha dicho', 'también lo que se deriva'], 'filas': [
        ['al-Ašʿarī', 0, 8, 'pide para todo la autorización de la revelación'],
        ['Ibn ʿArabī', 10, 30, 'solo con lo que Dios se nombró a Sí mismo, y dos puertas abiertas: el verbo y el desvelamiento'],
        ['al-Gazālī', 35, 60, 'nombrar a Dios, no; describirlo con una cualidad verdadera, sí'],
        ['la tablilla', 20, 60, 'la lista que fijó la tradición, con Nombres que salen de un verbo'],
        ['al-Bāqillānī', 70, 88, 'todo lo que la razón admite y la revelación no prohíbe'],
        ['al-Kindī', 92, 100, 'los nombres de Dios se los atribuyen los hombres']]}}


# los adornos (docs/2027-01-01-adornos-diseno.md): bloques vacíos, sin texto; cada capítulo tiene los suyos en libro/adornos/NN.js. El «fondo» va una
# vez y vale para toda la página; la «pausa» es de día, y «noche», la misma con la página a oscuras
PAUSA = '<div class="pausa" aria-hidden="true"></div>'
ADORNOS = {'fondo': '', 'pausa': PAUSA,
           'noche': '<div class="pausa de-noche" aria-hidden="true"><div class="umbral entrada"></div><div class="umbral salida"></div></div>'}


def adorno(m, pag):
    tipo = atributos(m[1]).get('tipo')
    hay = set(re.findall(r'^  (\w+): \{', open(os.path.join(SAL, 'adornos', f'{pag}.js'), encoding='utf-8').read(), re.M))
    if m[2].strip() or (tipo if tipo != 'noche' else 'pausa') not in hay:
        raise SystemExit(f'libro: {pag}: adorno «{tipo}»: o no está en adornos/{pag}.js o lleva algo dentro')
    return ADORNOS.get(tipo, f'<div class="adorno" data-tipo="{tipo}" aria-hidden="true"></div>')


def guiones_adornos(pag, adornos):
    if not adornos:
        return ''
    datos = [f'adornos/{pag}_datos.js'] if os.path.exists(os.path.join(SAL, 'adornos', f'{pag}_datos.js')) else []
    return ''.join(f'<script src="{f}"></script>\n' for f in ['adornos.js', *datos, f'adornos/{pag}.js'])


def escena(m, pag, texto_plano, usadas):
    a = atributos(m[1])
    cuerpo = m[2]
    tipo = a.get('tipo')
    if tipo == 'lamina':   # los puntos de una lista son también párrafos de la escena
        cuerpo = re.sub(r'<li>(.*?)</li>', r'<p>\1</p>', re.sub(r'</?ul>', '', cuerpo), flags=re.S)
    ps = re.findall(r'<p[^>]*>.*?</p>', cuerpo, flags=re.S)
    donde = f'{pag}: escena «{tipo}»'
    lam = re.search(r'<figure>\s*<img src="\.\./diagramas/(\w+)\.png" alt="([^"]*)" />\s*<figcaption[^>]*>(.*?)</figcaption>\s*</figure>', cuerpo, flags=re.S)
    resto = re.sub(r'<p[^>]*>.*?</p>', '', cuerpo.replace(lam[0], '') if lam else cuerpo, flags=re.S).strip()
    if resto or bool(lam) != (tipo == 'lamina'):   # una escena solo lleva párrafos (y la «lamina», su imagen): lo demás se perdería
        raise SystemExit(f'libro: {donde}: lleva algo que no es un párrafo, o le falta su lámina: {resto[:90]}')
    if tipo == 'cita':
        txt = a.get('texto', '')
        if not txt or f'«{txt}' not in texto_plano:
            raise SystemExit(f'libro: {donde}: la cita «{txt[:60]}…» no está tal cual en el capítulo')
        return (f'<section class="escena cita"><blockquote><p>{html.escape(txt)}</p><footer>{html.escape(a.get("fuente", ""))}'
                f'</footer></blockquote></section>')
    if tipo in JUEGOS:
        if ps:
            raise SystemExit(f'libro: {donde}: no lleva párrafos')
        nombre, datos = JUEGOS[tipo]
        return (f'<section class="juego" data-juego="{tipo}" aria-label="{nombre}"><div class="caja"></div>'
                f'<script type="application/json" class="datos">{json.dumps(datos(), ensure_ascii=False)}</script></section>')
    if not ps:
        raise SystemExit(f'libro: {donde}: sin párrafos')
    tab = a.get('tablilla', 'noventa')
    if tab not in T:
        raise SystemExit(f'libro: {donde}: no hay tablilla «{tab}»')
    d = {'tipo': tipo, 'tab': tab}
    if tipo == 'trazado':
        x = nombre_de(tab, a.get('nombre', ''))
        d['n'] = x['n']
        if llano(x['tr']) in PRINCIPAL:
            usados_nombres.add(PRINCIPAL[llano(x['tr'])]['tr'])
    elif tipo == 'aparecen':
        orden = TRAZA.get(tab)
        ns = sorted(T[tab]['nombres'], key=lambda y: orden.get(y['tr'], 0)) if orden else T[tab]['nombres']
        d['orden'] = [y['n'] for y in ns]
    elif tipo == 'resaltar':
        gs = grupos_de(a.get('grupos', ''))
        if len(gs) != len(ps):
            raise SystemExit(f'libro: {donde}: {len(gs)} grupos para {len(ps)} párrafos')
        d['grupos'] = []
        for g in gs:
            ns, cs = [], []
            for tok in filter(None, (t.strip() for t in g.split(';'))):
                if re.fullmatch(r'\d+·\d+', tok):
                    cs.append(casilla(tab, tok))
                else:
                    y = nombre_de(tab, tok)
                    ns.append(y['n'])
                    if llano(y['tr']) in PRINCIPAL:
                        usados_nombres.add(PRINCIPAL[llano(y['tr'])]['tr'])
            d['grupos'].append({'ns': ns, 'cs': cs})
    elif tipo == 'tablillas':
        ids = grupos_de(a.get('ids', ''))
        if len(ids) != len(ps) or any(i not in T for i in ids):
            raise SystemExit(f'libro: {donde}: ids «{a.get("ids")}» no casan con {len(ps)} párrafos o no existen')
        d['ids'] = ids
        usadas.update(ids)
    elif tipo == 'letras':
        d['lado'], d['letras'] = T[tab]['lado'], letras_de(ps, donde, tab)
        # cada tarjeta acaba con el enlace a la ficha de su letra (la lectura «El alfabeto»); `ir`: la voz no lo lee
        abc = {x.get('letra'): j for j, x in enumerate(T['noventa']['lecturas'][0]['items'])}
        ps = [re.sub('</p>$', f' <a class="ir ficha-letra" href="../tablilla.html?l=0.{abc[x["l"]]}">Leer más en la ficha de la {x["nombre"]} →</a></p>', p.strip())
              for p, x in zip(ps, d['letras'])]
        del d['tab']
    elif tipo == 'cifras':
        vs, qs = grupos_de(a.get('valores', '')), grupos_de(a.get('quien', ''))
        if not (len(vs) == len(qs) == len(ps)):
            raise SystemExit(f'libro: {donde}: {len(vs)} valores, {len(qs)} rótulos y {len(ps)} párrafos')
        d['valores'] = [[int(v) for v in g.split(',')] for g in vs]
        d['quien'] = [[q.strip() for q in g.split(';')] for g in qs]
        if any(len(v) != len(q) for v, q in zip(d['valores'], d['quien'])):
            raise SystemExit(f'libro: {donde}: cada valor, con su rótulo')
        del d['tab']
    elif tipo == 'palabra':
        del d['tab']
        d['formas'] = []   # «letras ×3 = rótulo»: la forma dura tres partes de la lectura del párrafo; con comas, las letras no hacen palabra
        for g in grupos_de(a.get('formas', '')):
            fs = [re.fullmatch(r'(.+?)(?: ×(\d+))? = (.+)', f.strip()) for f in g.split('>')]
            if None in fs:
                raise SystemExit(f'libro: {donde}: una forma no es «letras = rótulo»: {g}')
            d['formas'].append([[f[1].split(), f[3]] for f in fs for _ in range(int(f[2] or 1))])
        if len(d['formas']) != len(ps):
            raise SystemExit(f'libro: {donde}: {len(d["formas"])} grupos de formas para {len(ps)} párrafos')
        if mal := [t for g in d['formas'] for ls, _ in g for t in ls if not re.fullmatch(r'\+?[\u0621-\u064a]|\([\u0621-\u064a]\)|,', t)]:
            raise SystemExit(f'libro: {donde}: no son una letra: {mal}')
    elif tipo == 'linea':
        del d['tab']
        d |= LINEAS[a.get('linea', '')]
        d['grupos'] = [[f[0] for f in d['filas']] if g.strip() == 'todos' else [n.strip() for n in g.split(';')] for g in grupos_de(a.get('grupos', ''))]
        if len(d['grupos']) != len(ps) or {n for g in d['grupos'] for n in g} - {f[0] for f in d['filas']}:
            raise SystemExit(f'libro: {donde}: {len(d["grupos"])} grupos para {len(ps)} párrafos, o alguien que no está en la línea')
    elif tipo == 'lenguas':   # «quién: qué llama; … = respuesta ×n > …», de un solo párrafo
        del d['tab']
        fs = [re.fullmatch(r'(.+) = (.+?)(?: ×(\d+))?', f.strip()) for f in a.get('voces', '').split('>')]
        if None in fs or len(ps) != 1:
            raise SystemExit(f'libro: {donde}: pide un párrafo y «quién: qué llama = respuesta»')
        d['voces'] = [[[v.strip().split(': ') for v in f[1].split(';')], f[2]] for f in fs for _ in range(int(f[3] or 1))]
    elif tipo == 'callan':
        del d['tab']
        d['nombres'] = [x['ar'] for x in T['noventa']['nombres']]
    elif tipo == 'contrarios':
        del d['tab']
        gs = [[t.strip() for t in g.split(';')] for g in grupos_de(a.get('parejas', ''))]
        if len(gs) != len(ps) or any(len(g) != 3 for g in gs):
            raise SystemExit(f'libro: {donde}: {len(gs)} parejas («A; B; gesto») para {len(ps)} párrafos')
        if falta := {g[2] for g in gs} - set(re.findall(r'^    (\w+): ', open(os.path.join(SAL, 'escenas.js'), encoding='utf-8').read().split('const GESTOS')[1].split('\n};')[0], re.M)):
            raise SystemExit(f'libro: {donde}: gestos que escenas.js no tiene: {sorted(falta)}')
        d['parejas'] = [{'a': rotulo_de(x), 'b': rotulo_de(y), 'gesto': z} for x, y, z in gs]
        d['medio'] = [x['ar'] for x in T['noventa']['nombres'] if x['tr'] not in ('al-Awwal', 'al-Ājir')]
    elif tipo == 'lamina':
        del d['tab']
        dibujo = figura(lam[1])
        hay = {html.unescape(n) for p in re.findall(r'data-p="([^"]*)"', dibujo) for n in p.split(';')}
        gs = grupos_de(a.get('partes', ''))
        if len(gs) != len(ps):
            raise SystemExit(f'libro: {donde}: {len(gs)} grupos de partes para {len(ps)} párrafos')
        d['partes'] = [pasos_de_parte(g) for g in gs]
        if falta := {n for g in d['partes'] for v in g['v'] for n in v} - hay:
            raise SystemExit(f'libro: {donde}: {lam[1]} no tiene las partes {sorted(falta)}; tiene {sorted(hay)}')
        d['max'] = float(a.get('max', 4))
        d['pie'] = html.unescape(re.sub('<[^>]+>', '', lam[3])).split('. ')[0].rstrip('.')
    else:
        raise SystemExit(f'libro: {donde}: tipo desconocido')
    if 'tab' in d:
        usadas.add(tab)
    pasos = ''.join(f'<section class="paso" data-i="{i}">{p}</section>' for i, p in enumerate(ps))
    fig = {'cifras': '<div class="cifra-fija"><div class="grande">0</div><div class="quien"></div><div class="regla"></div></div>',
           'letras': '<div class="letras-fija"></div>',   # la de las letras la llena libro.js; las nuevas, escenas.js
           'palabra': '<div class="palabra"></div>',
           'linea': '<div class="linea"></div>',
           'lenguas': '<div class="lenguas"></div>',
           'callan': '<div class="callan" aria-hidden="true"></div>',
           'contrarios': '<div class="contra"></div>',
           'lamina': lam and f'<div class="viva figura marco" role="img" aria-label="{html.escape(re.sub("<[^>]+>", "", lam[2]))}">{dibujo}</div>'
                     '<button type="button" class="ampliar ampliar-v" aria-label="Ver a pantalla completa">⤢</button>'}.get(tipo, '')
    noche = tipo == 'letras' or 'noche' in a
    entra, sale = ('<div class="umbral entrada"></div>', '<div class="umbral salida"></div>') if noche else ('', '')
    return (f'<div class="escena{" de-noche" if noche else ""}" data-tipo="{tipo}">{entra}<div class="fija">{fig}</div><div class="pasos">{pasos}</div>{sale}'
            f'<script type="application/json" class="datos">{json.dumps(d, ensure_ascii=False)}</script></div>')


usados_nombres = set()


def letras_de(ps, donde, tab='noventa'):
    """Las 29 letras del §9 del capítulo 2, una por párrafo («La alif (ا, I 65)…»), en el orden de la articulación, con
    lo que la escena muestra de cada una: de scripts/alfabeto.py, de elementos.DE (al-Būnī) y de la tablilla `tab`."""
    sys.path.insert(0, os.path.join(PROY, 'scripts'))
    import alfabeto as A, elementos as E
    grid, out = T[tab]['tablilla'], []
    for p in ps:
        m = re.search(r'<strong>La [^<]+</strong> \(([\u0600-\u06FF])', p)
        if not m:
            raise SystemExit(f'libro: {donde}: un párrafo sin su letra («La … (ل, I nn)»): {re.sub("<[^>]+>", "", p)[:60]}…')
        l, f = m[1], A.FUT.get(m[1], {})
        cs = [[r, k] for r, fila in enumerate(grid) for k, x in enumerate(fila) if x == l]
        n = re.search(r'está en (\d+) casillas', p)
        if (int(n[1]) if n else 0 if 'no tiene casilla propia' in p else -1) != len(cs):
            raise SystemExit(f'libro: {donde}: la {l} está en {len(cs)} casillas y su párrafo dice otra cosa')
        al = A.ALIENTO.get(l)
        out.append({'l': l, 'nombre': A.NOMBRE.get(l), 'valor': A.VALOR.get(l), 'mundo': A.MUNDO.get(l), 'clase': A.CLASE.get(l),
                    'puntos': A.PUNTOS.get(l, 0), 'rango': f.get('rango'), 'esferas': f.get('esferas'), 'fut': f.get('elementos', []),
                    'iguales': bool(f.get('iguales')), 'deducido': bool(f.get('deducido')), 'buni': E.DE.get(l),
                    'aliento': {k: al[k] for k in ('ar', 'tr', 'grado')} if al else None, 'basait': A.BASAIT.get(l, ''), 'casillas': cs})
    if [x['l'] for x in out] != list(A.ARTICULACION):
        raise SystemExit(f'libro: {donde}: las letras no son las 29 en el orden de la articulación ({A.ARTICULACION})')
    return out


def todos_los_nombres():
    """Los 270: [n, árabe, glosa, valor, si está entre los 99, la consulta de su ficha en la tablilla (n= o f=)]."""
    en99 = {x['tr']: x['n'] for x in T['noventa']['nombres']}
    q = lambda x: f"n={en99[x['tr']]}" if x['tr'] in en99 else f"f={FUERA[x['tr']]}"
    voc = {x['tr']: x['voc'] for x in T['noventa']['nombres'] + T['noventa']['fuera']}   # el árabe con vocales, para la cabecera
    return {x['tr']: [en99.get(x['tr'], x.get('n')), x['ar'], GLOSA.get(x['tr'], ''), x['valor'], x['tr'] in en99, q(x), voc[x['tr']]] for x in LI}


def datos_tablilla(tab):
    t = T[tab]
    return {'titulo': t.get('titulo', ''), 'corto': t.get('corto', ''), 'lado': t['lado'], 'grid': t['tablilla'], 'orla': t.get('orla') or [],
            'nombres': {str(x['n']): [x['camino'], x['color']] for x in t['nombres']}}


# ── Las páginas ──
def cabeza(titulo):
    return f'''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{html.escape(titulo)} · Tabula Nominum</title>
<link rel="stylesheet" href="libro.css">
<script>/* el tema, antes de pintar: el elegido (el mismo de la tablilla) o, si no, el del sistema */
try {{ document.documentElement.dataset.tema = localStorage.getItem('tema') || (matchMedia('(prefers-color-scheme: dark)').matches ? 'oscuro' : 'claro'); }} catch (e) {{}}</script>
</head>
'''


ICO_VOZ = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9v6h4l5 4V5L8 9zm11.5 3a3.5 3.5 0 0 0-2-3.2v6.4a3.5 3.5 0 0 '
           '0 2-3.2zM13.5 4.2v2.1a6 6 0 0 1 0 11.4v2.1a8 8 0 0 0 0-15.6z"/></svg>')


def barra(donde):
    return f'''<div class="barra" id="barra">
  <button type="button" class="redondo ind" id="ind" aria-label="Índice">☰</button>
  <a class="donde" href="index.html">{donde}</a>
  <button type="button" class="redondo voz" id="voz" aria-pressed="false" aria-label="Voz: leer en voz alta desde aquí" title="Voz: leer en voz alta desde aquí" hidden>{ICO_VOZ}</button>
  <button type="button" class="redondo tema" id="tema" aria-label="Tema oscuro" aria-pressed="false"></button>
</div>
<div class="avance" aria-hidden="true"><i id="avance"></i></div>
'''


def secciones_md(f):
    """Las secciones numeradas de un capítulo (sus «## N. Título»), para los índices: [(N, título en html)]."""
    md = open(os.path.join(LIBRO, f), encoding='utf-8').read()
    return [(m[1], re.sub(r'\*([^*]+)\*', r'<i>\1</i>', html.escape(m[2].strip())))
            for m in re.finditer(r'^## (\d+)\. (.+)$', md, flags=re.M)]


def plegable(i, f, num_, abierto=False):
    """La flecha que despliega las secciones de un capítulo y su lista (en el índice ☰ y en la portada); '' sin secciones."""
    ss = secciones_md(f)
    if not ss:
        return ''
    return (f'<button type="button" class="desplegar" aria-expanded="{"true" if abierto else "false"}" '
            f'aria-label="Las secciones del capítulo {num_}"></button><ol class="secciones"{"" if abierto else " hidden"}>'
            + ''.join(f'<li><a href="{i}.html#s{n}"><span>{n}</span><span class="t-s">{t}</span></a></li>' for n, t in ss) + '</ol>')


def indice_html(pags, actual=None):
    P = partes()
    out, parte = ['<ol class="indice">'], None
    for (i, f, k, tit, tipo) in pags:
        p = P.get(k) if tipo == 'capitulo' else ('Apéndices', '')
        if p != parte:
            parte = p
            if p:
                out.append(f'<li class="parte">{p[0]}{" · " + p[1] if p[1] else ""}</li>')
        num_ = str(k) if tipo == 'capitulo' else k
        pl = plegable(i, f, num_, i == actual) if tipo == 'capitulo' else ''
        cl = ' '.join(c for c in ('actual' if i == actual else '', 'con-secc' if pl else '') if c)
        out.append(f'<li{f" class=\"{cl}\"" if cl else ""}><a href="{i}.html"><span>{num_}</span>{html.escape(tit)}</a>{pl}</li>')
    return ''.join(out) + '</ol>'


def pagina(pag, pags, por):
    i, f, k, tit, tipo = pag
    # las marcas [E] … [X] se quedan en el markdown, para auditar, y no se muestran (decisión del usuario, 2026-12-22)
    md = re.sub(r' ?\*\*\[[EDPOX]\]\*\*|<!--.*?-->\n?', '', open(os.path.join(LIBRO, f), encoding='utf-8').read(), flags=re.S)
    assert not re.search(r'\[[EDPOX]\]', md), f'{f}: una marca que no va en negrita'
    texto_plano = plano(md)
    ids = {p[0] for p in pags}
    usados, usadas, n_lam = set(), set(), [0]
    h = pandoc(md)
    h = re.sub(r'<!--.*?-->', '', h, flags=re.S)
    h = re.sub(r'<h1[^>]*>.*?</h1>\s*', '', h, count=1, flags=re.S)
    h = re.sub(r'<div class="solo-pdf">.*?</div>', '', h, flags=re.S)   # ::: solo-pdf: lo que la web ya muestra de otro modo
    h = re.sub(r'<div class="escena"([^>]*)>(.*?)</div>', lambda m: escena(m, i, texto_plano, usadas), h, flags=re.S)
    adornos = re.findall(r'<div class="adorno" data-tipo="(\w+)"', h)
    h = re.sub(r'<div class="adorno"([^>]*)>(.*?)</div>', lambda m: adorno(m, i), h, flags=re.S)
    h = nombres_y_marcas(h, usados)
    h = notas(laminas(tablas(secciones(h)), n_lam, usadas))
    h = re.sub(r'(<div class="(?:adorno|pausa)[^\n]*</div>\s*)<div class="orla" aria-hidden="true">✦</div>\n', r'\1', h)   # el adorno hace de orla
    # lo que copia la salida exacta de pandoc 3.1 (escenas, notas, láminas): si otra versión la cambia, que falle aquí
    if h.count('<div class="escena') != h.count('<div class="fija">'):
        raise SystemExit(f'libro: {i}: una escena sin convertir (¿un bloque con id u otra clase, o un div dentro?)')
    for resto, que in (('footnote', 'una nota'), ('../diagramas/', 'una lámina')):
        if resto in h:
            raise SystemExit(f'libro: {i}: {que} sin convertir; ¿cambió la salida de pandoc?')
    h = por_texto(h, ids - {i})   # un capítulo no se enlaza a sí mismo: su «capítulo 2» es el de otra obra
    h = re.sub(r'<p>(<span lang="ar" dir="rtl">[^<]*</span>)</p>', r'<p class="ar-sola">\1</p>', h)
    usados |= {x for x in usados_nombres}
    po = por.get(i, {})
    if 'entrada' in po and plano(po['entrada']) not in texto_plano:
        raise SystemExit(f'libro: {i}: la entrada de la portada no está tal cual en el texto: «{po["entrada"]}»')
    gig = po.get('gigante', '')
    if gig and not re.fullmatch(r'[\u0660-\u0669]+', gig) and gig not in md:
        raise SystemExit(f'libro: {i}: la palabra de la portada, {gig}, no está en el capítulo')
    numero = f'{k:02d}' if tipo == 'capitulo' else k
    rubrica = '' if tipo == 'capitulo' else '<p class="rub">Apéndice</p>'
    sig = pags[pags.index(pag) + 1] if pag != pags[-1] else None
    ant = pags[pags.index(pag) - 1] if pag != pags[0] else None
    pie = ('<nav class="sigue">' +
           (f'<a class="siguiente" href="{sig[0]}.html"><small>Sigue</small><span>{sig[2] if sig[4] == "capitulo" else "Apéndice " + sig[2]} · '
            f'{html.escape(sig[3])}</span><b>→</b></a>' if sig else '<a class="siguiente" href="index.html"><small>Fin</small><span>Volver al índice</span><b>↑</b></a>') +
           (f'<a class="anterior" href="{ant[0]}.html">← {html.escape(ant[3])}</a>' if ant else '') + '</nav>')
    datos = {'tablillas': {t: datos_tablilla(t) for t in sorted(usadas)},
             'nombres': todos_los_nombres()}
    donde = f'{k} · {tit}' if tipo == 'capitulo' else f'Apéndice {k} · {tit}'
    portada = (f'<header class="portada"><span class="gigante" lang="ar" dir="rtl">{gig}</span>{rubrica}<p class="num">{numero}</p>'
               f'<h1>{html.escape(tit)}</h1><div class="filete"></div>'
               + (f'<p class="entr">{html.escape(po["entrada"])}</p>' if po.get('entrada') else '')
               + '<p class="baja" aria-hidden="true">Desliza</p></header>')
    cuerpo = '<body class="pagina-libro"' + (' data-fondo="1"' if 'fondo' in adornos else '') + '>\n'
    return (cabeza(donde) + cuerpo + barra(html.escape(donde)) + portada +
            f'<main class="texto" id="texto">\n{h}\n</main>\n{pie}\n' + comun(pags, i, datos) +
            guiones_adornos(i, adornos) + '</body>\n</html>\n')


def comun(pags, actual, datos):
    return (f'<div class="hoja-baja" id="hoja" role="dialog" aria-label="Ficha" hidden><button type="button" class="atras" aria-label="Volver a la ficha anterior" hidden>←</button><button type="button" class="cerrar" aria-label="Cerrar">×</button><div class="cuerpo"></div></div>\n'
            f'<template id="t-indice"><h3>Índice</h3><p class="volver"><a href="index.html">El libro</a> · <a href="../tablilla.html">La tablilla</a> · <a href="../grafo.html">El mapa de los Nombres</a> · <a href="../esfera.html">La esfera de los Nombres</a></p>'
            f'{indice_html(pags, actual)}</template>\n'
            f'<script type="application/json" id="datos-libro">{json.dumps(datos, ensure_ascii=False, separators=(",", ":"))}</script>\n'
            f'<script>const SITIO = {json.dumps(SITIO)};</script>\n<script src="../ficha.js"></script>\n<script src="../coran.js"></script>\n<script src="../voz.js"></script>\n<script src="escenas.js"></script>\n<script src="libro.js"></script>\n')


def portada_libro(pags, por):
    usados_nombres.clear()
    # la tapa: la tablilla de los 99, con su orla de letras solares y lunares (desde el 2026-12-22; el libro gira alrededor de ella)
    datos = {'tablillas': {'noventa': datos_tablilla('noventa')}, 'nombres': todos_los_nombres()}
    orden = [y["n"] for y in sorted(T["noventa"]["nombres"], key=lambda y: TRAZA["noventa"][y["tr"]])]
    assert len(orden) == 99 and len(datos['tablillas']['noventa']['orla']) == 4
    escena_ = (f'<div class="escena tapa" data-tipo="aparecen"><div class="fija"></div><div class="pasos"></div>'
               f'<script type="application/json" class="datos">{json.dumps({"tipo": "aparecen", "tab": "noventa", "orden": orden})}</script></div>')
    filas = []
    for (i, f, k, tit, tipo) in pags:
        po = por.get(i, {})
        n_ = f'{k:02d}' if tipo == 'capitulo' else k
        pl = plegable(i, f, k) if tipo == 'capitulo' else ''
        filas.append(f'<li{" class=\"con-secc\"" if pl else ""}><a href="{i}.html"><span class="n">{n_}</span><span class="t">{html.escape(tit)}</span>'
                     + (f'<span class="e">{html.escape(po["entrada"])}</span>' if po.get('entrada') and tipo == 'capitulo' else '') + f'</a>{pl}</li>')
    P = partes()
    cuerpo, parte = [], 0   # 0: ninguna lista abierta aún (None es «sin parte», el capítulo 1)
    for (pg, fila) in zip(pags, filas):
        p = P.get(pg[2]) if pg[4] == 'capitulo' else ('Apéndices', '')
        if p != parte:
            if cuerpo:
                cuerpo.append('</ol>')
            parte = p
            cuerpo.append(f'<h2>{p[0]}{"<small>" + p[1] + "</small>" if p[1] else ""}</h2><ol class="capitulos">' if p else '<ol class="capitulos">')
        cuerpo.append(fila)
    cuerpo.append('</ol>')
    return (cabeza('El libro') + '<body class="pagina-libro portada-libro">\n' + barra('Tabula Nominum') +
            f'<header class="portada tapa-libro">{escena_}<div class="titulos"><p class="num">Tabula Nominum</p><h1>La tabla de los Nombres de Dios</h1>'
            f'<div class="filete"></div><p class="botones"><a class="destacado" href="../tablilla.html">La tablilla</a>'
            f'</p></div><p class="baja" aria-hidden="true">Desliza</p></header>'
            f'<main class="texto indice-libro" id="texto">{"".join(cuerpo)}</main>\n' + comun(pags, None, datos) + '</body>\n</html>\n')



# lo que pinta ../ficha.js (la ficha de la tablilla) de los campos de TEXTOS
FICHA = ('significado', 'letras_txt', 'elementos', 'letras_datos', 'planeta', 'rel', 'cielo_prop', 'cartas', 'awrad', 'jawshan',
         'jawshan_raiz', 'futuhat', 'futuhat100', 'kasf', 'til', 'meyer', 'meyer_raiz', 'juntos', 'contrario', 'coran_u', 'abadila', 'lecturas', 'etim')


def fichas():
    """Lo que necesita la ficha de cada Nombre en el libro web (libro/fichas.json, que se pide al abrir la primera): sus
    campos de TEXTOS, que libro.js pinta con ../ficha.js, como la tablilla; su sello (camino y color) y, si está fuera de la
    tablilla, por qué."""
    out = {}
    en99 = {x['tr']: x for x in T['noventa']['nombres']}
    fuera = {x['tr']: x for x in T['noventa']['fuera']}
    por_n = {x['n']: x['tr'] for x in T['noventa']['nombres']}
    for x in LI:
        t, y = TEXTOS.get(x['tr']) or fuera.get(x['tr'], {}), en99.get(x['tr'], {})   # los cuatro del Corán, sin TEXTOS
        out[x['tr']] = {k: t[k] for k in FICHA if t.get(k)} | {'c': y.get('camino'), 'k': y.get('color')} | \
            ({'toca': [por_n[n] for n in y['toca']]} if y else {'porque': fuera[x['tr']]['porque']}) | \
            ({'coran': CORAN['nombres'][x['tr']]} if x['tr'] in CORAN['nombres'] else {}) | \
            ({'cercanos': CERCANOS[x['tr']]} if x['tr'] in CERCANOS else {})
    # cada uno con alguna fuente: las síntesis (el cap. 558, al-Tilimsānī, Meyer et al.), el Kašf o, los del Ŷawšan, su texto
    sin = [t for t, v in out.items() if not any(v.get(k) for k in ('futuhat', 'kasf', 'til', 'meyer', 'significado'))]
    assert len(out) == len(PRINCIPAL) == 270 and len(sin) == 4, sin   # los cuatro del Corán, pendientes
    return out


def pagina_datos(pags):
    """Algunos datos: las cifras (con las letras) y las curiosidades, que pinta datos.js con ../lista.js (de lista.py)."""
    return (cabeza('Algunos datos').replace('</head>', '<link rel="stylesheet" href="datos.css">\n</head>') +
            '<body class="pagina-libro pagina-datos">\n' + barra(f'Apéndice {DATOS[2]} · Algunos datos') +
            f'<main><header class="cab-datos"><p class="rub">Apéndice {DATOS[2]}</p><h1>Algunos datos</h1><div class="filete"></div>'
            '<p class="entr">Las cifras de la tablilla, sus letras y algunas curiosidades.</p>'
            '<nav class="vistas" id="vistas" aria-label="Los datos"></nav></header><div class="listado" id="listado" aria-live="polite"></div></main>\n' +
            comun(pags, 'datos', {'tablillas': {}, 'nombres': {}}) + '<script src="../lista.js"></script>\n<script src="datos.js"></script>\n</body>\n</html>\n')


def pagina_imprimir(pags):
    """Para imprimir: el cuadro y el afiche (arte/imprimir/, de imprimir.py), con su vista previa y su PDF."""
    imp = os.path.join(SAL, '..', 'imprimir')
    mb = lambda n: f'{os.path.getsize(os.path.join(imp, n + ".pdf")) / 1e6:.1f}'.replace('.', ',') + ' MB'

    # cada enlace lleva la huella del archivo: si imprimir.py lo rehace, el navegador no se queda con la copia vieja
    v = lambda a: hashlib.md5(open(os.path.join(imp, a), 'rb').read()).hexdigest()[:8]

    def lamina(n, alt, pie):
        pdf, jpg = f'../imprimir/{n}.pdf?v={v(n + ".pdf")}', f'../imprimir/{n}.jpg?v={v(n + ".jpg")}'
        return (f'<figure class="impresa"><a href="{pdf}"><img src="{jpg}" '
                f'loading="lazy" alt="{alt}"></a><figcaption>{pie} <a href="{pdf}">PDF</a>, {mb(n)}.</figcaption></figure>')
    texto = ('<p>Dos láminas de la tablilla de los noventa y nueve, para imprimir. Las dos llevan la misma figura: la tablilla, '
             'las letras sueltas sobre el fondo y los caminos en curva. Donde varios Nombres pasan por el mismo tramo, el trazo '
             'se dibuja una vez, y donde se separan, se abre en dos curvas. Alrededor, los 171 Nombres de la lista que no están en '
             'la tablilla, en el orden de la lista, en dos anillos entrecruzados, uno sí y otro no. Por fuera de todo, como marco, '
             'la orla: las letras solares, arriba y abajo, y las lunares, a los lados. En las esquinas, las letras son estrellas '
             'que, una esquina tras otra, forman la basmala, <i>bism</i>, <i>Allāh</i>, <i>al-Raḥmān</i> y <i>al-Raḥīm</i>, con sus '
             'diecinueve letras.</p>' +
             lamina('cuadro', 'El cuadro: la tablilla de los noventa y nueve sobre lapislázuli, con los 171 de fuera en dos anillos entrecruzados, la orla como marco y cuatro constelaciones en las esquinas',
                    'El cuadro, de 60 × 60 cm, en lapislázuli y oro, con las letras solares de la orla en oro y las lunares en plata.') +
             lamina('afiche', 'El afiche: la misma figura en papel, con la lista de los 270 Nombres',
                    'El afiche, A0 (84,1 × 118,9 cm): la misma figura en papel, y debajo un texto que explica la orla y las '
                    'constelaciones; a sus lados, los noventa y nueve, cada uno con su '
                    'número en la tradición, su sello y sus casillas, y debajo los 171 de fuera, por su número en la lista. De cada '
                    'Nombre da el árabe, cómo se lee, qué significa y dónde se encuentra.') +
             '<p>Los PDF son vectoriales: se imprimen nítidos a su tamaño y a otros mayores.</p>')
    k = IMPRIMIR[2]
    return (cabeza(f'Apéndice {k} · Para imprimir') + '<body class="pagina-libro">\n' + barra(f'Apéndice {k} · Para imprimir') +
            f'<header class="portada"><span class="gigante" lang="ar" dir="rtl">٩٩</span><p class="rub">Apéndice</p><p class="num">{k}</p>'
            '<h1>Para imprimir</h1><div class="filete"></div><p class="entr">La tablilla de los noventa y nueve, para enmarcar o '
            'para estudiar.</p><p class="baja" aria-hidden="true">Desliza</p></header>'
            f'<main class="texto" id="texto">\n{texto}\n</main>\n<nav class="sigue"><a class="siguiente" href="index.html"><small>Fin</small>'
            '<span>Volver al índice</span><b>↑</b></a></nav>\n' + comun(pags, 'imprimir', {'tablillas': {}, 'nombres': {}}) +
            '</body>\n</html>\n')


def main():
    os.makedirs(SAL, exist_ok=True)
    json.dump(fichas(), open(os.path.join(SAL, 'fichas.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    pags, por = paginas() + [DATOS, IMPRIMIR], portadas()
    faltan = [p[0] for p in pags if p[0] not in por and p[1]]
    if faltan:
        raise SystemExit(f'libro: faltan portadas en arte/significados/portadas.md: {faltan}')
    hechas = []
    for p in pags:
        if not p[1]:   # DATOS e IMPRIMIR, que no salen de un .md: los hacen pagina_datos y pagina_imprimir
            continue
        usados_nombres.clear()
        open(os.path.join(SAL, p[0] + '.html'), 'w', encoding='utf-8').write(pagina(p, pags, por))
        hechas.append(p[0])
    open(os.path.join(SAL, 'index.html'), 'w', encoding='utf-8').write(portada_libro(pags, por))
    open(os.path.join(SAL, 'datos.html'), 'w', encoding='utf-8').write(pagina_datos(pags))
    open(os.path.join(SAL, 'imprimir.html'), 'w', encoding='utf-8').write(pagina_imprimir(pags))
    for f in os.listdir(SAL):   # lo que ya no es una página del libro
        if re.fullmatch(r'(\d\d|[a-z])\.html', f) and f[:-5] not in hechas:
            os.remove(os.path.join(SAL, f))
    escenas = sum(open(os.path.join(SAL, p + '.html'), encoding='utf-8').read().count('class="escena') for p in hechas)
    print(f'libro: {len(hechas)} páginas y el índice, {escenas} escenas')


if __name__ == '__main__':
    main()
