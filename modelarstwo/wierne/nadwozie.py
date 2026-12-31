"""Samochód jako zestaw: skorupa nadwozia, szyby, podwozie, felgi, opony z TPU i drobnica. Wymaga FreeCAD.

Układ: przód zderzaka w x = 0, x rośnie do tyłu, y w prawo od osi samochodu, jezdnia w z = 0.
Kształt pochodzi z tabeli wymiarów oryginału (np. syrena_wymiary.py):
- dół nadwozia to gładka bryła przez przekroje, których punkty interpolują się z tabel wzdłuż x,
- maska i bagażnik to węższe garby wtopione w dół, więc przy błotnikach zostaje prawdziwa krawędź,
- kabina składa się z poziomic: na każdej wysokości podany jest przód, tył i szerokość.

Podział na części jest taki, żeby nic nie trzeba było malować: szyby to osobny czarny blok
wsuwany od dołu w okna, a lampy, zderzaki i krata wchodzą w gniazda w skorupie.
"""
from dataclasses import dataclass
import math

import Part

from ..bryly import V, obrys, plyta, pudlo, scal, walec, wytnij
from ..jezyk import T
from ..samochod import WKRET
from ..uklad import PRETY
from ..zestaw import Kupne, Zestaw, liczba, liczba_j
from .tabor import Miara

__all__ = ['Wzor', 'Budowa', 'zbuduj', 'dol', 'garb', 'kabina', 'rowek_boczny', 'wstawka', 'zderzak']


@dataclass(frozen=True)
class Wzor:
    """Wymiary oryginału w milimetrach."""
    dlugosc: float
    osie: tuple                 # x osi przedniej i tylnej
    rozstaw_kol: tuple
    kolo: float                 # średnica opony
    opona: float                # szerokość opony
    felga: float                # promień osadzenia opony
    dol: object                 # funkcja x → punkty (y, z) połowy przekroju dołu, od spodu do wierzchu
    promienie: tuple            # promienie w tych punktach
    wierzch: int                # ile ostatnich punktów należy do wierzchu
    stacje: tuple               # położenia przekrojów dołu
    garby: tuple                # maska i bagażnik: tabele (x, półszerokość, spód, wierzch, promień)
    kabina: tuple               # (z, x przodu, x tyłu, półszerokość z przodu, z tyłu, promień z przodu, z tyłu)
    cokol: tuple                # poziomica pod kabiną, rozchodząca się w nadwozie; tylko na zewnątrz
    okna: tuple                 # obrysy boczne (x, z) i promień naroży
    szyby: tuple                # przednia i tylna: obrys (y, z), promień, x od, x do
    luki: tuple                 # wykroje kół (x, z)
    nadkole: float              # promień wnętrza nadkola
    bok: float                  # półszerokość nadwozia przy kołach
    skora_boku: float           # grubość poszycia przy kołach
    podloga: tuple              # płyta podwozia: x od, x do, półszerokość
    slup: tuple                 # wnętrze kabiny na podwoziu: x od, x do, półszerokość
    wkrety: tuple               # x wkrętów
    kolory: dict


class Budowa:
    """Przelicznik wymiarów i grubości, które w małej skali muszą urosnąć."""

    def __init__(self, w, l, luz, os_mm):
        m = self.m = Miara(l / w.dlugosc, luz)
        self.w, self.k, self.luz = w, m.k, luz
        self.g = m.detal(26, 1.2)               # grubość ścianki kabiny
        r = m(w.kolo / 2)
        self.os = next((p for p in PRETY if p <= min(os_mm, 0.45 * r) + 1e-6), PRETY[-1])
        self.zapas = max(1.0, m(38))            # materiał nad i pod osią
        self.z0, self.z1 = (r + s * (self.os / 2 + luz + self.zapas) for s in (-1, 1))


# ---------------------------------------------------------------- powierzchnie

