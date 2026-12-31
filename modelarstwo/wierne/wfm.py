"""Motocykl WFM M06 jako zestaw do sklejania. Wymaga FreeCAD.

Każdy zespół oryginału jest osobną częścią: rama, silnik, zbiornik, kanapa, widelec,
koła ze szprychami i oponami z TPU. Wymiary pochodzą z tabeli wfm_wymiary.py
(milimetry oryginału), więc skala jest zwykłym mnożnikiem.

Punkty podaje się w układzie tabeli (x do przodu od osi tylnej, z od jezdni), a
Motocykl.p zamienia je na układ modelu: przód opony w x = 0, x rośnie do tyłu, y w prawo.
Części leżące w płaszczyźnie symetrii dzielą się na połowy drukowane płaską stroną na stole.
"""
import math

import Part

from ..bryly import V, krzywa, pudlo, scal, walec, wytnij, zaokraglij
from ..jezyk import T
from ..zestaw import Zestaw
from . import wfm_wymiary
from .motocykl import (Motocykl, blotnik, dodaj_kolo, gaznik_poziomy, gieta, glowica_silnika, jedna, krociec_gaznika, kula, lamana,
                       na_osi_cylindra, obie, odchylony, oblo, obwiednia_cylindra, para, pasek, plyt, podnozek_kierowcy,
                       podstawka_centralna, polowki, pret, pret_podnozka, przekroje_zbiornika, rura, slady, strona,
                       styczne, szparunek, wal, walek, wzdluz, za_linia, zebrowany_cylinder)
from .wfm_wymiary import MIARY, OSLONA, PEDAL, POKRYWA_LEWA, PRZEKROJE, PUSZKA_FILTRA, SKRZYNKA, punkt as P

__all__ = ['zbuduj', 'DLUGOSC']

XT = P('os_przednia')[0] + P('os_tylna')[1]      # oś tylna w układzie modelu
# Długość z bagażnikiem i wysokość na podstawce centralnej, jak na zdjęciu wzorcowym.
DLUGOSC, SZEROKOSC, WYSOKOSC = 2172.0, 670.0, 1056.0
KOLORY = {'lakier': (0.42, 0.06, 0.08), 'czarny': (0.08, 0.08, 0.09), 'chrom': (0.78, 0.79, 0.81),
          'alu': (0.66, 0.67, 0.68), 'guma': (0.05, 0.05, 0.05), 'siodlo': (0.10, 0.09, 0.09)}
TG = math.tan(math.radians(MIARY['pochylenie_widelca'][0]))
COS = math.cos(math.radians(MIARY['pochylenie_widelca'][0]))
# Kierunki w układzie tabeli: w dół wzdłuż widelca i prostopadle do niego do przodu.
W_DOL, W_PRZOD = (TG * COS, -COS), (COS, TG * COS)


def M(nazwa):
    return MIARY[nazwa][0]


class _Budowa(Motocykl):
    """Szerokości WFM od opony na zewnątrz: ramię wahacza, rama tylna, amortyzator, goleń widelca."""

    def __init__(self, k, luz, os_mm):
        super().__init__(wfm_wymiary, k, luz, os_mm, KOLORY)
        m = self.m
        self.rcz = max(0.75, 0.55 * self.rb)            # czopy łączące ramę główną z tylną
        self.ya0 = self.yo + m.detal(10, 0.9) + 2 * luz  # wewnętrzna strona ramienia wahacza
        self.ya = self.ya0 + self.rb
        self.ysi = max(self.yf + 0.05, self.ya + self.rb + luz)
        self.yb = self.ysi + 0.6 * self.rb
        self.yso = self.yb + self.rb
        self.rsh = m.detal(M('amortyzator'), 1.5)
        self.ysh0 = self.yso + luz
        self.ysh = self.ysh0 + 0.6 * self.rsh
        self.rl = m.detal(M('golen'), 1.7)
        self.yl0 = self.yf + 0.05
        self.yl = self.yl0 + 0.6 * self.rl
        self.tp = m.detal(24, 1.8)                      # grubość półek widelca
        self.rk = m.detal(11, 0.9)                      # rura kierownicy


def _os_skretu(z):
    p = P('os_skretu')
    return (p[0] + (p[1] - z) * TG, z)


def _os_goleni(z):
    p = P('golen')
    return (p[0] + (p[1] - z) * TG, z)


# ---------------------------------------------------------------- rama

def _rama(b, dr=0.0):
    """Rama główna: główka, rura górna, rura przednia przechodząca pod silnik i dwie poprzeczki z czopami."""
    rt = b.rt + dr
    rury = [walek(b, P('glowka_dol'), P('glowka_gora'), max(b.m(24), 1.35 * b.rt) + dr),
            rura(b, P('rura_gorna_przod'), P('rama_N'), rt),
            gieta(b, [P(n) for n in ('rura_przednia_1', 'rura_przednia_3', 'rura_przednia_5', 'kolyska', 'rama_K')], rt, promien=150.0)]
    for n in ('rama_N', 'rama_K'):
        rury += [wal(b, P(n), 1.3 * b.rb + dr, -b.ysi + 0.02 - dr, b.ysi - 0.02 + dr),
                 wal(b, P(n), b.rcz + dr, -b.yso - dr, b.yso + dr)]
    bryla = scal(rury)
    if dr:
        return bryla
    return bryla.cut(walek(b, wzdluz(P('glowka_gora'), W_DOL, -40), wzdluz(P('glowka_dol'), W_DOL, 40), b.ro))


