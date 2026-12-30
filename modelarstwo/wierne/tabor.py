"""Wspólne części lokomotyw dwuwózkowych: ostoja, wózki, koła, zderzaki. Wymaga FreeCAD.

Układ: lica przednich zderzaków w x = 0, tył w x = l, główka szyny w z = 0.
Wymiary oryginału przelicza Miara; wszystko, co musi pasować do kupionych
części albo dać się wydrukować, jest podane w milimetrach modelu.
"""
from dataclasses import dataclass

import Part

from ..bryly import V, plyta, pudlo, scal, walec
from ..samochod import WKRET
from ..uklad import PRETY
from ..zestaw import Kupne, Zestaw, liczba
from .karty import opis_skali, zestaw_kolowy

__all__ = ['Miara', 'Lok', 'Podwozie', 'zloz', 'wneka', 'lampa', 'KOLORY']

KOLORY = {'nadwozie': (0.18, 0.42, 0.24), 'ostoja': (0.20, 0.21, 0.23), 'wozek': (0.26, 0.27, 0.29),
          'kolo': (0.55, 0.56, 0.58), 'dach': (0.60, 0.61, 0.62), 'pas': (0.92, 0.78, 0.18)}
SCIANKA = 1.2           # najcieńsza ścianka, która ma coś dźwigać
CZOP = 2.0              # promień tulei, na której obraca się wózek
BELKA = 2.0             # grubość belki bujakowej wózka
SZCZELINA = 0.4         # między wózkiem a ostoją


@dataclass(frozen=True)
class Miara:
    """Przelicznik z milimetrów oryginału na milimetry modelu."""
    k: float
    luz: float

    def __call__(self, x):
        return x * self.k

    def detal(self, x, najmniej=0.5):
        """Wymiar szczegółu: w małej skali nie mniejszy, niż da się wydrukować."""
        return max(najmniej, x * self.k)

    @property
    def rowek(self):
        """Głębokość okien, żaluzji i linii podziału blach."""
        return max(0.3, 25 * self.k)


@dataclass(frozen=True)
class Lok:
    """Wymiary oryginału wspólne dla nadwozia i podwozia, w mm."""
    dlugosc: float          # ze zderzakami
    szerokosc: float        # ostoi
    pomost: float           # wierzch ostoi nad główką szyny
    grubosc: float          # ostoi
    czopy: tuple            # położenia czopów skrętu od lica przednich zderzaków
    baza: float             # rozstaw osi w wózku
    kolo: float
    zbiornik: tuple         # (x od, x do, półszerokość, spód) skrzyni między wózkami
    zderzak: float = 620.0
    os_zderzakow: float = 1060.0
    rozstaw_zderzakow: float = 1750.0


@dataclass(frozen=True)
class Podwozie:
    """Wymiary wózka w mm modelu, wspólne dla kół drukowanych i kupionych."""
    r: float                # promień koła
    tor: float
    wewnatrz: float         # połowa odstępu ostojnic wózka
    ostojnica: float        # grubość ostojnicy
    os: float               # średnica osi; 0 = zestaw kołowy z własną osią
    zestaw: object          # ZestawKolowy albo None, gdy koła są drukowane
    obrzeze: float          # grubość obrzeża koła drukowanego
    bieznia: float          # szerokość bieżni koła drukowanego
    wystep: float = 0.0     # o ile obrzeże wystaje ponad bieżnię


def _podwozie(m, lok, toczny, kolo_mm, os_mm):
    """Dobiera koła: kupione zestawy do jazdy po torze albo drukowane na osi z pręta."""
    spod = m(lok.pomost - lok.grubosc) - SZCZELINA
    if toczny:
        zestaw = zestaw_kolowy(1 / m.k)
        if zestaw is None:
            raise ValueError(f'W skali {opis_skali(1 / m.k)} nie ma znormalizowanych zestawów kołowych z osią ostrzową. '
                             'Wybierz N (1:160), TT (1:120) albo H0 (1:87) lub wyłącz jazdę po torach.')
        mieszcza_sie = [d for d in zestaw.kola if d <= spod - 0.3] or [min(zestaw.kola)]
        d = kolo_mm or min(mieszcza_sie, key=lambda x: abs(x - m(lok.kolo)))
        if d > spod - 0.2:
            raise ValueError(f'Koła Ø{liczba(d)} mm nie mieszczą się pod ostoją. Największe, które wejdą, mają '
                             f'Ø{liczba(spod - 0.3)} mm.')
        # Dno łożyska stożkowego leży 0,75 mm w głębi ostojnicy.
        return Podwozie(d / 2, zestaw.tor, zestaw.lozyska / 2 - 0.75, max(1.7, m(150)), 0.0, zestaw, 0.0, 0.0)
    r = m(lok.kolo) / 2
    obrzeze, bieznia = m.detal(30, 0.7), m.detal(105, 1.6)
    os = next((p for p in PRETY if p <= min(os_mm, 0.45 * r) + 1e-6), PRETY[-1])
    wewnatrz = m(1435) / 2 + bieznia + 0.3
    # Obrzeże nie może sięgnąć ostoi, która leży tuż nad kołami.
    wystep = min(max(0.5, 0.09 * r), spod + SZCZELINA - 2 * r - 0.2)
    return Podwozie(r, m(1435), wewnatrz, m.detal(150, SCIANKA), os, None, obrzeze, bieznia, wystep)


