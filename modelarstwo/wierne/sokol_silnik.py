"""Silnik Sokoła 600: skrzynia korbowa, dolnozaworowy cylinder, głowica, skrzynia biegów i pokrywa napędu. Wymaga FreeCAD.

Cylinder i głowica mają obrys gruszki, bo zawory stoją z prawej strony obok cylindra. Opisuje się je
w układzie cylindra: u do przodu, y w prawo, h wzdłuż jego osi od wału korbowego.
"""
import math

import Part

from ..bryly import V, krzywa, plyta, scal, walec, zaokraglij
from . import sokol_wymiary as T
from .motocykl import jedna, na_osi_cylindra, odsun, plyt, styczne, wal

__all__ = ['karter', 'skrzynia_biegow', 'cylinder', 'glowica', 'obwiednia_silnika', 'pokrywa_napedu', 'os_cylindra']


def _polowa_szerokosci(b):
    """Wspólna dla skrzyni korbowej i biegów, bo pokrywa napędu leży na obu."""
    return min(b.m(68), b.ysi - 0.25)


def karter(b):
    """Skrzynia korbowa z pokrywą rozrządu po prawej, iskrownikiem i łapą do rur przednich."""
    P, m, c = b.P, b.m, b.P('wal_korbowy')
    yk, luz = _polowa_szerokosci(b), b.ysi - 2 * b.luz
    (ix, iz), ir = T.ISKROWNIK
    czesci = [plyt(b, T.KARTER, -yk, yk, m(12)), plyt(b, T.POKRYWA, -0.75 * yk, m(104), m(26)),
              wal(b, (ix, iz), m(ir), -m(56), m(56)), wal(b, (ix, iz), m(0.8 * ir), -m(66), m(64)), plyt(b, [(588, 370), (654, 390), (654, 452), (588, 452)], -m(40), m(40)),
              wal(b, (742, 262), m(34), m(104) - 0.1, m(113)), wal(b, (668, 398), m(26), m(104) - 0.1, m(112))]
    s = P('srub_silnika')
    czesci += [plyt(b, [(c[0] + 60, c[1] - 26), (s[0], s[1] - 16), (s[0], s[1] + 16), (c[0] + 60, c[1] + 26)], -yk, yk),
               wal(b, s, max(m(16), b.ro + 0.7), -luz, luz)]
    return jedna(scal(czesci).cut([wal(b, s, b.ro, -2 * luz, 2 * luz), _nad_kolnierzem(b)]))


def _nad_kolnierzem(b):
    """Prostopadłościan nad płaszczyzną podziału: skrzynia korbowa kończy się tam, gdzie staje cylinder."""
    return na_osi_cylindra(b, _plaster(b, ((-66, -100), (110, -100), (110, 100), (-66, 100)), b.M('zebra')[2], b.m(260), gladki=False))


def skrzynia_biegow(b, karter_):
    """Skrzynia biegów z pokrywą sprzęgła, akumulatorem na wierzchu i skrzynką za nim."""
    m, c, s = b.m, b.P('skrzynia_biegow'), b.P('srub_skrzyni')
    yk, luz = _polowa_szerokosci(b), b.ysi - 2 * b.luz
    x0, x1, wierzch = T.AKUMULATOR
    u0, u1, z0, z1 = T.SKRZYNKA
    prostokat = lambda a, d, e, f: [(a, e), (d, e), (d, f), (a, f)]
    czesci = [wal(b, c, m(90), -yk, yk), plyt(b, [(530, 236), (660, 250), (660, 330), (530, 372)], -0.7 * yk, 0.7 * yk),
              Part.makeCone(m(66), m(50), m(26), b.p(c[0], c[1], yk - 0.1), V(0, 1, 0)),
              plyt(b, prostokat(x0, x1, 330, wierzch - 8), -m(56), m(56), m(8)), plyt(b, prostokat(x0 - 6, x1 + 6, wierzch - 20, wierzch), -m(60), m(60)),
              plyt(b, prostokat(u0, u1, z0, z1), -m(40), m(40), m(6)), plyt(b, prostokat(u1 - 10, x0 + 10, z0 + 10, z1 - 30), -m(30), m(30)),
              wal(b, s, max(m(16), b.ro + 0.7), -luz, luz), plyt(b, styczne(c, 60, s, max(15.0, (b.ro + 0.6) / b.k)), -0.6 * yk, 0.6 * yk)]
    return jedna(scal(czesci).cut([wal(b, s, b.ro, -2 * luz, 2 * luz), karter_]))