def _przekroj(b, x, skora):
    """Zarys poprzeczny dołu nadwozia w miejscu x, pomniejszony o skórę."""
    w, m = b.w, b.m
    polowa = w.dol(min(max(x, w.stacje[0]), w.stacje[-1]))
    n = len(polowa)
    punkty = []
    for i, (y, z) in enumerate(polowa):
        # Spód idzie w górę, wierzch w dół, a boki do środka.
        dz = skora if i == 0 else -skora if i >= n - w.wierzch else 0.0
        punkty.append((max(m(y) - skora, 0.05), m(z) + dz))
    prawa = [V(m(x), y, z) for y, z in punkty]
    lewa = [V(m(x), -y, z) for y, z in reversed(punkty)]
    r = [m(q) for q in w.promienie]
    return obrys(prawa + lewa, r + r[::-1])


def dol(b, skora=0.0):
    x = list(b.w.stacje)
    s = skora / b.k
    x[0], x[-1] = x[0] + s, x[-1] - s
    return Part.makeLoft([_przekroj(b, q, skora) for q in x], True, False)


def garb(b, tabela, skora=0.0):
    m, s = b.m, skora / b.k
    druty = []
    for i, (x, y, z0, z1, r) in enumerate(tabela):
        x += s if i == 0 else -s if i == len(tabela) - 1 else 0.0
        y, z1 = y - s, z1 - s
        rogi = [V(m(x), sy * m(y), m(z)) for sy, z in ((-1, z0), (1, z0), (1, z1), (-1, z1))]
        druty.append(obrys(rogi, [0.0, 0.0, m(r), m(r)]))
    return Part.makeLoft(druty, True, False)


def kabina(b, skora=0.0, szyb=False):
    """Kabina z poziomic; powierzchnie prostokreślne, więc szyby wychodzą proste jak w oryginale.

    szyb przedłuża bryłę pionowo do jezdni: to droga, którą blok szyb wchodzi od spodu. Jedna bryła
    zamiast dwóch, bo osobny szyb stykał się z kabiną na setne milimetra i siatka wychodziła nieszczelna.
    """
    m, druty = b.m, []
    poziomice = b.w.kabina if skora else (b.w.cokol, *b.w.kabina[1:])
    if szyb:
        poziomice = ((0.0, *poziomice[0][1:]), *poziomice)
    ostatnia = len(poziomice) - 1
    for i, (z, x0, x1, w0, w1, r0, r1) in enumerate(poziomice):
        # Szyby są pochylone, więc poziomo ścianka jest grubsza niż prostopadle do szkła.
        a = 1.45 * skora
        zz = m(z) - (skora if i == ostatnia else skora * _udzial_dachu(b, z))
        rogi = [V(m(x0) + a, -m(w0) + skora, zz), V(m(x0) + a, m(w0) - skora, zz), V(m(x1) - a, m(w1) - skora, zz), V(m(x1) - a, -m(w1) + skora, zz)]
        druty.append(obrys(rogi, [m(r0), m(r0), m(r1), m(r1)]))
    return Part.makeLoft(druty, True, True)


def _udzial_dachu(b, z):
    """Jak bardzo poziomica należy już do dachu: 0 przy szybach, 1 na szczycie."""
    gora, dolna = b.w.kabina[-1][0], b.w.kabina[-1][0] - 85.0
    return min(1.0, max(0.0, (z - dolna) / (gora - dolna)))


# ---------------------------------------------------------------- szczegóły

