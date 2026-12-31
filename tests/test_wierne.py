"""Modele konkretnych konstrukcji: karty, skale, tory, bryły."""
from functools import lru_cache
import os
import re
import unittest
from unittest import mock

try:
    import FreeCAD as App
    import Part
    from modelarstwo import kolizje
except ImportError:
    App = None

from modelarstwo import jezyk, katalog
from modelarstwo.projekt import Projekt
from modelarstwo.wierne import karty, sokol_wymiary

LOKOMOTYWY = ('Lokomotywa SM42', 'Lokomotywa EU07')
PELNE = os.environ.get('MODELARSTWO_PELNE') == '1'
# Po dwie skale na model: najmniejsza z listy bywa na granicy grubości ścianek.
PROBY = (('Lokomotywa SM42', 87), ('Lokomotywa SM42', 160), ('Lokomotywa EU07', 87), ('Lokomotywa EU07', 45),
         ('Parowóz Ol49', 87), ('Parowóz Ol49', 32), ('Syrena 105', 24), ('Syrena 105', 43),
         ('Polski Fiat 126p', 24), ('Polski Fiat 126p', 43),
         ('Motocykl Sokół 600', 12), ('Motocykl Sokół 600', 16),
         ('Motocykl WFM M06', 12), ('Motocykl WFM M06', 8))
# Nadwozia z gładkich przekrojów i motocykle budują się i sprawdzają po kilka minut, więc zwykły zakres bierze jedną ich
# skalę, a komplet jest w pełnym zakresie.
WOLNE = ('Syrena 105', 'Polski Fiat 126p', 'Motocykl Sokół 600', 'Motocykl WFM M06')
SAMOCHODY = ('Syrena 105', 'Polski Fiat 126p')


def proby():
    """Próby bez drugich skal modeli wolnych, chyba że wybrano pełny zakres."""
    return [(n, s) for i, (n, s) in enumerate(PROBY) if PELNE or n not in WOLNE or i % 2 == 0]


def projekt(nazwa, skala, **opcje):
    return Projekt(nazwa, karty.wymiary_w_skali(nazwa, skala), **opcje)


@lru_cache(None)
def zestaw(nazwa, skala, na_tory=False):
    return projekt(nazwa, skala, funkcjonalny=na_tory, pole_mm=(900, 900, 900)).zbuduj()


def _te_same_sciany(a, b, tolerancja=0.03):
    """Każda ściana b leży tam, gdzie ściana a o tym samym polu."""
    sciany = [(f.CenterOfMass, f.Area) for f in a.Faces]
    return len(a.Faces) == len(b.Faces) and all(
        any(f.CenterOfMass.distanceToPoint(s) < tolerancja and abs(f.Area - pole) < 0.01 * pole + 0.01 for s, pole in sciany)
        for f in b.Faces)


def przystajace(a, b):
    """Czy bryłę b da się nałożyć na a przesunięciem albo półobrotem wokół jednej z osi.

    Porównujemy ściany, a nie różnicę brył: na pokrywających się walcach jądro potrafi zwrócić bzdurę.
    """
    a, b = a.Solids[0], b.Solids[0]
    for os_ in (None, (1, 0, 0), (0, 1, 0), (0, 0, 1)):
        kopia = b.copy()
        if os_:
            kopia.rotate(b.CenterOfMass, App.Vector(*os_), 180)
        kopia.translate(a.CenterOfMass - kopia.CenterOfMass)
        if _te_same_sciany(a, kopia):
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
                # Każdy zarys jest porównany ze zdjęciem lub rysunkiem wymienionym w źródłach.
                self.assertTrue(any('_wymiary.py' in q for q in k.zrodla))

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
        for nazwa, skala in proby():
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

    def test_porownanie_odroznia_lustro_od_kopii(self):
        z = zestaw('Motocykl Sokół 600', 12)
        c = {k.nazwa: k.ksztalt for k in z.czesci}
        self.assertFalse(przystajace(c['Zbiornik lewy'], c['Zbiornik prawy']))
        self.assertTrue(przystajace(c['Zbiornik lewy'], c['Zbiornik lewy']))

    def test_gaznik_ma_otwor_w_cylindrze(self):
        """FreeCAD 1.1 pomijał bez błędu otwór styczny do żebra i króciec gaźnika wchodził w pełny materiał."""
        for nazwa in ('Motocykl WFM M06', 'Motocykl Sokół 600'):
            c = {k.nazwa: k.ksztalt for k in zestaw(nazwa, 12).czesci}
            for polowa in ('Cylinder lewy', 'Cylinder prawy'):
                with self.subTest(model=nazwa, czesc=polowa):
                    self.assertLess(c[polowa].common(c['Gaźnik']).Volume, 0.01)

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

    def test_czesci_wchodza_na_miejsce_po_kolei(self):
        """Instrukcja ma dać się wykonać: każda część wsuwa się między już złożone, a całość trzyma się razem."""
        from test_modele import grupy, sprawdz_kolejnosc
        for nazwa, karta in karty.KARTY.items():
            if nazwa in WOLNE and not PELNE:       # po kilka minut na model
                continue
            with self.subTest(model=nazwa):
                z = zestaw(nazwa, karta.skala)
                self.assertEqual(grupy(wszystko(z), 0.5), 1)
                sprawdz_kolejnosc(self, z)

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


