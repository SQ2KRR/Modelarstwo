"""Części wspólne samochodów wiernych: nadwozie z przekrojów, podział nad osiami, koła, zderzaki. Wymaga FreeCAD.

Układ: przód przedniego zderzaka w x = 0, jezdnia w z = 0. Nadwozie to dwie gładkie
bryły z przekrojów: dół z błotnikami i kabina. Model dzieli się poziomo tuż nad osiami
na podwozie i nadwozie. Moduł samochodu podaje wymiary w klasie Auto i funkcję ze
szczegółami, które ma tylko on: reflektory, kratę, lampy i linie blach.
"""
from dataclasses import dataclass
import math

import Part

from .. import profile
from ..bryly import V, plyta, pudlo, scal, superelipsa, walec
from ..ciecie import dodaj_kolki
from ..laczenie import polacz_kolkami
from ..samochod import WKRET
from ..uklad import PRETY
from ..zestaw import Kupne, Zestaw, liczba
from .tabor import Miara

__all__ = ['Auto', 'zbuduj', 'dol', 'kabina', 'szyba']


@dataclass(frozen=True)
class Auto:
    """Wymiary oryginału w milimetrach."""
    dlugosc: float
    szerokosc: float
    wysokosc: float
    osie: tuple                 # położenie osi przedniej i tylnej
    rozstaw_kol: tuple
    kolo: float                 # średnica koła z oponą
    opona: float
    pas: float                  # wysokość dolnej krawędzi szyb
    dol: tuple                  # (x, półszerokość, spód, wierzch, wykładnik przekroju)
    kabina: tuple               # (x, półszerokość, wysokość nad pasem, wykładnik)
    okna_boczne: tuple          # obrysy (x, z) szyb bocznych
    szyby: tuple                # przednia i tylna: (x0, x1, półszerokość, z0, z1)
    zderzak: tuple              # obrys (głębokość od końca, y), wysokość przedniego, tylnego, grubość, rozstaw wpustów
    rama: tuple                 # skrzynia pod podłogą: x, półszerokość, z, długość, wysokość
    wkrety: tuple               # położenie dwóch wkrętów łączących podwozie z nadwoziem
    kolory: dict


def _przekroje(tabela, gestosc=300.0):
    """Tabela zagęszczona co około 300 mm, bez falowania między rzadkimi przekrojami."""
    x0, x1 = tabela[0][0], tabela[-1][0]
    n = math.ceil((x1 - x0) / gestosc)
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        yield (x, *(profile.lagodnie([(t[0], t[k]) for t in tabela], x) for k in range(1, len(tabela[0]))))


def dol(m, a, skora=0.0):
    druty = [superelipsa(m(x), m(y) - skora, m(z0) + skora, m(z1) - skora, n) for x, y, z0, z1, n in _przekroje(a.dol)]
    return Part.makeLoft(druty, True, False)


def kabina(m, a, skora=0.0):
    """Kabina symetryczna względem pasa; jej dolna połowa chowa się w dole nadwozia."""
    druty = []
    for x, y, h, n in _przekroje(a.kabina):
        # Na końcach kabina jest niższa od grubości skórki, a przekrój nie może się wywrócić.
        h = max(max(m(h), 0.4) - skora, 0.15)
        druty.append(superelipsa(m(x), m(y) - skora, m(a.pas) - h, m(a.pas) + h, n))
    return Part.makeLoft(druty, True, False)



def _szyby(m, a):
    """Wgłębienia szyb równej głębokości na całej krzywiźnie kabiny.

    Forma bez pomniejszonej kabiny zostawia do wycięcia tylko warstwę przy powierzchni. Wspólna
    część formy z cienką skorupą byłaby prostsza, ale na gładkiej powierzchni jądro ją gubi.
    """
    wnetrze = kabina(m, a, m.rowek)
    pol = m(a.szerokosc)
    formy = [plyta([V(m(x), -pol, m(z)) for x, z in p], V(0, 2 * pol, 0), m(60)) for p in a.okna_boczne]
    formy += [szyba(m, *s) for s in a.szyby]
    return [f.cut(wnetrze) for f in formy]


def szyba(m, x0, x1, y, z0, z1):
    return plyta([V(m(x0), -m(y), m(z0)), V(m(x0), m(y), m(z0)), V(m(x0), 0.93 * m(y), m(z1)), V(m(x0), -0.93 * m(y), m(z1))],
                 V(m(x1 - x0), 0, 0), m(70))


def _nadkole(m, a, x, rozstaw):
    """Miejsce na koło: walec od wewnętrznej strony opony na zewnątrz, z zapasem 60 mm na promieniu."""
    y = m(rozstaw / 2 - a.opona / 2 - 35)
    r = m(a.kolo / 2 + 60)
    return [walec(r, m(900), m(x), s * y, m(a.kolo / 2), (0, s, 0)) for s in (-1, 1)]


