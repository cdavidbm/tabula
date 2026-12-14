# La forma de la palabra (el patrón, wazn) de cada Nombre: las letras de su raíz, puestas f ʿ l sobre su transliteración
# (la de Nomina Dei). Las raíces débiles, con hamza o dobles no dejan ver las tres letras: la superficie que queda se lleva
# a su patrón por las reglas de la gramática clásica (SUPERFICIE). lista.py lo coteja con la categoría y la forma verbal
# que el Corpus Árabe Coránico da al lema de cada Nombre (datos/lemas_nombres.json). Uso: python3 arte/formas.py (prueba)
import re

LAT = dict(zip('بتثجحخدذرزسشصضطظعغفقكلمنهوي', ['b', 't', 'ṯ', 'ŷ', 'ḥ', 'j', 'd', 'ḏ', 'r', 'z', 's', 'š', 'ṣ', 'ḍ', 'ṭ', 'ẓ',
                                             'ʿ', 'g', 'f', 'q', 'k', 'l', 'm', 'n', 'h', 'w', 'y']))
LAT.update({c: 'ʾ' for c in 'اأإآؤئء'})
F = 'fʿl'

# superficie → patrón, por regla (y en qué Nombres se ve)
SUPERFICIE = {
    'fāʿī': 'fāʿil',       # la tercera débil cae tras la i del participio: wālin, bāqin (al-Bāqī, al-Hādī, al-Wālī…)
    'faʿī': 'faʿīl',       # la tercera débil se funde con la ī de faʿīl: waliyy, ʿaliyy, ganiyy (al-Walī, al-ʿAlī…)
    'mufʿī': 'mufʿil',     # la tercera débil, en el participio de la IV: mugnin, muḥyin (al-Mugnī, al-Muḥyī…)
    'mufaʿʿī': 'mufaʿʿil',  # en el de la II: muzakkin (al-Muzakkī)
    'muftaʿī': 'muftaʿil',  # en el de la VIII: mubtalin (al-Mubtalī)
    'mutafāʿī': 'mutafāʿil',  # en el de la VI: mutaʿālin (al-Mutaʿālī)
    'mafʿā': 'mafʿal',     # la tercera débil tras la a: mawlā (al-Mawlā)
    'mufīl': 'mufʿil',     # la segunda débil se vuelve ī en el participio de la IV: mubīn, mumīt (al-Mubīn, al-Muŷīb…)
    'fūl': 'fuʿl',         # la segunda débil, ū: nūr (al-Nūr)
    'fayyūl': 'fayʿūl',    # la segunda débil, asimilada a la y del molde: qayyūm (al-Qayyūm)
    'faʿull': 'faʿūl',     # la tercera débil se funde con la ū de faʿūl: ʿafuww (al-ʿAfuww)
    'mufiʿl': 'mufʿil',    # raíz doble en el participio de la IV: muʿizz, muḏill (al-Muʿizz, al-Muḏill, al-Muḍill)
    'fāʿl': 'fāʿil',       # raíz doble en el de la I: ḍārr (al-Ḍārr)
    'faʿill': 'faʿīl',     # la tercera débil, fundida con la ī: qawiyy (al-Qawiyy)
    'āʿil': 'fāʿil',       # la hamza inicial no se transcribe: ājir, ākhir (al-Ājir)
    'aʿal': 'faʿal',       # aḥad (al-Aḥad)
    'iʿāl': 'fiʿāl',       # ilāh (al-Ilāh al-Wāḥid)
    'aʿʿal': 'afʿal',      # awwal, el comparativo afʿal, con la segunda fundida en la doble (al-Awwal)
    'faʿʿil': 'fayʿil',    # la segunda débil, asimilada a la y del molde: ṭayyib, como sayyid y mayyit (al-Ṭayyib)
}
CONOCIDOS = {'fāʿil', 'faʿīl', 'faʿʿāl', 'faʿūl', 'faʿlān', 'faʿl', 'faʿal', 'faʿil', 'fuʿl', 'fiʿāl', 'faʿāl', 'fuʿʿūl',
             'fayʿūl', 'afʿal', 'mafʿal', 'ifʿāl', 'mufʿil', 'mufaʿʿil', 'muftaʿil', 'mutafaʿʿil', 'mutafāʿil', 'mufayʿil',
             'fayʿil', 'faʿīla', 'fiʿl'}
ESPECIALES = {'al-Muhaymin': 'mufayʿil'}   # la h por la hamza de ʾ-m-n (Apéndice G); con h-m-n (el sitio), el mismo molde


