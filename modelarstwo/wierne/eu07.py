"""Lokomotywa elektryczna EU07 (Pafawag 4E), zwana Siódemką. Wymaga FreeCAD.

Kształt pochodzi z tabeli eu07_wymiary.py. Pudło jest skorupą z otworami okien i żaluzji, w którą
od spodu wchodzi czarny blok wnętrza; dach, pantografy i ślizgacze są osobnymi częściami.
"""
import Part

from ..bryly import V, krzywa, plyta, pudlo, scal, walec, zaokraglij
from ..jezyk import T
from . import eu07_wymiary as W
from .tabor import KOLORY, Element, Lok, Miara, reflektor, wneka, zloz

__all__ = ['zbuduj', 'LOK']

DLUGOSC = W.DLUGOSC
PUDLO = DLUGOSC - 2 * W.ZDERZAK


def _polowa_obrysu():
    """Połowa obrysu ostoi z góry w układzie lokomotywy, od czoła do czoła."""
    przod = [(W.ZDERZAK + x, y) for x, y in W.OBRYS]
    return tuple(przod + [(DLUGOSC - x, y) for x, y in reversed(przod)])


LOK = Lok(DLUGOSC, W.KATALOG['szerokość'], W.PODLOGA, W.PODLOGA - W.SPOD_PUDLA, W.CZOPY, W.KATALOG['baza wózka'], W.KATALOG['koło'],
          W.SKRZYNIE[0], tarcza=(620.0, 420.0), obrys=_polowa_obrysu(), odgarniacz=W.ODGARNIACZ,
          sprezyny=((-230.0, 270.0, 520.0), (230.0, 270.0, 520.0)))
ZIELONY, CIEMNY, SZARY, CZARNY, CZERWONY = (0.45, 0.72, 0.24), (0.05, 0.42, 0.26), (0.45, 0.46, 0.45), (0.10, 0.11, 0.12), (0.62, 0.16, 0.12)


# --- pudło ----------------------------------------------------------------------

def _obrys_na(z):
    """Połowa obrysu czoła i kabiny na wysokości z: wyżej czoło się cofa, a jego naroża zbliżają do osi."""
    (x0, y0), (x1, y1), (x2, y2) = W.OBRYS
    c = _lamana(W.COFNIECIE, z)
    return (x0 + c, y0), (x1 + c, y1 - _lamana(W.ZWEZENIE, z)), (x2 + c, y2)


def _obrys_pudla(m, z, d):
    """Drut obrysu pudła na wysokości z, cofnięty o grubość d."""
    prawa = [(m(W.ZDERZAK + x) + d, m(y) - (0.8 * d if i == 0 else d)) for i, (x, y) in enumerate(_obrys_na(z))]
    prawa += [(m(DLUGOSC) - x, y) for x, y in reversed(prawa)]
    punkty = [V(x, y, m(z)) for x, y in prawa] + [V(x, -y, m(z)) for x, y in reversed(prawa)]
    return Part.makePolygon(punkty + punkty[:1])


def _lamana(tabela, x):
    """Wartość z tabeli łamaną: czoło ma ostre załamanie pod szybami, którego nie wolno wygładzić."""
    for (a, p), (b, q) in zip(tabela, tabela[1:]):
        if x <= b:
            return p + (q - p) * (max(x, a) - a) / (b - a)
    return tabela[-1][1]


def _bryla_pudla(m, d, dol, gora):
    poziomy = [dol] + [z for z in (W.ZALOM,) if dol < z < gora] + [gora]
    return scal([Part.makeLoft([_obrys_pudla(m, a, d), _obrys_pudla(m, b, d)], True, True) for a, b in zip(poziomy, poziomy[1:])])


def _symetrycznie(zakresy):
    """Przedziały x liczone od czoła, odbite względem środka pudła."""
    return [(PUDLO - b, PUDLO - a) for a, b in zakresy]


def _otwory_boczne(m):
    """Okna i żaluzje na wylot przez obie ściany."""
    d = m(1700)

    def na_wylot(p, r):
        return plyta([V(m(W.ZDERZAK + x), -d, m(z)) for x, z in p], V(0, 2 * d, 0), m(r))

    def otwor(a, b, z0, z1, r):
        return na_wylot([(a, z0), (b, z0), (b, z1), (a, z1)], r)
    formy = [na_wylot(W.OKNO_KABINY, 40), na_wylot([(PUDLO - x, z) for x, z in W.OKNO_KABINY], 40)]
    a, b, c, e = W.OKNO_DRZWI
    formy += [otwor(*x, c, e, 90) for x in ((a, b), *_symetrycznie([(a, b)]))]
    formy += [otwor(*x, *W.OWALE_Z, 130) for x in W.OWALE]
    return formy + [otwor(*x, *W.KRATKI_Z, 45) for x in W.KRATKI]