class TestTabele(unittest.TestCase):
    """Tabele wymiarów oryginałów nie wymagają FreeCAD i muszą trzymać się danych z publikacji."""

    def test_samochody_maja_wymiary_z_katalogu(self):
        from modelarstwo.wierne import fiat126_wymiary as f, syrena_wymiary as s
        for t, nazwa, osie in ((f, 'Polski Fiat 126p', 1840.0), (s, 'Syrena 105', 2300.0)):
            with self.subTest(model=nazwa):
                self.assertEqual(tuple(t.KATALOG[k] for k in ('długość', 'szerokość', 'wysokość')), karty.KARTY[nazwa].wymiary)
                self.assertEqual(t.KATALOG['rozstaw osi'], osie)
                self.assertEqual(max(z for z, *_ in t.KABINA), t.KATALOG['wysokość'])

    def test_fiat_nie_jest_sedanem(self):
        """Fiat 126p ma dwie bryły: za tylną szybą nadwozie opada do pasa bez poziomej klapy bagażnika."""
        from modelarstwo.wierne import fiat126_wymiary as f
        koniec_szyby = max(x1 for z, x0, x1, *_ in f.KABINA)
        dlugosc = f.KATALOG['długość']
        self.assertLess(dlugosc - koniec_szyby, 0.1 * dlugosc)
        self.assertLess(koniec_szyby - f.KABINA[-1][2], 0.35 * dlugosc)

    def test_lokomotywy_maja_wymiary_z_kart(self):
        from modelarstwo.wierne import eu07_wymiary as e, ol49_wymiary as o, sm42_wymiary as s
        self.assertEqual(s.CZOPY[1] - s.CZOPY[0], s.KATALOG['rozstaw czopów'])
        self.assertEqual(s.KOMIN[2], s.KATALOG['wysokość'])
        self.assertEqual((e.DLUGOSC, e.OBRYS[-1][1] * 2), (e.KATALOG['długość'], e.KATALOG['szerokość']))
        self.assertEqual(o.OSIE_TOCZNE[1] - o.OSIE_TOCZNE[0], o.KATALOG['osie skrajne'])
        self.assertEqual(o.OSIE_WIAZANE[2] - o.OSIE_WIAZANE[0], o.KATALOG['osie wiązane'])
        self.assertEqual(o.TENDER_CZOPY[1] - o.TENDER_CZOPY[0] + o.TENDER_BAZA, o.KATALOG['osie tendra'][1])
        self.assertEqual(max(z for _, z in o.ODCHYLNICA), o.KATALOG['wysokość'])


