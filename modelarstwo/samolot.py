"""Samoloty wystawowe jako zestaw części do złożenia. Wymaga FreeCAD.

Wszystkie połączenia są wsuwane i ustalają położenie bez przyrządu:
- skrzydła: gniazdo o kształcie profilu i wspólny pręt przez kadłub,
- statecznik poziomy: wsuwany od tyłu, blokuje go wpust statecznika pionowego,
- podwozie: wpust w brzuchu kadłuba, koła na osi z tego samego pręta co skrzydła,
- płat górny dwupłata: cztery wsporniki z czopami, gondole: nasuwane na skrzydło.
"""
from dataclasses import dataclass
import math

import Part

from . import profile
from .bryly import V, elementy_profilu, plyta, pudlo, scal, superelipsa, walec
from .ciecie import dodaj_kolki
from .laczenie import polacz_kolkami
from .uklad import PRETY, TYPY, Uklad
from .zestaw import Czesc, Kupne, Zestaw, liczba, liczba_j
from .jezyk import T

__all__ = ['TYPY', 'KOLORY', 'strefy_kadluba', 'zbuduj', 'bryla_kadluba', 'skrzydlo', 'gniazdo_plata', 'usterzenie',
           'ciecie_kadluba', 'kopula', 'slad_kopuly', 'bryla_smigla']

GLEBOKOSC_LINII = 0.35   # rowki podziału blach: widoczne pod farbą, bez osłabiania ścianki
KOLO = 0.047             # promień koła podwozia / długość modelu
KOLORY = {'kadlub': (0.80, 0.24, 0.18), 'plat': (0.93, 0.90, 0.82), 'ogon': (0.93, 0.90, 0.82),
          'drobne': (0.30, 0.33, 0.38), 'kola': (0.16, 0.17, 0.19), 'szyba': (0.45, 0.66, 0.80)}


# --- kadłub -----------------------------------------------------------------

def bryla_kadluba(w, skora=0.0):
    """Kadłub bez gniazd; skora > 0 daje kadłub pomniejszony o tę grubość."""
    przekroje = []
    for t in _polozenia(w.typ.przekroje):
        y, dol, gora, n = w.przekroj(t)
        przekroje.append(superelipsa(t * w.l, max(0.3, y - skora), dol + skora, gora - skora, n))
    return Part.makeLoft(przekroje, True, False)


def _polozenia(przekroje):
    """Przekroje z tabeli zagęszczone tak, by odstęp nie przekraczał 5% długości."""
    wynik = []
    for (a, *_), (b, *_) in zip(przekroje, przekroje[1:]):
        ile = max(1, math.ceil((b - a) / 0.05))
        wynik += [a + (b - a) * i / ile for i in range(ile)]
    return wynik + [przekroje[-1][0]]


def _okna(w, kadlub):
    """Wgłębienia okien i wiatrochronu na głębokość 0,6 mm, do pomalowania."""
    skora = kadlub.cut(bryla_kadluba(w, 0.6))
    z0, z1 = 0.62 * w.hk, w.plat.zakres_z()[0] - 1.5
    r = 0.012 * w.l
    formy = [plyta([V(a * w.l, -w.l, z0), V(b * w.l, -w.l, z0), V(b * w.l, -w.l, z1), V(a * w.l, -w.l, z1)],
                   V(0, 2 * w.l, 0), r) for a, b in w.typ.okna if z1 - z0 > 2 * r]
    # Wiatrochron leży na stromym odcinku kadłuba tuż przed pierwszym oknem.
    x, y, z2, z3 = (w.typ.okna[0][0] - 0.11) * w.l, 0.72 * w.polszerokosc, 0.765 * w.hk, 0.90 * w.hk
    formy.append(plyta([V(x, -y, z2), V(x, y, z2), V(x, 0.86 * y, z3), V(x, -0.86 * y, z3)], V(0.10 * w.l, 0, 0), r))
    return kadlub.cut([skora.common(f) for f in formy])


# --- skrzydła ---------------------------------------------------------------

def _przekroj(p, y, skala=1.0, splaszczenie=1.0, luz=0.0, cieciwa=None):
    """Drut profilu skrzydła p w odległości y; luz > 0 powiększa go na gniazdo."""
    c = cieciwa or p.cieciwa_w(y)
    x0 = (p.x if cieciwa else p.natarcie(y)) + 0.45 * c * (1 - skala)
    punkty = [(x0 + px * c * skala, p.z + pz * c * splaszczenie) for px, pz in p.profil]
    if luz:
        punkty = profile.odsun(punkty, luz)
    return elementy_profilu([V(x, y, z) for x, z in punkty], p.profil)