def _szyby_czolowe(m):
    """Trzy szyby na każdym czole; formy sięgają tylko przez ścianę czołową."""
    formy = []
    for p in (W.SZYBA_SRODKOWA, W.SZYBA_BOCZNA, [(-y, z) for y, z in W.SZYBA_BOCZNA]):
        zarys = [V(0, m(y), m(z)) for y, z in p]
        for x in (0.0, DLUGOSC - W.ZDERZAK - 520.0):
            formy.append(plyta(zarys, V(m(W.ZDERZAK + 520.0), 0, 0), m(45)).translated(V(m(x), 0, 0)))
    return formy


def _rowki_boczne(m):
    """Zarysy drzwi i linie barwnego pasa."""
    y, s = m(W.OBRYS[-1][1]), m.detal(25, 0.4)
    a, b, z0, z1 = W.DRZWI
    formy = []
    for sciana, yy in (('y-', -y), ('y+', y)):
        for p, q in ((a, b), *_symetrycznie([(a, b)])):
            p, q = m(W.ZDERZAK + p), m(W.ZDERZAK + q)
            formy += [wneka(m, (sciana, yy), p - s, p, m(z0), m(z1)), wneka(m, (sciana, yy), q, q + s, m(z0), m(z1)),
                      wneka(m, (sciana, yy), p - s, q + s, m(z1), m(z1) + s)]
    return formy


def _lampy(m, t):
    """(cztery dolne lampy, otwory na nie). Lampa przechodzi przez skośną ścianę i chowa w niej płaski tył."""
    srednica, y, z = W.LAMPA
    r = m.detal(srednica, 2.0) / 2
    dlugosc = m(30.0 + 50.0) + 0.9 * t
    lampy, otwory = [], []
    for x, kierunek in ((W.ZDERZAK - 30.0, -1), (DLUGOSC - W.ZDERZAK + 30.0, 1)):
        for s in (-1, 1):
            tyl = m(x) - kierunek * dlugosc
            bryla = walec(r, dlugosc, tyl, s * m(y), m(z), (kierunek, 0, 0))
            lampy.append(bryla.cut(walec(0.8 * r, 1.0, m(x) - kierunek * min(0.4, m(30)), s * m(y), m(z), (kierunek, 0, 0))))
            otwory.append(walec(r + 0.08, dlugosc + 2 * t + 1, tyl - kierunek * 2 * t, s * m(y), m(z), (kierunek, 0, 0)))
    return lampy, otwory


def _uchwyty(m):
    """Pionowe poręcze przy drzwiach.

    Drukowalna poręcz jest w małej skali grubsza od prawdziwej, więc tkwi w ścianie ponad połową:
    inaczej model byłby zauważalnie szerszy od katalogowych 3038 mm.
    """
    r, y = m.detal(35, 0.7) / 2, m(W.OBRYS[-1][1])
    xs, z0, z1 = W.UCHWYTY
    xs = list(xs) + [PUDLO - x for x in xs]
    return [walec(r, m(z1 - z0), m(W.ZDERZAK + x), s * (y - 0.2 * r), m(z0), (0, 0, 1)) for x in xs for s in (-1, 1)]


def _pudlo(m, t, otwory):
    """Skorupa pudła pocięta na trzy pierścienie, bo ciemny pas dookoła ma w oryginale inny kolor."""
    wnetrze = _bryla_pudla(m, t, W.PODLOGA - 20, W.OKAP + 20)
    formy = [wnetrze, *_otwory_boczne(m), *_szyby_czolowe(m), *_rowki_boczne(m), *otwory]
    skorupa = scal([_bryla_pudla(m, 0.0, W.PODLOGA, W.OKAP).cut(formy), *_uchwyty(m)])
    granice = (W.PODLOGA - 50, *W.PASY, W.OKAP + 50)
    return [skorupa.common(pudlo(0, -m(1800), m(a), m(DLUGOSC), m(3600), m(b - a))) for a, b in zip(granice, granice[1:])]


def _lamela(m, y, a, b, z0, z1):
    """Klinowa szczelina żaluzji w ścianie y (mm modelu): skośny wierzch drukuje się bez podpór."""
    s = 1 if y > 0 else -1
    zarys = ((y + s, m(z0)), (y - s * m.rowek, m(z0)), (y, m(z1)), (y + s, m(z1)))
    return plyta([V(m(a), q, z) for q, z in zarys], V(m(b - a), 0, 0))