def _rama_tylna(b):
    """Prawa połowa ramy tylnej: szyna kanapy, rury do osi wahacza i pod silnik oraz wsporniki bagażnika."""
    TA, J, L, Mm, D, S, N, K = (P('rama_' + n) for n in 'TJLMDSNK')
    y, r = b.yb, b.rb
    rury = [lamana(b, [N, TA, S], r, y), lamana(b, [TA, J, L, Mm], r, y), rura(b, J, N, r, y), lamana(b, [K, Mm, D], r, y),
            lamana(b, [S, P('bagaznik_dol'), P('bagaznik_tyl')], r, y), rura(b, S, P('bagaznik_przod'), r, y)]
    # Lico węzła wystaje o włos ponad rury: płaszczyzna styczna do rury dawała nieszczelną siatkę.
    wezly = [wal(b, p, 1.7 * r, b.ysi, b.yso + 0.03) for p in (N, K, L, TA, P('podnozek'))]
    # Czop amortyzatora rośnie w druku pionowo ze ściętej strony ramy.
    czop = wal(b, TA, _czop_amortyzatora(b), b.yso - 0.1, b.ysh0 + 1.6 * b.rsh)
    bryla = strona(b, scal(rury + wezly + [czop]), 1, b.ysi)
    # Wsporniki bagażnika kończą się płasko, na wysokości jego ściętego spodu.
    bryla = bryla.cut(za_linia(b, P('bagaznik_tyl'), P('bagaznik_przod'), -0.6 * _rura_bagaznika(b) / b.k, (0, 3000)))
    otwory = [wal(b, p, b.rcz + b.luz, 0, b.yso + 1) for p in (N, K)]
    otwory += [wal(b, L, b.ro, 0, b.yso + 1), wal(b, P('podnozek'), pret_podnozka(b) + b.luz, 0, b.yso + 1)]
    return bryla.cut(otwory)


def _rura_bagaznika(b):
    return 0.85 * b.rb


def _czop_amortyzatora(b):
    return max(0.75, 0.42 * b.rsh)


# ---------------------------------------------------------------- silnik


def _karter(b, rama):
    """Skrzynia korbowa ze skrzynią biegów, okrągłą pokrywą iskrownika i podporami na rurach ramy."""
    m, c, g = b.m, P('wal_korbowy'), P('skrzynia_biegow')
    rc, rg, yk = M('pokrywa') + 3, M('skrzynia'), b.m(52)
    korpus = [wal(b, c, m(rc), -yk, yk), wal(b, g, m(rg), -yk, yk), plyt(b, styczne(c, rc, g, rg), -yk, yk)]
    # Po lewej skrzynia sięga dalej do tyłu, bo pod jajowatą pokrywą mieszczą się koło sprzęgła i rozrusznik.
    tyl = (532.0, 303.0)
    korpus += [wal(b, tyl, m(24), -yk, 0), plyt(b, styczne(g, rg, tyl, 24.0), -yk, 0)]
    pokrywy = [Part.makeCone(m(M('pokrywa')), m(0.8 * M('pokrywa')), m(40), b.p(c[0], c[1], yk - 0.1), V(0, 1, 0)), *_pokrywa_lewa(b, yk)]
    zebra = M('zebra')
    szyjka = na_osi_cylindra(b, pudlo(m(XT - c[0] - 0.42 * zebra[0]), -m(0.42 * zebra[1]), m(c[1] + 30),
                                       m(0.84 * zebra[0]), m(0.84 * zebra[1]), m(zebra[2] - 30)))
    # Silnik opiera się na rurze pod sobą i o rurę przednią; występ po lewej ustala go w poprzek.
    stopa = pudlo(m(XT - c[0] - 40), -b.rt - b.luz - m.detal(10, 1.0), m(P('kolyska')[1]), m(80), 1.8 * b.rt + b.luz + m.detal(10, 1.0),
                  m(c[1] - P('kolyska')[1]))
    lapa = plyt(b, [(c[0] + 40, c[1] - 22), (P('rura_przednia_4')[0], c[1] - 22), (P('rura_przednia_4')[0], c[1] + 22),
                     (c[0] + 40, c[1] + 22)], -0.8 * b.rt, 0.8 * b.rt)
    bryla = scal(korpus + pokrywy + [szyjka, stopa, lapa]).cut(rama)
    # Po odjęciu ramy zostają okruchy stopy pod rurą; liczy się największa bryła.
    return max(bryla.Solids, key=lambda s: s.Volume)


