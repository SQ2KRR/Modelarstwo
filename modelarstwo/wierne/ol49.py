"""Parowóz Ol49 z tendrem 25D49. Wymaga FreeCAD.

Kształt pochodzi z tabeli ol49_wymiary.py. Układ: lico przednich zderzaków w x = 0, główka szyny
w z = 0. Ostoja jest skrzynią między kołami, a koła siedzą na końcach osi z pręta. Na ostoi leży
pomost, a na nim dymnica z odchylnicami i kocioł; budka z czarnym blokiem szyb stoi z tyłu.
Tender jest zwykłym pojazdem na dwóch wózkach z tabor.py i wisi na dyszlu wsuniętym w ostoję.

Model wystawowy: wiązary i korbowody są przyklejone do kół, więc koła wiązane się nie obracają.
"""
import math

import FreeCAD as App
import Part

from ..bryly import V, plyta, pudlo, scal, walec, zaokraglij
from ..ciecie import dodaj_kolki
from ..jezyk import T
from ..laczenie import polacz_kolkami
from ..samochod import WKRET
from ..uklad import PRETY
from ..zestaw import Kupne, Zestaw, liczba
from . import ol49_wymiary as W, tabor
from .tabor import Lok, Miara, Podwozie, reflektor

__all__ = ['zbuduj', 'DLUGOSC']

DLUGOSC, SZEROKOSC, WYSOKOSC = W.KATALOG['długość'], W.KATALOG['szerokość'], W.KATALOG['wysokość']
PAROWOZ = W.KATALOG['długość parowozu']
KOLO_TOCZNE, KOLO_WIAZANE = W.KATALOG['koło toczne'], W.KATALOG['koło wiązane']
KORBA = W.KATALOG['skok tłoka'] / 2
OSTOJA = (1150.0, 13000.0, 760.0, W.POMOST - W.GRUBOSC_POMOSTU)     # x od, do, spód, wierzch
DYSZEL = (12340.0, 1120.0, 120.0, 180.0)        # początek, spód, wysokość, półszerokość
SWORZEN = 12470.0
P = Lok(PAROWOZ, 2900.0, W.POMOST, W.GRUBOSC_POMOSTU, (), 0.0, KOLO_WIAZANE, ())
TENDER = Lok(DLUGOSC - PAROWOZ, 2900.0, W.TENDER_POMOST, 250.0, W.TENDER_CZOPY, W.TENDER_BAZA, W.TENDER_KOLO, (),
             sprezyny=((0.0, 420.0, 640.0),))
CZARNY, ZIELONY, CZERWONY = (0.10, 0.11, 0.12), (0.24, 0.56, 0.42), (0.66, 0.13, 0.10)
STAL, BRAZ = (0.70, 0.71, 0.73), (0.25, 0.20, 0.18)


def _kola(m, srednica, os):
    """Wymiary koła drukowanego: obrzeże od środka toru, bieżnia na zewnątrz."""
    r = m(srednica) / 2
    return Podwozie(r, m(1435), 0.0, 0.0, os, None, m.detal(30, 0.7), m.detal(105, 1.6), max(0.4, min(0.09 * r, 0.8)))


def _polowa_ostoi(p):
    """Ostoja wypełnia odstęp między kołami, więc sama trzyma je w rozstawie toru."""
    return p.tor / 2 - p.obrzeze - 0.15


def _wzdluz(m, r, od, do, z=W.OS_KOTLA):
    return walec(m(r), m(do - od), m(od), 0, m(z), (1, 0, 0))


# --- ostoja parowozu ------------------------------------------------------------

def _ostoja(m, pn, pt, os):
    """Skrzynia między kołami z maźnicami osi tocznych i popielnikiem; drukowana płaskim wierzchem do stołu."""
    y = _polowa_ostoi(pn)
    x0, x1, z0, z1 = OSTOJA
    # Przód ścięty równolegle do pochylni pomostu, która na nim leży.
    d = _grubosc_pochylni(m) + 0.1
    (xa, za), (xb, zb) = W.FARTUCH
    nachylenie = (xb - xa) / (zb - za)
    zp = m(W.CZOLOWNICA[2])
    bok = [(m(x0), m(z0)), (m(x1), m(z0)), (m(x1), m(z1)), (m(xa) + d + nachylenie * (m(z1) - zp), m(z1)), (m(xa) + d, zp), (m(x0), zp - 1.0)]
    bryly = [plyta([V(a, -y, b) for a, b in bok], V(0, 2 * y, 0))]
    # Osie toczne leżą niżej niż spód ostoi, stąd maźnice schodzące do nich.
    bryly += [pudlo(m(x - 260), -y, m(240), m(520), 2 * y, m(540)) for x in W.OSIE_TOCZNE]
    a, b, yp, zp = W.POPIELNIK
    # Skosy pod 45° u góry: ostoja drukuje się do góry nogami i popielnik nie potrzebuje podpór.
    skos = m(yp) - y
    zarys = [(-m(yp), m(zp)), (m(yp), m(zp)), (m(yp), m(z1) - m(450) - skos), (y, m(z1) - m(450)), (-y, m(z1) - m(450)), (-m(yp), m(z1) - m(450) - skos)]
    bryly.append(plyta([V(m(a), q, z) for q, z in zarys], V(m(b - a), 0, 0)))
    osie = [walec(os / 2 + m.luz + 0.1, 2 * y + 2, m(x), -y - 1, p.r) for xs, p in ((W.OSIE_WIAZANE, pn), (W.OSIE_TOCZNE, pt)) for x in xs]
    wpusty = [w.cut(pudlo(0, -y + WPUST, 0, m(PAROWOZ), 2 * (y - WPUST), m(3000))) for w in (_wpust_cylindra(m, y, s, m.luz) for s in (-1, 1))]
    return scal(bryly).cut(osie + wpusty + [_szczelina_dyszla(m), _otwor_sworznia(m, os)])


