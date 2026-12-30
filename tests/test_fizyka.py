import math
import unittest

from modelarstwo import fizyka as f
from modelarstwo.instrukcja_lotu import opis_zakresu, wartosc
from modelarstwo.wyposazenie import NAPEDY

PROSTY = f.Powierzchnia(((0, 0, 100), (300, 0, 100)))
OGON = f.Powierzchnia(((0, 400, 80), (100, 400, 80)))


class TestObrys(unittest.TestCase):
    def test_prostokat(self):
        self.assertAlmostEqual(PROSTY.pole, 60000)
        self.assertAlmostEqual(PROSTY.cieciwa, 100)
        self.assertAlmostEqual(PROSTY.x_ac, 25)
        self.assertAlmostEqual(PROSTY.wydluzenie, 6)

    def test_trapez(self):
        """Średnia cięciwa trapezu: 2/3·c·(1+z+z²)/(1+z)."""
        z = 0.4
        p = f.Powierzchnia(((0, 0, 200), (400, 60, 200 * z)))
        self.assertAlmostEqual(p.cieciwa, 2 / 3 * 200 * (1 + z + z * z) / (1 + z))

    def test_delta(self):
        """Trójkąt o prostej krawędzi spływu: średnia cięciwa to 2/3, środek w połowie cięciwy."""
        p = f.Powierzchnia(((0, 0, 300), (200, 300, 0)))
        self.assertAlmostEqual(p.cieciwa, 200)
        self.assertAlmostEqual(p.x_ac, 150)


class TestStatecznosc(unittest.TestCase):
    def test_samo_skrzydlo(self):
        self.assertAlmostEqual(f.punkt_neutralny([PROSTY]), 25)

    def test_zgodnosc_ze_wzorem_mit(self):
        """x/c = 1/4 + (1+2/λ)/(1+2/λh)·(1 − 4/(λ+2))·Vh – ten sam wynik do 4% cięciwy."""
        vh = f.objetosc_usterzenia(OGON.pole, OGON.x_ac - PROSTY.x_ac, PROSTY.pole, PROSTY.cieciwa)
        mit = 0.25 + (1 + 2 / 6) / (1 + 2 / OGON.wydluzenie) * (1 - 4 / 8) * vh
        # Wzór MIT pomija siłę ogona w sumie sił i spadek ciśnienia w strumieniu.
        nasz = (f.punkt_neutralny([PROSTY], OGON) - 0) / 100
        self.assertLess(nasz, mit)
        self.assertAlmostEqual(nasz, 0.25 + (mit - 0.25) * 0.9 / (1 + 0.08), delta=0.04)

    def test_kadlub_szkodzi_a_ogon_pomaga(self):
        sam = f.punkt_neutralny([PROSTY])
        self.assertGreater(f.punkt_neutralny([PROSTY], OGON), sam)
        self.assertLess(f.punkt_neutralny([PROSTY], None, 2e5), sam)

    def test_dwuplat_lezy_miedzy_platami(self):
        gorny = f.Powierzchnia(((0, -40, 100), (300, -40, 100)))
        self.assertAlmostEqual(f.punkt_neutralny([PROSTY, gorny]), 5)


class TestWywazenie(unittest.TestCase):
    def test_balast(self):
        for x, x_balastu in ((180, 10), (130, 600)):
            m = f.balast(500, x, 150, x_balastu)
            self.assertAlmostEqual(f.srodek_masy([(500, x), (m, x_balastu)])[1], 150)
        with self.assertRaises(ValueError):
            f.balast(500, 140, 150, 10)


class TestObciazenia(unittest.TestCase):
    def test_predkosc(self):
        """Typowy model 480 g i 17,1 dm² powinien latać od około 6–7 m/s."""
        self.assertAlmostEqual(f.predkosc_minimalna(480, 17.1e4), 6.7, delta=0.1)

    def test_rura(self):
        moment = 5 * 0.8 * 9.81 * 1000 / (3 * math.pi)
        wskaznik = math.pi * (6 ** 4 - 4 ** 4) / (32 * 6)
        self.assertAlmostEqual(f.naprezenie_rury(800, 1000, (6, 4)), moment / wskaznik)
        self.assertEqual(f.dobierz_rure(800, 1000), (6.0, 4.0))
        self.assertGreater(f.dobierz_rure(2000, 1500)[0], 6)
        with self.assertRaises(ValueError):
            f.dobierz_rure(50000, 3000)

    def test_naped(self):
        from modelarstwo.wyposazenie import AUTO_NAPEDY
        self.assertEqual([n for n in AUTO_NAPEDY if NAPEDY[n].udzwignie(900)], ['sredni', 'duzy'])
        automatyczne = [NAPEDY[n] for n in AUTO_NAPEDY]
        self.assertEqual(sorted(automatyczne, key=lambda q: q.masa_g), automatyczne)


class TestWynik(unittest.TestCase):
    def test_granica_po_zaokragleniu(self):
        self.assertTrue(f.Wynik('', 0.0296, '', (0.03, None), '', '', 2).w_normie)
        self.assertFalse(f.Wynik('', 0.024, '', (0.03, None), '', '', 2).w_normie)

    def test_zapis_po_polsku(self):
        q = f.Wynik('', 96.6, 'tys.', (None, 266.667), '', '', 0)
        self.assertEqual((wartosc(q), opis_zakresu(q)), ('97 tys.', 'do 267'))
        q = f.Wynik('', 0.0304, '', (0.02, 0.05), '', '', 3)
        self.assertEqual((wartosc(q), opis_zakresu(q)), ('0,030', '0,02–0,05'))


if __name__ == '__main__':
    unittest.main()