def skrzydlo(p, znak):
    koniec, zaokraglenie = p.polowa, 0.035 * p.polowa
    druty = [_przekroj(p, znak * p.dno)]
    if p.nasada > p.dno:
        druty.append(_przekroj(p, znak * p.nasada))
    druty += [_przekroj(p, znak * (koniec - zaokraglenie)),
              _przekroj(p, znak * (koniec - 0.35 * zaokraglenie), 0.93, 0.80),
              _przekroj(p, znak * koniec, 0.78, 0.45)]
    return Part.makeLoft(druty, True, True)


def gniazdo_plata(p, znak):
    """Wgłębienie w kadłubie na nasadę skrzydła, z luzem dookoła."""
    luz = p.w.luz
    return Part.makeLoft([_przekroj(p, znak * y, luz=luz, cieciwa=p.cieciwa)
                          for y in (p.dno - luz, 1.6 * p.nasada)], True, True)


def _linie_plata(p, bryla, znak):
    """Rowki lotki i klapy na górnej powierzchni skrzydła."""
    # Skórka to różnica skrzydła i skrzydła opuszczonego – nie trzeba odsuwać powierzchni.
    skorka = bryla.cut(bryla.translated(V(0, 0, -GLEBOKOSC_LINII)))
    r, gora = 0.5, V(0, 0, 2 * p.w.h)
    z = p.z - 0.5 * p.cieciwa
    punkty = [(p.zawias(u * p.polowa), znak * u * p.polowa) for u in (0.16, 0.52, 0.93)]
    formy = [plyta([V(xa, a, z), V(xb, b, z), V(xb + r, b, z), V(xa + r, a, z)], gora)
             for (xa, a), (xb, b) in zip(punkty, punkty[1:])]
    formy += [pudlo(x, y - r / 2, z, p.cieciwa, r, 2 * p.w.h) for x, y in punkty]
    gotowe = bryla.cut(skorka.common(scal(formy)))
    return gotowe if gotowe.isValid() and len(gotowe.Solids) == 1 else bryla


def _pret(w, p, zasieg_min, do=80):
    potrzebny = p.dno + max(8.0, zasieg_min * p.polowa)
    return p.dobierz_pret(w.pret, potrzebny, 0.45 * p.polowa + p.dno, do=do)


def _skrzydla(w, kadlub, pret, zestaw):
    """Gniazda w kadłubie, oba skrzydła i wspólny pręt."""
    d, x, z, zasieg = pret
    p = w.plat
    for znak, nazwa in ((-1, 'Skrzydło lewe'), (1, 'Skrzydło prawe')):
        kadlub = kadlub.cut(gniazdo_plata(p, znak))
        s = skrzydlo(p, znak).cut(walec(d / 2 + w.luz, zasieg, x, 0, z, (0, znak, 0)))
        if w.szczegoly:
            s = _linie_plata(p, s, znak)
        zestaw.dodaj(nazwa, s, kolor=KOLORY['plat'], rozsun=(0, znak * 0.22 * w.b, 0))
    kadlub = kadlub.cut(walec(d / 2 + w.luz, 2 * w.polszerokosc, x, -w.polszerokosc, z))
    dlugosc = int(2 * zasieg - 1)
    zestaw.kupne.append(Kupne(f'Pręt Ø{liczba(d)} mm, odcinek {dlugosc} mm', 1, T('łączy skrzydła przez kadłub'),
                              walec(d / 2, dlugosc, x, -dlugosc / 2, z), (0, 0, 0.45 * w.h), 'Skrzydło'))
    zestaw.krok(('Kadłub', 'Skrzydło lewe', 'Skrzydło prawe'),
                T("Przełóż pręt Ø{0}×{1} mm przez kadłub tak, by wystawał po równo z obu stron. Nasuń skrzydła na pręt i wciśnij ich końce w gniazda. Sprawdź na sucho, potem wklej.").format(liczba_j(d), dlugosc))
    return kadlub


# --- płat górny dwupłata ----------------------------------------------------

def _wspornik(w, y, dol, gora, spod, wierzch, wpust):
    """Pionowa płytka między dwiema bryłami, z czopem długości wpust na każdym końcu.

    dol i gora to (x od, x do, z powierzchni); płytkę docina się samymi bryłami,
    więc przylega do ich krzywizny. Zwraca (wspornik, czop dolny, czop górny).
    """
    g = w.blacha
    pelny = plyta([V(dol[0], y - g / 2, dol[2] - 2), V(dol[1], y - g / 2, dol[2] - 2),
                   V(gora[1], y - g / 2, gora[2] + 2), V(gora[0], y - g / 2, gora[2] + 2)], V(0, g, 0))
    pelny = max(pelny.cut([spod, wierzch]).Solids, key=lambda s: s.Volume)
    czopy = []
    for (a, b, z), od, do in ((dol, -wpust, 2.0), (gora, -2.0, wpust)):
        m, pol = (a + b) / 2, 0.36 * (b - a)
        czopy.append((m - pol, y - g / 2, z + od, 2 * pol, g, do - od))
    return scal([pelny] + [pudlo(*c) for c in czopy]), *czopy