WPUST = 0.6         # głębokość wpustu, którym cylinder trafia na swoje miejsce na boku ostoi


def _wpust_cylindra(m, y, strona, luz):
    a, b = W.CYLINDER
    z0 = m(W.CYLINDER_PRZEKROJ[2][1])
    return pudlo(m(a) - luz, min(0, strona * (y + 1)), z0 - luz, m(b - a) + 2 * luz, y + 1, m(OSTOJA[3]) - z0 + luz)


def _szczelina_dyszla(m):
    x, z, h, y = DYSZEL
    return pudlo(m(x) - 0.5, -m(y) - 0.3, m(z) - 0.3, m(OSTOJA[1] - x) + 2, 2 * m(y) + 0.6, m(h) + 0.6)


def _otwor_sworznia(m, os, luz=0.0):
    return walec(os / 2 + luz, m(DYSZEL[1] + DYSZEL[2] + 250 - 760), m(SWORZEN), 0, m(760), (0, 0, 1))


def _cylinder(m, y, strona):
    """Osłona cylindra i suwaka; wchodzi wpustem w bok ostoi. Lewa i prawa są tą samą częścią."""
    a, b = W.CYLINDER
    wew = y - WPUST + 0.1
    (y1, z1), (y2, z2), (y3, z3), (y4, z4) = W.CYLINDER_PRZEKROJ
    zarys = [(wew, m(z3)), (y, m(z3)), (m(y1), m(z1)), (m(y2), m(z2)), (m(y3), m(z3)), (m(y4), m(z4)), (wew, m(z4))]
    bryla = plyta([V(m(a), strona * q, z) for q, z in zarys], V(m(b - a), 0, 0), [0, 0, m(120), m(200), m(200), 0, 0])
    lico = strona * m(y3)
    rowek = pudlo(m(a) - 1, min(lico, lico - strona * m.rowek), m(1380), m(b - a) + 2, m.rowek, m.detal(25, 0.4))
    tarcza = walec(m(140), m.rowek + 1, m((a + b) / 2), lico - strona * m.rowek, m(1160), (0, strona, 0))
    return bryla.cut([rowek, tarcza.cut(walec(m(140) - 0.4, m.rowek + 2, m((a + b) / 2), lico - strona * (m.rowek + 0.5), m(1160), (0, strona, 0)))])


def _czolownica(m, y_ostoi):
    """Belka z podestem, odgarniaczami i klockiem, który przylega do ostoi; drukowana licem do stołu."""
    xk, z0, z1, y = W.CZOLOWNICA
    x, g = m(P.zderzak), m.detal(60, 0.9)
    belka = pudlo(x, -m(y), m(z0), m(xk) - x, 2 * m(y), m(z1 - z0))
    podest = pudlo(x, -m(y), m(z1) - g, m(W.FARTUCH[0][0]) - x, 2 * m(y), g)
    klocek = pudlo(x, -y_ostoi, m(z0), m(OSTOJA[0]) - x, 2 * y_ostoi, m(z1 - z0) - 1.0)
    odgarniacze = [plyta([V(x, s * m(a), m(b)) for a, b in W.ODGARNIACZ], V(m.detal(40, 0.8), 0, 0)) for s in (-1, 1)]
    hak = pudlo(x - m(200), -m(60), m(1000), m(200) + 0.1, m(120), m(120))
    otwory = [walec(m.detal(140, 1.6) / 2 + 0.1, 2.3, x - 0.1, s * m(P.rozstaw_zderzakow) / 2, m(P.os_zderzakow), (1, 0, 0)) for s in (-1, 1)]
    return scal([belka, podest, klocek, hak, *odgarniacze]).cut(otwory)


def _grubosc_pochylni(m):
    """Grubość pochylni mierzona wzdłuż lokomotywy."""
    return 1.15 * m.detal(W.GRUBOSC_POMOSTU, 0.9)


