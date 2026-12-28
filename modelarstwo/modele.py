"""Wybór generatora dla typu modelu. Wymaga FreeCAD."""
from . import latajacy as lot, pozostale, samochod, samolot

__all__ = ['zbuduj', 'wymiary_kieszeni']


def zbuduj(typ, l, b, h, os_srednica=3.0, luz=0.15, funkcjonalny=False, szczegoly=True, latajacy=False):
    """Zestaw części modelu podanego typu, przed podziałem na drukarkę."""
    if min(l, b, h) <= 0:
        raise ValueError('Wymiary modelu muszą być dodatnie.')
    if typ in samolot.TYPY:
        if latajacy:
            return lot.zbuduj(typ, l, b, h, luz)
        return samolot.zbuduj(typ, l, b, h, os_srednica, luz, szczegoly)
    for modul in (samochod, pozostale):
        if typ in modul.TYPY:
            return modul.zbuduj(typ, l, b, h, os_srednica, luz, funkcjonalny, szczegoly)
    raise ValueError(f'Nieznany typ generatora: {typ!r}')


def wymiary_kieszeni(typ, l, b, h):
    """Miejsce na wyposażenie RC w samochodzie albo None, gdy model go nie ma."""
    return samochod.wymiary_kieszeni(typ, l, b, h) if typ in samochod.TYPY else None
