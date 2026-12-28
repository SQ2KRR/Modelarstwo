import unittest
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from modelarstwo.planowanie import (
    miejsce_ciecia, podzial, plan_ciecia, miesci_sie, plan_ciecia_z_marginesem,
)


class TestPodzial(unittest.TestCase):
    def test_podzial_prosty(self):
        self.assertEqual(podzial(1000, 246), 5)
        self.assertEqual(podzial(246, 246), 1)
        self.assertEqual(podzial(247, 246), 2)

    def test_podzial_blad(self):
        for a, b in [(10, 0), (-1, 10), (float('nan'), 10)]:
            with self.assertRaises(ValueError):
                podzial(a, b)


class TestPlanCiecia(unittest.TestCase):
    def test_obrot_osi(self):
        licz, _ = plan_ciecia((200, 50, 100), (100, 220, 60))
        self.assertEqual(licz, (1, 1, 1))

    def test_pionowa_os(self):
        """Skrzydło 236 mm nie może położyć się na dłuższym boku stołu, gdy ma stać."""
        self.assertEqual(plan_ciecia((165, 236, 25), (240, 200, 210))[0], (1, 1, 1))
        self.assertEqual(plan_ciecia((165, 236, 25), (240, 200, 210), pion=1)[0], (1, 2, 1))

    def test_miesci_sie(self):
        self.assertTrue(miesci_sie((200, 50, 100), (100, 220, 60)))
        self.assertFalse(miesci_sie((300, 50, 100), (100, 220, 60)))

    def test_blad_wymiarow(self):
        with self.assertRaises(ValueError):
            plan_ciecia((1, 2), (1, 2, 3))
        with self.assertRaises(ValueError):
            plan_ciecia((-1, 2, 3), (1, 2, 3))


class TestMiejsceCiecia(unittest.TestCase):
    def _potnij(self, poczatek, koniec, limit, strefy):
        ciecia = []
        while koniec - poczatek > limit:
            poczatek = miejsce_ciecia(poczatek, koniec, limit, strefy)
            ciecia.append(poczatek)
        return ciecia

    def test_bez_stref_dzieli_rowno(self):
        self.assertAlmostEqual(miejsce_ciecia(0, 400, 170), 400 / 3)

    def test_omija_gniazda(self):
        strefy = [(60, 125), (180, 230)]
        ciecia = self._potnij(0, 240, 130, strefy)
        self.assertTrue(ciecia)
        for x in ciecia:
            self.assertFalse(any(a < x < b for a, b in strefy), x)

    def test_strefa_wieksza_od_drukarki(self):
        """Gdy gniazda nie da się ominąć, część i tak musi się zmieścić."""
        ciecia = self._potnij(0, 500, 100, [(50, 450)])
        granice = [0, *ciecia, 500]
        self.assertLessEqual(max(b - a for a, b in zip(granice, granice[1:])), 100 + 1e-6)


class TestMargines(unittest.TestCase):
    def test_margines_ok(self):
        licz, _ = plan_ciecia_z_marginesem((100, 50, 20), (256, 256, 256), 5)
        self.assertEqual(licz, (1, 1, 1))

    def test_margines_za_duzy(self):
        with self.assertRaises(ValueError):
            plan_ciecia_z_marginesem((10, 10, 10), (10, 10, 10), 10)


if __name__ == '__main__':
    unittest.main()
