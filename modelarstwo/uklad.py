"""Układ samolotu: proporcje typów i wymiary, które z nich wynikają.

Nie zależy od FreeCAD, więc całą fizykę da się policzyć i sprawdzić bez brył.
Układ: nos w x = 0, ogon w x = l, skrzydła wzdłuż y, ziemia w z = 0; mm.
"""
from dataclasses import dataclass, replace
from functools import cached_property
import math

from . import fizyka, profile
from .jezyk import T

__all__ = ['Plat', 'Typ', 'TYPY', 'Obrys', 'Ogon', 'Uklad', 'PRETY', 'SCIANKA']

# Średnice prętów stalowych, węglowych i drutu, które da się kupić.
PRETY = (12.0, 10.0, 8.0, 6.0, 5.0, 4.0, 3.0, 2.5, 2.0, 1.5, 1.0, 0.8, 0.5)
SCIANKA = 0.8               # dwie ścieżki dyszy 0,4 mm


@dataclass(frozen=True)
class Plat:
    """Skrzydło; długości jako ułamek l, wysokość jako ułamek wysokości kadłuba."""
    x: float
    cieciwa: float
    zbieznosc: float        # cięciwa końcowa / cięciwa przy kadłubie
    z: float
    profil: str
    skos: float = 0.30      # punkt cięciwy leżący na prostej: 0,30 – najgrubsze miejsce, 1 – prosty spływ


@dataclass(frozen=True)
class Typ:
    """Proporcje samolotu. Długości jako ułamek l, wysokości jako ułamek wysokości kadłuba."""
    szerokosc: float        # szerokość kadłuba / l
    przekroje: tuple        # (x, półszerokość 0–1, dół, góra, wykładnik)
    plat: Plat
    vh: float               # docelowa objętość statecznika poziomego; 0 = układ bez niego
    vv: float               # docelowa objętość statecznika pionowego
    zapas: float            # docelowy zapas stateczności w wersji latającej
    wysokosc: float = 9.9   # największa wysokość kadłuba / l; ponad nią rośnie tylko statecznik
    podwozie_x: float = 0.0     # 0 = bez podwozia, model stoi na podstawce
    kabina: tuple = ()          # (od, do, wysokość dna, wierzchołek)
    okna: tuple = ()            # ((od, do), …) okna boczne kabiny zamkniętej
    smiglo: bool = True
    gorny: Plat = None          # drugi płat dwupłata
    gondole: tuple = ()         # (promień, wysunięcie przed skrzydło, długość) / l


_GORNOPLAT = (
    (0.00, 0.55, 0.34, 0.62, 2.3), (0.04, 0.72, 0.28, 0.67, 2.4), (0.12, 0.90, 0.24, 0.71, 2.8),
    (0.19, 0.98, 0.22, 0.745, 3.2), (0.245, 1.00, 0.215, 0.88, 3.6), (0.29, 1.00, 0.215, 0.95, 4.0),
    (0.40, 1.00, 0.22, 0.955, 4.0), (0.53, 0.94, 0.245, 0.93, 3.6), (0.66, 0.74, 0.31, 0.83, 3.0),
    (0.82, 0.48, 0.41, 0.73, 2.6), (0.97, 0.26, 0.50, 0.67, 2.3))

