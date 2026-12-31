"""Podział, orientacja, pliki i dokument – w prawdziwym FreeCAD."""
import csv
from pathlib import Path
import tempfile
import unittest

try:
    import FreeCAD as App
    import Part
    from modelarstwo import dokument, kolizje
    from modelarstwo.ciecie import dziel, przetnij
    from modelarstwo.eksport import eksportuj, nazwa_pliku
    from modelarstwo.granice import granice, objetosc, wymiary
    from modelarstwo.orientacja import optymalna_orientacja
    from modelarstwo.probnik import LUZY, probnik_luzu
except ImportError:
    App = None

from modelarstwo.katalog import MODELE
from modelarstwo.projekt import Projekt

A1_MINI = (170, 170, 170)


def projekt(nazwa, **opcje):
    return Projekt(nazwa, MODELE[nazwa][2:], pole_mm=A1_MINI, **opcje)


@unittest.skipUnless(App, 'Wymaga FreeCAD')
class TestPodzial(unittest.TestCase):
    def test_zwykla_bryla(self):
        s = Part.makeBox(400, 60, 30)
        cz = dziel([('Test', s)], A1_MINI)
        self.assertEqual(len(cz), 3)
        self.assertAlmostEqual(sum(q.Volume for _, q in cz), s.Volume)

    def test_dwa_kolki_na_styk(self):
        """Jeden okrągły kołek pozwala segmentom obrócić się względem siebie."""
        cz = dziel([('Test', Part.makeBox(400, 60, 30))], A1_MINI, True)
        self.assertEqual(len(cz), 3 + 2 * 2)
        self.assertEqual(kolizje.sprawdz_kolizje(cz), [])

    def test_podzial_w_dwoch_osiach(self):
        cz = dziel([('Test', Part.makeBox(300, 300, 20))], A1_MINI, True)
        plyty = [s for n, s in cz if n.startswith('Test')]
        self.assertEqual(len(plyty), 4)
        self.assertTrue(all(max(wymiary(s)) <= 170 for s in plyty))

    def test_kadlub_samolotu_dostaje_kolki(self):
        """W 0.4 kończyło się to błędem o braku wspólnej płaszczyzny."""
        z = projekt('Samolot górnopłat').zbuduj()
        nazwy = [c.nazwa for c in z.czesci]
        self.assertIn('Kadłub 2', nazwy)
        self.assertEqual(sum(n.startswith('Kołek') for n in nazwy), 2)

    def test_gabaryt_zaokraglonej_polowki(self):
        kula = Part.makeSphere(50)
        polowa = przetnij(kula, 0, 0)[0]
        self.assertAlmostEqual(granice(polowa).XMax, 0, places=3)
        self.assertAlmostEqual(objetosc(kula), kula.Volume, delta=0.005 * kula.Volume)


@unittest.skipUnless(App, 'Wymaga FreeCAD')
class TestOrientacja(unittest.TestCase):
    def test_za_duza_czesc(self):
        self.assertIsNone(optymalna_orientacja(Part.makeBox(200, 20, 20), (100, 100, 100)))

    def test_polkula_lezy_na_plaskim(self):
        polkula = przetnij(Part.makeSphere(20), 0, 0)[0]
        u = optymalna_orientacja(polkula, A1_MINI)
        self.assertAlmostEqual(u.styk_mm2, 3.14159 * 400, delta=30)
        self.assertAlmostEqual(granice(u.ksztalt).ZMin, 0, places=5)

    def test_skrzydlo_stoi_na_nasadzie(self):
        from modelarstwo.modele import zbuduj
        z = zbuduj('dolnoplat', 240, 340, 65)
        s = next(c.ksztalt for c in z.czesci if c.nazwa == 'Skrzydło lewe')
        u = optymalna_orientacja(s, A1_MINI)
        self.assertGreater(u.styk_mm2, 300)
        self.assertGreater(wymiary(u.ksztalt)[2], 150)


