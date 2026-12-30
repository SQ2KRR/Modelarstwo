"""Złącza montażowe dla segmentów drukowanych z podziałem. Wymaga FreeCAD."""
import FreeCAD as App
import Part
import math
from .jezyk import T

__all__ = ['jaskolczy_ogon', 'kolkowe', 'zakladka', 'wstaw_zlacze']
V = App.Vector
domyslny_luz = 0.2


def _trapez(szerokosc, glebokosc, kat_deg, wysokosc, luz=0.0, znak=1):
    t = math.tan(math.radians(kat_deg))
    w_gora = max(0.5, szerokosc - 2 * t * glebokosc)
    l = luz if znak < 0 else 0.0
    pts = [V(0, -szerokosc / 2 - l, 0),
           V(glebokosc + l, -w_gora / 2 - l, 0),
           V(glebokosc + l, w_gora / 2 + l, 0),
           V(0, szerokosc / 2 + l, 0)]
    face = Part.Face(Part.makePolygon(pts + [pts[0]]))
    return face.extrude(V(0, 0, wysokosc + (luz if znak < 0 else 0.0)))


def jaskolczy_ogon(szerokosc, glebokosc, wysokosc=10.0, kat=20.0, luz=None):
    if luz is None:
        luz = domyslny_luz
    if szerokosc <= 0 or glebokosc <= 0 or wysokosc <= 0:
        raise ValueError(T('Wymiary złącza muszą być dodatnie.'))
    if not (0 < kat < 60):
        raise ValueError(T('Kąt jaskółczego ogona w (0°, 60°).'))
    if luz < 0:
        raise ValueError(T('Luz musi być nieujemny.'))
    wyp = _trapez(szerokosc, glebokosc, kat, wysokosc, luz=0.0, znak=1)
    gniaz = _trapez(szerokosc, glebokosc, kat, wysokosc, luz=luz, znak=-1)
    return wyp, gniaz


def kolkowe(srednica_kolka, dlugosc_kolka, liczba_kolki=2, rozstaw=10.0,
             srednica_otworu=None, luz=None, wysokosc=10.0):
    if luz is None:
        luz = domyslny_luz
    if srednica_kolka <= 0 or dlugosc_kolka <= 0 or wysokosc <= 0:
        raise ValueError(T('Wymiary kołka i wysokość muszą być dodatnie.'))
    if liczba_kolki < 1:
        raise ValueError(T('Wymagane co najmniej 1 kołek.'))
    if srednica_otworu is None:
        srednica_otworu = srednica_kolka + 2 * luz

    baza_w = Part.makeBox(rozstaw * (liczba_kolki - 1) + 2 * srednica_kolka,
                          2 * srednica_kolka, wysokosc / 2, V(0, 0, -wysokosc / 2))
    wyp = baza_w
    for i in range(liczba_kolki):
        x = i * rozstaw
        kolek = Part.makeCylinder(srednica_kolka / 2, dlugosc_kolka,
                                   V(x, 0, -wysokosc / 2), V(0, 0, -1))
        wyp = wyp.fuse(kolek)

    baza_g = Part.makeBox(rozstaw * (liczba_kolki - 1) + 2 * srednica_kolka + 2 * luz,
                          2 * srednica_kolka + 2 * luz, wysokosc / 2,
                          V(-luz, -luz, -wysokosc / 2))
    gniaz = baza_g
    for i in range(liczba_kolki):
        x = i * rozstaw
        otwor = Part.makeCylinder(srednica_otworu / 2, wysokosc * 2,
                                   V(x, 0, -wysokosc), V(0, 0, 1))
        gniaz = gniaz.cut(otwor)
    return wyp, gniaz


def zakladka(szerokosc, dlugosc, wysokosc=10.0, luz=None):
    if luz is None:
        luz = domyslny_luz
    if szerokosc <= 0 or dlugosc <= 0 or wysokosc <= 0:
        raise ValueError(T('Wymiary zakładki muszą być dodatnie.'))
    wyp = Part.makeBox(szerokosc, dlugosc, wysokosc, V(0, 0, 0))
    gniaz = Part.makeBox(szerokosc + 2 * luz, dlugosc + 2 * luz, wysokosc + luz,
                          V(-luz, -luz, 0))
    return wyp, gniaz


def wstaw_zlacze(bryla, zlacze, pozycja, kierunek, tryb='fuse'):
    if tryb not in ('fuse', 'cut'):
        raise ValueError(T("tryb musi być 'fuse' lub 'cut'."))
    zlacze = zlacze.copy()
    if kierunek.Length < 1e-9:
        raise ValueError(T('Kierunek nie może być zerowy.'))
    kierunek = kierunek.normalize()
    from FreeCAD import Rotation
    obrot = Rotation(V(0, 0, 1), kierunek)
    zlacze.Placement = App.Placement(pozycja, obrot)
    return bryla.fuse(zlacze) if tryb == 'fuse' else bryla.cut(zlacze)
