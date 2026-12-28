"""Instrukcja montażu jako jeden plik HTML z rysunkami. Wymaga FreeCAD.

Rysunki powstają z tych samych brył co pliki do druku, więc nie mogą się
z nimi rozejść. Plik nie sięga do internetu.
"""
from html import escape
import re

import FreeCAD as App
import Part
import TechDraw

from . import instrukcja_lotu
from .granice import granice
from .zestaw import liczba

__all__ = ['rysunek', 'instrukcja_html', 'zakupy', 'tabela']

V = App.Vector
# Kamera od lewej, z przodu i nieco z góry; po obrocie patrzymy wzdłuż osi Z.
WIDOK = App.Rotation(V(1, 0, 0), -62).multiply(App.Rotation(V(0, 0, 1), 40))

OSTRZEZENIE = ('Model wystawowy. Połączenia sprawdzono cyfrowo, bez obliczeń wytrzymałości: nie nadaje się do lotu ani do jazdy '
               'z napędem.')

STYL = '''
@page { size: A4; margin: 14mm }
body { font: 15px/1.5 "Segoe UI", "Noto Sans", "DejaVu Sans", sans-serif; color: #16191e;
       max-width: 860px; margin: 0 auto; padding: 24px 16px }
h1 { font-size: 26px; margin: 0 0 4px } h2 { font-size: 18px; margin: 28px 0 8px; border-bottom: 1px solid #c9ced5 }
table { border-collapse: collapse; width: 100% } th, td { text-align: left; padding: 5px 8px; border-bottom: 1px solid #dfe3e8; vertical-align: top }
th { font-weight: 600; font-size: 13px; color: #4b535e } .l { text-align: right; white-space: nowrap }
.krok { display: grid; grid-template-columns: 34px 1fr; gap: 4px 10px; margin: 18px 0; break-inside: avoid }
.krok b { font-size: 22px } .krok svg { grid-column: 2; max-height: 330px } svg { width: 100%; height: auto }
.uwaga { background: #fff4d6; border-left: 4px solid #c98a00; padding: 8px 12px }
.drobne { color: #4b535e; font-size: 13px }
@media (max-width: 600px) { .waskie { display: none } }
'''


def _przygotuj(ksztalt, przesuniecie):
    kopia = ksztalt.copy()
    kopia.translate(V(*przesuniecie))
    kopia.Placement = App.Placement(V(), WIDOK).multiply(kopia.Placement)
    return kopia


def _zaslonieta(nazwa, srodek, bryly):
    """Czy między środkiem części a kamerą stoi inna bryła."""
    promien = Part.makeLine(srodek, srodek + V(0, 0, 1e4))
    return any(b.distToShape(promien)[0] < 1e-6 for n, b in bryly if n != nazwa)


def _do_podpisania(bryly, pudla, numery):
    """Części z numerem; niewidoczną pomijamy, jeśli taki sam numer ma część widoczna."""
    widoczne = {n: not _zaslonieta(n, g.Center, bryly) for n, g in pudla if n in numery}
    podpisane = {numery[n] for n, widac in widoczne.items() if widac}
    return [(n, g) for n, g in pudla if n in numery and (widoczne[n] or numery[n] not in podpisane)]


def rysunek(elementy, numery=None):
    """SVG widoku brył. elementy: [(nazwa, bryła, przesunięcie)], numery: nazwa → numer."""
    bryly = [(n, _przygotuj(k, p)) for n, k, p in elementy]
    linie = TechDraw.projectToSVG(Part.makeCompound([b for _, b in bryly]), V(0, 0, 1))
    pudla = [(n, granice(b)) for n, b in bryly]
    x0, x1 = min(g.XMin for _, g in pudla), max(g.XMax for _, g in pudla)
    y0, y1 = min(g.YMin for _, g in pudla), max(g.YMax for _, g in pudla)
    skala = max(x1 - x0, y1 - y0) / 100
    kolka = []
    for nazwa, g in _do_podpisania(bryly, pudla, numery or {}):
        x, y = g.Center.x, -g.Center.y
        kolka.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{1.9 * skala:.2f}" fill="#fff" stroke="#b04a14" '
                     f'stroke-width="{0.3 * skala:.2f}"/><text x="{x:.1f}" y="{y + 0.8 * skala:.1f}" '
                     f'font-size="{2.3 * skala:.2f}" text-anchor="middle" fill="#16191e" '
                     f'font-family="sans-serif" font-weight="600">{numery[nazwa]}</text>')
    linie = re.sub(r'stroke-width="[\d.]+"', f'stroke-width="{0.16 * skala:.3f}"', linie)
    m = 3 * skala
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0 - m:.1f} {-y1 - m:.1f} '
            f'{x1 - x0 + 2 * m:.1f} {y1 - y0 + 2 * m:.1f}" role="img">{linie}{"".join(kolka)}</svg>')


def _numery(zestaw):
    """Nazwa części → numer jej rodzaju na liście."""
    return {c.nazwa: nr for nr, czesci in enumerate(zestaw.rodzaje().values(), 1) for c in czesci}


def tabela(naglowki, wiersze):
    """Tabela HTML; naglowki: [(tekst, atrybuty komórek)]."""
    glowa = ''.join(f'<th{k}>{escape(n)}</th>' for n, k in naglowki)
    cialo = ''.join('<tr>' + ''.join(f'<td{k}>{escape(str(w))}</td>' for w, (_, k) in zip(wiersz, naglowki)) + '</tr>'
                    for wiersz in wiersze)
    return f'<table><thead><tr>{glowa}</tr></thead><tbody>{cialo}</tbody></table>'


