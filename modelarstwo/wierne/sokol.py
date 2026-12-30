"""Motocykl Sokół 600 RT M211. Wymaga FreeCAD.

Układ i podział na części opisuje jednoslad.py. Tu są rzeczy własne Sokoła: podwójna
rama zamknięta, silnik dolnozaworowy, widelec trapezowy i sztywny tył.
"""
import FreeCAD as App
import Part

from ..bryly import V, plyta, pudlo, scal, superelipsa, walec
from ..uklad import PRETY
from ..zestaw import Kupne, Zestaw, liczba
from .jednoslad import Jednoslad, dodaj_kolo, luk, plyta_boczna, polowy, poprzeczka, rura
from .tabor import Miara
from ..jezyk import T

__all__ = ['zbuduj', 'DLUGOSC']

DLUGOSC, SZEROKOSC = 2160.0, 780.0
R = 335.0                           # promień koła z oponą 4,00×19
XP, XT = 340.0, 1770.0              # osie kół: rozstaw 1430 mm
OPONA = 110.0
PLYTA = (70.0, 90.0)                # płyty widelca i widełek: od–do w osi y
KOLORY = {'rama': (0.13, 0.14, 0.15), 'kolo': (0.12, 0.12, 0.13), 'plyta': (0.20, 0.21, 0.23),
          'chrom': (0.72, 0.73, 0.75)}
J = Jednoslad(R, XP, XT, OPONA, PLYTA)
GLOWKA = ((575.0, 720.0), (541.0, 875.0))
LACZNIK = (559.0, 790.0)            # tu pręt łączy widelec z główką ramy
# Zbiornik paliwa: (x, półszerokość, spód, wierzch, wykładnik przekroju).
ZBIORNIK = ((620, 70, 800, 905, 2.2), (710, 135, 765, 950, 2.4), (850, 150, 750, 960, 2.5), (1000, 140, 755, 945, 2.4),
            (1110, 95, 775, 905, 2.2), (1160, 55, 795, 880, 2.2))


# --- korpus -------------------------------------------------------------------

def _rama(m, rt, os):
    """Rury ramy, główka z uchem na pręt widelca i poprzeczki, na które wchodzą tylne widełki."""
    # Główka grubsza od rur ramy, ale nie tak, żeby w małej skali sięgnęła reflektora nad nią.
    rury = [rura(m, *GLOWKA, max(rt, min(1.4 * rt, m(30)))), rura(m, (560, 850), (1215, 795), rt), rura(m, (580, 740), (790, 310), rt),
            rura(m, (790, 310), (1270, 310), rt), rura(m, (1270, 310), (1215, 800), rt),
            rura(m, (1215, 795), (1480, 640), rt)]
    ucho = poprzeczka(m, LACZNIK, os / 2 + 1.4, 62)
    return rury + [ucho] + [poprzeczka(m, p, 1.25 * rt, PLYTA[0]) for p in ((1215, 800), (1270, 310))]


def _silnik(m):
    """Skrzynia korbowa, skrzynia biegów, prądnica i użebrowany cylinder dolnozaworowy."""
    skrzynia = walec(m(165), m(210), m(1010), -m(105), m(420))
    biegi = pudlo(m(1120), -m(65), m(315), m(175), m(130), m(205))
    pradnica = walec(m(58), m(120), m(835), -m(60), m(470))
    cylinder = walec(m(96), m(255), m(985), 0, m(545), (0, 0, 1))
    zebro, odstep = m.detal(9, 0.5), max(24.0, 1.3 / m.k)
    rowki, z = [], 575.0
    while z < 770:
        rowki.append(walec(m(120), zebro, m(985), 0, m(z), (0, 0, 1)).cut(walec(m(74), zebro + 2, m(985), 0, m(z) - 1, (0, 0, 1))))
        z += odstep
    komora_zaworow = pudlo(m(870), -m(55), m(545), m(60), m(110), m(200))
    return [skrzynia, biegi, pradnica, cylinder.cut(rowki), komora_zaworow]


def _zbiornik(m):
    return Part.makeLoft([superelipsa(m(x), m(y), m(z0), m(z1), n) for x, y, z0, z1, n in ZBIORNIK], True, False)


