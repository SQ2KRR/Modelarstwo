"""Wyposażenie RC z katalogu i własne, łatwość lotu, dobór wielkości."""
from functools import lru_cache
import unittest

try:
    import FreeCAD as App
    from modelarstwo import kolizje
except ImportError:
    App = None

from modelarstwo import dobor, latwosc, wyposazenie as wyp
from modelarstwo.katalog import LATAJACE, wymiary_domyslne
from modelarstwo.projekt import Projekt

GORNOPLAT = 'Samolot górnopłat'
INNE = dict(serwo='mg90s', odbiornik='fs_ia6b', akumulator='3s2200_krotki', naped='bl2215_3s')


def projekt(nazwa=GORNOPLAT, mnoznik=1.0, wymiary=None, **opcje):
    return Projekt(nazwa, wymiary or wymiary_domyslne(nazwa, True), mnoznik, przeznaczenie='latajacy',
                   pole_mm=(900, 900, 900), **opcje)


@lru_cache(None)
def zestaw(nazwa=GORNOPLAT, mnoznik=1.0, inne=False):
    return projekt(nazwa, mnoznik, **(INNE if inne else {})).zbuduj()


class TestKomplet(unittest.TestCase):
    def test_katalog_ma_etykiety(self):
        self.assertEqual(set(wyp.ETYKIETY['serwo']), {*wyp.SERWA, wyp.WLASNE})
        self.assertEqual(set(wyp.ETYKIETY['odbiornik']), {*wyp.ODBIORNIKI, wyp.WLASNE})
        self.assertEqual(set(wyp.ETYKIETY['akumulator']), {'z_napedu', *wyp.AKUMULATORY, wyp.WLASNE})
        self.assertEqual(set(wyp.ETYKIETY_NAPEDOW), {'auto', *wyp.NAPEDY, wyp.WLASNE})

    def test_domyslny_komplet_to_dawne_stale(self):
        k = projekt().komplet()
        self.assertIs(k.serwo, wyp.SERWO)
        self.assertIs(k.odbiornik, wyp.ODBIORNIK)
        self.assertEqual([n for n, _ in k.kandydaci()], list(wyp.AUTO_NAPEDY))
        self.assertIs(k.naped_o_kluczu('sredni'), wyp.NAPEDY['sredni'])

    def test_akumulator_zastepuje_pakiet_z_zestawu(self):
        k = projekt(naped='sredni', akumulator='3s2200_krotki').komplet()
        (klucz, naped), = k.kandydaci()
        self.assertEqual(klucz, 'sredni')
        self.assertEqual(naped.akumulator.masa_g, 143.0)
        self.assertEqual(naped.silnik, wyp.NAPEDY['sredni'].silnik)

    def test_wlasne_wymiary(self):
        p = projekt(serwo='wlasny', serwo_wlasne=(20, 9, 22, 28, 12, 6), odbiornik='wlasny',
                    odbiornik_wlasny=(35, 18, 8, 5), akumulator='wlasny', akumulator_wlasny=(90, 30, 20, 120),
                    naped='wlasny', silnik_wlasny=(27.5, 30, 45, 16, 19, 3, 229, 640, 130))
        k = p.komplet()
        self.assertEqual((k.serwo.wymiary, k.serwo.uszy, k.serwo.masa_g), ((20, 9, 22), 28, 6))
        self.assertEqual(k.odbiornik.wymiary, (35, 18, 8))
        naped = k.naped_o_kluczu('wlasny')
        self.assertEqual((naped.rozstaw, naped.ciag_g, naped.akumulator.masa_g), ((16, 19), 640, 120))
        self.assertEqual(Projekt.wczytaj(p.json()), p)

    def test_bledne_dane(self):
        for opcje in ({'serwo': 'nieznane'}, {'akumulator_wlasny': (90, 30, 0, 120)}, {'odbiornik_wlasny': (1, 2, 3)},
                      {'silnik_wlasny': (28, 30, 50)}):
            with self.assertRaises(ValueError, msg=opcje):
                projekt(**opcje)
        with self.assertRaises(ValueError):
            wyp.Komplet('wlasny').kandydaci()
        with self.assertRaisesRegex(ValueError, 'uszy'):
            projekt(serwo='wlasny', serwo_wlasne=(23, 12, 27, 20, 16, 9)).komplet()


