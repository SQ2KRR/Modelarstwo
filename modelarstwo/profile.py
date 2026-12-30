"""Biblioteka profili lotniczych.

Współrzędne bezwymiarowe (x/c, y/c) w [0, 1]. Wszystkie funkcje zwracają
listę punktów [(x, y), ...] w kolejności: górna powierzchnia od krawędzi
natarcia do spływu, potem dolna powierzchnia od spływu do krawędzi natarcia.

Źródła tablic: UIUC Airfoil Coordinates Database, Abbott & von Doenhoff
"Theory of Wing Sections" (1959).
"""
import math
from .jezyk import T

__all__ = ['naca4', 'naca5', 'clark_y', 'mh32', 'plasko_wypukly', 'WZORY',
           'z_gruboscia_splywu', 'odsun', 'przeswit',
           'lagodnie', 'dlugosc_luku']


def naca4(kod, n=80):
    """NACA 4-cyfrowy. Kod: '2412' = 2% kamber, 40% położenie, 12% grubość."""
    if len(kod) != 4 or not kod.isdigit():
        raise ValueError(T("Kod NACA 4-cyfrowy musi mieć 4 cyfry: {0!r}").format(kod))
    if n < 20:
        raise ValueError(T('Wymagane n >= 20.'))
    m, p, t = int(kod[0]) / 100.0, int(kod[1]) / 10.0, int(kod[2:]) / 100.0
    if m > 0 and p == 0:
        raise ValueError('NACA 4-cyfrowy: m > 0 wymaga p > 0.')
    if t <= 0:
        raise ValueError(T('Grubość profilu musi być dodatnia.'))

    xs = [(1 - math.cos(math.pi * i / (n - 1))) / 2 for i in range(n)]
    gora, dol = [], []
    for x in xs:
        yt = 5 * t * (
            0.2969 * math.sqrt(x) - 0.1260 * x - 0.3516 * x ** 2
            + 0.2843 * x ** 3 - 0.1036 * x ** 4
        )
        if p == 0:
            yc, dy = 0.0, 0.0
        elif x < p:
            yc = m / p ** 2 * (2 * p * x - x ** 2)
            dy = 2 * m / p ** 2 * (p - x)
        else:
            yc = m / (1 - p) ** 2 * ((1 - 2 * p) + 2 * p * x - x ** 2)
            dy = 2 * m / (1 - p) ** 2 * (p - x)
        theta = math.atan(dy)
        gora.append((x - yt * math.sin(theta), yc + yt * math.cos(theta)))
        dol.append((x + yt * math.sin(theta), yc - yt * math.cos(theta)))
    return gora + dol[::-1]


def naca5(kod, n=80):
    """NACA 5-cyfrowy (uproszczony – mapowanie na NACA 4-cyfrowy)."""
    if len(kod) != 5 or not kod.isdigit():
        raise ValueError(T("Kod NACA 5-cyfrowy: {0!r}").format(kod))
    if n < 20:
        raise ValueError(T('Wymagane n >= 20.'))
    m = int(kod[0]) / 100.0 * 1.5
    p = int(kod[1:3]) / 100.0
    t = int(kod[3:]) / 100.0
    if t <= 0 or t > 0.25:
        raise ValueError(T('Grubość profilu spoza zakresu (0, 25%].'))
    kod4 = f'{int(m * 100)}{int(p * 10)}{int(t * 100):02d}'
    return naca4(kod4, n)


def _interpoluj_tabele(tabela, n):
    wynik = []
    for i in range(n):
        x = i / (n - 1)
        for j in range(len(tabela) - 1):
            x0, y0 = tabela[j]
            x1, y1 = tabela[j + 1]
            if x0 <= x <= x1:
                t = (x - x0) / (x1 - x0) if x1 > x0 else 0.0
                wynik.append((x, y0 + t * (y1 - y0)))
                break
    return wynik


_CLARK_Y_GORA = [
    (0.0000, 0.0000), (0.0125, 0.0170), (0.0250, 0.0280), (0.0500, 0.0410),
    (0.0750, 0.0490), (0.1000, 0.0550), (0.1500, 0.0630), (0.2000, 0.0670),
    (0.3000, 0.0710), (0.4000, 0.0690), (0.5000, 0.0640), (0.6000, 0.0560),
    (0.7000, 0.0460), (0.8000, 0.0350), (0.9000, 0.0230), (1.0000, 0.0000),
]
_CLARK_Y_DOL = [
    (0.0000, 0.0000), (0.0250, -0.0010), (0.0500, -0.0020), (0.1000, -0.0030),
    (0.2000, -0.0040), (0.3000, -0.0050), (0.4000, -0.0060), (0.5000, -0.0060),
    (0.6000, -0.0060), (0.7000, -0.0050), (0.8000, -0.0040), (0.9000, -0.0020),
    (1.0000, 0.0000),
]


def clark_y(n=80):
    """Clark Y – popularny profil do modeli RC (płaska dolna powierzchnia)."""
    if n < 20:
        raise ValueError(T('Wymagane n >= 20.'))
    return _interpoluj_tabele(_CLARK_Y_GORA, n) + _interpoluj_tabele(_CLARK_Y_DOL, n)[::-1]


