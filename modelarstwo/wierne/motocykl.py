"""Części wspólne motocykli: rury, koła ze szprychami, opony z TPU, błotniki, zbiornik i dzielenie na połowy. Wymaga FreeCAD.

Punkty podaje się w układzie tabeli wymiarów oryginału (x do przodu od osi tylnej, z od jezdni),
a Budowa.p zamienia je na układ modelu: przód opony w x = 0, x rośnie do tyłu, y w prawo.
Części leżące w płaszczyźnie symetrii dzielą się na połowy drukowane płaską stroną na stole.
"""
import math

import Part

from ..bryly import V, krzywa, luk_naroza, plyta, pudlo, scal, superelipsa, walec, zaokraglij
from ..ciecie import dodaj_kolki
from ..jezyk import T, Tn
from ..laczenie import polacz_kolkami
from ..profile import lagodnie
from ..uklad import PRETY
from ..zestaw import Kupne, liczba
from .tabor import Miara

__all__ = ['Motocykl', 'przekroje_zbiornika', 'odchylony', 'od_kola', 'slady', 'jedna', 'najwieksza', 'kula', 'rura', 'lamana', 'gieta', 'walek', 'wal', 'plyt', 'strona',
           'lustro', 'obie', 'za_linia', 'pasek', 'styczne', 'oblo', 'wzdluz', 'szparunek', 'odsun', 'wycinek',
           'blotnik', 'polowa_obreczy', 'piasta', 'kolki_piasty', 'lewa_polowa', 'opona', 'beben', 'polowki',
           'para', 'dwie_strony', 'pret', 'dodaj_kolo', 'na_osi_cylindra', 'obwiednia_cylindra', 'zebrowany_cylinder',
           'glowica_silnika', 'gaznik_poziomy', 'krociec_gaznika', 'podnozek_kierowcy', 'pret_podnozka',
           'podstawka_centralna']


class Motocykl:
    """Wymiary w milimetrach modelu, zależne od skali i od najmniejszego szczegółu, jaki da się wydrukować.

    tabela to moduł z wymiarami oryginału: PUNKTY, MIARY i ZBIORNIK. Szerokości liczy się od opony na
    zewnątrz, bo w małej skali ścianki grubieją i każda następna część musi się odsunąć.
    """

    def __init__(self, tabela, k, luz, os_mm, kolory):
        self.T, self.kolory = tabela, kolory
        m = self.m = Miara(k, luz)
        self.k, self.luz = k, luz
        self.r = self.P('os_tylna')[1]
        self.xt = self.P('os_przednia')[0] + self.r     # oś tylna w układzie modelu
        self.rt, self.rb = m.detal(self.M('rury_ramy'), 1.1), m.detal(self.M('rury_tylne'), 1.0)
        self.os = next((p for p in PRETY if p <= min(os_mm, max(1.0, m(26))) + 1e-6), PRETY[-1])
        self.ro = self.os / 2 + luz
        self.yo, self.yr = m(self.M('opona_szer') / 2), m(self.M('obrecz_szer') / 2)
        self.tf = m.detal(3, 0.8)                       # blacha błotnika
        self.yf = self.yo + max(m(18), 0.9) + self.tf

    def P(self, nazwa):
        return self.T.PUNKTY[nazwa][0]

    def M(self, nazwa):
        return self.T.MIARY[nazwa][0]

    def p(self, x, z, y=0.0):
        return V(self.m(self.xt - x), y, self.m(z))


def odchylony(kierunek, kat):
    """Kierunek z płaszczyzny symetrii po odchyleniu wydechu o kat (radiany) wokół osi podłużnej."""
    return V(kierunek.x, -kierunek.z * math.sin(kat), kierunek.z * math.cos(kat))


def od_kola(b, katy, droga):
    """Kierunek zdejmowania błotnika: dwusieczna jego łuku, bo tylko tak oba końce mijają oponę."""
    kat = math.radians(sum(katy) / 2)
    return (-b.m(droga) * math.cos(kat), 0, b.m(droga) * math.sin(kat))


