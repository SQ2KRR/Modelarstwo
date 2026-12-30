"""Lokomotywa elektryczna EU07 (Pafawag 4E). Wymaga FreeCAD."""
import math

from ..bryly import V, plyta, pudlo, scal, walec, zaokraglij
from .tabor import Lok, Miara, lampa, wneka, zloz
from ..jezyk import T

__all__ = ['zbuduj', 'LOK']

DLUGOSC = 15915.0
SRODEK = DLUGOSC / 2
SZEROKOSC, WYSOKOSC = 3038.0, 4343.0
LOK = Lok(DLUGOSC, SZEROKOSC, 1600.0, 260.0, (SRODEK - 4250.0, SRODEK + 4250.0), 3050.0, 1250.0,
          (SRODEK - 1700.0, SRODEK + 1700.0, 1100.0, 480.0))

POLSZEROKOSC = SZEROKOSC / 2
OKAP, DACH = 3480.0, 3800.0        # górna krawędź ściany bocznej i wierzch dachu
ZALOM = 2520.0                     # od tej wysokości ściana czołowa pochyla się do tyłu
POCHYLENIE = 240.0                 # o tyle cofa się czoło na wysokości dachu
KABINA = 2300.0                    # długość kabiny z drzwiami
PANTOGRAFY = (SRODEK - 4500.0, SRODEK + 4500.0)
KAT = math.degrees(math.atan(POCHYLENIE / (DACH - ZALOM)))


def _pudlo(m):
    """Pudło z łukowym dachem i czołami pochylonymi powyżej załomu."""
    x0, x1 = m(LOK.zderzak), m(DLUGOSC - LOK.zderzak)
    y, z0 = m(POLSZEROKOSC), m(LOK.pomost)
    bryla = plyta([V(x0, -y, z0), V(x0, y, z0), V(x0, y, m(OKAP)), V(x0, 0.6 * y, m(DACH)), V(x0, -0.6 * y, m(DACH)),
                   V(x0, -y, m(OKAP))], V(x1 - x0, 0, 0), [0, 0, m(300), m(900), m(900), m(300)])
    nadmiar = m(DACH + 300)
    for x, s in ((x0, 1), (x1, -1)):
        klin = plyta([V(x - s, -2 * y, m(ZALOM)), V(x - s, -2 * y, nadmiar),
                      V(x + s * m(POCHYLENIE) * (nadmiar - m(ZALOM)) / m(DACH - ZALOM), -2 * y, nadmiar)], V(0, 4 * y, 0))
        bryla = bryla.cut(klin)
    return zaokraglij(bryla, m(220), lambda e: _naroze(e, x0, x1, y, m(ZALOM)))


def _naroze(krawedz, x0, x1, y, zalom):
    """Pionowe krawędzie naroży pudła poniżej załomu."""
    a, b = (v.Point for v in krawedz.Vertexes[:2]) if len(krawedz.Vertexes) == 2 else (None, None)
    if a is None or abs(a.x - b.x) > 1e-6 or abs(a.y - b.y) > 1e-6:
        return False
    return abs(abs(a.y) - y) < 1e-6 and min(abs(a.x - x0), abs(a.x - x1)) < 1e-6 and max(a.z, b.z) <= zalom + 1e-6


def _czola(m):
    """Szyby czołowe na pochylonej ścianie i trzy reflektory na każdym czole."""
    formy, lampy = [], []
    for x, sciana, s in ((m(LOK.zderzak), 'x-', 1), (m(DLUGOSC - LOK.zderzak), 'x+', -1)):
        for strona in (-1, 1):
            a, b = sorted((strona * m(130), strona * m(1270)))
            formy.append(wneka(m, (sciana, x), a, b, m(ZALOM + 130), m(ZALOM + 830), s * KAT, (x, 0, m(ZALOM))))
            lampy.append(lampa(m, x, strona * m(880), m(LOK.pomost + 420), 330, -s))
        # Górny reflektor siedzi na pochylonej ścianie, więc jego oprawa zaczyna się głębiej.
        z = m(DACH - 190)
        lampy.append(lampa(m, x + s * m(POCHYLENIE) * (z - m(ZALOM)) / m(DACH - ZALOM), 0, z, 300, -s))
    return formy, lampy


def _boki(m):
    """Drzwi i okna kabin oraz pas okien i żaluzji przedziału maszynowego."""
    y = m(POLSZEROKOSC)
    x0, x1 = LOK.zderzak, DLUGOSC - LOK.zderzak
    formy = []
    for sciana, yy in (('y-', -y), ('y+', y)):
        for od, s in ((x0, 1), (x1, -1)):
            a, b = sorted((od + s * 420, od + s * 1300))
            formy.append(wneka(m, (sciana, yy), m(a), m(b), m(ZALOM + 80), m(ZALOM + 760)))
            a, b = sorted((od + s * 1560, od + s * 2180))
            formy += _obrys_drzwi(m, sciana, yy, m(a), m(b))
        formy += _pas_maszynowni(m, sciana, yy, x0 + KABINA, x1 - KABINA)
    return formy


