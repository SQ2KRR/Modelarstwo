"""Karty rzeczywistych konstrukcji: wymiary oryginału, skale i źródła. Nie zależy od FreeCAD."""
from dataclasses import dataclass
from ..jezyk import T, przecinek

__all__ = ['Karta', 'KARTY', 'ZestawKolowy', 'SKALE_KOLEJOWE', 'ZESTAWY_KOLOWE', 'opis_skali', 'skala_modelu',
           'zestaw_kolowy', 'kolo_handlowe', 'wymiary_w_skali']


@dataclass(frozen=True)
class Karta:
    """Wymiary w milimetrach oryginału."""
    typ: str                    # klucz generatora
    kategoria: str
    kraj: str
    producent: str
    lata: str
    opis: str
    wymiary: tuple              # długość, szerokość, wysokość
    skale: tuple                # proponowane mianowniki skali
    skala: int                  # skala domyślna
    zrodla: tuple
    uproszczenia: str
    tor: float = 0.0            # szerokość toru oryginału; 0 = pojazd drogowy
    kolo: float = 0.0           # średnica koła oryginału
    toczny: bool = False        # ma odmianę na tory na kupionych zestawach kołowych


@dataclass(frozen=True)
class ZestawKolowy:
    """Kupowany zestaw kołowy z osią ostrzową według NEM 314; mm modelu."""
    wielkosc: str
    tor: float
    os: float                   # grubość osi
    lozyska: float              # odstęp den łożysk stożkowych (U')
    dlugosc: float              # długość osi z ostrzami (X')
    kola: tuple                 # średnice kół spotykane w handlu


# Mianownik skali → (nazwa wielkości, szerokość toru modelu).
SKALE_KOLEJOWE = {160: ('N', 9.0), 120: ('TT', 12.0), 87: ('H0', 16.5), 45: ('0', 32.0), 32: ('I', 45.0)}

# NEM 314 (wydanie 2006) podaje osie ostrzowe tylko dla torów do 22,5 mm; od 32 mm ich nie zaleca.
# Średnice kół są handlowe, a nie normowe: sprawdź je w sklepie, zanim wybierzesz.
ZESTAWY_KOLOWE = {
    160: ZestawKolowy('N', 9.0, 1.0, 14.3, 14.6, (5.6, 6.2, 7.0)),
    120: ZestawKolowy('TT', 12.0, 1.5, 18.6, 19.0, (7.5, 8.0, 9.0, 10.0)),
    87: ZestawKolowy('H0', 16.5, 2.0, 24.3, 24.7, (9.0, 10.4, 11.0, 11.5, 12.0, 12.5, 14.0)),
}

_NEM = T('MOROP, NEM 314 „Radsatz für Spitzenlager”, wydanie 2006: wymiary osi ostrzowych')
_MALA_SKALA = T('Poręcze, przewody i tabliczki pominięto: są cieńsze niż ścieżka dyszy. ')