def _pomost(m):
    """Pomost z pochyłym przodem i belkami stawidła; drukowany wierzchem do stołu."""
    y = m(W.SZER_POMOSTU)
    (xa, za), (xb, zb) = W.FARTUCH
    spod = m(OSTOJA[3])
    plyta_ = pudlo(m(xb), -y, spod, m(W.BUDKA[0] - xb), 2 * y, m(W.POMOST) - spod)
    # Pochylnia stoi na podeście czołownicy.
    d = _grubosc_pochylni(m)
    skos = plyta([V(a, -y, b) for a, b in ((m(xa), m(za)), (m(xb), m(zb)), (m(xb) + d, m(zb)), (m(xa) + d, m(za)))], V(0, 2 * y, 0))
    x0, x1, z0, z1, yw = W.WIESZAK
    gw = m.detal(70, 0.9)
    bryly = [plyta_, skos]
    for s in (-1, 1):
        yy = s * m(yw) - (gw if s > 0 else 0)
        belka = pudlo(m(x0), yy, m(z0), m(x1 - x0), gw, m(z1 - z0))
        okna = [pudlo(m(x0 + 280 + i * 420), yy - 1, m(z0 + 80), m(250), gw + 2, m(z1 - z0 - 160)) for i in range(4)] if m(120) > 0.9 else []
        wieszaki = [pudlo(m(x), yy, m(z1) - 0.1, m(130), gw, spod - m(z1) + 0.2) for x in (x0 + 60, x1 - 190)]
        bryly += [belka.cut(okna) if okna else belka, *wieszaki]
    # Zderzenie z dymnicą, której krągły przód schodzi poniżej pomostu.
    return scal(bryly).cut(_wzdluz(m, W.R_KOTLA + 25, 1000, xb))


# --- kocioł -------------------------------------------------------------------------

def _pod_pomostem(m):
    """Wszystko poniżej pomostu za jego pochyłym przodem."""
    return pudlo(m(W.FARTUCH[1][0]) - 0.1, -m(1600), 0, m(PAROWOZ), m(3200), m(W.POMOST))


def _porecze_kotla(m, od, do):
    r, (z, _, _) = m.detal(35, 0.7) / 2, W.PORECZ_KOTLA
    y = math.sqrt(m(W.R_KOTLA) ** 2 - m(z - W.OS_KOTLA) ** 2)
    return [walec(r, m(do - od), m(od), s * (y + 0.3 * r), m(z), (1, 0, 0)) for s in (-1, 1)]


def _odchylnica(m, strona):
    """Blacha pochylona do środka i poziomy pas, którym łączy się z dymnicą."""
    g, (yz, pochylenie) = m.detal(30, 0.8), W.ODCHYLNICA_Y
    (xa, za), (xb, zb) = W.ZAGIECIE

    def odleglosc(x, z):
        return yz - pochylenie * (z - za - (zb - za) * (x - xa) / (xb - xa))
    blacha = plyta([V(m(x), strona * m(odleglosc(x, z)), m(z)) for x, z in W.ODCHYLNICA], V(0, -strona * g, 0))
    pas = plyta([V(m(x), strona * m(q), m(z)) for x, z, q in ((xa, za, yz), (xb, zb, yz), (xb, zb, 300), (xa, za, 300))], V(0, 0, g))
    return blacha.fuse(pas)


def _dymnica(m):
    """Czarna dymnica z drzwiami, kominem, odchylnicami i rurami pary; drukowana na stojąco, drzwiami do góry."""
    od, do = W.DYMNICA
    xd, rd = W.DRZWI_DYMNICY
    bryly = [_wzdluz(m, W.R_KOTLA, od, do), _wzdluz(m, rd, xd, od + 10), _wzdluz(m, 0.62 * rd, xd - 40, xd + 10)]
    # Kliny zamykające drzwi na obwodzie i tabliczka z numerem.
    r = m.detal(45, 0.6) / 2
    for i in range(10):
        kat = 2 * math.pi * (i + 0.5) / 10
        bryly.append(walec(r, m(110), m(xd) - m(50), m(0.86 * rd) * math.cos(kat), m(W.OS_KOTLA) + m(0.86 * rd) * math.sin(kat), (1, 0, 0)))
    xk, rk, zk = W.KOMIN
    bryly += [walec(m(rk), m(zk - 3900), m(xk), 0, m(3900), (0, 0, 1)), walec(m(rk + 45), m.detal(70, 0.6), m(xk), 0, m(zk) - m.detal(70, 0.6), (0, 0, 1))]
    xr, yr, rr, zr = W.RURA_PAROWA
    for s in (-1, 1):
        bryly += [walec(m(rr), m(zr - W.POMOST), m(xr), s * m(yr), m(W.POMOST), (0, 0, 1)), Part.makeSphere(m(rr) * 1.02, V(m(xr), s * m(yr), m(zr))),
                  walec(m(rr) * 0.98, m(yr), m(xr), 0, m(zr), (0, s, 0))]
    bryly += [_odchylnica(m, s) for s in (-1, 1)] + _porecze_kotla(m, W.PORECZ_KOTLA[1], do)
    return scal(bryly).cut([_pod_pomostem(m), pudlo(m(do), -m(2000), 0, m(2000), m(4000), m(6000))])


