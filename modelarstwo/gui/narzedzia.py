"""Okna pomocnicze: masa i czas druku, obliczenia lotu, wyposażenie RC, obliczenia RC."""
import FreeCAD as App
from PySide import QtCore, QtWidgets

from .. import bezpieczenstwo, dokument, katalog, latwosc, mechanika, raport, wyposazenie
from ..analiza import wyniki
from ..instrukcja_lotu import OSTRZEZENIE, opis_zakresu, wartosc
from ..modele import wymiary_kieszeni
from ..podzespoly import Podzespol
from ..zestaw import liczba_j
from . import styl
from .kontrolki import Liczba, Lista, przycisk
from .podpowiedzi import PODPOWIEDZI
from ..jezyk import T, Tn

__all__ = ['OknoObliczen', 'OknoLotu', 'OknoWyposazenia', 'raport_dokumentu']


def _czesci(doc):
    if dokument.czy_projekt(doc):
        zestaw = dokument.odczytaj(doc)[1]
        if zestaw is not None:
            return [(c.nazwa, c.ksztalt, c.druk) for c in zestaw.czesci]
    return [(o.Label, o.Shape) for o in doc.Objects
            if o.isDerivedFrom('Part::Feature') and not o.Shape.isNull() and o.Shape.Solids]


def raport_dokumentu(rodzic):
    """Tabela mas i czasów dla części otwartego dokumentu."""
    if App.ActiveDocument is None or not _czesci(App.ActiveDocument):
        raise ValueError(T('Otwórz albo zbuduj model, żeby policzyć masę.'))
    wiersze = raport.bom(_czesci(App.ActiveDocument))
    okno = QtWidgets.QDialog(rodzic)
    okno.setObjectName('ModelarstwoPanel')
    okno.setStyleSheet(styl.arkusz(styl.kolory()))
    okno.setWindowTitle(T('Masa i czas druku'))
    okno.resize(460, 480)
    uklad = QtWidgets.QVBoxLayout(okno)
    masa, czas = sum(w['masa_g'] for w in wiersze), sum(w['czas_h'] for w in wiersze)
    materialy = ', '.join(dict.fromkeys(w['material'] for w in wiersze))
    podsumowanie = QtWidgets.QLabel(T("Razem około {0:.0f} g i {1} h wytłaczania ({2}), bez podpór i ruchów jałowych. Ustawienia druku każdej części podaje instrukcja.").format(masa, liczba_j(round(czas, 1)), materialy))
    podsumowanie.setWordWrap(True)
    uklad.addWidget(podsumowanie)
    tabela = QtWidgets.QTableWidget(len(wiersze), 3)
    tabela.setHorizontalHeaderLabels([T('Część'), T('Masa [g]'), T('Czas [h]')])
    tabela.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
    for i, w in enumerate(wiersze):
        for j, tekst in enumerate((Tn(w['nazwa']), liczba_j(round(w['masa_g'], 1)), liczba_j(w['czas_h']))):
            tabela.setItem(i, j, QtWidgets.QTableWidgetItem(tekst))
    tabela.horizontalHeader().setSectionResizeMode(0, QtWidgets.QHeaderView.Stretch)
    uklad.addWidget(tabela)
    okno.show()
    return okno