KARTY = {
    'Lokomotywa SM42': Karta(
        'sm42', 'Kolej', 'Polska', 'Fablok Chrzanów', '1963–1993',
        T('Spalinowa lokomotywa manewrowa 6D, zwana Stonką: długi i krótki przedział maszynowy, między nimi wysoka kabina.'),
        (14240, 3170, 4285), (160, 120, 87, 45, 32), 87,
        (T('Artykuł o lokomotywach SM42 w bazie BazTech (yadda.icm.edu.pl, plik Marciniak_dotychczasowe.pdf): '
         'długość 14 240, szerokość 3170, wysokość 4285, rozstaw czopów skrętu 7500, baza wózka 2600 mm'),
         T('Artykuł o modernizacji wózka w bazie BazTech (yadda.icm.edu.pl, plik antkowiak-Modernizacja_wozka.pdf): '
         'średnica koła 1100 mm'), _NEM),
        _MALA_SKALA + T('Podział długości między przedziały i kabinę oraz wysokości pomostu i przedziałów są przyjęte '
        'z proporcji, a nie z rysunku fabrycznego.'), 1435.0, 1100.0, True),
    'Lokomotywa EU07': Karta(
        'eu07', 'Kolej', 'Polska', 'Pafawag Wrocław (4E), HCP Poznań (303E)', '1965–1994',
        T('Elektryczna lokomotywa uniwersalna, zwana Siódemką: pudło z dwiema kabinami, dwa pantografy.'),
        (15915, 3038, 4343), (160, 120, 87, 45, 32), 87,
        (T('Wikipedia, „PKP class EU07”: długość 15 915, szerokość 3038, wysokość 4343, średnica koła 1250 mm, '
         'układ osi Bo′Bo′, 483 sztuki w latach 1965–1994'),
         T('Wikipedia, „PKP class EU06”: baza wózka 3050 mm'), _NEM),
        _MALA_SKALA + T('Rozstaw czopów skrętu 8500 mm oraz układ okien i żaluzji są przyjęte z opisów i proporcji, '
        'a pantografy są złożone i uproszczone do ramy z odbierakiem.'), 1435.0, 1250.0, True),
    'Parowóz Ol49': Karta(
        'ol49', 'Kolej', 'Polska', 'Fablok Chrzanów', '1951–1954',
        T('Parowóz osobowy o układzie osi 1-3-1 z czteroosiowym tendrem 25D49; zbudowano 116 sztuk, w tym 112 dla PKP.'),
        (20675, 3000, 4548), (87, 45, 32), 87,
        (T('parowozy.pl, „Lokomotywy parowe Ol49”: długość z tendrem 20 675 mm, wysokość 4548 mm, koła napędne 1750 mm, '
         'toczne 850 mm'),
         T('starejuchy.pl, „Dane techniczne Ol49-29”: długość samego parowozu 12 840 mm, odstęp osi skrajnych 10 250 mm, '
         'układ osi 1-3-1'),
         T('loco-info.com, „Polish State Railways Ol49”: wymiar 4,00 m, przyjęty tu jako rozstaw skrajnych osi wiązanych'),
         T('Parowozownia Wolsztyn, dokumentacja systemu utrzymania lokomotyw parowych: odległość osi skrajnych tendra '
         '5700 / 5280 mm'),
         T('Wikipedia, „PKP class Ol49”: skok tłoka 630 mm, 116 sztuk w latach 1951–1954')),
        T('Model wystawowy: wiązary są przyklejone do kół, więc koła wiązane się nie obracają. Rozrządu, lamp, pomp '
        'i armatury kotła nie ma, a koła mają mniej szprych niż oryginał. Szerokość 3000 mm, położenie osi tocznych, '
        'wymiary kotła i budki, średnica kół tendra 1000 mm i baza jego wózków 1700 mm są przyjęte z proporcji, bo '
        'w źródłach ich nie było. W skalach N i TT wózki tendra są za małe na czop z wkrętem, dlatego model zaczyna '
        'się od H0.'), 1435.0, 1750.0),
    'Syrena 105': Karta(
        'syrena', 'Samochody', 'Polska', 'FSO Warszawa, FSM Bielsko-Biała', '1972–1983',
        T('Dwudrzwiowy sedan z silnikiem dwusuwowym: obłe błotniki, okrągłe reflektory, drzwi zawieszone z przodu.'),
        (4040, 1560, 1515), (87, 43, 24, 18, 12), 24,
        (T('Muzeum Inżynierii i Techniki w Krakowie, karta obiektu „Samochód osobowy Syrena 105”: 4040 × 1560 × 1515 mm'),
         T('abc.se/~m9805/eastcars: rozstaw osi 2300, rozstaw kół 1200/1240, prześwit 205 mm, opony 5,60-15')),
        T('Kształt nadwozia odtworzono z proporcji i opisów, bez rysunku fabrycznego. Wnętrza nie ma, a szyby są '
        'wgłębieniami do pomalowania.'), 0.0, 640.0),
    'Motocykl Sokół 600': Karta(
        'sokol', 'Motocykle', 'Polska', 'Państwowe Zakłady Inżynierii, Warszawa', '1935–1939',
        T('Turystyczny Sokół 600 RT M211: sztywna rama z rur, widelec trapezowy, jednocylindrowy silnik dolnozaworowy.'),
        (2160, 780, 1000), (24, 18, 12, 10, 8), 12,
        (T('cybermotorcycle.com, „Sokol 600 RT M 211”: 2160 × 780 × 1000 mm, rozstaw osi 1430 mm, 146 kg, '
         'rama podwójna zamknięta, widelec trapezowy, sztywny tył'),),
        T('Sylwetkę odtworzono z proporcji i opisów. Szprychy są pełną tarczą z rowkami, a linki, dźwignie i łańcuch '
        'pominięto.'), 0.0, 660.0),
    'Motocykl WFM M06': Karta(
        'wfm', 'Motocykle', 'Polska', 'Warszawska Fabryka Motocykli', '1954–1966',
        T('Popularny motocykl klasy 125 cm³: widelec teleskopowy, wahacz z dwoma amortyzatorami, kanapa i głębokie '
        'błotniki.'),
        (2020, 670, 980), (24, 18, 12, 10, 8), 12,
        (T('Wikipedia, „WFM M06”: 2020 × 670 × 980 mm, rozstaw osi 1300 mm, masa własna 88–100 kg, lata 1954–1966'),
         T('jacomoto.pl, „WFM M06”: prześwit 160 mm'),
         T('motovoyager.net, „Kultowe jednoślady minionej epoki: WFM M06”: widelec teleskopowy, wahacz wleczony '
         'z dwoma amortyzatorami')),
        T('Sylwetkę odtworzono z proporcji i opisów. Rozmiar opon 3,00-19 przyjęto z ofert części do tego modelu. Koła mają '
        'pełną tarczę zamiast szprych, a łańcuch, linki, dźwignie i bagażnik pominięto.'), 0.0, 636.0),
    'Polski Fiat 126p': Karta(
        'fiat126', 'Samochody', 'Polska', 'FSM Bielsko-Biała i Tychy', '1973–2000',
        T('Maluch: dwudrzwiowy samochód z silnikiem z tyłu, płaski przód z okrągłymi reflektorami.'),
        (3054, 1377, 1335), (43, 24, 18, 12, 10), 24,
        (T('Muzeum Inżynierii i Techniki w Krakowie, karta obiektu „Samochód osobowy Polski Fiat 126p”: '
         '3054 × 1377 × 1335 mm'),
         T('FIA, karta homologacyjna nr 5188 „Polski Fiat 126P – 650”: długość 3054, szerokość 1377, rozstaw osi 1840, '
         'zwisy 529 i 685 mm'),
         T('encycarpedia.com: rozstaw kół 1134/1169 mm; webshop.fiat500126.com: opony 135 SR 12')),
        T('Kształt nadwozia odtworzono z proporcji i opisów, bez rysunku fabrycznego. Wnętrza nie ma, szyby są '
        'wgłębieniami do pomalowania, a szczeliny chłodzenia z pokrywy silnika przeniesiono na tylną ścianę.'), 0.0, 520.0),
}


def wymiary_w_skali(nazwa, mianownik):
    """(długość, szerokość, wysokość) modelu w milimetrach."""
    return tuple(round(x / mianownik, 2) for x in KARTY[nazwa].wymiary)


def skala_modelu(nazwa, dlugosc_mm):
    """Mianownik skali modelu o podanej długości."""
    return KARTY[nazwa].wymiary[0] / dlugosc_mm


def opis_skali(mianownik):
    """„1:87 (H0)” albo „1:24”."""
    n = round(mianownik)
    kolej = SKALE_KOLEJOWE.get(n) if abs(mianownik - n) < 0.02 * n else None
    return f'1:{n} ({kolej[0]})' if kolej else przecinek(f'1:{mianownik:.3g}')


def zestaw_kolowy(mianownik):
    """Zestaw kołowy dla skali albo None, gdy osi ostrzowych w tej wielkości się nie stosuje."""
    for n, zestaw in ZESTAWY_KOLOWE.items():
        if abs(mianownik - n) < 0.005 * n:
            return zestaw
    return None


def kolo_handlowe(zestaw, srednica):
    """Średnica z handlu najbliższa kołu w skali."""
    return min(zestaw.kola, key=lambda d: abs(d - srednica))
