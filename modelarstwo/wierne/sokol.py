"""Motocykl Sokół 600 RT M211 jako zestaw do sklejania. Wymaga FreeCAD.

Wymiary pochodzą z tabeli sokol_wymiary.py. Części wspólne z innymi motocyklami (koła, opony,
błotniki, silnik, zbiornik) są w motocykl.py. Tu jest to, co ma Sokół: podwójna rama zamknięta
ze sztywnym tyłem, widelec trapezowy ze sprężyną, siodła na sprężynach i tłumik z rybim ogonem.
"""
import math

import Part

from ..bryly import V, krzywa, scal, walec, wytnij
from ..jezyk import T
from ..profile import lagodnie
from ..zestaw import Zestaw
from . import sokol_wymiary as W
from .motocykl import (Motocykl, blotnik, dodaj_kolo, dwie_strony, gaznik_poziomy, gieta, jedna, krociec_gaznika, kula, lamana, lustro, najwieksza, obie, oblo,
                       od_kola, odchylony, odsun, para, pasek, plyt, podnozek_kierowcy, podstawka_centralna, polowki, pret, pret_podnozka,
                       przekroje_zbiornika, rura, slady, strona, wal, walek, wycinek, wzdluz, za_linia)
from .sokol_silnik import cylinder, glowica, karter, obwiednia_silnika, os_cylindra, pokrywa_napedu, skrzynia_biegow

__all__ = ['zbuduj', 'DLUGOSC']

DLUGOSC, SZEROKOSC, WYSOKOSC = 2188.0, 780.0, 1038.0
KOLORY = {'lakier': (0.07, 0.07, 0.08), 'czarny': (0.10, 0.10, 0.11), 'chrom': (0.78, 0.79, 0.81), 'alu': (0.66, 0.67, 0.68),
          'guma': (0.05, 0.05, 0.05), 'skora': (0.13, 0.09, 0.07), 'pole': (0.10, 0.32, 0.16)}
KAT = math.radians(W.MIARY['pochylenie_widelca'][0])
W_DOL, W_PRZOD = (math.sin(KAT), -math.cos(KAT)), (math.cos(KAT), math.sin(KAT))
# W układzie modelu, gdzie x rośnie do tyłu: w górę wzdłuż główki ramy.
W_GORE = V(math.sin(KAT), 0, math.cos(KAT))


class _Budowa(Motocykl):
    """Szerokości Sokoła od opony na zewnątrz: osłona łańcucha, błotnik, rama i widelec."""

    def __init__(self, k, luz, os_mm):
        super().__init__(W, k, luz, os_mm, KOLORY)
        m = self.m
        self.rcz = max(0.75, 0.55 * self.rb)
        self.ysi = self.yf + 0.05                       # płaska strona rur ramy i widelca
        self.yb = self.ysi + 0.6 * self.rb
        self.yso = self.yb + self.rb
        self.yl0, self.yl = self.ysi, self.yb
        self.tp = m.detal(24, 1.8)                      # grubość łączników widelca
        self.rk = m.detal(12, 0.9)


# ---------------------------------------------------------------- rama

def _grzbiet(b, dr=0.0):
    """Główka z rurą górną i dwiema poprzeczkami, na których czopy wchodzą boki ramy."""
    P, rt = b.P, b.rt + dr
    czesci = [walek(b, P('glowka_dol'), P('glowka_gora'), max(b.m(26), 1.35 * b.rt) + dr), rura(b, P('rura_gorna_przod'), P('rama_N'), rt),
              rura(b, P('rama_H'), wzdluz(P('glowka_dol'), W_DOL, -28), 0.9 * rt)]
    for n in ('rama_N', 'rama_H'):
        czesci += [wal(b, P(n), 1.3 * b.rb + dr, -b.ysi + 0.02 - dr, b.ysi - 0.02 + dr), wal(b, P(n), b.rcz + dr, -b.yso - dr, b.yso + dr)]
    bryla = scal(czesci)
    if dr:
        return bryla
    return bryla.cut(walek(b, wzdluz(P('glowka_gora'), W_DOL, -40), wzdluz(P('glowka_dol'), W_DOL, 40), b.ro))


