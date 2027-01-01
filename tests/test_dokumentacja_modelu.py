"""Dokumentacja modelu we wspólnym układzie dodatków SQ2KRR: części, montaż i zakupy z tego samego zestawu co pliki do druku."""
import os
import tempfile
import unittest

try:
    import FreeCAD as App
    from modelarstwo import dokumentacja_wspolna
    from modelarstwo.dokumentacja_modelu import dokument_modelu
    from modelarstwo.instrukcja import OSTRZEZENIE, zakupy
    from modelarstwo.projekt import Projekt
except ImportError:
    App = None

from modelarstwo.katalog import MODELE

OKNO = bool(App and App.GuiUp)
if OKNO:
    from PySide import QtWidgets
MODEL = 'Samochód klasyczny'


def projekt():
    return Projekt(MODEL, tuple(MODELE[MODEL][2:5]), podzial=False)


@unittest.skipUnless(App, 'Wymaga FreeCAD')
class TestDokumentuModelu(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.projekt = projekt()
        cls.zestaw = cls.projekt.zbuduj()
        cls.dokument = dokument_modelu(cls.projekt, cls.zestaw, 'Pasuje otwór 3,2.')

    def test_kazdy_rodzaj_czesci_i_kazdy_zakup_z_bryla_ma_pozycje(self):
        rodzaje, kupne = self.zestaw.rodzaje(), [k for k in self.zestaw.kupne if k.ksztalt]
        self.assertEqual(len(self.dokument.czesci), len(rodzaje) + len(kupne))
        for czesc, sztuki in zip(self.dokument.czesci, rodzaje.values()):
            self.assertEqual(czesc.ilosc, len(sztuki))
            self.assertEqual(czesc.pochodzenie, 'druk')
            self.assertAlmostEqual(czesc.bryla.Volume, sum(c.ksztalt.Volume for c in sztuki), delta=1e-3)
        self.assertTrue(all(c.pochodzenie == 'zakup' for c in self.dokument.czesci[len(rodzaje):]))

    def test_widok_rozstrzelony_bierze_rozsuniecia_z_zestawu(self):
        # Własne rozsunięcia dodatku są sprawdzone na kolizje przy składaniu; wspólny moduł nie zgaduje ich od nowa.
        ruchome = [(d, c) for d, c in zip(self.dokument.czesci, (s[0] for s in self.zestaw.rodzaje().values())) if any(c.rozsun)]
        self.assertTrue(ruchome)
        for pozycja, czesc in ruchome:
            przesuniecie = pozycja.rozsunieta.BoundBox.Center - pozycja.bryla.BoundBox.Center
            self.assertGreater(przesuniecie.Length, 1.0, pozycja.nazwa)

    def test_montaz_zakupy_i_ostrzezenie_pochodza_z_zestawu(self):
        self.assertEqual(self.dokument.kroki, [k.opis for k in self.zestaw.kroki])
        (_, naglowki, wiersze), = self.dokument.tabele
        self.assertEqual(len(naglowki), 3)
        self.assertEqual(len(wiersze), len(zakupy(self.zestaw)))
        self.assertEqual(self.dokument.uwagi[-1], OSTRZEZENIE)
        self.assertIn('Pasuje otwór 3,2.', self.dokument.uwagi[0])

    def test_przekroj_idzie_wzdluz_modelu(self):
        punkt, normalna = self.dokument.ciecie
        self.assertEqual(tuple(normalna), (0.0, -1.0, 0.0))
        gabaryt = dokumentacja_wspolna._gabaryt(self.dokument.czesci)
        self.assertAlmostEqual(punkt.y, gabaryt.Center.y, places=6)

    def test_tresc_ma_staly_uklad_rozdzialow(self):
        rysunki = {'zlozenie': 'a.png', 'rozstrzelony': 'b.png', 'wnetrze': 'c.png', 'ciecie_brylowe': True}
        tytuly = [t for t, _ in dokumentacja_wspolna.rozdzialy(self.dokument, rysunki)]
        napis = dokumentacja_wspolna.napis
        oczekiwane = [napis(k) for k in ('zlozenie', 'czesci', 'rozstrzelony', 'wnetrze', 'ustawienia', 'montaz')]
        self.assertEqual(tytuly[:6], oczekiwane)
        self.assertEqual(tytuly[-1], napis('uwagi'))

    @unittest.skipUnless(OKNO, 'Rysunki wymagają okna FreeCAD')
    def test_rysunki_i_pliki(self):
        poprzedni = App.ActiveDocument
        widoki = dokumentacja_wspolna.obrazy(self.dokument)
        self.assertIs(App.ActiveDocument, poprzedni)
        for klucz in ('zlozenie', 'rozstrzelony', 'wnetrze'):
            self.assertGreater(widoki[klucz].width(), 1000, klucz)
        with tempfile.TemporaryDirectory() as folder:
            pdf, strona = os.path.join(folder, 'model.pdf'), os.path.join(folder, 'model.html')
            dokumentacja_wspolna.zapisz_pdf(self.dokument, pdf, widoki)
            dokumentacja_wspolna.zapisz_html(self.dokument, strona, widoki)
            self.assertGreater(os.path.getsize(pdf), 20000)
            with open(strona, encoding='utf-8') as plik:
                tresc = plik.read()
        self.assertIn(self.dokument.tytul, tresc)
        self.assertEqual(tresc.count('data:image/png;base64,'), 3)


@unittest.skipUnless(OKNO, 'Wymaga okna FreeCAD')
class TestPanelu(unittest.TestCase):
    """Panel w standardzie SQ2KRR: wspólny przełącznik trybu, numerowane kroki, rysunki w liście modeli, opisy wszystkich kontrolek."""

    @classmethod
    def setUpClass(cls):
        from modelarstwo.gui import panel
        panel.pokaz()
        cls.panel = panel._panel

    def test_tryb_prosty_numeruje_kroki_a_zaawansowany_pokazuje_wszystkie_sekcje(self):
        p = self.panel
        p.ustaw_tryb(False)
        self.assertEqual([k._krok[1] for k in p._kroki if not k.isHidden()], [1, 2, 3])
        p.ustaw_tryb(True)
        widoczne = [k._krok for k in p._kroki if not k.isHidden()]
        self.assertEqual(len(widoczne), len(p._kroki))
        self.assertEqual({k[1] for k in widoczne}, {0})
        self.assertTrue(p.zaawansowany.isChecked() and not p.prosty.isChecked())
        p.ustaw_tryb(False)

    def test_kazda_kontrolka_ma_opis_w_obu_trybach(self):
        from modelarstwo.panel_wspolny import bez_podpowiedzi
        for zaawansowany in (False, True):
            self.panel.ustaw_tryb(zaawansowany)
            self.assertEqual(bez_podpowiedzi(self.panel), [], zaawansowany)
        self.panel.ustaw_tryb(False)

    def test_lista_modeli_ma_rysunki(self):
        lista = self.panel.model
        self.assertGreater(lista.count(), 5)
        self.assertTrue(all(not lista.itemIcon(i).isNull() for i in range(lista.count())))

    def test_glowny_przycisk_stoi_nad_spokojnymi_a_dokumentacja_czeka_na_model(self):
        p = self.panel
        stopka = next(u for u in p.findChildren(QtWidgets.QVBoxLayout) if u.indexOf(p.zbuduj) >= 0)
        pod_glownym = [stopka.itemAt(i).layout() for i in range(stopka.indexOf(p.zbuduj) + 1, stopka.count())]
        przyciski = [rzad.itemAt(i).widget() for rzad in pod_glownym for i in range(rzad.count())]
        self.assertEqual(przyciski, [p.zmien, p.rozloz, p.zapisz, p.dokumentacja])
        if not p.zapisz.isEnabled():
            self.assertFalse(p.dokumentacja.isEnabled())


if __name__ == '__main__':
    unittest.main()
