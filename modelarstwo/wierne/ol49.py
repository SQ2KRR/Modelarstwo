"""Parowóz Ol49 z tendrem 25D49. Wymaga FreeCAD.

Układ: lico przednich zderzaków w x = 0, główka szyny w z = 0. Parowóz ma sztywną ostoję
między kołami, a koła siedzą na końcach osi z pręta. Kocioł z budką ma płaski spód na
wysokości pomostu, więc drukuje się bez podpór. Tender jest zwykłym pojazdem na dwóch
wózkach z tabor.py i wisi na dyszlu wsuniętym w ostoję parowozu.

Model wystawowy: wiązary są przyklejone do kół, więc koła się nie obracają.
"""
import math

import FreeCAD as App
import Part

from ..bryly import V, plyta, pudlo, scal, walec
from ..ciecie import dodaj_kolki
from ..laczenie import polacz_kolkami
from ..samochod import WKRET
from ..uklad import PRETY
from ..zestaw import Kupne, Zestaw, liczba
from . import tabor
from .jednoslad import rura
from .tabor import KOLORY, Lok, Miara, Podwozie
from ..jezyk import T

__all__ = ['zbuduj', 'DLUGOSC']

DLUGOSC, SZEROKOSC, WYSOKOSC = 20675.0, 3000.0, 4548.0
PAROWOZ = 12840.0                   # długość samego parowozu
# Osie parowozu: toczna, trzy wiązane, toczna. Skrajne są od siebie o 10 250 mm.
OSIE_TOCZNE, OSIE_WIAZANE = (1750.0, 12000.0), (4450.0, 6450.0, 8450.0)
KOLO_TOCZNE, KOLO_WIAZANE = 850.0, 1750.0
KORBA = 315.0                       # promień korby: połowa skoku tłoka 630 mm
POMOST, GRUBOSC_POMOSTU = 2050.0, 80.0
OS_KOTLA, R_KOTLA = 3000.0, 860.0
CYLINDER = (2500.0, 3400.0, 1050.0, 330.0)      # od, do, odległość od osi parowozu, promień
BUDKA = (10100.0, 12740.0)
DYSZEL = (12340.0, 1120.0, 120.0, 180.0)        # początek, spód, wysokość, półszerokość
SWORZEN = 12470.0
FARTUCH = 1420.0                    # tu pochyły przód pomostu dochodzi do jego pełnej wysokości
# Zderzaki parowozu jak w pozostałych lokomotywach.
P = Lok(PAROWOZ, 2900.0, POMOST, GRUBOSC_POMOSTU, (), 0.0, KOLO_WIAZANE, (0.0, 0.0, 0.0, 0.0))
# Tender w układzie własnym, przesunięty o długość parowozu; osie skrajne 5280 mm. Wózki stoją tak,
# żeby ich ostojnice mieściły się przed tylną czołownicą także w skali N, gdzie jest ona grubsza.
TENDER = Lok(DLUGOSC - PAROWOZ, 2900.0, 1350.0, 250.0, (1830.0, 5410.0), 1700.0, 1000.0, (3300.0, 3940.0, 800.0, 650.0))
KOLOR_KOTLA, KOLOR_WIAZARA = (0.10, 0.11, 0.12), (0.70, 0.71, 0.73)


def _kola(m, srednica, os):
    """Wymiary koła drukowanego: obrzeże od środka toru, bieżnia na zewnątrz."""
    r = m(srednica) / 2
    return Podwozie(r, m(1435), 0.0, 0.0, os, None, m.detal(30, 0.7), m.detal(105, 1.6), max(0.4, min(0.09 * r, 0.8)))


def _polowa_ostoi(p):
    """Ostoja wypełnia odstęp między kołami, więc sama trzyma je w rozstawie toru."""
    return p.tor / 2 - p.obrzeze - 0.15


# --- ostoja parowozu ------------------------------------------------------------

def _cylindry(m):
    """Cylindry z komorami suwaków i blok, który łączy je z ostoją."""
    od, do, y, r = CYLINDER
    bryly = [pudlo(m(od + 80), -m(y), m(700), m(do - od - 160), 2 * m(y), m(600))]
    for s in (-1, 1):
        bryly.append(walec(m(r), m(do - od), m(od), s * m(y), m(900), (1, 0, 0)))
        bryly.append(pudlo(m(od + 50), s * m(y) - m(250), m(1100), m(do - od - 100), m(500), m(POMOST - 1100) - 0.02))
    return bryly