def _szczelina(czop, luz, zapas=0.4):
    x, y, z, a, b, c = czop
    return pudlo(x - luz, y - luz, z - zapas, a + 2 * luz, b + 2 * luz, c + 2 * zapas)


def _miejsce_wspornika(w, y, srodkowy):
    """(x od, x do, z) na dole i na górze wspornika oraz długość jego czopów."""
    p = w.gorny
    c = p.cieciwa_w(y)
    xg = p.natarcie(y) + 0.56 * c
    xd = xg if srodkowy else w.plat.natarcie(y) + 0.56 * w.plat.cieciwa_w(y)
    zd = _wierzch_kadluba(w, xd / w.l, y) if srodkowy else w.plat.przeswit(xd, y)[1]
    # Czop nie może przebić płata na wylot, a najcieńszy jest płat przy końcówce.
    wpust = min(5.0, 0.55 * min(_grubosc(q, y, 0.68) for q in ((p,) if srodkowy else (p, w.plat))))
    return (xd - 0.20 * c, xd + 0.20 * c, zd), (xg - 0.16 * c, xg + 0.16 * c, p.przeswit(xg, y)[0]), wpust


def _plat_gorny(w, bryla, kadlub, zestaw):
    """Górny płat z dwóch połówek i cztery wsporniki wpuszczone w kadłub i w skrzydła."""
    p = w.gorny
    dolne = {c.nazwa: c for c in zestaw.czesci}
    polowki = []
    for znak, strona in ((-1, 'lewy'), (1, 'prawy')):
        polowka, czesc = skrzydlo(p, znak), dolne['Skrzydło ' + ('lewe' if znak < 0 else 'prawe')]
        for rodzaj, y in (('środkowy', 0.55 * w.polszerokosc), ('zewnętrzny', 0.72 * p.polowa)):
            srodkowy = rodzaj == 'środkowy'
            dol, gora, wpust = _miejsce_wspornika(w, y, srodkowy)
            wspornik, na_dole, na_gorze = _wspornik(w, znak * y, dol, gora, bryla if srodkowy else czesc.ksztalt,
                                                    polowka, wpust)
            if srodkowy:
                kadlub = kadlub.cut(_szczelina(na_dole, w.luz))
            else:
                czesc.ksztalt = czesc.ksztalt.cut(_szczelina(na_dole, w.luz))
            polowka = polowka.cut(_szczelina(na_gorze, w.luz))
            zestaw.dodaj(f'Wspornik {rodzaj} {strona}', wspornik, rodzaj=f'Wspornik {rodzaj}',
                         kolor=KOLORY['drobne'], rozsun=(0, 0, 0.35 * w.h))
        polowki.append(polowka)
    _polacz_polowki(w, polowki, zestaw)
    return kadlub


def _polacz_polowki(w, polowki, zestaw):
    """Pręt przez obie połowy górnego płata i opis montażu."""
    p = w.gorny
    # Pręt idzie przed wspornikami, bo ich czopy zajmują środek cięciwy.
    d, x, z, zasieg = _pret(w, p, 0.18, do=34)
    for znak, strona, polowka in zip((-1, 1), ('lewa', 'prawa'), polowki):
        s = polowka.cut(walec(d / 2 + w.luz, zasieg, x, 0, z, (0, znak, 0)))
        zestaw.dodaj(f'Płat górny, połowa {strona}', _linie_plata(p, s, znak) if w.szczegoly else s,
                     kolor=KOLORY['plat'], rozsun=(0, 0, 0.75 * w.h))
    dlugosc = int(2 * zasieg - 1)
    zestaw.kupne.append(Kupne(f'Pręt Ø{liczba(d)} mm, odcinek {dlugosc} mm', 1, T('łączy połowy płata górnego'),
                              walec(d / 2, dlugosc, x, -dlugosc / 2, z), (0, 0, 1.0 * w.h), 'Płat górny'))
    zestaw.krok([f'Wspornik {r} {s}' for r in ('środkowy', 'zewnętrzny') for s in ('lewy', 'prawy')],
                T('Wklej wsporniki: środkowe w grzbiet kadłuba, zewnętrzne w skrzydła. Zanim klej zwiąże, przyłóż '
                'na sucho płat górny, żeby stanęły pod właściwym kątem.'))
    zestaw.krok(('Płat górny, połowa lewa', 'Płat górny, połowa prawa'),
                T("Sklej połowy płata górnego na pręcie Ø{0}×{1} mm. Po związaniu nałóż płat z góry na cztery czopy i wklej.").format(liczba_j(d), dlugosc))


def _grubosc(p, y, u):
    """Grubość skrzydła p w odległości y i w ułamku u cięciwy."""
    dol, gora = p.przeswit(p.natarcie(y) + u * p.cieciwa_w(y), y)
    return gora - dol


