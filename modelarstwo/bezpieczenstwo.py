"""Kontrole bezpieczeństwa i ostrzeżenia RC."""
from .uklad import TYPY
from .jezyk import T

__all__ = ['ostrzezenia_rc', 'sprawdz_obciazenie', 'sprawdz_ciag']


def ostrzezenia_rc(typ, wymiary, masa_szacowana_g=None):
    """Zwraca listę ostrzeżeń dla danego typu modelu."""
    ostr = [
        T('UWAGA: model koncepcyjny. Nie jest gotowy do lotu ani jazdy. '
        'Przed użyciem wymaga: analizy wytrzymałości, prób statycznych, '
        'prób w locie/jeździe na otwartym terenie, ubezpieczenia OC.'),
        T('Zasięg i prędkość z kalkulatorów są teoretyczne – nie uwzględniają '
        'poślizgu, strat, wiatru, obciążenia.'),
    ]
    if typ in TYPY:
        ostr.append(
            T('Samolot RC: wymagane sprawdzenie wyważenia względem punktu neutralnego i zapasu stateczności, '
            'testy zasięgu, procedura awaryjna przy utracie sygnału.')
        )
    if typ in ('auto', 'terenowy', 'sportowy', 'ciezarowka'):
        ostr.append(
            T('Pojazd RC: wymagane sprawdzenie wytrzymałości zawieszenia, '
            'test hamulców (jeśli są), sprawdzenie luzów w układzie kierowniczym.')
        )
    if masa_szacowana_g is not None and masa_szacowana_g > 250:
        ostr.append(
            T("Masa > 250 g: w wielu krajach wymagane zgłoszenie / ubezpieczenie. Masa szacowana: {0:.0f} g.").format(masa_szacowana_g)
        )
    return ostr


def sprawdz_obciazenie(masa_g, powierzchnia_dm2, max_g_dm2=70.0):
    if masa_g <= 0 or powierzchnia_dm2 <= 0:
        raise ValueError(T('Masa i powierzchnia muszą być dodatnie.'))
    return (masa_g / powierzchnia_dm2) <= max_g_dm2


def sprawdz_ciag(ciag_g, masa_g, min_stosunek=1.2):
    if masa_g <= 0:
        raise ValueError(T('Masa musi być dodatnia.'))
    return (ciag_g / masa_g) >= min_stosunek
