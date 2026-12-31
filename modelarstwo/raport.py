"""Oszacowanie masy i czasu druku. Nie zależy od FreeCAD."""
from dataclasses import dataclass, replace
from .jezyk import T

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
    'zwykly': Druk('PLA', GRUBOSC_SCIANKI, 0.15, T('PLA lub PETG, 2 ścianki, wypełnienie 15%')),
    # Skorupa z jednej ścieżki na rzadkiej kratownicy, jak w drukowanych modelach Flightory.
    'lekki': Druk('LW-PLA', 0.45, 0.04, T('LW-PLA, 1 ścianka 0,45 mm, bez dna i góry, wypełnienie gyroid 4%, obrzeże (brim)'),
                    # Podpór z lekkiego PLA nie da się czysto usunąć, więc wolimy małą podstawę z obrzeżem.
                    # Nawisy to stropy gniazd i kieszeni na serwa, najwyżej 14 mm szerokości.
                    podstawa=0.12, podpory_od=1500.0),
    # Części drukowane na leżąco mają duże poziome powierzchnie, więc muszą dostać dno i górę.
    'plaski': Druk('LW-PLA', 0.45, 0.04, T('LW-PLA, 1 ścianka 0,45 mm, 2 warstwy dna i góry, wypełnienie gyroid 4%, obrzeże (brim)'),
                   podpory_od=1500.0),
    'hybryda': Druk('LW-PLA', 0.45, 0.04, T('LW-PLA, 1 ścianka, 2 warstwy dna i góry; sprawdź mosty i podpory'), podstawa=0.12),
    'kanaly': Druk('LW-PLA', 0.45, 0.04, T('LW-PLA, kanały i żebra w CAD; 1 ścianka, 4% wypełnienia grubych obszarów, 2 warstwy dna/góry; sprawdź podgląd'), podstawa=0.12),
    'jawny': Druk('LW-PLA', .45, 1., T('LW-PLA, rzeczywiste ścianki i żebra CAD; pełne wypełnienie materiału bryły, sprawdź szerokość ścieżki i brim'), podstawa=.10),
    'jawny_mocny': Druk('PETG', .9, 1., T('PETG, pełne wypełnienie jawnej geometrii CAD')),
    'mocny': Druk('PETG', 1.35, 0.40, T('PETG, 3 ścianki, wypełnienie 40%')),
    # Opona ma się uginać jak guma, więc dostaje miękki materiał i rzadkie wypełnienie.
    'opona': Druk('TPU', GRUBOSC_SCIANKI, 0.10, T('TPU 95A, 2 ścianki, wypełnienie 10% (gyroid)')),
}


# Klucze są trwałe: dokumenty zapisują je wraz z geometrią.
MATERIALY_LEKKIE = ('LW-PLA', 'PLA')
MATERIALY_MOCOWAN = ('PETG', 'PLA')
for _klucz in ('lekki', 'plaski', 'hybryda', 'kanaly', 'mocny', 'jawny', 'jawny_mocny'):
    _d = DRUK[_klucz]
    DRUK[_klucz + '_pla'] = replace(_d, material='PLA', opis=_d.opis.replace(_d.material, 'PLA', 1))


def klucz_materialu(klucz, material):
    """Przepis druku z wybranym materiałem, bez zmiany technologii skorupy."""
    if DRUK[klucz].material == material:
        return klucz
    if material == 'PLA' and klucz + '_pla' in DRUK:
        return klucz + '_pla'
    raise ValueError(T("Nieobsługiwany materiał {0} dla {1}.").format(material, klucz))


def materialy_lotu(zestaw, kadlub='LW-PLA', skrzydla='LW-PLA', ogon='LW-PLA', mocowania='PETG'):
    """Wybór grup jest jawny i następuje przed obliczeniem masy i doborem napędu."""
    for czesc in zestaw.czesci:
        if czesc.druk == 'mocny':
            material = mocowania
        elif czesc.nazwa.startswith(('Skrzydło', 'Lotka', 'Sterolotka')):
            material = skrzydla
        elif czesc.nazwa.startswith(('Statecznik', 'Ster ')):
            material = ogon
        else:
            material = kadlub
        czesc.druk = klucz_materialu(czesc.druk, material)


def gestosc_materialu(material):
    if material not in GESTOSCI:
        raise ValueError(T("Nieznany materiał: {0}. Dostępne: {1}").format(material, list(GESTOSCI)))
    return GESTOSCI[material]


def _objetosc_plastiku(objetosc_mm3, pole_mm2, wypelnienie, scianka=GRUBOSC_SCIANKI):
    """Ścianki o stałej grubości na całej powierzchni plus rzadkie wnętrze."""
    if objetosc_mm3 <= 0 or pole_mm2 <= 0:
        raise ValueError(T('Objętość i pole powierzchni muszą być dodatnie.'))
    if not 0 <= wypelnienie <= 1:
        raise ValueError(T('Wypełnienie w [0, 1].'))
    scianki = min(objetosc_mm3, pole_mm2 * scianka)
    return scianki + wypelnienie * (objetosc_mm3 - scianki)


def udzial_scianek(objetosc_mm3, pole_mm2, klucz):
    """Jaka część plastiku części leży w ściankach (reszta to wypełnienie wnętrza)."""
    d = DRUK[klucz]
    scianki = min(objetosc_mm3, pole_mm2 * d.scianka)
    return scianki / _objetosc_plastiku(objetosc_mm3, pole_mm2, d.wypelnienie, d.scianka)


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
        raise ValueError(T('Prędkość musi być dodatnia.'))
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