def slady(czesc, przeszkody, wektor, n=6):
    """Przeszkody przy części wraz ze śladem, jaki zostawiają w niej podczas zakładania od strony -wektor.

    Samo wycięcie przeszkody dałoby część, której nie da się nałożyć: pochyły pręt trzymałby ją jak haczyk.
    """
    p = czesc.BoundBox
    okolica = pudlo(p.XMin - 1, p.YMin - 1, p.ZMin - 1, p.XLength + 2, p.YLength + 2, p.ZLength + wektor.Length + 2)
    blisko = [q.common(okolica) for q in przeszkody]
    return [q.translated(wektor * (i / n)) for q in blisko if q.Solids for i in range(n + 1)]


def jedna(bryla):
    """Wynik części wspólnej bywa złożeniem z jedną bryłą; sumowanie takiego złożenia bywa odrzucane."""
    return bryla.Solids[0] if len(bryla.Solids) == 1 else bryla


def najwieksza(bryla):
    """Bez okruchów, które zostają za przeszkodą, gdy wycięcie dochodzi prawie do krawędzi części."""
    return max(bryla.Solids, key=lambda q: q.Volume)


def kula(r, p):
    """Kula w przegubie rur, o włos większa od rury: kula styczna do walca wzdłuż okręgu potrafi zepsuć sumę brył."""
    return Part.makeSphere(1.03 * r, p)


def rura(b, a, c, r, y=0.0):
    p, q = b.p(a[0], a[1], y), b.p(c[0], c[1], y)
    return scal([Part.makeCylinder(r, (q - p).Length, p, q - p), kula(r, p), kula(r, q)])


def lamana(b, punkty, r, y=0.0):
    return scal([rura(b, a, c, r, y) for a, c in zip(punkty, punkty[1:])])


def gieta(b, punkty, r, y=0.0, promien=60.0):
    """Rura gięta łukami: odcinki proste i łuki styczne, jak z giętarki, bez załamań na kolankach."""
    p = [b.p(q[0], q[1], y) for q in punkty]
    krawedzie, od = [], p[0]
    for i in range(1, len(p) - 1):
        do, srodek, dalej = luk_naroza(p[i - 1], p[i], p[i + 1], b.m(promien))
        if (do - od).Length > 1e-4:
            krawedzie.append(Part.makeLine(od, do))
        krawedzie.append(Part.Arc(do, srodek, dalej).toShape())
        od = dalej
    krawedzie.append(Part.makeLine(od, p[-1]))
    rura = Part.BRepOffsetAPI.MakePipeShell(Part.Wire(krawedzie))
    rura.setTransitionMode(2)
    rura.add(Part.Wire(Part.makeCircle(r, p[0], p[1] - p[0])))
    rura.build()
    rura.makeSolid()
    for zapas in (1.0, 1.03, 0.98, 1.06):
        # Kula na końcu rury potrafi się z nią nie zrosnąć; zmiana promienia o parę setnych milimetra zawsze pomagała.
        suma = scal([rura.shape(), kula(zapas * r, p[0]), kula(zapas * r, p[-1])])
        if len(suma.Solids) == 1:
            return suma
    raise ValueError(T('Nie udało się zgiąć rury. Zmień długość modelu o milimetr.'))


def walek(b, a, c, r, y=0.0):
    """Walec o płaskich końcach między punktami tabeli."""
    p, q = b.p(a[0], a[1], y), b.p(c[0], c[1], y)
    return Part.makeCylinder(r, (q - p).Length, p, q - p)


def wal(b, pkt, r, y0, y1):
    """Walec poprzeczny w punkcie tabeli."""
    return walec(r, y1 - y0, b.m(b.xt - pkt[0]), y0, b.m(pkt[1]))


def plyt(b, punkty, y0, y1, zaokr=0.0):
    return plyta([b.p(x, z, y0) for x, z in punkty], V(0, y1 - y0, 0), zaokr)


def strona(b, bryla, s, y0=0.0):
    """Część bryły po stronie s (±1) płaszczyzny y = s·y0."""
    d = b.m(4000)
    return jedna(bryla.common(pudlo(-d, y0 if s > 0 else -y0 - d, -d, 3 * d, d, 3 * d)))


def lustro(bryla):
    return bryla.mirror(V(0, 0, 0), V(0, 1, 0))


def obie(bryla):
    return [bryla, lustro(bryla)]