TYPY = {
    'samolot': Typ(
        0.125, _GORNOPLAT, Plat(0.275, 0.25, 0.92, 0.845, '2415'), 0.50, 0.030, 0.12, 0.2955,
        podwozie_x=0.215, okna=((0.300, 0.375), (0.390, 0.465), (0.480, 0.540))),
    'dolnoplat': Typ(
        0.130, (
            (0.00, 0.55, 0.32, 0.62, 2.1), (0.04, 0.74, 0.26, 0.67, 2.2), (0.12, 0.92, 0.22, 0.71, 2.3),
            (0.25, 1.00, 0.20, 0.735, 2.5), (0.40, 1.00, 0.20, 0.74, 2.5), (0.55, 0.90, 0.225, 0.725, 2.4),
            (0.70, 0.66, 0.30, 0.70, 2.3), (0.84, 0.45, 0.40, 0.67, 2.2), (0.97, 0.26, 0.47, 0.64, 2.2)),
        Plat(0.255, 0.27, 0.60, 0.325, '2415'), 0.50, 0.030, 0.10, 0.271,
        podwozie_x=0.190, kabina=(0.27, 0.56, 0.665, 0.95)),
    'akrobacyjny': Typ(
        0.145, (
            (0.00, 0.60, 0.30, 0.64, 2.0), (0.04, 0.80, 0.24, 0.70, 2.0), (0.12, 0.96, 0.20, 0.735, 2.1),
            (0.25, 1.00, 0.19, 0.75, 2.2), (0.42, 0.98, 0.195, 0.75, 2.2), (0.58, 0.84, 0.23, 0.735, 2.2),
            (0.72, 0.62, 0.30, 0.71, 2.2), (0.85, 0.42, 0.38, 0.68, 2.2), (0.97, 0.26, 0.46, 0.64, 2.2)),
        Plat(0.260, 0.29, 0.55, 0.40, '0015'), 0.50, 0.035, 0.08, 0.35,
        podwozie_x=0.170, kabina=(0.30, 0.58, 0.67, 0.93)),
    'szybowiec': Typ(
        0.100, (
            (0.00, 0.18, 0.31, 0.40, 2.0), (0.02, 0.45, 0.235, 0.49, 2.0), (0.07, 0.76, 0.165, 0.60, 2.0),
            (0.15, 0.96, 0.12, 0.68, 2.0), (0.27, 1.00, 0.11, 0.72, 2.0), (0.40, 0.90, 0.14, 0.72, 2.0),
            (0.52, 0.64, 0.25, 0.695, 2.0), (0.66, 0.44, 0.35, 0.66, 2.0), (0.82, 0.35, 0.41, 0.63, 2.1),
            (0.97, 0.30, 0.45, 0.62, 2.1)),
        Plat(0.290, 0.18, 0.55, 0.56, '2415'), 0.55, 0.020, 0.12, 0.22,
        kabina=(0.075, 0.27, 0.515, 0.80), smiglo=False),
    'dwuplat': Typ(
        0.125, (
            (0.00, 0.72, 0.40, 0.86, 2.1), (0.04, 0.90, 0.32, 0.94, 2.1), (0.12, 1.00, 0.27, 0.99, 2.2),
            (0.25, 1.00, 0.26, 1.02, 2.3), (0.42, 0.98, 0.27, 1.02, 2.3), (0.58, 0.84, 0.32, 1.00, 2.3),
            (0.72, 0.64, 0.41, 0.96, 2.2), (0.85, 0.44, 0.52, 0.92, 2.2), (0.97, 0.27, 0.62, 0.88, 2.2)),
        Plat(0.270, 0.200, 0.95, 0.40, '2415'), 0.45, 0.030, 0.12, 0.235,
        podwozie_x=0.165, kabina=(0.45, 0.62, 0.94, 1.26),
        gorny=Plat(0.225, 0.205, 0.95, 1.50, '2415')),
    'dwusilnikowy': Typ(
        0.115, (
            (0.00, 0.22, 0.40, 0.52, 2.0), (0.03, 0.50, 0.32, 0.61, 2.1), (0.08, 0.76, 0.265, 0.67, 2.3),
            (0.15, 0.95, 0.23, 0.73, 2.8), (0.20, 1.00, 0.22, 0.87, 3.4), (0.25, 1.00, 0.215, 0.95, 4.0),
            (0.42, 1.00, 0.22, 0.955, 4.0), (0.54, 0.94, 0.245, 0.93, 3.6), (0.67, 0.74, 0.31, 0.84, 3.0),
            (0.82, 0.48, 0.41, 0.74, 2.6), (0.97, 0.26, 0.50, 0.68, 2.3)),
        Plat(0.290, 0.210, 0.75, 0.850, '2415'), 0.60, 0.045, 0.12, 0.27,
        podwozie_x=0.250, okna=((0.255, 0.330), (0.345, 0.420), (0.435, 0.500)),
        smiglo=False, gondole=(0.045, 0.110, 0.300)),
    'delta': Typ(
        0.125, (
            (0.00, 0.55, 0.30, 0.62, 2.1), (0.05, 0.74, 0.25, 0.68, 2.2), (0.15, 0.94, 0.20, 0.74, 2.4),
            (0.30, 1.00, 0.18, 0.78, 2.6), (0.55, 1.00, 0.18, 0.78, 2.6), (0.75, 0.90, 0.20, 0.74, 2.5),
            (0.90, 0.72, 0.25, 0.68, 2.3), (0.98, 0.58, 0.29, 0.62, 2.2)),
        Plat(0.340, 0.600, 0.20, 0.46, '0010', 1.0), 0.0, 0.035, 0.10, 0.258,
        podwozie_x=0.420, kabina=(0.15, 0.40, 0.715, 1.02)),
}
# Kształt motolotni jest dopiero szkicem: pożycza układ górnopłata.
TYPY['motolotnia'] = TYPY['samolot']


