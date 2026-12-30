"""Lokomotywa spalinowa SM42 (Fablok 6D). Wymaga FreeCAD."""
from ..bryly import V, plyta, pudlo, scal, walec
from .tabor import Lok, Miara, lampa, wneka, zloz

__all__ = ['zbuduj', 'LOK']

DLUGOSC = 14240.0
LOK = Lok(DLUGOSC, 3000.0, 1400.0, 250.0, (3370.0, 10870.0), 2600.0, 1100.0, (5700.0, 8500.0, 1150.0, 520.0))

# Podział długości od lica przednich zderzaków: pomost, długi przedział, kabina, krótki przedział, pomost.
DLUGI = (1220.0, 8320.0)
KABINA = (8320.0, 10920.0)
KROTKI = (10920.0, 13020.0)
POLSZEROKOSC_PRZEDZIALU = 900.0
WIERZCH = {'dlugi': 3500.0, 'krotki': 3350.0, 'okap': 3950.0, 'dach': 4200.0}


def _przedzial(m, zakres, wierzch):
    """Przedział maszynowy: skrzynia o zaokrąglonych górnych narożach."""
    y, z0, z1 = m(POLSZEROKOSC_PRZEDZIALU), m(LOK.pomost), m(wierzch)
    r = m(260)
    return plyta([V(m(zakres[0]), -y, z0), V(m(zakres[0]), y, z0), V(m(zakres[0]), y, z1), V(m(zakres[0]), -y, z1)],
                 V(m(zakres[1] - zakres[0]), 0, 0), [0, 0, r, r])


def _kabina(m):
    """Kabina na całą szerokość, z łukowym dachem wysuniętym nad ściany."""
    y, z0 = m(1500), m(LOK.pomost)
    x0, x1 = m(KABINA[0]), m(KABINA[1])
    sciany = pudlo(x0, -y, z0, x1 - x0, 2 * y, m(WIERZCH['okap']) - z0)
    okap = m.detal(90, 0.4)
    dach = plyta([V(x0 - okap, -y - okap, m(WIERZCH['okap']) - 0.01), V(x0 - okap, y + okap, m(WIERZCH['okap']) - 0.01),
                  V(x0 - okap, 0.55 * y, m(WIERZCH['dach'])), V(x0 - okap, -0.55 * y, m(WIERZCH['dach']))],
                 V(x1 - x0 + 2 * okap, 0, 0), [0, 0, m(500), m(500)])
    return scal([sciany, dach])


def _okna_kabiny(m):
    y = m(1500)
    x0, x1 = m(KABINA[0]), m(KABINA[1])
    z0, z1 = m(2700), m(3650)
    formy = []
    for sciana, x in (('x-', x0), ('x+', x1)):
        formy += [wneka(m, (sciana, x), s * m(1380) if s < 0 else m(300), -m(300) if s < 0 else m(1380), z0, z1)
                  for s in (-1, 1)]
    for sciana, yy in (('y-', -y), ('y+', y)):
        formy += [wneka(m, (sciana, yy), x0 + m(250), x0 + m(1200), z0, z1),
                  wneka(m, (sciana, yy), x0 + m(1400), x1 - m(250), z0, z1)]
    return formy


def _drzwi_przedzialow(m):
    """Linie drzwi wzdłuż obu przedziałów i żaluzje chłodnicy z przodu długiego."""
    y = m(POLSZEROKOSC_PRZEDZIALU)
    szer = m.detal(30, 0.4)
    formy = []
    for (a, b), wierzch, od in ((DLUGI, WIERZCH['dlugi'], 2000.0), (KROTKI, WIERZCH['krotki'], 500.0)):
        x = a + od
        while x < b - 300:
            for sciana, yy in (('y-', -y), ('y+', y)):
                formy.append(wneka(m, (sciana, yy), m(x), m(x) + szer, m(LOK.pomost + 150), m(wierzch - 350)))
            x += 850.0
    for sciana, yy in (('y-', -y), ('y+', y)):
        z = LOK.pomost + 500
        while z < WIERZCH['dlugi'] - 500:
            formy.append(wneka(m, (sciana, yy), m(DLUGI[0] + 250), m(DLUGI[0] + 1650), m(z), m(z) + m.detal(90, 0.5)))
            z += max(190.0, 1.1 / m.k)
    return formy


def _dach(m):
    """Wentylator chłodnicy, komin wydechu i syrena na dachu."""
    r = m.detal(650, 2.0)
    x = m(DLUGI[0] + 950)
    wentylator = walec(r, m.detal(60, 0.4) + 0.1, x, 0, m(WIERZCH['dlugi']) - 0.1, (0, 0, 1))
    wentylator = wentylator.cut(walec(0.8 * r, 0.4, x, 0, m(WIERZCH['dlugi']) + m.detal(60, 0.4) - 0.3, (0, 0, 1)))
    komin = walec(m.detal(170, 0.8), m.detal(220, 0.8) + 0.1, m(4700), 0, m(WIERZCH['dlugi']) - 0.1, (0, 0, 1))
    syrena = walec(m.detal(90, 0.6), m.detal(85, 0.6) + 0.1, m(KABINA[0] + 500), m(600), m(WIERZCH['dach']) - 0.1 - m(40),
                   (0, 0, 1))
    return [wentylator, komin, syrena]


def _lampy(m):
    wynik = []
    for x, kierunek, wierzch in ((m(DLUGI[0]), -1, WIERZCH['dlugi']), (m(KROTKI[1]), 1, WIERZCH['krotki'])):
        wynik += [lampa(m, x, s * m(560), m(LOK.pomost + 330), 300, kierunek) for s in (-1, 1)]
        wynik.append(lampa(m, x, 0, m(wierzch - 330), 300, kierunek))
    return wynik


def nadwozie(m):
    bryla = scal([_przedzial(m, DLUGI, WIERZCH['dlugi']), _kabina(m), _przedzial(m, KROTKI, WIERZCH['krotki']),
                  *_dach(m), *_lampy(m)])
    return bryla.cut(_okna_kabiny(m) + _drzwi_przedzialow(m))


def zbuduj(l, luz=0.15, toczny=False, kolo_mm=0.0, os_mm=2.0):
    """Zestaw SM42 o długości l ze zderzakami."""
    m = Miara(l / DLUGOSC, luz)
    return zloz(m, LOK, nadwozie(m), [], toczny, kolo_mm, os_mm)