def _kociol(m):
    """Walczak z obręczami, zwężeniem przy budce i poszerzeniem nad paleniskiem; drukowany na stojąco."""
    od, zw, do, rb = W.KOCIOL
    xs, ys, zs = W.STOJAK
    r = W.R_KOTLA - 12
    g = m.detal(12, 0.25)
    stozek = Part.makeCone(m(r), m(rb), m(do - zw), V(m(zw), 0, m(W.OS_KOTLA)), V(1, 0, 0))
    obrecze = [walec(m(r) + g, m.detal(60, 0.8), m(x), 0, m(W.OS_KOTLA), (1, 0, 0)) for x in W.OBRECZE]
    stojak = zaokraglij(pudlo(m(xs), -m(ys), m(W.POMOST), m(do - xs), 2 * m(ys), m(zs - W.POMOST)), m(120),
                        lambda k: min(v.Point.z for v in k.Vertexes) > m(zs) - 1e-6 and k.BoundBox.XLength > m(1000))
    xz, rz, zz = W.ZAWOR
    zawor = walec(m.detal(rz, 0.7), m(zz - 3950), m(xz), 0, m(3950), (0, 0, 1))
    bryly = [_wzdluz(m, r, od, zw + 0.1), stozek, *obrecze, stojak, zawor, *_porecze_kotla(m, od, W.PORECZ_KOTLA[2])]
    return scal(bryly).cut(_pod_pomostem(m))


def _zbieralnik(m):
    """Osłona zbieralnika i piasecznicy siedząca na grzbiecie kotła."""
    od, do, y, z = W.ZBIERALNIK
    z0 = W.OS_KOTLA + 0.75 * W.R_KOTLA
    bryla = pudlo(m(od), -m(y), m(z0), m(do - od), 2 * m(y), m(z - z0))
    bryla = zaokraglij(bryla, m(190), lambda k: min(v.Point.z for v in k.Vertexes) > m(z) - 1e-6 or abs(k.Vertexes[0].Point.z - k.Vertexes[-1].Point.z) > 0.1)
    luz = 0.05 + m.detal(12, 0.25)
    return bryla.cut(walec(m(W.R_KOTLA - 12) + luz, m(9000), 0, 0, m(W.OS_KOTLA), (1, 0, 0)))


# --- budka --------------------------------------------------------------------------

def _przekroj_budki(m, x, d):
    """Przekrój budki cofnięty o d: ściany pionowe do parapetu, wyżej pochylone, dach łukowy."""
    dol, gora = m(W.BUDKA_Y[0]) - d, m(W.BUDKA_Y[1]) - d
    zs, zp, zo, zd = m(W.BUDKA_SPOD), m(W.BUDKA_PARAPET), m(W.BUDKA_OKAP) - 0.4 * d, m(W.BUDKA_DACH)
    punkty = [V(x, -gora, zo), V(x, -dol, zp), V(x, -dol, zs), V(x, dol, zs), V(x, dol, zp), V(x, gora, zo)]
    luk = Part.Arc(V(x, gora, zo), V(x, 0, zd), V(x, -gora, zo)).toShape()
    return Part.Face(Part.Wire([Part.makeLine(a, b) for a, b in zip(punkty, punkty[1:])] + [luk]))


def _nad_ostoja(m, y_ostoi):
    """Miejsce na ostoję, która przechodzi pod budką."""
    return pudlo(0, -y_ostoi - m.luz, 0, m(OSTOJA[1]) + 0.3, 2 * (y_ostoi + m.luz), m(OSTOJA[3]) + 0.1)


def _budka(m, t, y_ostoi):
    """Ściany budki, otwarte od dołu i od góry."""
    x0, x1 = (m(x) for x in W.BUDKA)
    bryla = _przekroj_budki(m, x0, 0.0).extrude(V(x1 - x0, 0, 0))
    wnetrze = _przekroj_budki(m, x0 + t, t).extrude(V(x1 - x0 - 2 * t, 0, 0))
    na_wylot = pudlo(x0 + t, -m(W.BUDKA_Y[1]) + t, m(W.BUDKA_OKAP) - 1, x1 - x0 - 2 * t, 2 * (m(W.BUDKA_Y[1]) - t), m(1200))
    spod = pudlo(x0 + t, -m(W.BUDKA_Y[0]) + t, 0, x1 - x0 - 2 * t, 2 * (m(W.BUDKA_Y[0]) - t), m(W.BUDKA_SPOD) + 0.1)
    z0, z1 = W.OKNA_BUDKI_Z
    formy = [plyta([V(m(x), -m(1700), m(z)) for x, z in ((a, z0), (b, z0), (b, z1), (a, z1))], V(0, m(3400), 0), m(60)) for a, b in W.OKNA_BUDKI]
    for x, okno in ((x0 - 1, W.OKNO_CZOLOWE), (x1 - t - 1, W.OKNO_TYLNE)):
        formy += [plyta([V(x, s * m(y), m(z)) for y, z in okno], V(t + 2, 0, 0), m(60)) for s in (-1, 1)]
    return bryla.cut([wnetrze, na_wylot, spod, _nad_ostoja(m, y_ostoi), *formy])


def _szyby(m, t, y_ostoi):
    """Czarny blok wypełniający budkę, z wycięciem na ostoję, która pod nią przechodzi."""
    x0, x1 = (m(x) for x in W.BUDKA)
    d = t + m.luz
    blok = _przekroj_budki(m, x0 + d, d).extrude(V(x1 - x0 - 2 * d, 0, 0))
    return blok.cut(_nad_ostoja(m, y_ostoi))