def _bok_ramy(b):
    """(prawy, lewy) bok ramy: zamknięta pętla rur od osi koła pod silnikiem do główki i górą z powrotem."""
    P, y, r = b.P, b.yb, b.rb
    zewn = b.yso - 0.12 * r         # węzły niższe od grzbietu rury: płaszczyzna styczna do walca psuje sumę brył
    os = P('os_tylna')
    # Rury ścina się osobno: pętla i rura górna mają wspólny koniec, a dwie jednakowe kule w jednym miejscu psują sumę.
    czesci = [strona(b, q, 1, b.ysi) for q in (gieta(b, [os, P('rura_tylna_dol'), P('rura_dolna'), P('rura_przednia'), P('rama_H')], r, y, 95.0),
                                               walek(b, os, P('rama_N'), 0.97 * r, y))]
    czesci += [wal(b, P(n), max(1.7 * r, b.ro + 0.8), b.ysi, zewn) for n in ('rama_N', 'rama_H', 'srub_silnika', 'srub_skrzyni')]
    czesci += [wal(b, os, max(b.m(34), b.ro + 1.0), b.ysi, zewn), wal(b, P('podnozek'), max(b.m(24), 1.9), b.ysi, zewn)]
    # Płaskowniki leżą w druku na stole razem z płaską stroną rur.
    gr, szer = b.m.detal(9, 0.9), b.m.detal(13, 1.0) / b.k
    czesci += [pasek(b, a, c, szer, b.ysi, b.ysi + gr) for a, c in (
        (os, P('wspornik_t1')), (os, P('wspornik_t2')), (os, P('wspornik_t3')), (P('wspornik_t1'), P('siodelko_t')), (P('wspornik_t2'), P('siodelko_p')), ((600.0, 170.0), P('podnozek')))]
    czesci += [wal(b, P(n), szer / 2 * b.k, b.ysi, b.ysi + gr) for n in ('wspornik_t1', 'wspornik_t2')]
    otwory = [wal(b, P(n), b.rcz + b.luz, 0, b.yso + 1) for n in ('rama_N', 'rama_H')]
    otwory += [wal(b, P(n), b.ro, 0, b.yso + 1) for n in ('os_tylna', 'srub_silnika', 'srub_skrzyni')]
    return dwie_strony(czesci, otwory + [wal(b, P('podnozek'), pret_podnozka(b) + b.luz, 0, b.yso + 1)])


# ---------------------------------------------------------------- zbiornik i siodła

def _zbiornik(b, przeszkody):
    m, (kx, kz), rk = b.m, b.P('korek'), b.M('korek')
    korek = [walec(0.72 * m(rk), m(40), m(b.xt - kx), 0, m(kz - 32), (0, 0, 1)), walec(m(rk), m.detal(12, 0.6), m(b.xt - kx), 0, m(kz), (0, 0, 1))]
    # Przód zbiornika obejmuje główkę ramy, więc górny łącznik widelca i sworzeń potrzebują drogi w górę wzdłuż jej osi.
    sworzen = walek(b, wzdluz(b.P('glowka_gora'), W_DOL, -90), wzdluz(b.P('glowka_dol'), W_DOL, 40), b.ro)
    wezel = wal(b, b.P('rama_N'), 1.7 * b.rb + b.luz, -m(400), m(400))
    return jedna(wytnij(scal([oblo(b, przekroje_zbiornika(b)), *korek]), [*przeszkody, sworzen, _droga_lacznika(b), wezel]))


def _droga_lacznika(b):
    """Szczelina, przez którą górny łącznik wchodzi na główkę ramy."""
    c, t, luz = _srodek_lacznika(b, True), b.tp / b.k / 2, b.luz / b.k
    rogi = [wzdluz(wzdluz(c, W_PRZOD, a), W_DOL, h) for a, h in ((-38 - luz, -160), (220, -160), (220, t + luz), (-38 - luz, t + luz))]
    pol = 0.62 * (b.yl0 - 0.05) + b.luz
    return plyt(b, rogi, -pol, pol)


def _pole(b, zbiornik):
    """(prawe barwne pole zbiornika, wyjęcie na nie). Pole ma płaski tył, więc drukuje się bez podpór."""
    y0 = min(_bok_zbiornika(b, x, z) for x, z in W.POLE) - b.m.detal(10, 0.9)
    graniastoslup = lambda o: Part.Face(Part.Wire(krzywa([b.p(x, z, y0 - o) for x, z in odsun(W.POLE, o / b.k)], zamknieta=True))).extrude(V(0, b.m(200), 0))
    return najwieksza(zbiornik.common(graniastoslup(0.0))), graniastoslup(0.6 * b.luz)


