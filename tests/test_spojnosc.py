"""Zgodność numerów, podpowiedzi i katalogu – bez FreeCAD."""
import ast
from pathlib import Path
import re
import unittest
import xml.etree.ElementTree as ET

import modelarstwo
from modelarstwo import katalog
from modelarstwo.gui.podpowiedzi import PODPOWIEDZI

KATALOG = Path(__file__).resolve().parent.parent
PAKIET = KATALOG / 'modelarstwo'


class TestWersja(unittest.TestCase):
    def test_jeden_numer_wszedzie(self):
        w = modelarstwo.__version__
        self.assertRegex(w, r'^\d+\.\d$')
        manifest = ET.parse(KATALOG / 'package.xml').getroot()
        # Menedżer dodatków FreeCAD wymaga trzech liczb; to jedyne miejsce z dopisanym zerem.
        self.assertEqual(manifest.find('{*}version').text, w + '.0')
        # Stronę główną tworzy SQ2KRR/standard/zbuduj.py: po nazwie stoi jej angielski odpowiednik, potem numer.
        self.assertRegex((KATALOG / 'README.md').read_text(encoding='utf-8'), rf'(?m)^# Modelarstwo( \([^)\n]+\))? {re.escape(w)}$')
        self.assertIn(f'## {w}', (KATALOG / 'CHANGELOG.md').read_text(encoding='utf-8'))
        self.assertIn(f'# Stan projektu {w}', (KATALOG / 'STAN_PROJEKTU.md').read_text(encoding='utf-8'))


class TestPodpowiedzi(unittest.TestCase):
    def test_kazdy_klucz_jest_uzyty(self):
        """Osierocona podpowiedź znaczy, że zniknęła kontrolka albo zmieniła nazwę."""
        kod = ''.join((PAKIET / 'gui' / p).read_text(encoding='utf-8') for p in ('panel.py', 'narzedzia.py'))
        for klucz in PODPOWIEDZI:
            wzor = re.escape(klucz)
            if klucz.startswith('dodaj_') or klucz.startswith('pole_'):
                wzor = klucz.split('_')[0] + '_'
            self.assertRegex(kod, wzor, klucz)

    def test_tresc(self):
        for klucz, tekst in PODPOWIEDZI.items():
            self.assertGreater(len(tekst), 15, klucz)
            self.assertTrue(tekst.endswith('.'), klucz)


class TestKatalog(unittest.TestCase):
    def test_kazdy_model_ma_opis_i_obraz(self):
        from modelarstwo.projekt import Projekt
        obrazy = {p.name for p in (PAKIET / 'zasoby' / 'podglad').glob('*.png')}
        self.assertEqual(len(obrazy), len(katalog.MODELE) + len(katalog.LATAJACE))
        self.assertEqual(sum(o.endswith('_lot.png') for o in obrazy), len(katalog.LATAJACE))
        self.assertLessEqual(set(katalog.LATAJACE), set(katalog.OPRACOWANE))
        self.assertEqual(set(katalog.OPISY), set(katalog.MODELE))
        self.assertLessEqual(set(katalog.OPRACOWANE), set(katalog.MODELE))
        for nazwa, dane in katalog.MODELE.items():
            Projekt(nazwa, dane[2:])

    def test_szkice_sa_nazwane_szkicami(self):
        for nazwa, opis in katalog.OPISY.items():
            self.assertEqual(opis.startswith('Szkic'), nazwa not in katalog.OPRACOWANE, nazwa)


class TestOffline(unittest.TestCase):
    def test_brak_sieci(self):
        for plik in PAKIET.rglob('*.py'):
            for wezel in ast.walk(ast.parse(plik.read_text(encoding='utf-8'))):
                nazwy = [a.name for a in wezel.names] if isinstance(wezel, (ast.Import, ast.ImportFrom)) else []
                modul = getattr(wezel, 'module', '') or ''
                for n in [*nazwy, modul]:
                    self.assertNotIn(n.split('.')[0], ('urllib', 'requests', 'socket', 'http'), plik.name)


if __name__ == '__main__':
    unittest.main()