def _dach(m):
    """Łukowa skorupa dachu wysunięta nad tender, z podniesionym wywietrznikiem."""
    g, y, okap, wierzch = m.detal(45, 0.8), m(W.BUDKA_Y[1]), m(W.BUDKA_OKAP), m(W.BUDKA_DACH)
    x0, x1 = (m(x) for x in W.DACH_BUDKI)
    r = ((wierzch - okap) ** 2 + y ** 2) / (2 * (wierzch - okap))
    zs, wysun = wierzch - r, m(60)
    skorupa = walec(r + 0.05 + g, x1 - x0, x0, 0, zs, (1, 0, 0)).cut(walec(r + 0.05, x1 - x0 + 2, x0 - 1, 0, zs, (1, 0, 0)))
    return skorupa.common(pudlo(x0, -y - wysun, zs, x1 - x0, 2 * (y + wysun), 2 * r))


# --- koła i wiązary -----------------------------------------------------------------

def _okna_miedzy_szprychami(p, y0, grubosc):
    """Wycięcia między szprychami: tyle szprych, ile da się wydrukować, najwyżej 16.

    Okien po stronie przeciwnej do korby nie ma: tam oryginał ma przeciwciężar.
    """
    od, do = 0.34 * p.r, 0.80 * p.r
    szprycha = max(0.9, 0.06 * p.r)
    ile = next((n for n in (16, 14, 12, 10, 8) if 2 * math.pi * od / n - szprycha >= 0.8), 0)
    pomin = 2 if ile >= 12 else 1
    okna = []
    for i in range(pomin, ile - pomin):
        # Szprychy wypadają dokładnie w dole i w górze, pod czopem korbowym, więc okna są przesunięte o pół podziałki.
        srodek = -math.pi / 2 + (i + 0.5) * 2 * math.pi / ile
        punkty = []
        for r, znak in ((od, -1), (do, -1), (do, 1), (od, 1)):
            kat = srodek + znak * (math.pi / ile - math.asin(szprycha / 2 / r))
            punkty.append(V(r * math.cos(kat), y0, r * math.sin(kat)))
        okna.append(plyta(punkty, V(0, grubosc, 0)))
    return okna


def _kolo_wiazane(m, p, strona, warstwy=1):
    """Koło ze szprychami i czopem korbowym u góry; środek zestawu w y = 0, oś w z = 0.

    warstwy: na środkowym kole czop jest dłuższy, bo oprócz wiązara trzyma korbowód.
    """
    bryla = tabor.kolo(p, m.luz, strona)
    lico = strona * (p.tor / 2 + p.bieznia)
    # Kolo z tabor.py ma cofniętą tarczę; pod czopem korbowym trzeba ją podnieść z powrotem do lica.
    nadlew = walec(_r_czopa(m) + 0.5, 0.55, 0, lico - strona * 0.55, m(KORBA), (0, strona, 0))
    okna = _okna_miedzy_szprychami(p, min(lico, strona * (p.tor / 2 - p.obrzeze)) - 1, p.obrzeze + p.bieznia + 2)
    wysokosc = warstwy * _grubosc_wiazara(m) + (warstwy - 1) * ODSTEP + 0.01
    czop = walec(_r_czopa(m), wysokosc, 0, lico - strona * 0.01, m(KORBA), (0, strona, 0))
    return scal([bryla.cut(okna) if okna else bryla, nadlew, czop])


ODSTEP = 0.1        # między wiązarem a korbowodem


def _r_czopa(m):
    return m.detal(140, 1.4) / 2


def _grubosc_wiazara(m):
    return m.detal(60, 0.8)


def _plaska(m, y0, strona, zarysy, ucha):
    """Płaska część z wielokątów (x, z) i uch wokół czopów korbowych."""
    g, z = _grubosc_wiazara(m), KOLO_WIAZANE / 2 + KORBA
    bryly = [plyta([V(m(x), y0, m(q)) for x, q in p], V(0, strona * g, 0)) for p in zarysy]
    bryly += [walec(max(_r_czopa(m) + m.luz + 0.6, m(130)), g, m(x), y0, m(z), (0, strona, 0)) for x in ucha]
    otwory = [walec(_r_czopa(m) + m.luz, g + 2, m(x), y0 - strona, m(z), (0, strona, 0)) for x in ucha]
    return scal(bryly).cut(otwory)


def _wiazar(m, pn, strona):
    c1, _, c3 = W.OSIE_WIAZANE
    z, h = KOLO_WIAZANE / 2 + KORBA, max(75.0, 0.5 / m.k)
    return _plaska(m, strona * (pn.tor / 2 + pn.bieznia), strona, [[(c1, z - h), (c3, z - h), (c3, z + h), (c1, z + h)]], W.OSIE_WIAZANE)


