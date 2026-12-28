"""Parametryczne podzespoły do własnych konstrukcji. Wymaga FreeCAD.

Każdy ma wymiary w panelu właściwości FreeCAD i przelicza się po ich zmianie.
Nazwy klas i właściwości są zapisane w dokumentach użytkowników – nie zmieniaj ich.
"""
from . import geometria, mocowania
from .bryly import walec

__all__ = ['KadlubParametryczny', 'SkrzydloParametryczne', 'KoloParametryczne',
           'PlytaSilnika', 'OprawaLozyska', 'Tacka', 'PODZESPOLY', 'dodaj']

DLUGOSC, CALKOWITA, TEKST = 'App::PropertyLength', 'App::PropertyInteger', 'App::PropertyString'


class _BazaFeature:
    # (nazwa właściwości, typ, wartość początkowa, opis)
    POLA = ()

    def __init__(self, obj):
        obj.Proxy = self
        for nazwa, typ, wartosc, opis in self.POLA:
            obj.addProperty(typ, nazwa, 'Modelarstwo', opis)
            setattr(obj, nazwa, wartosc)

    def bryla(self, *wartosci):
        raise NotImplementedError

    def execute(self, obj):
        wartosci = [getattr(obj, nazwa) for nazwa, *_ in self.POLA]
        obj.Shape = self.bryla(*(getattr(w, 'Value', w) for w in wartosci))

    def dumps(self):
        return self.__class__.__name__

    def loads(self, state):
        pass


class KadlubParametryczny(_BazaFeature):
    POLA = (('Dlugosc', DLUGOSC, 220.0, 'Długość kadłuba (mm)'),
            ('Szerokosc', DLUGOSC, 30.0, 'Maksymalna szerokość (mm)'),
            ('Wysokosc', DLUGOSC, 45.0, 'Maksymalna wysokość (mm)'),
            ('PunktyNaPrzekroj', CALKOWITA, 64, 'Liczba punktów (min 16)'))

    def __init__(self, obj):
        super().__init__(obj)
        obj.addProperty('App::PropertyEnumeration', 'Ksztalt', 'Modelarstwo', 'Kształt przekroju')
        obj.Ksztalt = ['elipsa', 'owal', 'prostokat']
        obj.Ksztalt = 'owal'

    def execute(self, obj):
        obj.Shape = geometria.kadlub(obj.Dlugosc.Value, obj.Szerokosc.Value, obj.Wysokosc.Value,
                                     obj.Ksztalt, n=max(16, int(obj.PunktyNaPrzekroj)))


class SkrzydloParametryczne(_BazaFeature):
    POLA = (('Cieciwa', DLUGOSC, 60.0, 'Cięciwa (mm)'),
            ('Rozpietosc', DLUGOSC, 320.0, 'Rozpiętość (mm)'),
            ('PolozenieZ', DLUGOSC, 0.0, 'Położenie w pionie (mm)'),
            ('Profil', TEKST, '2412', 'Nazwa profilu lub kod NACA 4'))

    def bryla(self, cieciwa, rozpietosc, z, profil):
        return geometria.skrzydlo(cieciwa, rozpietosc, 0, z, profil)


class KoloParametryczne(_BazaFeature):
    POLA = (('SrednicaZewnetrzna', DLUGOSC, 50.0, 'Średnica zewnętrzna (mm)'),
            ('Szerokosc', DLUGOSC, 15.0, 'Szerokość opony (mm)'),
            ('SrednicaOsi', DLUGOSC, 3.0, 'Średnica otworu (mm)'),
            ('Luz', DLUGOSC, 0.15, 'Luz promieniowy (mm)'))

    def bryla(self, srednica, szerokosc, os_, luz):
        if min(srednica, szerokosc, os_) <= 0 or os_ + 2 * luz >= srednica:
            raise ValueError('Wymiary koła muszą być dodatnie, a otwór mniejszy od koła.')
        return walec(srednica / 2, szerokosc, 0, 0, 0).cut(walec(os_ / 2 + luz, szerokosc, 0, 0, 0))


class PlytaSilnika(_BazaFeature):
    POLA = (('DlugoscX', DLUGOSC, 40.0, 'Wymiar płyty w osi X (mm)'),
            ('DlugoscY', DLUGOSC, 40.0, 'Wymiar płyty w osi Y (mm)'),
            ('Grubosc', DLUGOSC, 4.0, 'Grubość płyty (mm)'),
            ('RozstawX', DLUGOSC, 19.0, 'Rozstaw śrub w osi X (mm)'),
            ('RozstawY', DLUGOSC, 19.0, 'Rozstaw śrub w osi Y (mm)'),
            ('SrednicaOtworow', DLUGOSC, 3.2, 'Średnica otworów na śruby (mm)'),
            ('OtworCentralny', DLUGOSC, 10.0, 'Średnica otworu na wał (mm)'))

    def bryla(self, *w):
        return mocowania.plyta_silnika(*w)


class OprawaLozyska(_BazaFeature):
    POLA = (('SrednicaLozyska', DLUGOSC, 16.0, 'Średnica zewnętrzna łożyska (mm)'),
            ('Szerokosc', DLUGOSC, 5.0, 'Szerokość łożyska (mm)'),
            ('Luz', DLUGOSC, 0.15, 'Luz promieniowy (mm)'),
            ('Scianka', DLUGOSC, 2.0, 'Grubość ścianki (mm)'))

    def bryla(self, *w):
        return mocowania.oprawa_lozyska(*w)


class Tacka(_BazaFeature):
    POLA = (('Dlugosc', DLUGOSC, 40.0, 'Długość podzespołu (mm)'),
            ('Szerokosc', DLUGOSC, 22.0, 'Szerokość podzespołu (mm)'),
            ('Wysokosc', DLUGOSC, 10.0, 'Wysokość boków (mm)'),
            ('Luz', DLUGOSC, 0.3, 'Luz na stronę (mm)'),
            ('Scianka', DLUGOSC, 2.0, 'Grubość ścianki (mm)'))

    def bryla(self, *w):
        return mocowania.tacka(*w)


# Klucz jest częścią nazwy polecenia i podpowiedzi: (etykieta, klasa).
PODZESPOLY = {
    'kadlub': ('Kadłub', KadlubParametryczny),
    'skrzydlo': ('Skrzydło', SkrzydloParametryczne),
    'kolo': ('Koło', KoloParametryczne),
    'plyta': ('Płyta silnika', PlytaSilnika),
    'oprawa': ('Oprawa łożyska', OprawaLozyska),
    'tacka': ('Tacka na elektronikę', Tacka),
}


def dodaj(doc, klucz):
    """Wstawia podzespół do dokumentu i zwraca jego obiekt."""
    etykieta, klasa = PODZESPOLY[klucz]
    obj = doc.addObject('Part::FeaturePython', klasa.__name__)
    klasa(obj)
    obj.Label = etykieta
    doc.recompute()
    return obj