def _zderzak(m, a, przod):
    """Zderzak jako gięta listwa z dwoma wpustami w nadwozie; drukuje się na płasko."""
    obrys, z_przod, z_tyl, grubosc_mm, wpust = a.zderzak
    s, x = (1, 0.0) if przod else (-1, a.dlugosc)
    z0, grubosc = m(z_przod if przod else z_tyl), m.detal(grubosc_mm, 1.2)
    listwa = plyta([V(m(x + s * g), m(b), z0) for g, b in obrys], V(0, 0, grubosc), m(40))
    # Wpust zaczyna się na czole nadwozia, inaczej szczelina byłaby zamkniętą kieszenią i zderzak by nie wszedł.
    od = m(a.dol[0][0]) if przod else m(a.dol[-1][0]) - m(110)
    wpusty = [pudlo(od, w * m(wpust) - m(45), z0 + 0.2 * grubosc, m(110), m(90), 0.6 * grubosc) for w in (-1, 1)]
    return listwa, wpusty


# --- podwozie i koła -----------------------------------------------------------

def _rama(m, a):
    """Skrzynia pod podłogą: daje grubość na wkręty i materiał wokół osi."""
    x, pol, z, dlugosc, wysokosc = a.rama
    return pudlo(m(x), -m(pol), m(z), m(dlugosc), 2 * m(pol), m(wysokosc))


def _kolo(m, a, x, y, strona, os):
    """Koło z kołpakiem: opona o zaokrąglonych barkach, wgłębiona felga i wypukły dekiel."""
    r, s = m(a.kolo / 2), m(a.opona)
    opona = Part.makeCylinder(r, s)
    opona = opona.makeFillet(min(0.3 * s, 0.16 * r), [e for e in opona.Edges if e.Closed])
    felga = Part.makeCylinder(0.62 * r, m.detal(30, 0.5), V(0, 0, s - m.detal(30, 0.5)))
    kolpak = Part.makeSphere(1.1 * r, V(0, 0, s - m.detal(30, 0.5) - 1.0 * r)).common(
        Part.makeCylinder(0.44 * r, s, V(0, 0, 0)))
    bryla = opona.cut(felga).fuse(kolpak).cut(Part.makeCylinder(os / 2 + m.luz, s - m.detal(45, 0.8)))
    bryla.rotate(V(), V(1, 0, 0), -90 * strona)
    bryla.translate(V(m(x), strona * (m(y) - s / 2), r))
    return bryla


def _polacz(m, a, podwozie, dol, podzial, zestaw):
    """Dwa wkręty od spodu w osi samochodu albo, w małej skali, kołki i klej."""
    spod = m(a.rama[2])
    zostaje = min(4.0, podzial - spod - 2.0)
    if zostaje < 1.6:
        podwozie, dol, kolki, srednica = polacz_kolkami(podwozie, dol, 2, podzial, 4.0, m.luz)
        nazwy = dodaj_kolki(zestaw, [(k, srednica) for k in kolki], (0, 0, -0.2 * m(a.wysokosc)))
        zestaw.krok(('Podwozie', *nazwy, 'Nadwozie'), 'Włóż kołki w podwozie i przyklej na nie nadwozie.')
        return podwozie, dol
    glebokosc = WKRET.dlugosc - zostaje + 1.0
    for x in (m(a.wkrety[0]), m(a.wkrety[1])):
        podwozie = podwozie.cut([walec(WKRET.przelot / 2, podzial, x, 0, 0, (0, 0, 1)),
                                 walec(WKRET.leb / 2, podzial - zostaje, x, 0, 0, (0, 0, 1))])
        dol = dol.cut(walec(WKRET.otwor / 2, glebokosc, x, 0, podzial, (0, 0, 1)))
    zestaw.kupne.append(Kupne(WKRET.nazwa, 2, 'łączy podwozie z nadwoziem'))
    zestaw.krok(('Podwozie', 'Nadwozie'), 'Połóż nadwozie dachem na miękkiej podkładce, przyłóż podwozie i wkręć od spodu dwa '
                                          'wkręty Ø2×10 mm. Dokręcaj powoli i przestań, gdy łeb usiądzie.')
    return podwozie, dol


def _scianka_nad_osia(m, a, os):
    """Materiał nad otworem osi; None, gdy podział wypadłby powyżej zderzaków i kabiny."""
    zapas = m(a.dol[0][2]) - m(a.kolo / 2) - os / 2 - m.luz
    return min(1.6, zapas) if zapas >= 0.6 else None


def _plaszczyzna_podzialu(m, a, os):
    return m(a.kolo / 2) + os / 2 + m.luz + _scianka_nad_osia(m, a, os)


def _podziel(m, a, dol, os):
    """(podwozie, górna część dołu nadwozia, płaszczyzna podziału tuż nad osiami)."""
    podzial = _plaszczyzna_podzialu(m, a, os)
    gora = dol.common(pudlo(-m(500), -m(1000), podzial, m(5000), m(2000), m(2000)))
    spod = scal([dol.common(pudlo(-m(500), -m(1000), 0, m(5000), m(2000), podzial)), _rama(m, a)])
    osie = [walec(os / 2 + m.luz + 0.1, m(2000), m(x), -m(1000), m(a.kolo / 2)) for x in a.osie]
    return spod.cut(osie), gora, podzial