# --- ostoja -------------------------------------------------------------------

def _czolownica(m, lok, x, grubosc):
    """(belka czołowa, otwory na trzony zderzaków); x to jej lico zewnętrzne, grubość ze znakiem."""
    b, spod, wierzch = m(1450), m(780), m(lok.pomost - lok.grubosc)
    belka = pudlo(min(x, x + grubosc), -b, spod, abs(grubosc), 2 * b, wierzch - spod + 0.01)
    kierunek = (1, 0, 0) if grubosc > 0 else (-1, 0, 0)
    otwory = [walec(m.detal(140, 1.6) / 2 + 0.1, 2.3, x - kierunek[0] * 0.1, s * m(lok.rozstaw_zderzakow) / 2,
                    m(lok.os_zderzakow), kierunek) for s in (-1, 1)]
    return belka, otwory


def _gniazdo_wozka(m, lok, x):
    """Pierścień, na którym leży wózek, i tuleja, wokół której się obraca."""
    spod = m(lok.pomost - lok.grubosc)
    return [walec(max(4.0, m(380)), SZCZELINA + 0.01, x, 0, spod - SZCZELINA, (0, 0, 1)),
            walec(CZOP, BELKA + 0.3 + SZCZELINA, x, 0, spod - SZCZELINA - BELKA - 0.3, (0, 0, 1))]


def ostoja(m, lok):
    """Rama z czołownicami, skrzynią między wózkami i gniazdami wózków; drukowana pomostem do stołu."""
    l, b, zd = m(lok.dlugosc), m(lok.szerokosc), m(lok.zderzak)
    spod, grubosc = m(lok.pomost - lok.grubosc), m.detal(lok.grubosc, SCIANKA)
    czolo = max(2.6, m(200))
    x0, x1, y, z = lok.zbiornik
    przod, otwory_p = _czolownica(m, lok, zd, czolo)
    tyl, otwory_t = _czolownica(m, lok, l - zd, -czolo)
    bryly = [pudlo(zd, -b / 2, spod, l - 2 * zd, b, grubosc), przod, tyl,
             pudlo(m(x0), -m(y), m(z), m(x1 - x0), 2 * m(y), spod - m(z) + 0.01)]
    for x in lok.czopy:
        bryly += _gniazdo_wozka(m, lok, m(x))
    # Otwory wycinamy z całości: w małej skali trzon zderzaka sięga aż w płytę pomostu.
    return scal(bryly).cut(otwory_p + otwory_t + otwory_wkretow(m, lok))


def otwory_wkretow(m, lok):
    """Otwory, w które wkręty wózków łapią ostoję i nadwozie naraz."""
    spod = m(lok.pomost - lok.grubosc) - SZCZELINA - BELKA - 0.3
    return [walec(WKRET.otwor / 2, WKRET.dlugosc + 1.5, m(x), 0, spod - 0.5, (0, 0, 1)) for x in lok.czopy]


# --- wózek --------------------------------------------------------------------

def _zarys_ostojnicy(m, lok, p):
    """Wielokąt boku wózka w płaszczyźnie x–z: belka górna i dwie maźnice wiszące wokół osi."""
    wierzch = m(lok.pomost - lok.grubosc) - SZCZELINA
    maznica = max(1.6, m(260), p.os / 2 + 1.0)
    spod_belki = min(wierzch - SCIANKA, p.r + m(200))
    spod_maznicy = p.r - max(1.3, m(230), p.os / 2 + 1.0)
    xa = m(lok.baza) / 2
    xe = xa + max(maznica + 0.8, m(520))
    punkty = [(-xe, wierzch), (xe, wierzch), (xe, spod_belki)]
    for x in (xa, -xa):
        punkty += [(x + maznica, spod_belki), (x + maznica, spod_maznicy), (x - maznica, spod_maznicy),
                   (x - maznica, spod_belki)]
    return punkty + [(-xe, spod_belki)], maznica