def _pokrywa_lewa(b, yk):
    """Jajowata lewa pokrywa z dźwignią rozrusznika; w druku leży na wierzchu lewej połowy, więc nie wymaga podpór."""
    m, os, lico, dzwignia = b.m, P('rozrusznik'), b.m(92), b.m(101)
    kontur = Part.Wire(krzywa([b.p(x, z, 0.1 - yk) for x, z in POKRYWA_LEWA], zamknieta=True))
    pokrywa = zaokraglij(Part.Face(kontur).extrude(V(0, yk - 0.1 - lico, 0)), m(28), lambda e: abs(e.CenterOfMass.y + lico) < 1e-3)
    szer = m.detal(12, 0.9) / b.k
    return [pokrywa, wal(b, os, m.detal(15, 1.1), -dzwignia, -yk), pasek(b, os, (528, 303), szer, -dzwignia, -yk), wal(b, (528, 303), szer / 2 * b.k, -dzwignia, -yk)]


# ---------------------------------------------------------------- nadwozie

def _zbiornik(b, rama):
    """Zbiornik z korkiem; rura górna ramy przechodzi przez niego okrągłym rowkiem.

    Rowek jest półokrągły w każdej połowie, więc drukuje się bez podpór, a połowy zsuwa się z rury na boki.
    Wybranie przy końcu rury przepuszcza węzły ramy tylnej.
    """
    m = b.m
    (kx, kz), rk = P('korek'), M('korek')
    korek = [walec(0.72 * m(rk), m(40), m(XT - kx), 0, m(kz - 32), (0, 0, 1)), walec(m(rk), m.detal(12, 0.6), m(XT - kx), 0, m(kz), (0, 0, 1))]
    bryla = scal([oblo(b, przekroje_zbiornika(b)), *korek]).cut(szparunek(b))
    return bryla.cut([rama, wal(b, P('rama_N'), 1.7 * b.rb + b.luz, -m(400), m(400))])


def _skrzynka(b, przeszkody):
    """Prawa skrzynka narzędziowa z dwiema łapami, które trzymają ją na rurach ramy tylnej."""
    J, N, L = P('rama_J'), P('rama_N'), P('rama_L')
    # Łapa przechodzi nad rurą, więc musi być od niej grubsza, inaczej rura przecięłaby ją na dwoje.
    t = b.rb + max(0.6, b.m(6))
    na_rurze = lambda a, c, u, o: (a[0] + u * (c[0] - a[0]), a[1] + u * (c[1] - a[1]) + o)
    lapy = [plyt(b, [(480, 540), (424, 512), na_rurze(J, N, 0.58, 12), na_rurze(J, N, 0.78, 12)], b.yb, b.yb + t),
            plyt(b, [(392, 500), (378, 448), na_rurze(J, L, 0.24, -14), na_rurze(J, L, 0.03, -14)], b.yb, b.yb + t)]
    pudelko = Part.Face(Part.Wire(krzywa([b.p(x, z, b.yb) for x, z in SKRZYNKA], zamknieta=True))).extrude(V(0, b.m.detal(62, 2.4), 0))
    lico = b.yb + b.m.detal(62, 2.4)
    pudelko = zaokraglij(pudelko, b.m(16), lambda e: abs(e.CenterOfMass.y - lico) < 1e-3)
    return jedna(scal(lapy + [pudelko]).cut(przeszkody))


def _puszka_filtra(b):
    """Puszka filtra powietrza ze szczelinami; wkleja się między obie skrzynki narzędziowe."""
    m, (x0, x1, z0, z1) = b.m, PUSZKA_FILTRA
    rogi = lambda a, c, d, e: [(a, d), (c, d), (c, e), (a, e)]
    bryla = plyt(b, rogi(x0, x1, z0, z1), -b.yb, b.yb, m(16))
    skok = max(m(15), 1.1) / b.k
    szczeliny = [q for i in range(4) for q in obie(plyt(b, rogi(x1 - 36, x1 - 10, z1 - 26 - i * skok, z1 - 26 - i * skok + m.detal(6, 0.5) / b.k), b.yb - m.rowek, b.yb + 1))]
    return bryla.cut(szczeliny)


def _kanapa(b, przeszkody):
    """Kanapa dwuosobowa; od spodu ma rowki na szyny ramy i wnękę nad błotnikiem."""
    m, TA, S, N = b.m, P('rama_T'), P('rama_S'), P('rama_N')
    szyna = [N, TA, S, (S[0], 300), (N[0], 300)]
    wybrania = obie(plyt(b, szyna, b.ysi - b.luz, b.yso + b.luz))
    # Głowice amortyzatorów siedzą pod bokami kanapy.
    wybrania += obie(plyt(b, [(TA[0] - 42, 300), (TA[0] + 42, 300), (TA[0] + 42, TA[1] + 34), (TA[0] - 42, TA[1] + 34)], b.yso, m(400)))
    wybrania.append(wal(b, P('os_tylna'), m(M('blotnik_tylny')) + b.luz, -b.yf - b.luz, b.yf + b.luz))
    return jedna(oblo(b, PRZEKROJE['kanapa']).cut(wybrania + przeszkody))


