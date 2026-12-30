"""Pojazdy kołowe jako zestaw części do złożenia. Wymaga FreeCAD.

Układ: przód w x = 0, tył w x = l, ziemia w z = 0. Pojazd dzieli się poziomo
tuż nad osiami: podwozie i nadwozie stykają się płasko, więc oba drukują się
płaską stroną na stole, a skręca się je od spodu wkrętami.
"""
from dataclasses import dataclass

import Part

from .bryly import V, klin, plyta, pudlo, scal, walec, zaokraglij
from .ciecie import dodaj_kolki
from .laczenie import polacz_kolkami
from .uklad import PRETY
from .zestaw import Kupne, Zestaw, liczba, liczba_j
from .jezyk import T

__all__ = ['TYPY', 'zbuduj', 'WKRET', 'wymiary_kieszeni']

KOLORY = {'nadwozie': (0.16, 0.36, 0.55), 'podwozie': (0.22, 0.24, 0.27), 'kolo': (0.16, 0.17, 0.19)}
WNEKA = 0.6       # głębokość okien, świateł i wlotu powietrza


@dataclass(frozen=True)
class Wkret:
    """Wkręt samogwintujący Ø2×10 z łbem kulistym."""
    nazwa: str = 'Wkręt samogwintujący Ø2×10 mm'
    dlugosc: float = 10.0
    otwor: float = 1.8        # w nadwoziu: ciaśniejszy od wkrętu, gwint trzyma w plastiku
    przelot: float = 2.4      # w podwoziu: wkręt przechodzi luźno
    leb: float = 4.6


WKRET = Wkret()


@dataclass(frozen=True)
class Klin:
    """Część nadwozia o prostokątnej podstawie i dachu; x jako ułamek l, z jako ułamek h.

    zwezenie: o ile dach jest węższy z każdej strony, jako ułamek szerokości.
    okna: ((x0, x1), …) szyb bocznych na wysokości połowy klina.
    """
    dol: tuple                # (x0, x1)
    gora: tuple               # (x0, x1)
    z0: float                 # 0 = od płaszczyzny podziału
    z1: float
    zwezenie: float = 0.03
    szyby: tuple = ()
    czolowe: tuple = (False, False)     # szyba z przodu, z tyłu
    polszerokosc: float = 0.5


@dataclass(frozen=True)
class Typ:
    kliny: tuple
    osie: tuple               # położenia osi jako ułamek l
    swiatla: float            # wysokość świateł / h
    kolo: float = 1.0         # mnożnik promienia koła


TYPY = {
    'auto': Typ((
        Klin((0.0, 1.0), (0.015, 0.985), 0, 0.60, 0.035),
        Klin((0.255, 0.845), (0.395, 0.715), 0.58, 1.0, 0.115, ((0.36, 0.54), (0.56, 0.735)), (True, True), 0.465)),
        (0.17, 0.80), 0.47),
    'sportowy': Typ((
        Klin((0.0, 1.0), (0.02, 0.99), 0, 0.60, 0.04),
        Klin((0.30, 0.95), (0.47, 0.67), 0.58, 1.0, 0.14, ((0.42, 0.62), (0.64, 0.76)), (True, True), 0.46)),
        (0.18, 0.80), 0.46),
    'terenowy': Typ((
        Klin((0.0, 1.0), (0.01, 0.995), 0, 0.62, 0.02),
        Klin((0.315, 0.985), (0.375, 0.965), 0.60, 1.0, 0.05, ((0.39, 0.55), (0.57, 0.73), (0.75, 0.90)), (True, True), 0.48)),
        (0.17, 0.80), 0.50, 1.15),
    'ciezarowka': Typ((
        Klin((0.05, 1.0), (0.05, 1.0), 0, 0.36, 0.0, (), (False, False), 0.44),
        Klin((0.0, 0.265), (0.015, 0.265), 0, 0.88, 0.03, ((0.085, 0.215),), (True, False), 0.49),
        Klin((0.295, 1.0), (0.295, 1.0), 0.34, 1.0, 0.0)),
        (0.13, 0.80), 0.30),
    'wagon': Typ((
        Klin((0.0, 1.0), (0.0, 1.0), 0, 0.90, 0.0, ((0.10, 0.26), (0.32, 0.48), (0.52, 0.68), (0.74, 0.90))),
        Klin((0.0, 1.0), (0.03, 0.97), 0.89, 1.0, 0.12)),
        (0.20, 0.80), 0.35),
    'ciagnik': Typ((
        Klin((0.0, 0.55), (0.01, 0.55), 0, 0.62, 0.05, (), (False, False), 0.24),
        Klin((0.50, 1.0), (0.54, 0.97), 0, 1.0, 0.06, ((0.60, 0.90),), (True, True), 0.33)),
        (0.17, 0.78), 0.48),
    'ladowarka': Typ((
        Klin((0.0, 0.62), (0.0, 0.60), 0, 0.55, 0.03, (), (False, False), 0.32),
        Klin((0.40, 0.74), (0.43, 0.72), 0.50, 1.0, 0.05, ((0.46, 0.68),), (True, True), 0.30),
        Klin((0.60, 1.0), (0.60, 0.97), 0, 0.68, 0.04, (), (False, False), 0.38)),
        (0.18, 0.80), 0.40),
}