def _czolo(m):
    """(niska czołownica z pochyłym fartuchem do pomostu, otwory na trzony zderzaków)."""
    x = m(P.zderzak)
    belka = pudlo(x, -m(1450), m(850), max(2.6, m(200)), m(2900), m(500))
    fartuch = plyta([V(m(a), -m(1450), m(z)) for a, z in ((720, 1350), (860, 1350), (FARTUCH, POMOST), (FARTUCH - 140, POMOST))],
                    V(0, m(2900), 0))
    otwory = [walec(m.detal(140, 1.6) / 2 + 0.1, 2.3, x - 0.1, s * m(P.rozstaw_zderzakow) / 2, m(P.os_zderzakow), (1, 0, 0))
              for s in (-1, 1)]
    return [belka, fartuch], otwory


def _nad_fartuchem(m):
    """Wszystko, co wystawałoby ponad pochyły przód pomostu."""
    return plyta([V(m(a), -m(1500), m(z)) for a, z in ((500, 1350 + 2), (FARTUCH - 140, POMOST + 2), (500, POMOST + 400))],
                 V(0, m(3000), 0))


def _ostoja(m, pn, pt, os):
    """Belki ostoi jako jedna skrzynia, pomost, czołownica i cylindry; drukowana pomostem do stołu."""
    y = _polowa_ostoi(pn)
    # Wierzch pomostu jest stały, bo stoi na nim kocioł; pogrubienie w małej skali idzie w dół.
    grubosc = m.detal(GRUBOSC_POMOSTU, 0.8)
    spod_pomostu = m(POMOST) - grubosc
    czolo, otwory = _czolo(m)
    od = FARTUCH - 140
    bryly = [pudlo(m(od), -m(1450), spod_pomostu, m(BUDKA[1] - od), m(2900), grubosc),
             pudlo(m(P.zderzak), -y, m(760), m(12600 - P.zderzak), 2 * y, spod_pomostu - m(760) + 0.01), *czolo, *_cylindry(m)]
    # Osie toczne leżą niżej niż spód ostoi, stąd maźnice schodzące do nich.
    bryly += [pudlo(m(x - 260), -y, m(240), m(520), 2 * y, m(540)) for x in OSIE_TOCZNE]
    osie = [walec(os / 2 + m.luz + 0.1, 2 * y + 2, m(x), -y - 1, p.r) for xs, p in ((OSIE_WIAZANE, pn), (OSIE_TOCZNE, pt)) for x in xs]
    return scal(bryly).cut([_nad_fartuchem(m)] + otwory + osie + [_szczelina_dyszla(m), _otwor_sworznia(m, os)])


def _szczelina_dyszla(m):
    x, z, h, y = DYSZEL
    return pudlo(m(x) - 0.5, -m(y) - 0.3, m(z) - 0.3, m(PAROWOZ - x) + 2, 2 * m(y) + 0.6, m(h) + 0.6)


def _otwor_sworznia(m, os, luz=0.0):
    return walec(os / 2 + luz, m(DYSZEL[1] + DYSZEL[2] + 250 - 760), m(SWORZEN), 0, m(760), (0, 0, 1))


# --- kocioł z budką ---------------------------------------------------------------

def _wzdluz(m, r, od, do, z=OS_KOTLA):
    return walec(m(r), m(do - od), m(od), 0, m(z), (1, 0, 0))


def _odchylnica(m, strona):
    """Blacha odchylająca dym obok dymnicy: stoi na płycie pod dymnicą."""
    grubosc = m.detal(40, 0.6)
    zarys = [(FARTUCH - 100, POMOST), (3100, POMOST), (3100, 4000), (1800, 4000), (FARTUCH - 100, 3450)]
    y = strona * m(1300) - (grubosc if strona > 0 else 0)
    return plyta([V(m(x), y, m(z)) for x, z in zarys], V(0, grubosc, 0))


