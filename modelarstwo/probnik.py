"""Próbnik luzu: mały wydruk, który zastępuje zgadywanie tolerancji drukarki."""
import Part

from .bryly import V, pudlo, scal
from .zestaw import liczba_j
from .jezyk import T

__all__ = ['LUZY', 'probnik_luzu', 'opis_probnika']

LUZY = (0.05, 0.10, 0.15, 0.20, 0.25, 0.30)


def probnik_luzu(srednica, wysokosc=8.0):
    """Płytka z sześcioma otworami na pręt; liczba kropek przy otworze to jego numer."""
    if srednica <= 0 or wysokosc <= 0:
        raise ValueError(T('Średnica i wysokość muszą być dodatnie.'))
    krok = max(srednica + 5, 11.0)
    szer = srednica + 10
    plytka = pudlo(-krok / 2, -szer / 2, 0, len(LUZY) * krok, szer, wysokosc)
    ujemne = []
    for i, luz in enumerate(LUZY):
        ujemne.append(Part.makeCylinder(srednica / 2 + luz, wysokosc, V(i * krok, 1.5, 0)))
        for k in range(i + 1):
            # Kropki w rzędzie po trzy, żeby sześć zmieściło się pod otworem.
            x = i * krok + (k % 3 - 1) * 2.2
            y = -szer / 2 + 3.4 - (k // 3) * 2.0
            ujemne.append(Part.makeCylinder(0.6, 1.0, V(x, y, wysokosc - 0.8)))
    return plytka.cut(scal(ujemne))


def opis_probnika(srednica):
    wiersze = ', '.join(f'{i} – {liczba_j(l)} mm' for i, l in enumerate(LUZY, 1))
    return (T("Otwory na pręt Ø{0} mm, liczba kropek to numer: {1}. Wybierz pierwszy otwór, w który pręt wchodzi ręką bez młotka, i wpisz jego luz w programie.").format(liczba_j(srednica), wiersze))
