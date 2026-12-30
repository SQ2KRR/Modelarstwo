"""Fizyka lotu modelu: stateczność, wyważenie, prędkość, dźwigar, napęd.

Nie zależy od FreeCAD. Długości w mm, masy w g, kąty w stopniach, reszta w SI.
Każdy wzór ma źródło w ZRODLA; to metody wstępnego projektu, a nie pomiar.
"""
from dataclasses import dataclass
import math
from .jezyk import T

__all__ = ['Powierzchnia', 'Wynik', 'ZRODLA', 'RURY', 'nachylenie_sily', 'punkt_neutralny',
           'objetosc_usterzenia', 'predkosc_minimalna', 'liczba_reynoldsa',
           'naprezenie_rury', 'dobierz_rure', 'srodek_masy', 'balast']

ZRODLA = {
    'MIT': 'MIT 16.01 Unified Engineering, Lab 11: Basic Aircraft Design Rules (2009)',
    'Scholz': 'D. Scholz, Empennage sizing with the tail volume, INCAS Bulletin 13/3 (2021)',
    'Helmbold': T('Wzór Helmbolda na nachylenie siły nośnej skrzydła o skończonym wydłużeniu'),
    'Munk': T('M. Munk, NACA Report 184: moment kadłuba jako smukłej bryły'),
    'NACA': T('Definicja współczynnika siły nośnej; Cz max = 1,0 przyjęte ostrożnie dla Re około 100 tys.'),
    'belka': T('Zginanie belki; obciążenie eliptyczne, środek siły w 4/(3π) półrozpiętości'),
    'Easy': T('Easy Composites, karta rur węglowych: wytrzymałość 400–500 MPa'),
    'waty': T('Reguła modelarska 88–132 W/kg dla lotu sportowego (MotoCalc, S. Vorkoetter)'),
}

RHO = 1.225                 # kg/m³, poziom morza
G = 9.81
LEPKOSC = 1.46e-5           # m²/s, kinematyczna
CZ_MAX = 1.0
PRZECIAZENIE = 5.0          # wyrwanie z nurkowania w modelu sportowym
WYTRZYMALOSC = 400.0        # MPa, dolna granica z karty rur
ZAPAS = 1.5
SMUKLY_KADLUB = 1.8         # 2·(k2 − k1) Munka dla smukłości około 6
SPRAWNOSC_OGONA = 0.9       # strumień za skrzydłem i kadłubem

# (średnica zewnętrzna, wewnętrzna) typowych rur węglowych, mm
RURY = ((4.0, 2.0), (5.0, 3.0), (6.0, 4.0), (8.0, 6.0), (10.0, 8.0), (12.0, 10.0))


@dataclass(frozen=True)
class Wynik:
    """Jedna policzona wielkość razem z tym, jak ją policzono i jaka jest norma."""
    nazwa: str
    wartosc: float
    jednostka: str
    zakres: tuple            # (od, do); None = bez granicy
    wzor: str
    zrodlo: str
    miejsca: int = 1

    @property
    def w_normie(self):
        od, do = self.zakres
        # Zaokrąglenie do pokazywanej dokładności: 0,0299 nie może świecić na czerwono obok „0,03”.
        w = round(self.wartosc, self.miejsca)
        return (od is None or w >= od) and (do is None or w <= do)


@dataclass(frozen=True)
class Powierzchnia:
    """Obrys połowy płata: ((y, x krawędzi natarcia, cięciwa), …) od osi do końca."""
    pasy: tuple

    def _calka(self, funkcja):
        """Całka po obu połowach; Simpson jest dokładny dla obrysu trapezowego."""
        suma = 0.0
        for (y0, x0, c0), (y1, x1, c1) in zip(self.pasy, self.pasy[1:]):
            srodek = funkcja((x0 + x1) / 2, (c0 + c1) / 2)
            suma += (y1 - y0) / 6 * (funkcja(x0, c0) + 4 * srodek + funkcja(x1, c1))
        return 2 * suma

    @property
    def pole(self):
        return self._calka(lambda x, c: c)

    @property
    def rozpietosc(self):
        return 2 * self.pasy[-1][0]

    @property
    def wydluzenie(self):
        return self.rozpietosc ** 2 / self.pole

    @property
    def cieciwa(self):
        """Średnia cięciwa aerodynamiczna."""
        return self._calka(lambda x, c: c * c) / self.pole

    @property
    def x_ac(self):
        """Środek aerodynamiczny: ćwierć cięciwy uśredniona po powierzchni."""
        return self._calka(lambda x, c: c * (x + c / 4)) / self.pole

    @property
    def x_natarcia(self):
        """Początek średniej cięciwy, od którego podaje się wyważenie."""
        return self.x_ac - self.cieciwa / 4


