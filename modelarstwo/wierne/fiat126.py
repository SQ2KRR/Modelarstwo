"""Polski Fiat 126p z lat 1973–1984. Wymaga FreeCAD.

Kształt pochodzi z tabeli fiat126_wymiary.py, a podział na części z nadwozie.py. Samochód ma
dwie bryły: niski przód i kabinę, której tylna szyba przechodzi w pochyłą pokrywę silnika.
"""
from ..bryly import V, plyta, pudlo
from ..jezyk import T
from ..profile import lagodnie
from . import fiat126_wymiary as W
from .nadwozie import Wzor, dol, rowek_boczny, wstawka, zbuduj as zbuduj_samochod, zderzak

__all__ = ['zbuduj', 'DLUGOSC', 'WZOR']

DLUGOSC = W.KATALOG['długość']
CHROM, POMARANCZ, CZERWONY, CZARNY = (0.78, 0.79, 0.81), (0.95, 0.50, 0.08), (0.72, 0.08, 0.07), (0.09, 0.09, 0.10)


def _polowa(x):
    """Punkty połowy przekroju: spód, dwie linie przetłoczenia, krawędź maski i łagodny wierzch."""
    y, brzeg, srodek = lagodnie(W.BOK, x), lagodnie(W.GRZBIET, x), lagodnie(W.SRODEK, x)
    return [(y - 42, lagodnie(W.SPOD, x)), (y - 5, lagodnie(W.LINIA_D, x)), (y, lagodnie(W.LINIA_G, x)), (y - 40, brzeg),
            (330, max(srodek, brzeg + 2))]


WZOR = Wzor(
    DLUGOSC, (529.0, 2369.0), W.KATALOG['rozstaw kół'], W.KATALOG['średnica opony'], 134.0, 172.0,
    _polowa, (45.0, 0.0, 0.0, 36.0, 900.0), 2, W.STACJE, (), W.KABINA, W.COKOL, W.OKNA, W.SZYBY, W.LUKI, 312.0, 688.0, 60.0,
    (170.0, 2925.0, 590.0), (850.0, 2640.0, 540.0), (300.0, 2845.0),
    {'nadwozie': (0.86, 0.25, 0.08), 'podwozie': (0.13, 0.13, 0.14), 'felga': (0.74, 0.75, 0.77)})


def _reflektor(b, strona):
    """[(czarna ramka, gniazdo), (szkło, gniazdo w ramce)]."""
    odbij = lambda zarys: [(strona * y, z) for y, z in zarys]
    ramka, gniazdo = wstawka(b, W.STACJE[0], -1, odbij(W.RAMKA_REFLEKTORA), 20.0, 5.0, 70.0)
    szklo, w_ramce = wstawka(b, W.STACJE[0], -1, odbij(W.SZKLO_REFLEKTORA), 28.0, 14.0, 24.0)
    return ramka.cut(w_ramce), gniazdo, szklo


def _tylna_kratka(b, wnetrze):
    """Poziome wloty powietrza u góry pokrywy silnika."""
    m, s = b.m, max(b.m(11), 0.4)
    n = max(3, min(6, int(m(105) / (s + 0.5))))
    return [pudlo(m(2760), -m(330), m(752) + i * m(105) / n, m(300), m(660), s).cut(wnetrze) for i in range(n)]


def _szczegoly(b):
    m, g = b.m, b.m.rowek
    wnetrze = dol(b, g)
    s = max(m(9), 0.4) / b.k
    rowki = [rowek_boczny(b, W.DRZWI, s, [wnetrze]), rowek_boczny(b, W.SZEW_MASKI, s, [wnetrze])]
    rowki += [rowek_boczny(b, linia, s, [wnetrze]) for linia in W.KRATKA_BOCZNA]
    # Szczelina nad reflektorami: maska zachodzi na pas przedni.
    rowki.append(pudlo(0, -m(560), m(712) - m(4.5), m(58) + g, m(1120), s * b.k))
    rowki += _tylna_kratka(b, wnetrze)
    kl = plyta([V(m(x), -m(900), m(z)) for x, z in W.KLAMKA], V(0, m(1800), 0), m(10))
    rowki.append(kl.cut(wnetrze))
    czesci = []
    swiatla = T('Ramki reflektorów, szkła, kierunkowskazy i tylne lampy wklej w gniazda.')
    for strona, bok in ((-1, 'lewa'), (1, 'prawa')):
        ramka, gniazdo, szklo = _reflektor(b, strona)
        czesci.append((f'Ramka reflektora {bok}', 'Ramka reflektora', ramka, [gniazdo], CZARNY, (-m(350), 0, 0), swiatla))
        czesci.append((f'Szkło reflektora {bok}', 'Szkło reflektora', szklo, [], CHROM, (-m(480), 0, 0), swiatla))
        zarys = [(strona * y, z) for y, z in W.KIERUNEK]
        lampa, gniazdo = wstawka(b, W.STACJE[0], -1, zarys, 8.0, 12.0, 60.0)
        czesci.append((f'Kierunkowskaz {bok}', 'Kierunkowskaz', lampa, [gniazdo], POMARANCZ, (-m(420), 0, 0), swiatla))
        zarys = [(strona * y, z) for y, z in W.LAMPA_TYLNA]
        lampa, gniazdo = wstawka(b, 3004, 1, zarys, 12.0, 0.0, 110.0)
        czesci.append((f'Lampa tylna {bok}', 'Lampa tylna', lampa, [gniazdo], CZERWONY, (m(400), 0, 0), swiatla))
    for przod, nazwa in ((True, 'Zderzak przedni'), (False, 'Zderzak tylny')):
        listwa, wpusty, gniazda = zderzak(b, W.ZDERZAK, W.ZDERZAK_Z, przod, 280.0)
        bryla = listwa.cut(dol(b)).fuse(wpusty).removeSplitter()
        czesci.append((nazwa, nazwa, bryla, gniazda, CHROM, (-m(600) if przod else m(600), 0, 0),
                       T('Zderzaki wklej wpustami w szczeliny z przodu i z tyłu nadwozia.')))
    # Znaczek na pasie przednim zachodzi w nadwozie, żeby zrósł się z nim w jedną bryłę.
    x = m(W.STACJE[0])
    znaczek = pudlo(x - m.detal(8, 0.4), -m(32), m(545), m.detal(8, 0.4) + m(30), m(64), m(92))
    return {'rowki': rowki, 'dodatki': [znaczek], 'czesci': czesci}


def zbuduj(l, luz=0.15, os_mm=3.0):
    """Zestaw Polskiego Fiata 126p o długości l ze zderzakami."""
    return zbuduj_samochod(WZOR, l, luz, os_mm, _szczegoly, rowki_felgi=4)
