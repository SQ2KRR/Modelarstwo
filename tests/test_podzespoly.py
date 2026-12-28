import unittest
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from modelarstwo.podzespoly import Podzespol, PRESETY, sprawdz_zestaw


class TestPodzespoly(unittest.TestCase):
    def test_konstrukcja(self):
        p = Podzespol('Test', 20, 10, 5, 8)
        self.assertEqual(p.dlugosc, 20)
        self.assertEqual(p.objetosc_cm3(), 1.0)

    def test_miesci_sie(self):
        p = Podzespol('Test', 20, 10, 5, 8)
        self.assertTrue(p.miesci_sie((21, 11, 6)))
        self.assertFalse(p.miesci_sie((20, 11, 6)))

    def test_blad(self):
        with self.assertRaises(ValueError):
            Podzespol('x', 0, 1, 1, 1)
        with self.assertRaises(ValueError):
            Podzespol('x', 1, 1, 1, -1)
        with self.assertRaises(ValueError):
            Podzespol('', 1, 1, 1, 1)

    def test_presety(self):
        for nazwa, (d, s, w, m, kat) in PRESETY.items():
            p = Podzespol(nazwa, d, s, w, m, kat)
            self.assertGreater(p.objetosc_cm3(), 0)

    def test_zestaw_ok(self):
        ok, _ = sprawdz_zestaw({'Silnik': 'Silnik 2212 (1000KV)'},
                               {'Silnik': (50, 50, 50)})
        self.assertTrue(ok)

    def test_zestaw_za_duzy(self):
        ok, _ = sprawdz_zestaw({'Silnik': 'Silnik 2212 (1000KV)'},
                               {'Silnik': (10, 10, 10)})
        self.assertFalse(ok)


if __name__ == '__main__':
    unittest.main()
