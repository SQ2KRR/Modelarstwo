"""Samolot do lotu ze zdalnym sterowaniem jako zestaw części. Wymaga FreeCAD.

Ten sam kadłub, skrzydła i usterzenie co w modelu wystawowym (samolot.py), a do tego:
- lotki, ster wysokości i ster kierunku jako osobne części na zawiasie z taśmy,
- dźwigar z rury węglowej dobranej do masy i przeciążenia,
- wymienna płyta silnika, pokrywa na magnesach i komora na akumulator,
- kieszenie na serwa, kanały na przewody, dźwignie sterów i znaki środka ciężkości.
Części z lekkiego PLA są pełnymi bryłami; pusta skorupa powstaje w slicerze.
"""
from dataclasses import dataclass
import math

import Part

from . import analiza, fizyka, katalog
from .bryly import V, plyta, pudlo, scal, walec
from .komora import CZOLO, PLYTA, POLKA, RAMKA, SKORA, Komora
from .samolot import KOLORY, bryla_kadluba, bryla_smigla, gniazdo_plata, kopula, skrzydlo, usterzenie
from .stery import OBOK, Punkt, dodaj_dzwignie, dodaj_popychacz, dodaj_serwo, otwor_dzwigni, uklad_serwa
from .uklad import Uklad
from .wyposazenie import Komplet, MAGNES, SERWO, SERWO_CIENKIE
from .zestaw import Czesc, Kupne, Zestaw, liczba, liczba_j
from .jezyk import T

__all__ = ['zbuduj', 'osie_sterow']

SZPARA = 0.5                             # między sterem a skrzydłem lub statecznikiem
SKOS = math.tan(math.radians(35))        # ścięcie przodu steru; pozwala wychylić go o ponad 25°
OBCIAZENIE = 0.0050                      # g/mm² (50 g/dm²): masa do doboru rury, zanim powstaną bryły
SKOS_BRZEGU = 1.15                       # nieco stromiej niż 45°, żeby drukować bez podpór
KANAL = 4.5                              # promień kanału na przewód serwa z wtyczką


def _lotka(w):
    """(od, do) lotki albo sterolotki na osi zawiasu, w mm od osi modelu.

    Zewnętrzny brzeg biegnie skosem do spływu, bo końcówka skrzydła za lotką
    rośnie wtedy w druku stopniowo i nie potrzebuje podpór.
    """
    p = w.plat
    do = 0.95 * p.polowa
    for _ in range(5):
        do = 0.95 * p.polowa - SKOS_BRZEGU * (p.natarcie(do) + p.cieciwa_w(do) - p.zawias(do))
    return (0.24 if w.typ.vh == 0 else 0.54) * p.polowa, do


# --- nos: płyta silnika i silnik ---------------------------------------------

def _sruby_plyty(w, x):
    """Cztery punkty (y, z) śrub: po przekątnych, tuż przy wewnętrznym obrysie komory."""
    y, dol, gora, n = w.przekroj(x / w.l)
    a, b, z = y - SKORA, (gora - dol) / 2 - SKORA, (dol + gora) / 2
    c = (1 / a ** n + 1 / b ** n) ** (-1 / n) - 4.2 / math.sqrt(2)
    return [(sy * c, z + sz * c) for sy in (-1, 1) for sz in (-1, 1)]


def _otwory_nosa(w, k):
    """(z osi silnika, otwory przechodzące przez płytę, czoło kadłuba i ramkę)."""
    x, dlugosc = k.x_lica - 1, PLYTA + CZOLO + RAMKA + 2
    z = sum(w.zakres_z(k.x_lica / w.l)) / 2
    wspolne = [walec(1.7, dlugosc, x, y, zs, (1, 0, 0)) for y, zs in _sruby_plyty(w, k.x0)]
    # Dolny otwór na przewody silnika, boczne wpuszczają powietrze do regulatora.
    wspolne += [walec(4.0, dlugosc, x, 16 * math.sin(a), z - 16 * math.cos(a), (1, 0, 0))
                for a in (0, math.pi / 2, -math.pi / 2)]
    return z, wspolne


def _nos(w, k, kadlub, zestaw, naped):
    """Odcina od nosa płytę silnika; otwory odpowiadają założonemu rozstawowi wybranego napędu."""
    z, wspolne = _otwory_nosa(w, k)
    plyta_ = kadlub.common(pudlo(k.x_lica, -w.b, 0, PLYTA, 2 * w.b, 2 * w.h))
    silnik = [walec(5.0, PLYTA + 2, k.x_lica - 1, 0, z, (1, 0, 0))]
    for srednica, kat in zip(naped.rozstaw, (45, 135)):
        y, dz = (srednica / 2 * f(math.radians(kat)) for f in (math.cos, math.sin))
        silnik += [walec(naped.sruba / 2, PLYTA + 2, k.x_lica - 1, s * y, z + s * dz, (1, 0, 0)) for s in (-1, 1)]
    plyta_ = plyta_.cut(wspolne + silnik)
    kadlub = kadlub.cut(pudlo(-w.l, -w.b, 0, w.l + k.x_lica + PLYTA + 0.05, 2 * w.b, 2 * w.h))
    # Szeroki otwór mieści łby śrub silnika i przepuszcza powietrze do komory.
    wspolne.append(walec(13.0, CZOLO + RAMKA + 2, k.x_lica + PLYTA - 1, 0, z, (1, 0, 0)))
    kadlub = kadlub.cut(wspolne)
    zestaw.dodaj('Płyta silnika', plyta_, kolor=KOLORY['drobne'], rozsun=(-0.10 * w.l, 0, 0), druk='mocny')
    zestaw.dodaj('Ramka silnika', _ramka(w, k).cut(wspolne), kolor=KOLORY['drobne'], rozsun=(0.05 * w.l, 0, 0), druk='mocny')
    zestaw.krok(('Kadłub', 'Ramka silnika', 'Płyta silnika'),
                T('Wklej ramkę od środka komory na przednią ściankę. Rozkłada ona docisk śrub, bo lekkie PLA samo by się wgniotło. '
                'Dobierz długość czterech śrub M3 do rzeczywistej głębokości gwintu silnika i grubości płyty; nie mogą dotknąć uzwojeń. Przełóż przewody przez dolny otwór i '
                'skręć płytę, kadłub i ramkę czterema śrubami M3×20. Jeśli w locie model zadziera na gazie, podłóż pod górne '
                'śruby podkładkę 1 mm.'))
    return kadlub