def _wierzch_kadluba(w, t, y):
    """Wysokość grzbietu kadłuba w odległości y od osi."""
    szer, dol, gora, n = w.przekroj(t)
    return (dol + gora) / 2 + (gora - dol) / 2 * (1 - (y / szer) ** n) ** (1 / n)


# --- ogon -------------------------------------------------------------------

def usterzenie(w, bryla, kadlub):
    """(kadłub z wrębami, statecznik poziomy albo None, statecznik pionowy)."""
    o, g, luz = w.ogon, w.blacha, w.luz
    xa, xb = o.wpust
    dno = max(w.zakres_z(xa / w.l)[0], w.zakres_z(xb / w.l)[0]) + 1.2
    dno = min(dno, o.z - g / 2 - 1.0) if o.cieciwa else o.z + 0.12 * w.hk
    szczelina = pudlo(xa - luz, -g / 2 - luz, dno - 0.3, xb - xa + 2 * luz, g + 2 * luz, 2 * w.h)
    poziomy = None
    if o.cieciwa:
        poziomy = _plyta_pozioma(w).cut(szczelina)
        kadlub = kadlub.cut(pudlo(w.l - o.cieciwa - luz, -w.b, o.z - g / 2 - luz, w.l, 2 * w.b, g + 2 * luz))
    kadlub = kadlub.cut(szczelina)

    c, wys = o.cieciwa_v, o.wierzch - o.spod_steru
    x0 = w.l - c
    pelny = plyta([V(x0, -g / 2, o.spod_steru), V(x0 + 0.38 * c, -g / 2, o.wierzch),
                   V(w.l - 0.07 * c, -g / 2, o.wierzch), V(w.l, -g / 2, o.spod_steru)],
                  V(0, g, 0), [0, min(0.12 * c, 0.3 * wys), min(0.08 * c, 0.2 * wys), 0])
    pionowy = max(pelny.cut(bryla).Solids, key=lambda s: s.Volume)
    # Wpust sięga ponad grzbiet na tyle, żeby na całej długości zrósł się z płytą.
    grzbiet = max(w.zakres_z(xa / w.l)[1], w.zakres_z(xb / w.l)[1], o.spod_steru)
    return kadlub, poziomy, scal([pionowy, pudlo(xa, -g / 2, dno, xb - xa, g, grzbiet - dno + 1)])


def _plyta_pozioma(w):
    o, g = w.ogon, w.blacha
    x0, skos, b = w.l - o.cieciwa, 0.22 * o.cieciwa, o.polrozpietosc
    polowa = min(0.8 * b, w.przekroj(x0 / w.l)[0] + 1)
    z = o.z - g / 2
    return plyta([V(x0, -polowa, z), V(x0, polowa, z), V(x0 + skos, b, z), V(w.l, b, z), V(w.l, -b, z),
                  V(x0 + skos, -b, z)], V(0, 0, g), [0, 0] + [0.16 * o.cieciwa] * 4)


def _ogon(w, bryla, kadlub, zestaw):
    kadlub, poziomy, pionowy = usterzenie(w, bryla, kadlub)
    if w.szczegoly:
        poziomy, pionowy = _linie_ogona(w, poziomy, pionowy)
    if poziomy:
        zestaw.dodaj('Statecznik poziomy', poziomy, kolor=KOLORY['ogon'], rozsun=(0.26 * w.l, 0, 0))
        zestaw.krok(('Statecznik poziomy',), T('Wsuń statecznik poziomy od tyłu w poprzeczną szczelinę kadłuba, '
                                             'aż prostokątny otwór trafi pod szczelinę w grzbiecie.'))
    zestaw.dodaj('Statecznik pionowy', pionowy, kolor=KOLORY['ogon'], rozsun=(0, 0, 0.60 * w.h))
    zestaw.krok(('Statecznik pionowy',), T('Włóż statecznik pionowy z góry. Jego wpust przechodzi przez statecznik '
                                         'poziomy i go blokuje, więc klej wystarczy tutaj.') if poziomy else
                T('Wklej statecznik pionowy z góry w szczelinę grzbietu.'))
    return kadlub


def _linie_ogona(w, poziomy, pionowy):
    """Rowki steru wysokości i steru kierunku, po obu stronach."""
    o, g, d = w.ogon, w.blacha, GLEBOKOSC_LINII
    if poziomy:
        poziomy = poziomy.cut([pudlo(o.zawias, -w.b, z, 0.5, 2 * w.b, 1 + d)
                               for z in (o.z + g / 2 - d, o.z - g / 2 - 1)])
    pionowy = pionowy.cut([pudlo(o.zawias, y, o.spod_steru - 1, 0.5, 1 + d, 2 * w.h)
                           for y in (g / 2 - d, -g / 2 - 1)])
    return poziomy, pionowy


# --- podwozie, śmigło, gondole, kabina, podstawka ---------------------------