def _blotnik_tylny(b):
    """Tylny błotnik z występami do ramy i lampą na wsporniku tablicy."""
    TA, os, lampa = P('rama_T'), P('os_tylna'), P('lampa_tylna')
    dl = math.hypot(lampa[0] - os[0], lampa[1] - os[1])
    u = ((lampa[0] - os[0]) / dl, (lampa[1] - os[1]) / dl)
    t = (-u[1], u[0])
    czworokat = lambda od, do, pol: [wzdluz(wzdluz(os, u, r), t, s) for r, s in ((od, -pol), (do, -pol), (do, pol), (od, pol))]
    pol = b.m.detal(7, 0.5) / b.k
    dodatki = obie(wal(b, TA, 1.4 * b.rb, b.yf - 0.3, b.ysi - 0.03))
    dodatki += [plyt(b, czworokat(M('blotnik_tylny') - 6, dl, pol), -b.m(24), b.m(24)),
                plyt(b, czworokat(dl - 26, dl + 26, 24), -b.m(26), b.m(26), b.m(8))]
    return scal([blotnik(b, os, M('blotnik_tylny'), M('katy_blotnika_tylnego'))] + dodatki)


# ---------------------------------------------------------------- widelec i kierownica

def _golen(b, dr=0.0):
    """Prawa goleń: osłona, gumowa harmonijka i dolny koniec z uchem na oś koła.

    Z naddatkiem dr zwraca samą osłonę, którą wycina się gniazda w półkach.
    """
    m, rl = b.m, b.rl
    gora, h0, h1 = _os_goleni(P('os_skretu')[1] + 10), P('harmonijka_gora'), P('harmonijka_dol')
    if dr:
        return strona(b, walek(b, wzdluz(gora, W_DOL, -30), _os_goleni(h0[1]), rl + dr, b.yl), 1, b.yl0 - dr)
    czesci = [walek(b, gora, _os_goleni(h0[1] - 4), rl, b.yl)]
    dlugosc = (h0[1] - h1[1]) / COS
    n = max(4, int(m(dlugosc) / max(m(22), 0.9)))
    for i in range(n):
        a, c = wzdluz(_os_goleni(h0[1]), W_DOL, dlugosc * i / n), wzdluz(_os_goleni(h0[1]), W_DOL, dlugosc * (i + 1.05) / n)
        czesci.append(walek(b, a, c, rl * (1.14 if i % 2 == 0 else 0.92) * (1 - 0.1 * i / n), b.yl))
    os = P('os_przednia')
    czesci += [walek(b, _os_goleni(h1[1] + 4), _os_goleni(os[1] - 12), 0.82 * rl, b.yl),
               wal(b, os, max(m(27), b.ro + 0.9), b.yl0, b.yl + 0.8 * rl)]
    bryla = strona(b, scal(czesci), 1, b.yl0)
    # Wsporniki błotnika leżą w płaszczyźnie płaskiej strony goleni, więc drukują się razem z nią na stole.
    gr = m.detal(7, 0.8)
    wsporniki = [pasek(b, os, P(n), m.detal(11, 0.9) / b.k, b.yl0, b.yl0 + gr) for n in ('wspornik_tyl', 'wspornik_przod')]
    return scal([bryla, *wsporniki]).cut(wal(b, os, b.ro, 0, b.yl + 2 * rl))


def _polka(b, gorna, przeszkody):
    """Półka widelca: płyta prostopadła do osi skrętu z gniazdami goleni i otworem sworznia."""
    tpr, odstep = b.tp / b.k, 0.1 / b.k
    koniec = P('glowka_gora') if gorna else P('glowka_dol')
    c = wzdluz(koniec, W_DOL, (-1 if gorna else 1) * (odstep + tpr / 2))
    przod = (_os_goleni(c[1])[0] - c[0]) * COS + b.rl / b.k + 9
    rogi = [wzdluz(wzdluz(c, W_PRZOD, a), W_DOL, h) for a, h in ((-26, -tpr / 2), (przod, -tpr / 2), (przod, tpr / 2), (-26, tpr / 2))]
    pol = b.yl + b.rl + b.m.detal(9, 0.9)
    czesci = [plyt(b, rogi, -pol, pol)]
    if gorna:
        # Uchwyty kierownicy: po odjęciu rury zostaje w nich płaskie siodło.
        z = P('kierownica_zacisk')
        czesci += obie(plyt(b, [wzdluz(c, W_PRZOD, -14), wzdluz(c, W_PRZOD, 16), (z[0] + 14, z[1] + 2), (z[0] - 14, z[1] + 2)],
                              b.m(26), b.m(26) + b.m.detal(26, 1.6)))
    wyciecia = obie(_golen(b, b.luz)) + [walek(b, wzdluz(c, W_DOL, -3 * tpr), wzdluz(c, W_DOL, 3 * tpr), b.ro)]
    return jedna(scal(czesci).cut(wyciecia + przeszkody))


def _kierownica(b):
    """Rura kierownicy z chwytami; leży w jednej płaszczyźnie, więc drukuje się na płasko."""
    m, z, ch, rk = b.m, P('kierownica_zacisk'), P('kierownica_chwyt'), b.rk
    pol = m(M('kierownica_szer') / 2) - rk
    y1, y2 = m(64), pol - m(118)
    # Środek jest jednym walcem: dwa walce stykające się czołami w płaszczyźnie symetrii nie zawsze zrastają się w jedną bryłę.
    odcinki = [wal(b, z, rk, -y1, y1)]
    for s in (-1, 1):
        p1, p2, p3 = b.p(z[0], z[1], s * y1), b.p(ch[0], ch[1], s * y2), b.p(ch[0], ch[1], s * pol)
        odcinki.append(kula(rk, p1))
        for a, c in ((p1, p2), (p2, p3)):
            odcinki += [Part.makeCylinder(rk, (c - a).Length, a, c - a), kula(rk, c)]
        odcinki.append(Part.makeCylinder(1.35 * rk, pol - y2 - m(8), p3, V(0, -s, 0)))
    spod = za_linia(b, z, ch, 0.6 * rk / b.k, (z[0], z[1] - 500))
    return jedna(scal(odcinki).cut(spod))