@unittest.skipUnless(App, 'Wymaga FreeCAD')
class TestZestawySamochodow(unittest.TestCase):
    def test_zespoly_sa_osobnymi_czesciami(self):
        from modelarstwo.raport import DRUK
        for nazwa in SAMOCHODY:
            with self.subTest(model=nazwa):
                z = zestaw(nazwa, 24)
                nazwy = {c.nazwa for c in z.czesci}
                for n in ('Nadwozie', 'Szyby', 'Podwozie', 'Zderzak przedni', 'Zderzak tylny', 'Lampa tylna lewa', 'Felga 1', 'Opona 4'):
                    self.assertIn(n, nazwy)
                opony = [c for c in z.czesci if c.rodzaj == 'Opona']
                self.assertEqual((len(opony), len(z.rodzaje()['Felga'])), (4, 4))
                self.assertTrue(all(DRUK[c.druk].material == 'TPU' for c in opony))

    def test_skala_jest_dokladna(self):
        """Rozstaw osi, średnica opony i długość to dane katalogowe podzielone przez skalę."""
        from modelarstwo.wierne import fiat126_wymiary as f, syrena_wymiary as s
        for nazwa, t in (('Polski Fiat 126p', f), ('Syrena 105', s)):
            with self.subTest(model=nazwa):
                czesci = {c.nazwa: c.ksztalt.BoundBox for c in zestaw(nazwa, 24).czesci}
                przod, tyl = czesci['Opona 1'], czesci['Opona 3']
                self.assertAlmostEqual((tyl.Center.x - przod.Center.x) * 24, t.KATALOG['rozstaw osi'], delta=0.5)
                self.assertAlmostEqual(przod.ZLength * 24, t.KATALOG['średnica opony'], delta=1.0)
                self.assertAlmostEqual((czesci['Zderzak tylny'].XMax - czesci['Zderzak przedni'].XMin) * 24, t.KATALOG['długość'], delta=1.0)


@unittest.skipUnless(App, 'Wymaga FreeCAD')
class TestZestawyLokomotyw(unittest.TestCase):
    def test_zespoly_sa_osobnymi_czesciami(self):
        oczekiwane = {
            'Lokomotywa SM42': ('Przedział długi', 'Przedział krótki', 'Kabina', 'Szyby', 'Dach', 'Pas przedziału długiego',
                                'Poręcz długa lewa', 'Poręcz czołowa 2', 'Reflektor 4', 'Ostoja', 'Wózek przedni'),
            'Lokomotywa EU07': ('Wnętrze', 'Pudło dolne', 'Pudło – pas', 'Pudło górne', 'Dach', 'Pantograf 2', 'Ślizgacz 1', 'Lampa 4', 'Ostoja'),
            'Parowóz Ol49': ('Dymnica', 'Kocioł', 'Osłona zbieralnika', 'Budka', 'Szyby budki', 'Dach budki', 'Pomost', 'Czołownica',
                             'Cylinder lewy', 'Korbowód prawy', 'Reflektor 2')}
        for nazwa, czesci in oczekiwane.items():
            nazwy = {c.nazwa for c in zestaw(nazwa, 87).czesci}
            for n in czesci:
                with self.subTest(model=nazwa, czesc=n):
                    self.assertIn(n, nazwy)

    def test_porecze_znikaja_w_malej_skali(self):
        """W TT i N najcieńsza drukowalna poręcz byłaby grubsza niż ręka maszynisty."""
        self.assertFalse([c.nazwa for c in zestaw('Lokomotywa SM42', 160).czesci if c.nazwa.startswith('Poręcz')])

    def test_wozek_na_kupionych_osiach_ma_miejsce_na_skret(self):
        from modelarstwo.wierne import tabor
        for nazwa in LOKOMOTYWY:
            for skala in (87, 120, 160):
                with self.subTest(model=nazwa, skala=skala):
                    z = {c.nazwa: c.ksztalt for c in zestaw(nazwa, skala, True).czesci}
                    wozek = z['Wózek przedni'].copy()
                    srodek = wozek.BoundBox.Center
                    wozek.rotate(App.Vector(srodek.x, 0, 0), App.Vector(0, 0, 1), 2.0)
                    self.assertLess(wozek.common(z['Ostoja']).Volume, 0.05, tabor.SKRET)


