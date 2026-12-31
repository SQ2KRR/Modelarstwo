"""Mocowania według wymiarów zmierzonych przez użytkownika, w mm.
Bryły nie stanowią sprawdzonego projektu wytrzymałościowego.
"""
import math
import FreeCAD as App
import Part
from .jezyk import T
V=App.Vector

def _dodatnie(*w):
    if any(not math.isfinite(x) or x<=0 for x in w): raise ValueError(T('Wymiary muszą być dodatnie i skończone.'))

def plyta_silnika(x,y,t,rozstaw_x,rozstaw_y,otwor,centralny):
    """Cztery otwory w układzie prostokątnym, oś silnika w środku."""
    _dodatnie(x,y,t,rozstaw_x,rozstaw_y,otwor,centralny)
    if min(x-rozstaw_x,y-rozstaw_y)<otwor+2 or centralny+2>=min(x,y):
        raise ValueError(T('Brak materiału przy krawędzi płyty.'))
    if math.hypot(rozstaw_x,rozstaw_y)<centralny+otwor+2:
        raise ValueError(T('Otwory kolidują lub pozostawiają zbyt mały mostek.'))
    if min(rozstaw_x,rozstaw_y)<otwor+1:
        raise ValueError(T('Otwory montażowe są zbyt blisko siebie.'))
    s=Part.makeBox(x,y,t,V(-x/2,-y/2,0))
    for a in (-rozstaw_x/2,rozstaw_x/2):
        for b in (-rozstaw_y/2,rozstaw_y/2):
            s=s.cut(Part.makeCylinder(otwor/2,t,V(a,b,0)))
    return s.cut(Part.makeCylinder(centralny/2,t))

def oprawa_lozyska(srednica, szerokosc, luz, scianka):
    """Przelotowe gniazdo łożyskowe bez zabezpieczenia osiowego."""
    _dodatnie(srednica,szerokosc,scianka)
    if not math.isfinite(luz) or luz<0: raise ValueError(T('Niepoprawny luz.'))
    r=srednica/2+luz
    return Part.makeCylinder(r+scianka,szerokosc).cut(Part.makeCylinder(r,szerokosc))

def tacka(dlugosc,szerokosc,wysokosc,luz,scianka):
    """Otwarta tacka na elektronikę, bez klipsów i bez automatycznych otworów."""
    _dodatnie(dlugosc,szerokosc,wysokosc,scianka)
    if not math.isfinite(luz) or luz<0: raise ValueError(T('Niepoprawny luz.'))
    a,b=dlugosc+2*luz,szerokosc+2*luz
    z=wysokosc+scianka
    return Part.makeBox(a+2*scianka,b+2*scianka,z).cut(Part.makeBox(a,b,z,V(scianka,scianka,scianka)))
