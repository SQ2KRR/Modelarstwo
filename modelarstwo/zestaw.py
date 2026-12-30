"""Zestaw do złożenia: części drukowane, elementy kupowane i kolejność montażu.

Moduł przechowuje dane, więc nie zależy od FreeCAD – bryły są tu tylko gośćmi.
"""
from dataclasses import dataclass, field

from .jezyk import przecinek

__all__ = ['Czesc', 'Kupne', 'Krok', 'Zestaw', 'liczba', 'liczba_j']


def liczba(x):
    """Zapis po polsku: przecinek i bez zbędnych zer."""
    return f'{x:.2f}'.rstrip('0').rstrip('.').replace('.', ',')


def liczba_j(x):
    """Liczba w zdaniu, ze znakiem dziesiętnym bieżącego języka. Nazwy części biorą `liczba`, bo są danymi."""
    return przecinek(liczba(x).replace(',', '.'))


@dataclass
class Czesc:
    """Jedna drukowana część w położeniu, które zajmuje w gotowym modelu."""
    nazwa: str
    ksztalt: object
    # Części tego samego rodzaju są identyczne i dostają jeden plik do druku.
    rodzaj: str = ''
    kolor: tuple = (0.62, 0.65, 0.70)
    # Dokąd odsunąć część w widoku rozłożonym; zarazem kierunek demontażu.
    rozsun: tuple = (0.0, 0.0, 0.0)
    # Oś → przedziały zajęte przez gniazda, których nie wolno przeciąć.
    strefy: dict = field(default_factory=dict)
    # Cięcia (oś, położenie) potrzebne do druku bez podpór, a nie z braku miejsca.
    ciecia: tuple = ()
    # Oś, która w druku musi stać pionowo; None = dowolnie. Skrzydło z jedną ścianką wychodzi
    # gładkie tylko na stojąco, a płaski statecznik tylko na leżąco.
    pion: int = None
    # Klucz ustawień druku z raport.DRUK; modele latające mieszają lekkie i mocne części.
    druk: str = 'zwykly'
    # Część, do której ta jest już przyczepiona, gdy tamta wchodzi na miejsce (lotka i skrzydło).
    przy: str = ''

    def __post_init__(self):
        self.rodzaj = self.rodzaj or self.nazwa


@dataclass
class Kupne:
    """Element, którego się nie drukuje: pręt, wkręt, silnik. Bez kształtu trafia tylko na listę."""
    nazwa: str
    ilosc: int = 1
    uwaga: str = ''
    ksztalt: object = None
    rozsun: tuple = (0.0, 0.0, 0.0)
    # Część, z którą element wchodzi na miejsce – w tym kroku pokazuje go instrukcja.
    przy: str = ''
    # Masa sztuki w gramach; 0 = bez znaczenia dla wyważenia.
    masa_g: float = 0.0
    x_masy: float = None  # środek masy elementu bez bryły, mm


@dataclass
class Krok:
    """Jeden krok montażu: co dokładamy i jak."""
    czesci: tuple
    opis: str


@dataclass
class Zestaw:
    czesci: list = field(default_factory=list)
    kupne: list = field(default_factory=list)
    kroki: list = field(default_factory=list)
    # Co program sam poprawił lub czego nie dało się zrobić – do pokazania użytkownikowi.
    uwagi: list = field(default_factory=list)
    # Obliczenia modelu latającego jako zwykłe dane (zob. analiza.py); None w wystawowym.
    lot: dict = None
    # Nazwa karty oryginału (wierne/karty.py), gdy model odtwarza konkretną konstrukcję.
    karta: str = ''

    def dodaj(self, nazwa, ksztalt, **opcje):
        czesc = Czesc(nazwa, ksztalt, **opcje)
        self.czesci.append(czesc)
        return czesc

    def krok(self, czesci, opis):
        self.kroki.append(Krok(tuple(czesci), opis))

    def pary(self):
        """Lista (nazwa, bryła) dla modułów, którym więcej nie potrzeba."""
        return [(c.nazwa, c.ksztalt) for c in self.czesci]

    def rodzaje(self):
        """Rodzaj → części tego rodzaju, w kolejności dodania."""
        wynik = {}
        for c in self.czesci:
            wynik.setdefault(c.rodzaj, []).append(c)
        return wynik