# Grupa → (pole projektu z kluczem, pole projektu z liczbami, katalog, [(klucz podpowiedzi, etykieta, jednostka)]).
_MM, _G = ' mm', ' g'
GRUPY_WYPOSAZENIA = (
    (T('Serwo'), 'serwo', 'serwo_wlasne', wyposazenie.SERWA, (
        ('serwo_dlugosc', T('Długość korpusu'), _MM), ('serwo_grubosc', T('Grubość'), _MM),
        ('serwo_wysokosc', T('Wysokość korpusu'), _MM), ('serwo_uszy', T('Długość z uszami'), _MM),
        ('serwo_pod_uszami', T('Od dna do uszu'), _MM), ('serwo_masa', T('Masa'), _G))),
    (T('Odbiornik'), 'odbiornik', 'odbiornik_wlasny', wyposazenie.ODBIORNIKI, (
        ('odbiornik_dlugosc', T('Długość'), _MM), ('odbiornik_szerokosc', T('Szerokość'), _MM),
        ('odbiornik_wysokosc', T('Wysokość'), _MM), ('odbiornik_masa', T('Masa'), _G))),
    (T('Akumulator'), 'akumulator', 'akumulator_wlasny', wyposazenie.AKUMULATORY, (
        ('akumulator_dlugosc', T('Długość'), _MM), ('akumulator_szerokosc', T('Szerokość'), _MM),
        ('akumulator_wysokosc', T('Wysokość'), _MM), ('akumulator_masa', T('Masa'), _G))),
)
# Podpowiedzi list wyboru; klucze wypisane w całości, żeby test spójności widział ich użycie.
KLUCZE_LIST = {'serwo': 'wyp_serwo', 'odbiornik': 'wyp_odbiornik', 'akumulator': 'wyp_akumulator'}
POLA_SILNIKA = (
    ('silnik_srednica', T('Średnica silnika'), _MM), ('silnik_dlugosc', T('Długość silnika'), _MM), ('silnik_masa', T('Masa'), _G),
    ('silnik_rozstaw_1', T('Rozstaw otworów 1'), _MM), ('silnik_rozstaw_2', T('Rozstaw otworów 2'), _MM),
    ('silnik_sruba', T('Średnica śruby'), _MM), ('silnik_smiglo', T('Średnica śmigła'), _MM),
    ('silnik_ciag', T('Ciąg statyczny'), _G), ('silnik_moc', T('Moc elektryczna'), ' W'))


def _liczby_z_katalogu(element):
    """Liczby w kolejności pól okna dla części katalogowej."""
    if isinstance(element, wyposazenie.Serwo):
        return (*element.wymiary, element.uszy, element.pod_uszami, element.masa_g)
    return (*element.wymiary, element.masa_g)


