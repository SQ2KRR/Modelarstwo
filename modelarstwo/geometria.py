"""Pojedyncze bryły parametryczne i lista części modelu. Wymaga FreeCAD."""
import Part

from . import profile as profile_mod
from .bryly import V, elementy_profilu, superelipsa
from .ciecie import dziel
from .jezyk import T

__all__ = ['generuj', 'dziel', 'kadlub', 'skrzydlo']

WYKLADNIKI = {'elipsa': 2.0, 'owal': 2.4, 'prostokat': 6.0}
# (położenie, szerokość) kadłuba wrzecionowatego
WRZECIONO = ((0.00, 0.12), (0.05, 0.45), (0.12, 0.75), (0.25, 0.95), (0.35, 1.00), (0.55, 0.90),
             (0.65, 0.85), (0.80, 0.60), (0.90, 0.35), (0.97, 0.15), (1.00, 0.08))


def kadlub(l, b, h, profil_nazwa='elipsa', n=64):
    """Kadłub wrzecionowaty. profil_nazwa: 'elipsa', 'owal', 'prostokat'."""
    if l <= 0 or b <= 0 or h <= 0:
        raise ValueError(T('Wymiary kadłuba muszą być dodatnie.'))
    if profil_nazwa not in WYKLADNIKI:
        raise ValueError(T('Nieznany przekrój kadłuba.'))
    if n < 16:
        raise ValueError(T('Wymagane n >= 16.'))
    return Part.makeLoft([superelipsa(l * t, b * s / 2, -h * s / 2, h * s / 2, WYKLADNIKI[profil_nazwa], n)
                          for t, s in WRZECIONO], True, False)


def _pobierz_profil(profil_nazwa):
    """Zwraca listę (x, y) dla profilu. Obsługuje nazwy WZORY i kody NACA 4."""
    if profil_nazwa == 'naca4':
        return profile_mod.naca4('2412')
    if profil_nazwa in ('clark_y', 'mh32', 'plasko_wypukly'):
        return profile_mod.WZORY[profil_nazwa]()
    if len(profil_nazwa) == 4 and profil_nazwa.isdigit():
        return profile_mod.naca4(profil_nazwa)
    raise ValueError(T('Nieobsługiwany profil: ') + profil_nazwa)


def skrzydlo(l, b, h, z, profil_nazwa='2412'):
    """Skrzydło trapezowe z profilu lotniczego.

    l: cięciwa (mm)
    b: rozpiętość (mm)
    h: nieużywane (zgodność ze starszymi wersjami)
    z: położenie w pionie (mm)
    profil_nazwa: klucz w profile.WZORY lub kod NACA 4-cyfrowy
    """
    if l <= 0 or b <= 0:
        raise ValueError(T('Cięciwa i rozpiętość muszą być dodatnie.'))
    punkty = profile_mod.z_gruboscia_splywu(_pobierz_profil(profil_nazwa), 0.8 / (0.65 * l))
    przekroje = [elementy_profilu([V(x0 + x * c, y, z + g * c) for x, g in punkty], punkty)
                 for y, c, x0 in ((-b / 2, 0.65 * l, 0.2 * l), (0, l, 0), (b / 2, 0.65 * l, 0.2 * l))]
    return Part.makeLoft(przekroje, True, True)


def generuj(typ, l, b, h, os_srednica, luz, funkcjonalny):
    """Lista (nazwa, bryła) całego modelu, bez podziału na drukarkę."""
    from .modele import zbuduj
    return zbuduj(typ, l, b, h, os_srednica, luz, funkcjonalny).pary()