def _siodlo(m):
    """Siodło na sprężynie: spłaszczona kula z noskiem opartym o ramę."""
    kula = Part.makeSphere(1.0)
    skala = App.Matrix()
    skala.scale(m(175), m(125), m(42))
    poduszka = kula.transformGeometry(skala)
    poduszka.translate(V(m(1335), 0, m(855)))
    return [poduszka, walec(m(34), m(110), m(1420), 0, m(745), (0, 0, 1)), rura(m, (1215, 800), (1300, 835), m(24))]


def korpus(m, rt, os):
    blotnik = luk(m, J, XT, R + 45, R + 72, 65, -12, 152)
    tablica = pudlo(m(XT + 395), -m(60), m(250), m.detal(14, 0.8), m(120), m(120))
    lacznik = pudlo(m(XT + 380), -m(20), m(255), m(30), m(40), m(60))
    bryla = scal(_rama(m, rt, os) + _silnik(m) + [_zbiornik(m), *_siodlo(m), blotnik, tablica, lacznik])
    return bryla.cut(walec(os / 2 + m.luz, 2 * m(80), m(LACZNIK[0]), -m(80), m(LACZNIK[1])))


# --- koła, widelec, widełki ------------------------------------------------------

def _widelec(m, strona, os):
    """Ramię widelca trapezowego: płyta od osi koła do górnej półki."""
    zarys = [(XP - 38, 300), (XP + 34, 300), (612, 880), (600, 960), (522, 960), (470, 890), (XP - 15, 400)]
    r = os / 2 + m.luz
    return plyta_boczna(m, J, zarys, strona, [(XP, R, r), (*LACZNIK, r)], XP, os)


def _widelki(m, strona, rt, os):
    """Tylne widełki: trójkąt z dwóch rur spłaszczony do płyty, z oknem pośrodku."""
    zarys = [(1190, 825), (1245, 825), (XT + 40, 350), (XT + 32, 295), (1255, 282), (1238, 345)]
    r = os / 2 + m.luz
    czopy = [(1215, 800, 0.75 * rt + m.luz), (1270, 310, 0.75 * rt + m.luz)]
    bryla = plyta_boczna(m, J, zarys, strona, [(XT, R, r), *czopy], XT, os)
    y0, grubosc = strona * m(PLYTA[0]), m.detal(PLYTA[1] - PLYTA[0], 1.6)
    okno = plyta([V(m(x), y0 - strona, m(z)) for x, z in ((1262, 360), (XT - 110, 352), (1262, 730))], V(0, strona * (grubosc + 2), 0))
    return bryla.cut(okno)


def _kierownica(m):
    """Górna półka widelca z kierownicą i reflektorem; drukuje się tylną, płaską stroną na stole."""
    r = m.detal(18, 1.3)
    # Płaszczyzna stołu ścina rurę i chwyty na 0,3 promienia: styczne przycięcie dawało
    # krawędź bez grubości i nieszczelną siatkę.
    tyl = m(620) - 0.3 * r
    obszar = pudlo(m(400), -m(400), m(900), tyl - m(400), m(800), m(200))
    polka = pudlo(m(522), -m(PLYTA[0]), m(930), tyl - m(522), 2 * m(PLYTA[0]), m(62))
    # Spód rury zostaje nad ramionami widelca także wtedy, gdy mała skala pogrubia ją do średnicy drukowalnej.
    z = m(967) + r
    # Szerokość motocykla z karty (780 mm) to rozpiętość kierownicy.
    pol = SZEROKOSC / 2
    rura = walec(r, 2 * m(pol), m(620) - r, -m(pol), z).common(obszar)
    chwyty = [walec(1.35 * r, m(110), m(620) - 1.35 * r, s * m(pol), z, (0, -s, 0)).common(obszar) for s in (-1, 1)]
    reflektor = scal([Part.makeCone(m(38), m(68), m(82), V(m(522), 0, m(947)), V(-1, 0, 0)),
                      walec(m(68), m(40), m(440), 0, m(947), (-1, 0, 0))])
    reflektor = reflektor.cut(walec(m(56), m.rowek + 0.1, m(400) - 0.1, 0, m(947), (1, 0, 0)))
    return scal([polka, rura, *chwyty, reflektor])


