"""Pełny szkolny i zachowanie ustawień wcześniejszej wersji."""
import unittest
from modelarstwo.projekt import Projekt
from modelarstwo.uklad_szkolny import UkladSzkolny
from test_szkolny_23 import projekt_szkolny,FreeCAD

def pelny(**zmiany):
    return projekt_szkolny(**(dict(konstrukcja='szkolny_pelny',podwozie=True)|zmiany))

class TestPelny(unittest.TestCase):
    def test_zapis(self):
        p=pelny()
        self.assertEqual(p,Projekt.wczytaj(p.json()))
        self.assertFalse(projekt_szkolny().podwozie)
    def test_limit_ogona(self):
        w=UkladSzkolny(600,950,190,34,50,168)
        self.assertLessEqual(w.polowa_ogona,168)
        self.assertGreater(w.vh,.30)

@unittest.skipUnless(FreeCAD,'Wymaga FreeCAD')
class TestBrylyPelnego(unittest.TestCase):
    def test_pelny(self):
        from modelarstwo.kolizje import sprawdz_przeciecia_brylowe
        from modelarstwo.orientacja import optymalna_orientacja
        p=pelny(); z=p.zbuduj()
        self.assertTrue(all(c.ksztalt.isValid() and len(c.ksztalt.Solids)==1 for c in z.czesci))
        self.assertTrue(all(optymalna_orientacja(c.ksztalt,p.pole_mm,pion=c.pion) for c in z.czesci))
        self.assertEqual(sprawdz_przeciecia_brylowe(z.pary()+[(k.nazwa,k.ksztalt) for k in z.kupne if k.ksztalt]),[])
        self.assertEqual(len(z.lot['lotki']),2)
        self.assertTrue(all(k['proba_15_stopni'] for k in z.lot['lotki']))
        self.assertGreaterEqual(z.lot['podwozie']['przeswit_smigla_mm'],22-1e-6)
        self.assertEqual(len(z.lot['stery']),3)
