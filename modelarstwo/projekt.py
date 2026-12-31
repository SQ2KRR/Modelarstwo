"""Wersjonowane dane projektu, niezależne od FreeCAD."""
from dataclasses import asdict, dataclass, replace
import json
import math
import re

from .katalog import LATAJACE, MODELE, WIERNE
from .jezyk import T, Tn

__all__ = ['Projekt', 'SCHEMAT', 'PRZEZNACZENIA', 'nastepna_wersja']

SCHEMAT = 7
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
    # Wyposażenie modelu latającego: klucze z wyposazenie.ETYKIETY albo „wlasny” i liczby obok.
    serwo: str = 'sg90'
    odbiornik: str = 'typowy'
    akumulator: str = 'z_napedu'
    serwo_wlasne: tuple = (23.0, 12.2, 27.0, 32.5, 16.0, 9.0)
    odbiornik_wlasny: tuple = (40.0, 20.0, 10.0, 10.0)
    akumulator_wlasny: tuple = (105.0, 35.0, 24.0, 178.0)
    silnik_wlasny: tuple = (28.0, 30.0, 52.0, 16.0, 19.0, 3.0, 254.0, 750.0, 150.0)
    # Model kolejowy na tory: średnica kupionego koła; 0 = najbliższa skali.
    kolo_mm: float = 0.0

    def __post_init__(self):
        if self.schemat != SCHEMAT or self.model not in MODELE:
            raise ValueError(T('Nieobsługiwana wersja projektu lub model.'))
        for nazwa in ('wymiary_mm', 'pole_mm'):
            v = tuple(getattr(self, nazwa))
            if len(v) != 3 or any(not math.isfinite(x) or x <= 0 for x in v):
                raise ValueError(T('Niepoprawne wymiary: ') + nazwa)
            object.__setattr__(self, nazwa, v)
        if (not all(map(math.isfinite, (self.mnoznik, self.os_mm, self.luz_mm)))
                or min(self.mnoznik, self.os_mm) <= 0 or self.luz_mm < 0):
            raise ValueError(T('Niepoprawna skala lub parametry montażowe.'))
        if any(type(x) is not bool for x in (self.funkcjonalny, self.podzial, self.kolki, self.szczegoly)):
            raise ValueError(T('Opcje muszą być wartościami logicznymi.'))
        if self.przeznaczenie not in PRZEZNACZENIA:
            raise ValueError(T('Nieznane przeznaczenie modelu.'))
        from .wyposazenie import ETYKIETY_NAPEDOW
        if self.naped not in ETYKIETY_NAPEDOW or self.konstrukcja not in ('skorupa', 'hybryda', 'kanaly', 'szkolny', 'szkolny_pelny'):
            raise ValueError(T('Nieznany napęd lub konstrukcja skrzydła.'))
        from .raport import MATERIALY_LEKKIE, MATERIALY_MOCOWAN
        if any(m not in MATERIALY_LEKKIE for m in (self.material_kadluba, self.material_skrzydel, self.material_ogona)) or self.material_mocowan not in MATERIALY_MOCOWAN:
            raise ValueError(T('Nieobsługiwany materiał modelu.'))
        if not math.isfinite(self.natarcie_procent) or not 25 <= self.natarcie_procent <= 34:
            raise ValueError(T('Położenie natarcia musi mieścić się w zakresie 25–34% długości.'))
        if not math.isfinite(self.skora_mm) or not 0.45 <= self.skora_mm <= 1.2:
            raise ValueError(T('Grubość poszycia musi mieścić się w zakresie 0,45–1,2 mm.'))
        if not math.isfinite(self.poszycie_g_m2) or not 5 <= self.poszycie_g_m2 <= 150:
            raise ValueError(T('Gramatura poszycia musi mieścić się w zakresie 5–150 g/m².'))
        if type(self.podwozie) is not bool:
            raise ValueError(T('Opcja podwozia musi być logiczna.'))
        if (self.konstrukcja != 'skorupa' or self.podwozie) and (not self.latajacy or self.model != 'Samolot górnopłat'):
            raise ValueError(T('Skrzydło specjalne i podwozie są dostępne dla latającego górnopłata.'))
        if self.konstrukcja == "szkolny" and self.podwozie:
            raise ValueError(T("Szkolny ma na razie płaskie dno, bez podwozia."))
        if self.latajacy and self.model not in LATAJACE:
            raise ValueError(T("{0} jest tylko wystawowy: jego odmiany latającej jeszcze nie opracowano.").format(self.model))
        if not re.fullmatch(r'\d+\.\d', self.wersja):
            raise ValueError(T('Wersja projektu ma postać X.Y, np. 1.0.'))
        self._sprawdz_wyposazenie()
        self._sprawdz_wierny()

    def _sprawdz_wyposazenie(self):
        from .wyposazenie import ETYKIETY
        for pole, ile in (('serwo_wlasne', 6), ('odbiornik_wlasny', 4), ('akumulator_wlasny', 4), ('silnik_wlasny', 9)):
            v = tuple(getattr(self, pole))
            if len(v) != ile or any(not math.isfinite(x) or x <= 0 for x in v):
                raise ValueError(T('Wymiary własnego wyposażenia muszą być dodatnie: ') + pole)
            object.__setattr__(self, pole, v)
        for pole in ('serwo', 'odbiornik', 'akumulator'):
            if getattr(self, pole) not in ETYKIETY[pole]:
                raise ValueError(T('Nieznany podzespół: ') + pole)
        if not math.isfinite(self.kolo_mm) or self.kolo_mm < 0:
            raise ValueError(T('Średnica koła nie może być ujemna.'))

    def _sprawdz_wierny(self):
        """Model wierny ma proporcje oryginału: szerokość i wysokość wynikają z długości."""
        if self.model not in WIERNE:
            return
        karta = WIERNE[self.model]
        skala = karta.wymiary[0] / self.wymiary_mm[0]
        object.__setattr__(self, 'wymiary_mm', tuple(round(x / skala, 2) for x in karta.wymiary))
        if self.funkcjonalny and not karta.toczny:
            raise ValueError(T("{0} jest modelem wystawowym: nie ma odmiany jeżdżącej.").format(self.model))

    @property
    def wierny(self):
        return self.model in WIERNE

    @property
    def skala(self):
        """Mianownik skali modelu wiernego; 0 dla modeli ogólnych."""
        return WIERNE[self.model].wymiary[0] / self.wymiary_modelu()[0] if self.wierny else 0.0

    def komplet(self):
        """Podzespoły RC wybrane dla tego projektu."""
        from . import wyposazenie as wyp
        wlasny = wyp.WLASNE
        return wyp.Komplet(
            self.naped,
            wyp.serwo_wlasne(self.serwo_wlasne) if self.serwo == wlasny else wyp.SERWA[self.serwo],
            wyp.element_wlasny('Odbiornik', self.odbiornik_wlasny) if self.odbiornik == wlasny
            else wyp.ODBIORNIKI[self.odbiornik],
            wyp.element_wlasny('Akumulator', self.akumulator_wlasny) if self.akumulator == wlasny
            else wyp.AKUMULATORY.get(self.akumulator),
            wyp.naped_wlasny(self.silnik_wlasny) if self.naped == wlasny else None)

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
        # Schemat 7 (wersja 3.0) dodał wybór wyposażenia i koła kolejowego; starsze pliki dostają domyślne.
        if dane.get("schemat") in (3, 4, 5, 6):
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
        from .modele import zbuduj, zbuduj_wierny
        if self.wierny:
            zestaw = zbuduj_wierny(MODELE[self.model][1], self.wymiary_modelu()[0], self.luz_mm,
                                   self.funkcjonalny, self.kolo_mm, self.os_mm)
            zestaw.karta = self.model
        else:
            zestaw = zbuduj(MODELE[self.model][1], *self.wymiary_modelu(), self.os_mm, self.luz_mm,
                            self.funkcjonalny, self.szczegoly, self.latajacy, self.naped, self.konstrukcja, self.poszycie_g_m2, self.podwozie,
                            (self.material_kadluba, self.material_skrzydel, self.material_ogona, self.material_mocowan), self.skora_mm, self.natarcie_procent,
                            self.komplet())
        if self.podzial:
            zestaw = podziel_zestaw(zestaw, self.pole_mm, self.kolki, 5.0, self.luz_mm)
        if self.latajacy and self.podzial:
            from .latajacy import odswiez_obliczenia
            odswiez_obliczenia(zestaw, MODELE[self.model][1], *self.wymiary_modelu(), self.luz_mm, self.natarcie_procent, self.komplet())
        for c in zestaw.czesci:
            if c.ksztalt.isNull() or not c.ksztalt.isValid() or not c.ksztalt.Solids:
                raise ValueError(T("Niepoprawna geometria części „{0}”. Zmień nieznacznie wymiary modelu.").format(Tn(c.nazwa)))
        return zestaw

    def generuj(self):
        """Lista (nazwa, bryła) – dla skryptów, którym wystarczą same bryły."""
        return self.zbuduj().pary()
