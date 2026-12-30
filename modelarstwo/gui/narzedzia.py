"""Okna pomocnicze: masa i czas druku, obliczenia lotu, wyposażenie RC, obliczenia RC."""
import FreeCAD as App
from PySide import QtCore, QtWidgets

from .. import bezpieczenstwo, dokument, katalog, latwosc, mechanika, raport, wyposazenie
from ..analiza import wyniki
from ..instrukcja_lotu import OSTRZEZENIE, opis_zakresu, wartosc
from ..modele import wymiary_kieszeni
from ..podzespoly import Podzespol
from ..zestaw import liczba
from . import styl
from .kontrolki import Liczba, Lista, przycisk
from .podpowiedzi import PODPOWIEDZI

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
        raise ValueError('Otwórz albo zbuduj model, żeby policzyć masę.')
    wiersze = raport.bom(_czesci(App.ActiveDocument))
    okno = QtWidgets.QDialog(rodzic)
    okno.setObjectName('ModelarstwoPanel')
    okno.setStyleSheet(styl.arkusz(styl.kolory()))
    okno.setWindowTitle('Masa i czas druku')
    okno.resize(460, 480)
    uklad = QtWidgets.QVBoxLayout(okno)
    masa, czas = sum(w['masa_g'] for w in wiersze), sum(w['czas_h'] for w in wiersze)
    materialy = ', '.join(dict.fromkeys(w['material'] for w in wiersze))
    podsumowanie = QtWidgets.QLabel(f'Razem około {masa:.0f} g i {liczba(round(czas, 1))} h wytłaczania ({materialy}), bez podpór '
                                    'i ruchów jałowych. Ustawienia druku każdej części podaje instrukcja.')
    podsumowanie.setWordWrap(True)
    uklad.addWidget(podsumowanie)
    tabela = QtWidgets.QTableWidget(len(wiersze), 3)
    tabela.setHorizontalHeaderLabels(['Część', 'Masa [g]', 'Czas [h]'])
    tabela.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
    for i, w in enumerate(wiersze):
        for j, tekst in enumerate((w['nazwa'], liczba(round(w['masa_g'], 1)), liczba(w['czas_h']))):
            tabela.setItem(i, j, QtWidgets.QTableWidgetItem(tekst))
    tabela.horizontalHeader().setSectionResizeMode(0, QtWidgets.QHeaderView.Stretch)
    uklad.addWidget(tabela)
    okno.show()
    return okno


# Grupa → (pole projektu z kluczem, pole projektu z liczbami, katalog, [(klucz podpowiedzi, etykieta, jednostka)]).
_MM, _G = ' mm', ' g'
GRUPY_WYPOSAZENIA = (
    ('Serwo', 'serwo', 'serwo_wlasne', wyposazenie.SERWA, (
        ('serwo_dlugosc', 'Długość korpusu', _MM), ('serwo_grubosc', 'Grubość', _MM),
        ('serwo_wysokosc', 'Wysokość korpusu', _MM), ('serwo_uszy', 'Długość z uszami', _MM),
        ('serwo_pod_uszami', 'Od dna do uszu', _MM), ('serwo_masa', 'Masa', _G))),
    ('Odbiornik', 'odbiornik', 'odbiornik_wlasny', wyposazenie.ODBIORNIKI, (
        ('odbiornik_dlugosc', 'Długość', _MM), ('odbiornik_szerokosc', 'Szerokość', _MM),
        ('odbiornik_wysokosc', 'Wysokość', _MM), ('odbiornik_masa', 'Masa', _G))),
    ('Akumulator', 'akumulator', 'akumulator_wlasny', wyposazenie.AKUMULATORY, (
        ('akumulator_dlugosc', 'Długość', _MM), ('akumulator_szerokosc', 'Szerokość', _MM),
        ('akumulator_wysokosc', 'Wysokość', _MM), ('akumulator_masa', 'Masa', _G))),
)
# Podpowiedzi list wyboru; klucze wypisane w całości, żeby test spójności widział ich użycie.
KLUCZE_LIST = {'serwo': 'wyp_serwo', 'odbiornik': 'wyp_odbiornik', 'akumulator': 'wyp_akumulator'}
POLA_SILNIKA = (
    ('silnik_srednica', 'Średnica silnika', _MM), ('silnik_dlugosc', 'Długość silnika', _MM), ('silnik_masa', 'Masa', _G),
    ('silnik_rozstaw_1', 'Rozstaw otworów 1', _MM), ('silnik_rozstaw_2', 'Rozstaw otworów 2', _MM),
    ('silnik_sruba', 'Średnica śruby', _MM), ('silnik_smiglo', 'Średnica śmigła', _MM),
    ('silnik_ciag', 'Ciąg statyczny', _G), ('silnik_moc', 'Moc elektryczna', ' W'))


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
        self.setWindowTitle('Wyposażenie RC')
        self._wybor = dict(wybor)
        self._listy, self._liczby = {}, {}
        uklad = QtWidgets.QVBoxLayout(self)
        wstep = QtWidgets.QLabel('Kieszenie, komora i wyważenie modelu dopasują się do tych wymiarów. Części z katalogu '
                                 'mają wymiary z kart sprzedawców; własne zmierz suwmiarką i zważ.')
        wstep.setWordWrap(True)
        uklad.addWidget(wstep)
        siatka = QtWidgets.QGridLayout()
        uklad.addLayout(siatka)
        for kolumna, (tytul, pole, pole_liczb, katalog_czesci, opisy) in enumerate(GRUPY_WYPOSAZENIA):
            self._grupa(siatka, kolumna, tytul, pole, pole_liczb, opisy)
        self._silnik(siatka, len(GRUPY_WYPOSAZENIA))
        zrodla = QtWidgets.QLabel('Źródła wymiarów: ' + '; '.join(wyposazenie.ZRODLA_CZESCI) + '.')
        zrodla.setWordWrap(True)
        zrodla.setProperty('rola', 'podpis')
        uklad.addWidget(zrodla)
        przyciski = QtWidgets.QHBoxLayout()
        przyciski.addWidget(przycisk('wyposazenie_zatwierdz', 'Zastosuj', self.accept))
        przyciski.addWidget(przycisk('wyposazenie_anuluj', 'Anuluj', self.reject))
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
        formularz = self._kolumna(siatka, kolumna, 'Własny silnik')
        uwaga = QtWidgets.QLabel('Używany, gdy w panelu wybierzesz napęd „Własny silnik”.')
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

    NAGLOWKI = ('Wielkość', 'Wynik', 'Zalecane', 'Wzór', 'Źródło')

    def __init__(self, rodzic, lot):
        super().__init__(rodzic)
        self.setObjectName('ModelarstwoPanel')
        self.setStyleSheet(styl.arkusz(styl.kolory()))
        self.setWindowTitle('Obliczenia lotu')
        self.resize(980, 520)
        uklad = QtWidgets.QVBoxLayout(self)
        uklad.addWidget(self._akapit(
            f'Środek ciężkości: {lot["srodek_od_natarcia_mm"]:.0f} mm za przednią krawędzią skrzydła, przy kadłubie. '
            f'Środek akumulatora: {lot["akumulator_mm"]:.0f} mm za płytą silnika.'))
        uklad.addWidget(self._tabela(wyniki(lot)))
        if lot.get('latwosc'):
            uklad.addWidget(self._akapit(latwosc.podsumowanie(lot['latwosc']) + ' Oceny cząstkowe: ' + '; '.join(
                f'{k["nazwa"].lower()} {("trudno", "średnio", "łatwo")[k["punkty"]]}' for k in lot['latwosc']['kryteria']) + '.'))
        for uwaga in lot['uwagi']:
            uklad.addWidget(self._akapit(uwaga))
        uklad.addWidget(self._akapit(OSTRZEZENIE))
        zamknij = QtWidgets.QPushButton('Zamknij')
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
            wynik = wartosc(q) if q.w_normie else f'{wartosc(q)}  poza normą'
            for j, tekst in enumerate((q.nazwa, wynik, opis_zakresu(q), q.wzor, q.zrodlo)):
                tabela.setItem(i, j, QtWidgets.QTableWidgetItem(tekst))
        tabela.resizeColumnsToContents()
        tabela.setColumnWidth(3, min(260, tabela.columnWidth(3)))
        tabela.horizontalHeader().setSectionResizeMode(len(self.NAGLOWKI) - 1, QtWidgets.QHeaderView.Stretch)
        return tabela


