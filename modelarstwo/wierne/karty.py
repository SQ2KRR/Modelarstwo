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
KARTY = {
    'Lokomotywa SM42': Karta(
        'sm42', 'Kolej', 'Polska', 'Fablok Chrzanów', '1963–1993',
        T('Spalinowa lokomotywa manewrowa 6D, zwana Stonką, jako zestaw: dwa przedziały maszynowe, kabina z czarnym blokiem szyb '
        'i osobnym dachem, pomarańczowe pasy ostrzegawcze, poręcze, reflektory i wózki.'),
        (14240, 3170, 4285), (160, 120, 87, 45, 32), 87,
        (T('Artykuł o lokomotywach SM42 w bazie BazTech (yadda.icm.edu.pl, plik Marciniak_dotychczasowe.pdf): '
         'długość 14 240, szerokość 3170, wysokość 4285, rozstaw czopów skrętu 7500, baza wózka 2600 mm'),
         T('Artykuł o modernizacji wózka w bazie BazTech (yadda.icm.edu.pl, plik antkowiak-Modernizacja_wozka.pdf): '
         'średnica koła 1100 mm'),
         T('zdjęcia z Wikimedia Commons: bok „WarszawaZachodnia SM42 7219 side.jpg”, czoła „Kolobrzeg SM42 1.jpg” i „SM42-2651.jpg”; '
         'zarys przeliczono na milimetry (tabela w wierne/sm42_wymiary.py)'), _NEM),
        T('Zarys boczny jest ze zdjęcia, szerokości przedziałów i czoła są ze zdjęć skośnych w przybliżeniu, a wysokość pomostu '
        '1400 mm jest przyjęta. Wózki mają uproszczone ostojnice, a przewody, sprzęg śrubowy i napisy pominięto. Poniżej 1:100 '
        'nie ma poręczy: najcieńsze, jakie da się wydrukować, wyglądałyby jak belki.'), 1435.0, 1100.0, True),
    'Lokomotywa EU07': Karta(
        'eu07', 'Kolej', 'Polska', 'Pafawag Wrocław (4E), HCP Poznań (303E)', '1965–1994',
        T('Elektryczna lokomotywa uniwersalna 4E, zwana Siódemką, jako zestaw: pudło z trzech barwnych pierścieni nasuwanych na czarne '
        'wnętrze, dach, pantografy, lampy i wózki.'),
        (15915, 3038, 4343), (160, 120, 87, 45, 32), 87,
        (T('Wikipedia, „PKP class EU07”: długość 15 915, szerokość 3038, wysokość 4343, średnica koła 1250 mm, '
         'układ osi Bo′Bo′, 483 sztuki w latach 1965–1994'),
         T('Wikipedia, „PKP class EU06”: baza wózka 3050 mm'),
         T('zdjęcia z Wikimedia Commons: bok „Stiopa-EU07-173.jpg”, skos „EU07-305 (38404663354).jpg”, przód „EU07 005 Slupsk.jpg”; '
         'zarys przeliczono na milimetry (tabela w wierne/eu07_wymiary.py)'), _NEM),
        T('Podział boku jest ze zdjęcia, a wysokości i zwężenie kabin ze zdjęcia skośnego, z dokładnością około 5 cm oryginału. '
        'Rozstaw czopów skrętu 8500 mm jest przyjęty, a oba boki są jednakowe. Pantografy są złożone, wózki mają uproszczone '
        'ostojnice, a przewodów, wycieraczek i napisów nie ma.'), 1435.0, 1250.0, True),
    'Parowóz Ol49': Karta(
        'ol49', 'Kolej', 'Polska', 'Fablok Chrzanów', '1951–1954',
        T('Parowóz osobowy 1-3-1 z tendrem 25D49 jako zestaw w barwach muzealnych: dymnica z odchylnicami, kocioł, budka z dachem '
        'i czarnymi szybami, cylindry, koła ze szprychami, wiązary, korbowody i tender na dwóch wózkach.'),
        (20675, 3000, 4548), (87, 45, 32), 87,
        (T('parowozy.pl, „Lokomotywy parowe Ol49”: długość z tendrem 20 675 mm, wysokość 4548 mm, koła napędne 1750 mm, '
         'toczne 850 mm'),
         T('starejuchy.pl, „Dane techniczne Ol49-29”: długość samego parowozu 12 840 mm, odstęp osi skrajnych 10 250 mm, '
         'układ osi 1-3-1'),
         T('loco-info.com, „Polish State Railways Ol49”: wymiar 4,00 m, przyjęty tu jako rozstaw skrajnych osi wiązanych'),
         T('Parowozownia Wolsztyn, dokumentacja systemu utrzymania lokomotyw parowych: odległość osi skrajnych tendra '
         '5700 / 5280 mm'),
         T('Wikipedia, „PKP class Ol49”: skok tłoka 630 mm, 116 sztuk w latach 1951–1954'),
         T('zdjęcia z Wikimedia Commons: bok „Ol49 PKP 2-6-2 August 1976.jpg” i skos „Ol49-21 Warsaw.jpg”; zarys przeliczono na '
         'milimetry (tabela w wierne/ol49_wymiary.py)')),
        T('Model wystawowy: wiązary są przyklejone do kół, więc koła wiązane się nie obracają. Zarys boczny jest ze zdjęcia, '
        'a szerokości, tył tendra i zasobnik na węgiel są przyjęte. Z mechanizmu parowego są tylko wiązary, korbowody i belka '
        'stawidła; pomp, przewodów, drabinki i armatury nie ma. W skalach N i TT wózki tendra są za małe na czop z wkrętem, '
        'dlatego model zaczyna się od H0.'), 1435.0, 1750.0),
    'Syrena 105': Karta(
        'syrena', 'Samochody', 'Polska', 'FSO Warszawa, FSM Bielsko-Biała', '1972–1983',
        T('Dwudrzwiowy sedan z silnikiem dwusuwowym jako zestaw: skorupa nadwozia, czarny blok szyb wsuwany w okna, podwozie, '
        'felgi, opony z TPU, reflektory, krata, lampy i zderzaki osobno, więc niczego nie trzeba malować.'),
        (4040, 1560, 1515), (43, 24, 18, 12, 10), 24,
        (T('Muzeum Inżynierii i Techniki w Krakowie, karta obiektu „Samochód osobowy Syrena 105”: 4040 × 1560 × 1515 mm'),
         T('abc.se/~m9805/eastcars: rozstaw osi 2300, rozstaw kół 1200/1240, prześwit 205 mm, opony 5,60-15'),
         T('zdjęcia z Wikimedia Commons: profil „Syrena-105L-1980-h.jpg” i tył „Syrena-105L-1980-d-unreg.jpg” oraz przód '
         '„FSM Syrena 105 MnW 02.jpg”; zarys przeliczono na milimetry (tabela w wierne/syrena_wymiary.py)')),
        T('Zarys boczny jest ze zdjęcia, szerokości ze zdjęć z przodu i z tyłu w przybliżeniu. Wnętrza nie ma: przez okna widać '
        'czarny blok. Pominięto wycieraczki, lusterka i tablice, a listwy boczne są rowkami. Koła stoją prosto.'), 0.0, 640.0),
    'Polski Fiat 126p': Karta(
        'fiat126', 'Samochody', 'Polska', 'FSM Bielsko-Biała i Tychy', '1973–1984',
        T('Maluch jako zestaw: dwubryłowe nadwozie z pochyłym tyłem, czarny blok szyb wsuwany w okna, podwozie, felgi, opony '
        'z TPU, prostokątne reflektory w czarnych ramkach, lampy i zderzaki osobno.'),
        (3054, 1377, 1335), (43, 24, 18, 12, 10), 24,
        (T('Muzeum Inżynierii i Techniki w Krakowie, karta obiektu „Samochód osobowy Polski Fiat 126p”: '
         '3054 × 1377 × 1335 mm'),
         T('FIA, karta homologacyjna nr 5188 „Polski Fiat 126P – 650”: długość 3054, szerokość 1377, rozstaw osi 1840, '
         'zwisy 529 i 685 mm'),
         T('encycarpedia.com: rozstaw kół 1134/1169 mm; webshop.fiat500126.com: opony 135 SR 12'),
         T('Wikimedia Commons: rysunek profilu „Fiat 126 p.svg” i zdjęcie przodu „Polski Fiat 126p at the Muzeum Inżynierii '
         'Miejskiej in Kraków (3).JPG”; zarys przeliczono na milimetry (tabela w wierne/fiat126_wymiary.py)')),
        T('Zarys boczny jest z rysunku, szerokości ze zdjęcia z przodu w przybliżeniu. Wnętrza nie ma: przez okna widać czarny '
        'blok. Pominięto wycieraczki, lusterka, tablice i boczne kierunkowskazy.'), 0.0, 520.0),
    'Motocykl Sokół 600': Karta(
        'sokol', 'Motocykle', 'Polska', 'Państwowe Zakłady Inżynierii, Warszawa', '1935–1939',
        T('Turystyczny Sokół 600 RT M211 jako zestaw: rama z rur, widelec trapezowy ze sprężyną, pochylony cylinder dolnozaworowy, '
        'pokrywa napędu, skrzynia biegów, zbiornik z barwnymi polami, siodła, koła ze szprychami i osobnymi oponami z TPU.'),
        # Długość i wysokość na podstawce, z ogonem tłumika i kierownicą jak na zdjęciu wzorcowym.
        (2188, 780, 1038), (16, 12, 10, 8, 6), 12,
        (T('cybermotorcycle.com, „Sokol 600 RT M 211”: 2160 × 780 × 1000 mm, rozstaw osi 1430 mm, 146 kg, '
         'rama podwójna zamknięta, widelec trapezowy, sztywny tył'),
         T('zdjęcie z Wikimedia Commons „Sokół 600 MnW 01.jpg”: z zarysów kół wyznaczono położenie aparatu, a punkty przeliczono '
         'na milimetry (tabela w wierne/sokol_wymiary.py)'),
         T('cztery zdjęcia od autora dodatku z lewej strony, przeliczone tak samo: cylinder, pokrywa napędu, zbiornik, siodła i błotniki')),
        T('Prawa strona jest z jednego zdjęcia, lewa z czterech, a szerokości oszacowano z ujęć skośnych. Szprychy każdej połowy koła '
        'leżą w jednej płaszczyźnie przy rancie obręczy. Pominięto linki, dźwignie, przewody i łańcuch.'), 0.0, 683.0),
    'Motocykl WFM M06': Karta(
        'wfm', 'Motocykle', 'Polska', 'Warszawska Fabryka Motocykli', '1954–1966',
        T('Popularny motocykl klasy 125 cm³ jako zestaw do sklejania: rama z rur, silnik, zbiornik, kanapa, skrzynki, widelec '
        'teleskopowy, wahacz z amortyzatorami, koła ze szprychami i osobnymi oponami z TPU.'),
        # Długość z bagażnikiem i wysokość na podstawce centralnej z wysuniętym zawieszeniem, jak na zdjęciu wzorcowym.
        (2172, 670, 1056), (16, 12, 10, 8, 6), 12,
        (T('cybermotorcycle.com, „WFM M06 125cc”: rozstaw osi 1300 mm, 2020 × 670 × 980 mm (bez bagażnika, na kołach), '
         'siodło 750 mm, prześwit 160 mm, opony 3,00-19, obręcze 1,7 × 19" z 36 szprychami, bęben 125 mm, '
         'zębatki 12 i 41 zębów'),
         T('zdjęcie motocykla z profilu przeliczone na milimetry odwzorowaniem rzutowym: punkty wzorcowe na oponach '
         'i obręczach, błąd średni 8 mm, największy 17 mm (tabela w wierne/wfm_wymiary.py)'),
         T('dwa dalsze zdjęcia od autora dodatku, z lewej i z prawej: lewa pokrywa silnika, puszka filtra, skrzynki i proporcje cylindra')),
        T('Wymiary części spoza danych fabrycznych zdjęto z trzech zdjęć, a szerokości oszacowano z ujęcia skośnego. Motocykl stoi na podstawce, więc teleskopy są wysunięte i rozstaw osi wynosi 1360 zamiast 1300 mm. '
        'Szprychy każdej połowy koła leżą w jednej płaszczyźnie przy rancie obręczy. Pominięto łańcuch, linki, dźwignie, '
        'sygnał i licznik. Poniżej 1:16 rury '
        'i szprychy byłyby grubsze niż w skali.'), 0.0, 635.0),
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
