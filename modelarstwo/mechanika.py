"""Obliczenia mechaniczne niezależne od FreeCAD.

Długości w mm, kąty w stopniach, masy w gramach.
"""
import math
from .jezyk import T

__all__ = [
    'ackermann', 'srodek_masy', 'predkosc_kmh', 'moment_bezwladnosci',
    'sila_ciagu_wymagana', 'stosunek_ciag_masa', 'obciazenie_powierzchni',
    'dlugosc_rozbiegu',
]


def _sprawdz_skonczone(*wartosci, nazwa='parametr'):
    if any(not math.isfinite(v) for v in wartosci):
        raise ValueError(T("{0}: wymagane wartości skończone.").format(nazwa))


def ackermann(rozstaw_osi, rozstaw_kol, kat_wewn):
    """Kąt skrętu koła zewnętrznego dla idealnego mechanizmu Ackermanna."""
    _sprawdz_skonczone(rozstaw_osi, rozstaw_kol, kat_wewn, nazwa=T('geometria kierowania'))
    if rozstaw_osi <= 0 or rozstaw_kol <= 0:
        raise ValueError(T('Rozstawy osi i kół muszą być dodatnie.'))
    if not (0 <= kat_wewn < 90):
        raise ValueError(T('Kąt wewnętrzny musi należeć do [0°, 90°).'))
    if kat_wewn == 0:
        return 0.0
    return math.degrees(
        math.atan(1 / (1 / math.tan(math.radians(kat_wewn)) + rozstaw_kol / rozstaw_osi))
    )


def srodek_masy(elementy):
    """Środek masy dla listy (masa, x, y, z). Zwraca (x, y, z)."""
    if not elementy:
        raise ValueError(T('Wymagana niepusta lista elementów.'))
    suma = mx = my = mz = 0.0
    for elem in elementy:
        if len(elem) != 4:
            raise ValueError(T('Każdy element: (masa, x, y, z).'))
        m, x, y, z = elem
        if m <= 0 or not all(math.isfinite(v) for v in (m, x, y, z)):
            raise ValueError(T('Masy dodatnie, współrzędne skończone.'))
        suma += m
        mx += m * x
        my += m * y
        mz += m * z
    return (mx / suma, my / suma, mz / suma)


def predkosc_kmh(obroty, przelozenie, srednica):
    """Prędkość teoretyczna pojazdu w km/h z napędu obrotowego."""
    _sprawdz_skonczone(obroty, przelozenie, srednica, nazwa=T('napęd'))
    if obroty < 0 or przelozenie <= 0 or srednica <= 0:
        raise ValueError(T('Obroty >= 0, przełożenie > 0, średnica > 0.'))
    return (obroty / przelozenie) * math.pi * srednica / 1000.0 * 60.0 / 1000.0


def moment_bezwladnosci(masa_g, wymiary_mm):
    """Moment bezwładności prostopadłościanu wokół osi Z (kg·m²)."""
    _sprawdz_skonczone(masa_g, *wymiary_mm, nazwa='moment')
    if masa_g <= 0 or any(w <= 0 for w in wymiary_mm):
        raise ValueError(T('Masa i wymiary muszą być dodatnie.'))
    a, b = wymiary_mm[0] / 1000.0, wymiary_mm[1] / 1000.0
    return (masa_g / 1000.0) * (a * a + b * b) / 12.0


def sila_ciagu_wymagana(masa_g, ciag_masa=1.5):
    """Ciąg odpowiadający zadanej proporcji do ciężaru (N); nie warunek startu."""
    if masa_g <= 0 or ciag_masa <= 0:
        raise ValueError(T('Masa i współczynnik ciągu muszą być dodatnie.'))
    return masa_g * ciag_masa / 1000.0 * 9.81


def stosunek_ciag_masa(ciag_g, masa_g):
    """Stosunek ciągu do masy (bezwymiarowy). Nie jest kryterium zdolności do lotu."""
    if masa_g <= 0 or ciag_g < 0:
        raise ValueError(T('Masa > 0, ciąg >= 0.'))
    return ciag_g / masa_g


def obciazenie_powierzchni(masa_g, powierzchnia_dm2):
    """Obciążenie powierzchni skrzydła w g/dm²."""
    if masa_g <= 0 or powierzchnia_dm2 <= 0:
        raise ValueError(T('Masa i powierzchnia muszą być dodatnie.'))
    return masa_g / powierzchnia_dm2


def dlugosc_rozbiegu(masa_g, ciag_g, predkosc_start_kmh, wspolczynnik_tarcia=0.05):
    """Szacunkowa długość rozbiegu (m) przy stałym ciągu."""
    if masa_g <= 0 or ciag_g <= 0 or predkosc_start_kmh <= 0:
        raise ValueError(T('Masa, ciąg i prędkość startu muszą być dodatnie.'))
    m = masa_g / 1000.0
    f_ciag = ciag_g / 1000.0 * 9.81
    f_tarcie = wspolczynnik_tarcia * m * 9.81
    v = predkosc_start_kmh / 3.6
    efektywna = f_ciag - f_tarcie
    if efektywna <= 0:
        return float('inf')
    return 0.5 * m * v * v / efektywna