def za_linia(b, a, c, odsun, usuwany):
    """Graniastosłup po tej stronie prostej a–c (odsuniętej o odsun), po której leży punkt „usuwany”.

    Odcina nim spód części drukowanych na leżąco: okrągła rura dotyka stołu tylko linią.
    """
    dl = math.hypot(c[0] - a[0], c[1] - a[1])
    d, n = ((c[0] - a[0]) / dl, (c[1] - a[1]) / dl), (-(c[1] - a[1]) / dl, (c[0] - a[0]) / dl)
    if (usuwany[0] - a[0]) * n[0] + (usuwany[1] - a[1]) * n[1] < 0:
        n = (-n[0], -n[1])
    q, h = (a[0] + odsun * n[0], a[1] + odsun * n[1]), 3000.0
    rogi = [(q[0] - h * d[0], q[1] - h * d[1]), (q[0] + h * d[0], q[1] + h * d[1]),
            (q[0] + h * d[0] + h * n[0], q[1] + h * d[1] + h * n[1]), (q[0] - h * d[0] + h * n[0], q[1] - h * d[1] + h * n[1])]
    return plyt(b, rogi, -b.m(2000), b.m(2000))


def pasek(b, a, c, szer, y0, y1):
    """Płaskownik między punktami tabeli."""
    dl = math.hypot(c[0] - a[0], c[1] - a[1])
    n = (-(c[1] - a[1]) / dl * szer / 2, (c[0] - a[0]) / dl * szer / 2)
    return plyt(b, [(a[0] + n[0], a[1] + n[1]), (c[0] + n[0], c[1] + n[1]), (c[0] - n[0], c[1] - n[1]), (a[0] - n[0], a[1] - n[1])], y0, y1)


def styczne(c1, r1, c2, r2):
    """Czworokąt między dwoma okręgami: punkty styczności wspólnych stycznych zewnętrznych."""
    d = math.hypot(c2[0] - c1[0], c2[1] - c1[1])
    e, f = ((c2[0] - c1[0]) / d, (c2[1] - c1[1]) / d), (-(c2[1] - c1[1]) / d, (c2[0] - c1[0]) / d)
    ne = (r1 - r2) / d
    nf = math.sqrt(1 - ne * ne)
    gora, dol = (ne * e[0] + nf * f[0], ne * e[1] + nf * f[1]), (ne * e[0] - nf * f[0], ne * e[1] - nf * f[1])
    return [(c1[0] + r1 * gora[0], c1[1] + r1 * gora[1]), (c2[0] + r2 * gora[0], c2[1] + r2 * gora[1]),
            (c2[0] + r2 * dol[0], c2[1] + r2 * dol[1]), (c1[0] + r1 * dol[0], c1[1] + r1 * dol[1])]


def oblo(b, przekroje):
    return Part.makeLoft([superelipsa(b.m(b.xt - x), b.m(y), b.m(z0), b.m(z1), n) for x, y, z0, z1, n in przekroje], True, False)


def wzdluz(p, kier, ile):
    return (p[0] + kier[0] * ile, p[1] + kier[1] * ile)


def przekroje_zbiornika(b, n=17):
    """Przekroje zbiornika zagęszczone ku końcom, gdzie obły zarys zakręca najszybciej."""
    gora, dol, bok = b.T.ZBIORNIK['gora'], b.T.ZBIORNIK['dol'], b.T.ZBIORNIK['bok']
    x0, x1 = gora[0][0], gora[-1][0]
    for i in range(n):
        x = (x0 + x1) / 2 - (x1 - x0) / 2 * math.cos(math.pi * i / (n - 1))
        yield x, lagodnie(bok, x), lagodnie(dol, x), lagodnie(gora, x), b.T.ZBIORNIK['wykladnik']


def szparunek(b):
    """Rowek pod malowaną linię na bokach zbiornika; równej głębokości, bo odcina go zbiornik pomniejszony o rowek."""
    gl, szer = b.m.rowek / b.k, b.m.detal(6, 0.5) / b.k
    rdzen = oblo(b, [(x, y - gl, z0 + gl, z1 - gl, n) for x, y, z0, z1, n in przekroje_zbiornika(b) if y > 1.5 * gl])
    tarcze = [Part.Face(Part.Wire(krzywa([b.p(x, z, -b.m(300)) for x, z in odsun(b.T.ZBIORNIK['linia'], o)], zamknieta=True)))
              .extrude(V(0, b.m(600), 0)) for o in (szer / 2, -szer / 2)]
    return tarcze[0].cut([tarcze[1], rdzen])