def _ramka(w, k):
    """Płytka z mocnego tworzywa na wewnętrznej stronie czoła, wsuwana przez otwór pokrywy."""
    ramka = bryla_kadluba(w, SKORA + 0.3).common(pudlo(k.x0, -w.b, 0, RAMKA, 2 * w.b, k.pokrywa[2] - 0.5))
    # Górne rogi wycięte, żeby minęła po drodze naroża z magnesami.
    z = k.pokrywa[2] - 6.5
    y = w.polszerokosc_w(k.pokrywa[0] / w.l, z) - SKORA - 11.5
    return ramka.cut([pudlo(k.x0 - 1, od, z, RAMKA + 2, w.b, w.h) for od in (y, -y - w.b)])


def _silnik(w, k, naped, zestaw):
    e, z = naped.silnik, sum(w.zakres_z(k.x_lica / w.l)) / 2
    grubosc = 6.0
    smiglo = bryla_smigla(9.0, naped.smiglo_mm / 2, grubosc, 2.5)
    smiglo.translate(V(k.x_lica - e.wymiary[2] - grubosc - 1, 0, z))
    zestaw.kupne += [
        Kupne(e.nazwa, 1, T('napęd'), walec(e.wymiary[0] / 2, e.wymiary[2], k.x_lica - e.wymiary[2], 0, z, (1, 0, 0)),
              (-0.20 * w.l, 0, 0), 'Płyta silnika', e.masa_g),
        Kupne(f'{naped.smiglo} z piastą', 1, T('napęd; przy lądowaniu na brzuchu rozważ zgodne śmigło składane'),
              smiglo, (-0.30 * w.l, 0, 0), 'Płyta silnika', naped.masa_smigla_g),
        Kupne('Śruba M3, długość po pomiarze', 4, T('silnik do płyty; sprawdź głębokość gwintu')),
        Kupne('Śruba M3×20 z nakrętką i podkładką', 4, T('płyta silnika do kadłuba, nakrętki od środka komory'))]


# --- komora, pokrywa i magnesy ------------------------------------------------

def _wydrazenie(w, k):
    """Wnętrze komory: kadłub mniejszy o skórę, z odjętą półką przy skrzydle."""
    wnetrze = bryla_kadluba(w, SKORA)
    z = k.pokrywa[2]
    dol, gora = w.plat.zakres_z()
    # Wnętrze przed skrzydłem ma pełną wysokość, dalej tylko tę część, której nie zajmują gniazda.
    xp = _przed_platem(w)
    przednia = pudlo(k.x0, -w.b, 0, xp - k.x0, 2 * w.b, z)
    if k.nad_platem:
        tylna = pudlo(xp - 1, -w.b, gora + POLKA, k.x1 - xp + 1, 2 * w.b, z - gora - POLKA)
    else:
        tylna = pudlo(xp - 1, -w.b, 0, k.x1 - xp + 1, 2 * w.b, min(z, dol - POLKA))
    return wnetrze.common(scal([przednia, tylna]))


def _miejsca_magnesow(w, k):
    """Cztery punkty (x, y) magnesów w narożach pokrywy."""
    x0, x1, z = k.pokrywa
    wynik = []
    for x in (x0 + 5.0, x1 - 5.0):
        # Nad stykiem kadłub się zwęża, a magnes musi mieć ściankę po obu stronach styku.
        y = min(w.polszerokosc_w(xx / w.l, zz) for xx in (x - 3, x + 3) for zz in (z - 2.4, z + 2.4)) - 4.4
        wynik += [(x, -y), (x, y)]
    return wynik


def _wzmocnienia(w, k):
    """Trójkątne naroża pod magnesy; skos 45° drukuje się w pionie bez podpór."""
    x0, x1, z = k.pokrywa
    bryly = []
    for x in (x0, x1):
        for s in (-1, 1):
            y = max(w.polszerokosc_w(x / w.l, z), w.polszerokosc_w(x / w.l, z - 6))
            wew = y - SKORA - 11
            bryly.append(plyta([V(x - 15, s * (y + 1), z - 6), V(x + 15, s * (y + 1), z - 6),
                                V(x, s * wew, z - 6)], V(0, 0, 6)))
    return bryly


def _forma_pokrywy(w, k, luz):
    """Obszar nad kadłubem, który zajmuje pokrywa; luz skraca ją z obu końców."""
    x0, x1, z = k.pokrywa
    # Tył pochylony o 45° nie zostawia w kadłubie półki, która w druku wisiałaby w powietrzu.
    # Przed samym skrzydłem kadłub i tak jest przecięty, więc tam tył jest pionowy.
    skos = 0.0 if x1 >= w.plat.x - POLKA - 2.1 and x1 <= w.plat.x else 2.0 * w.h
    return plyta([V(x0 + luz, -w.b, z), V(x1 - luz, -w.b, z), V(x1 - luz + skos, -w.b, z + 2 * w.h),
                  V(x0 + luz, -w.b, z + 2 * w.h)], V(0, 2 * w.b, 0))


