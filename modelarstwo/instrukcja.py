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
from .zestaw import liczba_j
from .jezyk import T, Tn

__all__ = ['rysunek', 'instrukcja_html', 'zakupy', 'tabela']

V = App.Vector
# Kamera od lewej, z przodu i nieco z góry; po obrocie patrzymy wzdłuż osi Z.
WIDOK = App.Rotation(V(1, 0, 0), -62).multiply(App.Rotation(V(0, 0, 1), 40))
# Obrót o −90° wokół X stawia model na kołach: góra modelu (+Z) trafia na górę kartki.
Z_LEWEJ = App.Rotation(V(1, 0, 0), -90)
RZUTY = {'Z góry': App.Rotation(), 'Z lewego boku': Z_LEWEJ,
         'Od przodu': Z_LEWEJ.multiply(App.Rotation(V(0, 0, 1), 90))}

OSTRZEZENIE = (T('Model wystawowy. Połączenia sprawdzono cyfrowo, bez obliczeń wytrzymałości: nie nadaje się do lotu ani do jazdy '
               'z napędem.'))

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


def _przygotuj(ksztalt, przesuniecie, widok=WIDOK):
    kopia = ksztalt.copy()
    kopia.translate(V(*przesuniecie))
    kopia.Placement = App.Placement(V(), widok).multiply(kopia.Placement)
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


def rysunek(elementy, numery=None, widok=WIDOK, krawedziowy=False, przekroj=False):
    """SVG widoku brył. elementy: [(nazwa, bryła, przesunięcie)], numery: nazwa → numer."""
    if krawedziowy:
        return _rysunek_siatki(elementy, numery or {}, widok, przekroj)
    bryly = [(n, _przygotuj(k, p, widok)) for n, k, p in elementy]
    linie = TechDraw.projectToSVG(Part.makeCompound([b for _, b in bryly]), V(0, 0, 1))
    pudla = [(n, granice(b)) for n, b in bryly]
    x0, x1 = min(g.XMin for _, g in pudla), max(g.XMax for _, g in pudla)
    y0, y1 = min(g.YMin for _, g in pudla), max(g.YMax for _, g in pudla)
    skala = max(x1 - x0, y1 - y0) / 100
    kolka = []
    podpisy = [(n,g) for n,g in pudla if n in (numery or {})] if krawedziowy else _do_podpisania(bryly, pudla, numery or {})
    for nazwa, g in podpisy:
        x, y = g.Center.x, -g.Center.y
        kolka.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{1.9 * skala:.2f}" fill="#fff" stroke="#b04a14" '
                     f'stroke-width="{0.3 * skala:.2f}"/><text x="{x:.1f}" y="{y + 0.8 * skala:.1f}" '
                     f'font-size="{2.3 * skala:.2f}" text-anchor="middle" fill="#16191e" '
                     f'font-family="sans-serif" font-weight="600">{numery[nazwa]}</text>')
    linie = re.sub(r'stroke-width="[\d.]+"', f'stroke-width="{0.16 * skala:.3f}"', linie)
    m = 3 * skala
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0 - m:.1f} {-y1 - m:.1f} '
            f'{x1 - x0 + 2 * m:.1f} {y1 - y0 + 2 * m:.1f}" role="img">{linie}{"".join(kolka)}</svg>')


