"""Wyposażenie modeli latających: wymiary i masy do zaprojektowania miejsca i wyważenia.

Dane są typowe dla klasy podzespołu, a nie dla konkretnej sztuki. Przed drukiem
zmierz i zważ własne części. Źródła: karty silników A2212 1000KV (16×19 mm, M3,
48–52 g, do około 800 g ciągu ze śmigłem 10×4,5 na 3S), D2205 (28 g) i SunnySky X2216
(68–72 g, Ø27,7×34 mm, regulator 40 A) oraz pakietów 3S 3300 mAh (252–297 g, 131–137 mm).

Od wersji 3.0 obok klas podzespołów są konkretne, nazwane części z kart sprzedawców
(SERWA, ODBIORNIKI, AKUMULATORY) i wymiary własne użytkownika. Komplet zbiera wybór
dla jednego modelu; generatory biorą wymiary z niego, a nie ze stałych modułu.
"""
from dataclasses import dataclass, replace
from .jezyk import T

__all__ = ['Element', 'Naped', 'NAPEDY', 'SMIGLO_G', 'Serwo', 'SERWO', 'SERWO_CIENKIE', 'ODBIORNIK', 'MAGNES',
           'SERWA', 'ODBIORNIKI', 'AKUMULATORY', 'ETYKIETY', 'ZRODLA_CZESCI', 'Komplet', 'WLASNE',
           'naped_wlasny', 'serwo_wlasne', 'element_wlasny']


@dataclass(frozen=True)
class Element:
    nazwa: str
    wymiary: tuple           # długość, szerokość, wysokość w mm
    masa_g: float


SMIGLO_G = 20.0              # razem z piastą


@dataclass(frozen=True)
class Naped:
    """Silnik, śmigło, regulator i akumulator, które do siebie pasują."""
    silnik: Element
    rozstaw: tuple           # rozstaw dwóch par otworów, mm
    sruba: float
    smiglo: str
    smiglo_mm: float
    ciag_g: float
    moc_w: float
    regulator: Element
    akumulator: Element

    masa_smigla_g: float = SMIGLO_G
    uwaga: str = ""

    @property
    def masa_g(self):
        return self.masa_smigla_g + self.silnik.masa_g + self.regulator.masa_g + self.akumulator.masa_g

    def udzwignie(self, masa_g):
        """Ciąg co najmniej 0,6 ciężaru: tyle potrzeba do startu z ręki i spokojnego wznoszenia."""
        return self.ciag_g >= 0.6 * masa_g


@dataclass(frozen=True)
class Serwo(Element):
    """Wysokości liczone od dna obudowy, w mm."""
    uszy: float              # długość razem z uszami
    pod_uszami: float        # dno – spód uszu
    nad_uszami: float        # dno – wierzch uszu


SERWO = Serwo('Serwo 9 g (SG90 lub podobne)', (23.0, 12.2, 27.0), 9.0, 32.5, 16.0, 18.5)
# Smukłe skrzydło szybowca nie pomieści serwa o grubości 12 mm.
SERWO_CIENKIE = Serwo('Serwo skrzydłowe o grubości 8 mm, bez uszu, około 8 g', (23.5, 8.0, 21.0), 8.0, 23.5, 11.0, 13.0)
ODBIORNIK = Element('Odbiornik RC, co najmniej 4 kanały', (40.0, 20.0, 10.0), 10.0)
MAGNES = Element('Magnes neodymowy Ø6×2 mm', (6.0, 6.0, 2.0), 0.4)