def _pokrywa(w, k, bryla, kadlub, zestaw):
    x0, x1, z = k.pokrywa
    forma = _forma_pokrywy(w, k, 0.2)
    pokrywa = bryla.common(forma)
    if w.typ.kabina:
        pokrywa = scal([pokrywa, kopula(w).common(forma)])
    kadlub = kadlub.cut(_forma_pokrywy(w, k, 0.0))
    r, wys = MAGNES.wymiary[0] / 2, MAGNES.wymiary[2]
    for x, y in _miejsca_magnesow(w, k):
        gniazda = [walec(r + 0.1, wys + 0.15, x, y, zz, (0, 0, 1)) for zz in (z - wys - 0.1, z - 0.05)]
        kadlub, pokrywa = kadlub.cut(gniazda[0]), pokrywa.cut(gniazda[1])
        for zz, przy, dz in ((z - wys - 0.05, 'Kadłub', 0), (z + 0.05, 'Pokrywa', 0.35 * w.hk)):
            zestaw.kupne.append(Kupne(MAGNES.nazwa, 1, T('trzyma pokrywę'),
                                      walec(r, wys, x, y, zz, (0, 0, 1)), (0, 0, dz), przy, MAGNES.masa_g))
    zestaw.dodaj('Pokrywa', pokrywa, kolor=KOLORY['szyba'] if w.typ.kabina else KOLORY['kadlub'],
                 rozsun=(0, 0, 0.35 * w.hk), druk='plaski', pion=2)
    zestaw.krok(('Pokrywa',), T('Wklej magnesy w kadłub i pokrywę. Zanim klej zwiąże, sprawdź każdą parę: mają się '
                              'przyciągać. Pokrywę zdejmujesz do góry; na czas lotu zabezpiecz ją paskiem taśmy.'))
    return kadlub


# --- skrzydła ---------------------------------------------------------------------

def _dzwigar(w, masa):
    """((średnica, otwór), x, z, zasięg od osi) rury węglowej w skrzydle."""
    rura = fizyka.dobierz_rure(masa, w.b)
    d, x, z, zasieg = w.plat.dobierz_pret(rura[0], 0.45 * w.plat.polowa, 0.72 * w.plat.polowa)
    if d < rura[0]:
        raise ValueError(T("Skrzydło jest za cienkie na rurę Ø{0} mm. Powiększ model latający.").format(liczba_j(rura[0])))
    return rura, x, z, zasieg


@dataclass(frozen=True)
class _Kieszen:
    """Miejsce serwa w skrzydle; y to odległość końca wału od osi modelu."""
    serwo: object
    x: float
    y: float
    spod: float
    x_kanalu: float

    @property
    def dlugosc(self):
        return self.serwo.uszy + 1

    @property
    def y0(self):
        return self.y - self.serwo.wymiary[2] - 3


def _kieszen_serwa(w, y, x_pret, r_pret, serwo=SERWO):
    """Serwo leży za rurą albo przed nią – tam, gdzie skrzydło jest dość grube."""
    p, odstep = w.plat, r_pret + 2.5
    for s in (serwo, SERWO_CIENKIE):
        dl, g = s.uszy + 1, s.wymiary[1]
        for strona in (1, -1):
            x = x_pret + strona * (odstep + dl / 2)
            if x - dl / 2 < p.natarcie(y + 4) + 5 or x + dl / 2 > p.zawias(y) - 2:
                continue
            narozniki = [p.przeswit(xx, yy) for xx in (x - dl / 2, x + dl / 2) for yy in (y - 28, y + 4)]
            spod, gora = max(n[0] for n in narozniki) + 0.4, min(n[1] for n in narozniki)
            if spod + g + 0.6 + 1.0 <= gora:
                return _Kieszen(s, x, y, spod, x - strona * (dl / 2 - KANAL - 0.5))
    raise ValueError(T('Skrzydło jest za cienkie na serwo. Powiększ model latający.'))


def _wybrania_serwa(p, q, znak):
    """Kieszeń otwarta od spodu i kanał na przewód, który łączy ją z nasadą skrzydła.

    Serwo wkłada się po sklejeniu skrzydła, a jego ramię wystaje w dół. Zewnętrzny koniec
    kieszeni ma skos 45°, więc w skrzydle drukowanym na nasadzie nie trzeba podpór.
    """
    g = q.serwo.wymiary[1]
    x, z0, z1, y1 = q.x - q.dlugosc / 2, q.spod - 15, q.spod + g + 0.6, q.y + 4
    kieszen = plyta([V(x, znak * q.y0, z0), V(x, znak * (y1 + z1 - z0), z0), V(x, znak * y1, z1), V(x, znak * q.y0, z1)],
                    V(q.dlugosc, 0, 0))
    od = V(q.x_kanalu, znak * (p.dno - 1), sum(p.przeswit(q.x_kanalu, 0)) / 2)
    do = V(q.x_kanalu, znak * (q.y - 24), q.spod + g / 2)
    return [kieszen, Part.makeCylinder(KANAL, (do - od).Length, od, do - od)]


def _forma_lotki(p, ya, yb, znak, skos, luz):
    """Obszar za osią zawiasu; skos > 0 ścina przód i skośny brzeg lotki, luz odsuwa jej boki i przód.

    Zawias jest na górnej powierzchni, więc przy wychyleniu w dół spód lotki wysuwa się do przodu.
    """
    druty = []
    for y, pochylenie in ((ya + luz, 0.0), (yb - 3 * luz, SKOS_BRZEGU)):
        x = p.zawias(y)
        dol, gora = p.przeswit(x, y)
        x, z0, z1, xk = x + luz, dol - 6, gora + 4, p.x + 2 * p.cieciwa
        naroza = [(x, z1), (xk, z1), (xk, z0), (x + skos * (gora - z0), z0), (x, gora)]
        druty.append(Part.makePolygon([V(a, znak * (y + pochylenie * (a - x - 0.6 * skos * (gora - b))), b)
                                       for a, b in naroza + naroza[:1]]))
    return Part.makeLoft(druty, True, True)


