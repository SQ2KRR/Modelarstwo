"""Komplet tłumaczeń: nowy tekst bez wpisu w obu katalogach ma zatrzymać wydanie, a nie wyjść dopiero na ekranie."""
import ast
import re
import unittest
from pathlib import Path
from unittest import mock

from modelarstwo import jezyk

DODATEK = Path(jezyk.__file__).parent
OBCE = ('en', 'ru')


def teksty(plik):
    """Stałe napisy podane do T(…) i Tn(…)."""
    for w in ast.walk(ast.parse(plik.read_text(encoding='utf-8'))):
        if (isinstance(w, ast.Call) and getattr(w.func, 'id', '') in ('T', 'Tn') and w.args
                and isinstance(w.args[0], ast.Constant) and isinstance(w.args[0].value, str)):
            yield w.args[0].value


def pola(tekst):
    return sorted(re.findall(r'\{\d[^}]*\}', tekst))


class TestTlumaczenia(unittest.TestCase):
    def test_kazdy_tekst_ma_tlumaczenie(self):
        uzyte = {t for p in DODATEK.rglob('*.py') for t in teksty(p)}
        self.assertGreater(len(uzyte), 500)
        for kod in OBCE:
            with self.subTest(jezyk=kod):
                self.assertEqual(sorted(uzyte - set(jezyk.katalog(kod))), [])

    def test_tlumaczenie_ma_te_same_pola(self):
        # Zgubione pole {0} usuwa z komunikatu liczbę albo nazwę części.
        for kod in OBCE:
            for polski, obcy in jezyk.katalog(kod).items():
                self.assertEqual(pola(polski), pola(obcy), (kod, polski))

    def test_nazwy_zlozone(self):
        with mock.patch.object(jezyk, 'jezyk', return_value='en'):
            self.assertEqual(jezyk.Tn('Pręt Ø2,5 mm, odcinek 17 mm (oś koła tylnego)'), 'Rod Ø2.5 mm, 17 mm piece (rear wheel axle)')
            self.assertEqual(jezyk.Tn('Koło tylne: obręcz lewa'), 'Rear wheel: left rim')
            self.assertEqual(jezyk.Tn('Opona 3'), 'Tyre 3')


if __name__ == '__main__':
    unittest.main()