def _budka(m):
    """Budka maszynisty jako pełna bryła z wgłębionymi oknami i łukowym dachem."""
    od, do = BUDKA
    sciany = pudlo(m(od), -m(1500), m(POMOST), m(do - od), m(3000), m(3900 - POMOST))
    promien = 2600.0
    dach = walec(m(promien), m(do - od + 260), m(od - 60), 0, m(4250 - promien), (1, 0, 0)).common(
        pudlo(m(od - 60), -m(1500), m(3850), m(do - od + 260), m(3000), m(500)))
    g = m.rowek
    okna = [pudlo(m(od + 550), s * m(1500) - (g if s > 0 else 1), m(2950), m(900), g + 1, m(600)) for s in (-1, 1)]
    okna += [pudlo(m(od) - 1, s * m(1210) - m(190), m(3050), g + 1, m(380), m(520)) for s in (-1, 1)]
    return sciany.fuse(dach).cut(okna)


def _kociol(m):
    """Dymnica, walczak, stojak, budka i osprzęt na wspólnej płycie o płaskim spodzie."""
    plyta_dymnicy = pudlo(m(FARTUCH - 120), -m(1300), m(POMOST), m(3300 - FARTUCH + 120), m(2600), m.detal(80, 0.8))
    # Wypełnienie pod kotłem sięga do miejsca, gdzie jego bok ma 45°: wyżej ścianka drukuje się sama.
    wypelnienie = pudlo(m(FARTUCH - 120), -m(620), m(POMOST), m(BUDKA[0] - FARTUCH + 120), m(1240), m(OS_KOTLA - POMOST))
    dymnica = [_wzdluz(m, 900, 1250, 3250), _wzdluz(m, 760, 1180, 1250.5), _wzdluz(m, 130, 1110, 1180.5)]
    stojak = [pudlo(m(8300), -m(930), m(POMOST), m(BUDKA[0] - 8300 + 5), m(1860), m(OS_KOTLA - POMOST)),
              _wzdluz(m, 930, 8300, BUDKA[0] + 5)]
    komin = [walec(m(260), m(WYSOKOSC - 3800 - 80), m(2250), 0, m(3800), (0, 0, 1)),
             walec(m(310), m(80), m(2250), 0, m(WYSOKOSC - 80), (0, 0, 1))]
    oslona = rura(m, (4700, 3990), (6300, 3990), m(340))
    bryly = [plyta_dymnicy, wypelnienie, *dymnica, _wzdluz(m, R_KOTLA, 3250, 8300), *stojak, *komin, oslona,
             _odchylnica(m, -1), _odchylnica(m, 1)]
    return scal(bryly).fuse(_budka(m))


# --- koła i wiązary -----------------------------------------------------------------

def _okna_miedzy_szprychami(p, y0, grubosc):
    """Wycięcia między szprychami: tyle szprych, ile da się wydrukować, najwyżej 14 (oryginał ma ich więcej)."""
    od, do = 0.34 * p.r, 0.80 * p.r
    szprycha = max(0.9, 0.07 * p.r)
    ile = next((n for n in (14, 12, 10, 8) if 2 * math.pi * od / n - szprycha >= 1.0), 0)
    if not ile:
        return []
    okna = []
    for i in range(ile):
        # Szprycha pod czopem korbowym wypada w kącie -90°, więc okna są przesunięte o pół podziałki.
        srodek = -math.pi / 2 + (i + 0.5) * 2 * math.pi / ile
        punkty = []
        for r, znak in ((od, -1), (do, -1), (do, 1), (od, 1)):
            kat = srodek + znak * (math.pi / ile - math.asin(szprycha / 2 / r))
            punkty.append(V(r * math.cos(kat), y0, r * math.sin(kat)))
        okna.append(plyta(punkty, V(0, grubosc, 0)))
    return okna


def _kolo_wiazane(m, p, strona):
    """Koło ze szprychami i czopem korbowym w dolnym położeniu; środek zestawu w y = 0, oś w z = 0."""
    bryla = tabor.kolo(p, m.luz, strona)
    lico = strona * (p.tor / 2 + p.bieznia)
    okna = _okna_miedzy_szprychami(p, min(lico, strona * (p.tor / 2 - p.obrzeze)) - 1, p.obrzeze + p.bieznia + 2)
    czop = walec(_r_czopa(m), _grubosc_wiazara(m) + 0.01, 0, lico - strona * 0.01, -m(KORBA), (0, strona, 0))
    return (bryla.cut(okna) if okna else bryla).fuse(czop)


