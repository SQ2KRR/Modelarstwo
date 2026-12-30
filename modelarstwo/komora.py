"""Komora na wyposażenie modelu latającego: gdzie jest miejsce i gdzie co położyć.

Nie zależy od FreeCAD. O położeniu akumulatora decyduje wyważenie, a nie wygoda:
szukamy miejsca, w którym cały model wypada w środku ciężkości.
"""
from dataclasses import dataclass

from . import fizyka
from .wyposazenie import ODBIORNIK
from .jezyk import T

__all__ = ['Komora', 'Miejsce', 'SKORA', 'PLYTA', 'CZOLO', 'RAMKA', 'POLKA']

SKORA = 5.0         # między komorą a powierzchnią: mieści kołek Ø2 na styku segmentów
PLYTA = 5.0         # płyta silnika
CZOLO = 6.0         # ścianka za płytą silnika
RAMKA = 3.0         # płytka pod nakrętki po wewnętrznej stronie czoła
POLKA = 4.0         # materiał między komorą a gniazdem skrzydła
NOS_MIN = 23.0      # połowa mniejszego wymiaru nosa: silnik Ø28 i śruby dookoła
KROK = 2.0


@dataclass(frozen=True)
class Miejsce:
    """Prostopadłościan na podzespół: środek x, spód z i wymiary."""
    x: float
    z: float
    wymiary: tuple

    @property
    def zakres(self):
        return self.x - self.wymiary[0] / 2, self.x + self.wymiary[0] / 2


class Komora:
    def __init__(self, uklad):
        w = self.w = uklad
        self.x_lica = self._lico()
        self.x0 = self.x_lica + PLYTA + CZOLO
        # W delcie skrzydło sięga ogona, a tam w kadłubie siedzi już wpust statecznika.
        self.x1 = min(w.plat.x + w.plat.cieciwa + 8.0, w.ogon.wpust[0] - 8.0)
        self.nad_platem = sum(w.plat.zakres_z()) / 2 < sum(w.zakres_z(self._t(w.plat.x + w.plat.cieciwa / 2))) / 2
        self.pokrywa = self._pokrywa()

    def _t(self, x):
        return x / self.w.l

    def _lico(self):
        """Pierwszy przekrój, na którym mieści się płyta silnika."""
        for i in range(200):
            y, dol, gora, _ = self.w.przekroj(i / 1000)
            if min(y, (gora - dol) / 2) >= NOS_MIN:
                return i / 1000 * self.w.l
        raise ValueError(T('Nos jest za wąski na silnik. Powiększ model latający.'))

    def _pokrywa(self):
        """(x od, x do, z) pokrywy; dzieli kadłub płaszczyzną poziomą na wysokości z."""
        w = self.w
        z = (w.typ.kabina[2] if w.typ.kabina else 0.60) * w.hk
        # Przód musi zmieścić magnes, więc pokrywa zaczyna się tam, gdzie ma już grubość.
        # Za ramką silnika i nakrętkami, żeby naroże z magnesem ich nie zasłaniało.
        x0 = najblizej = self.x0 + 17
        while w.zakres_z(self._t(x0))[1] < z + 9 and x0 < 0.3 * w.l:
            x0 += KROK
        przed_platem = w.plat.x - 6.0
        if not w.typ.kabina:
            return x0, przed_platem, z
        od, do = (u * w.l for u in w.typ.kabina[:2])
        x0 = max(najblizej, min(x0, od - 2))
        x1 = do + 10
        if w.plat.zakres_z()[1] + 3 > z or abs(x1 - przed_platem) < 15:
            x1 = min(x1, przed_platem)
            # Cienki płatek między pokrywą a skrzydłem wydrukowałby się w powietrzu.
            x1 = przed_platem if x1 > przed_platem - 15 else x1
        return x0, x1, z

    def strop(self, x):
        """Najwyższe z komory w miejscu x."""
        z = self.pokrywa[2]
        if not self.nad_platem and x > self.w.plat.x - POLKA - 2:
            z = min(z, self.w.plat.zakres_z()[0] - POLKA)
        return min(z, self.w.zakres_z(self._t(x))[1] - SKORA)

    def dno(self, x):
        z = self.w.zakres_z(self._t(x))[0] + SKORA
        if self.nad_platem and x > self.w.plat.x - POLKA - 2:
            z = max(z, self.w.plat.zakres_z()[1] + POLKA)
        return z

    def _spod(self, x, szer):
        """Najniższe z, na którym w miejscu x mieści się coś o szerokości szer."""
        z, strop = self.dno(x), self.strop(x)
        while z < strop:
            if self.w.polszerokosc_w(self._t(x), z, SKORA) >= szer / 2 + 1:
                return z
            z += 1.0
        return None

    def miejsce(self, x, wymiary):
        """Miejsce ze środkiem w x albo None, gdy podzespół się tam nie zmieści."""
        dl, szer, wys = wymiary
        if x - dl / 2 < self.x0 + RAMKA + 3 or x + dl / 2 > self.x1 - 1:
            return None
        punkty = [x + dl * (i / 8 - 0.5) for i in range(9)]
        spody = [self._spod(p, szer) for p in punkty]
        if None in spody:
            return None
        z = max(spody) + 0.5
        # Szerokość u góry też musi wystarczyć: pokrywa zwęża się ku górze.
        ciasno = any(z + wys + 1 > self.strop(p)
                     or self.w.polszerokosc_w(self._t(p), z + wys, SKORA) < szer / 2 + 0.5 for p in punkty)
        return None if ciasno else Miejsce(x, z, wymiary)

    def _mozliwe(self, wymiary):
        ile = int((self.x1 - self.x0) / KROK)
        return [m for m in (self.miejsce(self.x0 + i * KROK, wymiary) for i in range(ile)) if m]

    def rozmiesc(self, masy, naped, x_docelowe, odbiornik=ODBIORNIK):
        """(odchyłka środka masy, (akumulator, regulator, odbiornik)) dla najlepszego ustawienia; None = brak miejsca.

        masy: [(masa, x)] wszystkiego poza tymi trzema podzespołami.
        """
        aku, esc = naped.akumulator, naped.regulator
        dla_esc, dla_odbiornika = self._mozliwe(esc.wymiary), self._mozliwe(odbiornik.wymiary)
        najlepszy = None
        for a in self._mozliwe(aku.wymiary):
            # Regulator jak najbliżej silnika, odbiornik jak najdalej z tyłu, przy serwach.
            e = next((m for m in dla_esc if _osobno(m, a)), None)
            o = next((m for m in reversed(dla_odbiornika) if _osobno(m, a) and e and _osobno(m, e)), None)
            if o is None:
                continue
            _, x = fizyka.srodek_masy([*masy, (aku.masa_g, a.x), (esc.masa_g, e.x), (odbiornik.masa_g, o.x)])
            if najlepszy is None or abs(x - x_docelowe) < najlepszy[0]:
                najlepszy = abs(x - x_docelowe), (a, e, o)
        return najlepszy


def _osobno(a, b):
    return a.zakres[1] + 2 < b.zakres[0] or b.zakres[1] + 2 < a.zakres[0]