def _skrzydla(w, kadlub, dzwigar, zestaw, serwo, konstrukcja="skorupa", poszycie_g_m2=25., skora_mm=.55):
    """Gniazda w kadłubie i oba skrzydła z lotkami, serwami i popychaczami."""
    rura, x, z, _ = dzwigar
    p, r = w.plat, rura[0] / 2
    kieszen = _kieszen_serwa(w, _lotka(w)[0] + 14, x, r, serwo)
    for znak in (-1, 1):
        kadlub = kadlub.cut(gniazdo_plata(p, znak))
        lotka = _skrzydlo(w, dzwigar, kieszen, znak, zestaw, konstrukcja, poszycie_g_m2, skora_mm)
        _naped_lotki(w, kieszen, znak, lotka, zestaw)
    _opisz_skrzydla(w, dzwigar, zestaw)
    return kadlub.cut([walec(r + w.luz, 2 * w.polszerokosc, x, -w.polszerokosc, z), *_przejscie(w, kieszen.x_kanalu)])


def _strona(znak):
    return 'Skrzydło lewe' if znak < 0 else 'Skrzydło prawe'


def _skrzydlo(w, dzwigar, kieszen, znak, zestaw, konstrukcja="skorupa", poszycie_g_m2=25., skora_mm=.55):
    """Dodaje skrzydło z wycięciami i zwraca odciętą od niego lotkę."""
    rura, x, z, zasieg = dzwigar
    p, (ya, yb) = w.plat, _lotka(w)
    cale = skrzydlo(p, znak).cut(walec(rura[0] / 2 + w.luz, zasieg, x, 0, z, (0, znak, 0)))
    skrzydlo_ = cale.cut([*_wybrania_serwa(p, kieszen, znak), _forma_lotki(p, ya, yb, znak, 0.0, 0.0), _znak_srodka(w, znak)])
    zajete = (znak * (kieszen.y0 - 3), znak * (kieszen.y + 8 + kieszen.serwo.wymiary[1]))
    druk = 'lekki'
    if konstrukcja == 'kanaly':
        from .drukowane_skrzydlo import wydraz
        skrzydlo_ = wydraz(w, skrzydlo_, dzwigar, kieszen, znak, skora_mm)
        druk = 'kanaly'
    if konstrukcja == 'hybryda':
        from .hybryda import odchudz_skrzydlo
        skrzydlo_, masa, pole, srodek = odchudz_skrzydlo(w, skrzydlo_, dzwigar, kieszen, znak, ya, yb, poszycie_g_m2)
        druk = 'hybryda'
        zestaw.kupne.append(Kupne(f'Poszycie papierowe {_strona(znak).lower()} ({pole:.3f} m²)',
                                  1, T('oklej obie strony otworów, zachowując profil'), masa_g=masa, x_masy=srodek))
        zestaw.krok((_strona(znak),), T('Połącz segmenty na rurze, następnie oklej otwarte pola papierem modelarskim po obu stronach. '
                    'Sprawdź sztywność, masę i odkształcenia; konstrukcja do prób naziemnych.'))
    zestaw.dodaj(_strona(znak), skrzydlo_, kolor=KOLORY['plat'], rozsun=(0, znak * 0.22 * w.b, 0), druk=druk, pion=1,
                 strefy={1: [tuple(sorted(zajete))]})
    return cale.common(_forma_lotki(p, ya, yb, znak, SKOS, SZPARA))


def _nazwa_lotki(w, znak):
    return ('Lotka ' if w.typ.vh else 'Sterolotka ') + ('lewa' if znak < 0 else 'prawa')


def _naped_lotki(w, kieszen, znak, lotka, zestaw):
    """Lotka z dźwignią, serwo w kieszeni i popychacz między nimi."""
    nazwa, przy = _nazwa_lotki(w, znak), _strona(znak)
    y, serwo = znak * 0.22 * w.b, kieszen.serwo
    miejsce, przed, wpust = _dzwignia_lotki(w, znak, kieszen.y)
    lotka = dodaj_dzwignie(zestaw, f'Dźwignia, {nazwa.lower()}', lotka, miejsce, przed, wpust,
                           (0.16 * w.l, y, -0.10 * w.hk), przy)
    zestaw.dodaj(nazwa, lotka, kolor=KOLORY['ogon'], druk='lekki', pion=1, rozsun=(0.16 * w.l, y, 0), przy=przy)
    dno = (kieszen.x, znak * (kieszen.y - serwo.wymiary[2]), kieszen.spod + serwo.wymiary[1] / 2 + 0.1)
    odsun, bok = (0, y, -0.3 * w.hk), V(0, znak * OBOK, 0)
    ramie = dodaj_serwo(zestaw, serwo, uklad_serwa(dno, (1, 0, 0), (0, znak, 0)), znak, odsun, przy)
    dodaj_popychacz(zestaw, ramie + bok, otwor_dzwigni(miejsce) + bok, 1.5, 'z drutu Ø1,5 mm', odsun, przy)


def _znak_srodka(w, znak):
    """Dołek pod skrzydłem w miejscu, w którym model podpiera się palcem przy wyważaniu."""
    y = w.polszerokosc + 25
    dol, _ = w.plat.przeswit(w.x_docelowy, y)
    return walec(1.5, 2.8, w.x_docelowy, znak * y, dol - 2, (0, 0, 1))


