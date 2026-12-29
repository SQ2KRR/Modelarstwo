"""Wersjonowane dane projektu, niezależne od FreeCAD."""
from dataclasses import asdict, dataclass, replace
import json
import math
import re

from .katalog import LATAJACE, MODELE

__all__ = ['Projekt', 'SCHEMAT', 'PRZEZNACZENIA', 'nastepna_wersja']

SCHEMAT = 6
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
    naped: str = 'auto'
    konstrukcja: str = 'skorupa'
    poszycie_g_m2: float = 25.0
    podwozie: bool = False
    material_kadluba: str = 'LW-PLA'
    material_skrzydel: str = 'LW-PLA'
    material_ogona: str = 'LW-PLA'
    material_mocowan: str = 'PETG'
    skora_mm: float = 0.55
    natarcie_procent: float = 27.5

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
        from .wyposazenie import ETYKIETY_NAPEDOW
        if self.naped not in ETYKIETY_NAPEDOW or self.konstrukcja not in ('skorupa', 'hybryda', 'kanaly', 'szkolny', 'szkolny_pelny'):
            raise ValueError('Nieznany napęd lub konstrukcja skrzydła.')
        from .raport import MATERIALY_LEKKIE, MATERIALY_MOCOWAN
        if any(m not in MATERIALY_LEKKIE for m in (self.material_kadluba, self.material_skrzydel, self.material_ogona)) or self.material_mocowan not in MATERIALY_MOCOWAN:
            raise ValueError('Nieobsługiwany materiał modelu.')
        if not math.isfinite(self.natarcie_procent) or not 25 <= self.natarcie_procent <= 34:
            raise ValueError('Położenie natarcia musi mieścić się w zakresie 25–34% długości.')
        if not math.isfinite(self.skora_mm) or not 0.45 <= self.skora_mm <= 1.2:
            raise ValueError('Grubość poszycia musi mieścić się w zakresie 0,45–1,2 mm.')
        if not math.isfinite(self.poszycie_g_m2) or not 5 <= self.poszycie_g_m2 <= 150:
            raise ValueError('Gramatura poszycia musi mieścić się w zakresie 5–150 g/m².')
        if type(self.podwozie) is not bool:
            raise ValueError('Opcja podwozia musi być logiczna.')
        if (self.konstrukcja != 'skorupa' or self.podwozie) and (not self.latajacy or self.model != 'Samolot górnopłat'):
            raise ValueError('Skrzydło specjalne i podwozie są dostępne dla latającego górnopłata.')
        if self.konstrukcja == "szkolny" and self.podwozie:
            raise ValueError("Szkolny ma na razie płaskie dno, bez podwozia.")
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
        if dane.get("schemat") in (3, 4, 5):
            dane["schemat"] = SCHEMAT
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
        if self.konstrukcja in ("szkolny", "szkolny_pelny"):
            from .szkolny import zbuduj
            return zbuduj(self)
        from .ciecie import podziel_zestaw
        from .modele import zbuduj
        zestaw = zbuduj(MODELE[self.model][1], *self.wymiary_modelu(), self.os_mm, self.luz_mm,
                        self.funkcjonalny, self.szczegoly, self.latajacy, self.naped, self.konstrukcja, self.poszycie_g_m2, self.podwozie,
                        (self.material_kadluba, self.material_skrzydel, self.material_ogona, self.material_mocowan), self.skora_mm, self.natarcie_procent)
        if self.podzial:
            zestaw = podziel_zestaw(zestaw, self.pole_mm, self.kolki, 5.0, self.luz_mm)
        if self.latajacy and self.podzial:
            from .latajacy import odswiez_obliczenia
            odswiez_obliczenia(zestaw, MODELE[self.model][1], *self.wymiary_modelu(), self.luz_mm, self.natarcie_procent)
        for c in zestaw.czesci:
            if c.ksztalt.isNull() or not c.ksztalt.isValid() or not c.ksztalt.Solids:
                raise ValueError(f'Niepoprawna geometria części „{c.nazwa}”. Zmień nieznacznie wymiary modelu.')
        return zestaw

    def generuj(self):
        """Lista (nazwa, bryła) – dla skryptów, którym wystarczą same bryły."""
        return self.zbuduj().pary()