def rowek_boczny(b, punkty, szer, wnetrza, zamkniety=False):
    """Rowek na obu bokach nadwozia wzdłuż łamanej (x, z); głębokość odcinają bryły pomniejszone o rowek."""
    m, d = b.m, b.m(1200)
    pary = zip(punkty, punkty[1:] + punkty[:1] if zamkniety else punkty[1:])
    formy = []
    for (x0, z0), (x1, z1) in pary:
        dl = math.hypot(x1 - x0, z1 - z0)
        t, n = ((x1 - x0) / dl, (z1 - z0) / dl), (-(z1 - z0) / dl, (x1 - x0) / dl)
        s = szer / 2
        rogi = [(x0 - t[0] * s * a + n[0] * s * c, z0 - t[1] * s * a + n[1] * s * c) if a > 0 else
                (x1 + t[0] * s + n[0] * s * c, z1 + t[1] * s + n[1] * s * c) for a, c in ((1, -1), (0, -1), (0, 1), (1, 1))]
        formy.append(plyta([V(m(x), -d, m(z)) for x, z in rogi], V(0, 2 * d, 0)))
    suma = scal(formy) if len(formy) > 1 else formy[0]
    return suma.cut(wnetrza)


def wstawka(b, x, kier, zarys, promien, wystaje, glebokosc):
    """(część, gniazdo) o zarysie (y, z) na czole nadwozia; kier −1 = przód, 1 = tył."""
    m, luz = b.m, b.luz
    xz, gl = m(x) + kier * m(wystaje), m.detal(glebokosc, 1.4)
    dl = m(wystaje) + gl

    def bryla(o, zapas):
        p = [V(xz + kier * zapas, m(y) + _znak(y, zarys, 0) * o, m(z) + _znak(z, zarys, 1) * o) for y, z in zarys]
        return plyta(p, V(-kier * (dl + zapas + (luz if zapas else 0.0)), 0, 0), m(promien))
    # Gniazdo jest otwarte na zewnątrz, bo zaokrąglony narożnik nadwozia bywa wyżej niż lico wstawki.
    return bryla(0.0, 0.0), bryla(luz, m(90))


def zderzak(b, zarys, wysokosci, przod, kolek=300.0):
    """(listwa z dwoma wpustami, gniazda) z zarysu w planie; drukuje się na płasko."""
    m, w = b.m, b.w
    x0, s = (0.0, 1) if przod else (w.dlugosc, -1)
    zewn, wewn = zarys
    prawa = [(x, y) for x, y in zewn] + [(x, y) for x, y in wewn]
    obwod = prawa + [(x, -y) for x, y in reversed(prawa)]
    z0, h = m(wysokosci[0]), max(m(wysokosci[1] - wysokosci[0]), 1.4)
    listwa = plyta([V(m(x0 + s * x), m(y), z0) for x, y in obwod], V(0, 0, h), m(120))
    grubosc = wewn[-1][0]
    od, do = sorted((m(x0 + s * grubosc * 0.6), m(x0 + s * (grubosc + 150))))
    zw, hw = z0 + 0.15 * h, 0.7 * h
    if od < m(w.podloga[1]) + b.luz and do > m(w.podloga[0]) - b.luz and zw < b.z1 + 2 * b.luz + 0.1:
        # W małej skali płyta podwozia grubieje i sięga wyżej niż w oryginale; gdy zachodzi pod wpust, wpust zaczyna się nad nią.
        zw = b.z1 + 2 * b.luz + 0.1
        hw = max(0.8, z0 + 0.85 * h - zw)
    wpusty = [pudlo(od, k * m(kolek) - m(40), zw, do - od, m(80), hw) for k in (-1, 1)]
    gniazda = [pudlo(od - 1, k * m(kolek) - m(40) - b.luz, zw - b.luz, do - od + 1 + b.luz, m(80) + 2 * b.luz, hw + 2 * b.luz)
               if przod else pudlo(od - b.luz, k * m(kolek) - m(40) - b.luz, zw - b.luz, do - od + 1 + b.luz, m(80) + 2 * b.luz,
                                   hw + 2 * b.luz) for k in (-1, 1)]
    return listwa, wpusty, gniazda


def _znak(v, zarys, i):
    """Po której stronie środka zarysu leży współrzędna: tak odsuwa się naroże na zewnątrz."""
    srodek = sum(p[i] for p in zarys) / len(zarys)
    return math.copysign(1.0, v - srodek) if abs(v - srodek) > 1e-6 else 0.0


# ---------------------------------------------------------------- koła

