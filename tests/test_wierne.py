"""Modele konkretnych konstrukcji: karty, skale, tory, bryły."""
from functools import lru_cache
import os
import unittest

try:
    import FreeCAD as App
    from modelarstwo import kolizje
except ImportError:
    App = None

from modelarstwo import katalog
from modelarstwo.projekt import Projekt
from modelarstwo.wierne import karty

LOKOMOTYWY = ('Lokomotywa SM42', 'Lokomotywa EU07')
PELNE = os.environ.get('MODELARSTWO_PELNE') == '1'
# Po dwie skale na model: najmniejsza z listy bywa na granicy grubości ścianek.
PROBY = (('Lokomotywa SM42', 87), ('Lokomotywa SM42', 160), ('Lokomotywa EU07', 87), ('Lokomotywa EU07', 45),
         ('Parowóz Ol49', 87), ('Parowóz Ol49', 32), ('Syrena 105', 24), ('Syrena 105', 43),
         ('Polski Fiat 126p', 24), ('Polski Fiat 126p', 43), ('Motocykl Sokół 600', 12), ('Motocykl Sokół 600', 18),
         ('Motocykl WFM M06', 12), ('Motocykl WFM M06', 24))
# Nadwozia samochodów z gładkich przekrojów budują się po kilkadziesiąt sekund, więc komplet ich skal jest w pełnym zakresie.
WOLNE = ('Syrena 105', 'Polski Fiat 126p')


def projekt(nazwa, skala, **opcje):
    return Projekt(nazwa, karty.wymiary_w_skali(nazwa, skala), **opcje)


@lru_cache(None)
def zestaw(nazwa, skala, na_tory=False):
    return projekt(nazwa, skala, funkcjonalny=na_tory, pole_mm=(900, 900, 900)).zbuduj()


def przystajace(a, b):
    """Czy bryłę b da się nałożyć na a przesunięciem albo półobrotem wokół jednej z osi."""
    a, b = a.Solids[0], b.Solids[0]
    if abs(a.Volume - b.Volume) > 2e-3 * a.Volume:
        return False
    for os_ in (None, (1, 0, 0), (0, 1, 0), (0, 0, 1)):
        kopia = b.copy()
        if os_:
            kopia.rotate(b.CenterOfMass, App.Vector(*os_), 180)
        kopia.translate(a.CenterOfMass - kopia.CenterOfMass)
        if kopia.cut(a).Volume < 0.01 * a.Volume:
            return True
    return False


def wszystko(z):
    return z.pary() + [(f'{k.nazwa} {i}', k.ksztalt) for i, k in enumerate(z.kupne) if k.ksztalt]


class TestKarty(unittest.TestCase):
    def test_karty_sa_kompletne(self):
        for nazwa, k in karty.KARTY.items():
            with self.subTest(model=nazwa):
                self.assertTrue(all(x > 0 for x in k.wymiary))
                self.assertIn(k.skala, k.skale)
                self.assertTrue(k.zrodla and k.uproszczenia and k.opis)
                self.assertEqual(katalog.MODELE[nazwa][:2], (k.kategoria, k.typ))
                self.assertIn(nazwa, katalog.OPRACOWANE)

    def test_skale_kolejowe(self):
        self.assertEqual(karty.opis_skali(87), '1:87 (H0)')
        self.assertEqual(karty.opis_skali(24), '1:24')
        self.assertEqual(karty.opis_skali(100.4), '1:100')
        # NEM 314: grubość osi i odstęp łożysk rosną z wielkością, a oś jest dłuższa od odstępu łożysk.
        for n, z in karty.ZESTAWY_KOLOWE.items():
            self.assertEqual(z.tor, karty.SKALE_KOLEJOWE[n][1])
            self.assertGreater(z.dlugosc, z.lozyska)
            self.assertGreater(z.lozyska, z.tor)
        self.assertIsNone(karty.zestaw_kolowy(45))
        self.assertEqual(karty.zestaw_kolowy(87).os, 2.0)
        self.assertEqual(karty.kolo_handlowe(karty.zestaw_kolowy(87), 1100 / 87), 12.5)

    def test_projekt_trzyma_proporcje_oryginalu(self):
        p = Projekt('Syrena 105', (202.0, 10.0, 999.0))
        self.assertAlmostEqual(p.skala, 20.0, 3)
        self.assertEqual(p.wymiary_mm, (202.0, 78.0, 75.75))
        self.assertTrue(p.wierny)
        self.assertFalse(Projekt('Samochód klasyczny', (180, 75, 65)).wierny)
        self.assertEqual(Projekt.wczytaj(p.json()), p)

    def test_tylko_kolej_jezdzi(self):
        for nazwa in karty.KARTY:
            if nazwa in LOKOMOTYWY:
                self.assertTrue(projekt(nazwa, 87, funkcjonalny=True, kolo_mm=12.0).funkcjonalny)
            else:
                with self.assertRaises(ValueError):
                    projekt(nazwa, 24, funkcjonalny=True)
        with self.assertRaises(ValueError):
            projekt('Lokomotywa SM42', 87, kolo_mm=-1.0)
        self.assertEqual({k.typ for k in karty.KARTY.values() if k.toczny}, {'sm42', 'eu07'})

    def test_parowoz_tylko_od_h0(self):
        """Wózki tendra nie mieszczą czopa w N i TT, więc panel tych skal nie proponuje."""
        karta = karty.KARTY['Parowóz Ol49']
        self.assertFalse(karta.toczny)
        self.assertEqual(karta.skale, (87, 45, 32))
        self.assertEqual(karty.opis_skali(karta.skala), '1:87 (H0)')

    def test_stary_projekt_dostaje_nowe_pola(self):
        import json
        dane = json.loads(Projekt('Samochód klasyczny', (180, 75, 65)).json())
        for pole in ('kolo_mm', 'serwo', 'odbiornik', 'akumulator', 'serwo_wlasne', 'odbiornik_wlasny',
                     'akumulator_wlasny', 'silnik_wlasny'):
            del dane[pole]
        dane['schemat'] = 6
        p = Projekt.wczytaj(json.dumps(dane))
        self.assertEqual((p.schemat, p.serwo, p.kolo_mm), (7, 'sg90', 0.0))


