"""Statek, jednoślady, rakieta i satelita: proste zestawy poglądowe. Wymaga FreeCAD.

Części dają się wydrukować i złożyć, ale kształt jest tylko szkicem kategorii,
a nie opracowanym modelem.
"""
import math

import Part

from .bryly import V, klin, pudlo, scal, superelipsa, walec, zaokraglij
from .ciecie import dodaj_kolki
from .laczenie import polacz_kolkami
from .uklad import PRETY
from .zestaw import Kupne, Zestaw, liczba
from .jezyk import T

__all__ = ['TYPY', 'zbuduj']

SZARY, CIEMNY, JASNY = (0.45, 0.48, 0.52), (0.16, 0.17, 0.19), (0.92, 0.90, 0.84)
CZERWONY, NIEBIESKI = (0.72, 0.22, 0.17), (0.20, 0.36, 0.62)


def _sklej_na_kolki(zestaw, dol, gora, z, luz, rozsun):
    """Kołki na poziomym styku dwóch brył; zwraca bryły z gniazdami i nazwy kołków."""
    dol, gora, kolki, srednica = polacz_kolkami(dol, gora, 2, z, 5.0, luz)
    return dol, gora, dodaj_kolki(zestaw, [(k, srednica) for k in kolki], rozsun)


def _statek(l, b, h, os_, luz):
    zestaw = Zestaw()
    poklad = 0.36 * h
    linie = ((0.0, 0.05, 0.55), (0.06, 0.36, 0.75), (0.18, 0.72, 0.92), (0.35, 0.95, 1.0),
             (0.60, 1.0, 1.0), (0.85, 0.90, 0.85), (1.0, 0.70, 0.55))
    # Pełna bryła symetryczna względem pokładu, z której zostaje dolna połowa:
    # burty schodzą do pokładu pionowo, a płaski pokład drukuje się na stole.
    kadlub = Part.makeLoft([superelipsa(t * l, y * b / 2, poklad * (1 - g), poklad * (1 + g), 2.6)
                            for t, y, g in linie], True, False)
    kadlub = kadlub.common(pudlo(-1, -b, -h, l + 2, 2 * b, h + poklad))
    dom = zaokraglij(klin((0.30 * l, 0.70 * l, 0.27 * b, poklad), (0.31 * l, 0.70 * l, 0.26 * b, 0.60 * h)),
                     0.03 * b, lambda e: e.BoundBox.ZMax > poklad + 1)
    sterowka = zaokraglij(klin((0.34 * l, 0.52 * l, 0.22 * b, 0.58 * h), (0.33 * l, 0.52 * l, 0.22 * b, 0.86 * h)),
                          0.02 * b, lambda e: e.BoundBox.ZMax > 0.6 * h)
    komin = Part.makeCylinder(0.07 * b, 0.42 * h, V(0.61 * l, 0, 0.58 * h))
    nadbudowka = scal([dom, sterowka, komin])
    kadlub, nadbudowka, nazwy = _sklej_na_kolki(zestaw, kadlub, nadbudowka, poklad, luz, (0, 0, 0.25 * h))
    zestaw.dodaj('Kadłub', kadlub, kolor=CZERWONY)
    zestaw.dodaj('Nadbudówka', nadbudowka, kolor=JASNY, rozsun=(0, 0, 0.5 * h))
    zestaw.krok(('Kadłub', *nazwy, 'Nadbudówka'), T('Włóż kołki w pokład i przyklej na nie nadbudówkę.'))
    return zestaw


def _kolo(r, szer, rowek, os_, luz, szprychy, x):
    """Koło jednośladu ze szprychami; os_ to średnica osi."""
    obrecz = walec(r, szer, x, -szer / 2, r).cut(walec(r - rowek, szer, x, -szer / 2, r))
    piasta = walec(max(0.14 * r, os_ / 2 + luz + 1.2), szer, x, -szer / 2, r)
    ramiona = []
    for i in range(szprychy):
        grubosc = max(1.2, 0.06 * r)
        ramie = pudlo(x, -szer / 4, r - grubosc / 2, r - rowek / 2, szer / 2, grubosc)
        ramie.rotate(V(x, 0, r), V(0, 1, 0), 360 * i / szprychy)
        ramiona.append(ramie)
    return scal([obrecz, piasta] + ramiona).cut(walec(os_ / 2 + luz, szer, x, -szer / 2, r))