def odsun(punkty, o):
    """Zamknięty zarys odsunięty na zewnątrz o o milimetrów oryginału."""
    n, wynik = len(punkty), []
    znak = math.copysign(1, sum(punkty[i - 1][0] * punkty[i][1] - punkty[i][0] * punkty[i - 1][1] for i in range(n)))
    for i in range(n):
        (x0, z0), (x1, z1) = punkty[i - 1], punkty[(i + 1) % n]
        dl = math.hypot(x1 - x0, z1 - z0)
        wynik.append((punkty[i][0] + znak * o * (z1 - z0) / dl, punkty[i][1] - znak * o * (x1 - x0) / dl))
    return wynik


def wycinek(b, srodek, katy):
    """Klin wokół osi koła; kąty w układzie tabeli, od przodu przez górę."""
    c, d = b.p(*srodek), b.m(1500)
    kat = [math.radians(katy[0] + (katy[1] - katy[0]) * i / 12) for i in range(13)]
    rogi = [V(c.x, -b.m(500), c.z)] + [V(c.x - d * math.cos(a), -b.m(500), c.z + d * math.sin(a)) for a in kat]
    return plyta(rogi, V(0, b.m(1000), 0))


def blotnik(b, srodek, promien, katy, ogon=None):
    """Głęboki błotnik: blacha nad oponą i boki schodzące na koło.

    ogon: (zewnętrzny, wewnętrzny) koniec błotnika, który za łukiem biegnie dalej prosto, po stycznej.
    """
    c, rz = b.p(*srodek), b.m(promien)
    zewn = zaokraglij(walec(rz, 2 * b.yf, c.x, -b.yf, c.z), 0.42 * b.yf, lambda e: e.Closed)
    wewn = zaokraglij(walec(rz - b.tf, 2 * (b.yf - b.tf), c.x, -b.yf + b.tf, c.z), max(0.2, 0.42 * b.yf - b.tf), lambda e: e.Closed)
    skorupa = zewn.cut([wewn, walec(b.m(b.M('falbana')), 2 * b.yf + 2, c.x, -b.yf - 1, c.z)])
    luk = jedna(skorupa.common(wycinek(b, srodek, katy)))
    return jedna(scal([luk, _ogon_blotnika(b, skorupa, srodek, katy[1], ogon)])) if ogon else luk


def _ogon_blotnika(b, skorupa, srodek, kat, konce):
    """Prosty koniec błotnika: przekrój z końca łuku przesunięty po stycznej i ścięty między podanymi punktami."""
    a, c, d = math.radians(kat), b.p(*srodek), b.m(1000)
    promien, styczna = V(-math.cos(a), 0, math.sin(a)), V(math.sin(a), 0, math.cos(a))
    rogi = [c + promien * i * d + V(0, j * d, 0) for i, j in ((0, -1), (1, -1), (1, 1), (0, 1))]
    przekroj = max(skorupa.common(Part.Face(Part.makePolygon(rogi + rogi[:1]))).Faces, key=lambda q: q.Area)
    # Dokładnie od końca łuku: nakładka choćby o włos daje dwie prawie pokrywające się blachy i nieszczelną siatkę.
    prosty = przekroj.extrude(styczna * b.m(260))
    return jedna(prosty.cut(za_linia(b, *konce, 0.0, (konce[0][0], konce[0][1] - 400))))