@unittest.skipUnless(App, 'Wymaga FreeCAD')
class TestKolizje(unittest.TestCase):
    def test_styk_to_nie_kolizja(self):
        a, b = Part.makeBox(10, 10, 10), Part.makeBox(10, 10, 10, App.Vector(10, 0, 0))
        self.assertEqual(kolizje.sprawdz_kolizje([('a', a), ('b', b)]), [])
        b.translate(App.Vector(-1, 0, 0))
        self.assertAlmostEqual(kolizje.sprawdz_kolizje([('a', a), ('b', b)])[0][2], 100, places=3)

    def test_zgubiony_iloczyn(self):
        """Gdy jądro oddaje pusty iloczyn, przenikanie wykrywają punkty powierzchni."""
        a, b = Part.makeBox(20, 20, 20), Part.makeCylinder(3, 30, App.Vector(10, 10, 5))
        self.assertTrue(kolizje._siega_do_srodka(a, b))
        self.assertFalse(kolizje._siega_do_srodka(a, Part.makeCylinder(3, 30, App.Vector(10, 10, 20))))


@unittest.skipUnless(App, 'Wymaga FreeCAD')
class TestEksport(unittest.TestCase):
    def _katalog(self):
        k = tempfile.TemporaryDirectory()
        self.addCleanup(k.cleanup)
        return k.name

    def test_nazwy_plikow(self):
        self.assertEqual(nazwa_pliku('Koło lewe'), 'kolo_lewe')
        self.assertEqual(nazwa_pliku('Kołek 5×15,6'), 'kolek_5x15.6')
        self.assertEqual(nazwa_pliku('Dźwignia, lotka lewa'), 'dzwignia_lotka_lewa')

    def test_szybowiec_na_malej_drukarce(self):
        """W 0.4 eksport odrzucał tu skrzydło, choć się mieściło."""
        p = projekt('Szybowiec')
        z = p.zbuduj()
        cel, _ = eksportuj(z, p, self._katalog())
        with (cel / 'czesci-1.0.csv').open(encoding='utf-8-sig') as f:
            wiersze = list(csv.DictReader(f, delimiter=';'))
        self.assertEqual(len(wiersze), len(z.rodzaje()))
        self.assertEqual(sum(int(w['Sztuk']) for w in wiersze), len(z.czesci))
        for w in wiersze:
            self.assertGreater((cel / w['Plik']).stat().st_size, 500)
            self.assertIn('-1.0.stl', w['Plik'])
        instrukcja = (cel / 'instrukcja-1.0.html').read_text(encoding='utf-8')
        self.assertEqual(instrukcja.count('class="krok"'), len(z.kroki))
        self.assertNotIn('src="http', instrukcja)
        self.assertEqual(Projekt.wczytaj((cel / 'parametry-1.0.json').read_text(encoding='utf-8')), p)

    def test_rzuty_stawiaja_model_na_kolach(self):
        """Do 4.0 widok z boku był do góry kołami, a widok od przodu leżał na boku."""
        from modelarstwo.instrukcja import RZUTY
        gora, przod, lewa = App.Vector(0, 0, 1), App.Vector(-1, 0, 0), App.Vector(0, -1, 0)
        kartka = {n: [r.multVec(v) for v in (gora, przod, lewa)] for n, r in RZUTY.items()}
        for nazwa in ('Z lewego boku', 'Od przodu'):
            self.assertAlmostEqual(kartka[nazwa][0].y, 1, msg=nazwa)
        # Trzecia oś kartki wychodzi do patrzącego.
        self.assertAlmostEqual(kartka['Z lewego boku'][2].z, 1)
        self.assertAlmostEqual(kartka['Od przodu'][1].z, 1)
        self.assertAlmostEqual(kartka['Z góry'][0].z, 1)

    def test_nie_nadpisuje_i_zmienia_format(self):
        p = projekt('Rakieta wystawowa')
        z, katalog = p.zbuduj(), self._katalog()
        przed = [s.Volume for _, s in z.pary()]
        for format_, wersja in (('stl', '1.0'), ('3mf', '1.1'), ('step', '1.2')):
            cel, zapisany = eksportuj(z, p, katalog, format_)
            self.assertEqual(zapisany.wersja, wersja)
            self.assertTrue(list(cel.glob(f'*korpus*-{wersja}.{format_}')))
        self.assertEqual(przed, [s.Volume for _, s in z.pary()])

    def test_probnik(self):
        p = probnik_luzu(3.0)
        self.assertTrue(p.isValid())
        otwory = {round(f.Surface.Radius, 3) for f in p.Faces if f.Surface.TypeId == 'Part::GeomCylinder'}
        self.assertLessEqual({round(1.5 + l, 3) for l in LUZY}, otwory)


