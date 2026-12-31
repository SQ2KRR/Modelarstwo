import unittest

from modelarstwo.raport import DRUK, masa_czesci, szacuj_czas_druku, szacuj_mase


class TestRaport(unittest.TestCase):
    # Kostka 40 mm: 64 cm³ objętości i 96 cm² powierzchni.
    KOSTKA = (64000, 9600)

    def test_wypelnienie_naprawde_zmniejsza_mase(self):
        """W 0.4 model z 15% wypełnienia ważył 91,5% pełnego."""
        pelna = szacuj_mase(*self.KOSTKA, 'PLA', 1.0)
        rzadka = szacuj_mase(*self.KOSTKA, 'PLA', 0.15)
        self.assertAlmostEqual(pelna, 79.36, places=2)
        self.assertLess(rzadka, 0.35 * pelna)
        self.assertGreater(rzadka, 0.15 * pelna)

    def test_cienka_czesc_to_same_scianki(self):
        self.assertAlmostEqual(szacuj_mase(100, 2000, 'PLA', 0.0), szacuj_mase(100, 2000, 'PLA', 1.0))

    def test_czas_rosnie_z_wypelnieniem(self):
        self.assertLess(szacuj_czas_druku(*self.KOSTKA, 0.1), szacuj_czas_druku(*self.KOSTKA, 0.5))

    def test_lekki_druk(self):
        """Skrzydło jako skorupa z lekkiego PLA waży kilka razy mniej niż ze zwykłego."""
        skrzydlo = (1.4e6, 1.7e5)       # połowa skrzydła o rozpiętości metra
        self.assertLess(masa_czesci(*skrzydlo, 'lekki'), 0.25 * masa_czesci(*skrzydlo, 'zwykly'))
        self.assertAlmostEqual(masa_czesci(*skrzydlo, 'lekki'), 84, delta=5)

    def test_wskazowka_druku_nie_powtarza_sie(self):
        """O podporach decyduje ułożenie części, więc opis materiału nie może o nich mówić."""
        for klucz, druk in DRUK.items():
            with self.subTest(druk=klucz):
                self.assertNotIn('bez podpór', druk.opis)

    def test_bledy(self):
        for argumenty in ((0, 10), (10, 0), (10, 10, 'drewno'), (10, 10, 'PLA', 2)):
            with self.assertRaises(ValueError):
                szacuj_mase(*argumenty)


if __name__ == '__main__':
    unittest.main()
