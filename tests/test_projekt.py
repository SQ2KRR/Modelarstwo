import unittest

from modelarstwo.katalog import LATAJACE, wymiary_domyslne
from modelarstwo.projekt import Projekt, nastepna_wersja


class TestProjekt(unittest.TestCase):
    def test_zapis_i_odczyt(self):
        p = Projekt('Samochód terenowy', (200, 100, 90), 1.2, kolki=False, szczegoly=False, wersja='2.3')
        self.assertEqual(p, Projekt.wczytaj(p.json()))

    def test_bledne_dane(self):
        for pole in [(0, 1, 1), (1, 2), (1, 2, float('nan'))]:
            with self.assertRaises(ValueError):
                Projekt('Samochód terenowy', (200, 100, 90), pole_mm=pole)
        for wersja in ('1', '1.10', '1.0.0', 'a.b'):
            with self.assertRaises(ValueError):
                Projekt('Samochód terenowy', (200, 100, 90), wersja=wersja)

    def test_projekt_z_wersji_04(self):
        """Dokumenty zapisane w 0.4 mają schemat 1 albo nie mają go wcale."""
        p = Projekt.wczytaj('{"model":"Samolot górnopłat","wymiary_mm":[220,320,65]}')
        self.assertEqual(p.wymiary_mm, (220, 320, 65))
        p = Projekt.wczytaj('{"model":"Holownik","wymiary_mm":[250,100,100],"mnoznik":1.5,"os_mm":3.0,'
                            '"luz_mm":0.2,"pole_mm":[170,170,170],"funkcjonalny":false,"podzial":true,'
                            '"schemat":1,"kolki":false}')
        self.assertEqual((p.mnoznik, p.luz_mm, p.kolki, p.szczegoly), (1.5, 0.2, False, True))

    def test_projekt_z_wersji_10(self):
        """Schemat 2 nie znał przeznaczenia, a kieszeń RC w samolocie zastąpiła odmiana latająca."""
        p = Projekt.wczytaj('{"model":"Samolot górnopłat","wymiary_mm":[220,320,65],"schemat":2,"funkcjonalny":true,'
                            '"szczegoly":false,"wersja":"1.4"}')
        self.assertEqual((p.przeznaczenie, p.funkcjonalny, p.szczegoly, p.wersja), ('wystawowy', False, False, '1.4'))
        p = Projekt.wczytaj('{"model":"Samochód klasyczny","wymiary_mm":[180,75,65],"schemat":2,"funkcjonalny":true}')
        self.assertTrue(p.funkcjonalny)

    def test_latac_moze_tylko_to_co_opracowane(self):
        for nazwa in LATAJACE:
            p = Projekt(nazwa, wymiary_domyslne(nazwa, True), przeznaczenie='latajacy')
            self.assertEqual(p, Projekt.wczytaj(p.json()))
        for nazwa in ('Dwupłat', 'Samolot dwusilnikowy', 'Samochód klasyczny'):
            with self.assertRaises(ValueError):
                Projekt(nazwa, wymiary_domyslne(nazwa), przeznaczenie='latajacy')

    def test_numeracja(self):
        self.assertEqual([nastepna_wersja(w) for w in ('1.0', '1.8', '1.9', '9.9')], ['1.1', '1.9', '2.0', '10.0'])


if __name__ == '__main__':
    unittest.main()