def felga(b, rowki=0):
    """Felga z kołpakiem; oś w Z, licem do góry, więc drukuje się tyłem na stole."""
    m, w = b.m, b.w
    r, s = m(w.felga), 0.86 * m(w.opona)
    kolnierz, gl, denko = m.detal(14, 0.5), m.detal(30, 0.6), m.detal(52, 1.1)
    # Kołnierz trzyma oponę od lica, a stożek 45° pod nim nie potrzebuje podpór.
    zarys = [(0, 0), (r, 0), (r, s - kolnierz - m.detal(8, 0.4)), (r + kolnierz, s - m.detal(8, 0.4)), (r + kolnierz, s),
             (r - m.detal(10, 0.5), s), (0.86 * r, s - gl), (0.52 * r, s - gl), (0.44 * r, s - 0.45 * gl), (0.2 * r, s - 0.1 * gl), (0, s - 0.1 * gl)]
    bryla = Part.Face(Part.makePolygon([V(x, 0, z) for x, z in zarys + zarys[:1]])).revolve(V(), V(0, 0, 1), 360)
    for i in range(rowki):
        # Otwory chłodzące między kołpakiem a wieńcem.
        a = math.tau * (i + 0.5) / rowki
        bryla = bryla.cut(walec(0.085 * r, gl, 0.69 * r * math.cos(a), 0.69 * r * math.sin(a), s - gl - m.detal(14, 0.4), (0, 0, 1)))
    return bryla.cut(Part.makeCylinder(b.os / 2 + b.luz, s - denko))


def opona(b):
    """Opona z TPU: boki pod 45° przy barkach i rowki V, więc drukuje się na leżąco bez podpór."""
    m, w = b.m, b.w
    r0, r1, s = m(w.felga) + 0.05, m(w.kolo / 2), m(w.opona)
    kolnierz, f = m.detal(14, 0.5), m.detal(8, 0.4)
    bark = 0.24 * s
    zc = 0.93 * s - f - kolnierz - 0.07 * s     # tu felga przechodzi w stożek kołnierza
    zarys = [(r0, 0), (r1 - bark, 0), (r1, bark), (r1, s - bark), (r1 - bark, s), (r0 + kolnierz + 0.25 * bark, s),
             (r0 + kolnierz + 0.05, zc + 0.07 * s + kolnierz + 0.02), (r0, zc + 0.07 * s - 0.05)]
    pierscien = lambda p: Part.Face(Part.makePolygon([V(x, 0, q) for x, q in p + p[:1]])).revolve(V(), V(0, 0, 1), 360)
    gl = min(m.detal(9, 0.4), 0.3 * bark)
    rowki = [pierscien([(r1 + 0.1, q - gl - 0.1), (r1 + 0.1, q + gl + 0.1), (r1 - gl, q)]) for q in (0.38 * s, 0.62 * s)]
    return pierscien(zarys).cut(rowki)


def _na_osi(b, bryla, x, rozstaw, strona, od):
    """Obraca część koła licem na zewnątrz i stawia przy osi; „od” to odległość jej tyłu od boku opony od środka."""
    m, w = b.m, b.w
    kopia = bryla.copy()
    kopia.rotate(V(), V(1, 0, 0), -90 * strona)
    y = m(rozstaw / 2 - w.opona / 2) + od
    kopia.translate(V(m(x), strona * y, m(w.kolo / 2)))
    return kopia


