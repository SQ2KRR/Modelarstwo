"""Parametry i geometria prototypu szkolnego, niezależne od panelu."""
import json
import unittest
from modelarstwo.projekt import Projekt, SCHEMAT
from modelarstwo.uklad_szkolny import UkladSzkolny, WYMIARY_SZKOLNE
from modelarstwo.raport import masa_czesci

def projekt_szkolny(**zmiany):
    dane=dict(model='Samolot górnopłat',wymiary_mm=WYMIARY_SZKOLNE,
        przeznaczenie='latajacy',konstrukcja='szkolny',naped='mt2204_3s',
        material_kadluba='PLA',material_skrzydel='PLA',material_ogona='PLA',
        material_mocowan='PETG',skora_mm=.45,natarcie_procent=33,
        pole_mm=(170,170,170))
    return Projekt(**(dane|zmiany))

class TestSzkolny(unittest.TestCase):
    def test_schemat_i_zapis(self):
        p=projekt_szkolny()
        self.assertEqual(p,Projekt.wczytaj(p.json()))
        dane=json.loads(p.json()); dane.update(schemat=5,konstrukcja='kanaly')
        self.assertEqual(Projekt.wczytaj(json.dumps(dane)).schemat,SCHEMAT)
    def test_zakres(self):
        with self.assertRaises(ValueError): UkladSzkolny(400,860,170)
        with self.assertRaises(ValueError): projekt_szkolny(podwozie=True)
    def test_geometria(self):
        w=UkladSzkolny(*WYMIARY_SZKOLNE)
        self.assertAlmostEqual(w.pole_platow,w.c*w.b)
        self.assertLess(w.c,170); self.assertLess(w.polowa_ogona,170)
        self.assertTrue(.30<w.vh<.60)
        self.assertTrue(.02<w.vv<.05)
        self.assertAlmostEqual((w.x_neutralny-w.x_docelowy)/w.c,.12)
    def test_jawna_masa(self):
        self.assertAlmostEqual(masa_czesci(1000,600,'jawny_pla'),1.24)

try:
    import FreeCAD
except ImportError:
    FreeCAD=None

@unittest.skipUnless(FreeCAD,'Wymaga FreeCAD')
class TestBrylySzkolnego(unittest.TestCase):
    def test_preset_a1_mini(self):
        from modelarstwo.orientacja import optymalna_orientacja
        p=projekt_szkolny()
        z=p.zbuduj()
        self.assertTrue(all(c.ksztalt.isValid() and len(c.ksztalt.Solids)==1 for c in z.czesci))
        self.assertTrue(all(optymalna_orientacja(c.ksztalt,p.pole_mm,pion=c.pion) for c in z.czesci))
        from modelarstwo.kolizje import sprawdz_przeciecia_brylowe
        self.assertEqual(sprawdz_przeciecia_brylowe(z.pary()+[(k.nazwa,k.ksztalt) for k in z.kupne if k.ksztalt]),[])
        self.assertEqual(z.lot['wariant'],'szkolny')
        self.assertEqual(len(z.lot['stery']),2)
        self.assertTrue(z.lot['masa_g']>0)