def nachylenie_sily(wydluzenie):
    """dCz/dα na radian (Helmbold); działa też dla delty o małym wydłużeniu."""
    return 2 * math.pi * wydluzenie / (2 + math.sqrt(4 + wydluzenie ** 2))


def objetosc_usterzenia(pole, ramie, pole_platow, dlugosc):
    """Współczynnik objętości: poziomego z cięciwą skrzydła jako długością, pionowego z rozpiętością."""
    return pole * ramie / (pole_platow * dlugosc)


def punkt_neutralny(platy, ogon=None, objetosc_kadluba=0.0):
    """Położenie x, za którym środek masy czyni model niestatecznym.

    platy: lista Powierzchni (dwupłat ma dwie). Ogon działa w strumieniu
    odchylonym przez skrzydło o 4/(λ+2), a kadłub ciągnie punkt do przodu.
    """
    pole = sum(p.pole for p in platy)
    a = [nachylenie_sily(p.wydluzenie) for p in platy]
    sila = sum(k * p.pole for k, p in zip(a, platy))
    moment = sum(k * p.pole * p.x_ac for k, p in zip(a, platy))
    if ogon is not None:
        wydluzenie = max(p.rozpietosc for p in platy) ** 2 / pole
        k = SPRAWNOSC_OGONA * nachylenie_sily(ogon.wydluzenie) * (1 - 4 / (wydluzenie + 2))
        sila += k * ogon.pole
        moment += k * ogon.pole * ogon.x_ac
    return (moment - SMUKLY_KADLUB * objetosc_kadluba) / sila


def predkosc_minimalna(masa_g, pole_mm2):
    """Prędkość przeciągnięcia w m/s."""
    return math.sqrt(2 * masa_g / 1000 * G / (RHO * pole_mm2 / 1e6 * CZ_MAX))


def liczba_reynoldsa(predkosc, cieciwa_mm):
    return predkosc * cieciwa_mm / 1000 / LEPKOSC


def naprezenie_rury(masa_g, rozpietosc_mm, rura, platy=1):
    """Naprężenie zginające w MPa w osi kadłuba przy przeciążeniu PRZECIAZENIE."""
    z, w = rura
    moment = PRZECIAZENIE * masa_g / 1000 * G * rozpietosc_mm / (3 * math.pi) / platy   # N·mm
    return moment * 32 * z / (math.pi * (z ** 4 - w ** 4))


def dobierz_rure(masa_g, rozpietosc_mm, platy=1):
    """Najcieńsza typowa rura, która wytrzymuje obciążenie z zapasem."""
    for rura in RURY:
        if naprezenie_rury(masa_g, rozpietosc_mm, rura, platy) * ZAPAS <= WYTRZYMALOSC:
            return rura
    raise ValueError(T('Model jest za ciężki na typową rurę węglową do Ø12 mm.'))


def srodek_masy(masy):
    """masy: [(masa, x), …]; zwraca (masa razem, x)."""
    razem = sum(m for m, _ in masy)
    if razem <= 0:
        raise ValueError(T('Suma mas musi być dodatnia.'))
    return razem, sum(m * x for m, x in masy) / razem


def balast(masa, x, x_docelowe, x_balastu):
    """Masa ciężarka w x_balastu, która przesuwa środek masy z x do x_docelowe."""
    wynik = masa * (x - x_docelowe) / (x_docelowe - x_balastu)
    if wynik < 0:
        raise ValueError(T('Ciężarek musi leżeć po przeciwnej stronie docelowego środka masy.'))
    return wynik