class TestTabelaWfm(unittest.TestCase):
    """Tabela wymiarów oryginału nie wymaga FreeCAD."""

    def test_kazdy_wymiar_ma_zrodlo(self):
        from modelarstwo.wierne import wfm_wymiary as w
        for nazwa, (_, zrodlo, opis) in list(w.PUNKTY.items()) + list(w.MIARY.items()):
            self.assertIn(zrodlo, ('K', 'Z', 'P'), nazwa)
            self.assertTrue(opis, nazwa)
        self.assertEqual(len(w.tabela()), len(w.PUNKTY) + len(w.MIARY))

    def test_dane_fabryczne_sa_w_tabeli(self):
        from modelarstwo.wierne import wfm_wymiary as w
        # Motocykl stoi na podstawce, więc teleskopy są wysunięte i koło przednie jest o 60 mm dalej.
        self.assertEqual(w.punkt('os_przednia')[0] - w.punkt('os_tylna')[0], w.KATALOG['rozstaw osi'] + 60.0)
        self.assertEqual(2 * w.punkt('os_tylna')[1], w.KATALOG['średnica opony'])
        self.assertEqual(w.MIARY['kierownica_szer'][0], w.KATALOG['szerokość'])

    def test_zbiornik_jest_obly(self):
        """Uwaga użytkownika do wersji 4.0: zbiornik był za ostry. Zarysy nie mają naroży, a końce zamykają się łukiem."""
        import math
        from modelarstwo.wierne import wfm_wymiary as w
        for nazwa in ('gora', 'dol', 'bok'):
            p = w.ZBIORNIK[nazwa]
            katy = [math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) for a, b in zip(p, p[1:])]
            self.assertLess(max(abs(b - a) for a, b in zip(katy, katy[1:])), 32.0, nazwa)
        szerokosci = [y for _, y in w.ZBIORNIK['bok']]
        self.assertLess(max(szerokosci[0], szerokosci[-1]), 0.25 * max(szerokosci))


@unittest.skipUnless(App, 'Wymaga FreeCAD')
class TestZestawWfm(unittest.TestCase):
    """WFM M06 jest zestawem: każdy zespół oryginału to osobne części."""

    def test_zespoly_sa_osobnymi_czesciami(self):
        nazwy = {c.nazwa for c in zestaw('Motocykl WFM M06', 12).czesci}
        for n in ('Rama lewa', 'Rama tylna prawa', 'Karter lewy', 'Cylinder prawy', 'Głowica lewa', 'Gaźnik', 'Zbiornik lewy',
                  'Kanapa prawa', 'Skrzynka lewa', 'Puszka filtra', 'Błotnik tylny prawy', 'Błotnik przedni lewy', 'Półka dolna', 'Półka górna',
                  'Goleń lewa', 'Reflektor', 'Kierownica', 'Wahacz', 'Amortyzator prawy', 'Osłona łańcucha', 'Wydech', 'Tłumik',
                  'Pedał hamulca',
                  'Podstawka', 'Podnóżek lewy', 'Bagażnik', 'Koło tylne: opona', 'Koło przednie: obręcz prawa',
                  'Koło tylne: bęben prawy'):
            self.assertIn(n, nazwy)

    def test_opony_sa_z_tpu_a_obrecze_z_jednego_pliku(self):
        from modelarstwo.raport import DRUK
        z = zestaw('Motocykl WFM M06', 12)
        opony = [c for c in z.czesci if c.rodzaj == 'Opona']
        self.assertEqual(len(opony), 2)
        self.assertTrue(all(DRUK[c.druk].material == 'TPU' for c in opony))
        self.assertEqual(len(z.rodzaje()['Obręcz ze szprychami']), 4)

    def test_skala_jest_dokladna(self):
        """Rozstaw osi i średnica opony wychodzą z danych fabrycznych podzielonych przez skalę."""
        for skala in (12, 8) if PELNE else (12,):
            z = zestaw('Motocykl WFM M06', skala)
            opony = {c.nazwa: c.ksztalt.BoundBox for c in z.czesci if c.rodzaj == 'Opona'}
            tyl, przod = opony['Koło tylne: opona'], opony['Koło przednie: opona']
            self.assertAlmostEqual(tyl.ZLength * skala, 635.0, delta=0.5)
            self.assertAlmostEqual((tyl.Center.x - przod.Center.x) * skala, 1360.0, delta=0.5)
            self.assertAlmostEqual(przod.ZMin, 0.0, delta=0.01)

    def test_szprychy_polowek_mijaja_sie(self):
        """Druga połowa koła to ta sama część odwrócona, a mimo to szprychy nie pokrywają się."""
        z = {c.nazwa: c.ksztalt for c in zestaw('Motocykl WFM M06', 12).czesci}
        lewa, prawa = z['Koło tylne: obręcz lewa'], z['Koło tylne: obręcz prawa']
        odbita = lewa.mirror(App.Vector(0, 0, 0), App.Vector(0, 1, 0))
        self.assertLess(odbita.common(prawa).Volume, 0.9 * prawa.Volume)