def _przejscie(w, x):
    """Otwór między gniazdami skrzydeł i pion do komory na przewody serw."""
    k, z = Komora(w), sum(w.plat.przeswit(x, 0)) / 2
    dol, gora = w.plat.zakres_z()
    koniec = gora + POLKA + 3 if k.nad_platem else dol - POLKA - 3
    return (walec(KANAL, 2 * w.dno_gniazda + 4, x, -w.dno_gniazda - 2, z),
            walec(KANAL, abs(koniec - z), x, 0, min(z, koniec), (0, 0, 1)))


def _dzwignia_lotki(w, znak, y):
    """(miejsce, odległość stopki od zawiasu, głębokość wpustu) dźwigni pod lotką."""
    p = w.plat
    x = p.zawias(y) + SZPARA
    dol, gora = p.przeswit(x, y)
    przed = SKOS * (gora - dol) + 2
    spod, wierzch = p.przeswit(x + przed + 5, y)
    return Punkt((x, znak * y, spod), (0, 0, -1), (0, 1, 0)), przed, min(4.0, 0.6 * (wierzch - spod))


def _opisz_skrzydla(w, dzwigar, zestaw):
    (zew, wew), x, z, zasieg = dzwigar
    dlugosc = int(2 * zasieg - 2)
    masa = math.pi / 4 * (zew ** 2 - wew ** 2) * dlugosc * 1.55e-3       # g; gęstość laminatu 1,55 g/cm³
    rura = walec(zew / 2, dlugosc, x, -dlugosc / 2, z).cut(walec(wew / 2, dlugosc, x, -dlugosc / 2, z))
    nazwa = f'Rura węglowa Ø{liczba(zew)}/{liczba(wew)} mm, odcinek {dlugosc} mm'
    zestaw.kupne.append(Kupne(nazwa, 1, T('dźwigar skrzydła'), rura, (0, 0, 0.45 * w.hk), 'Skrzydło', masa))
    lotki, skrzydla = [_nazwa_lotki(w, s) for s in (-1, 1)], [_strona(s) for s in (-1, 1)]
    zestaw.krok(skrzydla + [f'Dźwignia, {n.lower()}' for n in lotki] + lotki,
                T("Wklej serwa w kieszenie, a przewody wyprowadź kanałem do nasady skrzydła. Wklej dźwignie w stery i przyklej {0} taśmą zawiasową wzdłuż całej górnej krawędzi, ze szczeliną pół milimetra. Ścięty przód ma być od spodu.").format("lotki" if w.typ.vh else "sterolotki"))
    zestaw.krok(['Kadłub'] + skrzydla,
                T("Przełóż rurę Ø{0}×{1} mm przez kadłub, tak by wystawała po równo. Wsuń przewody serw przez otwór między gniazdami do komory i nasuń skrzydła, aż wejdą w gniazda. Do transportu zostaw je bez kleju, a przed lotem oklej styk z kadłubem taśmą dookoła.").format(liczba_j(zew), dlugosc))


# --- usterzenie ---------------------------------------------------------------------

def _forma_steru(x, grubosc, daleko):
    """Zarys steru w płaszczyźnie (x, grubość): pionowa krawędź u góry i ścięcie w dół."""
    x += SZPARA
    return [(x, 1), (daleko, 1), (daleko, -grubosc - 1), (x + SKOS * (grubosc + 1), -grubosc - 1), (x, 0)]


def _usterzenie(w, bryla, kadlub, zestaw):
    """Stateczniki i stery; kadłub kończy się na osi zawiasu."""
    o, g = w.ogon, w.blacha
    kadlub, poziomy, pionowy = usterzenie(w, bryla, kadlub)
    if poziomy is None:
        zestaw.dodaj('Statecznik pionowy', pionowy, kolor=KOLORY['ogon'], rozsun=(0, 0, 0.6 * w.h), druk='plaski', pion=1)
        zestaw.krok(('Statecznik pionowy',), T('Wklej statecznik pionowy w szczelinę grzbietu, dokładnie w pionie.'))
        return kadlub
    x = o.zawias
    przed = pudlo(-1, -w.b, 0, x + 1, 2 * w.b, 2 * w.h)
    kadlub = kadlub.common(pudlo(-w.l, -w.b, 0, w.l + x - 0.3, 2 * w.b, 2 * w.h))

    z = o.z + g / 2
    forma = plyta([V(a, -w.b, z + b) for a, b in _forma_steru(x, g, w.l + 5)], V(0, 2 * w.b, 0))
    wysokosci, poziomy = poziomy.common(forma), poziomy.common(przed)
    kierunku, pionowy = _podziel_pionowy(w, pionowy, przed)
    poziomy, wysokosci = _prety_ogona(w, poziomy, wysokosci, zestaw)
    zestaw.dodaj('Statecznik poziomy', poziomy, kolor=KOLORY['ogon'], rozsun=(0.20 * w.l, 0, 0), druk='plaski', pion=2)
    zestaw.dodaj('Statecznik pionowy', pionowy, kolor=KOLORY['ogon'], rozsun=(0, 0, 0.60 * w.h), druk='plaski', pion=1)
    _stery_ogona(w, wysokosci, kierunku, zestaw)
    _opisz_usterzenie(zestaw)
    return kadlub


def _stery_ogona(w, wysokosci, kierunku, zestaw):
    g, miejsca = w.blacha, _dzwignie_ogona(w)
    for nazwa, ster, odsun, dx in (('Ster wysokości', wysokosci, (0.34 * w.l, 0, 0), (0, 0, -0.15 * w.h)),
                                   ('Ster kierunku', kierunku, (0.16 * w.l, 0, 0.60 * w.h), (0, 0.10 * w.b, 0))):
        ster = dodaj_dzwignie(zestaw, f'Dźwignia, s{nazwa[1:]}', ster, miejsca[nazwa], SKOS * g + 2, g - 1.5,
                              tuple(a + b for a, b in zip(odsun, dx)))
        zestaw.dodaj(nazwa, ster, kolor=KOLORY['plat'], rozsun=odsun, druk='plaski', pion=2 if nazwa == 'Ster wysokości' else 1)


