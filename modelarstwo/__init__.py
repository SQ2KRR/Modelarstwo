"""Modelarstwo – modele pojazdów jako zestawy do wydrukowania i złożenia.

Warstwy (niższa nie zna wyższej):
- dane i obliczenia, bez FreeCAD: katalog, projekt, zestaw, planowanie, profile,
  fizyka, uklad, komora, wyposazenie, analiza, mechanika, podzespoly, bezpieczenstwo, raport,
- bryły: granice, bryly, laczenie, ciecie, kolizje, orientacja, mocowania, probnik,
- modele: samolot, latajacy, samochod, pozostale, modele, geometria, feature_modelarstwo,
- wyniki: dokument, instrukcja, instrukcja_lotu, eksport,
- okno: gui/*.
"""

# Jedyne miejsce z numerem wersji; zgodność package.xml i dokumentacji sprawdza test.
__version__ = '2.5'
