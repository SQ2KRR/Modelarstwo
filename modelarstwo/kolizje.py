"""Przenikanie brył i odstępy. Styk nie jest kolizją objętościową."""
import Part

from .granice import granice, objetosc

__all__ = ['sprawdz_kolizje', 'sprawdz_odleglosci', 'czesc_wspolna']


# Tyle punktów wystarcza, żeby trafić w część zanurzoną choćby na 3% powierzchni.
PROBEK = 40


def _rozlaczne(ba, bb, tol):
    return any(getattr(ba, a + 'Max') + tol < getattr(bb, a + 'Min')
               or getattr(bb, a + 'Max') + tol < getattr(ba, a + 'Min') for a in 'XYZ')


def _siega_do_srodka(a, b):
    """Czy któryś punkt powierzchni b leży wyraźnie wewnątrz a."""
    g = granice(a)
    punkty = [p for p in b.tessellate(0.3)[0] if g.isInside(p)]
    krok = max(1, len(punkty) // PROBEK)
    powloki = Part.makeCompound(a.Shells)
    return any(a.isInside(p, 1e-3, False) and powloki.distToShape(Part.Vertex(p))[0] > 0.05
               for p in punkty[::krok])


def czesc_wspolna(a, b):
    """Objętość wspólna dwóch brył, z kontrolą punktową wyniku zerowego.

    Jądro CAD potrafi po cichu oddać zero dla brył, które się przenikają:
    w szybowcu 0.4 zgubiło tak prawe skrzydło. Dlatego pusty iloczyn brył,
    które się dotykają, sprawdzamy jeszcze punktami powierzchni.
    """
    wspolna = a.common(b)
    if wspolna.Solids:
        return objetosc(wspolna)
    if a.distToShape(b)[0] > 1e-6 or not (_siega_do_srodka(a, b) or _siega_do_srodka(b, a)):
        return 0.0
    return max(0.001, objetosc(a) + objetosc(b) - objetosc(a.fuse(b)))


def sprawdz_kolizje(czesci, tolerancja=0.05):
    """Lista (nazwa, nazwa, objętość wspólna) dla przenikających się części."""
    prog = max(1e-7, tolerancja ** 3)
    pudla = [granice(s) for _, s in czesci]
    wynik = []
    for i, (na, sa) in enumerate(czesci):
        for j in range(i + 1, len(czesci)):
            nb, sb = czesci[j]
            if _rozlaczne(pudla[i], pudla[j], 0):
                continue
            v = czesc_wspolna(sa, sb)
            if v > prog:
                wynik.append((na, nb, v))
    return wynik


def sprawdz_odleglosci(czesci, minimalna=0.):
    pudla = [granice(s) for _, s in czesci]
    wynik = []
    for i, (na, sa) in enumerate(czesci):
        for j in range(i + 1, len(czesci)):
            nb, sb = czesci[j]
            if _rozlaczne(pudla[i], pudla[j], minimalna):
                continue
            d = sa.distToShape(sb)[0]
            if d < minimalna:
                wynik.append((na, nb, d))
    return wynik


def sprawdz_przeciecia_brylowe(czesci, tolerancja=0.05):
    """Przecięcia objętościowe BRep, bez kosztownego próbkowania stycznych ścian.

    Dla wielokątnego szkolnego nie stosujemy heurystyki distToShape,
    która kończy proces FreeCAD 1.0 przy styku segmentów. Wynik zerowy
    oznacza brak wykrytego przecięcia, nie dowód prawidłowego montażu.
    """
    prog = max(1e-7, tolerancja**3)
    pudla = [granice(s) for _,s in czesci]
    wynik = []
    for i,(na,sa) in enumerate(czesci):
        a = pudla[i]
        for j in range(i+1,len(czesci)):
            nb,sb = czesci[j]
            b = pudla[j]
            if any(min(getattr(a,k+'Max'),getattr(b,k+'Max')) -
                   max(getattr(a,k+'Min'),getattr(b,k+'Min')) < 1e-6 for k in 'XYZ'):
                continue
            czesc = sa.common(sb)
            if czesc.Solids and czesc.Volume>prog:
                wynik.append((na,nb,czesc.Volume))
    return wynik