def _reflektor(b):
    """Obudowa reflektora z ramką szkła i uszami, które przyklejają się do goleni od środka."""
    m, c, tyl, r = b.m, P('reflektor'), P('reflektor_tyl'), M('reflektor')
    przod, os = b.p(c[0] + 4, c[1]), b.p(c[0] - 14, c[1])
    # Czasza jako ćwiartka elipsy obrócona wokół osi reflektora.
    gl = m(c[0] - 14 - tyl[0])
    katy = [math.radians(90 * i / 9) for i in range(10)]
    zarys = [V(os.x, 0, os.z)] + [V(os.x + gl * math.sin(a), 0, os.z + m(r - 2) * math.cos(a)) for a in katy]
    czesci = [Part.makeCylinder(m(r), m(18), przod, V(1, 0, 0)),
              Part.Face(Part.makePolygon(zarys + zarys[:1])).revolve(os, V(1, 0, 0), 360)]
    te, g = m.detal(12, 1.0), _os_goleni(c[1])
    ucho = [(g[0] - 14, c[1] - 24), (c[0] - 22, c[1] - 30), (c[0] - 22, c[1] + 30), (g[0] - 2, c[1] + 24)]
    czesci += obie(plyt(b, ucho, b.yl0 - 0.05 - te, b.yl0 - 0.05, m(8)))
    rowek = Part.makeCylinder(m(0.88 * r), b.m.rowek, przod, V(1, 0, 0)).cut(Part.makeCylinder(m(0.8 * r), b.m.rowek, przod, V(1, 0, 0)))
    return jedna(scal(czesci).cut(rowek))


# ---------------------------------------------------------------- koła

# ---------------------------------------------------------------- zawieszenie tylne i napęd

def _wahacz(b):
    """Wahacz: dwa ramiona, rura osi obrotu i ucha amortyzatorów; drukuje się na płasko."""
    L, os, am, r = P('rama_L'), P('os_tylna'), P('amortyzator_dol'), b.rb
    czesci = [wal(b, L, 1.5 * r, -b.ya - r, b.ya + r)]
    for s in (-1, 1):
        y0, y1 = (b.ya - r, b.ya + r) if s > 0 else (-b.ya - r, -b.ya + r)
        czesci += [rura(b, L, os, r, s * b.ya), wal(b, os, 1.8 * r, y0, y1), wal(b, am, max(1.4 * r, b.ro + 0.8), y0, y1),
                   plyt(b, [(am[0] - 26, os[1]), (am[0] + 26, os[1]), (am[0] + 12, am[1]), (am[0] - 12, am[1])], y0, y1)]
    bryla = scal(czesci).cut([wal(b, p, b.ro, -b.ya - 2 * r, b.ya + 2 * r) for p in (L, os, am)])
    spod = pudlo(-b.m(500), -b.m(500), b.m(os[1]) - 0.6 * r - b.m(500), b.m(4000), b.m(1000), b.m(500))
    return jedna(bryla.cut(spod))


def _amortyzator(b):
    """Prawy amortyzator: osłona u góry, cieńszy dół, oczka na czop ramy i na sworzeń wahacza."""
    TA, am, r = P('rama_T'), P('amortyzator_dol'), b.rsh
    dl = math.hypot(TA[0] - am[0], TA[1] - am[1])
    kier = ((am[0] - TA[0]) / dl, (am[1] - TA[1]) / dl)
    czesci = [walek(b, TA, wzdluz(TA, kier, 0.56 * dl), r, b.ysh), walek(b, wzdluz(TA, kier, 0.5 * dl), am, 0.68 * r, b.ysh),
              wal(b, TA, 0.95 * r, b.ysh0, b.ysh0 + 1.6 * r), wal(b, am, 0.95 * r, b.ysh0, b.ysh0 + 1.6 * r)]
    bryla = strona(b, scal(czesci), 1, b.ysh0)
    return bryla.cut([wal(b, TA, _czop_amortyzatora(b) + b.luz, 0, b.ysh0 + 3 * r), wal(b, am, b.ro, 0, b.ysh0 + 3 * r)])


def _oslona(b, przeszkody):
    """Osłona łańcucha: płyta nad górnym biegiem łańcucha, między oponą a ramieniem wahacza."""
    bryla = plyt(b, OSLONA, b.yo + b.luz + 0.05, b.ya0 - b.luz, b.m(8))
    rura_osi = wal(b, P('rama_L'), 1.5 * b.rb + b.luz, 0, b.yso)
    return jedna(bryla.cut(przeszkody + slady(bryla, [rura_osi], V(0, 0, -b.m(40)))))