# ---------------------------------------------------------------- cylinder i głowica

def os_cylindra(b):
    """Kierunek osi cylindra w układzie modelu, od wału w górę."""
    kat = math.radians(b.M('pochylenie_cylindra'))
    return V(-math.sin(kat), 0, math.cos(kat))


def _plaster(b, zarys, h, grubosc, gladki=True):
    """Płyta o zarysie [(u, y)] na wysokości h; grubość już w milimetrach modelu."""
    m, c = b.m, b.P('wal_korbowy')
    rogi = [V(m(b.xt - c[0] - u), m(y), m(c[1] + h)) for u, y in zarys]
    if not gladki:
        return plyta(rogi, V(0, 0, grubosc))
    # Łuki zamiast splajnu: ściany są walcami, a na nich działania na bryłach trwają sekundy zamiast pół minuty.
    luki = [Part.Arc(rogi[i], rogi[i + 1], rogi[(i + 2) % len(rogi)]).toShape() for i in range(0, len(rogi), 2)]
    return Part.Face(Part.Wire(luki)).extrude(V(0, 0, grubosc))


def _zwezenie(h):
    """Jaką część pełnego obrysu ma żebro na wysokości h: (z przodu, z tyłu, z boków)."""
    for (h0, *a), (h1, *c) in zip(T.ZWEZENIE, T.ZWEZENIE[1:]):
        if h <= h1:
            t = (max(h, h0) - h0) / (h1 - h0)
            return tuple(p + t * (q - p) for p, q in zip(a, c))
    return T.ZWEZENIE[-1][1:]


def _beczka(h, n=20):
    przod, tyl, bok = _zwezenie(h)
    for i in range(n):
        u, y = 85 * math.cos(math.tau * i / n), 86 * math.sin(math.tau * i / n)
        yield u * (przod if u > 0 else tyl), y * bok


def _gruszka(h, skala=1.0):
    przod, tyl, bok = _zwezenie(h)
    return [(skala * u * (przod if u > 0 else tyl), skala * y * (bok if y < 0 else 1.0)) for u, y in T.GRUSZKA]


def _komora(o=0.0):
    """Zarys komory zaworów, powiększony o wystające żebra."""
    a, d, y, _ = T.KOMORA_ZAWOROW
    return ((a - o, 0), (d + o, 0), (d + o, y + o), (a - o, y + o))


def _zebra(b):
    """(wysokości spodów żeber od góry, grubość żebra w mm modelu)."""
    _, _, od, do = b.M('zebra')
    zebro = b.m.detal(5, 0.45)
    skok = max(b.m(12.5), zebro + 0.65) / b.k
    # Odliczamy od góry: najwyższe żebro musi leżeć równo z płaszczyzną głowicy.
    return [do - zebro / b.k - i * skok for i in range(int((do - od - zebro / b.k) / skok))], zebro


def _krociec_wydechu(b):
    """Króciec z boku komory zaworów, zwrócony do przodu."""
    m, c, (y, h, u) = b.m, b.P('wal_korbowy'), T.KROCIEC_WYDECHU
    spody, zebro = _zebra(b)
    plaszczyzny = [m(q) + d for q in spody for d in (0.0, zebro)]
    r = m.detal(b.M('rura_wydechowa') + 5, 1.5)
    # Walec styczny do żebra rozszczelnia siatkę, więc promień rośnie, aż minie płaszczyzny żeber.
    while any(abs(m(h) + s * r - p) < 0.05 for p in plaszczyzny for s in (-1, 1)):
        r += 0.03
    return Part.makeCylinder(r, m(u - 20), V(m(b.xt - c[0] - 20), m(y), m(c[1] + h)), V(-1, 0, 0))


def cylinder(b):
    """Żeliwny cylinder z komorą zaworów po prawej. Żebra stoją w druku pionowo, bo część dzieli się wzdłuż."""
    m, (_, _, od, do), granica = b.m, b.M('zebra'), T.KOMORA_ZAWOROW[3]
    spody, zebro = _zebra(b)
    czesci = [_plaster(b, [(0.62 * u, 0.62 * y) for u, y in _beczka(do)], od, m(do - od)), _plaster(b, _komora(-7), od, m(granica - od) + 0.1, False),
              _plaster(b, _gruszka(do, 0.8), granica, m(do - granica)), _plaster(b, ((-60, -62), (62, -62), (62, 95), (-60, 95)), od, m.detal(12, 0.9), False),
              _krociec_wydechu(b)]
    for h in spody:
        if h > granica:
            czesci.append(_plaster(b, _gruszka(h), h, zebro))
        else:
            czesci += [_plaster(b, tuple(_beczka(h)), h, zebro), _plaster(b, _komora(), h, zebro, False)]
    return na_osi_cylindra(b, scal(czesci))


