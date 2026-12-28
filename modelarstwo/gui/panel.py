"""Panel Modelarstwa po prawej stronie okna FreeCAD."""
from pathlib import Path

import FreeCAD as App
import FreeCADGui as Gui
from PySide import QtCore, QtGui, QtWidgets

from .. import __version__, dokument, katalog
from ..analiza import wyniki
from ..eksport import FORMATY, eksportuj, nazwa_pliku
from ..feature_modelarstwo import PODZESPOLY, dodaj
from ..instrukcja_lotu import wartosc
from ..kolizje import sprawdz_kolizje
from ..probnik import opis_probnika, probnik_luzu
from ..projekt import Projekt
from ..zestaw import liczba
from . import styl
from .podpowiedzi import PODPOWIEDZI

__all__ = ['Panel', 'pokaz', 'ukryj']

PODGLAD = Path(__file__).resolve().parent.parent / 'zasoby' / 'podglad'
WLASNA = 'Własna'
WYSTAWOWY, LATAJACY = 'Wystawowy', 'Latający RC (prototyp)'
# Zakres suwaka długości w mm: (wystawowy, latający).
ZAKRES_SUWAKA = ((60, 600), (400, 1200))


def _pamiec():
    return App.ParamGet('User parameter:BaseApp/Preferences/Mod/Modelarstwo')


def _opisz(kontrolka, klucz):
    """Nazwa i podpowiedź; brak wpisu w PODPOWIEDZI ma być widoczny od razu."""
    kontrolka.setObjectName(klucz)
    kontrolka.setToolTip(PODPOWIEDZI[klucz])
    kontrolka.setAccessibleDescription(PODPOWIEDZI[klucz])
    return kontrolka


class _Liczba(QtWidgets.QDoubleSpinBox):
    """Pole liczbowe, którego nie przestawia przypadkowe przewinięcie panelu."""

    def __init__(self, klucz, od, do, wartosc, jednostka=' mm', miejsca=1, krok=1.0):
        super().__init__()
        # Przecinek dziesiętny niezależnie od języka FreeCAD, jak w reszcie panelu.
        self.setLocale(QtCore.QLocale('pl_PL'))
        self.setRange(od, do)
        self.setDecimals(miejsca)
        self.setSingleStep(krok)
        self.setSuffix(jednostka)
        self.setValue(wartosc)
        self.setFocusPolicy(QtCore.Qt.StrongFocus)
        _opisz(self, klucz)

    def wheelEvent(self, zdarzenie):
        if self.hasFocus():
            super().wheelEvent(zdarzenie)
        else:
            zdarzenie.ignore()


class _Lista(QtWidgets.QComboBox):
    def __init__(self, klucz, pozycje):
        super().__init__()
        self.addItems(pozycje)
        self.setFocusPolicy(QtCore.Qt.StrongFocus)
        self.setSizeAdjustPolicy(QtWidgets.QComboBox.AdjustToMinimumContentsLengthWithIcon)
        self.setMinimumContentsLength(12)
        _opisz(self, klucz)

    def wheelEvent(self, zdarzenie):
        zdarzenie.ignore()


def _przycisk(klucz, tekst, akcja, przelacznik=False):
    p = _opisz(QtWidgets.QPushButton(tekst), klucz)
    p.setCheckable(przelacznik)
    p.clicked.connect(akcja)
    return p


def _pole_wyboru(klucz, tekst, zaznaczone):
    p = _opisz(QtWidgets.QCheckBox(tekst), klucz)
    p.setChecked(zaznaczone)
    return p