def _r_czopa(m):
    return m.detal(140, 1.4) / 2


def _grubosc_wiazara(m):
    return m.detal(60, 0.8)


def _wiazar(m, pn, strona):
    """Wiązar, korbowód, krzyżulec i prowadnica jako jedna płaska część przyklejana na czopy kół."""
    y0, grubosc = strona * (pn.tor / 2 + pn.bieznia), strona * _grubosc_wiazara(m)
    z_czopa, wys = KOLO_WIAZANE / 2 - KORBA, 190.0
    c1, c2, c3 = OSIE_WIAZANE
    x_krzyzulca, z_tloka = CYLINDER[1] + 500, 900.0
    prety = [[(c1 - 150, z_czopa - wys / 2), (c3 + 150, z_czopa - wys / 2), (c3 + 150, z_czopa + wys / 2), (c1 - 150, z_czopa + wys / 2)],
             [(c2 - 130, z_czopa + 30), (c2 + 130, z_czopa + 130), (x_krzyzulca + 60, z_tloka + 95), (x_krzyzulca - 60, z_tloka - 95)],
             [(CYLINDER[1] + 15, z_tloka - 60), (x_krzyzulca + 150, z_tloka - 120), (x_krzyzulca + 150, z_tloka + 120), (CYLINDER[1] + 15, z_tloka + 60)],
             [(CYLINDER[1] + 15, z_tloka + 150), (c1 + 250, z_tloka + 150), (c1 + 250, z_tloka + 240), (CYLINDER[1] + 15, z_tloka + 240)],
             [(x_krzyzulca - 80, z_tloka + 60), (x_krzyzulca + 80, z_tloka + 60), (x_krzyzulca + 80, z_tloka + 200), (x_krzyzulca - 80, z_tloka + 200)]]
    # Ucha wokół czopów: w małej skali otwór jest szerszy niż sam pręt wiązara i przeciąłby go na kawałki.
    ucha = [walec(_r_czopa(m) + m.luz + 0.6, abs(grubosc), m(x), y0, m(z_czopa), (0, strona, 0)) for x in OSIE_WIAZANE]
    bryla = scal([plyta([V(m(x), y0, m(z)) for x, z in p], V(0, grubosc, 0)) for p in prety] + ucha)
    otwory = [walec(_r_czopa(m) + m.luz, abs(grubosc) + 2, m(x), y0 - strona, m(z_czopa), (0, strona, 0)) for x in OSIE_WIAZANE]
    return bryla.cut(otwory)


def _dodaj_os(zestaw, m, p, x, nazwy, rodzaj, bryla_kola):
    """Dwa koła na końcach jednego pręta przechodzącego przez ostoję."""
    for strona, nazwa in zip((-1, 1), nazwy):
        kolo = bryla_kola(m, p, strona)
        kolo.translate(V(m(x), 0, p.r))
        zestaw.dodaj(nazwa, kolo, rodzaj=rodzaj, kolor=KOLORY['kolo'], rozsun=(0, strona * m(900), 0))
    dlugosc = int(2 * (p.tor / 2 + p.bieznia))
    zestaw.kupne.append(Kupne(f'Pręt Ø{liczba(p.os)} mm, odcinek {dlugosc} mm', 1, T('oś kół parowozu'),
                              walec(p.os / 2, dlugosc, m(x), -dlugosc / 2, p.r), (0, 0, -m(1500)), nazwy[0]))