def _kroki(zestaw, numery):
    """Każdy krok: to, co już złożone, na miejscu, a części tego kroku odsunięte."""
    ksztalty = {c.nazwa: c for c in zestaw.czesci}
    zlozone, html = [], []
    for nr, krok in enumerate(zestaw.kroki, 1):
        ruchome = [n for n in krok.czesci if n in ksztalty]
        nowe = [n for n in ruchome if n not in zlozone]
        elementy = [(n, ksztalty[n].ksztalt, _odsuniecie(ksztalty, n, nowe)) for n in ruchome]
        elementy += [(n, ksztalty[n].ksztalt, _z_wlascicielem(ksztalty, n, ruchome)) for n in zlozone if n not in ruchome]
        elementy += [(k.nazwa, k.ksztalt, tuple(0.6 * x for x in k.rozsun)) for k in zestaw.kupne
                     if k.ksztalt and k.przy and any(n.startswith(k.przy) for n in ruchome)]
        rys = rysunek(elementy, {n: numery[n] for n in ruchome}) if elementy else ''
        html.append(f'<div class="krok"><b>{nr}</b><div>{escape(krok.opis)}</div>{rys}</div>')
        zlozone += nowe
    return ''.join(html)


def _z_wlascicielem(ksztalty, nazwa, ruchome):
    """Lotka przyklejona już do skrzydła przesuwa się na rysunku razem z nim."""
    przy = ksztalty[nazwa].przy
    wlasciciel = next((n for n in ruchome if przy and n.startswith(przy)), None)
    return _odsuniecie(ksztalty, wlasciciel, ruchome) if wlasciciel else (0, 0, 0)


def _odsuniecie(ksztalty, nazwa, nowe):
    """Segmenty jednej części rozsuwają się w szeregu, reszta – w swoim kierunku montażu."""
    czesc = ksztalty[nazwa]
    if any(czesc.rozsun):
        return tuple(0.6 * x for x in czesc.rozsun)
    segmenty = [n for n in nowe if n.rsplit(' ', 1)[0] == nazwa.rsplit(' ', 1)[0]]
    if len(segmenty) < 2:
        return (0, 0, 0)
    srodki = [granice(ksztalty[n].ksztalt).Center for n in segmenty]
    os = srodki[-1] - srodki[0]
    przesuniecie = os * (0.25 * (segmenty.index(nazwa) - (len(segmenty) - 1) / 2) / max(1, len(segmenty) - 1))
    return tuple(przesuniecie)


def zakupy(zestaw):
    """Elementy kupowane zsumowane po nazwie: [(nazwa, sztuk, do czego)]."""
    suma = {}
    for k in zestaw.kupne:
        ilosc, uwaga = suma.get(k.nazwa, (0, k.uwaga))
        suma[k.nazwa] = (ilosc + k.ilosc, uwaga)
    return [(n, i, u) for n, (i, u) in suma.items()]


def instrukcja_html(projekt, zestaw, wydruki, probnik=''):
    """wydruki: [(plik, nazwa, sztuk, (x, y, z), wskazówka)] w kolejności rodzajów."""
    numery = _numery(zestaw)
    rozlozony = rysunek([(c.nazwa, c.ksztalt, c.rozsun) for c in zestaw.czesci + zestaw.kupne if c.ksztalt], numery)
    prawo = ' class="l"'
    czesci = tabela([('Nr', ''), ('Część', ''), ('Szt.', prawo), ('Wymiary na stole [mm]', ' class="l waskie"'), ('Druk', '')],
                     [(i, n, s, ' × '.join(liczba(round(x, 1)) for x in w), u)
                      for i, (_, n, s, w, u) in enumerate(wydruki, 1)])
    tabela_zakupow = tabela([('Element', ''), ('Szt.', prawo), ('Do czego', '')], zakupy(zestaw))
    l, b, h = (liczba(round(x, 1)) for x in projekt.wymiary_modelu())
    uwagi = ''.join(f'<li>{escape(u)}</li>' for u in zestaw.uwagi)
    return f'''<!DOCTYPE html>
<html lang="pl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(projekt.model)} {projekt.wersja} – instrukcja montażu</title><style>{STYL}</style></head><body>
<h1>{escape(projekt.model)}</h1>
<p class="drobne">Instrukcja montażu, wersja projektu {projekt.wersja}. Model {l} × {b} × {h} mm (długość × szerokość × wysokość).</p>
{rozlozony}
<h2>Części do wydrukowania</h2>{czesci}
<p class="drobne">Pliki są już ustawione na stole. Nie obracaj ich w slicerze, chyba że wiesz po co.</p>
<h2>Do kupienia i docięcia</h2>{tabela_zakupow}
<h2>Zanim wydrukujesz całość</h2><p>Wydrukuj plik 00_probnik_luzu. {escape(probnik)} Obecny luz: {liczba(projekt.luz_mm)} mm na stronę.</p>
{instrukcja_lotu.przed_montazem(zestaw) if zestaw.lot else ''}
<h2>Montaż</h2>{_kroki(zestaw, numery)}
{instrukcja_lotu.po_montazu(zestaw.lot) if zestaw.lot else ''}
{f'<h2>Uwagi programu</h2><ul>{uwagi}</ul>' if uwagi else ''}
<p class="uwaga">{escape(instrukcja_lotu.OSTRZEZENIE if zestaw.lot else OSTRZEZENIE)}</p>
</body></html>
'''
