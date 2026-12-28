"""Modele latające w prawdziwym jądrze FreeCAD: stery, wyposażenie, wyważenie, pliki."""
import csv
from functools import lru_cache
import os
from pathlib import Path
import tempfile
import unittest

try:
    import FreeCAD as App
    import Part
    from modelarstwo import dokument, kolizje, latajacy
    from modelarstwo.eksport import eksportuj
    from modelarstwo.modele import zbuduj
    from modelarstwo.orientacja import optymalna_orientacja
except ImportError:
    App = None

from modelarstwo.analiza import wyniki
from modelarstwo.katalog import LATAJACE, MODELE, wymiary_domyslne
from modelarstwo.projekt import Projekt
from modelarstwo.raport import DRUK
from modelarstwo.uklad import Uklad
from modelarstwo.wyposazenie import SERWO, SERWO_CIENKIE

LUZ = 0.2
PELNE = os.environ.get('MODELARSTWO_PELNE') == '1'


@lru_cache(None)
def zestaw(nazwa):
    return zbuduj(MODELE[nazwa][1], *wymiary_domyslne(nazwa, True), luz=LUZ, latajacy=True)


def uklad(nazwa):
    return Uklad(MODELE[nazwa][1], *wymiary_domyslne(nazwa, True), luz=LUZ, szczegoly=False, latajacy=True)


def wszystko(z):
    return z.pary() + [(f'{k.nazwa} {i}', k.ksztalt) for i, k in enumerate(z.kupne) if k.ksztalt]


@unittest.skipUnless(App, 'Wymaga FreeCAD')
class TestLatajace(unittest.TestCase):
    def test_poprawne_bryly_bez_kolizji(self):
        for nazwa in LATAJACE:
            with self.subTest(model=nazwa):
                z = zestaw(nazwa)
                for c in z.czesci:
                    self.assertTrue(c.ksztalt.isValid() and len(c.ksztalt.Solids) == 1, c.nazwa)
                self.assertEqual(kolizje.sprawdz_kolizje(wszystko(z)), [])

    def test_stery_wychylaja_sie_swobodnie(self):
        """Ster razem z dźwignią obrócony o pełny kąt w obie strony nie dotyka niczego innego."""
        for nazwa in LATAJACE:
            z, osie = zestaw(nazwa), latajacy.osie_sterow(uklad(nazwa))
            for ster, (punkt, kierunek, kat) in osie.items():
                ruchome = [c for c in z.czesci if c.nazwa == ster or c.nazwa == f'Dźwignia, {ster[0].lower()}{ster[1:]}']
                self.assertEqual(len(ruchome), 2, ster)
                nieruchome = [(n, s) for n, s in wszystko(z) if n not in [c.nazwa for c in ruchome]
                              # Popychacz i pręt w sterze wysokości poruszają się razem ze sterem.
                              and 'Popychacz' not in n and not (ster == 'Ster wysokości' and 'Ø2 mm' in n)]
                for znak in (-1, 1):
                    with self.subTest(model=nazwa, ster=ster, strona=znak):
                        for c in ruchome:
                            s = c.ksztalt.copy()
                            s.rotate(punkt, kierunek, znak * kat)
                            zaczepy = [(n, v) for n, inny in nieruchome
                                       for *_, v in kolizje.sprawdz_kolizje([('', s), ('', inny)]) if v > 0.5]
                            self.assertEqual(zaczepy, [], c.nazwa)

    def test_wyniki_w_normie(self):
        for nazwa in LATAJACE:
            z, w = zestaw(nazwa), uklad(nazwa)
            for q in wyniki(z.lot):
                with self.subTest(model=nazwa, wielkosc=q.nazwa):
                    self.assertTrue(q.w_normie, f'{q.wartosc} poza {q.zakres}')
            self.assertEqual(z.lot['ciezarek_g'], 0, nazwa)
            self.assertAlmostEqual(z.lot['srodek_policzony_mm'], z.lot['srodek_mm'], delta=0.02 * w.cieciwa_srednia)

    def test_przewody_maja_droge(self):
        """Kanał Ø9 biegnie bez przegrody od kieszeni serwa w skrzydle aż do komory."""
        for nazwa in LATAJACE:
            with self.subTest(model=nazwa):
                z, w = zestaw(nazwa), uklad(nazwa)
                czesci = {c.nazwa: c.ksztalt for c in z.czesci}
                serwo = next(k for k in z.kupne if k.przy == 'Skrzydło prawe' and 'Serwo' in k.nazwa)
                g = serwo.ksztalt.optimalBoundingBox(False, False)
                # Ramię serwa wystaje w dół, więc środek obudowy liczymy od jej górnej ścianki.
                srodek_z = g.ZMax - (SERWO if serwo.nazwa == SERWO.nazwa else SERWO_CIENKIE).wymiary[1] / 2
                p = w.plat
                pret = next(k.ksztalt for k in z.kupne if 'Rura' in k.nazwa).optimalBoundingBox(False, False).Center
                bok = g.XMin if g.Center.x > pret.x else g.XMax
                x = bok + (4.5 if g.Center.x > pret.x else -4.5)
                od, do = App.Vector(x, 0, sum(p.przeswit(x, 0)) / 2), App.Vector(x, g.YMin - 2, srodek_z)
                sonda = Part.makeCylinder(3.0, (do - od).Length, od, do - od)
                for n in ('Kadłub', 'Skrzydło prawe'):
                    self.assertLess(sum(s.Volume for s in czesci[n].common(sonda).Solids), 0.02 * sonda.Volume, n)

    def test_druk_bez_podpor(self):
        """Podpór z lekkiego PLA nie da się czysto usunąć, więc segmenty muszą się bez nich obejść."""
        pole = (216, 216, 246)
        for nazwa in LATAJACE:
            z = Projekt(nazwa, wymiary_domyslne(nazwa, True), pole_mm=pole, luz_mm=LUZ, przeznaczenie='latajacy').zbuduj()
            self.assertEqual(z.uwagi, [], nazwa)
            for c in z.czesci:
                with self.subTest(model=nazwa, czesc=c.nazwa):
                    d = DRUK[c.druk]
                    u = optymalna_orientacja(c.ksztalt, pole, podstawa=d.podstawa, pion=c.pion)
                    self.assertIsNotNone(u)
                    self.assertLess(u.podpory_mm2, d.podpory_od)

    @unittest.skipUnless(PELNE, 'Pełny zakres trwa ponad kwadrans')
    def test_inne_skale_i_drukarki(self):
        for nazwa in LATAJACE:
            for skala, pole, luz in ((0.8, (246,) * 3, 0.15), (1.25, (246,) * 3, 0.15), (1.0, (170,) * 3, 0.15),
                                     (1.0, (240, 200, 210), 0.3)):
                with self.subTest(model=nazwa, skala=skala, pole=pole):
                    z = Projekt(nazwa, wymiary_domyslne(nazwa, True), skala, pole_mm=pole, luz_mm=luz,
                                przeznaczenie='latajacy').zbuduj()
                    self.assertEqual(kolizje.sprawdz_kolizje(wszystko(z)), [])

    def test_za_maly_model(self):
        """Zamiast błędu jądra użytkownik ma zobaczyć, co zmienić."""
        for nazwa in LATAJACE:
            with self.assertRaisesRegex(ValueError, 'Powiększ'):
                zbuduj(MODELE[nazwa][1], *(0.4 * x for x in wymiary_domyslne(nazwa, True)), latajacy=True)


