"""Syrena 105. Wymaga FreeCAD.

Kształt pochodzi z tabeli syrena_wymiary.py, a podział na części z nadwozie.py. Tu są szczegóły,
które ma tylko Syrena: okrągłe reflektory w tubach błotników, krata i pomarańczowe kierunkowskazy.
"""

import Part

from ..bryly import V, pudlo, walec
from ..jezyk import T
from ..profile import lagodnie
from . import syrena_wymiary as W
from .nadwozie import Wzor, dol, garb, rowek_boczny, wstawka, zbuduj as zbuduj_samochod, zderzak

__all__ = ['zbuduj', 'DLUGOSC', 'WZOR']

DLUGOSC = W.KATALOG['długość']
CHROM, POMARANCZ, CZERWONY, KRATOWY = (0.78, 0.79, 0.81), (0.95, 0.50, 0.08), (0.72, 0.08, 0.07), (0.45, 0.46, 0.48)


def _polowa(x):
    """Punkty połowy przekroju dołu: spód, najszersze miejsce, bark i grzbiet błotnika."""
    y, grzbiet = lagodnie(W.BOK, x), lagodnie(W.GRZBIET, x)
    return [(y - 30, lagodnie(W.SPOD, x)), (y, lagodnie(W.NAJSZERSZE, x)), (y - 22, grzbiet - lagodnie(W.BARK_Z, x)),
            (y - lagodnie(W.BARK_Y, x), grzbiet)]


WZOR = Wzor(
    DLUGOSC, (716.0, 3016.0), W.KATALOG['rozstaw kół'], W.KATALOG['średnica opony'], 146.0, 205.0,
    _polowa, (55.0, 260.0, 150.0, 170.0), 2, W.STACJE, (W.MASKA, W.BAGAZNIK), W.KABINA, W.COKOL, W.OKNA, W.SZYBY, W.LUKI, 402.0, 780.0, 68.0,
    (330.0, 3640.0, 680.0), (1350.0, 3100.0, 545.0), (470.0, 3520.0),
    {'nadwozie': (0.83, 0.79, 0.64), 'podwozie': (0.16, 0.16, 0.17), 'felga': (0.88, 0.86, 0.74)})


def _reflektor(b, strona):
    """(szkło w chromowanym pierścieniu, gniazdo, tuba błotnika)."""
    m, (y, z) = b.m, W.REFLEKTOR
    r, x = m(114), m(26)
    pierscien, trzon = m.detal(34, 1.0), m.detal(70, 1.8)
    zarys = [(0, x - m(20)), (0.55 * r, x - m(14)), (0.80 * r, x - m(2)), (0.82 * r, x + m(6)), (0.86 * r, x - m(4)), (r, x + m(4)),
             (r, x + pierscien), (0.78 * r, x + pierscien), (0.78 * r, x + pierscien + trzon), (0, x + pierscien + trzon)]
    os = V(0, strona * m(y), m(z))
    lampa = Part.Face(Part.makePolygon([V(q, strona * m(y) + p, m(z)) for p, q in zarys + zarys[:1]])).revolve(os, V(1, 0, 0), 360)
    gniazdo = walec(0.78 * r + b.luz, trzon + b.luz + 1, x + pierscien - 1, os.y, os.z, (1, 0, 0))
    # Koniec tuby leży w głębi błotnika, a jej przód zaraz za pierścieniem.
    przed = walec(1.6 * r, m(400), x + pierscien - m(400), os.y, os.z, (1, 0, 0))
    tuba = Part.makeCone(1.03 * r, 0.86 * r, m(360), V(x + pierscien, os.y, os.z), V(1, 0, 0))
    return lampa, [gniazdo, przed], tuba


def _kierunkowskaz(b, strona):
    m, (y, z) = b.m, W.KIERUNEK
    r, x = m.detal(60, 1.3), m(58)
    lampa = walec(0.94 * r, m(70) + max(1.4, m(60)), x + m(4), strona * m(y), m(z), (1, 0, 0)).fuse(
        Part.makeCone(0.62 * r, 0.94 * r, m(22), V(x - m(16), strona * m(y), m(z)), V(1, 0, 0)))
    return lampa, [walec(0.94 * r + b.luz, m(90) + max(1.4, m(60)) + b.luz, x - m(12), strona * m(y), m(z), (1, 0, 0))]