class OknoWyposazenia(QtWidgets.QDialog):
    """Wybór serw, odbiornika i akumulatora z katalogu albo wpisanie własnych wymiarów."""

    def __init__(self, rodzic, wybor):
        super().__init__(rodzic)
        self.setObjectName('ModelarstwoPanel')
        self.setStyleSheet(styl.arkusz(styl.kolory()))
        self.setWindowTitle(T('Wyposażenie RC'))
        self._wybor = dict(wybor)
        self._listy, self._liczby = {}, {}
        uklad = QtWidgets.QVBoxLayout(self)
        wstep = QtWidgets.QLabel(T('Kieszenie, komora i wyważenie modelu dopasują się do tych wymiarów. Części z katalogu '
                                 'mają wymiary z kart sprzedawców; własne zmierz suwmiarką i zważ.'))
        wstep.setWordWrap(True)
        uklad.addWidget(wstep)
        siatka = QtWidgets.QGridLayout()
        uklad.addLayout(siatka)
        for kolumna, (tytul, pole, pole_liczb, katalog_czesci, opisy) in enumerate(GRUPY_WYPOSAZENIA):
            self._grupa(siatka, kolumna, tytul, pole, pole_liczb, opisy)
        self._silnik(siatka, len(GRUPY_WYPOSAZENIA))
        zrodla = QtWidgets.QLabel(T('Źródła wymiarów: ') + '; '.join(wyposazenie.ZRODLA_CZESCI) + '.')
        zrodla.setWordWrap(True)
        zrodla.setProperty('rola', 'podpis')
        uklad.addWidget(zrodla)
        przyciski = QtWidgets.QHBoxLayout()
        przyciski.addWidget(przycisk('wyposazenie_zatwierdz', T('Zastosuj'), self.accept))
        przyciski.addWidget(przycisk('wyposazenie_anuluj', T('Anuluj'), self.reject))
        uklad.addLayout(przyciski)
        for pole in self._listy:
            self._pokaz_wymiary(pole)

    def _kolumna(self, siatka, kolumna, tytul):
        ramka = QtWidgets.QGroupBox(tytul)
        formularz = QtWidgets.QFormLayout(ramka)
        siatka.addWidget(ramka, 0, kolumna)
        return formularz

    def _grupa(self, siatka, kolumna, tytul, pole, pole_liczb, opisy):
        formularz = self._kolumna(siatka, kolumna, tytul)
        etykiety = wyposazenie.ETYKIETY[pole]
        lista = Lista(KLUCZE_LIST[pole], list(etykiety.values()))
        lista.setCurrentIndex(list(etykiety).index(self._wybor[pole]))
        formularz.addRow(lista)
        self._listy[pole] = lista
        self._liczby[pole_liczb] = [Liczba(klucz, 0.1, 2000, v, jednostka, 1, 0.5)
                                    for (klucz, _, jednostka), v in zip(opisy, self._wybor[pole_liczb])]
        for (_, etykieta, _), kontrolka in zip(opisy, self._liczby[pole_liczb]):
            formularz.addRow(etykieta, kontrolka)
        lista.currentIndexChanged.connect(lambda *_: self._pokaz_wymiary(pole))

    def _silnik(self, siatka, kolumna):
        formularz = self._kolumna(siatka, kolumna, T('Własny silnik'))
        uwaga = QtWidgets.QLabel(T('Używany, gdy w panelu wybierzesz napęd „Własny silnik”.'))
        uwaga.setWordWrap(True)
        formularz.addRow(uwaga)
        self._liczby['silnik_wlasny'] = [Liczba(klucz, 0.1, 5000, v, jednostka, 1, 0.5)
                                         for (klucz, _, jednostka), v in zip(POLA_SILNIKA, self._wybor['silnik_wlasny'])]
        for (_, etykieta, _), kontrolka in zip(POLA_SILNIKA, self._liczby['silnik_wlasny']):
            formularz.addRow(etykieta, kontrolka)

    def _klucz(self, pole):
        return list(wyposazenie.ETYKIETY[pole])[self._listy[pole].currentIndex()]

    def _pokaz_wymiary(self, pole):
        """Część z katalogu pokazuje swoje wymiary bez możliwości zmiany; własną wpisuje użytkownik."""
        _, _, pole_liczb, czesci, _ = next(g for g in GRUPY_WYPOSAZENIA if g[1] == pole)
        klucz = self._klucz(pole)
        wlasne = klucz == wyposazenie.WLASNE
        liczby = self._wybor[pole_liczb] if wlasne or klucz not in czesci else _liczby_z_katalogu(czesci[klucz])
        for kontrolka, v in zip(self._liczby[pole_liczb], liczby):
            # Akumulator „z zestawu napędowego” zależy od napędu, więc tu nie ma czego pokazać.
            kontrolka.setEnabled(wlasne)
            kontrolka.setValue(v)

    def wybor(self):
        """Pola projektu po zatwierdzeniu okna."""
        wynik = dict(self._wybor)
        for _, pole, pole_liczb, _, _ in GRUPY_WYPOSAZENIA:
            wynik[pole] = self._klucz(pole)
            if wynik[pole] == wyposazenie.WLASNE:
                wynik[pole_liczb] = tuple(k.value() for k in self._liczby[pole_liczb])
        wynik['silnik_wlasny'] = tuple(k.value() for k in self._liczby['silnik_wlasny'])
        return wynik