@dataclass
class _Wymiary:
    typ: Typ
    l: float
    b: float
    h: float
    os: float
    luz: float
    szczegoly: bool

    @property
    def r(self):
        """Promień koła."""
        return min(self.b * 0.19 * self.typ.kolo, self.h * 0.23)

    @property
    def szer_kola(self):
        return 0.14 * self.b

    @property
    def podzial(self):
        """Płaszczyzna styku podwozia z nadwoziem."""
        return self.r + max(0.28 * self.r, self.os / 2 + self.luz + 1.6)

    @property
    def spod(self):
        return self.r - max(0.45 * self.r, self.os / 2 + self.luz + 1.6)

    def osie_x(self):
        return tuple(x * self.l for x in self.typ.osie)


# --- nadwozie ---------------------------------------------------------------

def _klin(w, k, skora=0.0):
    """Klin nadwozia; skora > 0 daje bryłę mniejszą o tę grubość."""
    y = k.polszerokosc * w.b
    z0 = max(w.podzial, k.z0 * w.h)
    zw = k.zwezenie * w.b
    return klin((k.dol[0] * w.l + skora, k.dol[1] * w.l - skora, y - skora, z0),
                (k.gora[0] * w.l + skora, k.gora[1] * w.l - skora, y - zw - skora, k.z1 * w.h - skora))


def _formy_szyb(w, k):
    """Bryły wycinające szyby boczne, przednią i tylną danego klina."""
    z0 = max(w.podzial, k.z0 * w.h)
    wys = k.z1 * w.h - z0
    if k.z0 == 0:
        # Klin od samego podwozia (kabina, wagon): szyby tylko w górnej połowie.
        z0, wys = z0 + 0.50 * wys, 0.50 * wys
    od, do = z0 + 0.14 * wys, z0 + 0.80 * wys
    r = 0.10 * wys

    def skos(strona, z):
        """Położenie przedniej (0) lub tylnej (1) ściany klina na wysokości z."""
        dol, gora = k.dol[strona] * w.l, k.gora[strona] * w.l
        a = max(w.podzial, k.z0 * w.h)
        return dol + (gora - dol) * (z - a) / (k.z1 * w.h - a)

    formy = []
    zapas = 0.022 * w.l
    for a, b in k.szyby:
        p = [(max(a * w.l, skos(0, z) + zapas), min(b * w.l, skos(1, z) - zapas)) for z in (od, do)]
        if min(q[1] - q[0] for q in p) < 2:
            continue
        formy.append(plyta([V(p[0][0], -w.b, od), V(p[0][1], -w.b, od), V(p[1][1], -w.b, do), V(p[1][0], -w.b, do)],
                           V(0, 2 * w.b, 0), r))
    y0 = k.polszerokosc * w.b - 0.05 * w.b
    y1 = y0 - k.zwezenie * w.b * 0.9
    for strona, jest in enumerate(k.czolowe):
        if jest:
            srodek = (k.dol[0] + k.dol[1]) / 2 * w.l
            x0 = min(k.dol[0], k.gora[0]) * w.l - 5 if strona == 0 else srodek
            formy.append(plyta([V(x0, -y0, od), V(x0, y0, od), V(x0, y1, do), V(x0, -y1, do)],
                               V(srodek - x0 if strona == 0 else w.l, 0, 0), r))
    return formy