def _korbowod(m, pn, strona):
    """Korbowód z krzyżulcem, trzonem tłoka i prowadnicą; leży na wiązarze."""
    y0 = strona * (pn.tor / 2 + pn.bieznia + _grubosc_wiazara(m) + ODSTEP)
    z, h = KOLO_WIAZANE / 2 + KORBA, max(65.0, 0.45 / m.k)
    xk, zt = 4480.0, W.OS_CYLINDRA
    od = W.CYLINDER[1] + 12
    zarysy = [[(xk, zt - h), (W.OSIE_WIAZANE[1], z - 1.2 * h), (W.OSIE_WIAZANE[1], z + 1.2 * h), (xk, zt + h)],
              [(od, zt - h), (xk, zt - h), (xk, zt + h), (od, zt + h)],
              [(xk - 170, zt - 130), (xk + 170, zt - 130), (xk + 150, zt + 330), (xk - 150, zt + 330)],
              [(od, zt + 230), (xk + 480, zt + 230), (xk + 480, zt + 230 + 2 * h), (od, zt + 230 + 2 * h)]]
    return _plaska(m, y0, strona, zarysy, W.OSIE_WIAZANE[1:2])


def _dodaj_os(zestaw, m, p, x, nazwy, rodzaj, bryla_kola):
    """Dwa koła na końcach jednego pręta przechodzącego przez ostoję."""
    for strona, nazwa in zip((-1, 1), nazwy):
        kolo = bryla_kola(strona)
        kolo.translate(V(m(x), 0, p.r))
        zestaw.dodaj(nazwa, kolo, rodzaj=rodzaj, kolor=CZERWONY, rozsun=(0, strona * m(900), 0))
    dlugosc = int(2 * (p.tor / 2 + p.bieznia))
    zestaw.kupne.append(Kupne(f'Pręt Ø{liczba(p.os)} mm, odcinek {dlugosc} mm', 1, T('oś kół parowozu'),
                              walec(p.os / 2, dlugosc, m(x), -dlugosc / 2, p.r), (0, 0, -m(1500)), nazwy[0]))


# --- składanie parowozu ---------------------------------------------------------------

def _dodaj_ostoje(zestaw, m, pn, pt, os):
    """Ostoja z czołownicą, zderzakami i osłonami cylindrów."""
    y = _polowa_ostoi(pn)
    zestaw.dodaj('Ostoja parowozu', _ostoja(m, pn, pt, os), kolor=CZARNY)
    zestaw.dodaj('Czołownica', _czolownica(m, y), kolor=CZERWONY, rozsun=(-m(1800), 0, 0))
    for i, s in enumerate((-1, 1)):
        zestaw.dodaj(f'Zderzak {i + 1}', tabor.zderzak(m, P, m(P.zderzak), s * m(P.rozstaw_zderzakow) / 2, -1), rodzaj='Zderzak',
                     kolor=CZARNY, rozsun=(-m(2700), 0, 0))
    zestaw.krok(['Ostoja parowozu', 'Czołownica', 'Zderzak 1', 'Zderzak 2'],
                T('Przyklej czołownicę do przodu ostoi, równo z jej środkiem, i wklej w nią dwa zderzaki.'))
    for s, bok in ((-1, 'lewy'), (1, 'prawy')):
        zestaw.dodaj(f'Cylinder {bok}', _cylinder(m, y, s), rodzaj='Cylinder', kolor=ZIELONY, rozsun=(0, s * m(1600), 0))
    zestaw.krok(['Ostoja parowozu', 'Cylinder lewy', 'Cylinder prawy'], T('Wklej osłony cylindrów wpustami w wybrania na bokach ostoi.'))


def _dodaj_kola(zestaw, m, pn, pt):
    """Koła wiązane i toczne; zwraca nazwy kół wiązanych."""
    wiazane, toczne = [], []
    for i, x in enumerate(W.OSIE_WIAZANE):
        nazwy = [f'Koło wiązane {2 * i + 1}', f'Koło wiązane {2 * i + 2}']
        srodkowe = i == 1
        # Lewe i prawe koło to ta sama część obrócona o pół obrotu wokół pionu, stąd jeden plik do druku.
        _dodaj_os(zestaw, m, pn, x, nazwy, 'Koło napędowe' if srodkowe else 'Koło wiązane',
                  lambda strona, n=1 + srodkowe: _kolo_wiazane(m, pn, strona, n))
        wiazane += nazwy
    for i, x in enumerate(W.OSIE_TOCZNE):
        nazwy = [f'Koło toczne {2 * i + 1}', f'Koło toczne {2 * i + 2}']
        _dodaj_os(zestaw, m, pt, x, nazwy, 'Koło toczne', lambda strona: tabor.kolo(pt, m.luz, strona))
        toczne += nazwy
    zestaw.krok(['Ostoja parowozu', *wiazane, *toczne],
                T('Przełóż pręty osi przez ostoję i wklej koła na ich końce, obrzeżami do ostoi. Koła wiązane ustaw czopem '
                'korbowym w górę, a te z dłuższym czopem daj na środek; mniejsze koła toczne idą na pierwszą i ostatnią oś.'))
    return wiazane


def _dodaj_wiazary(zestaw, m, pn, kola):
    for s, bok in ((-1, 'lewy'), (1, 'prawy')):
        zestaw.dodaj(f'Wiązar {bok}', _wiazar(m, pn, s), rodzaj='Wiązar', kolor=STAL, rozsun=(0, s * m(1900), 0))
        zestaw.dodaj(f'Korbowód {bok}', _korbowod(m, pn, s), rodzaj='Korbowód', kolor=STAL, rozsun=(0, s * m(2500), 0))
    zestaw.krok((*kola, 'Wiązar lewy', 'Wiązar prawy', 'Korbowód lewy', 'Korbowód prawy'),
                T('Nałóż na czopy korbowe wiązary, a na dłuższe czopy środkowych kół korbowody, trzonem tłoka do cylindra. '
                'Przyklej je: od tej chwili koła wiązane się nie obracają.'))