def _dodaj_parowoz(zestaw, m, os):
    pn, pt = _kola(m, KOLO_WIAZANE, os), _kola(m, KOLO_TOCZNE, os)
    ostoja, kociol, kolki, srednica = polacz_kolkami(_ostoja(m, pn, pt, os), _kociol(m), 2, m(POMOST), 4.0, m.luz)
    zestaw.dodaj('Ostoja parowozu', ostoja, kolor=KOLORY['ostoja'])
    zderzaki = []
    for i, s in enumerate((-1, 1)):
        zderzaki.append(f'Zderzak {i + 1}')
        zestaw.dodaj(zderzaki[-1], tabor.zderzak(m, P, m(P.zderzak), s * m(P.rozstaw_zderzakow) / 2, -1), rodzaj='Zderzak',
                     kolor=KOLORY['ostoja'], rozsun=(-1.5 * m(P.zderzak), 0, 0))
    zestaw.krok(['Ostoja parowozu', *zderzaki], T('Wklej dwa zderzaki trzonami w otwory czołownicy parowozu.'))
    kola = []
    for i, x in enumerate(OSIE_WIAZANE):
        nazwy = [f'Koło wiązane {2 * i + 1}', f'Koło wiązane {2 * i + 2}']
        # Lewe i prawe koło to ta sama część obrócona o pół obrotu wokół pionu, stąd jeden plik do druku.
        _dodaj_os(zestaw, m, pn, x, nazwy, 'Koło wiązane', _kolo_wiazane)
        kola += nazwy
    for i, x in enumerate(OSIE_TOCZNE):
        nazwy = [f'Koło toczne {2 * i + 1}', f'Koło toczne {2 * i + 2}']
        _dodaj_os(zestaw, m, pt, x, nazwy, 'Koło toczne', lambda m_, p, strona: tabor.kolo(p, m_.luz, strona))
        kola += nazwy
    zestaw.krok(['Ostoja parowozu', *kola],
                T('Przełóż pręty osi przez ostoję i wklej koła na ich końce, obrzeżami do ostoi. Wszystkie koła wiązane '
                'ustaw czopem korbowym w dół; mniejsze koła toczne idą na pierwszą i ostatnią oś.'))
    nazwy_kolkow = dodaj_kolki(zestaw, [(k, srednica) for k in kolki], (0, 0, 0.5 * m(WYSOKOSC)))
    zestaw.dodaj('Kocioł', kociol, kolor=KOLOR_KOTLA, rozsun=(0, 0, m(WYSOKOSC)))
    zestaw.krok(('Ostoja parowozu', *nazwy_kolkow, 'Kocioł'), T('Wklej kołki w pomost i posadź na nich kocioł z budką, dymnicą nad cylindrami.'))
    for strona, bok in ((-1, 'lewy'), (1, 'prawy')):
        # Płaska część o stałej grubości: lewa i prawa różnią się tylko położeniem.
        zestaw.dodaj(f'Wiązar {bok}', _wiazar(m, pn, strona), rodzaj='Wiązar', kolor=KOLOR_WIAZARA, rozsun=(0, strona * m(1500), 0))
    zestaw.krok((*kola[:6], 'Wiązar lewy', 'Wiązar prawy'),
                T('Nałóż wiązary na czopy korbowe trzech kół po każdej stronie, prowadnicą przy cylindrze, i przyklej. '
                'Od tej chwili koła wiązane się nie obracają.'))


# --- tender ---------------------------------------------------------------------------

def _skrzynia_tendra(m):
    """Skrzynia wodna z nadstawką węglową i usypanym węglem; w układzie własnym tendra."""
    t = TENDER
    od, do = t.zderzak + 80, t.dlugosc - t.zderzak - 80
    skrzynia = pudlo(m(od), -m(1450), m(t.pomost), m(do - od), m(2900), m(3300 - t.pomost))
    skrzynia = skrzynia.makeFillet(m(140), [e for e in skrzynia.Edges if abs(e.BoundBox.ZMin - m(3300)) < 1e-6
                                            and e.BoundBox.XLength > 1])
    nadstawka = pudlo(m(od), -m(1380), m(3290), m(3500), m(2760), m(420)).cut(
        pudlo(m(od + 110), -m(1270), m(3400), m(3280), m(2540), m(400)))
    wegiel = Part.makeSphere(1.0)
    skala = App.Matrix()
    skala.scale(m(1600), m(1230), m(430))
    wegiel = wegiel.transformGeometry(skala)
    wegiel.translate(V(m(od + 1750), 0, m(3420)))
    return scal([skrzynia, nadstawka, wegiel])


def _dyszel(m, os):
    """Płaskownik z otworem na sworzeń, wsuwany w szczelinę ostoi parowozu; w układzie parowozu."""
    x, z, h, y = DYSZEL
    koniec = PAROWOZ + TENDER.zderzak + 60
    return pudlo(m(x), -m(y), m(z), m(koniec - x), 2 * m(y), m(h)).cut(_otwor_sworznia(m, os, m.luz + 0.15))