@dataclass
class _Golen:
    """Wymiary podwozia; wszystkie położenia w układzie modelu."""
    x: float            # środek w osi kadłuba
    szer: float         # szerokość płyty, z której są nogi
    grubosc: float
    dol: float          # spód kadłuba w tym miejscu
    wpust: float        # wysokość wpustu w kadłubie
    a: float            # półszerokość wpustu
    y: float            # położenie oczek
    r_kola: float
    otwor: float        # promień otworu na oś


def _wymiary_goleni(w, pret):
    dol, gora = w.zakres_z(w.typ.podwozie_x)
    a, g = 0.40 * w.polszerokosc, max(2.4, 0.013 * w.l)
    return _Golen(w.typ.podwozie_x * w.l, max(5.0, 0.036 * w.l), g, dol, min(5.0, 0.16 * (gora - dol)),
                  a, max(1.7 * w.polszerokosc, a + 3 * g), KOLO * w.l, pret / 2 + w.luz)


def _golen(m, bryla):
    """Goleń z jednej płyty: drukuje się na boku, więc warstwy biegną wzdłuż nóg."""
    x0, g, oko, spod = m.x - m.szer / 2, m.grubosc, m.otwor + 2.0, m.dol - 0.6 * m.grubosc
    wzdluz = V(m.szer, 0, 0)
    bryly = [plyta([V(x0, y, z) for y, z in ((-m.a, spod), (m.a, spod), (m.a, m.dol + m.wpust), (-m.a, m.dol + m.wpust))],
                   wzdluz)]
    for s in (-1, 1):
        noga = ((m.a - g, spod), (m.a, m.dol + 0.2), (m.y + g / 2, m.r_kola + 0.4 * oko),
                (m.y + g / 2, m.r_kola), (m.y - g / 2, m.r_kola))
        bryly.append(plyta([V(x0, s * y, z) for y, z in noga], wzdluz))
        bryly.append(walec(oko, g, m.x, s * m.y - g / 2, m.r_kola))
    golen = scal(bryly).cut(walec(m.otwor + 0.1, 4 * m.y, m.x, -2 * m.y, m.r_kola))
    # Zaokrąglony brzuch schodzi ku bokom, więc nadmiar nad powierzchnią zdejmuje sam kadłub.
    return golen.cut(bryla.cut(pudlo(x0, -m.a, m.dol - 1, m.szer, 2 * m.a, m.wpust + 1)))


def _podwozie(w, bryla, kadlub, pret, zestaw):
    """Goleń we wpuście pod kadłubem i dwa koła na wspólnej osi."""
    # Oś biegnie w poprzek pod brzuchem, więc w małym modelu musi być cieńsza niż pręt skrzydeł.
    miejsce = 2 * (w.zakres_z(w.typ.podwozie_x)[0] - KOLO * w.l - 0.4)
    pret = next(p for p in PRETY if p <= max(PRETY[-1], min(pret, miejsce)) + 1e-6)
    m = _wymiary_goleni(w, pret)
    w_dol = -0.30 * w.h - 8
    zestaw.dodaj('Podwozie', _golen(m, bryla), kolor=KOLORY['drobne'], rozsun=(0, 0, w_dol))
    szer_kola = max(4.0, 0.030 * w.l)
    od = m.y + m.grubosc / 2 + 0.5
    for nazwa, strona in (('Koło lewe', -1), ('Koło prawe', 1)):
        y = od if strona > 0 else -od - szer_kola
        zestaw.dodaj(nazwa, _kolo(m.r_kola, szer_kola, pret, w.luz, m.x, y, strona), rodzaj='Koło',
                     kolor=KOLORY['kola'], rozsun=(0, strona * 0.10 * w.b, w_dol))
    dlugosc = int(2 * (od + szer_kola) - 1)
    zestaw.kupne.append(Kupne(f'Pręt Ø{liczba(pret)} mm, odcinek {dlugosc} mm', 1, T('oś kół podwozia'),
                              walec(pret / 2, dlugosc, m.x, -dlugosc / 2, m.r_kola), (0, 0, w_dol), 'Podwozie'))
    zestaw.krok(('Podwozie', 'Koło lewe', 'Koło prawe'),
                T("Przełóż oś Ø{0}×{1} mm przez oba oczka podwozia i wklej na jej końce koła, gładką stroną do środka. Oś ma się obracać w oczkach. Wklej podwozie we wpust pod kadłubem.").format(liczba_j(pret), dlugosc))
    x0, luz = m.x - m.szer / 2, w.luz
    kadlub = kadlub.cut(pudlo(x0 - luz, -m.a - luz, m.dol - 1, m.szer + 2 * luz, 2 * (m.a + luz), m.wpust + 1.3))
    return kadlub, (x0 - 1.5, x0 + m.szer + 1.5)


