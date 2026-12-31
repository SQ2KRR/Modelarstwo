"""Polecenia w menu Modelarstwo."""
import FreeCADGui as Gui
from ..jezyk import T

__all__ = ['POLECENIA', 'rejestruj']


class _Polecenie:
    """Pozycja menu wywołująca funkcję panelu."""

    def __init__(self, tekst, opis, akcja):
        self.tekst, self.opis, self.akcja = tekst, opis, akcja

    def GetResources(self):
        return {'MenuText': self.tekst, 'ToolTip': self.opis}

    def IsActive(self):
        return True

    def Activated(self):
        from .panel import pokaz
        self.akcja(pokaz())


POLECENIA = {
    'Modelarstwo_Otworz': _Polecenie(T('Pokaż panel'), T('Otwiera panel Modelarstwa po prawej stronie.'), lambda p: None),
    'Modelarstwo_Probnik': _Polecenie(T('Próbnik luzu'), T('Płytka z otworami o różnym luzie do sprawdzenia drukarki.'),
                                      lambda p: p.dodaj_probnik()),
    'Modelarstwo_Raport': _Polecenie(T('Masa i czas druku'), T('Szacuje masę i czas druku otwartego modelu.'),
                                     lambda p: p.pokaz_raport()),
    'Modelarstwo_Obliczenia': _Polecenie(T('Obliczenia RC'), T('Prędkość, skręt kół, ciąg do masy, miejsce na podzespół.'),
                                         lambda p: p.pokaz_obliczenia()),
}


def rejestruj():
    for nazwa, polecenie in POLECENIA.items():
        Gui.addCommand(nazwa, polecenie)