def polowa_obreczy(b, srodek):
    """Prawa połowa koła: pół obręczy z rantem, 18 szprych w jednej płaszczyźnie i pół piasty.

    Drukuje się zewnętrzną stroną na stole, więc szprychy leżą na nim całe. Druga połowa to ta
    sama część odwrócona; wzór szprych jest obrócony o 5°, więc po odwróceniu szprychy obu połów
    mijają się o 10°, a kołki jednej trafiają w gniazda drugiej.
    """
    m, c = b.m, b.p(*srodek)
    rw, rd, rz, yr = m(b.M('obrecz_wewn')), m(b.M('obrecz_dno')), m(b.M('obrecz_zewn')), b.yr
    rw = min(rw, rd - 1.0)
    tr, ts, ws = m.detal(7, 0.8), max(0.6, m(5)), max(0.6, m(4.5))
    zarys = [(rw, 0), (rd, 0), (rd, yr - tr), (rz, yr - tr), (rz, yr), (rw, yr)]
    punkty = [V(c.x + r, y, c.z) for r, y in zarys]
    czesci = [Part.Face(Part.makePolygon(punkty + punkty[:1])).revolve(V(c.x, 0, c.z), V(0, 1, 0), 360),
              walec(piasta(b), yr, c.x, 0, c.z), walec(m(66), 1.5 * ts, c.x, yr - 1.5 * ts, c.z)]
    rf = m(60)
    for i in range(9):
        for kat, zwrot in ((40 * i - 5, 60), (40 * i + 15, -60)):
            a, k = math.radians(kat), math.radians(kat + zwrot)
            p, q = (rf * math.cos(a), rf * math.sin(a)), ((rw + 0.3) * math.cos(k), (rw + 0.3) * math.sin(k))
            dl = math.hypot(q[0] - p[0], q[1] - p[1])
            szprycha = pudlo(0, yr - ts, -ws / 2, dl, ts, ws).rotated(V(0, 0, 0), V(0, 1, 0), math.degrees(math.atan2(-(q[1] - p[1]), q[0] - p[0])))
            czesci.append(szprycha.translated(V(c.x + p[0], 0, c.z + p[1])))
    bryla = scal(czesci)
    rk, pk, hk = kolki_piasty(b)
    if pk:
        miejsce = lambda kat: (c.x + rk * math.cos(math.radians(kat)), c.z + rk * math.sin(math.radians(kat)))
        bryla = scal([bryla] + [walec(pk, hk + 0.3, miejsce(k)[0], -hk, miejsce(k)[1]) for k in (50, 230)])
        bryla = bryla.cut([walec(pk + b.luz, hk + 0.4, miejsce(k)[0], -0.01, miejsce(k)[1]) for k in (-50, 130)])
    return bryla.cut(walec(b.ro, 3 * yr, c.x, -yr, c.z))


def piasta(b):
    return max(b.m(46), b.ro + 2.2)


def kolki_piasty(b):
    """Promień rozstawu, promień i wysokość kołków łączących połowy koła; bez miejsca w piaście zostaje sam klej."""
    pk = 0.75
    if piasta(b) - b.ro < 2 * pk + 2 * b.luz + 1.0:
        return 0.0, 0.0, 0.0
    return (piasta(b) + b.ro) / 2, pk, min(1.5, 0.5 * b.yr)


def lewa_polowa(b, prawa, srodek):
    c = b.p(*srodek)
    return prawa.rotated(V(c.x, 0, c.z), V(1, 0, 0), 180)


def opona(b, srodek):
    """Opona 3,00-19 z TPU: płaskie boki dają pewną pierwszą warstwę, stopka wchodzi między ranty obręczy."""
    m, c = b.m, b.p(*srodek)
    r0, r1 = m(b.M('obrecz_dno')) + 0.1, m(b.M('obrecz_zewn')) + 0.15
    yb, ymax, r4 = b.yr - m.detal(7, 0.8) - 0.05, b.yo, m(b.r)
    yc = 0.55 * ymax
    # Bark opony schodzi pod 45°, żeby drukarka ułożyła go bez podpór.
    r2, r3 = r1 + (ymax - yb), r4 - (ymax - yc)
    # Stopka jest ścięta z obu stron pod 45°, a rowki bieżnika mają przekrój V: opona leży w druku
    # na boku i żadna jej ściana nie wisi poziomo.
    sciecie = min(r1 - r0, 0.5 * yb)
    zarys = [(r0, -yb + sciecie), (r0 + sciecie, -yb), (r1, -yb), (r2, -ymax), (r3, -ymax), (r4, -yc), (r4, yc), (r3, ymax), (r2, ymax),
             (r1, yb), (r0 + sciecie, yb), (r0, yb - sciecie)]
    obrot = lambda pary: Part.Face(Part.makePolygon([V(c.x + r, y, c.z) for r, y in pary + pary[:1]])).revolve(V(c.x, 0, c.z), V(0, 1, 0), 360)
    gl = max(0.4, m(4))
    rowki = [obrot([(r4 + 0.2, y - gl - 0.2), (r4 + 0.2, y + gl + 0.2), (r4 - gl, y)]) for y in (-0.5 * yc, 0.5 * yc)]
    return obrot(zarys).cut(rowki)


