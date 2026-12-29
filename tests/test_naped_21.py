import json
import unittest
from modelarstwo.projekt import Projekt, SCHEMAT
from modelarstwo.wyposazenie import NAPEDY, AUTO_NAPEDY

class TestNaped21(unittest.TestCase):
    def test_mt2204(self):
        a,b = (NAPEDY[n] for n in ('mt2204_2s','mt2204_3s'))
        self.assertEqual((a.ciag_g,b.ciag_g),(240.,440.))
        self.assertEqual(b.masa_g, 150.5)
        self.assertNotIn('mt2204_3s', AUTO_NAPEDY)
        self.assertFalse(b.udzwignie(900))

    def test_migracja(self):
        p = Projekt.wczytaj(json.dumps(dict(model='Samolot górnopłat', wymiary_mm=[660,960,225], schemat=3,
                                             przeznaczenie='latajacy')))
        self.assertEqual((p.schemat,p.naped,p.konstrukcja,p.podwozie),(SCHEMAT,'auto','skorupa',False))

    def test_zapis(self):
        p=Projekt('Samolot górnopłat',(660,960,225),przeznaczenie='latajacy',
                  naped='mt2204_3s',konstrukcja='hybryda',poszycie_g_m2=22,podwozie=True)
        self.assertEqual(Projekt.wczytaj(p.json()),p)

    def test_odrzucenie(self):
        with self.assertRaises(ValueError):
            Projekt('Samolot górnopłat',(660,960,225),naped='niewiadomy')
        with self.assertRaises(ValueError):
            Projekt('Samolot górnopłat',(660,960,225),konstrukcja='hybryda')
