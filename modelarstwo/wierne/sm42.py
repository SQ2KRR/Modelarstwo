"""Lokomotywa spalinowa SM42 (Fablok 6D), zwana Stonką. Wymaga FreeCAD.

Kształt pochodzi z tabeli sm42_wymiary.py. Przedziały, kabina, dach, szyby, pasy ostrzegawcze,
poręcze i reflektory są osobnymi częściami, więc każdą można wydrukować we właściwym kolorze.
"""
import Part

from ..bryly import V, plyta, pudlo, scal, walec, zaokraglij
from ..jezyk import T
from . import sm42_wymiary as W
from .tabor import KOLORY, Element, Lok, Miara, porecz, reflektor, wneka, zaluzja, zloz

__all__ = ['zbuduj', 'LOK']

DLUGOSC = W.KATALOG['długość']
LOK = Lok(DLUGOSC, W.SZEROKOSC_OSTOI, W.POMOST, 250.0, W.CZOPY, W.KATALOG['baza wózka'], W.KATALOG['koło'], W.ZBIORNIKI[0],
          tarcza=(620.0, 420.0), belka=W.BELKA, skrzynie=W.ZBIORNIKI[1:], odgarniacz=W.ODGARNIACZ,
          sprezyny=((-200.0, 270.0, 560.0), (200.0, 270.0, 560.0)))
ZIELONY, POMARANCZ, CZARNY, BIALY = (0.05, 0.50, 0.32), (0.95, 0.42, 0.06), (0.10, 0.11, 0.12), (0.88, 0.88, 0.86)
POD_OSTOJA = T('Nasuń od czoła na każdy przedział pomarańczowy pas ostrzegawczy i przyklej go w wycięciu. Postaw na ostoi oba przedziały '
              'i kabinę. Przedział długi i kabinę złapią później wkręty wózków, a krótki przyklej.')
PORECZE_OD = 100.0      # poniżej 1:100 poręcz najcieńsza do wydruku wygląda jak belka


# --- przedziały maszynowe -----------------------------------------------------

def _skrzynia(m, zakres, tyl):
    """Przedział o krawędziach zaokrąglonych wszędzie poza ścianą przy kabinie."""
    x0, x1, y, z1 = m(zakres[0]), m(zakres[1]), m(zakres[2]), m(zakres[3])
    czolo = x1 if tyl else x0
    bryla = pudlo(x0, -y, m(W.POMOST), x1 - x0, 2 * y, z1 - m(W.POMOST))

    def zewnetrzna(k):
        a, b = k.Vertexes[0].Point, k.Vertexes[-1].Point
        na_czole = abs(a.x - czolo) < 1e-6 and abs(b.x - czolo) < 1e-6
        na_gorze = abs(a.z - z1) < 1e-6 and abs(b.z - z1) < 1e-6
        pionowa = na_czole and abs(a.x - b.x) + abs(a.y - b.y) < 1e-6
        return pionowa or na_gorze and (na_czole or abs(a.y - b.y) < 1e-6)
    return zaokraglij(bryla, m(zakres[4]), zewnetrzna)


def _strzala(m, zakres, tyl, g):
    """Strzała ostrzegawcza na czole przedziału, wyciągnięta przez grubość pasa."""
    czolo, s = (m(zakres[1]), -1) if tyl else (m(zakres[0]), 1)
    (y0, z0), (_, dol), (_, gora), (y1, _) = W.STRZALA
    zarys = [(-y0, z0 + 5), (0, dol), (y0, z0 + 5), (y1, z0 + 5), (0, gora), (-y1, z0 + 5)]
    return plyta([V(czolo - s, m(y), m(z)) for y, z in zarys], V(s * (1 + g), 0, 0))


def _bez_skory(m, zakres, tyl, g):
    """Przedział pomniejszony o głębokość wycięcia na pas; od strony kabiny bez zmian."""
    d = g / m.k
    x0, x1, y, z, r = zakres
    return _skrzynia(m, (x0 if tyl else x0 + d, x1 - d if tyl else x1, y - d, z, max(20.0, r - d)), tyl)


def _forma_pasa(m, zakres, luz):
    return pudlo(m(zakres[0]) - 1, -m(zakres[2]) - 1, m(W.PAS[0]) - luz, m(zakres[1] - zakres[0]) + 2, 2 * m(zakres[2]) + 2,
                 m(W.PAS[1] - W.PAS[0]) + 2 * luz)