def _kolo(r, szer, os_, luz, x, y, strona):
    """Opona i wgłębiona felga od zewnątrz; płaska strona wewnętrzna na stół."""
    kolo = Part.makeCylinder(r, szer)
    kolo = kolo.makeFillet(min(0.28 * szer, 0.2 * r), [e for e in kolo.Edges if e.Closed])
    felga = Part.makeCylinder(0.62 * r, szer, V(0, 0, szer - min(1.2, 0.2 * szer)))
    piasta = Part.makeCylinder(max(os_ / 2 + luz + 0.8, 0.24 * r), 2 * szer)
    kolo = kolo.cut(felga.cut(piasta)).cut(Part.makeCylinder(os_ / 2 + luz, szer))
    kolo.rotate(V(), V(1, 0, 0), -90 * strona)
    kolo.translate(V(x, y if strona > 0 else y + szer, r))
    return kolo


def bryla_smigla(rn, promien, grubosc, otwor):
    """Śmigło dwułopatowe, płaskie z tyłu: drukuje się na leżąco bez podpór."""
    obrys_lopaty = ((0.0, 0.42), (0.35, 0.62), (0.70, 0.58), (1.0, 0.30))
    bryly = [walec(0.92 * rn, grubosc, 0, 0, 0, (1, 0, 0))]
    for s in (-1, 1):
        p = [V(0, -s * szer * rn, s * u * promien) for u, szer in obrys_lopaty]
        p += [V(0, s * szer * rn, s * u * promien) for u, szer in obrys_lopaty[::-1]]
        bryly.append(plyta(p, V(0.75 * grubosc, 0, 0), [0, 0, 0, 0.2 * rn, 0.2 * rn, 0, 0, 0]))
    return scal(bryly).cut(walec(otwor, 3 * grubosc, -grubosc, 0, 0, (1, 0, 0)))


def _kolpak(rn, dlugosc, otwor, wglab):
    """Połowa elipsoidy z podstawą w x = 0, skierowana ku ujemnym x."""
    luk = Part.Ellipse(V(-dlugosc, 0, 0), V(0, 0.92 * rn, 0), V()).toShape(0, math.pi / 2)
    a, b = luk.Vertexes[0].Point, luk.Vertexes[-1].Point
    polowa = Part.Face(Part.Wire([luk, Part.makeLine(b, V()), Part.makeLine(V(), a)]))
    return polowa.revolve(V(), V(1, 0, 0), 360).cut(walec(otwor, wglab, -wglab, 0, 0, (1, 0, 0)))


def _smiglo(w, kadlub, pret, zestaw):
    """Śmigło na nosie kadłuba."""
    _, y, dol, gora, _ = w.typ.przekroje[0]
    z = (dol + gora) / 2 * w.hk
    rn = min(y * w.polszerokosc, (gora - dol) * w.hk / 2)
    return _smiglo_na(w, kadlub, (0, 0, z), rn, min(0.15 * w.l, z - 0.05 * w.hk), pret, zestaw)


def _smiglo_na(w, bryla, punkt, rn, promien, pret, zestaw, strona=''):
    """Śmigło na osi wklejonej w płaski nos bryły i kołpak na jej końcu.

    punkt: środek nosa, rn: promień nosa, strona: dopisek do nazw w gondolach.
    """
    d = next(p for p in PRETY if p <= min(pret, 2 * (rn - 1.6)) + 1e-6)
    otwor, w_nosie, grubosc = d / 2 + w.luz, min(0.055 * w.l, 14), max(2.4, 0.013 * w.l)
    dl_kolpaka = 1.5 * rn
    w_kolpaku = 0.55 * dl_kolpaka
    x, y, z = punkt
    bok = (0.0 if not strona else (-0.3 if strona == 'lewe' else 0.3) * w.b)

    smiglo = bryla_smigla(rn, promien, grubosc, otwor + 0.1)
    smiglo.translate(V(x - grubosc - 0.4, y, z))                  # po 0,4 mm luzu z obu stron
    kolpak = _kolpak(rn, dl_kolpaka, otwor, w_kolpaku)
    kolpak.translate(V(x - grubosc - 0.8, y, z))
    nazwy = tuple(n + (f', {strona}' if strona else '') for n in ('Śmigło', 'Kołpak śmigła'))
    zestaw.dodaj(nazwy[0], smiglo, rodzaj='Śmigło', kolor=KOLORY['drobne'], rozsun=(-0.10 * w.l, bok, 0))
    zestaw.dodaj(nazwy[1], kolpak, rodzaj='Kołpak śmigła', kolor=KOLORY['kadlub'], rozsun=(-0.20 * w.l, bok, 0))

    dlugosc = int(w_nosie + grubosc + 0.8 + w_kolpaku - 0.6)
    zestaw.kupne.append(Kupne(f'Pręt Ø{liczba(d)} mm, odcinek {dlugosc} mm', 1, T('oś śmigła'),
                              walec(d / 2, dlugosc, x + w_nosie - 0.3 - dlugosc, y, z, (1, 0, 0)),
                              (-0.15 * w.l, bok, 0), nazwy[0]))
    zestaw.krok(nazwy, T("Wklej oś Ø{0}×{1} mm w nos {2}, nałóż śmigło bez kleju i wklej kołpak na koniec osi. Zostaw śmigłu pół milimetra luzu, żeby się obracało.").format(liczba_j(d), dlugosc, "gondoli" if strona else T("kadłuba")))
    return bryla.cut(walec(otwor, w_nosie + 1, x - 1, y, z, (1, 0, 0))), (-1, w_nosie + 1.5)