class TestLatwosc(unittest.TestCase):
    def ocena(self, masa, pole_dm2=30.0, zapas=12.0, ciag=0.8, vh=0.5, vv=0.03, wznios=6.0, gornoplat=True):
        from modelarstwo.fizyka import predkosc_minimalna
        v = 3.6 * predkosc_minimalna(masa, pole_dm2 * 1e4)
        return latwosc.ocen(masa, pole_dm2 * 1e4, v, zapas, ciag, vh, vv, wznios_stopnie=wznios, gornoplat=gornoplat)

    def test_obciazenie_szescienne(self):
        # 1 kg i 0,25 m² to 8 kg/m³; wynik nie zależy od skali modelu.
        self.assertAlmostEqual(latwosc.obciazenie_szescienne(1000, 25e4), 8.0)
        self.assertAlmostEqual(latwosc.obciazenie_szescienne(8000, 100e4), 8.0)

    def test_poziomy(self):
        self.assertEqual(self.ocena(900)['poziom'], 'łatwy')
        self.assertEqual(self.ocena(1400)['poziom'], 'średni')
        self.assertEqual(self.ocena(2000)['poziom'], 'trudny')
        self.assertEqual(self.ocena(900, wznios=0.0)['poziom'], 'średni')
        self.assertEqual(self.ocena(900, wznios=0.0, gornoplat=False)['poziom'], 'trudny')
        self.assertEqual(self.ocena(900, ciag=0.4)['poziom'], 'trudny')
        self.assertEqual(self.ocena(900, zapas=3.0)['poziom'], 'trudny')
        self.assertEqual(self.ocena(900, vh=0.0)['poziom'], 'średni')

    def test_podsumowanie_wskazuje_najslabszy_punkt(self):
        self.assertIn('łatwy', latwosc.podsumowanie(self.ocena(900)))
        tekst = latwosc.podsumowanie(self.ocena(2000))
        self.assertIn('trudny', tekst)
        self.assertIn('masa do wielkości', tekst)
        self.assertTrue(tekst.endswith('.'))