def _bok_zbiornika(b, x, z):
    """Jak daleko od osi motocykla jest powierzchnia zbiornika w punkcie widoku z boku (mm modelu)."""
    z0, z1, y = (lagodnie(b.T.ZBIORNIK[n], x) for n in ('dol', 'gora', 'bok'))
    n = b.T.ZBIORNIK['wykladnik']
    return b.m(y * (1 - min(1.0, abs(2 * (z - z0) / (z1 - z0) - 1)) ** n) ** (1 / n))


def _elipsa(srodek, polosie, kat, n=28):
    c, s = math.cos(math.radians(kat)), math.sin(math.radians(kat))
    for i in range(n):
        u, v = polosie[0] * math.cos(math.tau * i / n), polosie[1] * math.sin(math.tau * i / n)
        yield srodek[0] + u * c - v * s, srodek[1] + u * s + v * c


def _nakladka(b, zbiornik):
    """Gumowa nakładka kolanowa o powierzchni dopasowanej do boku zbiornika."""
    kontur = [b.p(x, z, b.m(70)) for x, z in _elipsa(*W.NAKLADKA)]
    bryla = Part.Face(Part.Wire(krzywa(kontur, zamknieta=True))).extrude(V(0, b.m(66), 0))
    # Lico jest zbiornikiem powiększonym o grubość gumy, więc nakładka ma wszędzie tę samą grubość.
    gr = b.m.detal(9, 0.8) / b.k
    grubszy = oblo(b, [(x, y + gr, z0, z1, n) for x, y, z0, z1, n in przekroje_zbiornika(b)])
    # O włos od zbiornika: styk na krzywej powierzchni liczyłby się jako przenikanie.
    return najwieksza(bryla.common(grubszy).cut(zbiornik)).translated(V(0, 0.01, 0))


def _sprezyna(b, a, c, r, y=0.0):
    """Sprężyna jako walec z pierścieniami zwojów."""
    dl, m = math.hypot(c[0] - a[0], c[1] - a[1]), b.m
    n = max(4, int(m(dl) / max(m(20), 1.0)))
    u = ((c[0] - a[0]) / dl, (c[1] - a[1]) / dl)
    zwoje = [walek(b, wzdluz(a, u, dl * (i + 0.18) / n), wzdluz(a, u, dl * (i + 0.72) / n), r, y) for i in range(n)]
    return scal([walek(b, a, c, 0.78 * r, y), *zwoje])


# ---------------------------------------------------------------- widelec i kierownica

def _bok_widelca(b):
    """(prawy, lewy) bok widelca trapezowego: dwie rury, rozpórki, ucho osi i wsporniki błotnika."""
    P, y, r = b.P, b.yl, b.rb
    os = P('os_przednia')
    pd, pg, td, ts, tg = (P('widelec_' + n) for n in ('przod_dol', 'przod_gora', 'tyl_dol', 'tyl_srodek', 'tyl_gora'))
    czesci = [rura(b, pd, pg, r, y), lamana(b, [td, ts, tg], 0.98 * r, y), walek(b, ts, _na_przedniej(b, ts[1]), 0.9 * r, y),
              walek(b, tg, _na_przedniej(b, tg[1] + 18), 0.9 * r, y), walek(b, os, pd, 0.95 * r, y), walek(b, os, td, 0.93 * r, y)]
    czesci = [strona(b, q, 1, b.yl0) for q in czesci]
    czesci += [wal(b, os, max(b.m(36), b.ro + 1.0), b.yl0, b.yl + 0.8 * r)]
    czesci += [wal(b, q, max(1.7 * r, b.ro + 0.8), b.yl0, b.yl + 0.88 * r) for q in (_sworzen(b, False), _sworzen(b, True))]
    gr, szer = b.m.detal(9, 0.9), b.m.detal(13, 1.0) / b.k
    czesci += [pasek(b, os, P(n), szer, b.yl0, b.yl0 + gr) for n in ('wspornik_tyl', 'wspornik_przod')]
    return dwie_strony(czesci, [wal(b, q, b.ro, 0, b.yl + 3 * r) for q in (os, _sworzen(b, False), _sworzen(b, True))])


def _na_przedniej(b, z):
    """Punkt osi przedniej rury widelca na wysokości z."""
    a, c = b.P('widelec_przod_dol'), b.P('widelec_przod_gora')
    return (a[0] + (z - a[1]) * (c[0] - a[0]) / (c[1] - a[1]), z)


def _srodek_lacznika(b, gorny):
    """Punkt osi skrętu w połowie grubości łącznika."""
    koniec = b.P('glowka_gora') if gorny else b.P('glowka_dol')
    return wzdluz(koniec, W_DOL, (-1 if gorny else 1) * (0.1 + b.tp / 2) / b.k)