def _rysunek_siatki(elementy, numery, widok, przekroj=False):
    """Rzut siatki CAD z krawędziami niekoplanarnymi; bez operacji HLR.
    
    Przekrój to przecięcie trójkątów siatki płaszczyzną symetrii y=0.
    """
    drogi, podpisy, xs, ys = [], [], [], []
    def dodaj(p,q):
        xs.extend((p.x,q.x)); ys.extend((-p.y,-q.y))
        if (p-q).Length>1e-6:
            drogi.append(f'M{p.x:.2f},{-p.y:.2f} L{q.x:.2f},{-q.y:.2f}')
    for nazwa,bryla,przes in elementy:
        punkty,troj = bryla.tessellate(.15)
        przesuniecie=V(*przes)
        lokalne=[p+przesuniecie for p in punkty]
        rzut=[widok.multVec(p) for p in lokalne]
        if przekroj:
            for t in troj:
                p=[lokalne[i] for i in t]
                przec=[]
                for a,b in zip(p,p[1:]+p[:1]):
                    if abs(a.y)<1e-6: przec.append(a)
                    if a.y*b.y < -1e-12: przec.append(a+(b-a)*(-a.y/(b.y-a.y)))
                if len(przec)==2:
                    dodaj(*(widok.multVec(v) for v in przec))
                elif len(przec)==3:
                    for a,b in zip(przec,przec[1:]+przec[:1]): dodaj(widok.multVec(a),widok.multVec(b))
            continue
        krawedzie={}
        # Współrzędne jako klucze: połączenie siatek oddzielnych ścian CAD.
        klucze=[tuple(round(v,5) for v in (p.x,p.y,p.z)) for p in lokalne]
        for i,j,k in troj:
            n=(lokalne[j]-lokalne[i]).cross(lokalne[k]-lokalne[i])
            if n.Length<1e-10: continue
            n.normalize()
            for a,b in ((i,j),(j,k),(k,i)):
                klucz=tuple(sorted((klucze[a],klucze[b])))
                if klucz in krawedzie:
                    dawny,_,_,widoczna=krawedzie[klucz]
                    krawedzie[klucz]=(dawny,a,b,bool(widoczna) or abs(dawny.dot(n))<.999)
                else:
                    krawedzie[klucz]=(n,a,b,None)
        for _,a,b,widoczna in krawedzie.values():
            if widoczna is not False:
                dodaj(rzut[a],rzut[b])
        if rzut and nazwa in numery:
            podpisy.append(((min(p.x for p in rzut)+max(p.x for p in rzut))/2,
                             -(min(p.y for p in rzut)+max(p.y for p in rzut))/2,numery[nazwa]))
    if not xs: return T('<p>Brak przecięcia w wybranej płaszczyźnie.</p>')
    x0,x1,y0,y1=min(xs),max(xs),min(ys),max(ys)
    skala=max(x1-x0,y1-y0,1)/100
    m=3*skala
    podpis=''.join(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{1.9*skala:.2f}" fill="white" stroke="#b04a14"/><text x="{x:.2f}" y="{y+.8*skala:.2f}" font-size="{2.3*skala:.2f}" text-anchor="middle">{n}</text>' for x,y,n in podpisy)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0-m:.2f} {y0-m:.2f} {x1-x0+2*m:.2f} {y1-y0+2*m:.2f}" role="img">'
            f'<path fill="none" stroke="#283340" stroke-opacity=".65" stroke-width="{.16*skala:.3f}" d="'+' '.join(drogi)+'"/>'+podpis+'</svg>')


def _szkolny(zestaw):
    return bool(zestaw.lot and zestaw.lot.get('wariant') == 'szkolny')


def _numery(zestaw):
    """Nazwa części → numer jej rodzaju na liście."""
    return {c.nazwa: nr for nr, czesci in enumerate(zestaw.rodzaje().values(), 1) for c in czesci}