def _pedal(b):
    """Pedał hamulca z cięgnem do koła: jedna płaska część nakładana na koniec osi wahacza."""
    m, os, gr = b.m, P('rama_L'), b.m.detal(9, 0.9)
    szer = m.detal(12, 1.0) / b.k
    y0 = b.yso + b.luz
    czesci = [wal(b, os, max(m(22), b.ro + 0.8), y0, y0 + gr)]
    czesci += [pasek(b, a, c, szer, y0, y0 + gr) for a, c in zip(PEDAL, PEDAL[1:])]
    czesci += [wal(b, q, szer / 2 * b.k, y0, y0 + gr) for q in PEDAL[1:]]
    czesci.append(pasek(b, os, P('ciegno_tyl'), m.detal(9, 0.9) / b.k, y0, y0 + gr))
    return scal(czesci).cut(wal(b, os, b.ro, 0, y0 + 2 * gr))


def _wydech(b):
    """(rura z kolankiem, tłumik, kierunek jego osi): leżą w płaszczyźnie odchylonej od pionu, więc drukują się na płasko."""
    m = b.m
    rp, rs = m.detal(M('rura_wydechowa'), 1.1), m(M('tlumik'))
    wylot, y0 = P('wydech_wylot'), b.m(42)
    # Tłumik musi minąć ramę tylną także w małej skali, gdy jej rury są grubsze niż w oryginale.
    obok = max(m(102), b.yso + b.luz + 0.6 * rp + 0.1)
    kat = math.atan2(obok - y0, m(wylot[1] - 185))
    # Po odchyleniu wysokości skracają się o cosinus, więc przed odchyleniem trzeba je wydłużyć.
    g = lambda p: (p[0], wylot[1] - (wylot[1] - p[1]) / math.cos(kat))
    petla = [wylot, (868, 376), P('wydech_petla'), (889, 227), P('wydech_dol'), (785, 154), P('wydech_rura'), (457, 150), P('tlumik_przod')]
    tp, tt, tk = g(P('tlumik_przod')), g(P('tlumik_tyl')), g(P('tlumik_koniec'))
    ys = y0 + 0.6 * (rs - rp)
    a, c, e = b.p(tp[0], tp[1], ys), b.p(tt[0], tt[1], ys), b.p(tk[0], tk[1], ys)
    # Oba stożki mają oś walca tłumika: stożek odchylony o ułamek stopnia daje szczelinę w siatce.
    kier = (c - a).normalize()
    rura = [gieta(b, [g(p) for p in petla], rp, y0, 75.0),
            Part.makeCone(0.45 * rs, 0.82 * rs, m(40), a - kier * m(38), c - a), Part.makeCylinder(0.55 * rs, m(60), a - kier * m(4), c - a)]
    tlumik = [Part.makeCylinder(rs, (c - a).Length, a + kier * m(2.5), c - a), Part.makeCone(rs, 0.35 * rs, (e - c).Length, c + kier * m(2), c - a)]
    gniazdo = Part.makeCylinder(0.55 * rs + b.luz, m(60) + 2 * b.luz, a - kier * m(4), c - a)
    obrot = lambda q: strona(b, q, 1, y0 - 0.6 * rp).rotated(b.p(wylot[0], wylot[1], y0), V(1, 0, 0), math.degrees(kat))
    return jedna(obrot(scal(rura)).cut(obwiednia_cylindra(b))), jedna(obrot(scal(tlumik).cut([gniazdo, Part.makeSphere(1.06 * rp + b.luz, b.p(tp[0], tp[1], y0))]))), odchylony(kier, kat)


def _bagaznik(b):
    """Platforma bagażnika: dwie rury wzdłuż i szczeble; leży na wspornikach ramy tylnej."""
    tyl, przod, r = P('bagaznik_tyl'), P('bagaznik_przod'), _rura_bagaznika(b)
    czesci = [rura(b, tyl, przod, r, s * b.yb) for s in (-1, 1)]
    # Szczeble są cieńsze od rur i kończą się w ich wnętrzu: przenikanie walców o tym samym promieniu psuje sumę brył.
    for u in (0.06, 0.36, 0.66, 0.94):
        czesci.append(wal(b, (tyl[0] + u * (przod[0] - tyl[0]), tyl[1] + u * (przod[1] - tyl[1])), 0.8 * r, -b.yb - 0.4 * r, b.yb + 0.4 * r))
    spod = za_linia(b, tyl, przod, 0.6 * r / b.k, (tyl[0], tyl[1] - 500))
    return jedna(scal(czesci).cut(spod))


# ---------------------------------------------------------------- zestaw

def _dodaj_silnik(b, z, rama_luz):
    """Silnik w ramie; zwraca skrzynię korbową, do której przylega osłona łańcucha."""
    m, g = b.m, P('gaznik')
    cylinder, glowica, karter = zebrowany_cylinder(b), glowica_silnika(b), _karter(b, rama_luz)
    krociec = Part.makeCylinder(krociec_gaznika(b) + b.luz, m(90), b.p(g[0] + 86, g[1]), V(1, 0, 0))
    nazwy = polowki(b, z, ('Karter lewy', 'Karter prawy'), karter, KOLORY['alu'], m(240))
    nazwy += polowki(b, z, ('Cylinder lewy', 'Cylinder prawy'), wytnij(cylinder, [karter, krociec]), KOLORY['czarny'], m(240))
    nazwy += polowki(b, z, ('Głowica lewa', 'Głowica prawa'), glowica.cut(cylinder), KOLORY['alu'], m(240))
    z.dodaj('Gaźnik', gaznik_poziomy(b), kolor=KOLORY['alu'], rozsun=(m(110), 0, 0))
    z.krok((*nazwy, 'Gaźnik'), T('Silnik: sklej połowy skrzyni korbowej, cylindra i głowicy, postaw cylinder na skrzyni, a na nim głowicę. '
           'Króciec gaźnika wsuń w otwór z tyłu cylindra. Gotowy silnik wsuń w ramę z lewej strony, aż oprze się na rurze pod sobą.'))
    return karter