def _przedzial(m, zakres, tyl):
    """(przedział z wycięciem na pas, pas ostrzegawczy w kształcie litery U ze strzałą na czole)."""
    pelny, g, luz = _skrzynia(m, zakres, tyl), max(0.8, m(40)), 0.08
    pas = pelny.common(_forma_pasa(m, zakres, 0.0).fuse(_strzala(m, zakres, tyl, g))).cut(_bez_skory(m, zakres, tyl, g))
    # Luz wokół strzały z czterech przesunięć: odsuwanie ściany w jądrze bywa zawodne.
    strzala = _strzala(m, zakres, tyl, g + luz)
    luzna = [strzala.translated(V(0, a, b)) for a, b in ((luz, 0), (-luz, 0), (0, luz), (0, -luz))]
    wyciecie = scal([_forma_pasa(m, zakres, luz), *luzna]).cut(_bez_skory(m, zakres, tyl, g + luz))
    return pelny.cut(wyciecie), max(pas.Solids, key=lambda q: q.Volume)


def _linie_drzwi(m, zakres, xs, do):
    y, szer = m(zakres[2]), m.detal(25, 0.4)
    return [wneka(m, (sciana, yy), m(x), m(x) + szer, m(W.POMOST + 90), m(do)) for x in xs for sciana, yy in (('y-', -y), ('y+', y))]


def _na_wierzchu(krawedz, z, x_kabiny):
    """Krawędzie górnej ściany poza tą, która dotyka kabiny."""
    a, b = krawedz.Vertexes[0].Point, krawedz.Vertexes[-1].Point
    return min(a.z, b.z) > z - 1e-6 and min(a.x, b.x) < x_kabiny - 1e-6


def _przedzial_dlugi(m):
    bryla, pas = _przedzial(m, W.DLUGI, False)
    x0, x1, y, z1 = W.OBUDOWA_TLUMIKA
    dach = m(W.DLUGI[3])
    obudowa = pudlo(m(x0), -m(y), dach - m(120), m(x1 - x0), 2 * m(y), m(z1) - dach + m(120))
    obudowa = zaokraglij(obudowa, m(60), lambda k: _na_wierzchu(k, m(z1), m(x1)))
    xk, rk, zk = W.KOMIN
    xw, rw, zw = W.WENTYLATOR
    komin = walec(m.detal(rk, 0.8), m(zk - z1) + 0.5, m(xk), 0, m(z1) - 0.5, (0, 0, 1))
    wentylator = walec(m(rw), max(0.4, m(zw) - dach) + 0.3, m(xw), 0, dach - 0.3, (0, 0, 1))
    lampa = reflektor(m, m(W.DLUGI[0] - 90), 0, m(W.REFLEKTOR_GORNY[0]), W.REFLEKTOR[0], -1, 460)
    formy = _linie_drzwi(m, W.DLUGI, W.DRZWI_DLUGI, 2880)
    for a, b in W.ZALUZJE_DLUGI:
        formy += zaluzja(m, W.DLUGI[2], a, b, 1530, 2880)
    for a, b, c, d in W.KRATKI_DLUGI:
        formy += zaluzja(m, W.DLUGI[2], a, b, c, d)
    # Kabina zaczyna się dokładnie tam, gdzie kończy się przedział, więc zostawiamy włos na złożenie.
    formy.append(pudlo(m(W.DLUGI[1]) - 0.1, -m(1600), 0, 1, m(3200), m(4500)))
    return scal([bryla, obudowa, komin, wentylator, lampa]).cut(formy), pas


def _przedzial_krotki(m):
    bryla, pas = _przedzial(m, W.KROTKI, True)
    x, r, z = W.GWIZDAWKA
    gwizdawka = walec(m.detal(r, 0.6), m(z - W.KROTKI[3]) + 0.3, m(x), 0, m(W.KROTKI[3]) - 0.3, (0, 0, 1))
    lampa = reflektor(m, m(W.KROTKI[1] + 90), 0, m(W.REFLEKTOR_GORNY[1]), W.REFLEKTOR[0], 1, 460)
    formy = [q for a, b, c, d in W.KRATKI_KROTKI for q in zaluzja(m, W.KROTKI[2], a, b, c, d)]
    formy.append(pudlo(m(W.KROTKI[0]) - 1, -m(1600), 0, 1.1, m(3200), m(4500)))
    return scal([bryla, gwizdawka, lampa]).cut(formy), pas


# --- kabina ---------------------------------------------------------------------

def _luk_dachu(m, y, okap, wierzch, x):
    """Łuk dachu w przekroju poprzecznym jako krawędź."""
    return Part.Arc(V(x, y, okap), V(x, 0, wierzch), V(x, -y, okap)).toShape()