def _sworzen(b, gorny):
    """Gdzie pręt przechodzi przez łącznik i oba boki widelca."""
    c = _srodek_lacznika(b, gorny)
    return wzdluz(c, W_PRZOD, 150.0 if not gorny else 138.0)


def _lacznik(b, gorny, przeszkody):
    """Łącznik widelca: płyta prostopadła do osi skrętu z otworami sworznia główki i pręta widelca."""
    c, s, pol = _srodek_lacznika(b, gorny), _sworzen(b, gorny), b.yl0 - 0.05
    t = b.tp / b.k / 2
    dl = math.hypot(s[0] - c[0], s[1] - c[1])
    rogi = [wzdluz(wzdluz(c, W_PRZOD, a), W_DOL, h) for a, h in ((-30, -t), (dl, -t), (dl, t), (-30, t))]
    czesci = [plyt(b, rogi, -0.62 * pol, 0.62 * pol), wal(b, s, max(1.6 * b.rb, b.ro + 0.8), -pol, pol)]
    if gorny:
        z = b.P('kierownica_zacisk')
        czesci += obie(plyt(b, [wzdluz(c, W_PRZOD, -26), wzdluz(c, W_PRZOD, 22), (z[0] + 18, z[1] + 4), (z[0] - 18, z[1] + 4)], b.m(22), b.m(22) + b.m.detal(28, 1.6)))
    otwory = [walek(b, wzdluz(c, W_DOL, -4 * t), wzdluz(c, W_DOL, 4 * t), b.ro), wal(b, s, b.ro, -2 * pol, 2 * pol)]
    return jedna(scal(czesci).cut(otwory + przeszkody))


def _kierownica(b):
    """Szeroka, wygięta kierownica; leży w jednej płaszczyźnie, więc drukuje się na płasko."""
    m, rk, (x0, z0) = b.m, b.rk, b.P('kierownica_zacisk')
    x = lambda z: x0 - (z - z0)
    czesci = [wal(b, (x0, z0), rk, -m(W.KIEROWNICA[1][0]), m(W.KIEROWNICA[1][0]))]
    for s in (-1, 1):
        p = [b.p(x(z), z, s * (m(y) - (rk if i == 4 else 0.0))) for i, (y, z) in enumerate(W.KIEROWNICA)]
        czesci.append(kula(rk, p[1]))
        for a, c in zip(p[1:], p[2:]):
            czesci += [Part.makeCylinder(rk, (c - a).Length, a, c - a), kula(rk, c)]
        czesci.append(Part.makeCylinder(1.4 * rk, m(112), p[4], p[3] - p[4]))
    spod = za_linia(b, (x0, z0), (x(z0 + 80), z0 + 80), 0.6 * rk / b.k, (x0 - 500, z0))
    return jedna(scal(czesci).cut(spod))


def _reflektor(b, przeszkody):
    """Duży reflektor w kształcie łezki z uszami do boków widelca."""
    m, c, tyl, r = b.m, b.P('reflektor'), b.P('reflektor_tyl'), b.M('reflektor')
    przod, os = b.p(c[0] + 4, c[1]), b.p(c[0] - 16, c[1])
    gl = m(c[0] - 16 - tyl[0])
    katy = [math.radians(90 * i / 10) for i in range(11)]
    zarys = [V(os.x, 0, os.z)] + [V(os.x + gl * math.sin(a), 0, os.z + m(r - 3) * math.cos(a) ** 0.8) for a in katy[:-1]] + [V(os.x + gl, 0, os.z)]
    czesci = [Part.makeCylinder(m(r), m(20), przod, V(1, 0, 0)), Part.Face(Part.makePolygon(zarys + zarys[:1])).revolve(os, V(1, 0, 0), 360)]
    te = m.detal(12, 1.0)
    ucho = [(1132, c[1] - 26), (1262, c[1] - 34), (1262, c[1] + 34), (1132, c[1] + 26)]
    czesci += obie(plyt(b, ucho, b.yl0 - 0.05 - te, b.yl0 - 0.05, m(10)))
    # Poprzeczka w czaszy łączy uszy także tam, gdzie reflektor jest od nich węższy.
    czesci.append(plyt(b, [(1196, c[1] - 18), (1250, c[1] - 18), (1250, c[1] + 18), (1196, c[1] + 18)], -b.yl0 + 0.05 + te / 2, b.yl0 - 0.05 - te / 2))
    rowek = Part.makeCylinder(m(0.9 * r), m.rowek, przod, V(1, 0, 0)).cut(Part.makeCylinder(m(0.82 * r), m.rowek, przod, V(1, 0, 0)))
    return jedna(scal(czesci).cut([rowek] + przeszkody))


