"""Gabaryt i objętość liczone z samej powierzchni. Wymaga FreeCAD.

Dwie wielkości, które FreeCAD podaje od ręki, są tu zbyt niedokładne:
- `Shape.BoundBox` obejmuje punkty kontrolne powierzchni: połówka kadłuba
  o długości 110 mm dostaje 147 mm (od tego psuły się kołki, eksport i podział),
- `Shape.Volume` na ścianach z wyciętymi rowkami i gniazdami myli się o kilka
  do kilkunastu procent.
"""

__all__ = ['granice', 'wymiary', 'odcinki', 'objetosc']


def granice(ksztalt):
    """Prostopadłościan opisany na samej powierzchni bryły."""
    return ksztalt.optimalBoundingBox(False, False)


def wymiary(ksztalt):
    g = granice(ksztalt)
    return (g.XLength, g.YLength, g.ZLength)


def odcinki(ksztalt):
    """Zakres bryły na osiach X, Y, Z jako trzy pary (od, do)."""
    g = granice(ksztalt)
    return ((g.XMin, g.XMax), (g.YMin, g.YMax), (g.ZMin, g.ZMax))


def objetosc(ksztalt, dokladnosc=0.05):
    """Objętość z siatki powierzchni (mm³): suma czworościanów do punktu zerowego."""
    p, sciany = ksztalt.tessellate(dokladnosc)
    return abs(sum(p[i].dot(p[j].cross(p[k])) for i, j, k in sciany)) / 6
