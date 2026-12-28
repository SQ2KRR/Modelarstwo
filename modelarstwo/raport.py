"""Oszacowanie masy i czasu druku. Nie zależy od FreeCAD."""
from dataclasses import dataclass

__all__ = ['szacuj_mase', 'szacuj_czas_druku', 'bom', 'gestosc_materialu', 'GESTOSCI', 'Druk', 'DRUK', 'masa_czesci']

GESTOSCI = {
    'PLA':   1.24,
    'PETG':  1.27,
    'ABS':   1.04,
    'ASA':   1.07,
    'TPU':   1.21,
    'PA12':  1.01,
    'LW-PLA': 0.65,   # spieniony; producenci podają od 0,54
}
# Dwie ścieżki dyszy 0,4 mm i podobna grubość dna oraz góry.
GRUBOSC_SCIANKI = 0.9


@dataclass(frozen=True)
class Druk:
    """Ustawienia slicera dla grupy części; opis trafia do instrukcji i tabeli."""
    material: str
    scianka: float           # grubość ścianki, dna i góry w mm
    wypelnienie: float
    opis: str
    podstawa: float = 0.35   # najmniejsza część rzutu na stół, przy której wydruk się nie oderwie
    podpory_od: float = 250.0   # mm² nawisu; mniej to otwory i gniazda, które drukarka mostkuje


DRUK = {
    'zwykly': Druk('PLA', GRUBOSC_SCIANKI, 0.15, 'PLA lub PETG, 2 ścianki, wypełnienie 15%'),
    # Skorupa z jednej ścieżki na rzadkiej kratownicy, jak w drukowanych modelach Flightory.
    'lekki': Druk('LW-PLA', 0.45, 0.04, 'LW-PLA, 1 ścianka 0,45 mm, bez dna i góry, wypełnienie gyroid 4%, obrzeże (brim)',
                    # Podpór z lekkiego PLA nie da się czysto usunąć, więc wolimy małą podstawę z obrzeżem.
                    # Nawisy to stropy gniazd i kieszeni na serwa, najwyżej 14 mm szerokości.
                    podstawa=0.12, podpory_od=1500.0),
    # Części drukowane na leżąco mają duże poziome powierzchnie, więc muszą dostać dno i górę.
    'plaski': Druk('LW-PLA', 0.45, 0.04, 'LW-PLA, 1 ścianka 0,45 mm, 2 warstwy dna i góry, wypełnienie gyroid 4%, obrzeże (brim)',
                   podpory_od=1500.0),
    'mocny': Druk('PETG', 1.35, 0.40, 'PETG, 3 ścianki, wypełnienie 40%'),
}


def gestosc_materialu(material):
    if material not in GESTOSCI:
        raise ValueError(f'Nieznany materiał: {material}. Dostępne: {list(GESTOSCI)}')
    return GESTOSCI[material]


def _objetosc_plastiku(objetosc_mm3, pole_mm2, wypelnienie, scianka=GRUBOSC_SCIANKI):
    """Ścianki o stałej grubości na całej powierzchni plus rzadkie wnętrze."""
    if objetosc_mm3 <= 0 or pole_mm2 <= 0:
        raise ValueError('Objętość i pole powierzchni muszą być dodatnie.')
    if not 0 <= wypelnienie <= 1:
        raise ValueError('Wypełnienie w [0, 1].')
    scianki = min(objetosc_mm3, pole_mm2 * scianka)
    return scianki + wypelnienie * (objetosc_mm3 - scianki)


def szacuj_mase(objetosc_mm3, pole_mm2, material='PLA', wypelnienie=0.15):
    """Masa wydruku w gramach, bez podpór."""
    return _objetosc_plastiku(objetosc_mm3, pole_mm2, wypelnienie) / 1000 * gestosc_materialu(material)


def masa_czesci(objetosc_mm3, pole_mm2, klucz):
    """Masa części wydrukowanej według DRUK[klucz]."""
    d = DRUK[klucz]
    return (_objetosc_plastiku(objetosc_mm3, pole_mm2, d.wypelnienie, d.scianka) / 1000
            * gestosc_materialu(d.material))


def szacuj_czas_druku(objetosc_mm3, pole_mm2, wypelnienie=0.15, predkosc_mm3_s=8.0, scianka=GRUBOSC_SCIANKI):
    """Czas samego wytłaczania w godzinach; slicer poda więcej."""
    if predkosc_mm3_s <= 0:
        raise ValueError('Prędkość musi być dodatnia.')
    return _objetosc_plastiku(objetosc_mm3, pole_mm2, wypelnienie, scianka) / predkosc_mm3_s / 3600


def bom(czesci):
    """Masa i czas druku. czesci: lista (nazwa, bryła) albo (nazwa, bryła, klucz z DRUK)."""
    from .granice import objetosc
    wynik = []
    for c in czesci:
        nazwa, ksztalt, klucz = (*c, 'zwykly')[:3]
        v, pole, d = objetosc(ksztalt), ksztalt.Area, DRUK[klucz]
        wynik.append({'nazwa': nazwa, 'objetosc_mm3': v, 'masa_g': masa_czesci(v, pole, klucz),
                      'czas_h': szacuj_czas_druku(v, pole, d.wypelnienie, scianka=d.scianka), 'material': d.material})
    return wynik
