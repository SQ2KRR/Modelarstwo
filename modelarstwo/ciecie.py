"""Podział części na segmenty mieszczące się w drukarce. Wymaga FreeCAD."""
from dataclasses import dataclass, replace

import FreeCAD as App
import Part

from . import planowanie
from .granice import objetosc, odcinki, wymiary
from .laczenie import FILAMENT, polacz_kolkami
from .zestaw import Krok, Kupne, Zestaw, liczba
from .jezyk import T, Tn

__all__ = ['podziel_zestaw', 'dziel', 'przetnij', 'dodaj_kolki']

V = App.Vector
MAKS_SEGMENTOW = 60


@dataclass
class _Zlacza:
    """Ustawienia i zapis tego, co powstało na stykach jednej części."""
    kolki: bool
    srednica: float
    luz: float
    bryly: list
    bez_kolka: int = 0


def przetnij(ksztalt, os, x):
    """Dzieli bryłę płaszczyzną prostopadłą do osi. Zwraca (przed, za)."""
    zakres = odcinki(ksztalt)
    polowy = []
    for od, do in ((zakres[os][0] - 1, x), (x, zakres[os][1] + 1)):
        rog = [z[0] - 1 for z in zakres]
        bok = [z[1] - z[0] + 2 for z in zakres]
        rog[os], bok[os] = od, do - od
        polowy.append(ksztalt.common(Part.makeBox(*bok, V(*rog))))
    cala = objetosc(ksztalt)
    if abs(sum(objetosc(p) for p in polowy) - cala) > 0.005 * cala:
        raise ValueError(T('Podział: utrata objętości.'))
    return polowy


def _nastepne_ciecie(ksztalt, pole, czesc):
    """(oś, położenie) kolejnego cięcia albo None, gdy część już pasuje."""
    zakres = odcinki(ksztalt)
    for os, x in czesc.ciecia:
        if zakres[os][0] + 1 < x < zakres[os][1] - 1:
            return os, x
    licz, przydzial = planowanie.plan_ciecia([b - a for a, b in zakres], pole, czesc.pion)
    os = max(range(3), key=lambda i: licz[i])
    if licz[os] == 1:
        return None
    return os, planowanie.miejsce_ciecia(*zakres[os], przydzial[os], czesc.strefy.get(os, ()))


def _tnij(ksztalt, pole, czesc, zlacza, glebokosc=0):
    ciecie = _nastepne_ciecie(ksztalt, pole, czesc)
    if ciecie is None:
        return [ksztalt]
    if glebokosc > MAKS_SEGMENTOW:
        raise ValueError(T('Zbyt wiele segmentów – zmniejsz model lub wybierz większą drukarkę.'))
    os, x = ciecie
    a, b = przetnij(ksztalt, os, x)
    if zlacza.kolki:
        a, b, nowe, srednica = polacz_kolkami(a, b, os, x, zlacza.srednica, zlacza.luz)
        zlacza.bryly += [(k, srednica) for k in nowe]
        zlacza.bez_kolka += not nowe
    wynik = []
    for polowa in (a, b):
        for bryla in polowa.Solids:
            wynik += _tnij(bryla, pole, czesc, zlacza, glebokosc + 1)
    return wynik


def _podziel_czesc(czesc, pole, zlacza):
    segmenty = _tnij(czesc.ksztalt, pole, czesc, zlacza)
    if len(segmenty) > MAKS_SEGMENTOW:
        raise ValueError(T("{0}: {1} segmentów – zmniejsz model lub wybierz większą drukarkę.").format(Tn(czesc.nazwa), len(segmenty)))
    if len(segmenty) == 1:
        return [replace(czesc, ksztalt=segmenty[0])]
    return [replace(czesc, nazwa=f'{czesc.nazwa} {i}', ksztalt=s,
                    rodzaj=f'{czesc.rodzaj} {i}')
            for i, s in enumerate(segmenty, 1)]


def dodaj_kolki(zestaw, bryly, rozsun=(0, 0, 0)):
    """Dopisuje kołki do zestawu: drukowane jako części, z filamentu jako kupne.

    Zwraca nazwy kołków drukowanych.
    """
    nazwy = []
    for bryla, srednica in bryly:
        dlugosc = liczba(round(max(wymiary(bryla)), 1))
        if srednica == FILAMENT:
            zestaw.kupne.append(Kupne(f'Filament 1,75 mm, odcinek {dlugosc} mm', 1,
                                      T('kołek ustalający'), bryla, rozsun))
            continue
        rodzaj = f'Kołek {liczba(srednica)}×{dlugosc}'
        nazwy.append(f'{rodzaj} nr {1 + sum(c.rodzaj == rodzaj for c in zestaw.czesci)}')
        zestaw.dodaj(nazwy[-1], bryla, rodzaj=rodzaj, kolor=(0.85, 0.72, 0.30),
                     rozsun=rozsun)
    return nazwy


def podziel_zestaw(zestaw, pole, kolki=True, srednica=4.0, luz=0.15):
    """Dzieli części zestawu, które nie mieszczą się w drukarce."""
    czesci, zestaw.czesci = zestaw.czesci, []
    for czesc in czesci:
        zlacza = _Zlacza(kolki, srednica, luz, [])
        segmenty = _podziel_czesc(czesc, pole, zlacza)
        zestaw.czesci += segmenty
        kolki_czesci = dodaj_kolki(zestaw, zlacza.bryly, czesc.rozsun)
        if len(segmenty) > 1:
            _opisz_podzial(zestaw, czesc, segmenty, kolki_czesci, zlacza)
    return zestaw


def _opisz_podzial(zestaw, czesc, segmenty, nazwy_kolkow, zlacza):
    """Dopisuje klejenie segmentów przed pierwszym krokiem, który używa części."""
    nazwy = [s.nazwa for s in segmenty]
    ile = T('dwóch') if len(segmenty) == 2 else str(len(segmenty))
    opis = T("Sklej część „{0}” z {1} segmentów.").format(Tn(czesc.nazwa), ile)
    if czesc.nazwa == 'Kadłub' and any('Podwozie próbne' in u for u in zestaw.uwagi):
        opis += T(' Przed sklejeniem włóż wzmocnienie podwozia do środka i sprawdź dostęp do nakrętek.')
    if zlacza.bryly:
        opis += T(' Najpierw włóż kołki na sucho i sprawdź, czy styk się domyka.')
    if zlacza.bez_kolka:
        opis += T(" Styków bez kołka: {0} – ustaw je na płaskiej powierzchni.").format(zlacza.bez_kolka)
        zestaw.uwagi.append(T("{0}: brakło miejsca na kołek (styków: {1}), zostaje klejenie na płask.").format(Tn(czesc.nazwa), zlacza.bez_kolka))
    for krok in zestaw.kroki:
        krok.czesci = tuple(n for c in krok.czesci
                            for n in (nazwy if c == czesc.nazwa else [c]))
    gotowe = sum(k.opis.startswith(T('Sklej część')) for k in zestaw.kroki)
    zestaw.kroki.insert(gotowe, Krok((*nazwy, *nazwy_kolkow), opis))


def dziel(czesci, pole, kolki=False, srednica=3., luz=.15):
    """Podział zwykłej listy (nazwa, bryła) – dla brył spoza zestawów."""
    zestaw = Zestaw()
    for nazwa, ksztalt in czesci:
        zestaw.dodaj(nazwa, ksztalt)
    return podziel_zestaw(zestaw, pole, kolki, srednica, luz).pary()