class OknoLotu(QtWidgets.QDialog):
    """Obliczenia zapisane przy budowie modelu, razem ze wzorami i źródłami."""

    NAGLOWKI = (T('Wielkość'), T('Wynik'), T('Zalecane'), T('Wzór'), T('Źródło'))

    def __init__(self, rodzic, lot):
        super().__init__(rodzic)
        self.setObjectName('ModelarstwoPanel')
        self.setStyleSheet(styl.arkusz(styl.kolory()))
        self.setWindowTitle(T('Obliczenia lotu'))
        self.resize(980, 520)
        uklad = QtWidgets.QVBoxLayout(self)
        uklad.addWidget(self._akapit(
            T("Środek ciężkości: {0:.0f} mm za przednią krawędzią skrzydła, przy kadłubie. Środek akumulatora: {1:.0f} mm za płytą silnika.").format(lot["srodek_od_natarcia_mm"], lot["akumulator_mm"])))
        uklad.addWidget(self._tabela(wyniki(lot)))
        if lot.get('latwosc'):
            uklad.addWidget(self._akapit(latwosc.podsumowanie(lot['latwosc']) + T(' Oceny cząstkowe: ') + '; '.join(
                f'{k["nazwa"].lower()} {(T("trudno"), T("średnio"), T("łatwo"))[k["punkty"]]}' for k in lot['latwosc']['kryteria']) + '.'))
        for uwaga in lot['uwagi']:
            uklad.addWidget(self._akapit(uwaga))
        uklad.addWidget(self._akapit(OSTRZEZENIE))
        zamknij = QtWidgets.QPushButton(T('Zamknij'))
        zamknij.setObjectName('zamknij')
        zamknij.setToolTip(PODPOWIEDZI['zamknij'])
        zamknij.clicked.connect(self.accept)
        uklad.addWidget(zamknij)

    @staticmethod
    def _akapit(tekst):
        w = QtWidgets.QLabel(tekst)
        w.setWordWrap(True)
        return w

    def _tabela(self, lista):
        tabela = QtWidgets.QTableWidget(len(lista), len(self.NAGLOWKI))
        tabela.setHorizontalHeaderLabels(self.NAGLOWKI)
        tabela.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        tabela.setSelectionMode(QtWidgets.QAbstractItemView.NoSelection)
        tabela.setFocusPolicy(QtCore.Qt.NoFocus)
        tabela.verticalHeader().hide()
        # Długi wzór i źródło zawijają się, a wiersz rośnie razem z nimi.
        tabela.verticalHeader().setSectionResizeMode(QtWidgets.QHeaderView.ResizeToContents)
        for i, q in enumerate(lista):
            wynik = wartosc(q) if q.w_normie else T("{0}  poza normą").format(wartosc(q))
            for j, tekst in enumerate((T(q.nazwa), wynik, opis_zakresu(q), q.wzor, q.zrodlo)):
                tabela.setItem(i, j, QtWidgets.QTableWidgetItem(tekst))
        tabela.resizeColumnsToContents()
        tabela.setColumnWidth(3, min(260, tabela.columnWidth(3)))
        tabela.horizontalHeader().setSectionResizeMode(len(self.NAGLOWKI) - 1, QtWidgets.QHeaderView.Stretch)
        return tabela