def _dodaj_kola(b, zestaw, rowki):
    m, w = b.m, b.w
    f, o = felga(b, rowki), opona(b)
    nazwy = []
    for i, (x, rozstaw) in enumerate(zip(w.osie, w.rozstaw_kol)):
        for j, strona in enumerate((-1, 1)):
            n = 2 * i + j + 1
            zestaw.dodaj(f'Felga {n}', _na_osi(b, f, x, rozstaw, strona, 0.07 * m(w.opona)), rodzaj='Felga', kolor=w.kolory['felga'],
                         rozsun=(0, strona * m(420), 0))
            zestaw.dodaj(f'Opona {n}', _na_osi(b, o, x, rozstaw, strona, 0.0), rodzaj='Opona', kolor=(0.07, 0.07, 0.07), druk='opona',
                         rozsun=(0, strona * m(260), 0), pion=1)
            nazwy += [f'Opona {n}', f'Felga {n}']
        dl = int(2 * (m(rozstaw / 2 - w.opona / 2) + 0.07 * m(w.opona) + 0.86 * m(w.opona) - m.detal(52, 1.1)) - 0.5)
        zestaw.kupne.append(Kupne(f'Pręt Ø{liczba(b.os)} mm, odcinek {dl} mm (oś {"przednia" if i == 0 else "tylna"})', 1, T('utnij z jednego pręta'),
                                  walec(b.os / 2, dl, m(x), -dl / 2, m(w.kolo / 2)), (0, 0, 0), 'Podwozie'))
    return nazwy


# ---------------------------------------------------------------- podwozie i skorupa

def _nadkola(b, zapas=0.0):
    """Wnętrza nadkoli: od wewnętrznej strony opony do skóry nadwozia, otwarte w dół."""
    m, w = b.m, b.w
    r, formy = m(w.nadkole) + zapas, []
    for x, rozstaw in zip(w.osie, w.rozstaw_kol):
        y0, y1 = m(rozstaw / 2 - w.opona / 2) - max(m(30), 0.7) - zapas, m(w.bok) - max(1.2, m(w.skora_boku))
        for s in (-1, 1):
            formy.append(scal([walec(r, y1 - y0, m(x), s * y0, m(w.kolo / 2), (0, s, 0)),
                               pudlo(m(x) - r, min(s * y0, s * y1), -m(50), 2 * r, y1 - y0, m(w.kolo / 2 + 50))]))
    return formy


def _wykroje(b):
    """Wykroje kół w poszyciu, po jednym na oba boki."""
    m, w = b.m, b.w
    d = m(1200)
    formy = []
    for luk, rozstaw in zip(w.luki, w.rozstaw_kol):
        y0 = m(rozstaw / 2)
        for s in (-1, 1):
            formy.append(plyta([V(m(x), s * y0, m(z)) for x, z in luk], V(0, s * (d - y0), 0), m(35)))
    return formy


def _podwozie(b):
    """Płyta z osiami i słupem, który podpiera blok szyb i zamyka wnętrze nadkoli."""
    m, w = b.m, b.w
    x0, x1, y = w.podloga
    sx0, sx1, sy = w.slup
    zb = m(w.kabina[0][0])
    plyta_ = pudlo(m(x0), -m(y), b.z0, m(x1 - x0), 2 * m(y), b.z1 - b.z0)
    slup = pudlo(m(sx0), -m(sy), b.z0, m(sx1 - sx0), 2 * m(sy), zb - b.z0 - b.luz)
    osie = [walec(b.os / 2 + b.luz, m(2000), m(x), -m(1000), m(w.kolo / 2)) for x in w.osie]
    return scal([plyta_, slup]).cut(_nadkola(b, 0.0) + osie)


def _wneka(b):
    """Miejsce w skorupie na płytę podwozia."""
    m, luz = b.m, b.luz
    x0, x1, y = b.w.podloga
    return pudlo(m(x0) - luz, -m(y) - luz, -m(100), m(x1 - x0) + 2 * luz, 2 * (m(y) + luz), b.z1 + luz + m(100))


def _okna(b):
    m, w, d = b.m, b.w, b.m(1200)
    formy = [plyta([V(m(x), -d, m(z)) for x, z in p], V(0, 2 * d, 0), m(r)) for p, r in w.okna]
    formy += [plyta([V(m(x0), m(y), m(z)) for y, z in p], V(m(x1 - x0), 0, 0), m(r)) for p, r, x0, x1 in w.szyby]
    return formy