def _rury(odcinki, r):
    """Kratownica z rur z kulą w każdym węźle.

    Kula jest o 8% większa od rury: przy równych promieniach stykają się całą
    linią i jądro CAD oddaje niepoprawną bryłę.
    """
    wezly = []
    for koniec in (p for odcinek in odcinki for p in odcinek):
        if all((koniec - w).Length > 1e-6 for w in wezly):
            wezly.append(koniec)
    return ([Part.makeCylinder(r, (b - a).Length, a, b - a) for a, b in odcinki]
            + [Part.makeSphere(1.08 * r, w) for w in wezly])


def _rama(l, b, h, od_osi, rr, otwor, silnik):
    """Rama z widełkami po obu stronach kół; rr to promień rury."""
    r = 0.25 * h
    tyl, przod = V(0.2 * l, 0, r), V(0.8 * l, 0, r)
    suport, siodlo, glowka = V(0.45 * l, 0, 0.9 * r), V(0.40 * l, 0, 0.72 * h), V(0.70 * l, 0, 0.74 * h)
    kierownica, reka = glowka + V(-0.02 * l, 0, 0.12 * h), V(0, 0.42 * b, 0)
    rury = [(suport, siodlo), (siodlo, glowka), (suport, glowka), (glowka, kierownica),
            (kierownica - reka, kierownica), (kierownica, kierownica + reka)]
    bryly = [pudlo(0.33 * l, -0.16 * b, 0.70 * h, 0.14 * l, 0.32 * b, 0.075 * h)]
    for s in (-1, 1):
        bok = V(0, s * od_osi, 0)
        rury += [(p, p + bok) for p in (suport, siodlo, glowka)]
        rury += [(suport + bok, tyl + bok), (siodlo + bok, tyl + bok), (glowka + bok, przod + bok)]
        bryly += [walec(otwor + 1.4, 2.4 * rr, p.x, s * od_osi - 1.2 * rr, r) for p in (tyl, przod)]
    if silnik:
        bryly += [pudlo(0.42 * l, -0.22 * b, 0.62 * r, 0.16 * l, 0.44 * b, 0.26 * h),
                  pudlo(0.46 * l, -0.18 * b, 0.62 * h, 0.17 * l, 0.36 * b, 0.13 * h)]
    return scal(_rury(rury, rr) + bryly).cut([walec(otwor, 4 * od_osi, p.x, -2 * od_osi, r) for p in (tyl, przod)])


def _jednoslad(l, b, h, os_, luz, silnik):
    zestaw = Zestaw()
    r = 0.25 * h
    szer = (0.24 if silnik else 0.12) * b
    rr = max(1.2, 0.022 * h)
    od_osi = szer / 2 + 0.8 + 1.2 * rr
    d = next(p for p in PRETY if p <= min(os_, 2 * rr + 1.5) + 1e-6)
    zestaw.dodaj('Rama', _rama(l, b, h, od_osi, rr, d / 2 + luz, silnik), kolor=CZERWONY if silnik else NIEBIESKI)
    dlugosc = int(2 * (od_osi + 1.2 * rr))
    for nr, (x, znak) in enumerate(((0.2 * l, -1), (0.8 * l, 1)), 1):
        rozsun = (znak * 0.25 * l, 0, -0.3 * h)
        kolo = _kolo(r, szer, (0.3 if silnik else 0.16) * r, d, luz, 8, x)
        zestaw.dodaj(f'Koło {nr}', kolo, rodzaj='Koło', kolor=CIEMNY, rozsun=rozsun)
        zestaw.kupne.append(Kupne(f'Pręt Ø{liczba(d)} mm, odcinek {dlugosc} mm', 1, T('oś koła'),
                                  walec(d / 2, dlugosc, x, -dlugosc / 2, r), rozsun, 'Koło'))
    zestaw.krok(('Rama', 'Koło 1', 'Koło 2'), T('Wsuń koła między widełki i przełóż przez nie osie. '
                                              'Klej daj tylko na końce osi, w widełkach.'))
    zestaw.uwagi.append(T('Rama jest przestrzenna i wymaga podpór przy druku.'))
    return zestaw