class TestDobor(unittest.TestCase):
    def test_kazdy_model_latajacy_ma_wzorzec(self):
        for nazwa in LATAJACE:
            self.assertEqual(dobor.wzorzec(nazwa).wymiary, wymiary_domyslne(nazwa, True))
        self.assertEqual(dobor.wzorzec(GORNOPLAT, 'kanaly'), dobor.wzorzec(GORNOPLAT, 'skorupa'))
        with self.assertRaises(ValueError):
            dobor.wzorzec('Dwupłat')

    def test_wiekszy_model_jest_lzejszy_na_swoja_wielkosc(self):
        k = wyp.Komplet('sredni')
        maly, duzy = (dobor.przewiduj(GORNOPLAT, 'skorupa', k, b, False) for b in (960, 1440))
        self.assertGreater(duzy.masa_g, maly.masa_g)
        self.assertLess(duzy.wcl, maly.wcl)
        self.assertLess(duzy.ciag, maly.ciag)

    def test_dobor_spelnia_progi(self):
        for model, konstrukcja, komplet in ((GORNOPLAT, 'szkolny', wyp.Komplet('mt2204_3s')),
                                            (GORNOPLAT, 'szkolny_pelny', wyp.Komplet()), ('Szybowiec', 'skorupa', wyp.Komplet())):
            with self.subTest(model=model, konstrukcja=konstrukcja):
                p = dobor.dobierz(model, konstrukcja, komplet)
                self.assertTrue(p.latwy and p.miesci_sie)
                self.assertLessEqual(p.wcl, latwosc.WCL_SZKOLNY)
                self.assertLessEqual(p.v_kmh, latwosc.V_LATWA)
                self.assertGreaterEqual(p.ciag, latwosc.CIAG_Z_REKI)
                # Model o krok mniejszy już progów nie spełnia: wynik jest najmniejszy z możliwych.
                self.assertFalse(dobor.przewiduj(model, konstrukcja, komplet, p.rozpietosc - dobor.KROK).latwy)
                self.assertIn('lata jak szkolny', dobor.opisz(p))

    def test_za_slaby_naped_dostaje_rade(self):
        p = dobor.dobierz(GORNOPLAT, 'skorupa', wyp.Komplet('mt2204_3s'))
        self.assertFalse(p.latwy)
        self.assertIn('mocniejszy napęd', dobor.opisz(p))

    def test_material_zmienia_wynik(self):
        """Zwykłe PLA jest około dwa razy cięższe od spienionego, więc ten sam szkolny przestaje być łatwy."""
        pla = ('PLA', 'PLA', 'PLA', 'PETG')
        lekki = dobor.przewiduj(GORNOPLAT, 'szkolny', wyp.Komplet('mt2204_3s'), 1000)
        ciezki = dobor.przewiduj(GORNOPLAT, 'szkolny', wyp.Komplet('mt2204_3s'), 1000, True, pla)
        self.assertTrue(lekki.latwy)
        self.assertFalse(ciezki.latwy)
        self.assertGreater(ciezki.masa_g, 1.25 * lekki.masa_g)
        self.assertFalse(dobor.dobierz(GORNOPLAT, 'szkolny', wyp.Komplet('mt2204_3s'), pla).latwy)

    def test_szkolny_tylko_w_opracowanym_zakresie(self):
        self.assertFalse(dobor.przewiduj(GORNOPLAT, 'szkolny', wyp.Komplet('mt2204_3s'), 1500).miesci_sie)
        p = dobor.dobierz(GORNOPLAT, 'szkolny', wyp.Komplet('bl2215_3s'), ('PLA', 'PLA', 'PLA', 'PETG'))
        self.assertLessEqual(p.rozpietosc, 1200)

    def test_ciezarek_w_opisie(self):
        p = dobor.przewiduj(GORNOPLAT, 'skorupa', wyp.Komplet('duzy'), 1440)
        self.assertGreater(p.ciezarek_g, 10)
        self.assertIn('ciężarka w nosie', dobor.opisz(p))