class Obrys:
    """Skrzydło w milimetrach: cięciwa, profil i miejsce na pręt w dowolnej odległości od osi."""

    def __init__(self, uklad, plat, nasada, dno):
        self.w, self.plat = uklad, plat
        self.nasada = nasada            # do tej odległości cięciwa jest stała
        self.dno = dno                  # początek bryły skrzydła
        self.cieciwa = plat.cieciwa * uklad.l
        self.x, self.z = plat.x * uklad.l, plat.z * uklad.hk
        self.polowa = uklad.b / 2

    def cieciwa_w(self, y):
        """Cięciwa w odległości y od osi; w gnieździe kadłuba stała.

        Zbieżna nasada byłaby najszersza na dnie gniazda i nie dałaby się wsunąć.
        """
        u = max(0.0, abs(y) - self.nasada) / (self.polowa - self.nasada)
        return self.cieciwa * (1 - (1 - self.plat.zbieznosc) * u)

    def natarcie(self, y):
        return self.x + self.plat.skos * (self.cieciwa - self.cieciwa_w(y))

    @cached_property
    def profil(self):
        punkty = profile.naca4(self.plat.profil, 36)
        return profile.z_gruboscia_splywu(punkty, SCIANKA / (self.cieciwa * self.plat.zbieznosc))

    def przeswit(self, x, y):
        """(dół, góra) skrzydła w punkcie (x, y), jako z w układzie modelu."""
        c = self.cieciwa_w(y)
        dol, gora = profile.przeswit(self.profil, (x - self.natarcie(y)) / c)
        return self.z + dol * c, self.z + gora * c

    def zakres_z(self):
        z = [p[1] for p in self.profil]
        return self.z + min(z) * self.cieciwa, self.z + max(z) * self.cieciwa

    def zawias(self, y):
        """Położenie osi obrotu lotki albo sterolotki.

        W delcie ster ma stałą szerokość: część cięciwy dałaby u nasady ster
        większy od połowy zwykłego skrzydła.
        """
        splyw = self.natarcie(y) + self.cieciwa_w(y)
        if self.plat.skos > 0.6:
            return splyw - 0.13 * self.cieciwa
        return splyw - 0.24 * self.cieciwa_w(y)

    @cached_property
    def powierzchnia(self):
        return fizyka.Powierzchnia(tuple((y, self.natarcie(y), self.cieciwa_w(y))
                                         for y in (0.0, self.nasada, self.polowa)))

    def _zasieg_preta(self, promien, x):
        """Jak daleko od osi modelu pręt w położeniu x ma jeszcze ściankę; (zasięg, z)."""
        z = sum(self.przeswit(x, 0)) / 2
        zasieg = 0.0
        for i in range(101):
            y = self.polowa * 0.94 * i / 100
            if not 0.02 < (x - self.natarcie(y)) / self.cieciwa_w(y) < 0.98:
                break
            dol, gora = self.przeswit(x, y)
            if min(gora - z, z - dol) < promien:
                break
            zasieg = y
        return zasieg, z

    def dobierz_pret(self, najwiekszy, potrzebny, najdalej, od=24, do=80):
        """(średnica, x, z, zasięg) najgrubszego pręta, który sięga co najmniej tak daleko.

        od, do: zakres położeń pręta w procentach cięciwy.
        """
        for d in (p for p in PRETY if p <= najwiekszy + 1e-6):
            promien = d / 2 + self.w.luz + SCIANKA
            proby = []
            for u in range(od, do + 1, 2):
                x = self.x + self.cieciwa * u / 100
                zasieg, z = self._zasieg_preta(promien, x)
                proby.append((min(zasieg, najdalej), -x, z))
            # Przy równym zasięgu wygrywa położenie bliżej nosa: za prętem zostaje miejsce na serwo.
            zasieg, x, z = max(proby)
            if zasieg >= potrzebny:
                return d, -x, z, zasieg
        raise ValueError(T('Skrzydło jest za cienkie na jakikolwiek pręt – powiększ model.'))