def zbuduj(a, l, luz, os_mm, szczegoly):
    """Zestaw samochodu o długości l ze zderzakami.

    szczegoly(m) zwraca (bryły do dodania, bryły do wycięcia) w dole nadwozia.
    """
    m = Miara(l / a.dlugosc, luz)
    os = next((p for p in PRETY if p <= min(os_mm, 0.45 * m(a.kolo / 2)) + 1e-6 and _scianka_nad_osia(m, a, p)), None)
    if os is None:
        raise ValueError('W tak małej skali nie ma miejsca na oś. Wybierz większą skalę.')
    zestaw = Zestaw()
    podwozie, dol_, podzial = _podziel(m, a, _dol_ze_szczegolami(m, a, szczegoly), os)
    zderzaki = []
    for przod, nazwa in ((True, 'Zderzak przedni'), (False, 'Zderzak tylny')):
        listwa, wpusty = _zderzak(m, a, przod)
        bryla = scal([listwa.cut([dol_, podwozie]), *wpusty])
        dol_ = dol_.cut([_z_luzem(w, m.luz) for w in wpusty])
        podwozie = podwozie.cut([_z_luzem(w, m.luz) for w in wpusty])
        zderzaki.append((nazwa, bryla, (-0.25 * l if przod else 0.25 * l, 0, 0)))
    _dodaj_kola(m, a, os, zestaw)
    podwozie, dol_ = _polacz(m, a, podwozie, dol_, podzial, zestaw)
    # Kabina dochodzi na końcu: po zsumowaniu dwóch gładkich brył jądro myli się przy dalszych wycięciach.
    nadwozie = dol_.fuse(kabina(m, a).cut(_szyby(m, a)))
    h = m(a.wysokosc)
    zestaw.dodaj('Podwozie', podwozie, kolor=a.kolory['podwozie'], rozsun=(0, 0, -0.45 * h))
    zestaw.dodaj('Nadwozie', nadwozie, kolor=a.kolory['nadwozie'], rozsun=(0, 0, 0.35 * h))
    for nazwa, bryla, rozsun in zderzaki:
        zestaw.dodaj(nazwa, bryla, kolor=a.kolory['chrom'], rozsun=(rozsun[0], 0, 0.35 * h))
    zestaw.krok(('Nadwozie', 'Zderzak przedni', 'Zderzak tylny'),
                'Wklej zderzaki wpustami w szczeliny z przodu i z tyłu nadwozia.')
    return zestaw


def _dol_ze_szczegolami(m, a, szczegoly):
    """Dół nadwozia ze szczegółami modelu i nadkolami."""
    dodatki, wyciecia = szczegoly(m)
    bryla = dol(m, a).fuse(dodatki) if dodatki else dol(m, a)
    for x, rozstaw in zip(a.osie, a.rozstaw_kol):
        wyciecia = wyciecia + _nadkole(m, a, x, rozstaw)
    return bryla.cut(wyciecia)


def _z_luzem(pudlo_, luz):
    """Gniazdo większe od wpustu o luz z każdej strony."""
    g = pudlo_.BoundBox
    return pudlo(g.XMin - luz, g.YMin - luz, g.ZMin - luz, g.XLength + 2 * luz, g.YLength + 2 * luz, g.ZLength + 2 * luz)


def _dodaj_kola(m, a, os, zestaw):
    nazwy, h = [], m(a.wysokosc)
    for i, (x, rozstaw) in enumerate(zip(a.osie, a.rozstaw_kol)):
        for j, strona in enumerate((-1, 1)):
            nazwy.append(f'Koło {2 * i + j + 1}')
            zestaw.dodaj(nazwy[-1], _kolo(m, a, x, rozstaw / 2, strona, os), rodzaj='Koło', kolor=a.kolory['kolo'],
                         rozsun=(0, strona * 0.3 * m(a.szerokosc), -0.45 * h))
        dlugosc = int(m(rozstaw + a.opona) - 2 * m.detal(45, 0.8) - 0.5)
        zestaw.kupne.append(Kupne(f'Pręt Ø{liczba(os)} mm, odcinek {dlugosc} mm', 1, 'oś kół',
                                  walec(os / 2, dlugosc, m(x), -dlugosc / 2, m(a.kolo / 2)), (0, 0, -0.45 * h), 'Koło'))
    zestaw.krok(('Podwozie', *nazwy), f'Wklej koło na koniec każdej osi Ø{liczba(os)} mm, kołpakiem na zewnątrz. Przełóż osie '
                                      'przez podwozie i wklej drugie koła z półmilimetrowym luzem. Do otworów podwozia nie '
                                      'wpuszczaj kleju: osie mają się obracać.')