@unittest.skipUnless(App, 'Wymaga FreeCAD')
class TestBryly(unittest.TestCase):
    def test_poprawne_bryly_bez_kolizji(self):
        for nazwa, skala in PROBY:
            with self.subTest(model=nazwa, skala=skala):
                z = zestaw(nazwa, skala)
                for c in z.czesci:
                    self.assertTrue(c.ksztalt.isValid() and len(c.ksztalt.Solids) == 1, c.nazwa)
                self.assertEqual(kolizje.sprawdz_kolizje(wszystko(z)), [])
                self.assertEqual(z.uwagi, [])
                self.assertEqual(z.karta, nazwa)

    def test_wszystkie_skale_z_karty(self):
        """Każda skala proponowana w panelu daje poprawne bryły."""
        for nazwa, karta in karty.KARTY.items():
            if nazwa in WOLNE and not PELNE:
                continue
            for skala in karta.skale:
                with self.subTest(model=nazwa, skala=skala):
                    z = zestaw(nazwa, skala)
                    for c in z.czesci:
                        self.assertTrue(c.ksztalt.isValid() and len(c.ksztalt.Solids) == 1, c.nazwa)
                    self.assertEqual(kolizje.sprawdz_kolizje(wszystko(z)), [])

    def test_siatki_do_druku_sa_szczelne(self):
        from modelarstwo.eksport import siatka
        for nazwa, karta in karty.KARTY.items():
            for skala in (karta.skala, karta.skale[0]):
                if nazwa in WOLNE and skala != karta.skala and not PELNE:
                    continue
                for c in zestaw(nazwa, skala).czesci:
                    with self.subTest(model=nazwa, skala=skala, czesc=c.nazwa):
                        self.assertIsNotNone(siatka(c.ksztalt))

    def test_jeden_plik_tylko_dla_jednakowych_czesci(self):
        """Części jednego rodzaju drukuje się z jednego pliku, więc lustrzane odbicia muszą mieć rodzaje osobne."""
        for nazwa, karta in karty.KARTY.items():
            for rodzaj, czesci in zestaw(nazwa, karta.skala).rodzaje().items():
                for c in czesci[1:]:
                    with self.subTest(model=nazwa, rodzaj=rodzaj, czesc=c.nazwa):
                        self.assertTrue(przystajace(czesci[0].ksztalt, c.ksztalt))

    def test_dokument_pamieta_karte(self):
        from modelarstwo import dokument
        p = projekt('Lokomotywa SM42', 87)
        doc = App.newDocument('TestKarty')
        try:
            dokument.zapisz(doc, p, p.zbuduj())
            projekt_z_pliku, z = dokument.odczytaj(doc)
            self.assertEqual((projekt_z_pliku, z.karta), (p, 'Lokomotywa SM42'))
        finally:
            App.closeDocument(doc.Name)

    def test_montaz_obejmuje_wszystkie_czesci(self):
        for nazwa, skala in PROBY[::2]:
            z = zestaw(nazwa, skala)
            w_krokach = {n for k in z.kroki for n in k.czesci}
            self.assertEqual({c.nazwa for c in z.czesci} - w_krokach, set(), nazwa)

    def test_wymiary_zgodne_ze_skala(self):
        from modelarstwo.granice import wymiary
        import Part
        for nazwa, skala in PROBY[::2]:
            z = zestaw(nazwa, skala)
            calosc = Part.makeCompound([c.ksztalt for c in z.czesci])
            model = sorted(wymiary(calosc), reverse=True)
            karta = sorted(karty.KARTY[nazwa].wymiary, reverse=True)
            # Długość ze zderzakami, szerokość i wysokość jak w karcie; obrzeża kół schodzą poniżej główki szyny.
            for zmierzone, oryginal, tolerancja in zip(model, karta, (0.012, 0.03, 0.03)):
                self.assertAlmostEqual(zmierzone * skala, oryginal, delta=tolerancja * oryginal, msg=nazwa)

    def test_lokomotywa_na_tory(self):
        for nazwa in LOKOMOTYWY:
            for skala in (87, 120, 160):
                with self.subTest(model=nazwa, skala=skala):
                    z = zestaw(nazwa, skala, True)
                    nem = karty.zestaw_kolowy(skala)
                    self.assertFalse([c.nazwa for c in z.czesci if c.nazwa.startswith('Koło')])
                    kupione = [k for k in z.kupne if 'Zestaw kołowy' in k.nazwa]
                    self.assertEqual(sum(k.ilosc for k in kupione), 4)
                    self.assertIn(f'{nem.dlugosc:g}'.replace('.', ','), kupione[0].nazwa + kupione[0].uwaga)
                    for c in z.czesci:
                        self.assertTrue(c.ksztalt.isValid() and len(c.ksztalt.Solids) == 1, c.nazwa)
                    self.assertEqual(kolizje.sprawdz_kolizje(wszystko(z)), [])
                    self.assertTrue(any('toczny' in u for u in z.uwagi))

    def test_tory_tylko_w_skalach_z_norma(self):
        with self.assertRaisesRegex(ValueError, 'H0'):
            projekt('Lokomotywa EU07', 45, funkcjonalny=True).zbuduj()

    def test_duzy_model_dzieli_sie_na_drukarke(self):
        from modelarstwo.granice import wymiary
        for nazwa in ('Lokomotywa EU07', 'Parowóz Ol49'):
            with self.subTest(model=nazwa):
                z = projekt(nazwa, 32, pole_mm=(246, 246, 246)).zbuduj()
                for c in z.czesci:
                    self.assertTrue(c.ksztalt.isValid() and len(c.ksztalt.Solids) == 1, c.nazwa)
                    self.assertLessEqual(sorted(wymiary(c.ksztalt))[2], 246.05, c.nazwa)
                self.assertEqual(kolizje.sprawdz_kolizje(wszystko(z)), [])

    def test_instrukcja_podaje_oryginal_i_zrodla(self):
        from modelarstwo.instrukcja import _oryginal
        p = projekt('Lokomotywa SM42', 87)
        html = _oryginal(p, zestaw('Lokomotywa SM42', 87))
        for tekst in ('14240', '1:87 (H0)', 'NEM 314', 'Fablok'):
            self.assertIn(tekst, html)

    def test_parowoz_ma_komplet_kol_i_tender(self):
        z = zestaw('Parowóz Ol49', 87)
        nazwy = [c.nazwa for c in z.czesci]
        self.assertEqual(sum(n.startswith('Koło wiązane') for n in nazwy), 6)
        self.assertEqual(sum(n.startswith('Koło toczne') for n in nazwy), 4)
        self.assertEqual(sum(n.startswith('Koło ') and n[5].isdigit() for n in nazwy), 8)      # tender
        for n in ('Ostoja parowozu', 'Kocioł', 'Wiązar lewy', 'Wiązar prawy', 'Ostoja tendra', 'Skrzynia tendra'):
            self.assertIn(n, nazwy)
        # Szprychy są wycięte na wylot: koło wiązane ma mniej materiału niż pełna tarcza o tych samych wymiarach.
        from modelarstwo.wierne import ol49, tabor
        m = tabor.Miara(1 / 87, 0.15)
        p = ol49._kola(m, ol49.KOLO_WIAZANE, 2.0)
        self.assertLess(next(c for c in z.czesci if c.nazwa == 'Koło wiązane 1').ksztalt.Volume,
                        0.9 * tabor.kolo(p, 0.15, -1).Volume)

    def test_samochody_i_motocykle_maja_wspolne_czesci(self):
        """Syrena i Fiat oraz Sokół i WFM składają się tak samo, różnią się wymiarami i szczegółami."""
        for para in (('Syrena 105', 24, 'Polski Fiat 126p', 24), ('Motocykl Sokół 600', 12, 'Motocykl WFM M06', 12)):
            a, b = zestaw(*para[:2]), zestaw(*para[2:])
            self.assertEqual(len(a.kroki), len(b.kroki))
            self.assertEqual(len(a.czesci), len(b.czesci))


if __name__ == '__main__':
    unittest.main()
