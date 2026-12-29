"""Regresje materiałów i trwałości ustawień."""
import json
import unittest
from modelarstwo.projekt import Projekt, SCHEMAT
from modelarstwo.raport import DRUK, klucz_materialu, masa_czesci, materialy_lotu
from modelarstwo.zestaw import Zestaw


class TestMaterialy(unittest.TestCase):
    def test_pla_ciezszy_od_lwpla(self):
        for klucz in ('lekki', 'plaski', 'hybryda', 'kanaly'):
            pla = klucz_materialu(klucz, 'PLA')
            self.assertEqual(DRUK[pla].material, 'PLA')
            self.assertAlmostEqual(masa_czesci(10000, 3000, pla) / masa_czesci(10000, 3000, klucz), 1.24/0.65)

    def test_grupy(self):
        z=Zestaw()
        for nazwa, druk in [('Kadłub','lekki'),('Pokrywa','plaski'),('Skrzydło lewe','kanaly'),
                             ('Lotka prawa','lekki'),('Ster wysokości','plaski'),('Dźwignia','mocny')]:
            z.dodaj(nazwa,None,druk=druk)
        materialy_lotu(z,'PLA','LW-PLA','PLA','PLA')
        self.assertEqual([c.druk for c in z.czesci],
                         ['lekki_pla','plaski_pla','kanaly','lekki','plaski_pla','mocny_pla'])

    def test_migracja(self):
        p=Projekt.wczytaj(json.dumps(dict(model='Samolot górnopłat',wymiary_mm=[660,960,225],schemat=4,
                                       przeznaczenie='latajacy',konstrukcja='hybryda')))
        self.assertEqual(p.schemat,SCHEMAT)
        self.assertEqual(p.material_kadluba,'LW-PLA')
        self.assertEqual(p.konstrukcja,'hybryda')

    def test_zapis(self):
        p=Projekt('Samolot górnopłat',(660,960,225),przeznaczenie='latajacy',konstrukcja='kanaly',
                  material_kadluba='PLA',material_skrzydel='PLA',material_ogona='PLA',material_mocowan='PLA',
                  skora_mm=.6,natarcie_procent=31.)
        self.assertEqual(Projekt.wczytaj(p.json()),p)

    def test_bledne_parametry(self):
        for kwargs in ({'material_skrzydel':'PETG'},{'skora_mm':.2},{'skora_mm':float('nan')}):
            with self.assertRaises(ValueError):
                Projekt('Samolot górnopłat',(660,960,225),**kwargs)

    def test_polozenie_plata(self):
        from modelarstwo.uklad import Uklad
        a=Uklad('samolot',660,960,225,latajacy=True)
        b=Uklad('samolot',660,960,225,latajacy=True,natarcie_procent=31.)
        self.assertAlmostEqual(a.plat.x,181.5)
        self.assertAlmostEqual(b.plat.x,204.6)
        self.assertGreater(b.x_docelowy,a.x_docelowy)
        with self.assertRaises(ValueError):
            Projekt('Samolot górnopłat',(660,960,225),natarcie_procent=40)