def _lozysko(p, x, strona, luz):
    """Wybranie w ostojnicy: stożek na ostrze osi kupionego zestawu albo otwór na pręt."""
    y = strona * p.wewnatrz
    if p.zestaw:
        return Part.makeCone(0.95, 0.0, 0.85, V(x, y - strona * 0.1, p.r), V(0, strona, 0))
    return walec(p.os / 2 + luz, p.ostojnica + 2, x, y - strona, p.r, (0, strona, 0))


def _ostojnica(m, lok, p, strona):
    punkty, maznica = _zarys_ostojnicy(m, lok, p)
    y, wypuklosc = strona * p.wewnatrz, m.detal(40, 0.3)
    bryla = plyta([V(x, y, z) for x, z in punkty], V(0, strona * p.ostojnica, 0))
    # Pokrywy maźnic są wypukłe, żeby po pomalowaniu wózek nie był gładką deską.
    a = 0.7 * maznica
    pokrywy = [pudlo(x - a, min(y, y + strona * (p.ostojnica + wypuklosc)), p.r - a, 2 * a, p.ostojnica + wypuklosc, 2 * a)
               for x in (-m(lok.baza) / 2, m(lok.baza) / 2)]
    bryla = scal([bryla, *pokrywy])
    return bryla.cut([_lozysko(p, s * m(lok.baza) / 2, strona, m.luz) for s in (-1, 1)])


def wozek(m, lok, p):
    """Rama wózka w kształcie litery H, w układzie własnym: czop skrętu w x = 0.

    Ostojnice łączy tylko belka środkowa, więc ich końce rozchylają się na tyle,
    żeby wcisnąć między nie zestaw kołowy z osią ostrzową.
    """
    wierzch = m(lok.pomost - lok.grubosc) - SZCZELINA
    polowa = max(CZOP + 0.2 + 1.8, min(m(420), m(lok.baza) / 2 - p.r - 0.5))
    belka = pudlo(-polowa, -p.wewnatrz - 0.01, wierzch - BELKA, 2 * polowa, 2 * p.wewnatrz + 0.02, BELKA)
    rama = scal([belka, _ostojnica(m, lok, p, -1), _ostojnica(m, lok, p, 1)])
    return rama.cut(walec(CZOP + 0.2, BELKA + 2, 0, 0, wierzch - BELKA - 1, (0, 0, 1)))


def kolo(p, luz, strona):
    """Koło drukowane z obrzeżem po wewnętrznej stronie; oś wzdłuż y, środek zestawu w y = 0."""
    y = strona * (p.tor / 2 - p.obrzeze)
    bryla = scal([walec(p.r + p.wystep, p.obrzeze, 0, y, 0, (0, strona, 0)),
                  walec(p.r, p.bieznia + 0.01, 0, y + strona * (p.obrzeze - 0.01), 0, (0, strona, 0))])
    return bryla.cut(walec(p.os / 2 + luz, p.obrzeze + p.bieznia + 2, 0, y - strona, 0, (0, strona, 0)))


def tuleja(p, luz):
    """Rurka na osi, która trzyma koła w rozstawie toru."""
    dlugosc = p.tor - 2 * p.obrzeze - 0.2
    return walec(p.os / 2 + 0.9, dlugosc, 0, -dlugosc / 2, 0).cut(walec(p.os / 2 + luz, dlugosc + 2, 0, -dlugosc / 2 - 1, 0))


def _bryla_zestawu(p):
    """Kupiony zestaw kołowy do rysunku i kontroli kolizji; szerokości kół są przybliżone."""
    z = p.zestaw
    wewnatrz, szerokosc = 0.87 * z.tor / 2, 0.17 * z.tor
    polowa = p.wewnatrz - 0.15          # bez ostrzy, które siedzą w łożyskach
    return scal([walec(z.os / 2, 2 * polowa, 0, -polowa, 0)]
                + [walec(p.r, szerokosc, 0, s * wewnatrz, 0, (0, s, 0)) for s in (-1, 1)])


