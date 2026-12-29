"""Test rzeczywistej geometrii CAD kanałów, nie wymaga GUI."""
import unittest
try:
    import FreeCAD
    import Part
except ImportError:
    FreeCAD = None

@unittest.skipUnless(FreeCAD, 'Wymaga FreeCAD')
class TestKanaly(unittest.TestCase):
    def test_symetria_i_odchudzenie(self):
        from modelarstwo.uklad import Uklad
        from modelarstwo.latajacy import (_dzwigar,_lotka,_kieszen_serwa,_wybrania_serwa,
                                          _forma_lotki,_znak_srodka,OBCIAZENIE)
        from modelarstwo.samolot import skrzydlo
        from modelarstwo.bryly import walec
        from modelarstwo.drukowane_skrzydlo import wydraz
        w=Uklad('samolot',660,960,225,latajacy=True)
        d=_dzwigar(w,OBCIAZENIE*w.pole_platow)
        rura,x,z,zasieg=d
        p=w.plat
        ya,yb=_lotka(w)
        k=_kieszen_serwa(w,ya+14,x,rura[0]/2)
        masy=[]
        for znak in (-1,1):
            cale=skrzydlo(p,znak).cut(walec(rura[0]/2+w.luz,zasieg,x,0,z,(0,znak,0)))
            b=cale.cut([*_wybrania_serwa(p,k,znak),_forma_lotki(p,ya,yb,znak,0.,0.),_znak_srodka(w,znak)])
            a=wydraz(w,b,d,k,znak,.55)
            self.assertTrue(a.isValid())
            self.assertEqual(len(a.Solids),1)
            self.assertLess(a.Volume, b.Volume*.5)
            self.assertGreater(a.Volume,0)
            masy.append(a.Volume)
        self.assertAlmostEqual(masy[0]/masy[1],1.,delta=.005)