def _dodaj_tender(zestaw, m, os_mm, os_sworznia):
    t, x0 = TENDER, V(m(PAROWOZ), 0, 0)
    # Tender nie ma przedniej czołownicy: zostaje sama płyta, pod którą mieści się pierwszy wózek.
    spod = m(t.pomost - t.grubosc)
    ostoja = tabor.ostoja(m, t).cut(pudlo(-1, -m(1500), m(500), m(t.zderzak) + max(2.6, m(200)) + 1.5, m(3000), spod - m(500) - 0.01))
    skrzynia = _skrzynia_tendra(m).cut(tabor.otwory_wkretow(m, t))
    for bryla in (ostoja, skrzynia):
        bryla.translate(x0)
    zestaw.dodaj('Ostoja tendra', ostoja.fuse(_dyszel(m, os_sworznia)), kolor=KOLORY['ostoja'])
    zderzaki = []
    for i, s in enumerate((-1, 1)):
        zderzaki.append(f'Zderzak {i + 3}')
        zestaw.dodaj(zderzaki[-1], tabor.zderzak(m, t, m(DLUGOSC - t.zderzak), s * m(t.rozstaw_zderzakow) / 2, 1), rodzaj='Zderzak',
                     kolor=KOLORY['ostoja'], rozsun=(1.5 * m(t.zderzak), 0, 0))
    zestaw.krok(['Ostoja tendra', *zderzaki], T('Wklej dwa zderzaki w tylną czołownicę tendra. Otwory w przedniej zostają puste.'))
    zestaw.dodaj('Skrzynia tendra', skrzynia, kolor=KOLOR_KOTLA, rozsun=(0, 0, 0.8 * m(t.pomost)))
    zestaw.krok(('Ostoja tendra', 'Skrzynia tendra'), T('Postaw skrzynię na ostoi tendra. Jeszcze jej nie klej: przykręcą ją wkręty wózków.'))
    p = tabor._podwozie(m, t, False, 0.0, os_mm)
    wozki = []
    for nr, x in enumerate(t.czopy):
        nazwy = tabor._dodaj_wozek(zestaw, m, t, p, nr, m(PAROWOZ + x))
        tabor._opisz_wozek(zestaw, nazwy, p)
        wozki.append(nazwy[0])
    zestaw.kupne += [Kupne(WKRET.nazwa, 2, T('czop wózka tendra; łapie też skrzynię')),
                     Kupne('Podkładka Ø5–6 mm z otworem 2 mm', 2, T('pod łeb wkrętu, trzyma wózek na tulei'))]
    zestaw.krok(['Ostoja tendra', *wozki], T('Nałóż wózki na tuleje pod ostoją tendra i wkręć od spodu wkręty z podkładkami. '
                                           'Wózek ma się obracać, a wkręt trzyma zarazem skrzynię.'))


def zbuduj(l, luz=0.15, os_mm=2.0):
    """Zestaw parowozu Ol49 z tendrem o długości l ze zderzakami."""
    m = Miara(l / DLUGOSC, luz)
    os = next((p for p in PRETY if p <= min(os_mm, 0.4 * m(KOLO_TOCZNE) / 2) + 1e-6), PRETY[-1])
    zestaw = Zestaw()
    _dodaj_parowoz(zestaw, m, os)
    _dodaj_tender(zestaw, m, os_mm, os)
    dlugosc = int(m(DYSZEL[1] + DYSZEL[2] + 250 - 760))
    zestaw.kupne.append(Kupne(f'Pręt Ø{liczba(os)} mm, odcinek {dlugosc} mm', 1, T('sworzeń łączący tender z parowozem'),
                              walec(os / 2, dlugosc, m(SWORZEN), 0, m(760), (0, 0, 1)), (0, 0, -m(1500)), 'Ostoja tendra'))
    zestaw.krok(('Ostoja parowozu', 'Ostoja tendra'), T('Wsuń dyszel tendra w szczelinę z tyłu ostoi parowozu i przełóż od spodu '
                                                    'pręt sworznia. Wklej go tylko w ostoję parowozu, żeby tender mógł się obracać.'))
    return zestaw