def _skrajny(w, strona):
    """Najszerszy klin sięgający przodu (0) albo tyłu (1) pojazdu."""
    skraj = min(k.dol[0] for k in w.typ.kliny) if strona == 0 else max(k.dol[1] for k in w.typ.kliny)
    z = _wysokosc_swiatel(w)
    return max((k for k in w.typ.kliny if k.dol[strona] == skraj and k.z0 * w.h < z < k.z1 * w.h),
               key=lambda k: k.polszerokosc)


def _wysokosc_swiatel(w):
    return max(w.typ.swiatla * w.h, w.podzial + 0.07 * w.h)


def _przod_i_tyl(w):
    """Wgłębienia świateł i wlotu powietrza, równej głębokości na skośnych ścianach."""
    z, d = _wysokosc_swiatel(w), 0.035 * w.h
    przod, tyl = _skrajny(w, 0), _skrajny(w, 1)
    y = (przod.polszerokosc - przod.zwezenie) * w.b
    zasieg = 0.03 * w.l + 1
    formy = [walec(d, zasieg, -1, s * (y - 1.9 * d), z, (1, 0, 0)) for s in (-1, 1)]
    formy += [pudlo(-1, -0.42 * y, z - d + i * 0.8 * d, zasieg, 0.84 * y, 0.4 * d) for i in range(3)]
    y = 0.74 * tyl.polszerokosc * w.b
    lampy = [pudlo(0.96 * w.l, s * y - 0.05 * w.b, z - d, 0.05 * w.l, 0.10 * w.b, 2 * d) for s in (-1, 1)]
    skorki = []
    for klin_, wneka, bryly in ((przod, WNEKA, formy), (tyl, -WNEKA, lampy)):
        bryla = _klin(w, klin_)
        # Skórka to klin bez klina przesuniętego w głąb – głębokość nie zależy od pochylenia.
        skora = bryla.cut(bryla.translated(V(wneka, 0, 0)))
        skorki += [skora.common(f) for f in bryly]
    return skorki


def _nadwozie(w):
    pelne, skorki = [], []
    for k in w.typ.kliny:
        bryla = _klin(w, k)
        z0 = bryla.BoundBox.ZMin
        gotowa = zaokraglij(bryla, 0.035 * w.b, lambda e: e.BoundBox.ZMax > z0 + 0.1)
        pelne.append(gotowa)
        if w.szczegoly:
            skorki += _skorki(w, k, gotowa)
    if w.szczegoly:
        skorki += _przod_i_tyl(w)
    return scal(pelne).cut(skorki + [_nadkola(w, x) for x in w.osie_x()])


def _skorki(w, k, gotowa):
    """Cienkie płaty do zdjęcia w miejscach szyb, równej głębokości na skosach."""
    formy = _formy_szyb(w, k)
    if not formy:
        return []
    skora = gotowa.cut(_klin(w, k, WNEKA))
    return [skora.common(f) for f in formy]


def _nadkola(w, x):
    """Miejsce na parę kół z luzem 1,5 mm na promieniu."""
    szer = w.szer_kola + 1.5
    r = w.r + 1.5
    return scal([walec(r, szer + w.b, x, -w.b / 2 - w.b + szer, w.r),
                 walec(r, szer + w.b, x, w.b / 2 - szer, w.r)])


# --- podwozie i koła --------------------------------------------------------

def _podwozie(w):
    """Płyta z progami i zderzakami; osie obracają się w niej w pełnych otworach."""
    y = 0.485 * w.b
    dol = klin((0.012 * w.l, 0.988 * w.l, 0.90 * y, w.spod), (0, w.l, y, w.podzial))
    plyta_ = zaokraglij(dol, 0.03 * w.b, lambda e: e.BoundBox.ZLength > 1)
    for x in w.osie_x():
        plyta_ = plyta_.cut(_nadkola(w, x)).cut(walec(w.os / 2 + w.luz + 0.1, 2 * w.b, x, -w.b, w.r))
    return plyta_


