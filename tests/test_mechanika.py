import unittest
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from modelarstwo.mechanika import (
    ackermann, srodek_masy, predkosc_kmh, stosunek_ciag_masa,
    obciazenie_powierzchni, sila_ciagu_wymagana,
)


class TestMechanika(unittest.TestCase):
    def test_ackermann_zero(self):
        self.assertEqual(ackermann(200, 100, 0), 0.0)

    def test_ackermann_maleje(self):
        self.assertLess(ackermann(200, 100, 30), 30)
        self.assertGreater(ackermann(200, 100, 30), 20)

    def test_ackermann_blad(self):
        for args in [(-1, 100, 30), (200, 100, 90), (200, 100, float('nan'))]:
            with self.assertRaises(ValueError):
                ackermann(*args)

    def test_srodek_masy(self):
        self.assertEqual(srodek_masy([(10, 0, 0, 0), (30, 4, 0, 0)]), (3.0, 0.0, 0.0))

    def test_srodek_masy_blad(self):
        with self.assertRaises(ValueError):
            srodek_masy([])
        with self.assertRaises(ValueError):
            srodek_masy([(-1, 0, 0, 0)])

    def test_predkosc(self):
        self.assertAlmostEqual(predkosc_kmh(1000, 1, 100), 18.8495559, places=5)

    def test_predkosc_blad(self):
        for args in [(-1, 1, 100), (1000, 0, 100)]:
            with self.assertRaises(ValueError):
                predkosc_kmh(*args)

    def test_stosunek_ciag_masa(self):
        self.assertAlmostEqual(stosunek_ciag_masa(1500, 1000), 1.5)
        with self.assertRaises(ValueError):
            stosunek_ciag_masa(100, 0)

    def test_obciazenie_powierzchni(self):
        self.assertAlmostEqual(obciazenie_powierzchni(300, 10), 30.0)

    def test_sila_ciagu(self):
        self.assertAlmostEqual(sila_ciagu_wymagana(1000, 1.5), 14.715, places=3)


if __name__ == '__main__':
    unittest.main()