def tabela(naglowki, wiersze):
    """Tabela HTML; naglowki: [(tekst, atrybuty komórek)]."""
    glowa = ''.join(f'<th{k}>{escape(n)}</th>' for n, k in naglowki)
    cialo = ''.join('<tr>' + ''.join(f'<td{k}>{escape(str(Tn(w)))}</td>' for w, (_, k) in zip(wiersz, naglowki)) + '</tr>'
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
        rys = rysunek(elementy, {n: numery[n] for n in ruchome}, krawedziowy=_szkolny(zestaw)) if elementy else ''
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


def _oryginal(projekt, zestaw):
    """Model konkretnej konstrukcji: skąd są wymiary i co uproszczono."""
    if not zestaw.karta:
        return ''
    from .wierne.karty import KARTY, opis_skali
    k = KARTY[zestaw.karta]
    l, b, h = k.wymiary
    zrodla = ''.join(f'<li>{escape(z)}</li>' for z in k.zrodla)
    return (T("<h2>Oryginał i skala</h2><p>{0} {1}, {2}. Wymiary oryginału: {3} × {4} × {5} mm. Model w skali {6}.</p><p>{7}</p><p class=\"drobne\">Źródła wymiarów:</p><ul class=\"drobne\">{8}</ul>").format(escape(k.opis), escape(T(k.producent)), escape(k.lata), l, b, h, opis_skali(projekt.skala), escape(k.uproszczenia), zrodla))


def instrukcja_html(projekt, zestaw, wydruki, probnik='', samodzielna=False):
    """wydruki: [(plik, nazwa, sztuk, (x, y, z), wskazówka)] w kolejności rodzajów."""
    numery = _numery(zestaw)
    rozlozony = rysunek([(c.nazwa, c.ksztalt, c.rozsun) for c in zestaw.czesci + zestaw.kupne if c.ksztalt], numery, krawedziowy=_szkolny(zestaw))
    widoki = widoki_zlozenia(zestaw)
    prawo = ' class="l"'
    naglowek_wymiarow = T('Wymiary części [mm]') if samodzielna else T('Wymiary na stole [mm]')
    opis_wydrukow = (T('Wymiary w położeniu montażowym; pliki do druku nie zostały wyeksportowane.') if samodzielna
                     else T('Pliki są już ustawione na stole. Nie obracaj ich w slicerze, chyba że wiesz po co.'))
    czesci = tabela([(T('Nr'), ''), (T('Część'), ''), (T('Szt.'), prawo), (naglowek_wymiarow, ' class="l waskie"'), (T('Druk'), '')],
                     [(i, n, s, ' × '.join(liczba_j(round(x, 1)) for x in w), u)
                      for i, (_, n, s, w, u) in enumerate(wydruki, 1)])
    tabela_zakupow = tabela([(T('Element'), ''), (T('Szt.'), prawo), (T('Do czego'), '')], zakupy(zestaw))
    l, b, h = (liczba_j(round(x, 1)) for x in projekt.wymiary_modelu())
    uwagi = ''.join(f'<li>{escape(u)}</li>' for u in zestaw.uwagi)
    return T("<!DOCTYPE html>\n<html lang=\"pl\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n<title>{0} {1} – instrukcja montażu</title><style>{2}</style></head><body>\n<h1>{3}</h1>\n<p class=\"drobne\">Instrukcja montażu, wersja projektu {4}. Model {5} × {6} × {7} mm (długość × szerokość × wysokość).</p>\n{8}\n{9}\n{10}\n{11}\n<h2>Części do wydrukowania</h2>{12}\n<p class=\"drobne\">{13}</p>\n<h2>Do kupienia i docięcia</h2>{14}\n<h2>Zanim wydrukujesz całość</h2><p>Wydrukuj plik 00_probnik_luzu. {15} Obecny luz: {16} mm na stronę.</p>\n{17}\n<h2>Montaż</h2>{18}\n{19}\n{20}\n<p class=\"uwaga\">{21}</p>\n</body></html>\n").format(escape(Tn(projekt.model)), projekt.wersja, STYL, escape(Tn(projekt.model)), projekt.wersja, l, b, h, T('<p class="drobne">Szkolny: rzuty krawędziowe z geometrii CAD, bez ukrywania zasłoniętych linii.</p>') if _szkolny(zestaw) else '', rozlozony, widoki, _oryginal(projekt, zestaw), czesci, opis_wydrukow, tabela_zakupow, escape(probnik), liczba_j(projekt.luz_mm), instrukcja_lotu.przed_montazem(zestaw) if zestaw.lot else '', _kroki(zestaw, numery), instrukcja_lotu.po_montazu(zestaw.lot) if zestaw.lot else '', T('<h2>Uwagi programu</h2><ul>{0}</ul>').format(uwagi) if uwagi else '', escape((instrukcja_lotu.OSTRZEZENIE_SZKOLNY if zestaw.lot.get('wariant') == 'szkolny' else instrukcja_lotu.OSTRZEZENIE) if zestaw.lot else OSTRZEZENIE))


def widoki_zlozenia(zestaw):
    """Trzy rzuty i rzeczywisty przekrój połówkowy modelu RC."""
    elementy = [(c.nazwa, c.ksztalt, (0, 0, 0)) for c in zestaw.czesci + zestaw.kupne if c.ksztalt]
    if not elementy:
        return ''
    html = [T('<h2>Rysunek złożeniowy</h2>')]
    for nazwa, obrot in RZUTY.items():
        html.append(f'<h3>{T(nazwa)}</h3>{rysunek(elementy, widok=obrot, krawedziowy=_szkolny(zestaw))}')
    if _szkolny(zestaw):
        html.append(T('<h3>Przekrój wzdłuż osi kadłuba</h3><p class="drobne">Przecięcie siatki CAD płaszczyzną symetrii, bez kreskowania.</p>')
                    + rysunek(elementy, widok=Z_LEWEJ, krawedziowy=True, przekroj=True))
    elif zestaw.lot:
        g = granice(Part.makeCompound([b for _, b, _ in elementy]))
        # Kamera patrzy z lewej (−Y), więc zostaje prawa połowa. Pozostałe bryły są rzeczywistą geometrią.
        forma = Part.makeBox(g.XLength+2, max(g.YMax, 1)+1, g.ZLength+2, V(g.XMin-1, 0, g.ZMin-1))
        przekroj = []
        for n, b, p in elementy:
            polowa = b.common(forma)
            if polowa.Solids:
                przekroj.append((n, polowa, p))
        if przekroj:
            html.append(T('<h3>Przekrój połówkowy wzdłuż osi kadłuba</h3>'
                        '<p class="drobne">Widok po odcięciu połowy modelu; bez kreskowania.</p>')
                        + rysunek(przekroj, widok=Z_LEWEJ, krawedziowy=_szkolny(zestaw)))
    return ''.join(html)