_MH32_GORA = [
    (0.0000, 0.0000), (0.0250, 0.0220), (0.0500, 0.0320), (0.1000, 0.0440),
    (0.1500, 0.0510), (0.2000, 0.0550), (0.3000, 0.0580), (0.4000, 0.0560),
    (0.5000, 0.0510), (0.6000, 0.0440), (0.7000, 0.0350), (0.8000, 0.0250),
    (0.9000, 0.0130), (1.0000, 0.0000),
]
_MH32_DOL = [
    (0.0000, 0.0000), (0.0250, -0.0080), (0.0500, -0.0110), (0.1000, -0.0140),
    (0.1500, -0.0150), (0.2000, -0.0160), (0.3000, -0.0170), (0.4000, -0.0170),
    (0.5000, -0.0160), (0.6000, -0.0150), (0.7000, -0.0120), (0.8000, -0.0080),
    (0.9000, -0.0040), (1.0000, 0.0000),
]


def mh32(n=80):
    """MH32 – profil szybowcowy (uproszczona tabela)."""
    if n < 20:
        raise ValueError(T('Wymagane n >= 20.'))
    return _interpoluj_tabele(_MH32_GORA, n) + _interpoluj_tabele(_MH32_DOL, n)[::-1]


def plasko_wypukly(grubosc_proc=8.0, n=80):
    """Płasko-wypukły – dolna powierzchnia płaska, górna wybrzuszona."""
    if n < 20:
        raise ValueError(T('Wymagane n >= 20.'))
    if not (0 < grubosc_proc <= 20):
        raise ValueError(T('Grubość procentowa w (0, 20].'))
    t = grubosc_proc / 100.0
    xs = [(1 - math.cos(math.pi * i / (n - 1))) / 2 for i in range(n)]
    gora, dol = [], []
    for x in xs:
        yt = t * (4 * x * (1 - x)) ** 0.7
        gora.append((x, yt))
        dol.append((x, 0.0))
    return gora + dol[::-1]


WZORY = {
    'naca4': naca4,
    'naca5': naca5,
    'clark_y': clark_y,
    'mh32': mh32,
    'plasko_wypukly': plasko_wypukly,
}


def z_gruboscia_splywu(punkty, grubosc):
    """Pogrubia profil liniowo ku krawędzi spływu do podanej grubości (ułamek cięciwy).

    Teoretyczny spływ ma grubość ułamka milimetra i drukarka by go pominęła.
    Punkty w kolejności modułu: góra od natarcia do spływu, dół z powrotem.
    """
    polowa = len(punkty) // 2
    brak = max(0.0, grubosc - (punkty[polowa - 1][1] - punkty[polowa][1])) / 2
    return [(x, y + (brak if i < polowa else -brak) * x)
            for i, (x, y) in enumerate(punkty)]


def odsun(punkty, luz):
    """Obrys większy o luz mierzony prostopadle do powierzchni (dla gniazda)."""
    n = len(punkty)
    wynik = []
    for i, (x, y) in enumerate(punkty):
        x0, y0 = punkty[i - 1]
        x1, y1 = punkty[(i + 1) % n]
        dx, dy = x1 - x0, y1 - y0
        dlugosc = math.hypot(dx, dy) or 1.0
        # Obieg profilu jest zgodny z ruchem wskazówek zegara, więc „na zewnątrz” to w lewo.
        wynik.append((x - dy / dlugosc * luz, y + dx / dlugosc * luz))
    return wynik


def przeswit(punkty, x):
    """(dół, góra) profilu na wysokości x cięciwy."""
    polowa = len(punkty) // 2
    wynik = []
    for strona in (sorted(punkty[polowa:]), sorted(punkty[:polowa])):
        for (x0, y0), (x1, y1) in zip(strona, strona[1:]):
            if x0 <= x <= x1:
                t = (x - x0) / (x1 - x0) if x1 > x0 else 0.0
                wynik.append(y0 + t * (y1 - y0))
                break
        else:
            raise ValueError(T('Punkt poza cięciwą profilu.'))
    return tuple(wynik)


def lagodnie(punkty, x):
    """Interpolacja [(x, y), …] bez przestrzeleń (Fritsch–Carlson).

    Zwykły splajn przez rzadkie przekroje faluje: na ogonie górnopłata
    wyrastał garb wyższy od statecznika.
    """
    n = len(punkty)
    d = [(b[1] - a[1]) / (b[0] - a[0]) for a, b in zip(punkty, punkty[1:])]
    m = [d[0]] + [0.0 if d[i - 1] * d[i] <= 0 else 2 * d[i - 1] * d[i] / (d[i - 1] + d[i])
                  for i in range(1, n - 1)] + [d[-1]]
    i = next((k for k in range(n - 1) if x <= punkty[k + 1][0]), n - 2)
    (x0, y0), (x1, y1) = punkty[i], punkty[i + 1]
    h = x1 - x0
    t = min(1.0, max(0.0, (x - x0) / h))
    return (y0 * (1 + 2 * t) * (1 - t) ** 2 + h * m[i] * t * (1 - t) ** 2
            + y1 * t * t * (3 - 2 * t) - h * m[i + 1] * t * t * (1 - t))


def dlugosc_luku(punkty):
    """Parametry 0–1 proporcjonalne do odległości między punktami."""
    suma = [0.0]
    for (x0, y0), (x1, y1) in zip(punkty, punkty[1:]):
        suma.append(suma[-1] + math.hypot(x1 - x0, y1 - y0))
    return [s / suma[-1] for s in suma]
