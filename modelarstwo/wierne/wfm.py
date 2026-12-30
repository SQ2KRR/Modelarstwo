"""Motocykl WFM M06. Wymaga FreeCAD.

Układ i podział na części opisuje jednoslad.py. Tu są rzeczy własne WFM-ki: pojedyncza
rama z rur, pochylony silnik dwusuwowy, widelec teleskopowy, wahacz z dwoma
amortyzatorami, kanapa i głębokie błotniki.
"""
import math

import Part

from ..bryly import V, pudlo, scal, superelipsa, walec
from ..uklad import PRETY
from ..zestaw import Kupne, Zestaw, liczba
from .jednoslad import Jednoslad, dodaj_kolo, luk, plyta_boczna, polowy, poprzeczka, rura
from .tabor import Miara
from ..jezyk import T

__all__ = ['zbuduj', 'DLUGOSC']

DLUGOSC, SZEROKOSC, WYSOKOSC = 2020.0, 670.0, 980.0
R = 318.0                           # promień koła z oponą 3,00-19
XP, XT = 318.0, 1618.0              # osie kół: rozstaw 1300 mm
PLYTA = (72.0, 92.0)
J = Jednoslad(R, XP, XT, 80.0, PLYTA, (238.0, 70.0))
KOLORY = {'rama': (0.36, 0.07, 0.09), 'kolo': (0.12, 0.12, 0.13), 'plyta': (0.16, 0.16, 0.17),
          'chrom': (0.72, 0.73, 0.75)}
POCHYLENIE = 0.466                  # tangens kąta główki ramy i goleni widelca (25°)
GLOWKA = ((625.0, 640.0), (555.0, 790.0))
LACZNIK = (590.0, 715.0)            # tu pręt łączy półkę widelca z główką ramy
CZOPY = ((1128.0, 330.0), (1470.0, 658.0))     # oś wahacza i górne mocowanie amortyzatorów
# (x, półszerokość, spód, wierzch, wykładnik przekroju)
ZBIORNIK = ((650, 55, 705, 790, 2.2), (730, 112, 668, 838, 2.4), (850, 128, 655, 852, 2.5), (975, 112, 662, 832, 2.4),
            (1080, 62, 700, 785, 2.2))
# Oś cylindra pochylona do przodu o 12°.
OS_CYLINDRA = (-math.sin(math.radians(12)), 0.0, math.cos(math.radians(12)))


def _rama(m, rt, os):
    """Pojedyncza rama: rura górna, rura podsilnikowa, słupek pod siodłem i pętla tylna."""
    glowka = rura(m, *GLOWKA, max(rt, min(1.4 * rt, m(30))))
    rury = [rura(m, a, b, rt) for a, b in (((580, 748), (1075, 705)), ((615, 655), (800, 322)), ((800, 322), (1128, 300)),
                                           ((1128, 300), (1085, 700)), ((1075, 705), (1480, 700)), (CZOPY[0], CZOPY[1]), (CZOPY[1], (1480, 700)))]
    ucho = poprzeczka(m, LACZNIK, os / 2 + 1.4, 62)
    return [glowka, *rury, ucho] + [poprzeczka(m, p, 1.25 * rt, PLYTA[0]) for p in CZOPY]


def _na_osi(m, promien, dlugosc, od):
    """Walec na pochylonej osi cylindra; „od” to odległość od wału korbowego w milimetrach oryginału."""
    x, z = 945 + od * OS_CYLINDRA[0], 345 + od * OS_CYLINDRA[2]
    return walec(promien, dlugosc, m(x), 0, m(z), OS_CYLINDRA)


def _silnik(m):
    """Jajowata skrzynia korbowa ze skrzynią biegów i użebrowany cylinder z głowicą."""
    skrzynia = scal([walec(m(118), m(190), m(945), -m(95), m(345)), walec(m(92), m(136), m(1075), -m(68), m(338)),
                     pudlo(m(945), -m(85), m(250), m(130), m(170), m(180))])
    cylinder = _na_osi(m, m(52), m(250), 95)
    zebro, odstep = m.detal(8, 0.5), max(22.0, 1.3 / m.k)
    rowki, od = [], 120.0
    while od < 330:
        rowki.append(_na_osi(m, m(88), zebro, od).cut(_na_osi(m, m(40), zebro + 2, od - 1 / m.k)))
        od += odstep
    zebra = _na_osi(m, m(80), m(250), 95).cut(rowki)
    gaznik = pudlo(m(985), -m(28), m(470), m(85), m(56), m(60))
    return [skrzynia, cylinder, zebra, gaznik]