# --- zderzak --------------------------------------------------------------------

def zderzak(m, lok, x, y, kierunek):
    """Zderzak osobno: drukuje się tarczą do stołu, a trzon wchodzi w czołownicę; kierunek ±1 wzdłuż x."""
    z, dlugosc = m(lok.os_zderzakow), m(lok.zderzak)
    tarcza = m.detal(70, 0.6)
    bryly = [walec(m.detal(140, 1.6) / 2, 2.0 + 0.01, x - kierunek * 2.0, y, z, (kierunek, 0, 0)),
             walec(m.detal(240, 2.0) / 2, dlugosc - tarcza + 0.01, x, y, z, (kierunek, 0, 0)),
             walec(m.detal(460, 3.0) / 2, tarcza, x + kierunek * (dlugosc - tarcza), y, z, (kierunek, 0, 0))]
    return scal(bryly)


# --- szczegóły nadwozia ---------------------------------------------------------

def wneka(m, sciana, a, b, c, d, kat=0.0, os=None):
    """Bryła do wycięcia płytkiego wgłębienia (okna, drzwi, żaluzji) w płaskiej ścianie.

    sciana: 'x-', 'x+', 'y-', 'y+' albo 'z+' i położenie tej ściany; a–d to zakres
    w dwóch pozostałych osiach. kat i os pochylają wnękę razem ze ścianą.
    """
    gdzie, wartosc = sciana
    g = m.rowek
    if gdzie[0] == 'x':
        x = wartosc - g if gdzie[1] == '+' else wartosc - 1
        forma = pudlo(x, a, c, g + 1, b - a, d - c)
    elif gdzie[0] == 'y':
        y = wartosc - g if gdzie[1] == '+' else wartosc - 1
        forma = pudlo(a, y, c, b - a, g + 1, d - c)
    else:
        forma = pudlo(a, c, wartosc - g, b - a, d - c, g + 1)
    if kat:
        forma.rotate(V(*os), V(0, 1, 0), kat)
    return forma


def lampa(m, x, y, z, srednica, kierunek):
    """Reflektor: niski walec wystający ze ściany czołowej, z wgłębionym szkłem."""
    r, wysokosc = m.detal(srednica, 1.2) / 2, m.detal(70, 0.4)
    oprawa = walec(r, wysokosc + 0.2, x - kierunek * 0.2, y, z, (kierunek, 0, 0))
    return oprawa.cut(walec(0.7 * r, 0.3, x + kierunek * (wysokosc - 0.25), y, z, (kierunek, 0, 0)))


# --- całość ---------------------------------------------------------------------

def _dodaj_wozek(zestaw, m, lok, p, nr, x):
    nazwa = f'Wózek {"przedni" if nr == 0 else "tylny"}'
    rama = wozek(m, lok, p)
    rama.translate(V(x, 0, 0))
    opad = -0.9 * m(lok.pomost)
    zestaw.dodaj(nazwa, rama, rodzaj='Wózek', kolor=KOLORY['wozek'], rozsun=(0, 0, opad))
    nazwy = [nazwa]
    for i, znak in enumerate((-1, 1)):
        xo = x + znak * m(lok.baza) / 2
        if p.zestaw:
            bryla = _bryla_zestawu(p)
            bryla.translate(V(xo, 0, p.r))
            zestaw.kupne.append(Kupne(_nazwa_zestawu(p), 1, 'toczy się po szynach', bryla, (0, 0, 1.6 * opad), nazwa))
            continue
        for strona, bok in ((-1, 'lewe'), (1, 'prawe')):
            k = kolo(p, m.luz, strona)
            k.translate(V(xo, 0, p.r))
            nazwy.append(f'Koło {2 * nr + i + 1} {bok}')
            zestaw.dodaj(nazwy[-1], k, rodzaj='Koło lokomotywy', kolor=KOLORY['kolo'], rozsun=(0, 0, 1.6 * opad))
        t = tuleja(p, m.luz)
        t.translate(V(xo, 0, p.r))
        nazwy.append(f'Tuleja osi {2 * nr + i + 1}')
        zestaw.dodaj(nazwy[-1], t, rodzaj='Tuleja osi', kolor=KOLORY['wozek'], rozsun=(0, 0, 1.6 * opad))
        dlugosc = int(2 * (p.wewnatrz + p.ostojnica) + 1)
        zestaw.kupne.append(Kupne(f'Pręt Ø{liczba(p.os)} mm, odcinek {dlugosc} mm', 1, 'oś kół',
                                  walec(p.os / 2, dlugosc, xo, -dlugosc / 2, p.r), (0, 0, 1.6 * opad), nazwa))
    return nazwy


