"""Planowanie cięcia na pole robocze drukarki.

Moduł nie zależy od FreeCAD – może być testowany jednostkowo.
"""
import math
from itertools import permutations
from .jezyk import T

__all__ = ['podzial', 'plan_ciecia', 'miesci_sie', 'plan_ciecia_z_marginesem',
           'miejsce_ciecia']

# Styk co do ułamka mikrometra nie może decydować o dodatkowym cięciu.
TOLERANCJA = 1e-4


def podzial(dlugosc, limit):
    """Liczba segmentów niezbędna, by zmieścić długosc na odcinkach <= limit."""
    if not (math.isfinite(dlugosc) and math.isfinite(limit)) or min(dlugosc, limit) <= 0:
        raise ValueError(T('Wymiary muszą być dodatnie i skończone.'))
    return max(1, math.ceil((dlugosc - TOLERANCJA) / limit))


def plan_ciecia(wymiary, pole, pion=None):
    """Zwraca (liczby_segmentow, permutacja_pola) minimalizującą liczbę segmentów.

    Kryteria: (liczba_segmentów, suma_segmentów, liczby_leksykograficznie).
    pion: oś, której musi przypaść wysokość drukarki, czyli ostatni wymiar pola.
    """
    if len(wymiary) != 3 or len(pole) != 3:
        raise ValueError(T('Wymagane trzy osie.'))
    if any((not math.isfinite(v)) or v <= 0 for v in (*wymiary, *pole)):
        raise ValueError(T('Wszystkie wymiary i pole muszą być dodatnie i skończone.'))

    warianty = []
    for p in permutations(pole):
        if pion is not None and p[pion] != pole[2]:
            continue
        licz = tuple(podzial(a, b) for a, b in zip(wymiary, p))
        warianty.append((licz, p))
    return min(warianty, key=lambda w: (math.prod(w[0]), sum(w[0]), w[0]))


def miesci_sie(wymiary, pole):
    """True, jeśli wszystkie trzy wymiary zmieszczą się w polu (z permutacją osi)."""
    licz, _ = plan_ciecia(wymiary, pole)
    return math.prod(licz) == 1


def plan_ciecia_z_marginesem(wymiary, pole, margines):
    """Jak plan_ciecia, ale odejmuje margines na stronę od pola."""
    if margines < 0:
        raise ValueError(T('Margines musi być nieujemny.'))
    efektywne = tuple(p - 2 * margines for p in pole)
    if any(p <= 0 for p in efektywne):
        raise ValueError(
            T("Margines {0} mm jest zbyt duży dla pola {1} mm – pole robocze po odjęciu marginesów musi być dodatnie.").format(margines, pole)
        )
    return plan_ciecia(wymiary, efektywne)


def _poza_strefami(x, strefy):
    return all(not (a < x < b) for a, b in strefy)


def miejsce_ciecia(poczatek, koniec, limit, strefy=()):
    """Położenie pierwszego cięcia odcinka tak, by nie trafić w gniazdo.

    strefy: przedziały (od, do), w których są gniazda, otwory i wręby. Cięcie
    przez gniazdo rozłożyłoby je na dwie części, więc przesuwamy je na brzeg
    strefy. Gdy to niemożliwe, wygrywa zmieszczenie się w drukarce.
    """
    dlugosc = koniec - poczatek
    ile = podzial(dlugosc, limit)
    rowne = poczatek + dlugosc / ile
    if ile == 1 or _poza_strefami(rowne, strefy):
        return rowne
    # Druga część musi się jeszcze dać pociąć na tyle samo lub o jeden segment więcej.
    for dodatkowe in (0, 1):
        od = koniec - (ile - 1 + dodatkowe) * limit
        do = poczatek + limit
        kandydaci = [x for a, b in strefy for x in (a, b)
                     if max(od, poczatek + limit * 0.15) <= x <= do
                     and _poza_strefami(x, strefy)]
        if kandydaci:
            return min(kandydaci, key=lambda x: abs(x - rowne))
    return rowne