@unittest.skipUnless(App, 'Wymaga FreeCAD')
class TestZestawSokol(unittest.TestCase):
    def test_zespoly_sa_osobnymi_czesciami(self):
        z = zestaw('Motocykl Sokół 600', 12)
        nazwy = {c.nazwa for c in z.czesci}
        self.assertGreater(len(nazwy), 50)
        for slowo in ('Karter', 'Cylinder', 'Głowica', 'Gaźnik', 'Skrzynia biegów', 'Zbiornik', 'Siodło', 'Bok widelca', 'Sprężyna widelca', 'Pokrywa napędu', 'Pole zbiornika', 'Wydech', 'Tłumik', 'Podstawka'):
            self.assertTrue(any(n.startswith(slowo) for n in nazwy), slowo)
        self.assertEqual(len(z.rodzaje()['Opona']), 2)

    def test_cylinder_ma_wysokosc_oryginalu(self):
        """W 5.0 żebra miały 124 mm zamiast około 190, bo mierzono je na zdjęciu zrobionym z góry."""
        z = zestaw('Motocykl Sokół 600', 12)
        c = {k.nazwa: k.ksztalt for k in z.czesci}
        kat = sokol_wymiary.MIARY['pochylenie_cylindra'][0]
        lewa = c['Cylinder lewy'].copy()
        lewa.rotate(App.Vector(0, 0, 0), App.Vector(0, 1, 0), kat)
        self.assertAlmostEqual(lewa.BoundBox.ZLength * 12, 189.0, delta=6)
        # Długość mierzymy na górnych żebrach, bo niżej wystaje króciec wydechu.
        gora = lewa.common(Part.makeBox(400, 400, 5, App.Vector(-200, -200, lewa.BoundBox.ZMax - 5)))
        self.assertAlmostEqual(gora.BoundBox.XLength * 12, 170.0, delta=6)
        self.assertGreater(c['Cylinder prawy'].BoundBox.YLength, c['Cylinder lewy'].BoundBox.YLength, 'zawory są z prawej')

    def test_glowica_miesci_sie_pod_zbiornikiem(self):
        c = {k.nazwa: k.ksztalt.BoundBox for k in zestaw('Motocykl Sokół 600', 12).czesci}
        self.assertLess(c['Głowica'].ZMax, c['Zbiornik lewy'].ZMin)

    def test_pokrywa_napedu_jest_tylko_po_lewej(self):
        pokrywy = [k for k in zestaw('Motocykl Sokół 600', 12).czesci if k.nazwa == 'Pokrywa napędu']
        self.assertEqual(len(pokrywy), 1)
        self.assertLess(pokrywy[0].ksztalt.BoundBox.YMax, 0)

    def test_skala_jest_dokladna(self):
        opony = {c.nazwa: c.ksztalt.BoundBox for c in zestaw('Motocykl Sokół 600', 12).czesci if c.rodzaj == 'Opona'}
        tyl, przod = opony['Koło tylne: opona'], opony['Koło przednie: opona']
        self.assertAlmostEqual(tyl.ZLength * 12, 683.0, delta=0.5)
        self.assertAlmostEqual((tyl.Center.x - przod.Center.x) * 12, 1430.0, delta=0.5)


@unittest.skipUnless(App, 'Wymaga FreeCAD')
class TestNazwyCzesci(unittest.TestCase):
    def test_kazda_nazwa_ma_tlumaczenie(self):
        # Nazwy części są w danych po polsku; panel i instrukcja tłumaczą je dopiero przy pokazywaniu.
        nazwy = {w for n, s in proby() for c in zestaw(n, s).czesci for w in (c.nazwa, c.rodzaj)}
        nazwy |= {k.nazwa for n, s in proby() for k in zestaw(n, s).kupne}
        for kod in ('en', 'ru'):
            znane = set(jezyk.katalog(kod).values())
            with mock.patch.object(jezyk, 'jezyk', return_value=kod):
                po_polsku = [n for n in nazwy if jezyk.Tn(n) == n and n not in znane or re.search('[ąćęłńśźż]', jezyk.Tn(n))]
            self.assertEqual(po_polsku, [], kod)


if __name__ == '__main__':
    unittest.main()
