"""Ustawienie części na stole drukarki. Wymaga FreeCAD.

Najniższe położenie bywa najgorsze: kadłub na leżąco dotyka stołu jedną linią.
Dlatego najpierw liczy się płaska podstawa i brak podpór, potem wysokość.
"""
from dataclasses import dataclass
import math

import FreeCAD as App

from .granice import granice

__all__ = ['Ustawienie', 'optymalna_orientacja']

V = App.Vector
NAWIS = math.cos(math.radians(44))    # ścianę pochyloną dokładnie o 45° drukarka jeszcze ułoży
PODSTAWA_MIN = 0.35      # część rzutu na stół, poniżej której wydruk łatwo się odrywa
KARA_ZA_CHWIEJNOSC = 1e5
KARA_ZA_WYSOKOSC = 2.0   # mm² podpór, które „opłaca się” dać za 1 mm wysokości mniej


@dataclass
class Ustawienie:
    ksztalt: object
    obrot: object
    podpory_mm2: float
    styk_mm2: float


def _trojkaty(ksztalt):
    """Lista (normalna, środek, pole, najdalsze punkty) siatki powierzchni."""
    punkty, sciany = ksztalt.tessellate(0.2)
    wynik = []
    for i, j, k in sciany:
        a, b, c = punkty[i], punkty[j], punkty[k]
        n = (b - a).cross(c - a)
        if n.Length < 1e-9:
            continue
        wynik.append((n * (1 / n.Length), (a, b, c), n.Length / 2))
    return wynik


def _kierunki_dolu(ksztalt):
    """Kandydaci na spód: duże płaskie ściany i sześć kierunków osi."""
    osie = [V(*w) for w in ((0, 0, -1), (0, 0, 1), (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0))]
    plaskie = [f for f in ksztalt.Faces if f.Surface.TypeId == 'Part::GeomPlane']
    prog = 0.1 * max((f.Area for f in plaskie), default=0)
    for f in plaskie:
        n = f.normalAt(0, 0)
        if f.Area >= prog and all((n - o).Length > 0.02 for o in osie):
            osie.append(n)
    return osie[:24]


def _ocena(trojkaty, dol):
    """(podpory, styk ze stołem, wysokość) dla danego kierunku dołu."""
    rzuty = [[p.dot(dol) for p in t[1]] for t in trojkaty]
    spod = max(max(r) for r in rzuty)
    gora = min(min(r) for r in rzuty)
    podpory = styk = 0.0
    for (n, _, pole), r in zip(trojkaty, rzuty):
        nachylenie = n.dot(dol)
        if nachylenie < NAWIS:
            continue
        if nachylenie > 0.999 and min(r) > spod - 0.02:
            styk += pole
        else:
            podpory += pole
    return podpory, styk, spod - gora


def _na_stol(ksztalt, dol, pole):
    """Obraca częścią tak, by zmieściła się na stole, i stawia ją na Z=0."""
    podstawa = App.Rotation(dol, V(0, 0, -1))
    for kat in (0, 90, 45, 30, 60):
        obrot = App.Rotation(V(0, 0, 1), kat).multiply(podstawa)
        kopia = ksztalt.copy()
        kopia.Placement = App.Placement(V(), obrot).multiply(kopia.Placement)
        g = granice(kopia)
        if g.XLength <= pole[0] + 1e-3 and g.YLength <= pole[1] + 1e-3 and g.ZLength <= pole[2] + 1e-3:
            kopia.translate(V(-g.XMin, -g.YMin, -g.ZMin))
            return kopia, obrot
    return None


def optymalna_orientacja(ksztalt, pole, margines=0.0, podstawa=PODSTAWA_MIN, pion=None):
    """Najlepsze Ustawienie części na stole albo None, gdy się nie mieści.

    pion: oś części (0, 1, 2), która musi stać pionowo; None = dowolnie.
    """
    pole = tuple(p - 2 * margines for p in pole)
    trojkaty = _trojkaty(ksztalt)
    oceny = []
    kierunki = _kierunki_dolu(ksztalt)
    if pion is not None:
        kierunki = [d for d in kierunki[:6] if abs(d[pion]) > 0.5]
    for nr, dol in enumerate(kierunki):
        podpory, styk, wysokosc = _ocena(trojkaty, dol)
        rzut = sum(p * max(0.0, n.dot(dol)) for n, _, p in trojkaty)
        # Łagodniejszy próg tylko dla ustawień wzdłuż osi: część oparta na skośnej ścianie się przewraca.
        chwiejna = styk < (podstawa if nr < 6 else PODSTAWA_MIN) * rzut
        koszt = podpory + KARA_ZA_WYSOKOSC * wysokosc + KARA_ZA_CHWIEJNOSC * chwiejna
        oceny.append((koszt, podpory, styk, dol))
    for _, podpory, styk, dol in sorted(oceny, key=lambda o: o[0]):
        ustawiona = _na_stol(ksztalt, dol, pole)
        if ustawiona:
            return Ustawienie(*ustawiona, podpory, styk)
    return None