def _gondole(w, pret, zestaw):
    """Gondole silnikowe nasuwane na skrzydła od końca aż do zaklinowania na zbieżności."""
    r, przed, dlugosc = (u * w.l for u in w.typ.gondole)
    p = w.plat
    promien = 0.105 * w.l
    y = w.polszerokosc + promien + 0.02 * w.l
    x0, z = p.x - przed, p.z - 0.30 * r
    ksztalt = ((0.0, 0.62), (0.08, 0.84), (0.22, 1.0), (0.50, 1.0), (0.72, 0.82), (0.90, 0.52), (1.0, 0.30))
    for znak, strona in ((-1, 'lewe'), (1, 'prawe')):
        srodek = znak * y
        gondola = Part.makeLoft([superelipsa(t * dlugosc, k * r, -k * r, k * r, 2.2) for t, k in ksztalt], True, False)
        gondola.translate(V(x0, srodek, z))
        gondola = gondola.cut(Part.makeLoft([_przekroj(p, srodek + s * (r + 2), luz=w.luz) for s in (-1, 1)], True, True))
        nazwa = f'Gondola {"lewa" if znak < 0 else "prawa"}'
        zestaw.krok((nazwa,), T('Nasuń gondolę na skrzydło od strony końcówki, aż oprze się na zbieżności. Sprawdź, czy '
                              'obie są w tej samej odległości od kadłuba, i wklej.'))
        gondola, _ = _smiglo_na(w, gondola, (x0, srodek, z), 0.62 * r, promien, pret, zestaw, strona)
        zestaw.dodaj(nazwa, gondola, kolor=KOLORY['kadlub'], rozsun=(0, znak * (p.polowa - y + 2 * r), 0))


def kopula(w, luz=0.0):
    """Pełna bryła osłony, symetryczna względem dna kabiny; połowę nad dnem bierze osłona."""
    od, do, dno, szczyt = w.typ.kabina
    z, hk = dno * w.hk, (szczyt - dno) * w.hk
    # (położenie, szerokość względem kadłuba, wysokość względem szczytu)
    ksztalt = ((0.0, 0.50, 0.0), (0.12, 0.72, 0.52), (0.32, 0.86, 0.95), (0.50, 0.86, 1.0),
               (0.75, 0.76, 0.70), (0.92, 0.58, 0.25), (1.0, 0.50, 0.0))
    druty = []
    for t, udzial, k in ksztalt:
        x = od + t * (do - od)
        # Końce osłony zrównane z grzbietem, żeby za kabiną nie został dół.
        wys = max(k * hk, w.zakres_z(x)[1] - z + 0.2)
        druty.append(superelipsa(x * w.l + luz * (2 * t - 1), udzial * w.polszerokosc_w(x, z) + luz,
                                 z - wys - luz, z + wys + luz, 2.2))
    return Part.makeLoft(druty, True, False)


def slad_kopuly(w, luz):
    """Obrys osłony na dnie kabiny jako ściana."""
    return Part.Face(kopula(w, luz).slice(V(0, 0, 1), w.typ.kabina[2] * w.hk)[0])


def _kabina(w, kadlub, zestaw):
    """Osłona kabiny na płaskim dnie: drukuje się kopułą do góry, bez podpór."""
    od, do, dno, _ = w.typ.kabina
    z = dno * w.hk
    oslona = kopula(w).common(pudlo(0, -w.b, z, w.l, 2 * w.b, 2 * w.h))
    kadlub = kadlub.cut(slad_kopuly(w, w.luz).extrude(V(0, 0, 2 * w.h)))
    kadlub, oslona, kolki, srednica = polacz_kolkami(kadlub, oslona, 2, z, 3.0, w.luz)
    zestaw.dodaj('Osłona kabiny', oslona, kolor=KOLORY['szyba'], rozsun=(0, 0, 0.45 * w.hk))
    nazwy = dodaj_kolki(zestaw, [(k, srednica) for k in kolki], (0, 0, 0.22 * w.hk))
    zestaw.krok((*nazwy, 'Osłona kabiny'), T('Pomaluj wnętrze wgłębienia, włóż kołki i wklej osłonę kabiny z góry.'))
    return kadlub, (od * w.l - 1.5, do * w.l + 1.5)