def _wnetrze(m, t):
    """Czarny blok: szyby oraz żaluzje z poziomymi szczelinami widoczne przez otwory pudła."""
    bryla = _bryla_pudla(m, t + m.luz, W.PODLOGA, W.OKAP)
    y = m(W.OBRYS[-1][1]) - t - m.luz
    c, e = W.KRATKI_Z
    n = max(3, int(min((e - c) / 75, m(e - c) / 0.9)))
    skok = (e - c) / n
    formy = [_lamela(m, strona * y, W.ZDERZAK + a - 40, W.ZDERZAK + b + 40, c + i * skok, c + (i + 0.55) * skok)
             for a, b in W.KRATKI for strona in (-1, 1) for i in range(n)]
    return bryla.cut(formy)


# --- dach i pantografy ------------------------------------------------------------

def _przekroj_dachu(m, x, h):
    """Połowa superelipsy nad okapem: wysokość h, a szerokość taka jak pudła w tym miejscu, więc brzeg dachu jest cienki."""
    _, (x1, y1), (x2, y2) = _obrys_na(W.OKAP)
    u = min(1.0, (x - W.ZDERZAK - x1) / (x2 - x1))
    y0, z0, n = m(y1 + u * (y2 - y1)) + 0.02, m(W.OKAP), 16
    punkty = []
    for i in range(n + 1):
        a = -1 + 2 * i / n
        # Zagęszczenie przy okapach, gdzie łuk jest najciaśniejszy.
        u = (1.5 * a - 0.5 * a ** 3)
        punkty.append(V(m(x), u * y0, z0 + m(h) * (1 - abs(u) ** 2.6) ** (1 / 2.0) + 0.3))
    luk = krzywa(punkty)
    a, b = punkty[0], punkty[-1]
    c, d = V(a.x, a.y, z0), V(b.x, b.y, z0)
    return Part.Wire([luk, Part.makeLine(b, d), Part.makeLine(d, c), Part.makeLine(c, a)])


def _bryla_dachu(m):
    """Kopuły nad kabinami i prosty środek, przycięte obrysem pudła na wysokości okapu."""
    x0, x1 = W.ZDERZAK, DLUGOSC - W.ZDERZAK
    przod = Part.makeLoft([_przekroj_dachu(m, x0 + x, h) for x, h in W.KOPULA], True, False)
    tyl = przod.mirror(V(m(DLUGOSC / 2), 0, 0), V(1, 0, 0))
    a = W.KOPULA[-1]
    srodek = Part.Face(_przekroj_dachu(m, x0 + a[0], a[1])).extrude(V(m(x1 - x0 - 2 * a[0]), 0, 0))
    obrys = Part.Face(_obrys_pudla(m, W.OKAP, 0.0)).extrude(V(0, 0, m(1200)))
    return scal([przod, srodek, tyl]).common(obrys)


def _dach(m):
    x0 = W.ZDERZAK
    a, b, y, z = W.GARB
    dach = m(W.DACH)
    dodatki = []
    for od, do in ((x0 + a, x0 + b), (DLUGOSC - x0 - b, DLUGOSC - x0 - a)):
        garb = pudlo(m(od), -m(y), dach - m(330), m(do - od), 2 * m(y), m(z) - dach + m(330))
        dodatki.append(zaokraglij(garb, m(70), lambda k: min(v.Point.z for v in k.Vertexes) > m(z) - 1e-6))
    srednica, zl = W.LAMPA_GORNA
    dodatki += [reflektor(m, m(x), 0, m(zl), srednica, kierunek, 520) for x, kierunek in ((x0 + 190, -1), (DLUGOSC - x0 - 190, 1))]
    y, z = W.WYWIETRZNIK
    szczeliny = []
    for od, do in W.WYWIETRZNIKI:
        dodatki.append(pudlo(m(x0 + od), -m(y), dach - m(120), m(do - od), 2 * m(y), m(z) - dach + m(120)))
        n = max(2, int(m(z - W.DACH - 60) / 0.9))
        skok = (z - W.DACH - 60) / n
        szczeliny += [wneka(m, (s, yy), m(x0 + od + 60), m(x0 + do - 60), m(W.DACH + 40 + i * skok), m(W.DACH + 40 + (i + 0.5) * skok))
                      for s, yy in (('y-', -m(y)), ('y+', m(y))) for i in range(n)]
    r = m.detal(110, 1.5) / 2
    dx, dy, z = W.IZOLATORY
    izolatory = [walec(r, m(z) - dach + m(250), m(x0 + x + i * dx), j * m(dy), dach - m(250), (0, 0, 1))
                 for x in W.PANTOGRAFY for i in (-1, 1) for j in (-1, 1)]
    return scal([_bryla_dachu(m), *dodatki, *izolatory]).cut(szczeliny)


def _grubosc_ramy(m):
    return m.detal(70, 0.8)


