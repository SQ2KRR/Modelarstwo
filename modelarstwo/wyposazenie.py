"""Wyposażenie modeli latających: wymiary i masy do zaprojektowania miejsca i wyważenia.

Dane są typowe dla klasy podzespołu, a nie dla konkretnej sztuki. Przed drukiem
zmierz i zważ własne części. Źródła: karty silników A2212 1000KV (16×19 mm, M3,
48–52 g, do około 800 g ciągu ze śmigłem 10×4,5 na 3S), D2205 (28 g) i SunnySky X2216
(68–72 g, Ø27,7×34 mm, regulator 40 A) oraz pakietów 3S 3300 mAh (252–297 g, 131–137 mm).
"""
from dataclasses import dataclass

__all__ = ['Element', 'Naped', 'NAPEDY', 'SMIGLO_G', 'Serwo', 'SERWO', 'SERWO_CIENKIE', 'ODBIORNIK', 'MAGNES']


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
    pod_uszami: float
    nad_uszami: float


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
    'mt2204_2s': Naped(Element('MT2204 2300KV', (27.9, 27.9, 32.2), 28.5), (16., 19.), 3.2,
                       'Śmigło 6×3', 152.4, 240., 51.2,
                       Element('ESC 20 A z BEC 5 V (sprawdź BEC)', (40., 25., 10.), 25.),
                       Element('LiPo 2S 1000 mAh (gabaryt przykładowy)', (75., 35., 15.), 65.), 8.,
                       'Dane katalogowe MT2204: 240 g przy 8 V, 6,4 A. Otwory płyty założono dla mocowania bez krzyżaka. Zmierz rozstaw, głębokość gwintu i ciąg własnego zestawu.'),
    'mt2204_3s': Naped(Element('MT2204 2300KV', (27.9, 27.9, 32.2), 28.5), (16., 19.), 3.2,
                       'Śmigło 6×3', 152.4, 440., 138.,
                       Element('ESC 20 A z BEC 5 V (sprawdź BEC)', (40., 25., 10.), 25.),
                       Element('LiPo 3S 1000 mAh (gabaryt przykładowy)', (75., 35., 25.), 89.), 8.,
                       'Dane katalogowe MT2204: 440 g przy 12 V, 11,5 A. Otwory płyty założono dla mocowania bez krzyżaka. Zmierz rozstaw, głębokość gwintu, prąd i ciąg własnego zestawu.'),
}

ETYKIETY_NAPEDOW = {'auto': 'Automatycznie', 'maly': '2205–2206 / 500 g (szacunek)',
                    'sredni': '2212 / 750 g (szacunek)', 'duzy': '2216 / 1000 g (szacunek)',
                    'mt2204_2s': 'MT2204 2300KV / 2S / 240 g',
                    'mt2204_3s': 'MT2204 2300KV / 3S / 440 g'}