def _dodaj_pomost(zestaw, m):
    zestaw.dodaj('Pomost', _pomost(m), kolor=CZARNY, rozsun=(0, 0, 0.5 * m(WYSOKOSC)))
    for i, q in enumerate(_reflektory(m)):
        zestaw.dodaj(f'Reflektor {i + 1}', q, rodzaj='Reflektor', kolor=CZARNY, rozsun=(-m(1500), 0, 0))
    zestaw.krok(('Ostoja parowozu', 'Czołownica', 'Pomost', 'Reflektor 1', 'Reflektor 2'),
                T('Przyklej pomost do wierzchu ostoi, pochylnią na podeście czołownicy, a na podeście dwa reflektory.'))


def _reflektory(m):
    srednica, z, y, lico = W.REFLEKTOR
    r = m.detal(srednica, 2.0) / 2
    spod = m(W.CZOLOWNICA[2])
    # Płaska stopka zamiast kołka: podest ma niespełna milimetr grubości.
    stopka = lambda s: pudlo(m(lico) + 0.3 * r, s * m(y) - 0.45 * r, spod, 1.0 * r, 0.9 * r, m(z) - spod)
    return [scal([reflektor(m, m(lico), s * m(y), m(z), srednica, -1, 230), stopka(s)]) for s in (-1, 1)]


def _dodaj_nadwozie(zestaw, m, pn):
    h, t = m(WYSOKOSC), m.detal(50, 1.0)
    dymnica, kociol, kolki, srednica = polacz_kolkami(_dymnica(m), _kociol(m), 0, m(W.KOCIOL[0]), 3.0, m.luz)
    nazwy = dodaj_kolki(zestaw, [(k, srednica) for k in kolki], (0.3 * h, 0, h))
    zestaw.dodaj('Dymnica', dymnica, kolor=CZARNY, rozsun=(0, 0, h))
    zestaw.dodaj('Kocioł', kociol, kolor=ZIELONY, rozsun=(0.6 * h, 0, h))
    zestaw.krok(('Dymnica', *nazwy, 'Kocioł'), T('Sklej na kołki dymnicę z kotłem, płaskimi spodami w jednej linii.'))
    zestaw.dodaj('Osłona zbieralnika', _zbieralnik(m), kolor=ZIELONY, rozsun=(0.6 * h, 0, 1.5 * h))
    zestaw.krok(('Pomost', 'Dymnica', 'Kocioł', 'Osłona zbieralnika'),
                T('Postaw kocioł na pomoście tak, żeby kończył się równo z nim, i przyklej. Na grzbiecie kotła przyklej osłonę zbieralnika.'))
    zestaw.dodaj('Szyby budki', _szyby(m, t, _polowa_ostoi(pn)), kolor=CZARNY, rozsun=(1.0 * h, 0, h))
    zestaw.dodaj('Budka', _budka(m, t, _polowa_ostoi(pn)), kolor=ZIELONY, rozsun=(1.0 * h, 0, 1.6 * h))
    zestaw.dodaj('Dach budki', _dach(m), kolor=BRAZ, rozsun=(1.0 * h, 0, 2.1 * h))
    zestaw.krok(('Ostoja parowozu', 'Szyby budki', 'Budka', 'Dach budki'),
                T('Posadź na tylnym końcu ostoi czarny blok szyb, nasuń na niego od góry budkę i przyklej dach.'))


# --- tender ---------------------------------------------------------------------------

def _skrzynia_tendra(m):
    """Skrzynia wodna z węższą nadstawką, zasobnikiem i usypanym węglem; w układzie własnym tendra."""
    a, b, y, z = W.SKRZYNIA
    yn, zn = W.NADSTAWKA
    skrzynia = zaokraglij(pudlo(m(a), -m(y), m(W.TENDER_POMOST), m(b - a), 2 * m(y), m(z - W.TENDER_POMOST)), m(90),
                          lambda k: min(v.Point.z for v in k.Vertexes) > m(z) - 1e-6 and k.BoundBox.XLength > 1)
    nadstawka = pudlo(m(a), -m(yn), m(z) - 0.1, m(b - a), 2 * m(yn), m(zn - z) + 0.1)
    c, d, yz, zd = W.ZASOBNIK
    zasobnik = pudlo(m(c), -m(yz), m(zd), m(d - c), 2 * m(yz), m(zn - zd) + 1)
    x, r, zw = W.WLEW
    wlew = walec(m(r), m(zw - zn) + 0.2, m(x), 0, m(zn) - 0.2, (0, 0, 1))
    return scal([scal([skrzynia, nadstawka, wlew]).cut(zasobnik), _wegiel(m).common(zasobnik)])


def _wegiel(m):
    """Usypany węgiel: spłaszczona kula wystająca ponad brzeg zasobnika."""
    c, d, yz, zd = W.ZASOBNIK
    kula, skala = Part.makeSphere(1.0), App.Matrix()
    skala.scale(m(0.62 * (d - c)), m(1.25 * yz), m(4400 - zd))
    kula = kula.transformGeometry(skala)
    kula.translate(V(m((c + d) / 2), 0, m(zd) - 0.2))
    return kula