def _podstawka(w, kadlub, pret, zestaw):
    """Stojak dla modelu bez podwozia: stopa i pręt w brzuchu kadłuba."""
    x = (w.typ.plat.x + 0.3 * w.typ.plat.cieciwa) * w.l
    dol = w.zakres_z(x / w.l)[0]
    glebokosc, wys = min(8.0, 0.2 * w.h), 0.55 * w.h
    ro = pret / 2 + w.luz
    kadlub = kadlub.cut(walec(ro, glebokosc + 2, x, 0, dol - 2, (0, 0, 1)))
    g = max(4.0, 0.02 * w.l)
    spod = dol - wys
    a, b = 0.20 * w.l, 0.13 * w.l
    stopa = plyta([V(x - a, -b, spod), V(x + a, -b, spod), V(x + a, b, spod), V(x - a, b, spod)], V(0, 0, g), 0.6 * b)
    tuleja = Part.makeCone(ro + 6, ro + 3, 8, V(x, 0, spod + g))
    stopa = scal([stopa, tuleja]).cut(walec(ro, g + 8, x, 0, spod + 1.2, (0, 0, 1)))
    zestaw.dodaj('Podstawka', stopa, kolor=KOLORY['drobne'], rozsun=(0, 0, -0.6 * w.h))
    dlugosc = int(dol + glebokosc - 0.5 - (spod + 1.2))
    zestaw.kupne.append(Kupne(f'Pręt Ø{liczba(pret)} mm, odcinek {dlugosc} mm', 1, T('słupek podstawki'),
                              walec(pret / 2, dlugosc, x, 0, spod + 1.3, (0, 0, 1)), (0, 0, -0.3 * w.h), 'Podstawka'))
    zestaw.krok(('Podstawka',), T("Wklej słupek Ø{0}×{1} mm w podstawkę. Model nakłada się na niego bez kleju otworem w brzuchu.").format(liczba_j(pret), dlugosc))
    return kadlub, (x - ro - 1.5, x + ro + 1.5)


# --- całość -----------------------------------------------------------------

def ciecie_kadluba(w, strefy):
    """Miejsce głównego cięcia: za skrzydłem, kabiną i podwoziem.

    Kadłub drukuje się na stojąco w częściach także na dużej drukarce:
    położony dotyka stołu jedną linią i wymaga podpór na całej długości.
    """
    ogon = w.ogon.wpust[0] - 3
    koniec = max(b for _, b in strefy)
    # W delcie skrzydło sięga ogona, więc tniemy tuż przed nim: gniazdo zostaje w tylnej części.
    return koniec if koniec < ogon - 10 else min(a for a, b in strefy if b == koniec)


def strefy_kadluba(w):
    o = w.ogon
    przod_ogona = w.l - o.cieciwa if o.cieciwa else o.wpust[0]
    return [(w.plat.x - 2, w.plat.x + w.plat.cieciwa + 2)], (przod_ogona - 3, w.l)


def zbuduj(nazwa_typu, l, b, h, pret=3.0, luz=0.15, szczegoly=True):
    """Zestaw części samolotu wystawowego w położeniu gotowego modelu."""
    w = Uklad(nazwa_typu, l, b, h, pret, luz, szczegoly)
    zestaw = Zestaw()
    dzwigar = _pret(w, w.plat, 0.18)
    d = dzwigar[0]
    if d < pret - 1e-6:
        zestaw.uwagi.append(T("Pręt Ø{0} mm jest za gruby do tego skrzydła, użyto Ø{1} mm.").format(liczba_j(pret), liczba_j(d)))
    bryla = bryla_kadluba(w)
    kadlub = _okna(w, bryla) if w.typ.okna and szczegoly else bryla
    kadlub = _skrzydla(w, kadlub, dzwigar, zestaw)
    if w.typ.gondole:
        _gondole(w, d, zestaw)
    if w.gorny:
        kadlub = _plat_gorny(w, bryla, kadlub, zestaw)
    kadlub = _ogon(w, bryla, kadlub, zestaw)
    strefy, strefa_ogona = strefy_kadluba(w)
    if w.typ.podwozie_x:
        kadlub, strefa = _podwozie(w, bryla, kadlub, d, zestaw)
    else:
        kadlub, strefa = _podstawka(w, kadlub, d, zestaw)
    strefy.append(strefa)
    if w.typ.smiglo:
        kadlub, strefa = _smiglo(w, kadlub, d, zestaw)
        strefy.append(strefa)
    if w.typ.kabina:
        kadlub, strefa = _kabina(w, kadlub, zestaw)
        strefy.append(strefa)
    ciecie = ciecie_kadluba(w, strefy)
    zestaw.czesci.insert(0, Czesc('Kadłub', kadlub, kolor=KOLORY['kadlub'], strefy={0: strefy + [strefa_ogona]},
                                  ciecia=((0, ciecie),)))
    return zestaw