def beben(b, srodek, grubosc, zebatka=False):
    """Prawa pokrywa piasty z bębnem hamulca; z prawej strony tylnego koła niesie też zębatkę."""
    m, c = b.m, b.p(*srodek)
    czesci = [walec(m(b.M('beben')), 0.55 * grubosc, c.x, b.yr, c.z),
              Part.makeCone(m(b.M('beben')), m(30), 0.45 * grubosc, V(c.x, b.yr + 0.55 * grubosc - 0.01, c.z), V(0, 1, 0))]
    if zebatka:
        czesci.append(walec(m(b.M('zebatka')), min(0.4 * grubosc, m.detal(8, 0.8)), c.x, b.yr, c.z))
    return scal(czesci).cut(walec(b.ro, 3 * grubosc, c.x, b.yr - grubosc, c.z))


def polowki(b, zestaw, nazwy, bryla, kolor, odsun, wspolny=(0.0, 0.0, 0.0), **opcje):
    """Dzieli bryłę w płaszczyźnie symetrii; połowy drukują się płaską stroną na stole i łączą kołkami."""
    lewa, prawa = strona(b, bryla, -1), strona(b, bryla, 1)
    lewa, prawa, kolki, srednica = polacz_kolkami(lewa, prawa, 1, 0.0, 3.0, b.luz)
    zestaw.dodaj(nazwy[0], lewa, kolor=kolor, rozsun=(wspolny[0], wspolny[1] - odsun, wspolny[2]), **opcje)
    kolki = dodaj_kolki(zestaw, [(k, srednica) for k in kolki], rozsun=wspolny)
    zestaw.dodaj(nazwy[1], prawa, kolor=kolor, rozsun=(wspolny[0], wspolny[1] + odsun, wspolny[2]), **opcje)
    return (nazwy[0], *kolki, nazwy[1])


def dwie_strony(czesci, otwory):
    """(prawa, lewa) bryła z tych samych składników.

    Lustrzane odbicie gotowej sumy bywa niepoprawną bryłą, a odbicia prostych składników są zawsze dobre.
    """
    prawa = jedna(scal(czesci).cut(otwory))
    lewa = lustro(prawa)
    return prawa, lewa if lewa.isValid() else jedna(scal([lustro(q) for q in czesci]).cut([lustro(q) for q in otwory]))


def para(zestaw, nazwy, prawa, kolor, odsun, wspolny=(0.0, 0.0, 0.0), rodzaj='', lewa=None, **opcje):
    """Dodaje część prawą i jej lustrzane odbicie; wspólny rodzaj tylko dla części, które lustro zamienia w siebie."""
    for nazwa, bryla, s in ((nazwy[0], lewa or lustro(prawa), -1), (nazwy[1], prawa, 1)):
        zestaw.dodaj(nazwa, bryla, kolor=kolor, rodzaj=rodzaj, rozsun=(wspolny[0], wspolny[1] + s * odsun, wspolny[2]), **opcje)
    return nazwy


def pret(b, zestaw, opis, a, c, przy, y=None, rozsun=(0.0, 0.0, 0.0)):
    """Odcinek pręta stalowego: poprzeczny (y = od, do) albo między punktami tabeli."""
    if y:
        bryla, dl = wal(b, a, b.os / 2, *y), y[1] - y[0]
    else:
        bryla = walek(b, a, c, b.os / 2)
        dl = bryla.Volume / (math.pi * (b.os / 2) ** 2)
    # Przeznaczenie jest w nazwie, bo lista zakupów łączy pozycje o tej samej nazwie.
    zestaw.kupne.append(Kupne(f'Pręt Ø{liczba(b.os)} mm, odcinek {int(math.ceil(dl))} mm ({opis})', 1, T('utnij z jednego pręta'), bryla, rozsun, przy))


