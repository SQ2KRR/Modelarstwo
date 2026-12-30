"""Syrena 105. Wymaga FreeCAD.

Układ i podział na części opisuje auto.py. Tu są wymiary Syreny i to, co ma tylko ona:
wystające okrągłe reflektory, krata wlotu powietrza i drzwi zawieszone z przodu.
"""
from ..bryly import pudlo, walec
from .auto import Auto, dol, zbuduj as zbuduj_auto

__all__ = ['zbuduj', 'DLUGOSC']

DLUGOSC = 4040.0
PAS = 985.0                         # wysokość dolnej krawędzi szyb
# Dół nadwozia: (x, półszerokość, spód, wierzch, wykładnik przekroju).
DOL = ((60, 600, 430, 850, 2.8), (150, 700, 370, 885, 3.1), (400, 760, 320, 920, 3.4), (780, 780, 300, 945, 3.6),
       (1250, 780, 300, 975, 3.8), (2000, 780, 300, 990, 4.0), (2700, 780, 300, 990, 4.0), (3250, 772, 300, 975, 3.6),
       (3650, 745, 325, 935, 3.3), (3900, 690, 375, 880, 3.0), (3990, 610, 430, 830, 2.8))
# Kabina: (x, półszerokość, wysokość nad pasem, wykładnik).
KABINA = ((1200, 655, 110, 2.5), (1330, 650, 200, 2.6), (1520, 640, 380, 2.8), (1760, 625, 505, 3.0), (2150, 615, 530, 3.0),
          (2600, 615, 505, 3.0), (2850, 620, 400, 2.8), (3080, 630, 230, 2.6), (3260, 635, 110, 2.5))
ZDERZAK = ([(0, -500), (0, 500), (100, 700), (300, 775), (300, 690), (150, 640), (70, 450), (70, -450), (150, -640),
            (300, -690), (300, -775), (100, -700)], 455.0, 470.0, 95.0, 300.0)
SYRENA = Auto(
    DLUGOSC, 1560.0, 1515.0, (780.0, 3080.0), (1200.0, 1240.0), 640.0, 150.0, PAS, DOL, KABINA,
    (((1460, 1030), (2190, 1030), (2190, 1410), (1730, 1410)), ((2270, 1030), (2990, 1030), (2760, 1400), (2270, 1410))),
    ((1100, 1840, 565, 1040, 1415), (2700, 3300, 535, 1050, 1385)),
    ZDERZAK, (520.0, 430.0, 230.0, 2960.0, 100.0), (1430.0, 2430.0),
    {'nadwozie': (0.80, 0.69, 0.42), 'podwozie': (0.20, 0.21, 0.23), 'kolo': (0.14, 0.14, 0.15), 'chrom': (0.72, 0.73, 0.75)})


def _linie(m):
    """Linie drzwi, maski i bagażnika na dole nadwozia."""
    wnetrze = dol(m, SYRENA, m.rowek)
    g = m.detal(25, 0.4)
    formy = []
    for x in (1390.0, 2240.0):          # drzwi zawieszone z przodu, jak w modelu 105
        formy.append(pudlo(m(x), -m(900), m(360), g, m(1800), m(PAS - 400)))
    formy.append(pudlo(m(1390), -m(900), m(360), m(850), m(1800), g))
    formy.append(pudlo(m(1190), -m(640), m(800), g, m(1280), m(300)))          # tylna krawędź maski
    formy.append(pudlo(m(3330), -m(600), m(800), g, m(1200), m(300)))          # przednia krawędź pokrywy bagażnika
    return [f.cut(wnetrze) for f in formy]


def _przod_i_tyl(m):
    """Krata wlotu powietrza, tylne lampy i miejsce na tablicę: wgłębienia w płaskich czołach nadwozia."""
    g = m.rowek
    przod, tyl = m(DOL[0][0]), m(DOL[-1][0])
    szczebel = m.detal(22, 0.45)
    z, formy = 560.0, []
    while z < 700:
        formy.append(pudlo(przod - 1, -m(330), m(z), g + 1, m(660), szczebel))
        z += max(48.0, 1.0 / m.k)
    formy += [pudlo(tyl - g, s * m(470) - m(60), m(580), g + 1, m(120), m(190)) for s in (-1, 1)]
    return formy + [pudlo(tyl - g, -m(260), m(500), g + 1, m(520), m(120))]


def _reflektory(m):
    """[(obudowa, szkło)] okrągłych reflektorów wystających z naroży błotników."""
    wynik = []
    for s in (-1, 1):
        obudowa = walec(m(98), m(230), m(48), s * m(585), m(745), (1, 0, 0))
        szklo = walec(m(76), m.rowek + 0.01, m(48) - 0.01, s * m(585), m(745), (1, 0, 0))
        wynik.append((obudowa, szklo))
    return wynik


def _szczegoly(m):
    reflektory = _reflektory(m)
    return [o for o, _ in reflektory], _linie(m) + _przod_i_tyl(m) + [s for _, s in reflektory]


def zbuduj(l, luz=0.15, os_mm=3.0):
    """Zestaw Syreny 105 o długości l ze zderzakami."""
    return zbuduj_auto(SYRENA, l, luz, os_mm, _szczegoly)