@unittest.skipUnless(App, 'Wymaga FreeCAD')
class TestBudowa(unittest.TestCase):
    def sprawdz(self, z):
        for c in z.czesci:
            self.assertTrue(c.ksztalt.isValid() and len(c.ksztalt.Solids) == 1, c.nazwa)
        self.assertEqual(kolizje.sprawdz_kolizje(z.pary() + [(f'{k.nazwa} {i}', k.ksztalt)
                                                             for i, k in enumerate(z.kupne) if k.ksztalt]), [])

    def test_model_bierze_wybrane_czesci(self):
        z = zestaw(inne=True)
        self.sprawdz(z)
        nazwy = [k.nazwa for k in z.kupne]
        self.assertEqual(sum('MG90S' in n for n in nazwy), 4)
        self.assertTrue(any('FS-iA6B' in n for n in nazwy))
        self.assertTrue(any('2200 mAh, krótki' in n for n in nazwy))
        self.assertEqual(z.lot['naped_klucz'], 'bl2215_3s')
        # Bryła akumulatora w modelu ma wymiary z katalogu, więc komora jest sprawdzona na prawdziwej części.
        from modelarstwo.granice import wymiary
        aku = next(k for k in z.kupne if 'Akumulator' in k.nazwa)
        self.assertEqual(sorted(round(x, 1) for x in wymiary(aku.ksztalt)), sorted(wyp.AKUMULATORY['3s2200_krotki'].wymiary))

    def test_wlasne_wyposazenie_buduje_sie(self):
        z = projekt(mnoznik=1.2, serwo='wlasny', serwo_wlasne=(23.5, 12.5, 26, 33, 16, 11), odbiornik='wlasny',
                    odbiornik_wlasny=(45, 25, 13, 12), akumulator='wlasny', akumulator_wlasny=(110, 36, 27, 195),
                    naped='wlasny', silnik_wlasny=(28, 32, 60, 16, 19, 3, 254, 900, 160)).zbuduj()
        self.sprawdz(z)
        self.assertEqual(z.lot['naped_klucz'], 'wlasny')
        self.assertTrue(any('wymiary własne' in k.nazwa and 'Akumulator' in k.nazwa for k in z.kupne))

    def test_szkolny_z_innym_serwem_i_odbiornikiem(self):
        z = projekt(wymiary=(600, 860, 170), konstrukcja='szkolny', naped='mt2204_3s', serwo='mg90s', odbiornik='er4',
                    material_kadluba='PLA', material_skrzydel='PLA', material_ogona='PLA', skora_mm=0.45,
                    natarcie_procent=33).zbuduj()
        nazwy = [k.nazwa for k in z.kupne]
        self.assertEqual(sum('MG90S' in n for n in nazwy), 2)
        self.assertTrue(any('ER4' in n for n in nazwy))
        from modelarstwo.kolizje import sprawdz_przeciecia_brylowe
        self.assertEqual(sprawdz_przeciecia_brylowe(z.pary() + [(k.nazwa, k.ksztalt) for k in z.kupne if k.ksztalt]), [])

    def test_ocena_latwosci_w_obliczeniach(self):
        maly, duzy = zestaw().lot['latwosc'], zestaw(mnoznik=1.5).lot['latwosc']
        self.assertEqual(maly['poziom'], 'trudny')        # 960 mm z pakietem 2200 mAh jest ciężki na swoją wielkość
        self.assertLess(duzy['wcl'], maly['wcl'])
        self.assertEqual(len(maly['kryteria']), 6)

    def test_srodek_masy_nie_zalezy_od_pociecia_kadluba(self):
        """Ten sam model w całości i w segmentach waży się w tym samym miejscu, więc nie potrzebuje ciężarka."""
        caly = zestaw().lot
        pociety = Projekt(GORNOPLAT, wymiary_domyslne(GORNOPLAT, True), przeznaczenie='latajacy',
                          pole_mm=(216, 216, 246)).zbuduj().lot
        self.assertEqual((caly['ciezarek_g'], pociety['ciezarek_g']), (0.0, 0.0))
        self.assertAlmostEqual(caly['srodek_policzony_mm'], pociety['srodek_policzony_mm'], delta=4.0)

    def test_przewidywana_masa_zgadza_sie_z_budowa(self):
        for nazwa, mnoznik in ((GORNOPLAT, 1.0), (GORNOPLAT, 1.5), ('Szybowiec', 1.0), ('Delta', 1.0)):
            with self.subTest(model=nazwa, mnoznik=mnoznik):
                lot = zestaw(nazwa, mnoznik).lot
                p = dobor.przewiduj(nazwa, 'skorupa', wyp.Komplet(lot['naped_klucz']), lot['rozpietosc_mm'])
                self.assertAlmostEqual(p.masa_g, lot['masa_g'], delta=0.10 * lot['masa_g'])
                self.assertAlmostEqual(p.wcl, lot['latwosc']['wcl'], delta=0.10 * p.wcl)
                self.assertAlmostEqual(abs(p.ciezarek_g), lot['ciezarek_g'], delta=0.04 * lot['masa_g'])

    def test_przewidywanie_szkolnego_z_pla(self):
        pla = dict(material_kadluba='PLA', material_skrzydel='PLA', material_ogona='PLA')
        lot = projekt(wymiary=(600, 860, 170), mnoznik=1.2, konstrukcja='szkolny', naped='mt2204_3s', skora_mm=0.45,
                      natarcie_procent=33, **pla).zbuduj().lot
        p = dobor.przewiduj(GORNOPLAT, 'szkolny', wyp.Komplet('mt2204_3s'), lot['rozpietosc_mm'], True,
                            ('PLA', 'PLA', 'PLA', 'PETG'))
        self.assertAlmostEqual(p.masa_g, lot['masa_g'], delta=0.10 * lot['masa_g'])


if __name__ == '__main__':
    unittest.main()
