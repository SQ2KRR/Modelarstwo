"""Katalog podzespołów RC i ich kontrola wymiarowa.

UWAGA: dane poniżej są PRZYBLIŻONE i służą tylko do wstępnej kontroli.
Nie stanowią specyfikacji producentów. Przed użyciem sprawdź wymiary
fizycznie posiadanego podzespołu.
"""
from dataclasses import dataclass
import math
from .jezyk import T

__all__ = ['Podzespol', 'PRESETY', 'sprawdz_zestaw']


@dataclass(frozen=True)
class Podzespol:
    nazwa: str
    dlugosc: float
    szerokosc: float
    wysokosc: float
    masa_g: float
    kategoria: str = 'ogolny'

    def __post_init__(self):
        if not self.nazwa.strip():
            raise ValueError(T('Nazwa podzespołu nie może być pusta.'))
        wymiary = (self.dlugosc, self.szerokosc, self.wysokosc)
        if any((not math.isfinite(v)) or v <= 0 for v in wymiary):
            raise ValueError(T("Wymiary muszą być dodatnie i skończone: {0}").format(wymiary))
        if (not math.isfinite(self.masa_g)) or self.masa_g <= 0:
            raise ValueError(T('Masa musi być dodatnia i skończona.'))

    def miesci_sie(self, przestrzen, luz=0.5):
        if len(przestrzen) != 3:
            raise ValueError(T('Przestrzeń musi być trójwymiarowa.'))
        if not math.isfinite(luz) or luz < 0 or any(not math.isfinite(v) or v<=0 for v in przestrzen):
            raise ValueError(T('Luz musi być nieujemny.'))
        return all(
            a + 2 * luz <= b
            for a, b in zip((self.dlugosc, self.szerokosc, self.wysokosc), przestrzen)
        )

    def objetosc_cm3(self):
        return self.dlugosc * self.szerokosc * self.wysokosc / 1000.0


# Format: nazwa → (dł, szer, wys, masa_g, kategoria) – PRZYBLIŻONE
PRESETY = {
    'Silnik 2205 (2300KV)':    (28, 28, 32,   30, 'silnik'),
    'Silnik 2212 (1000KV)':    (28, 28, 32,   50, 'silnik'),
    'Silnik 2814 (1000KV)':    (35, 35, 40,   90, 'silnik'),
    'Serwo 9g (SG90)':         (23, 12, 29,    9, 'serwo'),
    'Serwo 12g':               (26, 13, 28,   12, 'serwo'),
    'Serwo 20g (MG90S)':       (23, 12, 29,   14, 'serwo'),
    'ESC 20A':                 (40, 25, 10,   25, 'esc'),
    'ESC 30A':                 (45, 26, 12,   40, 'esc'),
    'ESC 40A':                 (50, 28, 12,   55, 'esc'),
    'LiPo 2S 1000mAh':         (75, 35, 15,   65, 'pakiet'),
    'LiPo 3S 2200mAh':         (105, 35, 25,  180, 'pakiet'),
    'LiPo 4S 3300mAh':         (135, 43, 30,  380, 'pakiet'),
    'Odbiornik 6-kanałowy':    (40, 20, 10,   10, 'odbiornik'),
}


def sprawdz_zestaw(zestaw, przestrzen):
    """zestaw: dict {nazwa: Podzespol lub klucz z PRESETY}.
    przestrzen: dict {nazwa: (x, y, z)}.
    Zwraca (ok, raport)."""
    raport = []
    ok = True
    for nazwa, elem in zestaw.items():
        if isinstance(elem, str):
            if elem not in PRESETY:
                raport.append(T("BRAK: {0} ({1}) nie ma w PRESETY").format(nazwa, elem))
                ok = False
                continue
            d, s, w, m, kat = PRESETY[elem]
            elem = Podzespol(nazwa, d, s, w, m, kat)
        if nazwa not in przestrzen:
            raport.append(T("BRAK: {0} (brak przestrzeni)").format(nazwa))
            ok = False
            continue
        if elem.miesci_sie(przestrzen[nazwa]):
            raport.append(f'OK: {nazwa} ({elem.dlugosc}×{elem.szerokosc}×{elem.wysokosc})')
        else:
            raport.append(T("ZA DUŻY: {0} ({1}×{2}×{3}) w {4}").format(nazwa, elem.dlugosc, elem.szerokosc, elem.wysokosc, przestrzen[nazwa]))
            ok = False
    return ok, raport
