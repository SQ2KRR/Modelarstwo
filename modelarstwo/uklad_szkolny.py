"""Parametry autorskiego lekkiego górnopłata trzykanałowego, bez FreeCAD."""
from dataclasses import dataclass
from functools import cached_property
from math import radians, tan
from types import SimpleNamespace
from . import fizyka
from .jezyk import T

WYMIARY_SZKOLNE = (600., 860., 170.)
WYMIARY_SZKOLNE_DLUGI_PLAT = (600., 950., 190.)
WZNIOS_STOPNIE = 6.
KAT_NATAR_CAD = 0.0  # brak potwierdzonego kąta ustawienia w locie; profil i usterzenie nominalnie poziome


@dataclass(frozen=True)
class UkladSzkolny:
    l: float
    b: float
    h: float
    natarcie_procent: float = 33.
    szerokosc_kadluba: float = 50.
    limit_polowy_ogona: float = float("inf")

    def __post_init__(self):
        if not (500 <= self.l <= 850 and 700 <= self.b <= 1200 and 130 <= self.h <= 250):
            raise ValueError(T('Szkolny: dopuszczalny zakres prototypu to długość 500–850, rozpiętość 700–1200, wysokość 130–250 mm.'))
        if not 25 <= self.natarcie_procent <= 34:
            raise ValueError(T('Położenie natarcia poza zakresem.'))
        if not 44 <= self.szerokosc_kadluba <= 75:
            raise ValueError(T('Wyposażenie przekracza zakres szerokości kadłuba szkolnego.'))

    @property
    def xw(self): return self.l * self.natarcie_procent / 100
    @property
    def c(self): return .28*self.l
    @property
    def polszerokosc(self): return self.szerokosc_kadluba/2
    @property
    def z_pod(self): return .30*self.h
    @property
    def x_koniec_pod(self): return self.xw+self.c+18.
    @property
    def z_belki(self): return .52*self.z_pod
    @property
    def r_belki(self): return 10.
    @property
    def z_ogona(self): return self.z_belki+self.r_belki+3
    @property
    def cieciwa_ogona(self): return .275*self.l
    @property
    def polowa_ogona(self):
        # Objętość statecznika poziomego 0,48; pole trapezu o cięciwach 1 i 0,75.
        c=self.cieciwa_ogona
        ramie=self.l-.77*c-self.x_ac
        return min(self.limit_polowy_ogona, .19*self.b, .48*self.pole_platow*self.c/(ramie*1.75*c))
    @property
    def x_ogona(self): return self.l-self.cieciwa_ogona
    @property
    def wysokosc_pionowego(self): return self.h-self.z_ogona
    @property
    def c_pionowego(self):
        # Trapez o zbieżności 0,45 i współczynnik objętości 0,028.
        cel=.028*self.pole_platow*self.b
        ramie=lambda c:self.l-.65*c-self.x_ac
        c=.18*self.l
        for _ in range(10):
            c=cel/ max(1.,.725*self.wysokosc_pionowego*ramie(c))
        return c
    @cached_property
    def platowiec(self): return fizyka.Powierzchnia(((0.,self.xw,self.c),(self.b/2,self.xw,self.c)))
    @property
    def pole_platow(self): return self.platowiec.pole
    @property
    def cieciwa_srednia(self): return self.c
    @property
    def x_ac(self): return self.platowiec.x_ac
    @cached_property
    def poziomy(self):
        c=self.cieciwa_ogona
        return fizyka.Powierzchnia(((0.,self.x_ogona,c),(self.polowa_ogona,self.x_ogona+.25*c,.75*c)))
    @property
    def vh(self): return fizyka.objetosc_usterzenia(self.poziomy.pole,self.poziomy.x_ac-self.x_ac,self.pole_platow,self.c)
    @property
    def vv(self):
        c=self.c_pionowego
        return fizyka.objetosc_usterzenia(.725*c*self.wysokosc_pionowego,self.l-.65*c-self.x_ac,self.pole_platow,self.b)
    @property
    def x_neutralny(self):
        v=.85*self.szerokosc_kadluba*self.z_pod*self.x_koniec_pod
        return fizyka.punkt_neutralny([self.platowiec],self.poziomy,v)
    @property
    def x_docelowy(self): return self.x_neutralny-.12*self.c
    @property
    def plat(self): return SimpleNamespace(natarcie=lambda y:self.xw)
    @property
    def typ(self): return SimpleNamespace(vh=self.vh)
    @property
    def skos(self): return tan(radians(WZNIOS_STOPNIE))