def _tablica(b):
    """Tablica z numerem na przednim błotniku: wycinek pierścienia wchodzący w szczelinę błotnika."""
    m, os, (a0, a1, h) = b.m, b.P('os_przednia'), W.TABLICA
    c, r, gr = b.p(*os), m(b.M('blotnik_przedni')), m.detal(5, 1.0)
    pierscien = walec(r + m(h), gr, c.x, -gr / 2, c.z).cut(walec(r - b.tf, gr + 2, c.x, -gr / 2 - 1, c.z))
    return jedna(pierscien.common(wycinek(b, os, (a0, a1))))


# ---------------------------------------------------------------- wydech

def _wydech(b):
    """(rura, tłumik z rybim ogonem, kierunek jego osi) w płaszczyźnie odchylonej od pionu, żeby drukowały się na płasko."""
    m = b.m
    rp, wylot, y0 = m.detal(b.M('rura_wydechowa'), 1.2), W.WYDECH[0], m(W.KROCIEC_WYDECHU[0])
    # Ani bliżej, ani dalej: odchylona rura mija od środka przednią rurę ramy, a tłumik od zewnątrz tylny węzeł.
    obok = max(m(136), b.yso + b.luz + 0.6 * rp + 0.2)
    kat = math.atan2(obok - y0, m(wylot[1] - 194))
    g = lambda p: (p[0], wylot[1] - (wylot[1] - p[1]) / math.cos(kat))
    tp, tt, tk = (g(b.P('tlumik_' + n)) for n in ('przod', 'tyl', 'koniec'))
    a, c = b.p(*tp, y0), b.p(*tt, y0)
    kier = (c - a).normalize()
    czop = 0.6 * m(W.TLUMIK[0][1]) if m(W.TLUMIK[0][1]) < 1.5 else 0.72 * rp
    rura_ = [gieta(b, [g(p) for p in W.WYDECH], rp, y0, 80.0), Part.makeCylinder(czop, m(60), a - kier * m(4), kier)]
    bok = V(kier.z, 0, -kier.x)
    skala = (c - a).Length / W.TLUMIK[-1][0]
    profil = [a + kier * (m(3) + t * skala) + bok * m.detal(r, rp + 0.25) for t, r in W.TLUMIK]
    obwod = Part.Wire([Part.makeLine(a + kier * m(3), profil[0]), krzywa(profil), Part.makeLine(profil[-1], a + kier * (m(3) + W.TLUMIK[-1][0] * skala)),
                       Part.makeLine(a + kier * (m(3) + W.TLUMIK[-1][0] * skala), a + kier * m(3))])
    puszka = Part.Face(obwod).revolve(a, kier, 360)
    grub = 0.75 * max(m(W.TLUMIK[-1][1]), rp)
    ogon = plyt(b, [(tt[0] + 40, tt[1] - 14), (tt[0] + 40, tt[1] + 14), (tk[0], tk[1] + 56), (tk[0] + 26, tk[1]), (tk[0], tk[1] - 56)], y0 - grub, y0 + grub)
    gniazdo = [Part.makeCylinder(czop + b.luz, m(62) + b.luz, a - kier * m(4), kier), Part.makeSphere(1.06 * rp + b.luz, a)]
    obrot = lambda q: strona(b, q, 1, y0 - 0.6 * rp).rotated(b.p(wylot[0], wylot[1], y0), V(1, 0, 0), math.degrees(kat))
    return jedna(obrot(scal(rura_)).cut(obwiednia_silnika(b))), jedna(obrot(scal([puszka, ogon]).cut(gniazdo))), odchylony(kier, kat)


# ---------------------------------------------------------------- zestaw

