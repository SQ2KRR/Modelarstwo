"""Proporcje samolotów i miejsce na wyposażenie – sama geometria, bez FreeCAD."""
import unittest

from modelarstwo.katalog import LATAJACE, MODELE, wymiary_domyslne
from modelarstwo.komora import Komora
from modelarstwo.uklad import TYPY, Uklad
from modelarstwo.wyposazenie import NAPEDY, ODBIORNIK

SAMOLOTY = [n for n, d in MODELE.items() if d[1] in TYPY]


def uklad(nazwa, latajacy=False, skala=1.0):
    return Uklad(MODELE[nazwa][1], *(x * skala for x in wymiary_domyslne(nazwa, latajacy)), latajacy=latajacy)


class TestUsterzenie(unittest.TestCase):
    def test_wielkosc_wynika_ze_skrzydel(self):
        """W 1.0 stateczniki pionowe były za małe: współczynnik 0,017–0,028 zamiast co najmniej 0,02."""
        for nazwa in SAMOLOTY:
            with self.subTest(model=nazwa):
                w = uklad(nazwa)
                self.assertAlmostEqual(w.vh, w.typ.vh, delta=0.03)
                self.assertAlmostEqual(w.vv, w.typ.vv, delta=0.004)
                self.assertGreaterEqual(round(w.vv, 2), 0.02)
                if w.typ.vh:
                    self.assertTrue(0.30 <= w.vh <= 0.60, w.vh)

    def test_wieksza_rozpietosc_daje_wieksze_usterzenie(self):
        l, b, h = MODELE['Samolot górnopłat'][2:]
        zwykly, dlugi = Uklad('samolot', l, b, h), Uklad('samolot', l, 1.3 * b, h)
        self.assertGreater(dlugi.poziomy.pole, 1.2 * zwykly.poziomy.pole)
        self.assertGreater(dlugi.pionowy[0], 1.2 * zwykly.pionowy[0])

    def test_wywazenie_nie_zalezy_od_skali(self):
        for nazwa in LATAJACE:
            maly, duzy = uklad(nazwa), uklad(nazwa, skala=3.0)
            self.assertAlmostEqual(3 * maly.x_docelowy, duzy.x_docelowy, delta=0.01 * duzy.cieciwa_srednia)

    def test_srodek_masy_przed_punktem_neutralnym(self):
        for nazwa in SAMOLOTY:
            w = uklad(nazwa)
            zapas = (w.x_neutralny - w.x_docelowy) / w.cieciwa_srednia
            self.assertTrue(0.05 <= zapas <= 0.15, nazwa)


class TestKomora(unittest.TestCase):
    def test_podzespoly_nie_zachodza_na_siebie(self):
        for nazwa in LATAJACE:
            with self.subTest(model=nazwa):
                w = uklad(nazwa, True)
                blad, miejsca = Komora(w).rozmiesc([(500, w.x_docelowy + 30)], NAPEDY['sredni'], w.x_docelowy)
                self.assertLess(blad, 0.02 * w.cieciwa_srednia)
                zakresy = sorted(m.zakres for m in miejsca)
                for (_, a), (b, _) in zip(zakresy, zakresy[1:]):
                    self.assertLess(a, b)

    def test_akumulator_przechodzi_przez_otwor_pokrywy(self):
        for nazwa in LATAJACE:
            with self.subTest(model=nazwa):
                w = uklad(nazwa, True)
                x0, x1, z = Komora(w).pokrywa
                dl, szer, _ = NAPEDY['sredni'].akumulator.wymiary
                self.assertGreater(x1 - x0, dl + 5)
                # Naroża z magnesami wchodzą w otwór na 11 mm z każdej strony, ale tylko przy jego końcach.
                self.assertGreater(2 * w.polszerokosc_w((x0 + x1) / 2 / w.l, z, 5.0), szer + 5)

    def test_za_waski_nos(self):
        with self.assertRaises(ValueError):
            Komora(uklad('Szybowiec', True, 0.4))

    def test_brak_miejsca(self):
        self.assertIsNone(Komora(uklad('Samolot górnopłat', True)).miejsce(200, (100, 200, 10)))
        self.assertIsNotNone(Komora(uklad('Samolot górnopłat', True)).miejsce(200, ODBIORNIK.wymiary))


if __name__ == '__main__':
    unittest.main()