@dataclass(frozen=True)
class Ogon:
    """Usterzenie w milimetrach, policzone ze współczynników objętości."""
    grubosc: float
    z: float                # środek statecznika poziomego
    spod_steru: float       # dolna krawędź statecznika pionowego za kadłubem
    cieciwa: float          # statecznika poziomego; 0 = brak
    polrozpietosc: float
    cieciwa_v: float        # nasady statecznika pionowego
    wierzch: float
    zawias: float           # wspólna oś steru wysokości i kierunku
    wpust: tuple            # (od, do) wpustu, który łączy oba stateczniki


class Uklad:
    """Samolot danego typu w konkretnej wielkości i przeznaczeniu."""

    def __init__(self, nazwa_typu, l, b, h, pret=3.0, luz=0.15, szczegoly=True, latajacy=False, natarcie_procent=None):
        self.typ = TYPY[nazwa_typu]
        if natarcie_procent is not None and nazwa_typu == 'samolot' and latajacy:
            if not 25.0 <= natarcie_procent <= 34.0:
                raise ValueError(T('Położenie natarcia poza zakresem 25–34% długości.'))
            self.typ = replace(self.typ, plat=replace(self.typ.plat, x=natarcie_procent / 100.0))
        self.l, self.b, self.h = l, b, h
        self.pret, self.luz = pret, luz
        self.szczegoly, self.latajacy = szczegoly, latajacy
        self.hk = min(h, self.typ.wysokosc * l)
        self.polszerokosc = self.typ.szerokosc * l / 2
        # Pół grubości przegrody między gniazdami lewego i prawego skrzydła.
        # W modelu latającym biegnie w niej jeszcze kanał na przewody serw.
        self.dno_gniazda = max(6.0 if latajacy else 1.5, 0.16 * self.polszerokosc)
        self.plat = Obrys(self, self.typ.plat, self.polszerokosc, self.dno_gniazda)
        self.gorny = Obrys(self, self.typ.gorny, 0.0, 0.0) if self.typ.gorny else None

    @property
    def platy(self):
        return [self.plat] + ([self.gorny] if self.gorny else [])

    @property
    def blacha(self):
        """Grubość płaskich części: stateczników i wpustów."""
        if self.latajacy:
            return max(5.0, min(6.0, 0.0075 * self.l))   # mieści pręt Ø3 mm
        return max(1.6, min(4.0, 0.011 * self.l))

    # --- kadłub ---

    def przekroj(self, t):
        """(półszerokość, dół, góra, wykładnik) kadłuba w miejscu t; mm."""
        y, dol, gora, n = (profile.lagodnie([(p[0], p[i]) for p in self.typ.przekroje], t)
                           for i in range(1, 5))
        return y * self.polszerokosc, dol * self.hk, gora * self.hk, n

    def zakres_z(self, t):
        return self.przekroj(t)[1:3]

    def polszerokosc_w(self, t, z, skora=0.0):
        """Półszerokość kadłuba albo jego wnętrza bez skóry w miejscu t na wysokości z; 0 poza nim."""
        y, dol, gora, n = self.przekroj(t)
        y, dol, gora = y - skora, dol + skora, gora - skora
        u = abs(2 * z - dol - gora) / (gora - dol)
        return y * (1 - u ** n) ** (1 / n) if u < 1 else 0.0

    @property
    def koniec_kadluba(self):
        return self.typ.przekroje[-1][0]

    @cached_property
    def objetosc_kadluba(self):
        """Całka pól superelips; potrzebna do momentu kadłuba."""
        def pole(t):
            y, dol, gora, n = self.przekroj(t)
            return 2 * y * (gora - dol) * math.gamma(1 + 1 / n) ** 2 / math.gamma(1 + 2 / n)
        n, koniec = 60, self.koniec_kadluba
        return sum(pole(koniec * (i + 0.5) / n) for i in range(n)) * koniec * self.l / n

    # --- usterzenie ---

    @cached_property
    def pole_platow(self):
        return sum(p.powierzchnia.pole for p in self.platy)

    @cached_property
    def x_ac(self):
        return sum(p.powierzchnia.pole * p.powierzchnia.x_ac for p in self.platy) / self.pole_platow

    @cached_property
    def cieciwa_srednia(self):
        return sum(p.powierzchnia.pole * p.powierzchnia.cieciwa for p in self.platy) / self.pole_platow

    @cached_property
    def ogon(self):
        g = self.blacha
        dol, gora = self.zakres_z(self.koniec_kadluba)
        z = (dol + gora) / 2
        c, polowa = self._poziomy() if self.typ.vh else (0.0, 0.0)
        spod = z + g / 2 + 2 * self.luz if c else gora - 0.25 * (gora - dol)
        cv = self._pionowy(spod, c)
        if c:
            x0 = self.l - c
            return Ogon(g, z, spod, c, polowa, cv, self.h, x0 + 0.65 * c, (x0 + 0.16 * c, x0 + 0.46 * c))
        x0 = self.l - cv
        return Ogon(g, z, spod, 0.0, 0.0, cv, self.h, x0 + 0.62 * cv, (x0 + 0.22 * cv, x0 + 0.50 * cv))

    def _poziomy(self):
        """(cięciwa, półrozpiętość) statecznika o wydłużeniu 4 i zadanej objętości."""
        c = 0.17 * self.l
        for _ in range(12):                 # ramię zależy od cięciwy, więc kilka przybliżeń
            ramie = self.l - 0.75 * c - self.x_ac
            pole = self.typ.vh * self.pole_platow * self.cieciwa_srednia / ramie
            c = min(0.20 * self.l, max(0.10 * self.l, math.sqrt(pole / 4)))
        # Zaokrąglone i skośne naroża zabierają około 7% prostokąta.
        return c, pole / (2 * 0.93 * c)

    def _pionowy(self, spod, cieciwa_h):
        """Cięciwa nasady trapezowego statecznika o zbieżności 0,55."""
        wysokosc = self.h - spod
        c = 0.2 * self.l
        for _ in range(12):
            ramie = self.l - 0.60 * c - self.x_ac
            c = self.typ.vv * self.pole_platow * self.b / ramie / (0.775 * wysokosc)
            c = min(0.34 * self.l, max(0.95 * cieciwa_h, 0.12 * self.l, c))
        return c

    @cached_property
    def poziomy(self):
        """Statecznik poziomy jako Powierzchnia albo None."""
        o = self.ogon
        if not o.cieciwa:
            return None
        skos = 0.22 * o.cieciwa
        return fizyka.Powierzchnia(((0.0, self.l - o.cieciwa, o.cieciwa),
                                    (o.polrozpietosc, self.l - o.cieciwa + skos, o.cieciwa - skos)))

    @cached_property
    def pionowy(self):
        """(pole, x środka aerodynamicznego) statecznika pionowego."""
        o = self.ogon
        return 0.775 * o.cieciwa_v * (o.wierzch - o.spod_steru), self.l - 0.60 * o.cieciwa_v

    @property
    def vh(self):
        if self.poziomy is None:
            return 0.0
        return fizyka.objetosc_usterzenia(self.poziomy.pole, self.poziomy.x_ac - self.x_ac, self.pole_platow,
                                          self.cieciwa_srednia)

    @property
    def vv(self):
        pole, x = self.pionowy
        return fizyka.objetosc_usterzenia(pole, x - self.x_ac, self.pole_platow, self.b)

    # --- wyważenie ---

    @cached_property
    def x_neutralny(self):
        return fizyka.punkt_neutralny([p.powierzchnia for p in self.platy], self.poziomy, self.objetosc_kadluba)

    @property
    def x_docelowy(self):
        """Gdzie ma leżeć środek masy w wersji latającej."""
        return self.x_neutralny - self.typ.zapas * self.cieciwa_srednia

    def w_cieciwie(self, x):
        """Położenie x w procentach średniej cięciwy."""
        return 100 * (x - (self.x_ac - self.cieciwa_srednia / 4)) / self.cieciwa_srednia