def _dodaj_silnik(b, z):
    """Silnik ze skrzynią biegów; zwraca bryły, które omija osłona łańcucha."""
    m, g = b.m, b.P('gaznik')
    skrzynia_korbowa = karter(b)
    skrzynia = skrzynia_biegow(b, skrzynia_korbowa)
    krociec = Part.makeCylinder(krociec_gaznika(b) + b.luz, m(90), b.p(g[0] + 86, g[1]), V(1, 0, 0))
    nazwy = polowki(b, z, ('Karter lewy', 'Karter prawy'), skrzynia_korbowa, KOLORY['alu'], m(260))
    nazwy += polowki(b, z, ('Cylinder lewy', 'Cylinder prawy'), wytnij(cylinder(b), [skrzynia_korbowa, krociec]), KOLORY['czarny'], m(260))
    z.dodaj('Głowica', glowica(b), kolor=KOLORY['alu'], rozsun=tuple(os_cylindra(b) * m(45)))
    z.dodaj('Gaźnik', gaznik_poziomy(b, dol=66.0, plywak=0.0, filtr=52.0), kolor=KOLORY['alu'], rozsun=(m(110), 0, 0))
    nazwy += polowki(b, z, ('Skrzynia biegów lewa', 'Skrzynia biegów prawa'), skrzynia, KOLORY['czarny'], m(260))
    z.krok((*nazwy, 'Głowica', 'Gaźnik'), T('Silnik: sklej połowy skrzyni korbowej, cylindra i skrzyni biegów z akumulatorem. Postaw cylinder na skrzyni '
           'korbowej, na nim przyklej głowicę, z tyłu dosuń skrzynię biegów i wsuń króciec gaźnika w otwór cylindra.'))
    z.dodaj('Pokrywa napędu', pokrywa_napedu(b), kolor=KOLORY['alu'], rozsun=(0, -m(220), 0))
    z.krok(('Pokrywa napędu',), T('Dużą pokrywę napędu przyklej płaską stroną do lewego boku skrzyni korbowej i skrzyni biegów, wycięciem w dół.'))
    return skrzynia_korbowa, skrzynia


def _dodaj_boki_ramy(b, z, boki, przeszkody):
    m, tyl, lak = b.m, b.P('os_tylna'), KOLORY['lakier']
    y = _bok_oslony(b)
    oslona = plyt(b, W.OSLONA, y, max(y + 0.8, b.ysi - 0.03), m(30)).cut([wal(b, tyl, b.ro, 0, b.yso), *przeszkody])
    z.dodaj('Osłona łańcucha', jedna(oslona), kolor=lak, rozsun=(0, m(200), 0))
    para(z, ('Bok ramy lewy', 'Bok ramy prawy'), boki[0], lak, m(420), lewa=boki[1])
    for opis, os in (('oś koła tylnego', tyl), ('mocowanie silnika', b.P('srub_silnika')), ('mocowanie skrzyni biegów', b.P('srub_skrzyni'))):
        pret(b, z, opis, os, None, 'Bok ramy', (-b.yso, b.yso))
    z.krok(('Osłona łańcucha', 'Bok ramy lewy', 'Bok ramy prawy'), T('Boki ramy nałóż z obu stron na czopy grzbietu, z silnikiem i tylnym kołem w środku. '
           'Osłonę łańcucha wsuń po prawej między koło a ramę. Przełóż pręty osi koła, silnika i skrzyni biegów.'))


def _bok_oslony(b):
    """Płaszczyzna, od której zaczyna się osłona łańcucha: tuż obok opony."""
    return b.yo + b.luz + 0.05


def _dodaj_zbiornik(b, z, boki, przeszkody):
    m, lak = b.m, KOLORY['lakier']
    zbiornik = _zbiornik(b, [*przeszkody, *boki])
    pole, wyjecie = _pole(b, zbiornik)
    nazwy = polowki(b, z, ('Zbiornik lewy', 'Zbiornik prawy'), wytnij(zbiornik, [wyjecie, lustro(wyjecie)]), lak, m(260))
    para(z, ('Pole zbiornika lewe', 'Pole zbiornika prawe'), pole, KOLORY['pole'], m(420))
    para(z, ('Nakładka kolanowa lewa', 'Nakładka kolanowa prawa'), _nakladka(b, zbiornik), KOLORY['guma'], m(420))
    z.krok((*nazwy, 'Pole zbiornika lewe', 'Pole zbiornika prawe', 'Nakładka kolanowa lewa', 'Nakładka kolanowa prawa'),
           T('Połowy zbiornika sklej na rurze górnej. W wyjęcia po bokach wklej barwne pola, a za nimi przyklej gumowe nakładki kolanowe.'))
    return zbiornik


