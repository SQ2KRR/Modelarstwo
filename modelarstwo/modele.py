"""Wybór generatora dla typu modelu. Wymaga FreeCAD."""
from importlib import import_module

from . import latajacy as lot, pozostale, samochod, samolot
from .wierne.karty import KARTY
from .jezyk import T

__all__ = ['zbuduj', 'zbuduj_wierny', 'wymiary_kieszeni', 'KOLEJOWE']

# Typy modeli wiernych, które mogą stanąć na torach na kupionych zestawach kołowych.
KOLEJOWE = tuple(k.typ for k in KARTY.values() if k.toczny)
WIERNE = tuple(k.typ for k in KARTY.values())


def zbuduj_wierny(typ, dlugosc, luz=0.15, na_tory=False, kolo_mm=0.0, os_mm=3.0):
    """Zestaw modelu konkretnej konstrukcji; skala wynika z długości."""
    if dlugosc <= 0:
        raise ValueError(T('Długość modelu musi być dodatnia.'))
    modul = import_module(f'.wierne.{typ}', __package__)
    if typ in KOLEJOWE:
        return modul.zbuduj(dlugosc, luz, na_tory, kolo_mm, os_mm)
    return modul.zbuduj(dlugosc, luz, os_mm)


def zbuduj(typ, l, b, h, os_srednica=3.0, luz=0.15, funkcjonalny=False, szczegoly=True, latajacy=False, naped="auto", konstrukcja="skorupa", poszycie_g_m2=25., podwozie=False, materialy=("LW-PLA","LW-PLA","LW-PLA","PETG"), skora_mm=.55, natarcie_procent=27.5, komplet=None):
    """Zestaw części modelu podanego typu, przed podziałem na drukarkę."""
    if min(l, b, h) <= 0:
        raise ValueError(T('Wymiary modelu muszą być dodatnie.'))
    if typ in WIERNE:
        return zbuduj_wierny(typ, l, luz, funkcjonalny and typ in KOLEJOWE, 0.0, os_srednica)
    if typ in samolot.TYPY:
        if latajacy:
            return lot.zbuduj(typ, l, b, h, luz, naped, konstrukcja, poszycie_g_m2, podwozie, materialy, skora_mm, natarcie_procent, komplet)
        return samolot.zbuduj(typ, l, b, h, os_srednica, luz, szczegoly)
    for modul in (samochod, pozostale):
        if typ in modul.TYPY:
            return modul.zbuduj(typ, l, b, h, os_srednica, luz, funkcjonalny, szczegoly)
    raise ValueError(T("Nieznany typ generatora: {0!r}").format(typ))


def wymiary_kieszeni(typ, l, b, h):
    """Miejsce na wyposażenie RC w samochodzie albo None, gdy model go nie ma."""
    return samochod.wymiary_kieszeni(typ, l, b, h) if typ in samochod.TYPY else None