def _kolo(w, x, strona):
    """Koło z pięcioma ramionami; płaska strona wewnętrzna na stół."""
    r, s = w.r, w.szer_kola
    kolo = Part.makeCylinder(r, s)
    kolo = kolo.makeFillet(min(1.4, 0.14 * r), [e for e in kolo.Edges if e.Closed and e.Vertexes[0].Z > s / 2])
    wglab = min(1.6, 0.25 * s)
    miska = Part.makeCylinder(0.68 * r, wglab, V(0, 0, s - wglab))
    piasta = Part.makeCylinder(max(w.os / 2 + w.luz + 1.0, 0.24 * r), s)
    ramiona = [piasta]
    for i in range(5):
        ramie = pudlo(0, -0.085 * r, 0, 0.72 * r, 0.17 * r, s)
        ramie.rotate(V(), V(0, 0, 1), 72 * i)
        ramiona.append(ramie)
    kolo = kolo.cut(miska.cut(scal(ramiona))).cut(Part.makeCylinder(w.os / 2 + w.luz, s))
    kolo.rotate(V(), V(1, 0, 0), -90 * strona)
    kolo.translate(V(x, strona * (w.b / 2 - 1 - s), r))
    return kolo


# --- łączenie ---------------------------------------------------------------

def _wkrety(w, podwozie, nadwozie, zestaw):
    """Cztery wkręty od spodu; zwraca (podwozie, nadwozie, strefy) albo None, gdy za ciasno."""
    grubosc = w.podzial - w.spod
    zostaje = min(4.0, grubosc - 2.0)          # materiał pod łbem
    glebokosc = WKRET.dlugosc - zostaje + 1.0
    if zostaje < 1.6:
        return None
    x1, x2 = w.osie_x()
    od, do = x1 + w.r + 4, x2 - w.r - 4
    strefy = []
    for x in (od + 0.12 * (do - od), do - 0.12 * (do - od)):
        for s in (-1, 1):
            y = s * _polozenie_wkreta(w, x)
            wokol = walec(WKRET.leb / 2, glebokosc + 1, x, y, w.podzial, (0, 0, 1))
            if nadwozie.common(wokol).Volume < 0.98 * wokol.Volume:
                return None
            podwozie = podwozie.cut(walec(WKRET.przelot / 2, 3 * w.h, x, y, -w.h, (0, 0, 1)))
            podwozie = podwozie.cut(walec(WKRET.leb / 2, w.h, x, y, w.podzial - zostaje - w.h, (0, 0, 1)))
            nadwozie = nadwozie.cut(walec(WKRET.otwor / 2, glebokosc, x, y, w.podzial, (0, 0, 1)))
            trzpien = scal([walec(WKRET.otwor / 2, WKRET.dlugosc, x, y, w.podzial - zostaje, (0, 0, 1)),
                            walec(1.9, 1.4, x, y, w.podzial - zostaje - 1.4, (0, 0, 1))])
            zestaw.kupne.append(Kupne(WKRET.nazwa, 1, T('łączy podwozie z nadwoziem'), trzpien,
                                      (0, 0, -0.75 * w.h), 'Nadwozie'))
        strefy.append((x - 3.5, x + 3.5))
    return podwozie, nadwozie, strefy


def _polozenie_wkreta(w, x):
    """Jak daleko od osi pojazdu: 60% najwęższego klina stojącego nad tym miejscem."""
    nad = [k.polszerokosc for k in w.typ.kliny if k.z0 == 0 and k.dol[0] * w.l <= x <= k.dol[1] * w.l]
    return 0.60 * max(nad) * w.b


def _polacz(w, podwozie, nadwozie, zestaw):
    wynik = _wkrety(w, podwozie, nadwozie, zestaw)
    if wynik:
        zestaw.krok(('Podwozie', 'Nadwozie'), T("Postaw nadwozie dachem na miękkiej podkładce, przyłóż podwozie płaską stroną i wkręć od spodu cztery wkręty Ø2×10 mm. Otwory {0} mm w nadwoziu są celowo ciasne: dokręcaj powoli i przestań, gdy łeb usiądzie.").format(liczba_j(WKRET.otwor)))
        return wynik
    zestaw.uwagi.append(T('Model jest za mały na wkręty Ø2×10 mm, nadwozie łączy się na kołki i klej.'))
    podwozie, nadwozie, kolki, srednica = polacz_kolkami(podwozie, nadwozie, 2, w.podzial, 4.0, w.luz)
    nazwy = dodaj_kolki(zestaw, [(k, srednica) for k in kolki], (0, 0, -0.2 * w.h))
    zestaw.krok(('Podwozie', *nazwy, 'Nadwozie'), T('Włóż kołki w podwozie i przyklej na nie nadwozie. '
                                          'Klej nakładaj z dala od osi.'))
    return podwozie, nadwozie, []