def dodaj_kolo(b, zestaw, nazwa, srodek, grubosc, zebatka):
    """Koło: dwie połowy obręczy ze szprychami, opona z TPU i dwie pokrywy piasty."""
    prawa = polowa_obreczy(b, srodek)
    e = b.m(110)
    czesci = [(f'{nazwa}: obręcz lewa', lewa_polowa(b, prawa, srodek), 'Obręcz ze szprychami', 'chrom', -e, 'zwykly'),
              (f'{nazwa}: opona', opona(b, srodek), 'Opona', 'guma', 0.0, 'opona'),
              (f'{nazwa}: obręcz prawa', prawa, 'Obręcz ze szprychami', 'chrom', e, 'zwykly')]
    pokrywa = beben(b, srodek, grubosc)
    # Koła mają różne szerokości piast, więc bębny przedni i tylny to zawsze osobne pliki.
    rodzaj = 'Bęben tylny' if nazwa.endswith('tylne') else 'Bęben przedni'
    czesci.append((f'{nazwa}: bęben lewy', lustro(pokrywa), rodzaj, 'alu', -2 * e, 'zwykly'))
    czesci.append((f'{nazwa}: bęben prawy', beben(b, srodek, grubosc, True) if zebatka else pokrywa,
                   'Bęben z zębatką' if zebatka else rodzaj, 'alu', 2 * e, 'zwykly'))
    for n, bryla, rodzaj, kolor, y, druk in czesci:
        # Oś koła stoi w druku pionowo: opona leży na boku, a obręcz i bęben na płaskim czole.
        zestaw.dodaj(n, bryla, rodzaj=rodzaj, kolor=b.kolory[kolor], rozsun=(0, y, 0), druk=druk, pion=1)
    zestaw.krok([c[0] for c in czesci], T('{0}: włóż oponę między połowy obręczy i sklej je piastami; kołki ustawiają szprychy obu połów na mijankę. Z obu stron przyklej pokrywy piasty.').format(Tn(nazwa)))


def na_osi_cylindra(b, bryla):
    """Cylinder buduje się pionowo nad wałem korbowym i pochyla do przodu."""
    return bryla.rotated(b.p(*b.P('wal_korbowy')), V(0, 1, 0), -b.M('pochylenie_cylindra'))


def obwiednia_cylindra(b):
    """Prostopadłościan obejmujący żebra cylindra; nim przycina się części, które do cylindra tylko przylegają."""
    m, c, (dl, szer, od, do) = b.m, b.P('wal_korbowy'), b.M('zebra')
    return na_osi_cylindra(b, pudlo(m(b.xt - c[0] - dl / 2), -m(szer / 2), m(c[1] + od), m(dl), m(szer), m(do - od)))


def zebrowany_cylinder(b):
    """Żeliwny cylinder z żebrami; żebra stoją w druku pionowo, bo część dzieli się wzdłuż."""
    m, c, (dl, szer, od, do) = b.m, b.P('wal_korbowy'), b.M('zebra')
    x, zebro = m(b.xt - c[0]), m.detal(5, 0.45)
    skok = max(m(11.5), zebro + 0.65)
    czesci = [walec(m(42), m(do - od), x, 0, m(c[1] + od), (0, 0, 1))]
    z = m(c[1] + od) + 0.4 * skok
    while z + zebro <= m(c[1] + do) + 1e-6:
        rogi = [V(x - m(dl / 2), -m(szer / 2), z), V(x + m(dl / 2), -m(szer / 2), z), V(x + m(dl / 2), m(szer / 2), z),
                V(x - m(dl / 2), m(szer / 2), z)]
        czesci.append(plyta(rogi, V(0, 0, zebro), m(20)))
        z += skok
    return na_osi_cylindra(b, scal(czesci))