def _obrys_drzwi(m, sciana, y, a, b):
    """Drzwi jako rowek dookoła i okno w górnej połowie."""
    g = m.detal(30, 0.4)
    z0, z1 = m(LOK.pomost + 60), m(OKAP - 120)
    return [wneka(m, (sciana, y), a, a + g, z0, z1), wneka(m, (sciana, y), b - g, b, z0, z1),
            wneka(m, (sciana, y), a, b, z1 - g, z1),
            wneka(m, (sciana, y), a + 3 * g, b - 3 * g, m(ZALOM + 80), m(ZALOM + 700))]


def _pas_maszynowni(m, sciana, y, od, do):
    """Dziewięć pól: okno co trzecie, pozostałe to żaluzje z poziomymi szczelinami."""
    pole = (do - od) / 9
    formy = []
    for i in range(9):
        a, b = m(od + i * pole + 130), m(od + (i + 1) * pole - 130)
        if i % 3 == 1:
            formy.append(wneka(m, (sciana, y), a, b, m(ZALOM + 80), m(ZALOM + 700)))
            continue
        z = ZALOM + 80
        while z < ZALOM + 700:
            formy.append(wneka(m, (sciana, y), a, b, m(z), m(z) + m.detal(70, 0.45)))
            z += max(150.0, 1.0 / m.k)
    return formy


def _dach(m):
    """Podwyższona część dachu między pantografami."""
    a, b = PANTOGRAFY[0] + 1300, PANTOGRAFY[1] - 1300
    return pudlo(m(a), -m(780), m(DACH) - 0.1, m(b - a), 2 * m(780), m.detal(120, 0.5) + 0.1)


def _pantograf(m, x):
    """Złożony pantograf w jednym kawałku: rama, ślizgacz na skośnych podporach i kołek w dach.

    Podpory pod 45° zastępują rogi ślizgacza i pozwalają drukować bez podpór.
    """
    # Wysokość z karty dotyczy lokomotywy z opuszczonymi pantografami, więc to one ją wyznaczają.
    z, wys = m(DACH), m.detal(WYSOKOSC - DACH, 1.6)
    a, y = m(750), m(400)
    rama = plyta([V(x - a, -y, z), V(x + a, -y, z), V(x + 0.2 * a, -y, z + wys), V(x - 0.2 * a, -y, z + wys)], V(0, 2 * y, 0))
    wysieg, grubosc = wys, m.detal(80, 0.8)
    slizgacz = plyta([V(x - 0.2 * a, -y, z + wys - grubosc), V(x - 0.2 * a, -y - wysieg, z + wys),
                      V(x - 0.2 * a, y + wysieg, z + wys), V(x - 0.2 * a, y, z + wys - grubosc),
                      V(x - 0.2 * a, y, z), V(x - 0.2 * a, -y, z)], V(0.4 * a, 0, 0))
    rogi = [plyta([V(x - 0.2 * a, s * y, z + 0.01), V(x - 0.2 * a, s * (y + wysieg), z + wys), V(x - 0.2 * a, s * y, z + wys)],
                  V(0.4 * a, 0, 0)) for s in (-1, 1)]
    kolek = walec(1.0, 2.0 + 0.01, x, 0, z - 2.0, (0, 0, 1))
    return scal([rama, slizgacz, *rogi, kolek])


def nadwozie(m):
    formy, lampy = _czola(m)
    bryla = scal([_pudlo(m), _dach(m), *lampy]).cut(formy + _boki(m))
    gniazda = [walec(1.0 + m.luz, 2.3, m(x), 0, m(DACH) - 2.2, (0, 0, 1)) for x in PANTOGRAFY]
    return bryla.cut(gniazda)


def zbuduj(l, luz=0.15, toczny=False, kolo_mm=0.0, os_mm=2.0):
    """Zestaw EU07 o długości l ze zderzakami."""
    m = Miara(l / DLUGOSC, luz)
    dodatki = [(f'Pantograf {i + 1}', _pantograf(m, m(x)), (0, 0, 1.3 * m(LOK.pomost)),
                T('Wklej pantograf kołkiem w otwór w dachu, ślizgaczem w poprzek lokomotywy.'))
               for i, x in enumerate(PANTOGRAFY)]
    return zloz(m, LOK, nadwozie(m), dodatki, toczny, kolo_mm, os_mm)