def zbuduj(nazwa_typu, l, b, h, os_srednica=3.0, luz=0.15, funkcjonalny=False, szczegoly=True):
    """Zestaw części pojazdu w położeniu gotowego modelu."""
    r = _Wymiary(TYPY[nazwa_typu], l, b, h, 0, luz, szczegoly).r
    d = next((p for p in PRETY if p <= min(os_srednica, 0.45 * r) + 1e-6), PRETY[-1])
    w = _Wymiary(TYPY[nazwa_typu], l, b, h, d, luz, szczegoly)
    zestaw = Zestaw()
    if d < os_srednica - 1e-6:
        zestaw.uwagi.append(T("Oś Ø{0} mm jest za gruba do tych kół, użyto Ø{1} mm.").format(liczba_j(os_srednica), liczba_j(d)))
    podwozie, nadwozie = _podwozie(w), _nadwozie(w)
    if funkcjonalny:
        nadwozie = _kieszen(w, nadwozie)

    x1, x2 = w.osie_x()
    dlugosc = int(w.b - 3)
    zestaw.krok(('Podwozie', 'Koło 1', 'Koło 2', 'Koło 3', 'Koło 4'),
                T("Wklej koło na koniec każdej osi Ø{0}×{1} mm, płaską stroną do środka. Przełóż osie przez podwozie i wklej drugie koła, zostawiając pół milimetra luzu. Osie mają się obracać w podwoziu, więc nie wpuść tam kleju.").format(liczba_j(d), dlugosc))
    podwozie, nadwozie, strefy = _polacz(w, podwozie, nadwozie, zestaw)
    zakazane = {0: strefy + [(x - w.r - 2, x + w.r + 2) for x in (x1, x2)]}
    zestaw.dodaj('Podwozie', podwozie, kolor=KOLORY['podwozie'], rozsun=(0, 0, -0.45 * h), strefy=zakazane)
    zestaw.dodaj('Nadwozie', nadwozie, kolor=KOLORY['nadwozie'], rozsun=(0, 0, 0.35 * h), strefy=zakazane)
    nr = 0
    for x in (x1, x2):
        for strona in (-1, 1):
            nr += 1
            zestaw.dodaj(f'Koło {nr}', _kolo(w, x, strona), rodzaj='Koło', kolor=KOLORY['kolo'],
                         rozsun=(0, strona * 0.35 * b, -0.45 * h))
        zestaw.kupne.append(Kupne(f'Pręt Ø{liczba(d)} mm, odcinek {dlugosc} mm', 1, T('oś kół'),
                                  walec(d / 2, dlugosc, x, -dlugosc / 2, w.r), (0, 0, -0.45 * h), 'Koło'))
    return zestaw


def _miejsce_kieszeni(w):
    """(x0, x1, y, wysokość) miejsca między osiami, nad płaszczyzną podziału."""
    x1, x2 = w.osie_x()
    return x1 + w.r + 9, x2 - w.r - 9, 0.18 * w.b, 0.24 * w.h


def _kieszen(w, nadwozie):
    """Otwarta od spodu kieszeń na wyposażenie (wariant RC, niezweryfikowany)."""
    od, do, y, wys = _miejsce_kieszeni(w)
    return nadwozie.cut(pudlo(od, -y, w.podzial - 1, do - od, 2 * y, wys + 1))


def wymiary_kieszeni(nazwa_typu, l, b, h):
    """Długość, szerokość i wysokość kieszeni na wyposażenie."""
    od, do, y, wys = _miejsce_kieszeni(_Wymiary(TYPY[nazwa_typu], l, b, h, 3.0, 0.15, False))
    return do - od, 2 * y, wys