@unittest.skipUnless(App, 'Wymaga FreeCAD')
class TestDokument(unittest.TestCase):
    def setUp(self):
        self.doc = App.newDocument('Proba')
        self.addCleanup(lambda: App.closeDocument(self.doc.Name))
        self.p = projekt('Rakieta wystawowa')
        dokument.zapisz(self.doc, self.p, self.p.zbuduj())

    def test_zapis_na_dysk(self):
        with tempfile.TemporaryDirectory() as k:
            plik = str(Path(k) / 'model.FCStd')
            self.doc.saveAs(plik)
            App.closeDocument(self.doc.Name)
            self.doc = App.openDocument(plik)
            p, z = dokument.odczytaj(self.doc)
            self.assertEqual(p, self.p)
            self.assertEqual([c.nazwa for c in z.czesci], [c.nazwa for c in self.p.zbuduj().czesci])

    def test_rozlozenie_nie_psuje_danych(self):
        przed = [granice(s).Center for _, s in dokument.odczytaj(self.doc)[1].pary()]
        dokument.rozloz(self.doc, True)
        self.assertTrue(dokument.czy_rozlozony(self.doc))
        w_trakcie = [granice(s).Center for _, s in dokument.odczytaj(self.doc)[1].pary()]
        dokument.rozloz(self.doc, False)
        po = [granice(s).Center for _, s in dokument.odczytaj(self.doc)[1].pary()]
        for a, b, c in zip(przed, w_trakcie, po):
            self.assertLess((a - b).Length + (a - c).Length, 1e-6)

    def test_przerobki_uzytkownika(self):
        """Własne wycięcie przeżywa zmianę modelu i trafia do plików."""
        nazwa = next(o.Name for o in self.doc.Objects if o.Label == 'Osłona ładunku')
        narzedzie = self.doc.addObject('Part::Cylinder', 'Wiertlo')
        narzedzie.Radius, narzedzie.Height = 2, 400
        wyciecie = self.doc.addObject('Part::Cut', 'Otwor')
        wyciecie.Base, wyciecie.Tool = self.doc.getObject(nazwa), narzedzie
        self.doc.recompute()
        p2 = Projekt('Rakieta wystawowa', (260, 50, 50), pole_mm=A1_MINI)
        self.assertEqual(dokument.zapisz(self.doc, p2, p2.zbuduj()), [])
        self.assertTrue(wyciecie.isValid())
        z = dokument.odczytaj(self.doc)[1]
        wydruk = next(c.ksztalt for c in z.czesci if c.nazwa == 'Osłona ładunku')
        self.assertAlmostEqual(wydruk.Volume, wyciecie.Shape.Volume, places=3)
        self.assertLess(wydruk.Volume, self.doc.getObject(nazwa).Shape.Volume - 10)

    def test_dokument_z_04(self):
        stary = App.newDocument('Stary')
        self.addCleanup(lambda: App.closeDocument(stary.Name))
        u = stary.addObject('App::FeaturePython', 'Ustawienia')
        u.addProperty('App::PropertyString', 'ParametryJSON')
        u.ParametryJSON = '{"model":"Holownik","wymiary_mm":[250,100,100],"schemat":1}'
        p, z = dokument.odczytaj(stary)
        self.assertEqual(p.model, 'Holownik')
        self.assertIsNone(z)


@unittest.skipUnless(App, 'Wymaga FreeCAD')
class TestPodzespoly(unittest.TestCase):
    def test_przeliczaja_sie_po_zmianie(self):
        from modelarstwo.feature_modelarstwo import PODZESPOLY, dodaj
        doc = App.newDocument('Podzespoly')
        self.addCleanup(lambda: App.closeDocument(doc.Name))
        for klucz in PODZESPOLY:
            with self.subTest(klucz):
                o = dodaj(doc, klucz)
                self.assertTrue(o.Shape.isValid() and o.Shape.Volume > 0)
        tacka = doc.getObject('Tacka')
        przed = tacka.Shape.Volume
        tacka.Dlugosc = 80
        doc.recompute()
        self.assertGreater(tacka.Shape.Volume, przed * 1.4)

    def test_mocowania_odrzucaja_bledy(self):
        from modelarstwo.mocowania import plyta_silnika
        with self.assertRaises(ValueError):
            plyta_silnika(20, 20, 4, 19, 19, 3.2, 10)


if __name__ == '__main__':
    unittest.main()