def _przekroj_kabiny(m, x, d=0.0, od=None, prosty=False):
    """Drut przekroju kabiny cofnięty o d; prosty = ściany pionowe na szerokość dachu (blok wkładany od góry)."""
    dol, gora = m(W.KABINA_DOL) - d, m(W.KABINA_GORA) - d
    z0, zp, zo, zd = m(W.POMOST) if od is None else od, m(W.PARAPET), m(W.OKAP) - 0.3 * d, m(W.DACH)
    if prosty:
        punkty = [V(x, -gora, zo), V(x, -gora, z0), V(x, gora, z0), V(x, gora, zo)]
    else:
        punkty = [V(x, -gora, zo), V(x, -dol, zp), V(x, -dol, z0), V(x, dol, z0), V(x, dol, zp), V(x, gora, zo)]
    boki = [Part.makeLine(a, b) for a, b in zip(punkty, punkty[1:])]
    return Part.Wire([*boki, _luk_dachu(m, gora, zo, zd, x)])


def _okna_kabiny(m):
    x0, x1 = (m(x) for x in W.KABINA)
    formy = [plyta([V(m(x), -m(1700), m(z)) for x, z in p], V(0, m(3400), 0), m(40)) for p in W.OKNA_BOKU]
    formy += [plyta([V(x0 - 1, s * m(y), m(z)) for y, z in W.OKNO_CZOLA], V(x1 - x0 + 2, 0, 0), m(30)) for s in (-1, 1)]
    return formy


def _kabina(m, t):
    """Kabina: pełna do parapetu, bo tam łapie ją wkręt wózka, a wyżej ściany z otworami okien."""
    x0, x1 = (m(x) for x in W.KABINA)
    bryla = Part.Face(_przekroj_kabiny(m, x0)).extrude(V(x1 - x0, 0, 0))
    wnetrze = Part.Face(_przekroj_kabiny(m, x0 + t, t, m(W.PARAPET) - m(40))).extrude(V(x1 - x0 - 2 * t, 0, 0))
    # Otwarta od góry: szyby wchodzą przed dachem.
    wnetrze = wnetrze.fuse(pudlo(x0 + t, -m(W.KABINA_GORA) + t, m(W.OKAP) - 1, x1 - x0 - 2 * t, 2 * (m(W.KABINA_GORA) - t), m(900)))
    y = m(W.KABINA_DOL)
    a, b, z0, z1 = (m(q) for q in W.DRZWI)
    s = m.detal(25, 0.4)
    formy = []
    for sciana, yy in (('y-', -y), ('y+', y)):
        formy += [wneka(m, (sciana, yy), a - s, a, z0, m(W.PARAPET)), wneka(m, (sciana, yy), b, b + s, z0, m(W.PARAPET))]
    formy += zaluzja(m, W.KABINA_DOL, *W.KRATKA_KABINY)
    for sciana, x in (('x-', x0), ('x+', x1)):
        for znak in (-1, 1):
            p = sorted(znak * m(q[0]) for q in W.OKIENKO_CZOLA)
            formy.append(wneka(m, (sciana, x), p[0], p[-1], m(W.OKIENKO_CZOLA[0][1]), m(W.OKIENKO_CZOLA[2][1])))
    r = m.detal(35, 0.7) / 2
    xa, xb, za, zb = (m(q) for q in W.UCHWYTY_DRZWI)
    uchwyty = [walec(r, zb - za, x, znak * (y + 0.2 * r), za, (0, 0, 1)) for x in (xa, xb) for znak in (-1, 1)]
    return scal([bryla.cut([wnetrze, *formy, *_okna_kabiny(m)]), *uchwyty])


def _szyby(m, t):
    """Czarny blok we wnętrzu kabiny; węższy przy parapecie, bo wchodzi od góry między pochylone ściany."""
    x0, x1 = (m(x) for x in W.KABINA)
    d = t + m.luz
    return Part.Face(_przekroj_kabiny(m, x0 + d, d, m(W.PARAPET) - m(40), True)).extrude(V(x1 - x0 - 2 * d, 0, 0))


def _dach(m):
    """Dach jako łukowa skorupa; daszek nad obudową tłumika i okapy są ścięte jak w oryginale."""
    t, wysun = m.detal(45, 0.8), m(70)
    y, okap, wierzch = m(W.KABINA_GORA), m(W.OKAP), m(W.DACH)
    x0, dl = m(8300), m(3000)
    # Dolny łuk o włos nad kabiną, górny współśrodkowy; okapy przedłużają łuk na boki.
    r = ((wierzch - okap) ** 2 + y ** 2) / (2 * (wierzch - okap))
    zs = wierzch - r
    pierscien = walec(r + 0.05 + t, dl, x0, 0, zs, (1, 0, 0)).cut(walec(r + 0.05, dl + 2, x0 - 1, 0, zs, (1, 0, 0)))
    bryla = pierscien.common(pudlo(x0, -y - wysun, zs, dl, 2 * (y + wysun), 2 * r))
    return bryla.common(plyta([V(m(x), -m(1700), m(z)) for x, z in W.DACH_Z_BOKU], V(0, m(3400), 0)))