def glowica(b):
    """Płaska głowica z niskimi żebrami równoległymi do obrysu i świecą; drukuje się w całości, uszczelką na stole."""
    m, do = b.m, b.M('zebra')[3]
    plaska, zebro = m.detal(12, 0.9), m.detal(4.5, 0.5)
    obrys, odstep = _gruszka(do), max(15.0, 1.5 / b.k)
    h, czesci = do + plaska / b.k, [_plaster(b, _gruszka(do), do, plaska)]
    for i in range(int(66 / odstep)):
        a, wys = 3 + i * odstep, m(b.M('glowica') - h) * math.sin(math.radians(35 + 55 * i * odstep / 60))
        zewn, wewn = (_plaster(b, odsun(obrys, -q), h - 0.05 / b.k, wys + 0.05) for q in (a, a + zebro / b.k))
        czesci.append(zewn.cut(wewn))
    c = b.P('wal_korbowy')
    czesci.append(walec(m.detal(10, 0.7), plaska + m(36), m(b.xt - c[0] - 8), 0, m(c[1] + do), (0, 0, 1)))
    return na_osi_cylindra(b, scal(czesci))


def obwiednia_silnika(b):
    """Pełne bryły cylindra z głowicą, bez rowków między żebrami; nimi przycina się części, które do cylindra przylegają."""
    m, (_, _, od, do), granica, (y, h, u) = b.m, b.M('zebra'), T.KOMORA_ZAWOROW[3], T.KROCIEC_WYDECHU
    # Rura wydechowa styka się z króćcem płaskim czołem, więc można ją dosunąć pod kątem.
    czolo = ((20, y - 60), (u, y - 60), (u, y + 60), (20, y + 60))
    bryly = [_plaster(b, tuple(_beczka(granica)), od, m(granica - od)), _plaster(b, _komora(), od, m(granica - od), False),
             _plaster(b, czolo, h - 50, m(100), False), _plaster(b, _gruszka(do), granica - 14, m(b.M('glowica') + 14 - granica))]
    return [na_osi_cylindra(b, q) for q in bryly]


# ---------------------------------------------------------------- pokrywa napędu

def pokrywa_napedu(b):
    """Duża jajowata pokrywa po lewej: pod nią są koniec wału, łańcuch i sprzęgło. Płaską stroną leży na stole."""
    m, y0, (lico, dekiel) = b.m, -_polowa_szerokosci(b), T.POKRYWA_NAPEDU_Y
    kontur = Part.Wire(krzywa([b.p(x, z, y0) for x, z in T.POKRYWA_NAPEDU], zamknieta=True))
    skorupa = Part.Face(kontur).extrude(V(0, -m(lico) - y0, 0))
    skorupa = zaokraglij(skorupa, min(m(26), 0.8 * (m(lico) + y0)), lambda e: abs(e.CenterOfMass.y + m(lico)) < 1e-3)
    (x, z), r = T.DEKIEL_SPRZEGLA
    czesci = [skorupa, wal(b, (x, z), m(r), -m(dekiel), y0), wal(b, b.P('wal_korbowy'), m(27), -m(lico + 5), y0),
              Part.makeCone(m(0.78 * r), m(0.55 * r), m(7), b.p(x, z, -m(dekiel) + 0.02), V(0, -1, 0))]
    return jedna(scal(czesci).cut(_miejsce_na_rame(b)))


def _miejsce_na_rame(b):
    """Wycięcia na wspornik podnóżka i ucho ramy: bok ramy nakłada się później wprost z boku."""
    m, (px, pz), szeroko = b.m, b.P('podnozek'), 400.0
    r = max(m(24), 1.9) + b.luz
    ucho = max(1.7 * b.rb, b.ro + 0.8) + b.luz
    return [wal(b, (px, pz), r, -m(szeroko), 0), plyt(b, [(px - r / b.k, 120), (px + r / b.k, 120), (px + r / b.k, pz), (px - r / b.k, pz)], -m(szeroko), 0),
            wal(b, b.P('srub_skrzyni'), ucho, -m(szeroko), 0)]
