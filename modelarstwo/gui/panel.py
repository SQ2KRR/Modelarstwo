"""Panel Modelarstwa po prawej stronie okna FreeCAD."""
from pathlib import Path

import FreeCAD as App
import FreeCADGui as Gui
from PySide import QtCore, QtGui, QtWidgets

from dataclasses import fields

from .. import __version__, dobor, dokument, katalog, latwosc
from ..analiza import wyniki
from ..eksport import FORMATY, eksportuj, nazwa_pliku
from ..feature_modelarstwo import PODZESPOLY, dodaj
from ..instrukcja_lotu import wartosc
from ..kolizje import sprawdz_kolizje, sprawdz_przeciecia_brylowe
from ..probnik import opis_probnika, probnik_luzu
from ..projekt import Projekt
from ..zestaw import liczba_j
from ..wyposazenie import ETYKIETY_NAPEDOW
from ..wierne import karty
from ..raport import MATERIALY_LEKKIE, MATERIALY_MOCOWAN
from ..uklad_szkolny import WYMIARY_SZKOLNE, WYMIARY_SZKOLNE_DLUGI_PLAT
from . import styl
from .kontrolki import Liczba as _Liczba, Lista as _Lista, opisz as _opisz, pole_wyboru as _pole_wyboru, przycisk as _przycisk
from .podpowiedzi import PODPOWIEDZI
from ..jezyk import T, Tn
from ..panel_wspolny import OpisOpcji, PrzelacznikTrybu, dodaj_rysunki, naglowek_kroku, ponumeruj
from ..wyglad import Naglowek, pokaz_dok, ubierz

__all__ = ['Panel', 'pokaz', 'ukryj']

PODGLAD = Path(__file__).resolve().parent.parent / 'zasoby' / 'podglad'
WLASNA = 'Własna'
WYSTAWOWY, LATAJACY = T('Wystawowy'), T('Latający RC (prototyp)')
# Zakres suwaka długości w mm: (wystawowy, latający).
ZAKRES_SUWAKA = ((60, 600), (400, 1200))
# Modele wierne bywają małe: Syrena w skali 1:87 ma 46 mm.
ZAKRES_WIERNYCH = (30, 600)
# Pola projektu, które ustawia okno wyposażenia RC.
POLA_WYPOSAZENIA = ('serwo', 'odbiornik', 'akumulator', 'serwo_wlasne', 'odbiornik_wlasny', 'akumulator_wlasny',
                    'silnik_wlasny')


def _pamiec():
    return App.ParamGet('User parameter:BaseApp/Preferences/Mod/Modelarstwo')


