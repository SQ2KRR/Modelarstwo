import unittest
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from modelarstwo.profile import naca4, clark_y, mh32, plasko_wypukly


class TestProfile(unittest.TestCase):
    def test_naca4_grubosc(self):
        pts = naca4('2412')
        gora = pts[:len(pts)//2]
        dol = pts[len(pts)//2:]
        max_t = 0.0
        for (xg, yg) in gora:
            for (xd, yd) in dol:
                if abs(xg - xd) < 0.005:
                    max_t = max(max_t, yg - yd)
                    break
        self.assertGreater(max_t, 0.11)
        self.assertLess(max_t, 0.13)

    def test_naca4_symetryczny(self):
        pts = naca4('0012')
        n = len(pts) // 2
        gora = pts[:n]
        dol = pts[n:][::-1]
        for (xg, yg), (xd, yd) in zip(gora, dol):
            self.assertAlmostEqual(xg, xd, places=3)
            self.assertAlmostEqual(yg, -yd, places=3)

    def test_clark_y_plaska_dolna(self):
        pts = clark_y()
        dol = [y for x, y in pts[len(pts)//2:] if 0.1 <= x <= 0.5]
        self.assertLess(max(dol) - min(dol), 0.02)

    def test_blad_naca4(self):
        for kod in ['abc', '241', '']:
            with self.assertRaises(ValueError):
                naca4(kod)
        with self.assertRaises(ValueError):
            naca4('2412', n=10)

    def test_plasko_wypukly(self):
        pts = plasko_wypukly(8.0)
        dol = [y for x, y in pts[len(pts)//2:]]
        self.assertTrue(all(abs(y) < 1e-9 for y in dol))


if __name__ == '__main__':
    unittest.main()