def _polacz(b, podwozie, zestaw):
    """(podwozie z przelotami, gniazda w nadwoziu) na dwa wkręty od spodu."""
    m, w = b.m, b.w
    gniazda, przeloty = [], []
    for x in w.wkrety:
        przeloty += [walec(WKRET.przelot / 2, m(400), m(x), 0, 0, (0, 0, 1)), walec(WKRET.leb / 2, b.z1 - 1.6, m(x), 0, 0, (0, 0, 1))]
        gniazda.append(walec(WKRET.otwor / 2, WKRET.dlugosc - 0.6, m(x), 0, b.z1, (0, 0, 1)))
    zestaw.kupne.append(Kupne(WKRET.nazwa, 2, T('łączy podwozie z nadwoziem')))
    return podwozie.cut(przeloty), gniazda


def _skorupa(b, s, gniazda):
    """Nadwozie z miejscem na podwozie, blok szyb, koła, wkręty i doklejane szczegóły."""
    rdzen = kabina(b, b.g - b.luz, szyb=True)
    # Cięcia idą w częściach składowych, a sumowanie na końcu: po zsumowaniu gładkich brył jądro częściej się myli.
    formy = [_wneka(b), rdzen] + _nadkola(b) + _wykroje(b) + gniazda + [g for c in s['czesci'] for g in c[3]]
    skladniki = [dol(b)] + [garb(b, t) for t in b.w.garby] + list(s.get('dodatki', []))
    skladniki = [wytnij(q, formy + s['rowki']) for q in skladniki]
    skladniki.append(wytnij(kabina(b), [rdzen] + _okna(b) + list(s.get('kabina', []))))
    return max(scal(skladniki).Solids, key=lambda q: q.Volume)


def zbuduj(w, l, luz, os_mm, szczegoly, rowki_felgi=0):
    """Zestaw samochodu o długości l.

    szczegoly(b) zwraca słownik: 'rowki' (bryły do wycięcia z dołu i garbów), 'dodatki' (bryły dodane do dołu),
    'kabina' (rowki w kabinie) i 'czesci': (nazwa, rodzaj, bryła, gniazdo, kolor, rozsunięcie, opis grupy).
    """
    b = Budowa(w, l, luz, os_mm)
    m, z = b.m, Zestaw()
    s = szczegoly(b)
    podwozie = _podwozie(b)
    podwozie, gniazda = _polacz(b, podwozie, z)
    nadwozie = _skorupa(b, s, gniazda)
    szyby = kabina(b, b.g)

    kola = _dodaj_kola(b, z, rowki_felgi)
    z.dodaj('Podwozie', podwozie, kolor=w.kolory['podwozie'])
    z.krok(('Podwozie', *kola), T('Naciągnij opony z TPU na felgi od tyłu, aż oprą się o kołnierz. Osie Ø{0} mm przełóż przez podwozie i wklej na końcach koła, kołpakiem na zewnątrz, z półmilimetrowym luzem. Osi nie klej do podwozia: mają się obracać.').format(liczba_j(b.os)))
    h = m(w.kabina[-1][0])
    z.dodaj('Nadwozie', nadwozie, kolor=w.kolory['nadwozie'], rozsun=(0, 0, 1.5 * h))
    z.dodaj('Szyby', szyby, kolor=(0.10, 0.12, 0.14), rozsun=(0, 0, 0.6 * h))
    z.krok(('Nadwozie', 'Szyby'), T('Wsuń czarny blok szyb od dołu w kabinę, aż jego boki ukażą się w oknach. Nałóż nadwozie na podwozie '
           'i skręć od spodu dwoma wkrętami Ø2×10 mm.'))
    grupy = {}
    for nazwa, rodzaj, bryla, gniazdo, kolor, rozsun, opis in s['czesci']:
        z.dodaj(nazwa, bryla, rodzaj=rodzaj, kolor=kolor, rozsun=rozsun)
        grupy.setdefault(opis, []).append(nazwa)
    for opis, nazwy in grupy.items():
        z.krok(nazwy, opis)
    return z