@unittest.skipUnless(App, 'Wymaga FreeCAD')
class TestMontaz(unittest.TestCase):
    def test_kolejnosc_z_instrukcji(self):
        from test_modele import sprawdz_kolejnosc
        for nazwa in LATAJACE:
            with self.subTest(model=nazwa):
                sprawdz_kolejnosc(self, zestaw(nazwa))


@unittest.skipUnless(App, 'Wymaga FreeCAD')
class TestPliki(unittest.TestCase):
    def test_dokument_i_pliki(self):
        p = Projekt('Samolot akrobacyjny', wymiary_domyslne('Samolot akrobacyjny', True), pole_mm=(216, 216, 246),
                    luz_mm=LUZ, przeznaczenie='latajacy')
        z = p.zbuduj()
        doc = App.newDocument('Lot')
        self.addCleanup(lambda: App.closeDocument(doc.Name))
        dokument.zapisz(doc, p, z)
        p2, z2 = dokument.odczytaj(doc)
        self.assertEqual(p2, p)
        self.assertEqual(dokument.dane_lotu(doc), z2.lot)
        self.assertEqual([c.druk for c in z2.czesci], [c.druk for c in z.czesci])
        self.assertEqual([(k.nazwa, k.masa_g) for k in z2.kupne], [(k.nazwa, k.masa_g) for k in z.kupne])
        with tempfile.TemporaryDirectory() as katalog:
            cel, _ = eksportuj(z2, p2, katalog)
            html = (Path(cel) / 'instrukcja-1.0.html').read_text(encoding='utf-8')
            for tekst in ('Ustawienia druku', 'Wyważenie', 'Nadajnik', 'Przed pierwszym lotem', 'Obliczenia lotu',
                          'Prototyp nieoblatany', 'LW-PLA'):
                self.assertIn(tekst, html)
            self.assertNotIn('Model wystawowy.', html)
            with (Path(cel) / 'do_kupienia-1.0.csv').open(encoding='utf-8-sig') as f:
                zakupy = {w['Element']: int(w['Sztuk']) for w in csv.DictReader(f, delimiter=';')}
            self.assertEqual(sum(n for e, n in zakupy.items() if e.startswith('Serwo')), 4)
            self.assertEqual(sum(n for e, n in zakupy.items() if e.startswith('Magnes')), 8)


if __name__ == '__main__':
    unittest.main()