# Warianty ręczne nie zmieniają doboru automatycznego starszych projektów.
AUTO_NAPEDY = ('maly', 'sredni', 'duzy')
NAPEDY = {
    'maly': Naped(Element('Silnik bezszczotkowy 2205–2206, 2300KV', (28.0, 28.0, 18.0), 30.0), (16.0, 19.0), 3.2,
                  'Śmigło 6×4', 152.0, 500.0, 120.0,
                  Element('Regulator ESC 20 A z BEC 5 V', (40.0, 25.0, 10.0), 25.0),
                  Element('Akumulator LiPo 2S 1000 mAh', (75.0, 35.0, 15.0), 65.0)),
    'sredni': Naped(Element('Silnik bezszczotkowy 2212, 1000KV', (28.0, 28.0, 30.0), 52.0), (16.0, 19.0), 3.2,
                    'Śmigło 10×4,5', 254.0, 750.0, 150.0,
                    Element('Regulator ESC 30 A z BEC 5 V', (45.0, 26.0, 12.0), 35.0),
                    Element('Akumulator LiPo 3S 2200 mAh', (105.0, 35.0, 25.0), 180.0)),
    'duzy': Naped(Element('Silnik bezszczotkowy 2216, 880–950KV', (28.0, 28.0, 34.0), 69.0), (16.0, 19.0), 3.2,
                  'Śmigło 11×4,7', 279.0, 1000.0, 200.0,
                  Element('Regulator ESC 40 A z BEC 5 V', (55.0, 28.0, 14.0), 45.0),
                  Element('Akumulator LiPo 3S 3300 mAh', (136.0, 43.0, 23.0), 260.0)),
    # Zestaw do spokojnego modelu 1–1,3 m: duże, wolne śmigło daje ciąg przy małym prądzie.
    'bl2215_3s': Naped(Element('Silnik bezszczotkowy BL2215/25, 950KV', (28.0, 28.0, 32.0), 59.0), (16.0, 19.0), 3.2,
                       'Śmigło 11×5,5', 279.0, 1015.0, 155.0,
                       Element('Regulator ESC 30 A z BEC 5 V', (45.0, 26.0, 12.0), 35.0),
                       Element('Akumulator LiPo 3S 2200 mAh', (105.0, 35.0, 24.0), 178.0), SMIGLO_G,
                       T('Dane sprzedawcy BL2215/25: 1015 g przy 14 A ze śmigłem 11×5,5 na 3S. Zmierz rozstaw otworów, prąd i ciąg własnego zestawu.')),
    'mt2204_2s': Naped(Element('MT2204 2300KV', (27.9, 27.9, 32.2), 28.5), (16., 19.), 3.2,
                       'Śmigło 6×3', 152.4, 240., 51.2,
                       Element('ESC 20 A z BEC 5 V (sprawdź BEC)', (40., 25., 10.), 25.),
                       Element('LiPo 2S 1000 mAh (gabaryt przykładowy)', (75., 35., 15.), 65.), 8.,
                       T('Dane katalogowe MT2204: 240 g przy 8 V, 6,4 A. Otwory płyty założono dla mocowania bez krzyżaka. Zmierz rozstaw, głębokość gwintu i ciąg własnego zestawu.')),
    'mt2204_3s': Naped(Element('MT2204 2300KV', (27.9, 27.9, 32.2), 28.5), (16., 19.), 3.2,
                       'Śmigło 6×3', 152.4, 440., 138.,
                       Element('ESC 20 A z BEC 5 V (sprawdź BEC)', (40., 25., 10.), 25.),
                       Element('LiPo 3S 1000 mAh (gabaryt przykładowy)', (75., 35., 25.), 89.), 8.,
                       T('Dane katalogowe MT2204: 440 g przy 12 V, 11,5 A. Otwory płyty założono dla mocowania bez krzyżaka. Zmierz rozstaw, głębokość gwintu, prąd i ciąg własnego zestawu.')),
}

ETYKIETY_NAPEDOW = {'auto': 'Automatycznie', 'maly': '2205–2206 / 500 g (szacunek)',
                    'sredni': '2212 / 750 g (szacunek)', 'duzy': '2216 / 1000 g (szacunek)',
                    'mt2204_2s': 'MT2204 2300KV / 2S / 240 g',
                    'mt2204_3s': 'MT2204 2300KV / 3S / 440 g',
                    'bl2215_3s': 'BL2215 950KV / 3S / 1015 g',
                    'wlasny': 'Własny silnik (wymiary w oknie wyposażenia)'}

WLASNE = 'wlasny'

# Klucz → część. Wymiary z kart sprzedawców; sztuki z różnych partii różnią się o dziesiąte
# części milimetra i o gramy, dlatego gniazda mają luz, a wyważenie robi się na gotowym modelu.
SERWA = {
    'sg90': SERWO,
    # Uszy przyjęte jak w SG90, bo oba serwa wchodzą w te same gniazda; zmierz własną sztukę.
    'mg90s': Serwo('Serwo MG90S z metalową przekładnią', (22.8, 12.2, 28.5), 13.4, 32.5, 16.0, 18.5),
    'cienkie': SERWO_CIENKIE,
}
ODBIORNIKI = {
    'typowy': ODBIORNIK,
    'fs_ia6b': Element('Odbiornik FlySky FS-iA6B, 6 kanałów', (47.0, 26.2, 15.0), 14.9),
    'er4': Element('Odbiornik RadioMaster ER4 ELRS, 4 kanały PWM', (30.0, 15.0, 5.0), 3.0),
}
AKUMULATORY = {
    '2s1000': Element('Akumulator LiPo 2S 1000 mAh', (75.0, 35.0, 15.0), 65.0),
    '3s1000': Element('Akumulator LiPo 3S 1000 mAh', (75.0, 35.0, 25.0), 89.0),
    '3s2200_krotki': Element('Akumulator LiPo 3S 2200 mAh, krótki', (74.7, 33.5, 25.4), 143.0),
    '3s2200': Element('Akumulator LiPo 3S 2200 mAh', (105.0, 35.0, 24.0), 178.0),
    '3s3300': Element('Akumulator LiPo 3S 3300 mAh', (136.0, 43.0, 23.0), 260.0),
}
ETYKIETY = {
    'serwo': {'sg90': 'SG90, 9 g', 'mg90s': 'MG90S, 13 g', 'cienkie': 'Skrzydłowe 8 mm', WLASNE: 'Własne wymiary'},
    'odbiornik': {'typowy': 'Typowy 40×20×10 mm', 'fs_ia6b': 'FlySky FS-iA6B', 'er4': 'RadioMaster ER4',
                  WLASNE: 'Własne wymiary'},
    'akumulator': {'z_napedu': 'Z zestawu napędowego', '2s1000': '2S 1000 mAh', '3s1000': '3S 1000 mAh',
                   '3s2200_krotki': '3S 2200 mAh krótki', '3s2200': '3S 2200 mAh', '3s3300': '3S 3300 mAh',
                   WLASNE: 'Własne wymiary'},
}
ZRODLA_CZESCI = (
    T('SG90 i MG90S: karty Tower Pro (około 23×12,2×29 mm z wypustem wałka, 9 g; 22,8×12,2×28,5 mm, 13,4 g); '
    'korpus SG90 przyjęto 27 mm'),
    T('FS-iA6B: karta FlySky (47×26,2×15 mm, 14,9 g)'),
    T('ER4: karta RadioMaster (30×15×5 mm, 3 g)'),
    T('Pakiety 3S 2200 mAh: karty sprzedawców, 105–107×33–35×23–26 mm, 170–190 g; krótki 74,7×33,5×25,4 mm, 143 g'),
    T('MT2204 2300KV: karta EMAX (Ø27,9×32,2 mm, otwory 16×19 mm M3)'),
    T('BL2215/25 950KV: dane sprzedawcy (59 g, 11×5,5, 1015 g przy 14 A)'),
)