def _dodaj_rame_tylna(b, z):
    """Wahacz, rama tylna i amortyzatory; zwraca prawą połowę ramy tylnej."""
    m, lak = b.m, KOLORY['lakier']
    z.dodaj('Wahacz', _wahacz(b), kolor=lak, rozsun=(0, 0, -m(260)))
    rama_tylna = _rama_tylna(b)
    para(z, ('Rama tylna lewa', 'Rama tylna prawa'), rama_tylna, lak, m(330))
    pret(b, z, 'oś wahacza', P('rama_L'), None, 'Rama tylna', (-b.yso, b.yso + b.luz + m.detal(9, 0.9)))
    z.krok(('Wahacz', 'Rama tylna lewa', 'Rama tylna prawa'), T('Wsuń tylne koło między ramiona wahacza i przełóż pręt osi. Połowy ramy tylnej '
           'nałóż na czopy ramy głównej, a przez ich dolne otwory i rurę wahacza przełóż pręt osi wahacza.'))
    para(z, ('Amortyzator lewy', 'Amortyzator prawy'), _amortyzator(b), lak, m(420))
    for zakres in ((-b.ysh0 - 1.6 * b.rsh, -b.ya + b.rb), (b.ya - b.rb, b.ysh0 + 1.6 * b.rsh)):
        pret(b, z, 'sworzeń amortyzatora', P('amortyzator_dol'), None, 'Amortyzator', zakres)
    z.krok(('Amortyzator lewy', 'Amortyzator prawy'), T('Amortyzatory nałóż górnym oczkiem na czopy ramy tylnej, a dolne połącz z uchem '
           'wahacza odcinkiem pręta.'))
    return rama_tylna


def _dodaj_tyl(b, z, karter):
    """Osłona łańcucha i tylny błotnik; zwraca błotnik, pod który podcina się kanapę."""
    m, lak = b.m, KOLORY['lakier']
    z.dodaj('Osłona łańcucha', _oslona(b, [karter]), kolor=lak, rozsun=(0, 0, m(240)))
    z.krok(('Osłona łańcucha',), T('Osłonę łańcucha przyklej przednim końcem do skrzyni korbowej, daszkiem nad zębatką.'))
    bryla = _blotnik_tylny(b)
    z.krok(polowki(b, z, ('Błotnik tylny lewy', 'Błotnik tylny prawy'), bryla, lak, 0.0, (m(260), 0, m(330))),
           T('Sklej połowy tylnego błotnika i wsuń go od tyłu między połowy ramy tylnej; występy na bokach przyklej do ramy.'))
    return bryla


def _dodaj_zbiornik_i_kanape(b, z, rama_luz, rama_tylna, blotnik_tylny):
    m, lak = b.m, KOLORY['lakier']
    zbiornik, skrzynka = _zbiornik(b, rama_luz), _skrzynka(b, [rama_tylna, rama_luz])
    z.krok(polowki(b, z, ('Zbiornik lewy', 'Zbiornik prawy'), zbiornik, lak, m(260)),
           T('Połowy zbiornika sklej na rurze górnej ramy.'))
    z.dodaj('Puszka filtra', _puszka_filtra(b), kolor=lak, rozsun=(0, m(300), 0))
    z.krok(('Puszka filtra', *para(z, ('Skrzynka lewa', 'Skrzynka prawa'), skrzynka, lak, m(480))),
           T('Puszkę filtra wsuń z boku za gaźnik, szczelinami do przodu. Z obu jej stron przyklej skrzynki narzędziowe: rowki w płytach '
           'wskazują miejsce na rurach ramy tylnej.'))
    kanapa = _kanapa(b, [zbiornik, rama_luz, blotnik_tylny] + obie(rama_tylna) + obie(skrzynka))
    z.krok(polowki(b, z, ('Kanapa lewa', 'Kanapa prawa'), kanapa, KOLORY['siodlo'], 0.0, (0, 0, m(300))),
           T('Sklej połowy kanapy i połóż ją na szynach ramy tylnej, przodem do zbiornika.'))


