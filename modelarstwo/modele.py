"""Wybór generatora dla typu modelu. Wymaga FreeCAD."""
from . import latajacy as lot, pozostale, samochod, samolot

__all__ = ['zbuduj', 'wymiary_kieszeni']


def zbuduj(typ, l, b, h, os_srednica=3.0, luz=0.15, funkcjonalny=False, szczegoly=True, latajacy=False, naped="auto", konstrukcja="skorupa", poszycie_g_m2=25., podwozie=False, materialy=("LW-PLA","LW-PLA","LW-PLA","PETG"), skora_mm=.55, natarcie_procent=27.5):
    """Zestaw części modelu podanego typu, przed podziałem na drukarkę."""
    if min(l, b, h) <= 0:
        raise ValueError('Wymiary modelu muszą być dodatnie.')
    if typ in samolot.TYPY:
        if latajacy:
            return lot.zbuduj(typ, l, b, h, luz, naped, konstrukcja, poszycie_g_m2, podwozie, materialy, skora_mm, natarcie_procent)
        return samolot.zbuduj(typ, l, b, h, os_srednica, luz, szczegoly)
    for modul in (samochod, pozostale):
        if typ in modul.TYPY:
            return modul.zbuduj(typ, l, b, h, os_srednica, luz, funkcjonalny, szczegoly)
    raise ValueError(f'Nieznany typ generatora: {typ!r}')


def wymiary_kieszeni(typ, l, b, h):
    """Miejsce na wyposażenie RC w samochodzie albo None, gdy model go nie ma."""
    return samochod.wymiary_kieszeni(typ, l, b, h) if typ in samochod.TYPY else None