def _wydech(m):
    """Rura wydechowa z tłumikiem po prawej stronie; płaska od strony silnika, więc tak się ją drukuje."""
    r = m.detal(26, 1.2)
    # Płaska strona leży tuż za tylnymi widełkami; w małej skali ich płyta jest grubsza niż w oryginale.
    plaska = max(m(105), m(PLYTA[0]) + m.detal(PLYTA[1] - PLYTA[0], 1.6) + 0.15)
    y = (plaska + 0.8 * r) / m.k
    punkty = [(900, 640), (868, 430), (990, 292), (1480, 288)]
    rury = [rura(m, a, b, r, y) for a, b in zip(punkty, punkty[1:])]
    tlumik = Part.makeCone(1.9 * r, 1.5 * r, m(430), V(m(1480), m(y), m(288)), V(1, 0, 0.07))
    ogon = pudlo(m(1900), m(y) - 0.35 * r, m(300), m(90), 0.7 * r, m(95))
    return scal(rury + [tlumik, ogon]).common(pudlo(0, plaska, 0, m(DLUGOSC), m(200), m(1200)))


# --- całość ------------------------------------------------------------------------

def zbuduj(l, luz=0.15, os_mm=2.0):
    """Zestaw Sokoła 600 o długości l."""
    m = Miara(l / DLUGOSC, luz)
    rt = m.detal(18, 1.2)
    os = next((p for p in PRETY if p <= min(os_mm, 1.4 * rt, 0.5 * m(90)) + 1e-6), PRETY[-1])
    zestaw = Zestaw()
    polowy(m, korpus(m, rt, os), zestaw, KOLORY['rama'])
    for strona, bok in ((-1, 'lewe'), (1, 'prawe')):
        # Lewa i prawa płyta są lustrzanym odbiciem (wypustka przy osi jest od środka), więc każda ma własny plik.
        zestaw.dodaj(f'Widełki tylne {bok}', _widelki(m, strona, rt, os), kolor=KOLORY['plyta'],
                     rozsun=(0, strona * m(700), 0))
    dodaj_kolo(m, J, zestaw, 'Koło tylne', XT, os, ('Korpus lewy', 'Korpus prawy', 'Widełki tylne lewe', 'Widełki tylne prawe'),
                T('Nasuń widełki na czopy ramy z obu stron, włóż między nie tylne koło i przesuń przez wszystko pręt osi. '
                'Widełki przyklej do czopów, a koło zostaw luźne.'), KOLORY['kolo'])
    for strona, bok in ((-1, 'lewe'), (1, 'prawe')):
        zestaw.dodaj(f'Ramię widelca {bok}', _widelec(m, strona, os), kolor=KOLORY['plyta'],
                     rozsun=(-m(300), strona * m(700), 0))
    dlugosc = int(2 * m(PLYTA[1]) + 1)
    zestaw.kupne.append(Kupne(f'Pręt Ø{liczba(os)} mm, odcinek {dlugosc} mm', 1, T('łączy widelec z główką ramy'),
                              walec(os / 2, dlugosc, m(LACZNIK[0]), -dlugosc / 2, m(LACZNIK[1])), (-m(300), 0, 0), 'Ramię widelca'))
    dodaj_kolo(m, J, zestaw, 'Koło przednie', XP, os, ('Korpus lewy', 'Ramię widelca lewe', 'Ramię widelca prawe'),
                T('Przełóż pręt przez ucho w główce ramy i nasuń na niego oba ramiona widelca. Włóż między nie przednie koło '
                'i przesuń pręt osi.'), KOLORY['kolo'])
    zestaw.dodaj('Błotnik przedni', luk(m, J, XP, R + 42, R + 66, PLYTA[0], 52, 146), kolor=KOLORY['rama'], rozsun=(-m(350), 0, m(350)))
    zestaw.dodaj('Kierownica', _kierownica(m), kolor=KOLORY['rama'], rozsun=(-m(200), 0, m(450)))
    zestaw.krok(('Ramię widelca lewe', 'Ramię widelca prawe', 'Błotnik przedni', 'Kierownica'),
                T('Wklej między ramiona widelca przedni błotnik, a na ich szczyt półkę z kierownicą i reflektorem. '
                'Ustaw widelec równolegle do główki ramy i sklej go z uchem.'))
    zestaw.dodaj('Wydech', _wydech(m), kolor=KOLORY['chrom'], rozsun=(0, m(600), -m(150)))
    zestaw.krok(('Korpus prawy', 'Wydech'), T('Przyklej wydech płaską stroną do prawego boku silnika, kolanem przy cylindrze.'))
    return zestaw