def _dodaj_widelec(b, z, rama_luz, kierownica):
    m, lak = b.m, KOLORY['lakier']
    w_dol = (-m(260) * W_DOL[0], 0, m(260) * W_DOL[1])
    z.dodaj('Półka dolna', _polka(b, False, [rama_luz]), kolor=lak, rozsun=tuple(0.5 * v for v in w_dol))
    z.dodaj('Półka górna', _polka(b, True, [rama_luz, kierownica]), kolor=lak, rozsun=tuple(-0.5 * v for v in w_dol))
    pret(b, z, 'sworzeń główki ramy', wzdluz(P('glowka_gora'), W_DOL, -0.5 * b.tp / b.k), wzdluz(P('glowka_dol'), W_DOL, (b.tp + 0.2) / b.k), 'Półka')
    para(z, ('Goleń lewa', 'Goleń prawa'), _golen(b), lak, 0.0, w_dol)
    z.krok(('Półka dolna', 'Półka górna', 'Goleń lewa', 'Goleń prawa'), T('Widelec: półki przyłóż do główki ramy od dołu i od góry i przełóż przez nie '
           'pręt sworznia. Golenie wsuń od dołu w gniazda obu półek, wstaw między nie przednie koło i przełóż pręt osi.'))
    przedni = blotnik(b, P('os_przednia'), M('blotnik_przedni'), M('katy_blotnika_przedniego'))
    z.krok(polowki(b, z, ('Błotnik przedni lewy', 'Błotnik przedni prawy'), przedni, lak, 0.0, (0, 0, m(120))),
           T('Sklej połowy przedniego błotnika i przyklej go między golenie nad kołem.'))


def _dodaj_przod(b, z, kierownica):
    """Reflektor i kierownica oraz osie obu kół."""
    m = b.m
    z.dodaj('Reflektor', _reflektor(b), kolor=KOLORY['lakier'], rozsun=(-m(220), 0, 0))
    z.dodaj('Kierownica', kierownica, kolor=KOLORY['chrom'], rozsun=(-m(60), 0, m(240)))
    z.krok(('Reflektor', 'Kierownica'), T('Reflektor wsuń od przodu między golenie i przyklej uszami. Kierownicę połóż płaską stroną '
           'w siodłach górnej półki.'))
    for opis, os, pol in (('oś koła tylnego', 'os_tylna', b.ya + b.rb), ('oś koła przedniego', 'os_przednia', b.yl + 0.8 * b.rl)):
        pret(b, z, opis, P(os), None, 'Koło', (-pol, pol))


def _dodaj_osprzet(b, z, rama):
    """Wydech, pedał, podstawka, podnóżki i bagażnik."""
    m, (wydech, tlumik, os) = b.m, _wydech(b)
    z.dodaj('Wydech', wydech, kolor=KOLORY['chrom'], rozsun=(0, m(380), -m(80)))
    z.dodaj('Tłumik', tlumik, kolor=KOLORY['czarny'], rozsun=tuple(V(0, m(380), -m(80)) + os * m(140)))
    z.krok(('Wydech', 'Tłumik'), T('Wsuń czop rury wydechowej w tłumik. Rurę przyklej czołem do przodu cylindra po prawej stronie, '
           'tłumikiem wzdłuż tylnego koła.'))
    z.dodaj('Pedał hamulca', _pedal(b), kolor=KOLORY['chrom'], rozsun=(0, m(340), 0))
    z.krok(('Pedał hamulca',), T('Pedał hamulca nałóż na prawy koniec osi wahacza i przyklej, cięgnem do tylnego koła.'))
    z.dodaj('Podstawka', podstawka_centralna(b, [rama]), kolor=KOLORY['czarny'], rozsun=(0, 0, -m(160)))
    para(z, ('Podnóżek lewy', 'Podnóżek prawy'), podnozek_kierowcy(b), KOLORY['guma'], m(200), rodzaj='Podnóżek')
    z.krok(('Podstawka', 'Podnóżek lewy', 'Podnóżek prawy'), T('Podstawkę przyklej siodłem do rury pod silnikiem, stopami do przodu. '
           'Podnóżki wsuń w otwory dolnych rur ramy tylnej.'))
    z.dodaj('Bagażnik', _bagaznik(b), kolor=KOLORY['chrom'], rozsun=(m(60), 0, m(220)))
    z.krok(('Bagażnik',), T('Bagażnik połóż na wspornikach ramy tylnej i przyklej końcami rur.'))


def zbuduj(l, luz=0.15, os_mm=2.0):
    """Zestaw WFM M06 o długości l (z bagażnikiem)."""
    b, z = _Budowa(l / DLUGOSC, luz, os_mm), Zestaw()
    dodaj_kolo(b, z, 'Koło tylne', P('os_tylna'), b.ya0 - luz - b.yr, True)
    dodaj_kolo(b, z, 'Koło przednie', P('os_przednia'), b.yl0 - luz - b.yr, False)
    rama, rama_luz = _rama(b), _rama(b, 0.02)
    z.krok(polowki(b, z, ('Rama lewa', 'Rama prawa'), rama, KOLORY['lakier'], b.m(150)), T('Sklej połowy ramy głównej płaskimi stronami.'))
    karter = _dodaj_silnik(b, z, rama_luz)
    rama_tylna = _dodaj_rame_tylna(b, z)
    blotnik_tylny = _dodaj_tyl(b, z, karter)
    _dodaj_zbiornik_i_kanape(b, z, rama_luz, rama_tylna, blotnik_tylny)
    kierownica = _kierownica(b)
    _dodaj_widelec(b, z, rama_luz, kierownica)
    _dodaj_przod(b, z, kierownica)
    _dodaj_osprzet(b, z, rama)
    return z
