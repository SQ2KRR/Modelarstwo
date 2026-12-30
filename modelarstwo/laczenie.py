"""Kołki ustalające na płaskim styku dwóch części. Wymaga FreeCAD.

Do modeli wystawowych: kołek ustala położenie i powiększa powierzchnię klejenia,
nie jest policzonym połączeniem nośnym.
"""
import math
from itertools import combinations

import FreeCAD as App
import Part

from .granice import odcinki
from .jezyk import T

__all__ = ['polacz_kolkami', 'SREDNICE_KOLKOW', 'FILAMENT']

V = App.Vector
# 1,75 mm to kawałek filamentu: mieści się w cienkich częściach, w których
# drukowany kołek i tak by się łamał.
FILAMENT = 1.75
SREDNICE_KOLKOW = (5.0, 4.0, 3.0, 2.0, FILAMENT)
SCIANKA_MIN = 0.8
SIATKA = 11
ODSUNIECIE = 2.45        # środek skóry modelu latającego (komora.SKORA)


def _kierunek(os):
    return V(*(int(i == os) for i in range(3)))


def _przekroj_wspolny(a, b, os, styk):
    """Pole, którym części naprawdę się stykają (bez otworów i wrębów)."""
    kier = _kierunek(os)
    pola = []
    for bryla, znak in ((a, -1), (b, 1)):
        druty = bryla.slice(kier, styk + znak * 0.01)
        if not druty:
            return None
        pole = Part.makeFace(druty, 'Part::FaceMakerBullseye')
        pole.translate(kier * (-znak * 0.01))
        pola.append(pole)
    wspolne = pola[0].common(pola[1])
    return wspolne if wspolne.Faces else None


def _miejsca(przekroj, os):
    """Punkty wewnątrz przekroju z odległością od najbliższej krawędzi, od najgrubszego miejsca."""
    osie = [i for i in range(3) if i != os]
    zakres = odcinki(przekroj)
    krawedzie = Part.makeCompound(przekroj.Edges)
    punkty = []
    for i in range(SIATKA):
        for j in range(SIATKA):
            p = [zakres[k][0] for k in range(3)]
            for k, n in zip(osie, (i, j)):
                od, do = zakres[k]
                p[k] = od + (do - od) * (n + 0.5) / SIATKA
            punkty.append(V(*p))
    punkty += _wzdluz_obrysu(przekroj, os)
    wewnatrz = [p for p in punkty if any(f.isInside(p, 1e-6, True) for f in przekroj.Faces)]
    return sorted(((krawedzie.distToShape(Part.Vertex(p))[0], p) for p in wewnatrz), key=lambda w: -w[0])


def _wzdluz_obrysu(przekroj, os):
    """Punkty tuż pod powierzchnią; w cienką ściankę wydrążonego kadłuba siatka nie trafia."""
    kier, wynik = _kierunek(os), []
    for drut in (f.OuterWire for f in przekroj.Faces):
        p = drut.discretize(25)
        for a, b, c in zip(p, p[1:], p[2:]):
            bok = (c - a).cross(kier)
            if bok.Length > 1e-6:
                bok = bok * (ODSUNIECIE / bok.Length)
                wynik += [b + bok, b - bok]
    return wynik


def _w_materiale(bryla, punkt, kier, promien, glebokosc):
    ochronny = Part.makeCylinder(promien, glebokosc, punkt, kier)
    return bryla.common(ochronny).Volume >= ochronny.Volume * (1 - 1e-3)


def _dobre_miejsca(a, b, os, miejsca, srednica, glebokosc, luz):
    promien = srednica / 2 + luz + SCIANKA_MIN
    kier = _kierunek(os)
    dobre = []
    for odleglosc, punkt in miejsca:
        if odleglosc < promien or len(dobre) >= 24:
            break
        if (_w_materiale(a, punkt, -kier, promien, glebokosc + SCIANKA_MIN)
                and _w_materiale(b, punkt, kier, promien, glebokosc + SCIANKA_MIN)):
            dobre.append(punkt)
    return dobre


def _para(punkty, srednica, luz):
    """Dwa najdalsze miejsca: jeden kołek pozwala częściom się obrócić."""
    odstep = srednica + 2 * luz + 2 * SCIANKA_MIN
    pary = [(p, q) for p, q in combinations(punkty, 2) if (p - q).Length >= odstep]
    if not pary:
        return punkty[:1]
    return list(max(pary, key=lambda w: (w[0] - w[1]).Length))


def polacz_kolkami(a, b, os, styk, srednica=4.0, luz=0.15):
    """Wierci gniazda w obu częściach i zwraca (a, b, kołki, średnica).

    Zaczyna od podanej średnicy i schodzi do cieńszych, aż znajdzie miejsce
    w pełnym materiale. Bez miejsca oddaje części bez zmian i pustą listę:
    płaski styk nadal da się skleić.
    """
    if os not in (0, 1, 2) or not math.isfinite(styk) or srednica <= 0 or luz < 0:
        raise ValueError(T('Niepoprawne parametry kołka.'))
    if (abs(odcinki(a)[os][1] - styk) > 0.05) and (abs(odcinki(b)[os][0] - styk) > 0.05):
        raise ValueError(T('Części nie mają wspólnej płaszczyzny styku.'))
    przekroj = _przekroj_wspolny(a, b, os, styk)
    if przekroj is None:
        return a, b, [], 0.0
    miejsca = _miejsca(przekroj, os)
    kier = _kierunek(os)
    for d in (s for s in SREDNICE_KOLKOW if s <= srednica + 1e-6):
        for glebokosc in (max(4.0, 1.6 * d), max(2.5, d)):
            punkty = _para(_dobre_miejsca(a, b, os, miejsca, d, glebokosc, luz), d, luz)
            if punkty:
                return (*_wykonaj(a, b, kier, punkty, d, glebokosc, luz), d)
    return a, b, [], 0.0


def _wykonaj(a, b, kier, punkty, srednica, glebokosc, luz):
    r = srednica / 2
    kolki = []
    for p in punkty:
        a = a.cut(Part.makeCylinder(r + luz, glebokosc, p, -kier))
        b = b.cut(Part.makeCylinder(r + luz, glebokosc, p, kier))
        # Krótszy o 0,4 mm od gniazd: zostaje miejsce na klej.
        kolki.append(_kolek(r, 2 * glebokosc - 0.4, p - kier * (glebokosc - 0.2), kier))
    return a, b, kolki


def _kolek(promien, dlugosc, punkt, kier):
    """Walec ze spłaszczeniem: drukuje się na leżąco, więc warstwy biegną wzdłuż."""
    kolek = Part.makeCylinder(promien, dlugosc)
    if 2 * promien > FILAMENT:
        bok = 4 * promien
        kolek = kolek.cut(Part.makeBox(bok, bok, dlugosc, V(-bok / 2, promien * 0.84, 0)))
    kolek.Placement = App.Placement(punkt, App.Rotation(V(0, 0, 1), kier))
    return kolek