def superficies(palabra, raiz):
    """Todas las lecturas de la palabra con f ʿ l en lugar de las letras de la raíz, en orden: [(radicales que no se ven,
    superficie)]. La débil (w, y) o la hamza puede no verse; la letra doble seguida es la segunda geminada (faʿʿāl) o, si la
    raíz es doble, la segunda y la tercera."""
    r = [LAT[c] for c in raiz]
    def ir(i, k):
        if i == 3:
            return [(0, palabra[k:])]
        out = []
        if k < len(palabra) and palabra[k] == r[i]:
            j = k + 1
            if j < len(palabra) and palabra[j] == r[i]:
                out += [(a, F[i] * 2 + x) for a, x in ir(i + 1, j + 1)]   # geminada
            out += [(a, F[i] + x) for a, x in ir(i + 1, j)]
        if k < len(palabra):   # una letra del molde (vocal, prefijo): se copia
            out += [(a, palabra[k] + x) for a, x in ir(i, k + 1)]
        if r[i] in 'wyʾ':   # la débil o la hamza que no se ve
            out += [(a + 1, x) for a, x in ir(i + 1, k)]
        return out
    return ir(0, 0)


def patron(tr, raiz):
    """El patrón del Nombre (str) o None (Allāh, los compuestos sin raíz). En los compuestos, el de la palabra que lleva la
    raíz (Ŷalāl o Ikrām, Šadīd…)."""
    if tr in ESPECIALES:
        return ESPECIALES[tr]
    if not raiz or tr == 'Allāh':
        return None
    for w in re.sub(r'\b(al-|l-|wa-l-)', '', tr).split():
        if w in ('Ḏū', 'wa'):
            continue
        ls = [(a, SUPERFICIE.get(x, x)) for a, x in superficies(w.lower(), raiz.split())]
        if ls:   # la que menos radicales oculta; a igualdad, un molde conocido (el prefijo mu- no es la raíz)
            return min(ls, key=lambda ax: (ax[0], ax[1] not in CONOCIDOS))[1]
    return None


if __name__ == '__main__':
    PRUEBA = {('al-Raḥīm', 'ر ح م'): 'faʿīl', ('al-Gaffār', 'غ ف ر'): 'faʿʿāl', ('al-Wālī', 'و ل ي'): 'fāʿil',
              ('al-Walī', 'و ل ي'): 'faʿīl', ('al-Mugnī', 'غ ن ي'): 'mufʿil', ('al-Mubīn', 'ب ي ن'): 'mufʿil',
              ('al-Qayyūm', 'ق و م'): 'fayʿūl', ('al-Nūr', 'ن و ر'): 'fuʿl', ('al-ʿAfuww', 'ع ف و'): 'faʿūl',
              ('al-Muʿizz', 'ع ز ز'): 'mufʿil', ('al-Ṭayyib', 'ط ي ب'): 'fayʿil', ('al-Aqrab', 'ق ر ب'): 'afʿal',
              ('al-Jalīfa', 'خ ل ف'): 'faʿīla', ('al-Witr', 'و ت ر'): 'fiʿl', ('al-Sajī', 'س خ و'): 'faʿīl', ('al-Ḥayiyy', 'ح ي ي'): 'faʿīl', ('al-Mutaʿālī', 'ع ل و'): 'mutafāʿil', ('al-Ḥayy', 'ح ي ي'): 'faʿl',
              ('al-Rabb', 'ر ب ب'): 'faʿl', ('al-Mawlā', 'و ل ي'): 'mafʿal', ('al-Ājir', 'أ خ ر'): 'fāʿil',
              ('al-Aḥad', 'أ ح د'): 'faʿal', ('al-Quddūs', 'ق د س'): 'fuʿʿūl', ('Ḏū l-Ŷalāl wa-l-Ikrām', 'ك ر م'): 'ifʿāl',
              ('al-Muhaymin', 'أ م ن'): 'mufayʿil', ('Allāh', 'أ ل ه'): None, ('al-Ḥannān', 'ح ن ن'): 'faʿʿāl',
              ('al-Mumīt', 'م و ت'): 'mufʿil', ('al-Mumtaḥin', 'م ح ن'): 'muftaʿil', ('al-Qawiyy', 'ق و ي'): 'faʿīl',
              ('al-Ḍārr', 'ض ر ر'): 'fāʿil', ('al-Awwal', 'أ و ل'): 'afʿal', ('al-Ŷalīl', 'ج ل ل'): 'faʿīl'}
    assert set(SUPERFICIE.values()) <= CONOCIDOS and set(ESPECIALES.values()) <= CONOCIDOS
    mal = {k: (patron(*k), v) for k, v in PRUEBA.items() if patron(*k) != v}
    assert not mal, mal
    print('formas: bien')
