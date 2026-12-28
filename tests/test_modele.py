"""Zestawy w prawdziwym jądrze FreeCAD: czy części pasują i dają się złożyć.

Pełny zakres skal i drukarek trwa kilkanaście minut; włącza go MODELARSTWO_PELNE=1.
"""
import os
import unittest

try:
    import FreeCAD as App
    from modelarstwo import kolizje, modele
    from modelarstwo.granice import granice
except ImportError:
    App = None

from modelarstwo.katalog import MODELE, OPRACOWANE

PELNE = os.environ.get('MODELARSTWO_PELNE') == '1'
LUZ = 0.15


def zestaw(nazwa, skala=1.0, **opcje):
    _, typ, *wymiary = MODELE[nazwa]
    return modele.zbuduj(typ, *(x * skala for x in wymiary), 3.0, LUZ, **opcje)


def wszystko(z):
    return z.pary() + [(f'{k.nazwa} {i}', k.ksztalt) for i, k in enumerate(z.kupne) if k.ksztalt]


def grupy(bryly, odstep):
    """Liczba skupisk brył oddalonych od siebie bardziej niż o odstęp."""
    numer = list(range(len(bryly)))
    for i, (_, a) in enumerate(bryly):
        for j in range(i):
            if numer[i] != numer[j] and a.distToShape(bryly[j][1])[0] <= odstep:
                stary = numer[i]
                numer = [numer[j] if n == stary else n for n in numer]
    return len(set(numer))


def _droga(test, czesc, inna, razem):
    """razem: obie wchodzą w tym samym kroku, więc liczy się ruch względny."""
    droga = App.Vector(*czesc.rozsun) - App.Vector(*inna.rozsun) * razem
    for ulamek in (0.02, 0.05, 0.1, 0.2, 0.4, 0.7, 1.0):
        w_drodze = czesc.ksztalt.translated(droga * ulamek)
        zaczep = sum(v for *_, v in kolizje.sprawdz_kolizje([('', w_drodze), ('', inna.ksztalt)]))
        test.assertLess(zaczep, 0.05, f'{czesc.nazwa} zaczepia o {inna.nazwa} po {ulamek:.0%} drogi')


def sprawdz_kolejnosc(test, z):
    """Idzie krok po kroku za instrukcją i wsuwa każdą część na jej miejsce."""
    czesci = {c.nazwa: c for c in z.czesci}
    zlozone = []
    for krok in z.kroki:
        for i, n in enumerate(krok.czesci):
            for inna in krok.czesci[:i]:
                _droga(test, czesci[n], czesci[inna], True)
            for inna in zlozone:
                if n not in zlozone and inna not in krok.czesci:
                    _droga(test, czesci[n], czesci[inna], False)
        zlozone += [n for n in krok.czesci if n not in zlozone]
    test.assertEqual(set(zlozone), set(czesci), 'instrukcja pomija części')


@unittest.skipUnless(App, 'Wymaga FreeCAD')
class TestCzesci(unittest.TestCase):
    def _sprawdz(self, nazwa, z):
        for c in z.czesci:
            self.assertTrue(c.ksztalt.isValid(), c.nazwa)
            self.assertEqual(len(c.ksztalt.Solids), 1, f'{nazwa}: {c.nazwa}')
        self.assertEqual(kolizje.sprawdz_kolizje(wszystko(z)), [], nazwa)

    def test_poprawne_bryly_bez_kolizji(self):
        for nazwa in MODELE:
            for opcje in ({}, {'funkcjonalny': True}, {'szczegoly': False}):
                if opcje and not PELNE and nazwa not in ('Samolot dolnopłat', 'Samochód klasyczny'):
                    continue
                with self.subTest(model=nazwa, **opcje):
                    self._sprawdz(nazwa, zestaw(nazwa, **opcje))

    def test_maly_i_duzy_model(self):
        """Skrajne skale: w małym oś podwozia nie może zawadzić o brzuch kadłuba."""
        for nazwa, skala in (('Samolot dolnopłat', 0.5), ('Szybowiec', 0.6), ('Samochód klasyczny', 0.5),
                             ('Samolot akrobacyjny', 2.0)):
            with self.subTest(model=nazwa, skala=skala):
                self._sprawdz(nazwa, zestaw(nazwa, skala))

    def test_nic_nie_wisi_w_powietrzu(self):
        """W 0.4 nadwozie unosiło się do 4,4 mm nad ramą, a nadbudówka nad kadłubem."""
        for nazwa in MODELE:
            with self.subTest(model=nazwa):
                self.assertEqual(grupy(wszystko(zestaw(nazwa)), LUZ + 0.35), 1)

    def test_wymiary_zgodne_z_zamowieniem(self):
        for nazwa in OPRACOWANE:
            with self.subTest(model=nazwa):
                _, _, l, b, h = MODELE[nazwa]
                pudla = [granice(s) for n, s in zestaw(nazwa).pary()
                         if n not in ('Śmigło', 'Kołpak śmigła', 'Podstawka')]
                self.assertAlmostEqual(max(p.XMax for p in pudla), l, delta=0.02 * l)
                self.assertAlmostEqual(max(p.YMax for p in pudla) - min(p.YMin for p in pudla), b, delta=0.02 * b)
                self.assertAlmostEqual(max(p.ZMax for p in pudla), h, delta=0.05 * h)


@unittest.skipUnless(App, 'Wymaga FreeCAD')
class TestMontaz(unittest.TestCase):
    """Każdą część wysuwamy w jej kierunku montażu – po drodze nic nie może jej zatrzymać."""

    def test_kolejnosc_z_instrukcji(self):
        for nazwa in OPRACOWANE:
            with self.subTest(model=nazwa):
                sprawdz_kolejnosc(self, zestaw(nazwa))

    def test_pret_ma_scianke_w_skrzydle(self):
        """W 0.4 pod otworem na pręt zostawało 0,13 mm."""
        from modelarstwo.uklad import SCIANKA
        for nazwa in ('Samolot górnopłat', 'Szybowiec'):
            z = zestaw(nazwa, szczegoly=False)
            pret = z.kupne[0].ksztalt
            skrzydlo = next(c.ksztalt for c in z.czesci if c.nazwa == 'Skrzydło prawe')
            g, srodek = granice(pret), granice(pret).Center
            for ulamek in (0.3, 0.6, 0.95):
                przekroj = skrzydlo.slice(App.Vector(0, 1, 0), g.YMax * ulamek)
                zewnetrzny = max(przekroj, key=lambda d: d.BoundBox.DiagonalLength)
                import Part
                odleglosc = zewnetrzny.distToShape(Part.Vertex(srodek.x, g.YMax * ulamek, srodek.z))[0]
                self.assertGreater(odleglosc - g.XLength / 2 - LUZ, SCIANKA - 0.1, nazwa)


if __name__ == '__main__':
    unittest.main()