def _nazwa_zestawu(p):
    z = p.zestaw
    return (f'Zestaw kołowy {z.wielkosc} z osią ostrzową, koła Ø{liczba(2 * p.r)} mm, oś {liczba(z.dlugosc)} mm')


def _opisz_wozek(zestaw, nazwy, p):
    if p.zestaw:
        zestaw.krok(nazwy, 'Rozchyl lekko końce ostojnic i wciśnij między nie zestawy kołowe, tak żeby ostrza osi trafiły '
                           'w stożkowe łożyska. Koła mają się kręcić swobodnie; kropla oleju do łożysk pomaga.')
    else:
        zestaw.krok(nazwy, 'Włóż między ostojnice koło, tuleję i drugie koło, obrzeżami do środka, i przesuń przez nie pręt. '
                           'Końce pręta zabezpiecz kroplą kleju w ostojnicach.')


def _dodaj_zderzaki(zestaw, m, lok):
    l, zd = m(lok.dlugosc), m(lok.zderzak)
    nazwy = []
    for i, (x, kierunek) in enumerate(((zd, -1), (l - zd, 1))):
        for j, s in enumerate((-1, 1)):
            nazwy.append(f'Zderzak {2 * i + j + 1}')
            zestaw.dodaj(nazwy[-1], zderzak(m, lok, x, s * m(lok.rozstaw_zderzakow) / 2, kierunek), rodzaj='Zderzak',
                         kolor=KOLORY['ostoja'], rozsun=(kierunek * 1.5 * zd, 0, 0))
    zestaw.krok(['Ostoja', *nazwy], 'Wklej cztery zderzaki trzonami w otwory czołownic.')


def zloz(m, lok, nadwozie, dodatki, toczny, kolo_mm, os_mm):
    """Zestaw lokomotywy: gotowe nadwozie i dodatki (nazwa, bryła, rozsunięcie, opis) plus podwozie."""
    p = _podwozie(m, lok, toczny, kolo_mm, os_mm)
    zestaw = Zestaw()
    zestaw.dodaj('Ostoja', ostoja(m, lok), kolor=KOLORY['ostoja'])
    _dodaj_zderzaki(zestaw, m, lok)
    zestaw.dodaj('Nadwozie', nadwozie.cut(otwory_wkretow(m, lok)), kolor=KOLORY['nadwozie'],
                 rozsun=(0, 0, 0.8 * m(lok.pomost)))
    zestaw.krok(('Ostoja', 'Nadwozie'), 'Postaw nadwozie na ostoi. Jeszcze go nie klej: przykręcą je wkręty wózków.')
    for nazwa, bryla, rozsun, opis in dodatki:
        zestaw.dodaj(nazwa, bryla, rodzaj=nazwa.rstrip(' 0123456789'), kolor=KOLORY['dach'], rozsun=rozsun)
        zestaw.krok(('Nadwozie', nazwa), opis)
    wozki = []
    for nr, x in enumerate(lok.czopy):
        nazwy = _dodaj_wozek(zestaw, m, lok, p, nr, m(x))
        _opisz_wozek(zestaw, nazwy, p)
        wozki.append(nazwy[0])
    zestaw.kupne += [Kupne(WKRET.nazwa, 2, 'czop wózka; łapie też nadwozie'),
                     Kupne('Podkładka Ø5–6 mm z otworem 2 mm', 2, 'pod łeb wkrętu, trzyma wózek na tulei')]
    zestaw.krok(['Ostoja', *wozki],
                'Nałóż wózki na tuleje pod ostoją i wkręć od spodu wkręty z podkładkami. Dokręć do oporu na tulei: '
                'wózek ma się obracać, a wkręt trzyma zarazem nadwozie.')
    if p.zestaw:
        zestaw.uwagi.append(f'Model toczny w wielkości {p.zestaw.wielkosc}: tor {liczba(p.zestaw.tor)} mm, kupione zestawy kołowe '
                            f'Ø{liczba(2 * p.r)} mm. Bez napędu; dla dobrego toczenia dociąż nadwozie do około '
                            f'{max(20, round(0.5 * m(lok.dlugosc)))} g.')
    return zestaw