class Panel(QtWidgets.QDockWidget):
    def __init__(self):
        super().__init__('Modelarstwo', Gui.getMainWindow())
        self.setObjectName('ModelarstwoPanel')
        self.setMinimumWidth(330)
        self._synchronizuje = False
        self._proste = []            # wiersze tylko trybu prostego
        self._zaawansowane = []      # wiersze tylko trybu zaawansowanego
        self._buduj()
        self._podlacz()
        self.setStyleSheet(styl.arkusz(styl.kolory()))
        self._przywroc_ustawienia()
        QtWidgets.QApplication.instance().installEventFilter(self)
        self.odswiez()

    # --- budowa okna --------------------------------------------------------

    def _buduj(self):
        calosc = QtWidgets.QWidget()
        calosc.setObjectName('zawartosc')
        self.setWidget(calosc)
        uklad = QtWidgets.QVBoxLayout(calosc)
        uklad.setContentsMargins(10, 8, 10, 10)
        uklad.addLayout(self._naglowek())
        self.srodek = QtWidgets.QWidget()
        self.srodek.setObjectName('zawartosc')
        self.wiersze = QtWidgets.QVBoxLayout(self.srodek)
        self.wiersze.setContentsMargins(0, 0, 6, 0)
        for sekcja in (self._sekcja_modelu, self._sekcja_wielkosci, self._sekcja_drukarki,
                       self._sekcja_montazu, self._sekcja_plikow, self._sekcja_narzedzi):
            sekcja()
        self.wiersze.addStretch(1)
        self.przewijanie = QtWidgets.QScrollArea()
        self.przewijanie.setWidgetResizable(True)
        self.przewijanie.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
        self.przewijanie.setWidget(self.srodek)
        uklad.addWidget(self.przewijanie, 1)
        self._stopka(uklad)

    def _naglowek(self):
        wiersz = QtWidgets.QHBoxLayout()
        tytul = QtWidgets.QLabel('Modelarstwo')
        tytul.setObjectName('tytul')
        wersja = QtWidgets.QLabel(__version__)
        wersja.setObjectName('wersja')
        self.prosty = _przycisk('tryb_prosty', 'Prosty', lambda: self.ustaw_tryb(False), True)
        self.zaawansowany = _przycisk('tryb_zaawansowany', 'Zaawansowany', lambda: self.ustaw_tryb(True), True)
        self.dymki = _przycisk('dymki', '?', self._zapamietaj_dymki, True)
        for w in (tytul, wersja):
            wiersz.addWidget(w)
        wiersz.addStretch(1)
        for w in (self.prosty, self.zaawansowany, self.dymki):
            wiersz.addWidget(w)
        return wiersz

    def _wiersz(self, etykieta, kontrolka, tryb=None):
        """tryb: None – zawsze, False – tylko prosty, True – tylko zaawansowany."""
        w = QtWidgets.QWidget()
        u = QtWidgets.QHBoxLayout(w)
        u.setContentsMargins(0, 2, 0, 2)
        if etykieta:
            opis = QtWidgets.QLabel(etykieta)
            opis.setToolTip(kontrolka.toolTip())
            opis.setBuddy(kontrolka)
            u.addWidget(opis, 38)
        u.addWidget(kontrolka, 62)
        self._dolacz(w, tryb)
        return w

    def _dolacz(self, w, tryb):
        self.wiersze.addWidget(w)
        if tryb is not None:
            (self._zaawansowane if tryb else self._proste).append(w)

    def _tytul_sekcji(self, tekst, tryb=None):
        t = QtWidgets.QLabel(tekst)
        t.setProperty('rola', 'sekcja')
        self._dolacz(t, tryb)

    def _sekcja_modelu(self):
        self._tytul_sekcji('1. Model')
        self.kategoria = _Lista('kategoria', [])
        self._wiersz('Kategoria', self.kategoria)
        self.model = _Lista('model', [])
        self._wiersz('Model', self.model)
        self.przeznaczenie = _Lista('przeznaczenie', [WYSTAWOWY, LATAJACY])
        self.wiersz_przeznaczenia = self._wiersz('Przeznaczenie', self.przeznaczenie)
        self.podglad = QtWidgets.QLabel()
        self.podglad.setObjectName('podglad')
        self.podglad.setFixedHeight(150)
        self.podglad.setAlignment(QtCore.Qt.AlignCenter)
        self.wiersze.addWidget(self.podglad)
        self.opis = QtWidgets.QLabel()
        self.opis.setWordWrap(True)
        self.opis.setProperty('rola', 'podpis')
        self.wiersze.addWidget(self.opis)

    def _sekcja_wielkosci(self):
        self._tytul_sekcji('2. Wielkość i wygląd')
        self.dlugosc_prosta = _Liczba('dlugosc_prosta', 60, 1500, 220, krok=10)
        self._wiersz('Długość modelu', self.dlugosc_prosta, False)
        self.suwak = _opisz(QtWidgets.QSlider(QtCore.Qt.Horizontal), 'suwak_dlugosci')
        self.suwak.setRange(*ZAKRES_SUWAKA[0])
        self._wiersz('', self.suwak, False)
        self.wymiary = [_Liczba('dlugosc', 10, 5000, 220), _Liczba('szerokosc', 10, 5000, 320),
                        _Liczba('wysokosc', 10, 5000, 65)]
        for etykieta, w in zip(('Długość', 'Szerokość', 'Wysokość'), self.wymiary):
            self._wiersz(etykieta, w, True)
        self.mnoznik = _Liczba('mnoznik', 0.1, 10, 1, '×', 2, 0.1)
        self._wiersz('Mnożnik', self.mnoznik, True)
        self.gabaryt = QtWidgets.QLabel()
        self.gabaryt.setProperty('rola', 'podpis')
        self.wiersze.addWidget(self.gabaryt)
        self.szczegoly = _pole_wyboru('szczegoly', 'Okna, światła i linie podziału', True)
        self.wiersz_szczegolow = self._wiersz('', self.szczegoly)
        self.lot = _przycisk('obliczenia_lotu', 'Obliczenia lotu', self.pokaz_lot)
        self.wiersz_lotu = self._wiersz('', self.lot)

    def _sekcja_drukarki(self):
        self._tytul_sekcji('3. Drukarka')
        self.drukarka = _Lista('drukarka', list(katalog.DRUKARKI))
        self._wiersz('Drukarka', self.drukarka)
        self.pole = [_Liczba(f'pole_{o}', 30, 1500, 180, miejsca=0) for o in 'xyz']
        for os_, w in zip('XYZ', self.pole):
            self._wiersz(f'Pole {os_}', w, True)
        self.margines = _Liczba('margines', 0, 20, katalog.MARGINES_DOMYSLNY)
        self._wiersz('Margines', self.margines, True)

    def _sekcja_montazu(self):
        self._tytul_sekcji('4. Montaż', True)
        self.os = _Liczba('os', 0.5, 20, 3, krok=0.5)
        self._wiersz('Średnica pręta', self.os, True)
        self.luz = _Liczba('luz', 0, 1, katalog.LUZ_PROMIENIOWY_DOMYSLNY, miejsca=2, krok=0.05)
        self._wiersz('Luz na stronę', self.luz, True)
        self.podzial = _pole_wyboru('podzial', 'Dziel części większe od drukarki', True)
        self.kolki = _pole_wyboru('kolki', 'Kołki ustalające na stykach', True)
        self.rc = _pole_wyboru('rc', 'Kieszeń na wyposażenie RC (szkic)', False)
        for w in (self.podzial, self.kolki, self.rc):
            self._wiersz('', w, True)

    def _sekcja_plikow(self):
        self._tytul_sekcji('5. Pliki', True)
        self.format = _Lista('format', [f.upper() for f in FORMATY])
        self._wiersz('Format', self.format, True)
        self.wersja_projektu = _Liczba('wersja_projektu', 0.1, 99.9, 1.0, '', 1, 0.1)
        self._wiersz('Wersja projektu', self.wersja_projektu, True)
        self.wczytaj = _przycisk('wczytaj', 'Wczytaj z otwartego modelu', self.wczytaj_projekt)
        self._wiersz('', self.wczytaj, True)

    def _sekcja_narzedzi(self):
        self._tytul_sekcji('Własna konstrukcja', True)
        siatka = QtWidgets.QWidget()
        uklad = QtWidgets.QGridLayout(siatka)
        uklad.setContentsMargins(0, 2, 0, 2)
        for i, (klucz, (etykieta, _)) in enumerate(PODZESPOLY.items()):
            uklad.addWidget(_przycisk(f'dodaj_{klucz}', etykieta, lambda *_, k=klucz: self._dodaj_podzespol(k)),
                            i // 2, i % 2)
        self._dolacz(siatka, True)
        self._tytul_sekcji('Narzędzia', True)
        self._wiersz('', _przycisk('probnik', 'Próbnik luzu', self.dodaj_probnik), True)
        self._wiersz('', _przycisk('raport', 'Masa i czas druku', self.pokaz_raport), True)
        self._wiersz('', _przycisk('obliczenia', 'Obliczenia RC', self.pokaz_obliczenia), True)

    def _stopka(self, uklad):
        """Główne przyciski zawsze na wierzchu, niezależnie od przewinięcia."""
        self.stan = QtWidgets.QLabel()
        self.stan.setObjectName('stan')
        self.stan.setWordWrap(True)
        self.stan.setTextInteractionFlags(QtCore.Qt.TextSelectableByMouse)
        uklad.addWidget(self.stan)
        self.zbuduj = _przycisk('zbuduj', 'Zbuduj model', self.zbuduj_nowy)
        self.zmien = _przycisk('zmien', 'Zmień otwarty model', self.zmien_otwarty)
        self.rozloz = _przycisk('rozloz', 'Rozłóż na części', self.przelacz_rozlozenie, True)
        self.zapisz = _przycisk('zapisz', 'Zapisz pliki do druku…', self.zapisz_pliki)
        uklad.addWidget(self.zbuduj)
        para = QtWidgets.QHBoxLayout()
        para.addWidget(self.zmien)
        para.addWidget(self.rozloz)
        uklad.addLayout(para)
        uklad.addWidget(self.zapisz)

    # --- reakcje na zmiany --------------------------------------------------

    def _podlacz(self):
        self.kategoria.currentTextChanged.connect(self._wypelnij_modele)
        self.model.currentTextChanged.connect(self._ustaw_model)
        self.przeznaczenie.currentTextChanged.connect(self._ustaw_wymiary)
        self.drukarka.currentTextChanged.connect(self._ustaw_drukarke)
        self.dlugosc_prosta.valueChanged.connect(self._skaluj)
        self.suwak.valueChanged.connect(lambda x: self.dlugosc_prosta.setValue(x))
        for w in (*self.wymiary, self.mnoznik):
            w.valueChanged.connect(self._pokaz_gabaryt)
        for w in self.pole:
            w.valueChanged.connect(self._wlasne_pole)

    def _przywroc_ustawienia(self):
        p = _pamiec()
        self.margines.setValue(p.GetFloat('Margines', self.margines.value()))
        self.luz.setValue(p.GetFloat('Luz', self.luz.value()))
        self.os.setValue(p.GetFloat('Pret', self.os.value()))
        for w, os_ in zip(self.pole, 'XYZ'):
            w.setValue(p.GetFloat('Pole' + os_, w.value()))
        self.drukarka.setCurrentText(p.GetString('Drukarka', self.drukarka.itemText(0)))
        self._ustaw_drukarke()
        self.dymki.setChecked(p.GetBool('Dymki', True))
        self.ustaw_tryb(p.GetBool('Zaawansowany', False))

    def _zapamietaj_ustawienia(self):
        p = _pamiec()
        for nazwa, w in (('Margines', self.margines), ('Luz', self.luz), ('Pret', self.os),
                         *zip(('PoleX', 'PoleY', 'PoleZ'), self.pole)):
            p.SetFloat(nazwa, w.value())
        p.SetString('Drukarka', self.drukarka.currentText())

    def _zapamietaj_dymki(self):
        _pamiec().SetBool('Dymki', self.dymki.isChecked())

    def eventFilter(self, obiekt, zdarzenie):
        # Dymki gasimy tylko w tym panelu; reszta FreeCAD zachowuje swoje.
        if (zdarzenie.type() == QtCore.QEvent.ToolTip and not self.dymki.isChecked()
                and isinstance(obiekt, QtWidgets.QWidget) and self.isAncestorOf(obiekt)
                and obiekt is not self.dymki):
            return True
        return False

    def ustaw_tryb(self, zaawansowany):
        self.prosty.setChecked(not zaawansowany)
        self.zaawansowany.setChecked(zaawansowany)
        for w in self._zaawansowane:
            w.setVisible(zaawansowany)
        for w in self._proste:
            w.setVisible(not zaawansowany)
        _pamiec().SetBool('Zaawansowany', zaawansowany)
        self._wypelnij_kategorie()
        self._wypelnij_modele()
        # Bez tego szersze wiersze trybu zaawansowanego chowają się pod paskiem przewijania.
        self.przewijanie.setMinimumWidth(self.srodek.minimumSizeHint().width()
                                         + self.przewijanie.verticalScrollBar().sizeHint().width())
        self.odswiez()

    def _wypelnij_kategorie(self):
        """Tryb prosty pokazuje tylko kategorie, w których jest opracowany model."""
        nazwy = katalog.MODELE if self.zaawansowany.isChecked() else (*katalog.OPRACOWANE, self.model.currentText())
        kategorie = sorted({katalog.MODELE[n][0] for n in nazwy if n})
        wybrana = self.kategoria.currentText()
        self.kategoria.blockSignals(True)
        self.kategoria.clear()
        self.kategoria.addItems(['Wszystkie'] + kategorie)
        self.kategoria.setCurrentText(wybrana if wybrana in kategorie else 'Wszystkie')
        self.kategoria.blockSignals(False)

    def _wypelnij_modele(self, *_):
        kategoria, wybrany = self.kategoria.currentText(), self.model.currentText()
        szkice = self.zaawansowany.isChecked()
        nazwy = [n for n, d in katalog.MODELE.items()
                 if kategoria in ('Wszystkie', d[0]) and (szkice or n in katalog.OPRACOWANE or n == wybrany)]
        self.model.blockSignals(True)
        self.model.clear()
        self.model.addItems(nazwy)
        if wybrany in nazwy:
            self.model.setCurrentText(wybrany)
        self.model.blockSignals(False)
        if self.model.currentText() != wybrany:
            self._ustaw_model()

    def _ustaw_model(self, *_):
        nazwa = self.model.currentText()
        if not nazwa:
            return
        moze_latac = nazwa in katalog.LATAJACE
        self.przeznaczenie.blockSignals(True)
        if not moze_latac:
            self.przeznaczenie.setCurrentText(WYSTAWOWY)
        self.przeznaczenie.blockSignals(False)
        self.przeznaczenie.setEnabled(moze_latac)
        self.wiersz_przeznaczenia.setVisible(self._kategoria_modelu() == 'Samoloty')
        self.rc.setEnabled(self._kategoria_modelu() == 'Samochody')
        self._ustaw_wymiary()

    def _lata(self):
        return self.przeznaczenie.currentText() == LATAJACY

    def _ustaw_wymiary(self, *_):
        """Wymiary z katalogu dla modelu i przeznaczenia."""
        lata = self._lata()
        self._synchronizuje = True
        self.suwak.setRange(*ZAKRES_SUWAKA[lata])
        for w, v in zip(self.wymiary, katalog.wymiary_domyslne(self.model.currentText(), lata)):
            w.setValue(v)
        self.mnoznik.setValue(1)
        self._synchronizuje = False
        # Pręt w modelu latającym dobiera się z obciążenia, a rowki tylko osłabiłyby cienką skorupę.
        self.os.setEnabled(not lata)
        self.wiersz_szczegolow.setVisible(not lata)
        self.opis.setText(katalog.OPIS_LATAJACY if lata else katalog.OPISY[self.model.currentText()])
        self.wiersz_lotu.setVisible(lata)
        self._pokaz_podglad()
        self._pokaz_gabaryt()

    def _pokaz_podglad(self):
        odmiana = '_lot' if self._lata() else ''
        obraz = QtGui.QPixmap(str(PODGLAD / f'{nazwa_pliku(self.model.currentText())}{odmiana}.png'))
        if obraz.isNull():
            self.podglad.clear()
            return
        self.podglad.setPixmap(obraz.scaled(290, 140, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation))

    def _skaluj(self, dlugosc):
        """Tryb prosty: jedna długość, reszta wymiarów w proporcji katalogowej."""
        if self._synchronizuje or not self.model.currentText():
            return
        wzor = katalog.MODELE[self.model.currentText()][2:]
        self._synchronizuje = True
        self.mnoznik.setValue(1)
        for w, v in zip(self.wymiary, wzor):
            w.setValue(v * dlugosc / wzor[0])
        self._synchronizuje = False
        self._pokaz_gabaryt()

    def _pokaz_gabaryt(self, *_):
        if self._synchronizuje:
            return
        l, b, h = (w.value() * self.mnoznik.value() for w in self.wymiary)
        self._synchronizuje = True
        self.dlugosc_prosta.setValue(l)
        self.suwak.setValue(int(l))
        self._synchronizuje = False
        szer = 'rozpiętość' if self._kategoria_modelu() == 'Samoloty' else 'szerokość'
        self.gabaryt.setText(f'Gotowy model: długość {l:.0f}, {szer} {b:.0f}, wysokość {h:.0f} mm')

    def _kategoria_modelu(self):
        return katalog.MODELE.get(self.model.currentText(), ('',))[0]

    def _ustaw_drukarke(self, *_):
        pole = katalog.DRUKARKI.get(self.drukarka.currentText())
        if pole is None:
            return
        self._synchronizuje = True
        for w, v in zip(self.pole, pole):
            w.setValue(v)
        self._synchronizuje = False

    def _wlasne_pole(self, *_):
        if not self._synchronizuje:
            self.drukarka.setCurrentText(WLASNA)

    # --- stan ---------------------------------------------------------------

    def pokaz_stan(self, tekst, rodzaj=''):
        self.stan.setText(tekst)
        self.stan.setProperty('rodzaj', rodzaj)
        self.stan.style().unpolish(self.stan)
        self.stan.style().polish(self.stan)
        QtWidgets.QApplication.processEvents(QtCore.QEventLoop.ExcludeUserInputEvents)

    def odswiez(self):
        """Dostosowuje przyciski do aktywnego dokumentu."""
        doc = App.ActiveDocument
        otwarty = dokument.czy_projekt(doc)
        pelny = otwarty and bool(getattr(doc.getObject(dokument.USTAWIENIA), 'ZestawJSON', ''))
        self.zmien.setEnabled(otwarty)
        self.wczytaj.setEnabled(otwarty)
        self.rozloz.setEnabled(pelny)
        self.zapisz.setEnabled(pelny)
        self.lot.setEnabled(pelny and dokument.dane_lotu(doc) is not None)
        rozlozony = pelny and dokument.czy_rozlozony(doc)
        self.rozloz.setChecked(rozlozony)
        self.rozloz.setText('Złóż model' if rozlozony else 'Rozłóż na części')
        if not self.stan.text():
            self.pokaz_stan('Wybierz model i naciśnij „Zbuduj model”.')

    def _wykonaj(self, zadanie, *argumenty):
        """Uruchamia zadanie z zajętym kursorem; błąd pokazuje w panelu, nie w okienku."""
        QtWidgets.QApplication.setOverrideCursor(QtCore.Qt.WaitCursor)
        try:
            return zadanie(*argumenty)
        except Exception as e:   # błędy jądra CAD mają różne typy zależnie od wersji
            App.Console.PrintError(f'Modelarstwo: {e}\n')
            self.pokaz_stan(f'Nie udało się: {e}', 'blad')
            return None
        finally:
            QtWidgets.QApplication.restoreOverrideCursor()
            self.odswiez()

    # --- budowanie ----------------------------------------------------------

    def aktualny_projekt(self):
        if not self.model.currentText():
            raise ValueError('Wybierz model z listy.')
        self._zapamietaj_ustawienia()
        pole = tuple(w.value() - 2 * self.margines.value() for w in self.pole)
        if min(pole) <= 0:
            raise ValueError('Margines zajmuje całe pole drukarki. Zmniejsz margines albo popraw wymiary pola.')
        return Projekt(self.model.currentText(), tuple(w.value() for w in self.wymiary), self.mnoznik.value(),
                       self.os.value(), self.luz.value(), pole,
                       self.rc.isChecked() and self.rc.isEnabled(), self.podzial.isChecked(),
                       kolki=self.kolki.isChecked(), szczegoly=self.szczegoly.isChecked(),
                       wersja=f'{self.wersja_projektu.value():.1f}',
                       przeznaczenie='latajacy' if self._lata() else 'wystawowy')

    def _przygotuj(self):
        projekt = self.aktualny_projekt()
        self.pokaz_stan(f'Buduję: {projekt.model}. To potrwa {"około minuty" if projekt.latajacy else "kilkanaście sekund"}…')
        zestaw = projekt.zbuduj()
        self.pokaz_stan('Sprawdzam, czy części się nie przenikają…')
        kolizje = sprawdz_kolizje(zestaw.pary() + [(k.nazwa, k.ksztalt) for k in zestaw.kupne if k.ksztalt])
        return projekt, zestaw, kolizje

    def zbuduj_nowy(self):
        self._wykonaj(self._zbuduj_nowy)

    def _zbuduj_nowy(self):
        projekt, zestaw, kolizje = self._przygotuj()
        doc = App.newDocument('Modelarstwo')
        doc.Label = projekt.model
        dokument.zapisz(doc, projekt, zestaw)
        widok = Gui.activeDocument().activeView()
        # Od strony nosa i lekko z góry; standardowa izometria pokazuje ogon.
        widok.setCameraOrientation(App.Rotation(-40, 0, 62))
        widok.fitAll()
        self._podsumuj(zestaw, kolizje)

    def zmien_otwarty(self):
        self._wykonaj(self._zmien_otwarty)

    def _zmien_otwarty(self):
        doc = App.ActiveDocument
        projekt, zestaw, kolizje = self._przygotuj()
        doc.openTransaction('Zmiana modelu')
        zostawione = dokument.zapisz(doc, projekt, zestaw)
        if not doc.Label.startswith(projekt.model):
            doc.Label = projekt.model
        doc.commitTransaction()
        self._podsumuj(zestaw, kolizje)
        if zostawione:
            self.pokaz_stan(self.stan.text() + '\nPoza nowym układem zostały części z Twoimi przeróbkami: '
                            + ', '.join(zostawione) + '.', 'uwaga')

    def _podsumuj(self, zestaw, kolizje):
        tekst = f'Gotowe. Części do druku: {len(zestaw.czesci)}, elementy kupowane: {sum(k.ilosc for k in zestaw.kupne)}.'
        if kolizje:
            tekst += '\nPrzenikają się: ' + '; '.join(f'{a} i {b}' for a, b, _ in kolizje[:4]) + '. Nie drukuj, zmień wymiary.'
        else:
            tekst += ' Części się nie przenikają.'
        if zestaw.lot:
            q = {w.nazwa: wartosc(w) for w in wyniki(zestaw.lot)}
            tekst += (f"\nDo lotu około {q['Masa do lotu']}, {q['Obciążenie powierzchni']}, prędkość minimalna "
                      f"{q['Prędkość minimalna']}. Prototyp nieoblatany.")
        for u in zestaw.uwagi:
            tekst += '\n' + u
        self.pokaz_stan(tekst, 'blad' if kolizje else 'uwaga' if zestaw.uwagi else 'ok')

    def przelacz_rozlozenie(self):
        doc = App.ActiveDocument
        self._wykonaj(dokument.rozloz, doc, not dokument.czy_rozlozony(doc))
        Gui.activeDocument().activeView().fitAll()

    def wczytaj_projekt(self):
        self._wykonaj(self._wczytaj_projekt)

    def _wczytaj_projekt(self):
        p, zestaw = dokument.odczytaj(App.ActiveDocument)
        self.kategoria.setCurrentText('Wszystkie')
        if p.model not in katalog.OPRACOWANE:
            self.ustaw_tryb(True)
        self.model.setCurrentText(p.model)
        self.przeznaczenie.setCurrentText(LATAJACY if p.latajacy else WYSTAWOWY)
        self.drukarka.setCurrentText(WLASNA)
        self.margines.setValue(0)
        self._synchronizuje = True
        for w, v in zip((*self.wymiary, *self.pole), (*p.wymiary_mm, *p.pole_mm)):
            w.setValue(v)
        self._synchronizuje = False
        for w, v in ((self.mnoznik, p.mnoznik), (self.os, p.os_mm), (self.luz, p.luz_mm),
                     (self.wersja_projektu, float(p.wersja))):
            w.setValue(v)
        for w, v in ((self.rc, p.funkcjonalny), (self.podzial, p.podzial), (self.kolki, p.kolki),
                     (self.szczegoly, p.szczegoly)):
            w.setChecked(v)
        self._pokaz_gabaryt()
        if zestaw is None:
            self.pokaz_stan('Wczytano ustawienia z modelu wersji 0.4. Naciśnij „Zbuduj model”, żeby dostać '
                            'zestaw z gniazdami; stary dokument zostanie bez zmian.', 'uwaga')
        else:
            self.pokaz_stan('Wczytano ustawienia otwartego modelu.', 'ok')

    # --- pliki --------------------------------------------------------------

    def zapisz_pliki(self):
        start = _pamiec().GetString('Katalog', str(Path.home()))
        folder = QtWidgets.QFileDialog.getExistingDirectory(self, 'Gdzie zapisać zestaw do druku', start)
        if folder:
            _pamiec().SetString('Katalog', folder)
            self._wykonaj(self._zapisz_pliki, folder)

    def _zapisz_pliki(self, folder):
        self.pokaz_stan('Zapisuję pliki do druku i instrukcję…')
        projekt, zestaw = dokument.odczytaj(App.ActiveDocument)
        cel, zapisany = eksportuj(zestaw, projekt, folder, self.format.currentText().lower())
        tekst = f'Zapisano w {cel}. Zacznij od pliku instrukcja-{zapisany.wersja}.html.'
        if zapisany.wersja != projekt.wersja:
            tekst += f' Wersja {projekt.wersja} już istniała, więc zestaw dostał numer {zapisany.wersja}.'
        self.pokaz_stan(tekst, 'ok')

    # --- narzędzia ----------------------------------------------------------

    def _dodaj_podzespol(self, klucz):
        def wstaw():
            obiekt = dodaj(App.ActiveDocument or App.newDocument('Konstrukcja'), klucz)
            Gui.Selection.clearSelection()
            Gui.Selection.addSelection(obiekt)
            Gui.activeDocument().activeView().fitAll()
            self.pokaz_stan(f'Dodano: {obiekt.Label}. Wymiary zmienisz w panelu właściwości, grupa Modelarstwo.', 'ok')
        self._wykonaj(wstaw)

    def dodaj_probnik(self):
        def wstaw():
            doc = App.newDocument('Probnik')
            obiekt = doc.addObject('Part::Feature', 'ProbnikLuzu')
            obiekt.Label = f'Próbnik luzu na pręt Ø{liczba(self.os.value())}'
            obiekt.Shape = probnik_luzu(self.os.value())
            doc.recompute()
            Gui.activeDocument().activeView().viewAxonometric()
            Gui.activeDocument().activeView().fitAll()
            self.pokaz_stan(opis_probnika(self.os.value()), 'ok')
        self._wykonaj(wstaw)

    def pokaz_raport(self):
        from .narzedzia import raport_dokumentu
        self._wykonaj(raport_dokumentu, self)

    def pokaz_lot(self):
        from .narzedzia import OknoLotu
        lot = dokument.dane_lotu(App.ActiveDocument)
        if lot:
            OknoLotu(self, lot).exec()

    def pokaz_obliczenia(self):
        from .narzedzia import OknoObliczen
        OknoObliczen(self, self.model.currentText(), [w.value() * self.mnoznik.value() for w in self.wymiary]).exec()


class _Obserwator:
    """Odświeża przyciski, gdy użytkownik przełącza lub zamyka dokumenty."""

    def slotActivateDocument(self, doc):
        self._pozniej()

    def slotDeletedDocument(self, doc):
        self._pozniej()

    def _pozniej(self):
        # W chwili sygnału aktywny dokument jest jeszcze poprzedni.
        QtCore.QTimer.singleShot(0, lambda: _panel is not None and _panel.odswiez())


_panel = None
_obserwator = None


def pokaz():
    """Otwiera panel; kolejne wywołania tylko go pokazują."""
    global _panel, _obserwator
    if _panel is None:
        _panel = Panel()
        Gui.getMainWindow().addDockWidget(QtCore.Qt.RightDockWidgetArea, _panel)
        _obserwator = _Obserwator()
        App.addDocumentObserver(_obserwator)
    _panel.show()
    _panel.raise_()
    _panel.odswiez()
    return _panel


def ukryj():
    if _panel is not None:
        _panel.hide()
