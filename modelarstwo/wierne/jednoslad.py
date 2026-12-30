"""Części wspólne motocykli: rury ramy, koła, płyty widelca i widełek, korpus z dwóch połówek. Wymaga FreeCAD.

Układ każdego motocykla: przód przedniej opony w x = 0, jezdnia w z = 0, płaszczyzna
symetrii w y = 0. Korpus dzieli się w płaszczyźnie symetrii na dwie połowy drukowane
płaską stroną na stole, a koła obracają się na osiach z pręta między płaskimi płytami.
"""
from dataclasses import dataclass
import math

import Part

from ..bryly import V, plyta, pudlo, scal, walec
from ..ciecie import dodaj_kolki
from ..laczenie import polacz_kolkami
from ..zestaw import Kupne, liczba
from ..jezyk import T

__all__ = ['Jednoslad', 'rura', 'poprzeczka', 'luk', 'kolo', 'plyta_boczna', 'polowy', 'dodaj_kolo']


@dataclass(frozen=True)
class Jednoslad:
    """Wymiary oryginału w milimetrach, od których zależą części wspólne."""
    r: float                # promień koła z oponą
    xp: float               # oś koła przedniego
    xt: float               # oś koła tylnego
    opona: float            # szerokość opony
    plyta: tuple            # płyty widelca i widełek: od–do w osi y
    piasta: tuple = (250.0, 92.0)   # promień wgłębienia ze szprychami i promień piasty


def rura(m, a, b, r, y=0.0):
    """Rura między punktami (x, z) w płaszczyźnie równoległej do płaszczyzny symetrii."""
    p, q = V(m(a[0]), m(y), m(a[1])), V(m(b[0]), m(y), m(b[1]))
    return scal([Part.makeCylinder(r, (q - p).Length, p, q - p), Part.makeSphere(r, p), Part.makeSphere(r, q)])


def poprzeczka(m, punkt, r, polowa):
    return walec(r, 2 * m(polowa), m(punkt[0]), -m(polowa), m(punkt[1]))


def luk(m, j, x, wewn, zewn, polowa, od, do):
    """Wycinek pierścienia wokół osi koła: błotnik od kąta „od” do „do”, liczonych od tyłu przez górę."""
    pierscien = walec(m(zewn), 2 * m(polowa), m(x), -m(polowa), m(j.r)).cut(walec(m(wewn), 2 * m(polowa) + 2, m(x), -m(polowa) - 1, m(j.r)))
    d = 3 * m(zewn)
    katy = [math.radians(od + (do - od) * i / 8) for i in range(9)]
    klin = [V(m(x), -m(polowa) - 1, m(j.r))] + [V(m(x) + d * math.cos(a), -m(polowa) - 1, m(j.r) + d * math.sin(a)) for a in katy]
    wycinek = pierscien.common(plyta(klin, V(0, 2 * m(polowa) + 2, 0)))
    # Część wspólna wraca jako złożenie z jedną bryłą; sumowanie takiego złożenia z innymi bryłami bywa odrzucane.
    return wycinek.Solids[0] if len(wycinek.Solids) == 1 else wycinek


def kolo(m, j, x, os):
    """Koło ze szprychami jako cienką tarczą; piasta równa z oponą, więc drukuje się na płasko."""
    szer = m(j.opona)
    opona = walec(m(j.r), szer, m(x), -szer / 2, m(j.r))
    opona = opona.makeFillet(0.42 * szer, [e for e in opona.Edges if e.Closed])
    glebokosc = 0.36 * szer
    wnetrza = [walec(m(j.piasta[0]), glebokosc + 1, m(x), s * (szer / 2 - glebokosc), m(j.r), (0, s, 0)).cut(
        walec(m(j.piasta[1]), glebokosc + 3, m(x), s * (szer / 2 - glebokosc - 1), m(j.r), (0, s, 0))) for s in (-1, 1)]
    return opona.cut(wnetrza + [walec(os / 2 + m.luz, szer + 2, m(x), -szer / 2 - 1, m(j.r))])


def plyta_boczna(m, j, zarys, strona, otwory, x_osi, os):
    """Płaska płyta z otworami i wypustką dystansową przy osi koła; strona ±1."""
    y0, grubosc = strona * m(j.plyta[0]), m.detal(j.plyta[1] - j.plyta[0], 1.6)
    bryla = plyta([V(m(x), y0, m(z)) for x, z in zarys], V(0, strona * grubosc, 0), m(25))
    dystans = m(j.plyta[0] - j.opona / 2) - 0.3
    bryla = scal([bryla, walec(m(48), dystans, m(x_osi), y0, m(j.r), (0, -strona, 0))])
    return bryla.cut([walec(r, grubosc + dystans + 2, m(x), y0 - strona * (dystans + 1), m(z), (0, strona, 0)) for x, z, r in otwory])


def polowy(m, bryla, zestaw, kolor):
    """Dzieli korpus w płaszczyźnie symetrii i łączy połowy kołkami."""
    d = m(3000)
    lewa, prawa = (bryla.common(pudlo(-d, y, -d, 2 * d, d, 2 * d)) for y in (-d, 0))
    lewa, prawa, kolki, srednica = polacz_kolkami(lewa, prawa, 1, 0.0, 4.0, m.luz)
    zestaw.dodaj('Korpus lewy', lewa, kolor=kolor, rozsun=(0, -m(450), 0))
    nazwy = dodaj_kolki(zestaw, [(k, srednica) for k in kolki])
    zestaw.dodaj('Korpus prawy', prawa, kolor=kolor, rozsun=(0, m(450), 0))
    zestaw.krok(('Korpus lewy', *nazwy, 'Korpus prawy'), T('Sklej obie połowy korpusu płaskimi stronami; kołki ustawiają je '
                                                    'względem siebie. Ściśnij do związania kleju.'))


def dodaj_kolo(m, j, zestaw, nazwa, x, os, plyty, opis, kolor):
    zestaw.dodaj(nazwa, kolo(m, j, x, os), rodzaj='Koło motocykla', kolor=kolor, rozsun=(0, 0, -m(500)))
    dlugosc = int(2 * m(j.plyta[1]) + 1)
    zestaw.kupne.append(Kupne(f'Pręt Ø{liczba(os)} mm, odcinek {dlugosc} mm', 1, T('oś koła'),
                              walec(os / 2, dlugosc, m(x), -dlugosc / 2, m(j.r)), (0, 0, -m(500)), nazwa))
    zestaw.krok((*plyty, nazwa), opis)