def _dyszel(m, os):
    """Płaskownik z otworem na sworzeń, wsuwany w szczelinę ostoi parowozu; w układzie parowozu."""
    x, z, h, y = DYSZEL
    koniec = PAROWOZ + TENDER.zderzak + 60
    return pudlo(m(x), -m(y), m(z), m(koniec - x), 2 * m(y), m(h)).cut(_otwor_sworznia(m, os, m.luz + 0.15))


def _dodaj_tender(zestaw, m, os_mm, os_sworznia):
    t, x0 = TENDER, V(m(PAROWOZ), 0, 0)
    # Tender nie ma przedniej czołownicy: zostaje sama płyta, pod którą mieści się pierwszy wózek.
    spod = m(t.pomost - t.grubosc)
    ostoja = tabor.ostoja(m, t).cut(pudlo(-1, -m(1500), 0, m(t.zderzak) + max(2.6, m(200)) + 1.5, m(3000), spod - 0.01))
    skrzynia = _skrzynia_tendra(m).cut(tabor.otwory_wkretow(m, t))
    for bryla in (ostoja, skrzynia):
        bryla.translate(x0)
    zestaw.dodaj('Ostoja tendra', ostoja.fuse(_dyszel(m, os_sworznia)), kolor=CZERWONY)
    zderzaki = []
    for i, s in enumerate((-1, 1)):
        zderzaki.append(f'Zderzak {i + 3}')
        zestaw.dodaj(zderzaki[-1], tabor.zderzak(m, t, m(DLUGOSC - t.zderzak), s * m(t.rozstaw_zderzakow) / 2, 1), rodzaj='Zderzak',
                     kolor=CZARNY, rozsun=(1.5 * m(t.zderzak), 0, 0))
    zestaw.krok(['Ostoja tendra', *zderzaki], T('Wklej dwa zderzaki w tylną czołownicę tendra.'))
    zestaw.dodaj('Skrzynia tendra', skrzynia, kolor=ZIELONY, rozsun=(0, 0, 0.8 * m(t.pomost)))
    zestaw.krok(('Ostoja tendra', 'Skrzynia tendra'), T('Postaw skrzynię na ostoi tendra. Jeszcze jej nie klej: przykręcą ją wkręty wózków.'))
    p = tabor._podwozie(m, t, False, 0.0, os_mm)
    wozki = []
    for nr, x in enumerate(t.czopy):
        nazwy = tabor._dodaj_wozek(zestaw, m, t, p, nr, m(PAROWOZ + x))
        tabor._opisz_wozek(zestaw, nazwy, p)
        wozki.append(nazwy[0])
    for c in zestaw.czesci:
        if c.rodzaj in ('Wózek', 'Koło lokomotywy'):
            c.kolor = CZERWONY
    zestaw.kupne += [Kupne(WKRET.nazwa, 2, T('czop wózka tendra; łapie też skrzynię')),
                     Kupne('Podkładka Ø5–6 mm z otworem 2 mm', 2, T('pod łeb wkrętu, trzyma wózek na tulei'))]
    zestaw.krok(['Ostoja tendra', *wozki], T('Nałóż wózki na tuleje pod ostoją tendra i wkręć od spodu wkręty z podkładkami. '
                                           'Wózek ma się obracać, a wkręt trzyma zarazem skrzynię.'))


def zbuduj(l, luz=0.15, os_mm=2.0):
    """Zestaw parowozu Ol49 z tendrem o długości l ze zderzakami."""
    m = Miara(l / DLUGOSC, luz)
    os = next((p for p in PRETY if p <= min(os_mm, 0.4 * m(KOLO_TOCZNE) / 2) + 1e-6), PRETY[-1])
    pn, pt = _kola(m, KOLO_WIAZANE, os), _kola(m, KOLO_TOCZNE, os)
    zestaw = Zestaw()
    _dodaj_ostoje(zestaw, m, pn, pt, os)
    _dodaj_wiazary(zestaw, m, pn, _dodaj_kola(zestaw, m, pn, pt))
    _dodaj_pomost(zestaw, m)
    _dodaj_nadwozie(zestaw, m, pn)
    _dodaj_tender(zestaw, m, os_mm, os)
    dlugosc = int(m(DYSZEL[1] + DYSZEL[2] + 250 - 760))
    zestaw.kupne.append(Kupne(f'Pręt Ø{liczba(os)} mm, odcinek {dlugosc} mm', 1, T('sworzeń łączący tender z parowozem'),
                              walec(os / 2, dlugosc, m(SWORZEN), 0, m(760), (0, 0, 1)), (0, 0, -m(1500)), 'Ostoja tendra'))
    zestaw.krok(('Ostoja parowozu', 'Ostoja tendra'), T('Wsuń dyszel tendra w szczelinę z tyłu ostoi parowozu i przełóż od spodu '
                                                    'pręt sworznia. Wklej go tylko w ostoję parowozu, żeby tender mógł się obracać.'))
    return zestaw