def _krata(b):
    """Krata z poziomymi i pionowymi rowkami: po położeniu na stole rowki są od góry."""
    m = b.m
    krata, gniazdo = wstawka(b, W.STACJE[0], -1, W.KRATA, 95.0, 10.0, 50.0)
    x, gl, szer = m(W.STACJE[0]) - m(10), m.detal(14, 0.4), max(m(14), 0.42)
    rowki = []
    nz = max(3, min(8, int(m(190) / (szer + 0.55))))
    for i in range(nz):
        z = m(436) + (i + 0.5) * m(192) / nz
        rowki.append(pudlo(x - 1, -m(408), z - szer / 2, gl + 1, m(816), szer))
    return krata.cut(rowki), [gniazdo]


def _szczegoly(b):
    m, g = b.m, b.m.rowek
    wnetrza = [dol(b, g)] + [garb(b, t, g) for t in (W.MASKA, W.BAGAZNIK)]
    s = max(m(9), 0.4) / b.k
    rowki = [rowek_boczny(b, W.DRZWI, s, wnetrza), rowek_boczny(b, W.LISTWA, s, wnetrza),
             rowek_boczny(b, ((1072, 345), (2618, 345)), s, wnetrza)]
    # Tylna pokrywa: poprzeczna szczelina nad tablicą.
    rowki.append(pudlo(m(3860), -m(520), m(596), m(200), m(1040), s * b.k).cut(wnetrza))
    czesci, dodatki, przody = [], [], []
    chrom = T('Reflektory, kierunkowskazy, kratę i tylne lampy wklej w gniazda; czopy ustawiają je same.')
    for strona, bok in ((-1, 'lewy'), (1, 'prawy')):
        lampa, gniazda, tuba = _reflektor(b, strona)
        dodatki.append(tuba)
        przody += gniazda[1:]
        czesci.append((f'Reflektor {bok}', 'Reflektor', lampa, gniazda, CHROM, (-m(500), 0, 0), chrom))
        lampa, gniazda = _kierunkowskaz(b, strona)
        czesci.append((f'Kierunkowskaz {bok}', 'Kierunkowskaz', lampa, gniazda, POMARANCZ, (-m(400), 0, 0), chrom))
    krata, gniazda = _krata(b)
    czesci.append(('Krata', 'Krata', krata, gniazda, KRATOWY, (-m(500), 0, 0), chrom))
    for strona, bok in ((-1, 'lewa'), (1, 'prawa')):
        zarys = [(strona * y, z) for y, z in W.LAMPA_TYLNA]
        lampa, gniazdo = wstawka(b, 3954, 1, zarys, 30.0, 0.0, 110.0)
        czesci.append((f'Lampa tylna {bok}', 'Lampa tylna', lampa, [gniazdo], CZERWONY, (m(500), 0, 0), chrom))
    klamki = [pudlo(m(2072), st * m(752) - m(26), m(888), m(156), m(52), m.detal(20, 0.6)) for st in (-1, 1)]
    for przod, nazwa in ((True, 'Zderzak przedni'), (False, 'Zderzak tylny')):
        listwa, wpusty, gniazda = zderzak(b, W.ZDERZAK, W.ZDERZAK_Z, przod)
        bryla = listwa.cut(dol(b)).fuse(wpusty).removeSplitter()
        czesci.append((nazwa, nazwa, bryla, gniazda, CHROM, (-m(700) if przod else m(700), 0, 0),
                       T('Zderzaki wklej wpustami w szczeliny z przodu i z tyłu nadwozia.')))
    return {'rowki': rowki, 'dodatki': dodatki + klamki, 'czesci': czesci}


def zbuduj(l, luz=0.15, os_mm=3.0):
    """Zestaw Syreny 105 o długości l ze zderzakami."""
    return zbuduj_samochod(WZOR, l, luz, os_mm, _szczegoly, rowki_felgi=8)