def _dodaj_siodla(b, z, boki, przeszkody):
    m, s, r = b.m, b.P('sprezyna_siodla'), b.m.detal(20, 1.1)
    y = max(b.yb, b.yf + r + 0.1)
    w_dol = V(0, 0, -m(60))
    sprezyna = _sprezyna(b, s, (s[0], 652), r, y)
    sprezyna = jedna(sprezyna.cut(slady(sprezyna, boki, w_dol)))
    siodlo = jedna(oblo(b, W.PRZEKROJE['siodlo']).cut([*przeszkody, *boki]))
    siodlo = najwieksza(siodlo.cut(obie(walek(b, s, (s[0], 652), r + b.luz, y))))
    para(z, ('Sprężyna siodła lewa', 'Sprężyna siodła prawa'), sprezyna, KOLORY['chrom'], 0.0, (0, 0, m(200)))
    z.krok(('Sprężyna siodła lewa', 'Sprężyna siodła prawa', *polowki(b, z, ('Siodło lewe', 'Siodło prawe'), siodlo, KOLORY['skora'], 0.0, (0, 0, m(320)))),
           T('Przyklej sprężyny do rur za silnikiem, sklej połowy siodła i połóż je na sprężynach, noskiem za zbiornikiem.'))
    siodelko = oblo(b, W.PRZEKROJE['siodelko'])
    siodelko = jedna(siodelko.cut(slady(siodelko, boki, w_dol, 15)))
    z.krok(polowki(b, z, ('Siodełko lewe', 'Siodełko prawe'), siodelko, KOLORY['skora'], 0.0, (0, 0, m(300))),
           T('Siodełko pasażera nałóż na cztery końce wsporników nad tylnym kołem.'))


def _dodaj_laczniki(b, z, grzbiet_luz, lacznik_gorny):
    """Łączniki widelca ze sprężyną między nimi, zakładane po kolei od dołu wzdłuż główki ramy."""
    m, lak = b.m, KOLORY['lakier']
    w_gore = lambda droga: tuple(W_GORE * m(droga))
    z.dodaj('Łącznik dolny', _lacznik(b, False, [grzbiet_luz]), kolor=lak, rozsun=(-m(200) * W_PRZOD[0], 0, m(200) * W_PRZOD[1]))
    z.krok(('Łącznik dolny',), T('Dolny łącznik widelca przyłóż od przodu pod główkę ramy.'))
    dolny, gorny = (wzdluz(_srodek_lacznika(b, q), W_PRZOD, 92) for q in (False, True))
    t = (b.tp / 2 + 0.05) / b.k
    sprezyna = _sprezyna(b, wzdluz(dolny, W_DOL, -t), wzdluz(gorny, W_DOL, t), m.detal(26, 1.5))
    z.dodaj('Sprężyna widelca', sprezyna, kolor=KOLORY['chrom'], rozsun=w_gore(130))
    z.dodaj('Łącznik górny', lacznik_gorny, kolor=lak, rozsun=w_gore(260))
    pret(b, z, 'sworzeń główki ramy', wzdluz(b.P('glowka_gora'), W_DOL, -0.5 * b.tp / b.k), wzdluz(b.P('glowka_dol'), W_DOL, (b.tp + 0.2) / b.k), 'Łącznik')
    z.krok(('Sprężyna widelca', 'Łącznik górny'), T('Postaw na nim sprężynę i przyklej, a z góry nałóż na główkę i sprężynę górny łącznik. '
           'Przez oba łączniki i główkę przełóż pręt sworznia.'))


def _dodaj_boki_widelca(b, z):
    prawy, lewy = _bok_widelca(b)
    para(z, ('Bok widelca lewy', 'Bok widelca prawy'), prawy, KOLORY['lakier'], b.m(360), lewa=lewy)
    osie = (('łącznik dolny widelca', _sworzen(b, False), 1.0), ('łącznik górny widelca', _sworzen(b, True), 1.0), ('oś koła przedniego', b.P('os_przednia'), 0.8))
    for opis, os, zapas in osie:
        pret(b, z, opis, os, None, 'Bok widelca', (-b.yl - zapas * b.rb, b.yl + zapas * b.rb))
    z.krok(('Bok widelca lewy', 'Bok widelca prawy'), T('Z boków nałóż boki widelca, z przednim kołem i błotnikiem między nimi, przełóż trzy pręty i przyklej błotnik.'))


def _dodaj_blotnik_przedni(b, z):
    """Błotnik musi trafić na koło przed widelcem, bo potem nie ma jak go wsunąć."""
    katy = b.M('katy_blotnika_przedniego')
    bryla = blotnik(b, b.P('os_przednia'), b.M('blotnik_przedni'), katy).cut(_tablica(b))
    z.krok(polowki(b, z, ('Błotnik przedni lewy', 'Błotnik przedni prawy'), bryla, KOLORY['lakier'], 0.0, od_kola(b, katy, 240)),
           T('Sklej połowy przedniego błotnika i nasuń go z góry na przednie koło. Przykleisz go dopiero do boków widelca.'))


