"""Kontrolki z podpowiedzią, wspólne dla panelu i okien pomocniczych."""
from PySide import QtCore, QtWidgets
from .podpowiedzi import PODPOWIEDZI

from ..jezyk import jezyk, klasa_listy

__all__ = ['opisz', 'Liczba', 'Lista', 'przycisk', 'pole_wyboru']


def opisz(kontrolka, klucz):
    """Nazwa i podpowiedź; brak wpisu w PODPOWIEDZI ma być widoczny od razu."""
    kontrolka.setObjectName(klucz)
    kontrolka.setToolTip(PODPOWIEDZI[klucz])
    kontrolka.setAccessibleDescription(PODPOWIEDZI[klucz])
    return kontrolka


class Liczba(QtWidgets.QDoubleSpinBox):
    """Pole liczbowe, którego nie przestawia przypadkowe przewinięcie panelu."""

    def __init__(self, klucz, od, do, wartosc, jednostka=' mm', miejsca=1, krok=1.0):
        super().__init__()
        # Znak dziesiętny według języka dodatku, nie FreeCAD, jak w reszcie panelu.
        self.setLocale(QtCore.QLocale('en_US' if jezyk() == 'en' else 'pl_PL'))
        self.setRange(od, do)
        self.setDecimals(miejsca)
        self.setSingleStep(krok)
        self.setSuffix(jednostka)
        self.setValue(wartosc)
        self.setFocusPolicy(QtCore.Qt.StrongFocus)
        opisz(self, klucz)

    def wheelEvent(self, zdarzenie):
        if self.hasFocus():
            super().wheelEvent(zdarzenie)
        else:
            zdarzenie.ignore()


class Lista(klasa_listy()):
    def __init__(self, klucz, pozycje):
        super().__init__()
        self.addItems(pozycje)
        self.setFocusPolicy(QtCore.Qt.StrongFocus)
        self.setSizeAdjustPolicy(QtWidgets.QComboBox.AdjustToMinimumContentsLengthWithIcon)
        self.setMinimumContentsLength(12)
        opisz(self, klucz)

    def wheelEvent(self, zdarzenie):
        zdarzenie.ignore()


def przycisk(klucz, tekst, akcja, przelacznik=False):
    p = opisz(QtWidgets.QPushButton(tekst), klucz)
    p.setCheckable(przelacznik)
    p.clicked.connect(akcja)
    return p


def pole_wyboru(klucz, tekst, zaznaczone):
    p = opisz(QtWidgets.QCheckBox(tekst), klucz)
    p.setChecked(zaznaczone)
    return p