class OknoObliczen(QtWidgets.QDialog):
    """Wyniki zmieniają się razem z wartościami, bez przycisku „Oblicz”."""

    POLA = (('obroty', T('Obroty silnika'), 10000, T(' obr/min')), ('przelozenie', T('Przełożenie'), 10, ' : 1'),
            ('srednica_kola', T('Średnica koła'), 30, ' mm'), ('kat', T('Skręt koła wewnętrznego'), 30, '°'),
            ('rozstaw_osi', T('Rozstaw osi'), 115, ' mm'), ('rozstaw_kol', T('Rozstaw kół'), 64, ' mm'),
            ('ciag', T('Ciąg silnika'), 500, ' g'), ('masa', T('Masa modelu'), 400, ' g'),
            ('podz_dlugosc', T('Podzespół: długość'), 40, ' mm'), ('podz_szerokosc', T('Podzespół: szerokość'), 20, ' mm'),
            ('podz_wysokosc', T('Podzespół: wysokość'), 10, ' mm'))

    def __init__(self, rodzic, model, wymiary):
        super().__init__(rodzic)
        self.setObjectName('ModelarstwoPanel')
        self.setStyleSheet(styl.arkusz(styl.kolory()))
        self.setWindowTitle(T('Obliczenia RC'))
        self.model, self.wymiary = model, wymiary
        formularz = QtWidgets.QFormLayout(self)
        self.pola = {}
        for klucz, etykieta, domyslna, jednostka in self.POLA:
            w = QtWidgets.QDoubleSpinBox()
            w.setLocale(QtCore.QLocale('pl_PL'))
            w.setDecimals(1)
            w.setRange(0.1, 89 if klucz == 'kat' else 100000)
            w.setValue(self._z_modelu(klucz, domyslna))
            w.setSuffix(jednostka)
            w.setObjectName(klucz)
            w.setToolTip(PODPOWIEDZI[klucz])
            w.valueChanged.connect(self.przelicz)
            self.pola[klucz] = w
            formularz.addRow(etykieta, w)
        self.wynik = QtWidgets.QLabel()
        self.wynik.setObjectName('stan')
        self.wynik.setWordWrap(True)
        self.wynik.setMinimumWidth(360)
        formularz.addRow(self.wynik)
        zamknij = QtWidgets.QPushButton(T('Zamknij'))
        zamknij.setObjectName('zamknij')
        zamknij.setToolTip(PODPOWIEDZI['zamknij'])
        zamknij.clicked.connect(self.accept)
        formularz.addRow(zamknij)
        self.przelicz()

    def _z_modelu(self, klucz, domyslna):
        """Wymiary podwozia bierzemy z wybranego samochodu, jeśli nim jest."""
        from ..samochod import TYPY, _Wymiary
        typ = katalog.MODELE.get(self.model, ('', ''))[1]
        if typ not in TYPY:
            return domyslna
        w = _Wymiary(TYPY[typ], *self.wymiary, 3.0, 0.15, False)
        x1, x2 = w.osie_x()
        return {'srednica_kola': 2 * w.r, 'rozstaw_osi': x2 - x1,
                'rozstaw_kol': w.b - 2 - w.szer_kola}.get(klucz, domyslna)

    def przelicz(self, *_):
        w = {k: p.value() for k, p in self.pola.items()}
        predkosc = mechanika.predkosc_kmh(w['obroty'], w['przelozenie'], w['srednica_kola'])
        zewn = mechanika.ackermann(w['rozstaw_osi'], w['rozstaw_kol'], w['kat'])
        linie = [T("Prędkość teoretyczna: {0} km/h, bez poślizgu i oporów.").format(liczba_j(round(predkosc, 1))),
                 T("Koło zewnętrzne powinno skręcić o {0}°.").format(liczba_j(round(zewn, 1))),
                 T("Ciąg do masy: {0}.").format(liczba_j(mechanika.stosunek_ciag_masa(w['ciag'], w['masa']))),
                 self._miejsce(w)]
        typ = katalog.MODELE.get(self.model, ('', ''))[1]
        linie += bezpieczenstwo.ostrzezenia_rc(typ, self.wymiary, w['masa'])
        self.wynik.setText('\n'.join(linie))

    def _miejsce(self, w):
        kieszen = wymiary_kieszeni(katalog.MODELE[self.model][1], *self.wymiary) if self.model else None
        if kieszen is None:
            return T('Wybrany model nie ma kieszeni na wyposażenie.')
        p = Podzespol(T('Własny'), w['podz_dlugosc'], w['podz_szerokosc'], w['podz_wysokosc'], 1)
        opis = ' × '.join(f'{x:.0f}' for x in kieszen)
        return T("Kieszeń modelu ma {0} mm: podzespół {1}.").format(opis, T('mieści się') if p.miesci_sie(kieszen) else T('NIE mieści się'))