def _dodaj_przod(b, z, lacznik_gorny, kierownica):
    """Tablica na błotniku, reflektor i kierownica."""
    m = b.m
    z.dodaj('Tablica przednia', _tablica(b), kolor=KOLORY['czarny'], rozsun=(-m(60), 0, m(260)))
    z.krok(('Tablica przednia',), T('Tablicę wklej z góry w szczelinę przedniego błotnika.'))
    z.dodaj('Reflektor', _reflektor(b, [lacznik_gorny]), kolor=KOLORY['lakier'], rozsun=(-m(260), 0, m(60)))
    z.dodaj('Kierownica', kierownica, kolor=KOLORY['chrom'], rozsun=(0, 0, m(240)))
    z.krok(('Reflektor', 'Kierownica'), T('Reflektor wsuń od przodu między boki widelca i przyklej uszami, a kierownicę połóż płaską stroną '
           'w uchwytach górnego łącznika.'))


def _dodaj_osprzet(b, z, boki):
    """Wydech, podstawka i podnóżki."""
    m, y, (wydech, tlumik, os) = b.m, b.yb / b.k, _wydech(b)
    # Od dołu, z przodu i z boku naraz: tylko tak kolanko mija przednią rurę ramy i błotnik.
    droga = V(-m(150), m(90), -m(200))
    z.dodaj('Wydech', wydech, kolor=KOLORY['chrom'], rozsun=tuple(droga))
    z.dodaj('Tłumik', tlumik, kolor=KOLORY['chrom'], rozsun=tuple(droga + os * m(140)))
    z.krok(('Wydech', 'Tłumik'), T('Wsuń czop rury wydechowej w tłumik. Kolanko podsuń od dołu przed ramą i przyklej czołem do króćca cylindra, tłumikiem wzdłuż koła po prawej.'))
    z.dodaj('Podstawka', podstawka_centralna(b, boki, y, y + 26), kolor=KOLORY['czarny'], rozsun=(0, 0, -m(160)))
    para(z, ('Podnóżek lewy', 'Podnóżek prawy'), podnozek_kierowcy(b), KOLORY['guma'], m(260), rodzaj='Podnóżek')
    z.krok(('Podstawka', 'Podnóżek lewy', 'Podnóżek prawy'), T('Podstawkę przyklej od dołu do rur ramy, a podnóżki wsuń w otwory boków.'))


def zbuduj(l, luz=0.15, os_mm=2.0):
    """Zestaw Sokoła 600 o długości l."""
    b, z = _Budowa(l / DLUGOSC, luz, os_mm), Zestaw()
    m, lak = b.m, KOLORY['lakier']
    dodaj_kolo(b, z, 'Koło tylne', b.P('os_tylna'), _bok_oslony(b) - luz - b.yr, False)
    dodaj_kolo(b, z, 'Koło przednie', b.P('os_przednia'), b.yl0 - luz - b.yr, False)
    _dodaj_blotnik_przedni(b, z)
    grzbiet_luz, boki, kierownica = _grzbiet(b, 0.02), _bok_ramy(b), _kierownica(b)
    lacznik_gorny = _lacznik(b, True, [grzbiet_luz, kierownica])
    blotnik_tylny = blotnik(b, b.P('os_tylna'), b.M('blotnik_tylny'), b.M('katy_blotnika_tylnego'), W.OGON_BLOTNIKA)
    z.krok(polowki(b, z, ('Grzbiet ramy lewy', 'Grzbiet ramy prawy'), _grzbiet(b), lak, m(150)), T('Sklej połowy grzbietu ramy z główką.'))
    silnik = _dodaj_silnik(b, z)
    _dodaj_boki_ramy(b, z, boki, silnik)
    z.krok(polowki(b, z, ('Błotnik tylny lewy', 'Błotnik tylny prawy'), blotnik_tylny, lak, 0.0, (m(260), 0, m(330))),
           T('Sklej połowy tylnego błotnika, wsuń go od tyłu między boki ramy i przyklej do ich wsporników.'))
    zbiornik = _dodaj_zbiornik(b, z, boki, [grzbiet_luz, lacznik_gorny])
    _dodaj_siodla(b, z, boki, [blotnik_tylny, zbiornik, grzbiet_luz])
    _dodaj_laczniki(b, z, grzbiet_luz, lacznik_gorny)
    _dodaj_boki_widelca(b, z)
    _dodaj_przod(b, z, lacznik_gorny, kierownica)
    _dodaj_osprzet(b, z, boki)
    return z