def glowica_silnika(b):
    """Aluminiowa głowica z żebrami w poprzek i świecą."""
    m, c, (dl, szer, _, do) = b.m, b.P('wal_korbowy'), b.M('zebra')
    x, z0, zebro, wys = m(b.xt - c[0]), m(c[1] + do), m.detal(5, 0.5), b.M('glowica') - do
    rogi = [V(x - m(dl / 2), -m(szer / 2), z0), V(x + m(dl / 2), -m(szer / 2), z0), V(x + m(dl / 2), m(szer / 2), z0),
            V(x - m(dl / 2), m(szer / 2), z0)]
    czesci = [plyta(rogi, V(0, 0, m.detal(9, 0.8)), m(20)), walec(m(46), m(0.55 * wys), x, 0, z0, (0, 0, 1))]
    odstep = max(16.5, 1.2 / b.k)
    n = int(0.48 * dl / odstep)
    for i in range(-n, n + 1):
        # Obły zarys: głowica jest prawie płaska u góry i mocno zakręca dopiero przy brzegach.
        odl, pol = i * odstep, m(0.45 * szer)
        h = m(wys * (1 - (abs(odl) / (0.54 * dl)) ** 3) ** (1 / 3))
        sciecie, x0 = 0.35 * min(h, pol), x + m(odl) - zebro / 2
        rogi = [V(x0, y, z) for y, z in ((-pol, z0), (pol, z0), (pol, z0 + h - sciecie), (pol - sciecie, z0 + h), (sciecie - pol, z0 + h), (-pol, z0 + h - sciecie))]
        czesci.append(plyta(rogi, V(zebro, 0, 0)))
    czesci.append(walec(m.detal(9, 0.6), m(wys + 26), x + m(22), 0, z0, (0, 0, 1)))
    return na_osi_cylindra(b, scal(czesci))


def gaznik_poziomy(b, lewo=-1, dol=48.0, plywak=6.0, filtr=0.0):
    """Gaźnik poziomy: komora przepustnicy, komora pływakowa obok, króciec do cylindra i wlot powietrza.

    dol i plywak (mm w dół od gardzieli i w stronę cylindra) odsuwają gaźnik od stopy cylindra,
    filtr to długość puszki filtra na wlocie.
    """
    m, (x, z) = b.m, b.P('gaznik')
    rk, rs = m.detal(16, 1.1), krociec_gaznika(b)
    czesci = [walek(b, (x, z - dol), (x, z + 46), rk), walek(b, (x, z), (x + 82, z), rs),
              Part.makeCone(m.detal(14, 1.0), m.detal(21, 1.3), m(36), b.p(x, z), V(1, 0, 0)),
              walec(m.detal(17, 1.1), m(46), m(b.xt - x - plywak), -m(30), m(z - dol - 4), (0, 0, 1))]
    if filtr:
        czesci.append(walek(b, (x - 34, z), (x - 34 - filtr, z), m.detal(25, 1.5)))
    # Komora pływakowa jest po lewej, bo po prawej biegnie osłona łańcucha; płaska strona do druku po prawej.
    return strona(b, scal(czesci), lewo, -0.7 * rk)


def krociec_gaznika(b):
    return b.m.detal(11, 0.9)


def podnozek_kierowcy(b):
    """Prawy podnóżek: guma i pręt, który wchodzi w otwór ramy tylnej."""
    p, pol = b.P('podnozek'), b.m(250)
    return scal([wal(b, p, pret_podnozka(b), b.ysi + 0.1, pol), wal(b, p, b.m.detal(17, 1.3), pol - b.m(85), pol)])


def pret_podnozka(b):
    return max(0.75, b.m(9))


def podstawka_centralna(b, przeszkody, y0=30.0, y1=112.0):
    """Podstawka centralna w położeniu roboczym: model stoi na niej i na kołach."""
    os, stopa, r = b.P('podstawka_os'), b.P('podstawka_stopa'), b.rb
    rr = r / b.k
    dol = (stopa[0], rr)
    y0, y1 = b.m(y0), b.m(y1)
    czesci = [wal(b, os, r, -y0 - r, y0 + r), wal(b, dol, r, -y1 - b.m(24), y1 + b.m(24))]
    for s in (-1, 1):
        # Noga ciut cieńsza kończy się w osiach prętów poprzecznych; kule w przegubach rozszczelniały siatkę.
        p, q = b.p(os[0], os[1], s * y0), b.p(dol[0], dol[1], s * y1)
        czesci.append(Part.makeCylinder(0.94 * r, (q - p).Length, p, q - p))
    spod = za_linia(b, os, dol, 0.6 * rr, (os[0] - 500, os[1]))
    return jedna(scal(czesci).cut([spod, *przeszkody]))
