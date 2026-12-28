import unittest
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

try:
    import FreeCAD  # noqa: F401
    HAS_FC = True
except ImportError:
    HAS_FC = False


@unittest.skipUnless(HAS_FC, 'Wymaga FreeCAD')
class TestZlacza(unittest.TestCase):
    def test_jaskolczy_ogon(self):
        from modelarstwo.zlacza import jaskolczy_ogon
        wyp, gniaz = jaskolczy_ogon(10, 5, wysokosc=8)
        self.assertGreater(wyp.Volume, 0)
        self.assertGreater(gniaz.Volume, wyp.Volume)

    def test_kolkowe(self):
        from modelarstwo.zlacza import kolkowe
        wyp, gniaz = kolkowe(3.0, 8.0, liczba_kolki=2, rozstaw=10.0)
        self.assertGreater(wyp.Volume, 0)
        self.assertGreater(gniaz.Volume, 0)

    def test_zakladka(self):
        from modelarstwo.zlacza import zakladka
        wyp, gniaz = zakladka(10, 20, 5)
        self.assertGreater(wyp.Volume, 0)
        self.assertGreater(gniaz.Volume, wyp.Volume)


if __name__ == '__main__':
    unittest.main()