def _pantograf(m, x):
    """Złożony pantograf jako płaska krata: rama na izolatorach, ramiona dolne do kolan i górne do środka."""
    h, z = _grubosc_ramy(m), m(W.IZOLATORY[2])
    szer = m.detal(60, 0.9)
    dx, dy, _ = W.IZOLATORY
    k = W.KOLANA
    osie = [((-dx, -dy), (dx, -dy)), ((-dx, dy), (dx, dy)), ((-dx, -dy), (-dx, dy)), ((dx, -dy), (dx, dy)), ((-k, -0.75 * dy), (-k, 0.75 * dy)),
            ((k, -0.75 * dy), (k, 0.75 * dy)), ((0, -dy), (0, dy))]
    for s in (-1, 1):
        osie += [((i * dx, s * dy), (i * k, 0.75 * s * dy)) for i in (-1, 1)] + [((i * k, 0.75 * s * dy), (0, 0.3 * s * dy)) for i in (-1, 1)]
    bryly = [_belka(m, x, a, b, szer, z, h) for a, b in osie]
    bryly += [walec(0.75 * szer, h, m(x + i * dx), j * m(dy), z, (0, 0, 1)) for i in (-1, 1) for j in (-1, 1)]
    bryly += [walec(0.5 * szer, h, m(x + i * k), j * m(0.75 * dy), z, (0, 0, 1)) for i in (-1, 1) for j in (-1, 1)]
    return scal(bryly)


def _belka(m, x, a, b, szer, z, h):
    p, q = V(m(x + a[0]), m(a[1]), z), V(m(x + b[0]), m(b[1]), z)
    u = (q - p).normalize()
    n = V(-u.y, u.x, 0) * (szer / 2)
    return plyta([p + n, p - n, q - n, q + n], V(0, 0, h))


def _slizgacz(m, x):
    """Ślizgacz z opuszczonymi rogami na stopce, klejony na środku kraty; drukowany bokiem do stołu."""
    z0, z1 = m(W.IZOLATORY[2]) + _grubosc_ramy(m), m(W.KATALOG['wysokość'])
    g, y = min(m.detal(60, 0.8), 0.6 * (z1 - z0)), m(W.PALAK)
    zarys = [(-y, z1 - 1.6 * g), (-0.84 * y, z1 - g), (-0.25 * y, z1 - g), (-0.2 * y, z0), (0.2 * y, z0), (0.25 * y, z1 - g), (0.84 * y, z1 - g),
             (y, z1 - 1.6 * g), (0.86 * y, z1), (-0.86 * y, z1)]
    d = m.detal(260, 1.6)
    return plyta([V(m(x) - d / 2, a, b) for a, b in zarys], V(d, 0, 0))


def zbuduj(l, luz=0.15, toczny=False, kolo_mm=0.0, os_mm=2.0):
    """Zestaw EU07 o długości l ze zderzakami."""
    m = Miara(l / DLUGOSC, luz)
    t, h = m.detal(60, 1.0), m(W.PODLOGA)
    lampy, otwory = _lampy(m, t)
    dolny, srodkowy, gorny = (q.Solids[0] if len(q.Solids) == 1 else q for q in _pudlo(m, t, otwory))
    nasun = T('Nasuń na wnętrze od góry dolny pierścień pudła, ciemny pas i górny pierścień z oknami. Sklej je ze sobą i przyklej na wierzchu dach.')
    elementy = [
        Element('Wnętrze', _wnetrze(m, t), CZARNY, (0, 0, 1.2 * h), T('Postaw na ostoi czarny blok wnętrza; później złapią go wkręty wózków.'),
                na_wkret=True),
        Element('Pudło dolne', dolny, ZIELONY, (0, 0, 2.6 * h), nasun),
        Element('Pudło – pas', srodkowy, CIEMNY, (0, 0, 3.1 * h), nasun),
        Element('Pudło górne', gorny, ZIELONY, (0, 0, 3.7 * h), nasun),
        Element('Dach', _dach(m), SZARY, (0, 0, 4.8 * h), nasun)]
    elementy += [Element(f'Lampa {i + 1}', q, KOLORY['kolo'], ((-1 if i < 2 else 1) * m(1500), 0, 0), T('Wklej lampy w otwory czół.'), 'Lampa')
                 for i, q in enumerate(lampy)]
    opis = T('Przyklej pantografy do izolatorów na dachu, a na środku każdego ślizgacz w poprzek lokomotywy.')
    for i, x in enumerate(W.PANTOGRAFY):
        elementy += [Element(f'Pantograf {i + 1}', _pantograf(m, W.ZDERZAK + x), CZERWONY, (0, 0, 5.5 * h), opis, 'Pantograf'),
                     Element(f'Ślizgacz {i + 1}', _slizgacz(m, W.ZDERZAK + x), KOLORY['kolo'], (0, 0, 6.0 * h), opis, 'Ślizgacz')]
    return zloz(m, LOK, elementy, toczny, kolo_mm, os_mm, kolor_ostoi=(0.40, 0.41, 0.42))