class OknoObliczen(QtWidgets.QDialog):
    """Wyniki zmieniają się razem z wartościami, bez przycisku „Oblicz”."""

    POLA = (('obroty', 'Obroty silnika', 10000, ' obr/min'), ('przelozenie', 'Przełożenie', 10, ' : 1'),
            ('srednica_kola', 'Średnica koła', 30, ' mm'), ('kat', 'Skręt koła wewnętrznego', 30, '°'),
            ('rozstaw_osi', 'Rozstaw osi', 115, ' mm'), ('rozstaw_kol', 'Rozstaw kół', 64, ' mm'),
            ('ciag', 'Ciąg silnika', 500, ' g'), ('masa', 'Masa modelu', 400, ' g'),
            ('podz_dlugosc', 'Podzespół: długość', 40, ' mm'), ('podz_szerokosc', 'Podzespół: szerokość', 20, ' mm'),
            ('podz_wysokosc', 'Podzespół: wysokość', 10, ' mm'))

    def __init__(self, rodzic, model, wymiary):
        super().__init__(rodzic)
        self.setObjectName('ModelarstwoPanel')
        self.setStyleSheet(styl.arkusz(styl.kolory()))
        self.setWindowTitle('Obliczenia RC')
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
        zamknij = QtWidgets.QPushButton('Zamknij')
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
        linie = [f'Prędkość teoretyczna: {liczba(round(predkosc, 1))} km/h, bez poślizgu i oporów.',
                 f'Koło zewnętrzne powinno skręcić o {liczba(round(zewn, 1))}°.',
                 f"Ciąg do masy: {liczba(mechanika.stosunek_ciag_masa(w['ciag'], w['masa']))}.",
                 self._miejsce(w)]
        typ = katalog.MODELE.get(self.model, ('', ''))[1]
        linie += bezpieczenstwo.ostrzezenia_rc(typ, self.wymiary, w['masa'])
        self.wynik.setText('\n'.join(linie))

    def _miejsce(self, w):
        kieszen = wymiary_kieszeni(katalog.MODELE[self.model][1], *self.wymiary) if self.model else None
        if kieszen is None:
            return 'Wybrany model nie ma kieszeni na wyposażenie.'
        p = Podzespol('Własny', w['podz_dlugosc'], w['podz_szerokosc'], w['podz_wysokosc'], 1)
        opis = ' × '.join(f'{x:.0f}' for x in kieszen)
        return f"Kieszeń modelu ma {opis} mm: podzespół {'mieści się' if p.miesci_sie(kieszen) else 'NIE mieści się'}."