def _opisz_usterzenie(zestaw):
    zestaw.krok(('Statecznik poziomy',),
                T('Wsuń statecznik poziomy od tyłu w szczelinę kadłuba i wklej w niego pręt Ø3 mm, od prawej strony. Wklej serwa w '
                'boki kadłuba, a ich przewody wyprowadź kanałem do komory.'))
    zestaw.krok(('Statecznik pionowy',),
                T('Zablokuj całość wpustem statecznika pionowego. Zanim klej zwiąże, spójrz od tyłu: statecznik poziomy ma być '
                'równoległy do skrzydeł, a pionowy do nich prostopadły.'))
    zestaw.krok(('Dźwignia, ster wysokości', 'Dźwignia, ster kierunku', 'Ster wysokości', 'Ster kierunku'),
                T('Wklej dźwignie, a w ster wysokości pręt Ø2 mm. Ster wysokości przyklej taśmą zawiasową do górnej krawędzi '
                'statecznika, a ster kierunku do jego lewej strony. Oba mają się wychylać swobodnie w obie strony.'))


def _dzwignie_ogona(w):
    """Popychacze biegną po bokach kadłuba: lewy do steru wysokości, prawy do steru kierunku."""
    o, g = w.ogon, w.blacha
    x = o.zawias + SZPARA
    y = -(w.przekroj(w.koniec_kadluba)[0] + 9)
    z = o.spod_steru + 0.22 * (o.wierzch - o.spod_steru)
    return {'Ster wysokości': Punkt((x, y, o.z - g / 2), (0, 0, -1), (0, 1, 0)),
            'Ster kierunku': Punkt((x, g / 2, z), (0, 1, 0), (0, 0, 1))}


def _podziel_pionowy(w, pionowy, przed):
    """(ster kierunku, statecznik); spód steru unosi się, żeby ster wysokości miał miejsce."""
    o, g = w.ogon, w.blacha
    forma = plyta([V(a, -g / 2 - b, 0) for a, b in _forma_steru(o.zawias, g, w.l + 5)], V(0, 0, 2 * w.h))
    dlugosc = w.l + 5 - o.zawias
    nad_sterem = plyta([V(o.zawias, -w.b, o.spod_steru + 1), V(w.l + 5, -w.b, o.spod_steru + 1 + 0.55 * dlugosc),
                        V(w.l + 5, -w.b, 2 * w.h), V(o.zawias, -w.b, 2 * w.h)], V(0, 2 * w.b, 0))
    ster = pionowy.common(forma).common(nad_sterem)
    return max(ster.Solids, key=lambda s: s.Volume), max(pionowy.common(przed).Solids, key=lambda s: s.Volume)


def _prety_ogona(w, poziomy, wysokosci, zestaw):
    """Pręty węglowe w stateczniku i sterze wysokości: łączą segmenty i usztywniają cienką płytę."""
    o = w.ogon
    # W sterze pręt biegnie za wpustem dźwigni.
    x_steru = max(o.zawias + 0.55 * (w.l - o.zawias), o.zawias + SZPARA + SKOS * w.blacha + 12 + 2)
    wynik = []
    for bryla, x, d, nazwa, dx in ((poziomy, (o.wpust[1] + o.zawias) / 2, 3.0, 'Statecznik poziomy', 0.20),
                                   (wysokosci, x_steru, 2.0, 'Ster wysokości', 0.34)):
        dl = int(1.5 * o.polrozpietosc)
        # Otwór otwarty tylko z prawej strony: pręt wsuwa się po sklejeniu segmentów i nie wypada z lewej.
        wynik.append(bryla.cut(walec(d / 2 + 0.15, dl / 2 + o.polrozpietosc + 1, x, -dl / 2 - 0.3, o.z)))
        zestaw.kupne.append(Kupne(f'Pręt węglowy Ø{liczba(d)} mm, odcinek {dl} mm', 1, T('usztywnia usterzenie'),
                                  walec(d / 2, dl, x, -dl / 2, o.z), (dx * w.l, 0, 0), nazwa,
                                  math.pi / 4 * d * d * dl * 1.55e-3))
    return wynik


def _serwa_ogona(w, k, kadlub, zestaw, s):
    """Dwa serwa w bokach kadłuba tuż za skrzydłem, z kanałem na przewody do komory."""
    a, g, _ = s.wymiary
    x1 = k.x1 + 8 + s.uszy / 2 + 3
    x2 = x1 + 0.5 * (s.uszy + a) + 6
    z = sum(w.zakres_z(x1 / w.l)) / 2
    formy, miejsca = [], _dzwignie_ogona(w)
    for x, znak, ster in ((x1, -1, 'Ster wysokości'), (x2, 1, 'Ster kierunku')):
        bok = min(w.polszerokosc_w((x + dx) / w.l, z + dz) for dx in (-s.uszy / 2, s.uszy / 2) for dz in (-g / 2, g / 2))
        if 2 * bok < s.nad_uszami + 6:
            raise ValueError(T('Kadłub za skrzydłem jest za wąski na serwa. Powiększ model latający.'))
        polozenie = uklad_serwa((x, znak * (bok - s.nad_uszami), z), (1, 0, 0), (0, znak, 0))
        kieszen = scal([pudlo(-a / 2 - 0.3, -g / 2 - 0.3, -5, a + 0.6, g + 0.6, 60),
                        pudlo(-s.uszy / 2 - 0.4, -g / 2 - 0.3, s.pod_uszami, s.uszy + 0.8, g + 0.6, 60)])
        kieszen.Placement = polozenie
        formy.append(kieszen)
        odsun = (0, znak * 0.12 * w.b, 0)
        # Do steru wysokości ramię jest skierowane w dół, do steru kierunku – w górę, nad statecznikiem poziomym.
        ramie = dodaj_serwo(zestaw, s, polozenie, -1, odsun, 'Statecznik poziomy')
        koniec = otwor_dzwigni(miejsca[ster]) + (V(0, -OBOK - 1, 0) if znak < 0 else V(0, 0, OBOK + 1))
        dodaj_popychacz(zestaw, ramie + V(0, znak * (OBOK + 1), 0), koniec, 4.0, 'z rurki węglowej Ø4/2 mm z drutem na końcach',
                        odsun, 'Dźwignia, ster')
    kanal = walec(KANAL, x2 - k.x1 + 12, k.x1 - 12, 0, z, (1, 0, 0))
    return kadlub.cut(formy + [kanal]), (x1 - s.uszy / 2 - 3, x2 + s.uszy / 2 + 3)