def _bryla_z_przekrojow(m, przekroje):
    return Part.makeLoft([superelipsa(m(x), m(y), m(z0), m(z1), n) for x, y, z0, z1, n in przekroje], True, False)


def _kanapa(m):
    """Kanapa jako zaokrąglona kostka zachodząca na koniec zbiornika."""
    bryla = pudlo(m(1050), -m(122), m(700), m(455), m(244), m(68))
    return bryla.makeFillet(m(24), bryla.Edges)


def korpus(m, rt, os):
    blotnik = luk(m, J, XT, R + 38, R + 62, 62, -20, 158)
    # Tablica zamyka długość z karty: 2020 mm razem z błotnikami.
    tablica = pudlo(m(XT + 362), -m(55), m(330), m.detal(14, 0.8), m(110), m(110))
    # Lampa wchodzi w błotnik, a tablica w lampę: bryły, które tylko się stykają, psują sumowanie.
    lampa = pudlo(m(XT + 312), -m(22), m(420), m(66), m(44), m(50))
    # Króciec wydechu wychodzi z cylindra do płaskiej strony rury, żeby wydech miał do czego przylgnąć.
    krociec = pudlo(m(880), 0, m(495), m(50), _plaska_wydechu(m), m(50))
    bryla = scal(_rama(m, rt, os) + _silnik(m) + [_bryla_z_przekrojow(m, ZBIORNIK), _kanapa(m),
                                                 blotnik, tablica, lampa, krociec])
    return bryla.cut(walec(os / 2 + m.luz, 2 * m(80), m(LACZNIK[0]), -m(80), m(LACZNIK[1])))


def _golen(m, strona, os):
    """Goleń widelca teleskopowego z dolną i górną półką jako jedna płaska część."""
    # Boki dłuższe niż dwa promienie zaokrąglenia naroży, inaczej obrys przecina sam siebie.
    zarys = [(XP - 34, 285), (XP + 34, 285), (515, 690), (645, 690), (645, 750), (545, 750), (572, 812), (640, 812),
             (640, 872), (552, 872), (XP - 22, 350)]
    r = os / 2 + m.luz
    return plyta_boczna(m, J, zarys, strona, [(XP, R, r), (*LACZNIK, r)], XP, os)


def _wahacz(m, strona, rt, os):
    """Ramię wahacza razem z amortyzatorem: obie części leżą w jednej płaszczyźnie."""
    # Amortyzator kończy się pod kanapą, a ramię zaczyna za skrzynią biegów.
    zarys = [(1098, 295), (XT + 34, 286), (XT + 46, 352), (1504, 690), (1440, 690), (1566, 366), (1098, 366)]
    r = os / 2 + m.luz
    return plyta_boczna(m, J, zarys, strona, [(XT, R, r)] + [(x, z, 0.75 * rt + m.luz) for x, z in CZOPY], XT, os)


def _kierownica(m):
    """Półka widelca z kierownicą i reflektorem; drukuje się tylną, płaską stroną na stole."""
    r = m.detal(11, 1.3)
    # Płaszczyzna stołu ścina rurę i chwyty na 0,3 promienia, jak w Sokole: styczne przycięcie psuje siatkę.
    tyl = m(602) - 0.3 * r
    obszar = pudlo(m(380), -m(400), m(700), tyl - m(380), m(800), m(400))
    # Półka leży nad główką ramy, a uchwyt reflektora schodzi przed nią.
    polka = pudlo(m(498), -m(PLYTA[0]), m(840), tyl - m(498), 2 * m(PLYTA[0]), m(60))
    uchwyt = pudlo(m(498), -m(45), m(775), m(24), m(90), m(70))
    # Wysokość z karty (980 mm) to wierzch kierownicy, także gdy mała skala ją pogrubia.
    z, pol = m(WYSOKOSC) - r, SZEROKOSC / 2
    # Wspornik sięga osi rury, więc trzyma ją w każdej skali.
    wspornik = pudlo(m(560), -m(45), m(895), tyl - m(560), m(90), z - m(895))
    rura_ = walec(r, 2 * m(pol), m(602) - r, -m(pol), z).common(obszar)
    chwyty = [walec(1.35 * r, m(105), m(602) - 1.35 * r, s * m(pol), z, (0, -s, 0)).common(obszar) for s in (-1, 1)]
    reflektor = scal([Part.makeCone(m(42), m(68), m(60), V(m(512), 0, m(805)), V(-1, 0, 0)),
                      walec(m(68), m(32), m(452), 0, m(805), (-1, 0, 0))])
    reflektor = reflektor.cut(walec(m(56), m.rowek + 0.1, m(420) - 0.1, 0, m(805), (1, 0, 0)))
    return scal([polka, uchwyt, wspornik, rura_, *chwyty, reflektor])