GRUBOSC_USZU = 2.5          # mm; w serwach klasy 9–17 g różni się o dziesiąte części milimetra


def element_wlasny(nazwa, dane):
    """Element z czterech liczb użytkownika: długość, szerokość, wysokość w mm i masa w g."""
    dl, szer, wys, masa = dane
    return Element(f'{nazwa} {dl:g}×{szer:g}×{wys:g} mm (wymiary własne)', (dl, szer, wys), masa)


def serwo_wlasne(dane):
    """Serwo z sześciu liczb: korpus dł., grubość, wys., długość z uszami, dno–uszy, masa."""
    dl, grubosc, wys, uszy, pod_uszami, masa = dane
    if not dl < uszy or not pod_uszami + GRUBOSC_USZU < wys:
        raise ValueError(T('Wymiary serwa nie pasują do siebie: uszy muszą wystawać poza korpus i leżeć poniżej jego wierzchu.'))
    return Serwo(f'Serwo {dl:g}×{grubosc:g}×{wys:g} mm (wymiary własne)', (dl, grubosc, wys), masa,
                 uszy, pod_uszami, pod_uszami + GRUBOSC_USZU)


def naped_wlasny(dane):
    """Napęd z dziewięciu liczb: Ø i długość silnika, masa, dwa rozstawy otworów, śruba, Ø śmigła, ciąg, moc."""
    srednica, dlugosc, masa, rozstaw_1, rozstaw_2, sruba, smiglo_mm, ciag_g, moc_w = dane
    # Regulator i akumulator bierzemy z zestawu katalogowego o najbliższym ciągu,
    # bo to one decydują o prądzie; akumulator można potem wskazać osobno.
    wzor = min((NAPEDY[k] for k in AUTO_NAPEDY), key=lambda n: abs(n.ciag_g - ciag_g))
    return Naped(Element(f'Silnik Ø{srednica:g}×{dlugosc:g} mm (wymiary własne)', (srednica, srednica, dlugosc), masa),
                 (rozstaw_1, rozstaw_2), sruba + 0.2, f'Śmigło Ø{smiglo_mm:.0f} mm zgodne z kartą silnika', smiglo_mm,
                 ciag_g, moc_w, wzor.regulator, wzor.akumulator, SMIGLO_G,
                 T('Silnik o wymiarach własnych: ciąg i moc pochodzą z wpisanych liczb. Sprawdź prąd regulatora i BEC.'))


@dataclass(frozen=True)
class Komplet:
    """Wybrane podzespoły jednego modelu latającego."""
    naped: str = 'auto'
    serwo: Serwo = SERWO
    odbiornik: Element = ODBIORNIK
    akumulator: Element = None       # None: akumulator z zestawu napędowego
    wlasny: Naped = None             # silnik o wymiarach wpisanych przez użytkownika

    def naped_o_kluczu(self, klucz):
        """Zestaw napędowy z akumulatorem wskazanym przez użytkownika."""
        if klucz == WLASNE and self.wlasny is None:
            raise ValueError(T('Wybrano własny silnik, ale nie podano jego wymiarów.'))
        naped = self.wlasny if klucz == WLASNE else NAPEDY[klucz]
        return replace(naped, akumulator=self.akumulator) if self.akumulator else naped

    def kandydaci(self):
        """[(klucz, napęd)] do doboru: jeden wskazany albo wszystkie automatyczne."""
        klucze = AUTO_NAPEDY if self.naped == 'auto' else (self.naped,)
        return [(k, self.naped_o_kluczu(k)) for k in klucze]

    def staly(self, domyslny):
        """Napęd, pod który wierci się płytę silnika, zanim znana jest masa modelu."""
        return self.naped_o_kluczu(domyslny if self.naped == 'auto' else self.naped)