class Panel(QtWidgets.QDockWidget):
    def __init__(self):
        super().__init__('Modelarstwo', Gui.getMainWindow())
        self.setObjectName('ModelarstwoPanel')
        self.setMinimumWidth(330)
        self._synchronizuje = False
        self._proste = []            # wiersze tylko trybu prostego
        self._zaawansowane = []      # wiersze tylko trybu zaawansowanego
        self._kroki = []             # nagłówki sekcji; tryb prosty numeruje te, które widać
        self._wyposazenie = {f.name: f.default for f in fields(Projekt) if f.name in POLA_WYPOSAZENIA}
        self._buduj()
        self._podlacz()
        ubierz(self.widget(), styl.role)
        self._przywroc_ustawienia()
        self.odswiez()

    # --- budowa okna --------------------------------------------------------

    def _buduj(self):
        calosc = QtWidgets.QWidget()
        calosc.setObjectName('zawartosc')
        self.setWidget(calosc)
        pion = QtWidgets.QVBoxLayout(calosc)
        pion.setContentsMargins(0, 0, 0, 0)
        pion.setSpacing(0)
        pion.addWidget(Naglowek('Modelarstwo', T('Modele do druku 3D · {0}').format(__version__), PODGLAD.parent / 'modelarstwo.svg'))
        uklad = QtWidgets.QVBoxLayout()
        uklad.setContentsMargins(10, 8, 10, 10)
        pion.addLayout(uklad)
        uklad.addLayout(self._tryby())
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

    def _tryby(self):
        """Przełącznik wspólny dla dodatków SQ2KRR; opisy przycisków zostają własne, bo mówią o modelach."""
        self.tryb = PrzelacznikTrybu()
        self.prosty, self.zaawansowany = _opisz(self.tryb.prosty, 'tryb_prosty'), _opisz(self.tryb.zaawansowany, 'tryb_zaawansowany')
        self.tryb.toggled.connect(self.ustaw_tryb)
        tryby = QtWidgets.QHBoxLayout()
        tryby.addWidget(self.tryb)
        return tryby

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
        """Nagłówek kroku taki sam jak w pozostałych dodatkach; numer dostaje w trybie prostym."""
        t = naglowek_kroku(tekst)
        self._kroki.append(t)
        self._dolacz(t, tryb)

    def _sekcja_modelu(self):
        self._tytul_sekcji(T('Model'))
        self.kategoria = _Lista('kategoria', [])
        self._wiersz(T('Kategoria'), self.kategoria)
        self.model = _Lista('model', [])
        self._wiersz(T('Model'), self.model)
        self.przeznaczenie = _Lista('przeznaczenie', [WYSTAWOWY, LATAJACY])
        self.wiersz_przeznaczenia = self._wiersz(T('Przeznaczenie'), self.przeznaczenie)
        self.skala = _Lista('skala', [])
        self.wiersz_skali = self._wiersz(T('Skala'), self.skala)
        self.na_tory = _pole_wyboru('na_tory', T('Na tory: kupione zestawy kołowe'), False)
        self.wiersz_torow = self._wiersz('', self.na_tory)
        self.kolo = _Liczba('kolo', 0, 40, 0, ' mm', 1, 0.5)
        self.kolo.setSpecialValueText(T('najbliższe skali'))
        self.wiersz_kola = self._wiersz(T('Średnica koła'), self.kolo)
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
        self._tytul_sekcji(T('Wielkość i wygląd'))
        self.dlugosc_prosta = _Liczba('dlugosc_prosta', 60, 1500, 220, krok=10)
        self._wiersz(T('Długość modelu'), self.dlugosc_prosta, False)
        self.suwak = _opisz(QtWidgets.QSlider(QtCore.Qt.Horizontal), 'suwak_dlugosci')
        self.suwak.setRange(*ZAKRES_SUWAKA[0])
        self._wiersz('', self.suwak, False)
        self.wymiary = [_Liczba('dlugosc', 10, 5000, 220), _Liczba('szerokosc', 10, 5000, 320),
                        _Liczba('wysokosc', 10, 5000, 65)]
        for etykieta, w in zip((T('Długość'), T('Szerokość'), T('Wysokość')), self.wymiary):
            self._wiersz(etykieta, w, True)
        self.mnoznik = _Liczba('mnoznik', 0.1, 10, 1, '×', 2, 0.1)
        self._wiersz(T('Mnożnik'), self.mnoznik, True)
        self.gabaryt = QtWidgets.QLabel()
        self.gabaryt.setProperty('rola', 'podpis')
        self.wiersze.addWidget(self.gabaryt)
        self.szczegoly = _pole_wyboru('szczegoly', T('Okna, światła i linie podziału'), True)
        self.wiersz_szczegolow = self._wiersz('', self.szczegoly)
        self.lot = _przycisk('obliczenia_lotu', T('Obliczenia lotu'), self.pokaz_lot)
        self.wiersz_lotu = self._wiersz('', self.lot)
        self.naped = _Lista('naped', list(ETYKIETY_NAPEDOW.values()))
        self.wiersz_napedu = self._wiersz(T('Napęd'), self.naped)
        self.wiersz_wyposazenia = self._wiersz('', _przycisk('wyposazenie', T('Serwa, odbiornik, akumulator…'),
                                                             self.pokaz_wyposazenie))
        self.wiersz_doboru = self._wiersz('', _przycisk('dobierz_wielkosc', T('Dobierz wielkość do wyposażenia'),
                                                        self.dobierz_wielkosc))
        self.hybryda = _Lista('hybryda', [T('Skorupa (slicer)'), T('Kanały i żebra CAD (próby)'), T('Żebra i papier (próby)'), T('Lekki szkolny 3 kanały (próby)'), T('Szkolny pełny 4 funkcje (próby)')])
        self.wiersz_hybrydy = self._wiersz(T('Konstrukcja'), self.hybryda)
        self.wiersz_szkolny = self._wiersz('', _przycisk('ustaw_szkolny', T('Szkolny PLA – MT2204'), self._ustaw_szkolny))
        self.wiersz_szkolny_dlugi = self._wiersz('', _przycisk('ustaw_szkolny_dlugi', T('Szkolny PLA – większy płat'), self._ustaw_szkolny_dlugi))
        self.skora = _Liczba('skora_mm', .45, 1.2, .55, ' mm', 2, .05)
        self.wiersz_skory = self._wiersz(T('Poszycie CAD'), self.skora)
        self.natarcie = _Liczba('natarcie_procent', 25, 34, 27.5, ' %', 1, .5)
        self.wiersz_natarcia = self._wiersz(T('Natarcie od nosa'), self.natarcie)
        self.materialy = []
        self.wiersze_materialow = []
        for klucz, etykieta, opcje in (
                ('material_kadluba', T('Kadłub'), MATERIALY_LEKKIE),
                ('material_skrzydel', T('Skrzydła'), MATERIALY_LEKKIE),
                ('material_ogona', T('Usterzenie'), MATERIALY_LEKKIE),
                ('material_mocowan', T('Mocowania'), MATERIALY_MOCOWAN)):
            kontrolka = _Lista(klucz, list(opcje))
            self.materialy.append(kontrolka)
            self.wiersze_materialow.append(self._wiersz(etykieta, kontrolka))
        self.wiersz_pla = self._wiersz('', _przycisk('ustaw_pla', T('Ustaw zwykłe PLA dla płatowca'), self._ustaw_pla))
        self.podwozie = _pole_wyboru('podwozie_rc', T('Podwozie z drutu (próby)'), False)
        self.wiersz_podwozia = self._wiersz('', self.podwozie)
        self.gramatura = _Liczba('gramatura', 5, 150, 25, ' g/m²', 1)
        self.wiersz_gramatury = self._wiersz(T('Poszycie'), self.gramatura)

    def _sekcja_drukarki(self):
        self._tytul_sekcji(T('Drukarka'))
        self.drukarka = _Lista('drukarka', list(katalog.DRUKARKI))
        self._wiersz(T('Drukarka'), self.drukarka)
        self.pole = [_Liczba(f'pole_{o}', 30, 1500, 180, miejsca=0) for o in 'xyz']
        for os_, w in zip('XYZ', self.pole):
            self._wiersz(T("Pole {0}").format(os_), w, True)
        self.margines = _Liczba('margines', 0, 20, katalog.MARGINES_DOMYSLNY)
        self._wiersz(T('Margines'), self.margines, True)

    def _sekcja_montazu(self):
        self._tytul_sekcji(T('Montaż'), True)
        self.os = _Liczba('os', 0.5, 20, 3, krok=0.5)
        self._wiersz(T('Średnica pręta'), self.os, True)
        self.luz = _Liczba('luz', 0, 1, katalog.LUZ_PROMIENIOWY_DOMYSLNY, miejsca=2, krok=0.05)
        self._wiersz(T('Luz na stronę'), self.luz, True)
        self.podzial = _pole_wyboru('podzial', T('Dziel części większe od drukarki'), True)
        self.kolki = _pole_wyboru('kolki', T('Kołki ustalające na stykach'), True)
        self.rc = _pole_wyboru('rc', T('Kieszeń na wyposażenie RC (szkic)'), False)
        for w in (self.podzial, self.kolki, self.rc):
            self._wiersz('', w, True)

    def _sekcja_plikow(self):
        self._tytul_sekcji(T('Pliki'), True)
        self.format = _Lista('format', [f.upper() for f in FORMATY])
        self._wiersz(T('Format'), self.format, True)
        self.wersja_projektu = _Liczba('wersja_projektu', 0.1, 99.9, 1.0, '', 1, 0.1)
        self._wiersz(T('Wersja projektu'), self.wersja_projektu, True)
        self.wczytaj = _przycisk('wczytaj', T('Wczytaj z otwartego modelu'), self.wczytaj_projekt)
        self._wiersz('', self.wczytaj, True)

    def _sekcja_narzedzi(self):
        self._tytul_sekcji(T('Własna konstrukcja'), True)
        siatka = QtWidgets.QWidget()
        uklad = QtWidgets.QGridLayout(siatka)
        uklad.setContentsMargins(0, 2, 0, 2)
        for i, (klucz, (etykieta, _)) in enumerate(PODZESPOLY.items()):
            uklad.addWidget(_przycisk(f'dodaj_{klucz}', T(etykieta), lambda *_, k=klucz: self._dodaj_podzespol(k)),
                            i // 2, i % 2)
        self._dolacz(siatka, True)
        self._tytul_sekcji(T('Narzędzia'), True)
        self._wiersz('', _przycisk('probnik', T('Próbnik luzu'), self.dodaj_probnik), True)
        self._wiersz('', _przycisk('raport', T('Masa i czas druku'), self.pokaz_raport), True)
        self._wiersz('', _przycisk('obliczenia', T('Obliczenia RC'), self.pokaz_obliczenia), True)

    def _stopka(self, uklad):
        """Główne przyciski zawsze na wierzchu, niezależnie od przewinięcia."""
        self.stan = QtWidgets.QLabel()
        self.stan.setObjectName('stan')
        self.stan.setWordWrap(True)
        self.stan.setTextInteractionFlags(QtCore.Qt.TextSelectableByMouse)
        uklad.addWidget(OpisOpcji(self.widget()))
        uklad.addWidget(self.stan)
        self.zbuduj = _przycisk('zbuduj', T('Zbuduj model'), self.zbuduj_nowy)
        self.zmien = _przycisk('zmien', T('Zmień otwarty model'), self.zmien_otwarty)
        self.rozloz = _przycisk('rozloz', T('Rozłóż na części'), self.przelacz_rozlozenie, True)
        self.zapisz = _przycisk('zapisz', T('Zapisz pliki do druku…'), self.zapisz_pliki)
        self.dokumentacja = _przycisk('dokumentacja', T('Dokumentacja…'), self.pokaz_dokumentacje)
        # Jak w pozostałych dodatkach: główny przycisk pierwszy, na całą szerokość, spokojne w rzędach pod nim.
        uklad.addWidget(self.zbuduj)
        for rzad in ((self.zmien, self.rozloz), (self.zapisz, self.dokumentacja)):
            para = QtWidgets.QHBoxLayout()
            for przycisk in rzad:
                para.addWidget(przycisk)
            uklad.addLayout(para)

    # --- reakcje na zmiany --------------------------------------------------

    def _podlacz(self):
        self.kategoria.currentTextChanged.connect(self._wypelnij_modele)
        self.model.currentTextChanged.connect(self._ustaw_model)
        self.przeznaczenie.currentTextChanged.connect(self._ustaw_wymiary)
        self.skala.currentIndexChanged.connect(self._ustaw_skale)
        self.na_tory.toggled.connect(self._widok_torow)
        self.hybryda.currentIndexChanged.connect(self._widok_hybrydy)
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
        self.ustaw_tryb(p.GetBool('Zaawansowany', False))

    def _zapamietaj_ustawienia(self):
        p = _pamiec()
        for nazwa, w in (('Margines', self.margines), ('Luz', self.luz), ('Pret', self.os),
                         *zip(('PoleX', 'PoleY', 'PoleZ'), self.pole)):
            p.SetFloat(nazwa, w.value())
        p.SetString('Drukarka', self.drukarka.currentText())

    def ustaw_tryb(self, zaawansowany):
        self.tryb.setChecked(zaawansowany)
        for w in self._zaawansowane:
            w.setVisible(zaawansowany)
        for w in self._proste:
            w.setVisible(not zaawansowany)
        ponumeruj(self._kroki, not zaawansowany)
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
        dodaj_rysunki(self.model, {n: plik for n in nazwy if (plik := PODGLAD / f'{nazwa_pliku(n)}.png').exists()})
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
        self.rc.setEnabled(self._kategoria_modelu() == 'Samochody' and not self._karta())
        self._wypelnij_skale()
        self._ustaw_wymiary()

    def _karta(self):
        """Karta oryginału, gdy wybrany model odtwarza konkretną konstrukcję."""
        return katalog.WIERNE.get(self.model.currentText())

    def _wypelnij_skale(self):
        karta = self._karta()
        self.skala.blockSignals(True)
        self.skala.clear()
        if karta:
            self.skala.addItems([karty.opis_skali(n) for n in karta.skale])
            self.skala.setCurrentIndex(karta.skale.index(karta.skala))
        if not (karta and karta.toczny):
            self.na_tory.setChecked(False)
        self.skala.blockSignals(False)
        self.wiersz_skali.setVisible(bool(karta))
        self.wiersz_torow.setVisible(bool(karta and karta.toczny))
        self._widok_torow()

    def _widok_torow(self, *_):
        karta = self._karta()
        self.wiersz_kola.setVisible(bool(karta and karta.toczny) and self.na_tory.isChecked())

    def _ustaw_skale(self, *_):
        """Wymiary modelu wiernego w skali wybranej z listy."""
        karta = self._karta()
        if not karta or self.skala.currentIndex() < 0:
            return
        self._synchronizuje = True
        for w, v in zip(self.wymiary, karty.wymiary_w_skali(self.model.currentText(), karta.skale[self.skala.currentIndex()])):
            w.setValue(v)
        self.mnoznik.setValue(1)
        self._synchronizuje = False
        self._pokaz_gabaryt()

    def _lata(self):
        return self.przeznaczenie.currentText() == LATAJACY

    def _ustaw_wymiary(self, *_):
        """Wymiary z katalogu dla modelu i przeznaczenia."""
        lata = self._lata()
        self._synchronizuje = True
        self.suwak.setRange(*(ZAKRES_WIERNYCH if self._karta() else ZAKRES_SUWAKA[lata]))
        for w, v in zip(self.wymiary, WYMIARY_SZKOLNE if self._szkolny() else katalog.wymiary_domyslne(self.model.currentText(), lata)):
            w.setValue(v)
        self.mnoznik.setValue(1)
        self._synchronizuje = False
        # Pręt w modelu latającym dobiera się z obciążenia, a rowki tylko osłabiłyby cienką skorupę.
        self.os.setEnabled(not lata)
        self.wiersz_szczegolow.setVisible(not lata and not self._karta())
        self.opis.setText(katalog.OPIS_LATAJACY if lata else katalog.OPISY[self.model.currentText()])
        for wiersz in (self.wiersz_lotu, self.wiersz_napedu, self.wiersz_wyposazenia, self.wiersz_doboru):
            wiersz.setVisible(lata)
        self._widok_hybrydy()
        self._pokaz_podglad()
        self._pokaz_gabaryt()

    def _widok_hybrydy(self, *_):
        dostepna = self._lata() and self.model.currentText() == 'Samolot górnopłat'
        self.wiersz_hybrydy.setVisible(dostepna)
        self.wiersz_podwozia.setVisible(dostepna and self.hybryda.currentIndex() != 3)
        self.wiersz_szkolny.setVisible(dostepna)
        self.wiersz_szkolny_dlugi.setVisible(dostepna)
        self.wiersz_gramatury.setVisible(dostepna and self.hybryda.currentIndex() == 2)
        self.wiersz_skory.setVisible(dostepna and self.hybryda.currentIndex() in (1, 3, 4))
        self.wiersz_natarcia.setVisible(dostepna)
        for wiersz in self.wiersze_materialow:
            wiersz.setVisible(self._lata())
        self.wiersz_pla.setVisible(self._lata())
        self._pokaz_podglad()

    def _szkolny(self):
        return self._lata() and self.model.currentText() == 'Samolot górnopłat' and self.hybryda.currentIndex() in (3, 4)

    def _ustaw_szkolny(self):
        self._preset_szkolny(WYMIARY_SZKOLNE,33)

    def _ustaw_szkolny_dlugi(self):
        self._preset_szkolny(WYMIARY_SZKOLNE_DLUGI_PLAT,34)

    def _preset_szkolny(self, wymiary, natarcie):
        self.hybryda.setCurrentIndex(4)
        self._ustaw_pla()
        self.materialy[3].setCurrentText('PETG')
        self.naped.setCurrentText(ETYKIETY_NAPEDOW['mt2204_3s'])
        self.skora.setValue(.45)
        self.natarcie.setValue(natarcie)
        self.podwozie.setChecked(True)
        self.podzial.setChecked(True)
        self._synchronizuje = True
        for w, v in zip(self.wymiary, wymiary):
            w.setValue(v)
        self.mnoznik.setValue(1)
        self._synchronizuje = False
        self._pokaz_gabaryt()

    def _ustaw_pla(self):
        # Mocowania można oddzielnie przełączyć na PLA; domyślnie pozostaje PETG.
        for kontrolka in self.materialy[:3]:
            kontrolka.setCurrentText('PLA')

    def _pokaz_podglad(self):
        if self._szkolny():
            self.podglad.hide()
            self.opis.setText(T('Oddzielny lekki płatowiec: wznios 2×6°, belka ogonowa i jawne poszycie. Pełny wariant zawiera lotki, opcjonalne podwozie. Prototyp do prób naziemnych.'))
            return
        self.podglad.show()
        self.opis.setText(katalog.OPIS_LATAJACY if self._lata() else self._opis_modelu())
        odmiana = '_lot' if self._lata() else ''
        obraz = QtGui.QPixmap(str(PODGLAD / f'{nazwa_pliku(self.model.currentText())}{odmiana}.png'))
        if obraz.isNull():
            self.podglad.clear()
            return
        self.podglad.setPixmap(obraz.scaled(290, 140, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation))

    def _opis_modelu(self):
        opis, karta = katalog.OPISY.get(self.model.currentText(), ''), self._karta()
        if not karta:
            return opis
        l, b, h = karta.wymiary
        return T("{0} Oryginał: {1} × {2} × {3} mm. {4}").format(opis, l, b, h, karta.uproszczenia)

    def _skaluj(self, dlugosc):
        """Tryb prosty: jedna długość, reszta wymiarów w proporcji katalogowej."""
        if self._synchronizuje or not self.model.currentText():
            return
        wzor = tuple(w.value() for w in self.wymiary) if self._szkolny() else katalog.MODELE[self.model.currentText()][2:]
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
        szer = T('rozpiętość') if self._kategoria_modelu() == 'Samoloty' else T('szerokość')
        tekst = T("Gotowy model: długość {0:.0f}, {1} {2:.0f}, wysokość {3:.0f} mm").format(l, szer, b, h)
        if self._karta():
            # Proporcje oryginału są stałe: szerokość i wysokość wynikają z długości.
            l0, b0, h0 = self._karta().wymiary
            skala = l0 / l
            tekst = (T("Gotowy model: {0:.0f} × {1:.0f} × {2:.0f} mm, skala {3}").format(l, b0 / skala, h0 / skala, karty.opis_skali(skala)))
        self.gabaryt.setText(tekst)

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
        self.dokumentacja.setEnabled(pelny)
        self.lot.setEnabled(pelny and dokument.dane_lotu(doc) is not None)
        rozlozony = pelny and dokument.czy_rozlozony(doc)
        self.rozloz.setChecked(rozlozony)
        self.rozloz.setText(T('Złóż model') if rozlozony else T('Rozłóż na części'))
        if not self.stan.text():
            self.pokaz_stan(T('Wybierz model i naciśnij „Zbuduj model”.'))

    def _wykonaj(self, zadanie, *argumenty):
        """Uruchamia zadanie z zajętym kursorem; błąd pokazuje w panelu, nie w okienku."""
        QtWidgets.QApplication.setOverrideCursor(QtCore.Qt.WaitCursor)
        try:
            return zadanie(*argumenty)
        except Exception as e:   # błędy jądra CAD mają różne typy zależnie od wersji
            App.Console.PrintError(T("Modelarstwo: {0}\n").format(e))
            self.pokaz_stan(T("Nie udało się: {0}").format(e), 'blad')
            return None
        finally:
            QtWidgets.QApplication.restoreOverrideCursor()
            self.odswiez()

    # --- budowanie ----------------------------------------------------------

    def aktualny_projekt(self):
        if not self.model.currentText():
            raise ValueError(T('Wybierz model z listy.'))
        self._zapamietaj_ustawienia()
        pole = tuple(w.value() - 2 * self.margines.value() for w in self.pole)
        if min(pole) <= 0:
            raise ValueError(T('Margines zajmuje całe pole drukarki. Zmniejsz margines albo popraw wymiary pola.'))
        return Projekt(self.model.currentText(), tuple(w.value() for w in self.wymiary), self.mnoznik.value(),
                       self.os.value(), self.luz.value(), pole,
                       self._funkcjonalny(), self.podzial.isChecked(),
                       kolki=self.kolki.isChecked(), szczegoly=self.szczegoly.isChecked(),
                       wersja=f'{self.wersja_projektu.value():.1f}',
                       przeznaczenie='latajacy' if self._lata() else 'wystawowy',
                       naped=list(ETYKIETY_NAPEDOW)[self.naped.currentIndex()] if self._lata() else 'auto',
                       konstrukcja=('skorupa', 'kanaly', 'hybryda', 'szkolny', 'szkolny_pelny')[self.hybryda.currentIndex()] if self._lata() and self.model.currentText() == 'Samolot górnopłat' else 'skorupa',
                       material_kadluba=self.materialy[0].currentText(), material_skrzydel=self.materialy[1].currentText(),
                       material_ogona=self.materialy[2].currentText(), material_mocowan=self.materialy[3].currentText(),
                       skora_mm=self.skora.value(), natarcie_procent=self.natarcie.value(),
                       poszycie_g_m2=self.gramatura.value(),
                       podwozie=self._lata() and self.model.currentText() == 'Samolot górnopłat' and self.podwozie.isChecked() and self.hybryda.currentIndex() != 3,
                       kolo_mm=self.kolo.value() if self._na_tory() else 0.0,
                       **(self._wyposazenie if self._lata() else {}))

    def _na_tory(self):
        karta = self._karta()
        return bool(karta and karta.toczny) and self.na_tory.isChecked()

    def _funkcjonalny(self):
        """Jedno pole projektu: kieszeń RC w samochodzie ogólnym albo jazda po torach w modelu kolejowym."""
        return self._na_tory() or (self.rc.isChecked() and self.rc.isEnabled())

    def pokaz_wyposazenie(self):
        from .narzedzia import OknoWyposazenia
        okno = OknoWyposazenia(self, self._wyposazenie)
        if okno.exec():
            self._wyposazenie = okno.wybor()
            self.pokaz_stan(T('Zapamiętano wyposażenie. Kieszenie i wyważenie dopasują się przy budowie modelu.'), 'ok')

    def dobierz_wielkosc(self):
        self._wykonaj(self._dobierz_wielkosc)

    def _dobierz_wielkosc(self):
        projekt = self.aktualny_projekt()
        self.pokaz_stan(T('Szukam najmniejszej wielkości, w której model z tym wyposażeniem lata łatwo…'))
        wynik = dobor.dobierz(projekt.model, projekt.konstrukcja, projekt.komplet(),
                              (projekt.material_kadluba, projekt.material_skrzydel, projekt.material_ogona,
                               projekt.material_mocowan))
        self._synchronizuje = True
        for w, v in zip(self.wymiary, wynik.wymiary):
            w.setValue(v)
        self.mnoznik.setValue(1)
        self._synchronizuje = False
        self._pokaz_gabaryt()
        self.pokaz_stan(dobor.opisz(wynik) + T(' To przewidywanie z mas wzorcowych; dokładne liczby poda budowa modelu.'),
                        'ok' if wynik.latwy else 'uwaga')

    def _przygotuj(self):
        projekt = self.aktualny_projekt()
        self.pokaz_stan(T("Buduję: {0}. To potrwa {1}…").format(projekt.model, T("około minuty") if projekt.latajacy else T("kilkanaście sekund")))
        zestaw = projekt.zbuduj()
        self.pokaz_stan(T('Sprawdzam, czy części się nie przenikają…'))
        kontrola = sprawdz_przeciecia_brylowe if projekt.konstrukcja in ('szkolny', 'szkolny_pelny') else sprawdz_kolizje
        kolizje = kontrola(zestaw.pary() + [(k.nazwa, k.ksztalt) for k in zestaw.kupne if k.ksztalt])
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
        doc.openTransaction(T('Zmiana modelu'))
        zostawione = dokument.zapisz(doc, projekt, zestaw)
        if not doc.Label.startswith(projekt.model):
            doc.Label = projekt.model
        doc.commitTransaction()
        self._podsumuj(zestaw, kolizje)
        if zostawione:
            self.pokaz_stan(self.stan.text() + T('\nPoza nowym układem zostały części z Twoimi przeróbkami: ')
                            + ', '.join(zostawione) + '.', 'uwaga')

    def _podsumuj(self, zestaw, kolizje):
        tekst = T("Gotowe. Części do druku: {0}, elementy kupowane: {1}.").format(len(zestaw.czesci), sum(k.ilosc for k in zestaw.kupne))
        if kolizje:
            tekst += T('\nPrzenikają się: ') + '; '.join(f'{Tn(a)} / {Tn(b)}' for a, b, _ in kolizje[:4]) + T('. Nie drukuj, zmień wymiary.')
        else:
            tekst += T(' Nie wykryto przecięć bryłowych.') if zestaw.lot and zestaw.lot.get('wariant') == 'szkolny' else T(' Części się nie przenikają.')
        if zestaw.lot:
            q = {w.nazwa: wartosc(w) for w in wyniki(zestaw.lot)}
            tekst += (T("\nDo lotu około {0}, {1}, prędkość minimalna {2}. Prototyp nieoblatany.").format(q['Masa do lotu'], q['Obciążenie powierzchni'], q['Prędkość minimalna']))
            if zestaw.lot.get('latwosc'):
                tekst += '\n' + latwosc.podsumowanie(zestaw.lot['latwosc'])
        if zestaw.karta:
            tekst += T("\nSkala {0}.").format(karty.opis_skali(karty.skala_modelu(zestaw.karta, self.wymiary[0].value() * self.mnoznik.value())))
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
        self.naped.setCurrentText(ETYKIETY_NAPEDOW[p.naped])
        self._wyposazenie = {pole: getattr(p, pole) for pole in POLA_WYPOSAZENIA}
        self.na_tory.setChecked(p.wierny and p.funkcjonalny)
        self.kolo.setValue(p.kolo_mm)
        self.hybryda.setCurrentIndex(('skorupa', 'kanaly', 'hybryda', 'szkolny', 'szkolny_pelny').index(p.konstrukcja))
        self.skora.setValue(p.skora_mm)
        self.natarcie.setValue(p.natarcie_procent)
        for kontrolka, material in zip(self.materialy, (p.material_kadluba,p.material_skrzydel,p.material_ogona,p.material_mocowan)):
            kontrolka.setCurrentText(material)
        self.gramatura.setValue(p.poszycie_g_m2)
        self.podwozie.setChecked(p.podwozie)
        self.drukarka.setCurrentText(WLASNA)
        self.margines.setValue(0)
        self._synchronizuje = True
        for w, v in zip((*self.wymiary, *self.pole), (*p.wymiary_mm, *p.pole_mm)):
            w.setValue(v)
        self._synchronizuje = False
        for w, v in ((self.mnoznik, p.mnoznik), (self.os, p.os_mm), (self.luz, p.luz_mm),
                     (self.wersja_projektu, float(p.wersja))):
            w.setValue(v)
        for w, v in ((self.rc, p.funkcjonalny and not p.wierny), (self.podzial, p.podzial), (self.kolki, p.kolki),
                     (self.szczegoly, p.szczegoly)):
            w.setChecked(v)
        self._pokaz_gabaryt()
        if zestaw is None:
            self.pokaz_stan(T('Wczytano ustawienia z modelu wersji 0.4. Naciśnij „Zbuduj model”, żeby dostać '
                            'zestaw z gniazdami; stary dokument zostanie bez zmian.'), 'uwaga')
        else:
            self.pokaz_stan(T('Wczytano ustawienia otwartego modelu.'), 'ok')

    # --- pliki --------------------------------------------------------------

    def pokaz_dokumentacje(self):
        """Okno wspólne dla dodatków: widoki z modelu, części, montaż i zakupy. Instrukcja z rysunkiem każdego kroku zostaje obok."""
        self._wykonaj(self._pokaz_dokumentacje)

    def _pokaz_dokumentacje(self):
        from .. import dokumentacja_wspolna
        from ..dokumentacja_modelu import dokument_modelu
        projekt, zestaw = dokument.odczytaj(App.ActiveDocument)
        krok_po_kroku = (T('Instrukcja krok po kroku (HTML)…'), PODPOWIEDZI['instrukcja_krok_po_kroku'], self.zapisz_dokumentacje)
        dokumentacja_wspolna.pokaz(dokument_modelu(projekt, zestaw, opis_probnika(projekt.os_mm)), self, (krok_po_kroku,))

    def zapisz_dokumentacje(self):
        plik, _ = QtWidgets.QFileDialog.getSaveFileName(self, T('Zapisz instrukcję montażu'),
                                                       str(Path.home() / 'instrukcja.html'), 'HTML (*.html)')
        if plik:
            self._wykonaj(self._zapisz_dokumentacje, plik)

    def _zapisz_dokumentacje(self, plik):
        from ..instrukcja import instrukcja_html
        from ..granice import wymiary
        from ..raport import DRUK
        projekt, zestaw = dokument.odczytaj(App.ActiveDocument)
        wydruki = [('', n, len(c), wymiary(c[0].ksztalt), DRUK[c[0].druk].opis)
                   for n, c in zestaw.rodzaje().items()]
        Path(plik).write_text(instrukcja_html(projekt, zestaw, wydruki, opis_probnika(projekt.os_mm),
                                             samodzielna=True), encoding='utf-8')
        self.pokaz_stan(T("Zapisano instrukcję w {0}.").format(plik), 'ok')

    def zapisz_pliki(self):
        start = _pamiec().GetString('Katalog', str(Path.home()))
        folder = QtWidgets.QFileDialog.getExistingDirectory(self, T('Gdzie zapisać zestaw do druku'), start)
        if folder:
            _pamiec().SetString('Katalog', folder)
            self._wykonaj(self._zapisz_pliki, folder)

    def _zapisz_pliki(self, folder):
        self.pokaz_stan(T('Zapisuję pliki do druku i instrukcję…'))
        projekt, zestaw = dokument.odczytaj(App.ActiveDocument)
        cel, zapisany = eksportuj(zestaw, projekt, folder, self.format.currentText().lower())
        tekst = T("Zapisano w {0}. Zacznij od pliku instrukcja-{1}.html.").format(cel, zapisany.wersja)
        if zapisany.wersja != projekt.wersja:
            tekst += T(" Wersja {0} już istniała, więc zestaw dostał numer {1}.").format(projekt.wersja, zapisany.wersja)
        self.pokaz_stan(tekst, 'ok')

    # --- narzędzia ----------------------------------------------------------

    def _dodaj_podzespol(self, klucz):
        def wstaw():
            obiekt = dodaj(App.ActiveDocument or App.newDocument(T('Konstrukcja')), klucz)
            Gui.Selection.clearSelection()
            Gui.Selection.addSelection(obiekt)
            Gui.activeDocument().activeView().fitAll()
            self.pokaz_stan(T("Dodano: {0}. Wymiary zmienisz w panelu właściwości, grupa Modelarstwo.").format(obiekt.Label), 'ok')
        self._wykonaj(wstaw)

    def dodaj_probnik(self):
        def wstaw():
            doc = App.newDocument('Probnik')
            obiekt = doc.addObject('Part::Feature', 'ProbnikLuzu')
            obiekt.Label = T("Próbnik luzu na pręt Ø{0}").format(liczba_j(self.os.value()))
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
        _obserwator = _Obserwator()
        App.addDocumentObserver(_obserwator)
    pokaz_dok(_panel)
    _panel.odswiez()
    return _panel


def ukryj():
    if _panel is not None:
        _panel.hide()