def _plaska_wydechu(m):
    """Płaska strona wydechu leży za prawym ramieniem wahacza i końcem osi, która wystaje z płyty."""
    return max(m(PLYTA[1] + 13), m(PLYTA[0]) + m.detal(PLYTA[1] - PLYTA[0], 1.6) + 0.75)


def _wydech(m):
    """Kolano spod cylindra i długi tłumik po prawej stronie; płaski od strony motocykla."""
    r = m.detal(21, 1.2)
    plaska = _plaska_wydechu(m)
    y = (plaska + 0.8 * r) / m.k
    punkty = [(905, 520), (850, 400), (900, 285), (1380, 272)]
    rury = [rura(m, a, b, r, y) for a, b in zip(punkty, punkty[1:])]
    tlumik = Part.makeCone(1.9 * r, 1.7 * r, m(470), V(m(1380), m(y), m(272)), V(1, 0, 0.03))
    koniec = Part.makeCone(1.7 * r, 0.7 * r, m(100), V(m(1840), m(y), m(285.8)), V(1, 0, 0.03))
    return scal(rury + [tlumik, koniec]).common(pudlo(0, plaska, 0, m(DLUGOSC), m(200), m(1200)))


def zbuduj(l, luz=0.15, os_mm=2.0):
    """Zestaw WFM M06 o długości l."""
    m = Miara(l / DLUGOSC, luz)
    rt = m.detal(16, 1.2)
    os = next((p for p in PRETY if p <= min(os_mm, 1.4 * rt, 0.5 * m(80)) + 1e-6), PRETY[-1])
    zestaw = Zestaw()
    polowy(m, korpus(m, rt, os), zestaw, KOLORY['rama'])
    for strona, bok in ((-1, 'lewy'), (1, 'prawy')):
        # Lewa i prawa płyta są lustrzanym odbiciem (wypustka przy osi jest od środka), więc każda ma własny plik.
        zestaw.dodaj(f'Wahacz {bok}', _wahacz(m, strona, rt, os), kolor=KOLORY['plyta'],
                     rozsun=(0, strona * m(700), 0))
    dodaj_kolo(m, J, zestaw, 'Koło tylne', XT, os, ('Korpus lewy', 'Korpus prawy', 'Wahacz lewy', 'Wahacz prawy'),
               T('Przyłóż ramiona wahacza do czopów ramy z obu stron, włóż między nie tylne koło i przesuń przez wszystko '
               'pręt osi. Wahacz przyklej do czopów, a koło zostaw luźne.'), KOLORY['kolo'])
    for strona, bok in ((-1, 'lewa'), (1, 'prawa')):
        zestaw.dodaj(f'Goleń widelca {bok}', _golen(m, strona, os), kolor=KOLORY['plyta'],
                     rozsun=(-m(300), strona * m(700), 0))
    dlugosc = int(2 * m(PLYTA[1]) + 1)
    zestaw.kupne.append(Kupne(f'Pręt Ø{liczba(os)} mm, odcinek {dlugosc} mm', 1, T('łączy widelec z główką ramy'),
                              walec(os / 2, dlugosc, m(LACZNIK[0]), -dlugosc / 2, m(LACZNIK[1])), (-m(300), 0, 0), 'Goleń widelca'))
    dodaj_kolo(m, J, zestaw, 'Koło przednie', XP, os, ('Korpus lewy', 'Goleń widelca lewa', 'Goleń widelca prawa'),
               T('Przełóż pręt przez ucho w główce ramy i nasuń na niego obie golenie widelca. Włóż między nie przednie koło '
               'i przesuń pręt osi.'), KOLORY['kolo'])
    zestaw.dodaj('Błotnik przedni', luk(m, J, XP, R + 36, R + 58, PLYTA[0], 35, 150), kolor=KOLORY['rama'],
                 rozsun=(-m(350), 0, m(350)))
    zestaw.dodaj('Kierownica', _kierownica(m), kolor=KOLORY['rama'], rozsun=(-m(200), 0, m(450)))
    zestaw.krok(('Goleń widelca lewa', 'Goleń widelca prawa', 'Błotnik przedni', 'Kierownica'),
                T('Wklej między golenie przedni błotnik, a u góry półkę z kierownicą i reflektorem. Ustaw widelec równolegle '
                'do główki ramy i sklej go z uchem.'))
    zestaw.dodaj('Wydech', _wydech(m), kolor=KOLORY['chrom'], rozsun=(0, m(600), -m(150)))
    zestaw.krok(('Korpus prawy', 'Wydech'), T('Przyklej kolano wydechu do prawego boku cylindra, tłumikiem do tyłu.'))
    return zestaw
