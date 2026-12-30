"""Serwa, dźwignie i popychacze: droga od wału serwa do steru. Wymaga FreeCAD."""
from dataclasses import dataclass

import FreeCAD as App
import Part

from .bryly import V, plyta, pudlo, scal, walec
from .samolot import KOLORY
from .zestaw import Kupne, liczba
from .jezyk import T

__all__ = ['Punkt', 'uklad_serwa', 'dodaj_serwo', 'dodaj_dzwignie', 'dodaj_popychacz', 'otwor_dzwigni']

RAMIE = 12.0            # od wału serwa do otworu popychacza
WYSOKOSC = 12.5         # od powierzchni steru do otworu popychacza
GRUBOSC = 2.0           # dźwigni i ramienia serwa
OBOK = 3.4              # popychacz biegnie obok dźwigni, a nie przez nią


@dataclass(frozen=True)
class Punkt:
    """Miejsce dźwigni: oś zawiasu na powierzchni steru, kierunek na zewnątrz i kierunek grubości."""
    zawias: tuple
    dol: tuple
    bok: tuple


def otwor_dzwigni(p):
    """Otwór popychacza leży dokładnie nad zawiasem, więc wychylenia w obie strony są równe."""
    return V(*p.zawias) + V(*p.dol) * WYSOKOSC


# --- serwo -------------------------------------------------------------------

def uklad_serwa(punkt, ex, ez):
    """Położenie serwa: ex wzdłuż obudowy, ez w stronę wału; punkt to środek dna."""
    ex, ez = V(*ex), V(*ez)
    return App.Placement(V(*punkt), App.Rotation(ex, ez.cross(ex), ez))


def dodaj_serwo(zestaw, s, polozenie, strona, rozsun, przy):
    """Dodaje serwo z ramieniem po podanej stronie (1 albo −1); zwraca otwór ramienia."""
    a, g, wys = s.wymiary
    wal = a / 2 - g / 2
    korpus = pudlo(-a / 2, -g / 2, 0, a, g, s.nad_uszami + 4)
    uszy = pudlo(-s.uszy / 2, -g / 2, s.pod_uszami, s.uszy, g, s.nad_uszami - s.pod_uszami)
    ramie = pudlo(wal - 2.5, -2.5 if strona > 0 else -RAMIE - 2, wys - GRUBOSC, 5, RAMIE + 4.5, GRUBOSC)
    bryla = scal([korpus, uszy, walec(2.4, wys - s.nad_uszami - 4, wal, 0, s.nad_uszami + 4, (0, 0, 1)), ramie])
    bryla.Placement = polozenie
    zestaw.kupne.append(Kupne(s.nazwa, 1, 'stery', bryla, rozsun, przy, s.masa_g))
    return polozenie.multVec(V(wal, strona * RAMIE, wys - GRUBOSC / 2))


# --- dźwignia ----------------------------------------------------------------

def _forma_dzwigni(m, przed, wpust):
    """(ramię, wpust, gniazdo na wpust, otwór); przed: odległość stopki od zawiasu."""
    p, dol, bok = V(*m.zawias), V(*m.dol), V(*m.bok)

    def w(x, d):
        return p + V(x, 0, 0) + dol * d - bok * (GRUBOSC / 2)
    ramie = plyta([w(przed - 1, -3), w(przed + 12, -3), w(przed + 12, 0.5), w(4, 16), w(-4, 16), w(-4, 9),
                   w(przed - 1, 0.5)], bok * GRUBOSC)

    def stopka(luz):
        a = [w(przed + 1 - luz, -wpust - luz), w(przed + 10 + luz, -wpust - luz), w(przed + 10 + luz, 1),
             w(przed + 1 - luz, 1)]
        return plyta([q - bok * luz for q in a], bok * (GRUBOSC + 2 * luz))
    return ramie, stopka(0.0), stopka(0.15), Part.makeCylinder(0.9, 6, otwor_dzwigni(m) - bok * 3, bok)


def dodaj_dzwignie(zestaw, nazwa, ster, miejsce, przed, wpust, rozsun, przy=''):
    """Dodaje dźwignię do zestawu i zwraca ster z gniazdem na jej wpust."""
    ramie, wpust, gniazdo, otwor = _forma_dzwigni(miejsce, przed, wpust)
    dzwignia = max(ramie.cut(ster).Solids, key=lambda s: s.Volume)
    # Wpust sięga powierzchni steru, więc po odjęciu steru od ramienia trzeba go dołożyć.
    zestaw.dodaj(nazwa, scal([dzwignia, wpust]).cut(otwor), kolor=KOLORY['drobne'], rozsun=rozsun, druk='mocny', przy=przy)
    return ster.cut(gniazdo)


# --- popychacz ---------------------------------------------------------------

def dodaj_popychacz(zestaw, od, do, srednica, opis, rozsun, przy):
    """Prosty popychacz między dwoma otworami; punkty są już odsunięte obok dźwigni."""
    os_ = do - od
    dlugosc = 5 * round(os_.Length / 5)
    # Drut Ø1,5 mm waży 14 g/m, rurka węglowa 4/2 mm około 15 g/m, a w jej końcach tkwi drut.
    masa = (0.014 if srednica < 2 else 0.018) * os_.Length
    zestaw.kupne.append(Kupne(f'Popychacz {opis}, około {liczba(dlugosc)} mm', 1, T('od serwa do dźwigni steru'),
                              Part.makeCylinder(srednica / 2, os_.Length, od, os_), rozsun, przy, masa))
