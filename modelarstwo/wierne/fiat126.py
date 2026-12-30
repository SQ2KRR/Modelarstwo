"""Polski Fiat 126p. Wymaga FreeCAD.

Układ i podział na części opisuje auto.py. Tu są wymiary Malucha i to, co ma tylko on:
płaski przód z reflektorami w jednej płaszczyźnie z blachą, gładka pokrywa bagażnika
z przodu i pokrywa silnika ze szczelinami z tyłu.
"""
from ..bryly import pudlo, walec
from .auto import Auto, dol, zbuduj as zbuduj_auto

__all__ = ['zbuduj', 'DLUGOSC']

DLUGOSC = 3054.0
PAS = 870.0                         # wysokość dolnej krawędzi szyb
OSIE = (529.0, 2369.0)              # zwis przedni 529 mm, rozstaw osi 1840 mm
# Dół nadwozia: (x, półszerokość, spód, wierzch, wykładnik przekroju). Boki prawie płaskie, stąd duży wykładnik.
DOL = ((50, 600, 340, 730, 4.5), (140, 655, 285, 752, 4.6), (400, 682, 215, 795, 4.8), (760, 688, 190, 850, 5.0),
       (1300, 688, 190, 872, 5.0), (2000, 688, 190, 880, 5.0), (2500, 686, 200, 872, 5.0), (2800, 672, 235, 830, 4.8),
       (2950, 640, 290, 780, 4.6), (3004, 600, 340, 745, 4.5))
# Kabina: (x, półszerokość, wysokość nad pasem, wykładnik).
KABINA = ((720, 640, 110, 3.0), (860, 640, 230, 3.2), (1000, 642, 370, 3.4), (1140, 645, 455, 3.6), (1500, 648, 465, 3.8),
          (2050, 648, 460, 3.8), (2250, 645, 400, 3.6), (2450, 642, 250, 3.3), (2620, 640, 110, 3.0))
ZDERZAK = ([(0, -480), (0, 480), (60, 640), (190, 692), (190, 640), (100, 598), (50, 440), (50, -440), (100, -598),
            (190, -640), (190, -692), (60, -640)], 395.0, 405.0, 75.0, 250.0)
FIAT = Auto(
    DLUGOSC, 1377.0, 1335.0, OSIE, (1134.0, 1169.0), 520.0, 135.0, PAS, DOL, KABINA,
    (((900, 905), (1560, 905), (1560, 1265), (1165, 1265)), ((1640, 905), (2330, 905), (2175, 1260), (1640, 1265))),
    # Górna krawędź szyby przedniej nie leży na wysokości okien bocznych: wspólna płaszczyzna dwóch wgłębień psuła siatkę.
    ((690, 1170, 560, 918, 1276), (2190, 2650, 540, 922, 1248)),
    ZDERZAK, (420.0, 390.0, 135.0, 2080.0, 85.0), (OSIE[0] + 520.0, OSIE[1] - 520.0),
    {'nadwozie': (0.80, 0.24, 0.13), 'podwozie': (0.20, 0.21, 0.23), 'kolo': (0.14, 0.14, 0.15), 'chrom': (0.72, 0.73, 0.75)})


def _linie(m):
    """Linie drzwi, pokrywy bagażnika i pokrywy silnika na dole nadwozia."""
    wnetrze = dol(m, FIAT, m.rowek)
    g = m.detal(22, 0.4)
    formy = [pudlo(m(x), -m(800), m(250), g, m(1600), m(PAS - 260)) for x in (890.0, 1610.0)]
    formy.append(pudlo(m(890), -m(800), m(250), m(720), m(1600), g))
    # Linie pokryw leżą wyraźnie przed i za kabiną: rowek tuż przy jej podstawie zostawiał listek bez grubości.
    formy.append(pudlo(m(630), -m(560), m(700), g, m(1120), m(260)))           # tylna krawędź pokrywy bagażnika
    formy.append(pudlo(m(2710), -m(540), m(700), g, m(1080), m(260)))          # przednia krawędź pokrywy silnika
    return [f.cut(wnetrze) for f in formy]


def _przod(m):
    """Reflektory, kierunkowskazy i listwa w płaskim czole nadwozia."""
    g, x = m.rowek, m(DOL[0][0])
    formy = [walec(m(72), g + 1, x - 1, s * m(425), m(600), (1, 0, 0)) for s in (-1, 1)]
    formy += [pudlo(x - 1, s * m(425) - m(55), m(435), g + 1, m(110), m(50)) for s in (-1, 1)]
    return formy + [pudlo(x - 1, -m(300), m(585), g + 1, m(600), m.detal(22, 0.45))]


def _tyl(m):
    """Lampy zespolone, miejsce na tablicę i szczeliny chłodzenia w pokrywie silnika."""
    g, x = m.rowek, m(DOL[-1][0])
    formy = [pudlo(x - g, s * m(455) - m(85), m(555), g + 1, m(170), m(120)) for s in (-1, 1)]
    formy.append(pudlo(x - g, -m(260), m(445), g + 1, m(520), m(115)))
    szczelina = m.detal(20, 0.45)
    z = 600.0
    while z < 705:
        formy.append(pudlo(x - g, -m(300), m(z), g + 1, m(600), szczelina))
        z += max(46.0, 1.0 / m.k)
    return formy


def _szczegoly(m):
    return [], _linie(m) + _przod(m) + _tyl(m)


def zbuduj(l, luz=0.15, os_mm=3.0):
    """Zestaw Polskiego Fiata 126p o długości l ze zderzakami."""
    return zbuduj_auto(FIAT, l, luz, os_mm, _szczegoly)