def _rakieta(l, b, h, os_, luz):
    zestaw = Zestaw()
    r = 0.30 * min(b, h)
    z = 0.78 * l
    korpus = [walec(r, z, 0, 0, 0, (0, 0, 1))]
    g = max(1.6, 0.05 * r)
    for i in range(4):
        p = [V(0.5 * r, -g / 2, 0), V(b / 2, -g / 2, 0), V(b / 2, -g / 2, 0.08 * l), V(0.5 * r, -g / 2, 0.22 * l)]
        stabilizator = Part.Face(Part.makePolygon(p + p[:1])).extrude(V(0, g, 0))
        stabilizator.rotate(V(), V(0, 0, 1), 90 * i)
        korpus.append(stabilizator)
    # Ostrołuk zamiast stożka; koniec ścięty do średnicy, którą dysza jeszcze ułoży.
    druty = []
    for i in range(7):
        t = i / 6
        druty.append(Part.Wire(Part.makeCircle(max(0.6, r * math.sqrt(1 - t ** 1.7)) if t < 1 else 0.6,
                                               V(0, 0, z + t * (l - z)))))
    oslona = Part.makeLoft(druty, True, False)
    korpus, oslona, nazwy = _sklej_na_kolki(zestaw, scal(korpus), oslona, z, luz, (0, 0, 0.1 * l))
    zestaw.dodaj('Korpus', korpus, kolor=JASNY, strefy={2: [(-1, 0.24 * l)]})
    zestaw.dodaj('Osłona ładunku', oslona, kolor=CZERWONY, rozsun=(0, 0, 0.25 * l))
    zestaw.krok(('Korpus', *nazwy, 'Osłona ładunku'), T('Włóż kołki w korpus i przyklej osłonę ładunku.'))
    return zestaw


def _satelita(l, b, h, os_, luz):
    zestaw = Zestaw()
    a, g, wpust = 0.6 * l, max(1.6, 0.04 * h), 0.08 * h
    korpus = zaokraglij(pudlo(0, -h / 2, 0, a, h, h), 0.04 * h, lambda e: True)
    antena = scal([Part.makeCone(0.08 * h, 0.30 * h, 0.22 * h, V(a / 2, 0, h - 1)), walec(0.03 * h, 0.4 * h, a / 2, 0, h - 1, (0, 0, 1))])
    korpus = scal([korpus, antena])
    x0, x1 = 0.08 * a, 0.92 * a
    for znak, nazwa in ((-1, 'Panel lewy'), (1, 'Panel prawy')):
        od, do = znak * (h / 2 - wpust), znak * b / 2
        panel = pudlo(x0, min(od, do), h / 2 - g / 2, x1 - x0, abs(do - od), g)
        for i in range(1, 4):
            panel = panel.cut(pudlo(x0 + i * (x1 - x0) / 4 - 0.25, -b, h / 2 + g / 2 - 0.4, 0.5, 2 * b, 1))
        rog = min(od - znak * luz, znak * h)
        korpus = korpus.cut(pudlo(x0 - luz, rog, h / 2 - g / 2 - luz, x1 - x0 + 2 * luz, abs(znak * h - od + znak * luz), g + 2 * luz))
        zestaw.dodaj(nazwa, panel, kolor=NIEBIESKI, rozsun=(0, znak * 0.2 * b, 0))
    zestaw.dodaj('Korpus', korpus, kolor=SZARY)
    zestaw.krok(('Korpus', 'Panel lewy', 'Panel prawy'), T('Wklej panele w szczeliny po bokach korpusu.'))
    return zestaw


TYPY = {
    'statek': _statek,
    'rower': lambda *a: _jednoslad(*a, silnik=False),
    'motocykl': lambda *a: _jednoslad(*a, silnik=True),
    'rakieta': _rakieta,
    'satelita': _satelita,
}


def zbuduj(nazwa_typu, l, b, h, os_srednica=3.0, luz=0.15, funkcjonalny=False, szczegoly=True):
    """Zestaw części; warianty RC i uproszczony nie różnią się od zwykłego."""
    return TYPY[nazwa_typu](l, b, h, os_srednica, luz)