# --- całość ---------------------------------------------------------------------------

def _przed_platem(w):
    return w.plat.x - POLKA - 2


def _strefy_kadluba(w, k):
    """Odcinki kadłuba, których nie wolno przeciąć: gniazda, ramka silnika, magnesy i ogon."""
    x0, x1, _ = k.pokrywa
    ogon = w.l - w.ogon.cieciwa if w.typ.vh else w.ogon.wpust[0]
    # Za skrzydłem tył pokrywy jest pochylony, więc zajmuje dłuższy odcinek.
    tyl = x1 if x1 <= w.plat.x else x1 + 0.2 * w.hk
    return [(_przed_platem(w), w.plat.x + w.plat.cieciwa + 2), (ogon - 3, w.l), (-1, k.x0 + 8), (x0 - 1, x0 + 12), (x1 - 12, tyl)]


def _wylot(w, k):
    """Otwory w obu bokach na końcu komory: tędy wychodzi powietrze chłodzące regulator i akumulator."""
    x = k.x1 - 12
    return walec(5.0, 2 * w.b, x, -w.b, (k.dno(x) + k.strop(x)) / 2)


def _dobierz_naped(w, k, masy, komplet):
    """(napęd, miejsca podzespołów): najmniejszy napęd, z którym model wyważy się bez ciężarka.

    Cięższy akumulator w nosie jest lepszy niż ołów: daje też dłuższy lot.
    """
    reszta = sum(m for m, _ in masy) + komplet.odbiornik.masa_g
    wszystkie = komplet.kandydaci()
    mocne = [(n, v) for n, v in wszystkie if v.udzwignie(reszta + v.masa_g)] or wszystkie[-1:]
    proby = []
    for klucz, naped in mocne:
        dl = naped.silnik.wymiary[2]
        nos = [(naped.silnik.masa_g, k.x_lica - dl / 2), (naped.masa_smigla_g, k.x_lica - dl - 4)]
        wynik = k.rozmiesc([*masy, *nos], naped, w.x_docelowy, komplet.odbiornik)
        if wynik:
            proby.append((*wynik, naped, klucz))
    if not proby:
        raise ValueError(T('W kadłubie nie ma miejsca na akumulator, regulator i odbiornik. Powiększ model latający.'))
    dobre = [p for p in proby if p[0] <= analiza.dopuszczalna_odchylka(w)]
    _, miejsca, naped, klucz = dobre[0] if dobre else min(proby, key=lambda p: p[0])
    return naped, miejsca, klucz


def _wyposazenie(w, k, zestaw, komplet):
    """Silnik oraz akumulator, regulator i odbiornik w miejscach wynikających z wyważenia."""
    naped, miejsca, klucz = _dobierz_naped(w, k, analiza.masy_zestawu(zestaw), komplet)
    _silnik(w, k, naped, zestaw)
    for e, m, uwaga in zip((naped.akumulator, naped.regulator, komplet.odbiornik), miejsca,
                           ('zasilanie; przesuwaj go przy wyważaniu', 'steruje silnikiem i zasila serwa', 'zdalne sterowanie')):
        dl, szer, wys = m.wymiary
        zestaw.kupne.append(Kupne(e.nazwa, 1, uwaga, pudlo(m.x - dl / 2, -szer / 2, m.z, dl, szer, wys),
                                  (0, 0, 0.75 * w.hk), 'Pokrywa', e.masa_g))
    return naped, miejsca[0], klucz


def _drobne(w, zestaw):
    """Rzeczy bez bryły: przedłużacze, taśma, nadajnik."""
    zestaw.kupne += [
        Kupne('Przedłużacz serwa, co najmniej 30 cm', 4 if w.typ.vh else 2, T('od serwa do odbiornika')),
        Kupne('Taśma zawiasowa do modeli, około 20 mm szeroka', 1, T('zawiasy sterów i styk skrzydeł z kadłubem')),
        Kupne('Taśma rzepowa, 20 cm', 1, T('mocuje akumulator i pozwala go przesuwać')),
        Kupne('Nadajnik i ładowarka do LiPo', 1, T('potrzebne, jeśli jeszcze ich nie masz'))]


def _gornoplat(w):
    """Skrzydło nad środkiem masy samo trochę prostuje przechył, choć nie ma wzniosu."""
    return w.typ.plat.z > 0.7


def osie_sterow(w):
    """Nazwa steru → (punkt osi, kierunek osi, stopnie), do sprawdzenia, czy ster nigdzie nie zawadza."""
    p = w.plat
    ya, yb = _lotka(w)
    wynik = {}
    for znak in (-1, 1):
        a, b = (V(p.zawias(y) + SZPARA / 2, znak * y, p.przeswit(p.zawias(y), y)[1]) for y in (ya, yb))
        wynik[_nazwa_lotki(w, znak)] = (a, b - a, 20)
    if w.typ.vh:
        o, g = w.ogon, w.blacha
        wynik['Ster wysokości'] = (V(o.zawias + SZPARA / 2, 0, o.z + g / 2), V(0, 1, 0), 20)
        wynik['Ster kierunku'] = (V(o.zawias + SZPARA / 2, -g / 2, 0), V(0, 0, 1), 25)
    return wynik