# --- pomost ----------------------------------------------------------------------

def _porecze(m):
    """[(nazwa, rodzaj, poręcz, rozsunięcie)], otwory w pomoście."""
    if m.k < 1 / PORECZE_OD:
        return [], []
    czesci, otwory = [], []
    y = W.SZEROKOSC_OSTOI / 2 - 90
    for s, bok in ((-1, 'lewa'), (1, 'prawa')):
        for (punkty, slupki, srodek), nazwa in ((W.PORECZ_DLUGA, 'Poręcz długa'), (W.PORECZ_KROTKA, 'Poręcz krótka')):
            bryla, dziury = porecz(m, punkty, slupki, srodek, W.POMOST, s * y)
            czesci.append((f'{nazwa} {bok}', nazwa, bryla))
            otwory += dziury
    punkty, slupki, srodek = W.PORECZ_CZOLOWA
    for x, nazwa in ((W.PORECZ_CZOLOWA_X, 'Poręcz czołowa 1'), (DLUGOSC - W.PORECZ_CZOLOWA_X, 'Poręcz czołowa 2')):
        bryla, dziury = porecz(m, punkty, slupki, srodek, W.POMOST, x, True)
        czesci.append((nazwa, 'Poręcz czołowa', bryla))
        otwory += dziury
    return czesci, otwory


def _reflektory(m):
    """Cztery dolne reflektory na nóżkach wklejanych w pomost."""
    srednica, z, y = W.REFLEKTOR
    r = m.detal(srednica, 2.0) / 2
    os_z = max(m(z), m(W.POMOST) + r + 0.1)
    czesci, otwory = [], []
    for i, (lico, kierunek) in enumerate(((480.0, -1), (DLUGOSC - 480.0, 1))):
        for j, s in enumerate((-1, 1)):
            x = m(lico)
            noga = x - kierunek * max(m(260), 1.4)
            bryla = scal([reflektor(m, x, s * m(y), os_z, srednica, kierunek, 330),
                          walec(0.6, os_z - m(W.POMOST) + 1.0, noga, s * m(y), m(W.POMOST) - 1.0, (0, 0, 1))])
            czesci.append((f'Reflektor {2 * i + j + 1}', 'Reflektor', bryla))
            otwory.append(walec(0.7, 2.0, noga, s * m(y), m(W.POMOST) - 1.2, (0, 0, 1)))
    return czesci, otwory


def _drabinka(m):
    y = m(W.SZEROKOSC_OSTOI / 2)
    return [pudlo(m(a), s * y - 0.5 * m(300), m(c), m(b - a), m(300), m(d - c)) for a, b, c, d in W.DRABINKA for s in (-1, 1)]


def zbuduj(l, luz=0.15, toczny=False, kolo_mm=0.0, os_mm=2.0):
    """Zestaw SM42 o długości l ze zderzakami."""
    m = Miara(l / DLUGOSC, luz)
    t = m.detal(60, 1.0)
    h = m(W.POMOST)
    dlugi, pas_d = _przedzial_dlugi(m)
    krotki, pas_k = _przedzial_krotki(m)
    porecze, otwory_p = _porecze(m)
    reflektory, otwory_r = _reflektory(m)
    elementy = [
        Element('Przedział długi', dlugi, ZIELONY, (0, 0, 1.2 * h), POD_OSTOJA, na_wkret=True),
        Element('Pas przedziału długiego', pas_d, POMARANCZ, (-m(2600), 0, 1.2 * h), POD_OSTOJA),
        Element('Przedział krótki', krotki, ZIELONY, (0, 0, 1.2 * h), POD_OSTOJA),
        Element('Pas przedziału krótkiego', pas_k, POMARANCZ, (m(2600), 0, 1.2 * h), POD_OSTOJA),
        Element('Kabina', _kabina(m, t), ZIELONY, (0, 0, 1.8 * h), POD_OSTOJA, na_wkret=True),
        Element('Szyby', _szyby(m, t), CZARNY, (0, 0, 2.9 * h), T('Wsuń czarny blok szyb od góry w kabinę i przyklej na nim dach.')),
        Element('Dach', _dach(m), KOLORY['ostoja'], (0, 0, 3.9 * h), T('Wsuń czarny blok szyb od góry w kabinę i przyklej na nim dach.'))]
    opis = T('Wklej poręcze słupkami w otwory pomostu, a na końcach reflektory na nóżkach.')
    elementy += [Element(n, b, BIALY, (0, 0, 2.3 * h), opis, r) for n, r, b in porecze]
    elementy += [Element(n, b, ZIELONY, (0, 0, 0.8 * h), opis, r) for n, r, b in reflektory]
    return zloz(m, LOK, elementy, toczny, kolo_mm, os_mm, otwory_p + otwory_r + _drabinka(m))
