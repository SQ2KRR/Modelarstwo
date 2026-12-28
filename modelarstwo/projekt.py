"""Wersjonowane dane projektu, niezależne od FreeCAD."""
from dataclasses import asdict, dataclass, replace
import json
import math
import re

from .katalog import LATAJACE, MODELE

__all__ = ['Projekt', 'SCHEMAT', 'PRZEZNACZENIA', 'nastepna_wersja']

SCHEMAT = 3
PRZEZNACZENIA = ('wystawowy', 'latajacy')


def nastepna_wersja(wersja):
    """1.0 → 1.1, 1.9 → 2.0: po kropce jest zawsze jedna cyfra."""
    glowna, druga = (int(x) for x in wersja.split('.'))
    return f'{glowna + 1}.0' if druga == 9 else f'{glowna}.{druga + 1}'


@dataclass(frozen=True)
class Projekt:
    model: str
    wymiary_mm: tuple
    mnoznik: float = 1.0
    os_mm: float = 3.0
    luz_mm: float = .15
    pole_mm: tuple = (246, 246, 246)
    funkcjonalny: bool = False
    podzial: bool = True
    schemat: int = SCHEMAT
    kolki: bool = True
    szczegoly: bool = True
    wersja: str = '1.0'
    przeznaczenie: str = 'wystawowy'

    def __post_init__(self):
        if self.schemat != SCHEMAT or self.model not in MODELE:
            raise ValueError('Nieobsługiwana wersja projektu lub model.')
        for nazwa in ('wymiary_mm', 'pole_mm'):
            v = tuple(getattr(self, nazwa))
            if len(v) != 3 or any(not math.isfinite(x) or x <= 0 for x in v):
                raise ValueError('Niepoprawne wymiary: ' + nazwa)
            object.__setattr__(self, nazwa, v)
        if (not all(map(math.isfinite, (self.mnoznik, self.os_mm, self.luz_mm)))
                or min(self.mnoznik, self.os_mm) <= 0 or self.luz_mm < 0):
            raise ValueError('Niepoprawna skala lub parametry montażowe.')
        if any(type(x) is not bool for x in (self.funkcjonalny, self.podzial, self.kolki, self.szczegoly)):
            raise ValueError('Opcje muszą być wartościami logicznymi.')
        if self.przeznaczenie not in PRZEZNACZENIA:
            raise ValueError('Nieznane przeznaczenie modelu.')
        if self.latajacy and self.model not in LATAJACE:
            raise ValueError(f'{self.model} jest tylko wystawowy: jego odmiany latającej jeszcze nie opracowano.')
        if not re.fullmatch(r'\d+\.\d', self.wersja):
            raise ValueError('Wersja projektu ma postać X.Y, np. 1.0.')

    def json(self):
        return json.dumps(asdict(self), ensure_ascii=False, indent=2, allow_nan=False)

    @classmethod
    def wczytaj(cls, tekst):
        dane = json.loads(tekst)
        # Schemat 1 (wersja 0.4) nie znał poziomu szczegółów ani numeru wersji, a schemat 2
        # (wersja 1.0) – przeznaczenia. Brakujące pola dostają wartości domyślne.
        if dane.get('schemat', 1) in (1, 2):
            dane['schemat'] = SCHEMAT
            if MODELE.get(dane.get('model'), ('',))[0] == 'Samoloty':
                dane['funkcjonalny'] = False    # kieszeń RC w samolocie zastąpiła odmiana latająca
        return cls(**dane)

    @property
    def latajacy(self):
        return self.przeznaczenie == 'latajacy'

    def w_wersji(self, wersja):
        return replace(self, wersja=wersja)

    def wymiary_modelu(self):
        return tuple(x * self.mnoznik for x in self.wymiary_mm)

    def zbuduj(self):
        """Gotowy Zestaw: części podzielone na drukarkę, elementy kupowane, montaż."""
        from .ciecie import podziel_zestaw
        from .modele import zbuduj
        zestaw = zbuduj(MODELE[self.model][1], *self.wymiary_modelu(), self.os_mm, self.luz_mm,
                        self.funkcjonalny, self.szczegoly, self.latajacy)
        if self.podzial:
            zestaw = podziel_zestaw(zestaw, self.pole_mm, self.kolki, 5.0, self.luz_mm)
        for c in zestaw.czesci:
            if c.ksztalt.isNull() or not c.ksztalt.isValid() or not c.ksztalt.Solids:
                raise ValueError(f'Niepoprawna geometria części „{c.nazwa}”. Zmień nieznacznie wymiary modelu.')
        return zestaw

    def generuj(self):
        """Lista (nazwa, bryła) – dla skryptów, którym wystarczą same bryły."""
        return self.zbuduj().pary()