def _wychylenia(w):
    """[(ster, stopnie, mm na krawędzi spływu)] do ustawienia w nadajniku; łagodne, na pierwszy lot."""
    p = w.plat
    y = sum(_lotka(w)) / 2
    lotka = p.natarcie(y) + p.cieciwa_w(y) - p.zawias(y)
    if not w.typ.vh:
        return [('Sterolotki jako lotki', 12, lotka * math.sin(math.radians(12))),
                ('Sterolotki jako ster wysokości', 12, lotka * math.sin(math.radians(12)))]
    ogon = w.l - w.ogon.zawias
    return [(nazwa, kat, c * math.sin(math.radians(kat)))
            for nazwa, kat, c in (('Lotki', 15, lotka), ('Ster wysokości', 15, ogon), ('Ster kierunku', 25, ogon))]


def zbuduj(nazwa_typu, l, b, h, luz=0.2, klucz="auto", konstrukcja="skorupa", poszycie_g_m2=25., podwozie=False, materialy=("LW-PLA","LW-PLA","LW-PLA","PETG"), skora_mm=.55, natarcie_procent=27.5, komplet=None):
    """Zestaw części modelu latającego razem z obliczeniami w polu lot."""
    komplet = komplet or Komplet(klucz)
    if nazwa_typu not in {katalog.MODELE[n][1] for n in katalog.LATAJACE}:
        raise ValueError(T('Ten model jest tylko wystawowy: jego odmiany latającej jeszcze nie opracowano.'))
    w = Uklad(nazwa_typu, l, b, h, luz=luz, szczegoly=False, latajacy=True, natarcie_procent=natarcie_procent)
    k, bryla, zestaw = Komora(w), bryla_kadluba(w), Zestaw()
    dzwigar = _dzwigar(w, OBCIAZENIE * w.pole_platow)
    # Naroża pod magnesy zostają w materiale, bo odejmujemy je od samego wydrążenia.
    kadlub = bryla.cut(_wydrazenie(w, k).cut(_wzmocnienia(w, k)))
    kadlub = _nos(w, k, kadlub, zestaw, komplet.staly('sredni'))
    kadlub = _pokrywa(w, k, bryla, kadlub, zestaw)
    kadlub = _skrzydla(w, kadlub, dzwigar, zestaw, komplet.serwo, konstrukcja, poszycie_g_m2, skora_mm)
    kadlub = _usterzenie(w, bryla, kadlub, zestaw)
    strefy = _strefy_kadluba(w, k)
    if w.typ.vh:
        kadlub, strefa = _serwa_ogona(w, k, kadlub, zestaw, komplet.serwo)
        strefy.append(strefa)
    if podwozie:
        from .podwozie_rc import dodaj
        kadlub, strefa, ogon = dodaj(w, k, bryla, kadlub, zestaw, komplet.staly('duzy'))
        strefy.extend((strefa, ogon))
    # Tuż przed skrzydłem komora zmienia przekrój; cięcie w tym miejscu zostawia ją otwartą
    # z obu stron, więc żaden segment nie ma płaskiego stropu.
    zestaw.czesci.insert(0, Czesc('Kadłub', kadlub.cut(_wylot(w, k)), kolor=KOLORY['kadlub'], strefy={0: strefy},
                                  ciecia=((0, _przed_platem(w)),), druk='lekki', pion=0))
    from .raport import materialy_lotu
    materialy_lotu(zestaw, *materialy)
    naped, akumulator, klucz_napedu = _wyposazenie(w, k, zestaw, komplet)
    _drobne(w, zestaw)
    zestaw.lot = analiza.policz(w, k, zestaw, naped, dzwigar[0], akumulator, 0.0, _gornoplat(w))
    zestaw.lot['stery'] = _wychylenia(w)
    zestaw.lot['naped_klucz'] = klucz_napedu
    zestaw.lot['rura'] = dzwigar[0]
    if naped.uwaga:
        zestaw.uwagi.append(naped.uwaga)
    if konstrukcja == 'kanaly':
        zestaw.uwagi.append(T('Kanały i żebra podłużne w skrzydle są eksperymentalne. Sprawdź podgląd ścieżek, mosty i wytrzymałość połączeń; nie określono wytrzymałości poszycia.'))
    if konstrukcja == 'hybryda':
        zestaw.uwagi.append(T('Skrzydło hybrydowe jest eksperymentalne; sztywność poszycia i podpory druku nie zostały sprawdzone fizycznie.'))
    zestaw.uwagi += zestaw.lot['uwagi']
    return zestaw


def odswiez_obliczenia(zestaw, typ, l, b, h, luz, natarcie_procent=27.5, komplet=None):
    """Po dodaniu złączy przelicz masę i CG z faktycznych segmentów."""
    from types import SimpleNamespace
    stare = zestaw.lot
    w = Uklad(typ, l, b, h, luz=luz, szczegoly=False, latajacy=True, natarcie_procent=natarcie_procent)
    k = Komora(w)
    naped = (komplet or Komplet()).naped_o_kluczu(stare['naped_klucz'])
    akumulator = SimpleNamespace(x=k.x_lica + stare['akumulator_mm'])
    zestaw.uwagi = [u for u in zestaw.uwagi if u not in stare['uwagi']]
    nowe = analiza.policz(w, k, zestaw, naped, stare['rura'], akumulator, stare.get('wznios_stopnie', 0.0), _gornoplat(w))
    zestaw.lot = {**stare, **nowe}
    zestaw.uwagi.extend(nowe['uwagi'])
