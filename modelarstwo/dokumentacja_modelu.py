"""Dokumentacja modelu w układzie wspólnym dla dodatków SQ2KRR. Wymaga FreeCAD.

Korzysta z tego samego zestawu co pliki do druku i instrukcja HTML, więc części, kroki i lista zakupów
nie mogą się z nimi rozejść. Instrukcja z rysunkiem każdego kroku zostaje osobnym zapisem w tym samym oknie.
"""
import Part

from . import __version__, instrukcja, instrukcja_lotu
from . import dokumentacja_wspolna as wspolna
from .granice import wymiary
from .jezyk import T, Tn
from .raport import DRUK
from .zestaw import liczba_j

__all__ = ['dokument_modelu']

# Nos modelu wskazuje –X, więc patrzymy od strony nosa, z boku i z góry, tak samo jak podgląd w panelu.
KIERUNEK = (1.0, 1.0, -.75)


def _razem(ksztalty):
    return ksztalty[0] if len(ksztalty) == 1 else Part.makeCompound(ksztalty)


def _rozsuniety(ksztalt, wektor):
    kopia = ksztalt.copy()
    kopia.translate(wspolna._wektor(*wektor))
    return kopia


def _czesci(zestaw):
    """Jedna pozycja na rodzaj części, tak jak w plikach do druku; sztuki jednego rodzaju rozchodzą się każda w swoją stronę."""
    wynik = []
    for nazwa, sztuki in zestaw.rodzaje().items():
        pierwsza = sztuki[0]
        wynik.append(wspolna.Czesc(
            Tn(nazwa), _razem([c.ksztalt for c in sztuki]), tuple(pierwsza.kolor), ilosc=len(sztuki), uwagi=DRUK[pierwsza.druk].opis,
            wymiary=tuple(round(x, 1) for x in wymiary(pierwsza.ksztalt)), rozsunieta=_razem([_rozsuniety(c.ksztalt, c.rozsun) for c in sztuki])))
    for kupne in zestaw.kupne:
        if kupne.ksztalt:
            wynik.append(wspolna.Czesc(Tn(kupne.nazwa), kupne.ksztalt, ilosc=kupne.ilosc, pochodzenie='zakup', uwagi=kupne.uwaga,
                                       rozsunieta=_rozsuniety(kupne.ksztalt, kupne.rozsun)))
    return wynik


def _parametry(projekt):
    l, b, h = (liczba_j(round(x, 1)) for x in projekt.wymiary_modelu())
    return [(T('Model'), Tn(projekt.model)), (T('Wersja projektu'), projekt.wersja),
            (T('Długość × szerokość × wysokość'), f'{l} × {b} × {h} mm'), (T('Luz na stronę'), f'{liczba_j(projekt.luz_mm)} mm'),
            (T('Średnica pręta'), f'{liczba_j(projekt.os_mm)} mm')]


def _ciecie(czesci):
    """Wzdłuż, przez płaszczyznę symetrii: widać kadłub od środka, gniazda skrzydeł i osie. Zdejmujemy połowę od strony patrzącego."""
    return wspolna._gabaryt(czesci).Center, wspolna._wektor(0, -1, 0)


def _ostrzezenie(zestaw):
    if not zestaw.lot:
        return instrukcja.OSTRZEZENIE
    return instrukcja_lotu.OSTRZEZENIE_SZKOLNY if zestaw.lot.get('wariant') == 'szkolny' else instrukcja_lotu.OSTRZEZENIE


def dokument_modelu(projekt, zestaw, probnik=''):
    uwagi = [T('Wydrukuj najpierw plik 00_probnik_luzu. {0}').format(probnik)] if probnik else []
    if zestaw.lot:
        uwagi.append(T('Model latający: ustawienia druku każdej grupy części, ocenę łatwości pilotażu i listę kontrolną przed lotem zawiera '
                       '„Instrukcja krok po kroku (HTML)…”.'))
    czesci = _czesci(zestaw)
    return wspolna.Dokument(
        tytul=Tn(projekt.model), podtytul=T('Modelarstwo {0} · wersja projektu {1}').format(__version__, projekt.wersja),
        czesci=czesci, parametry=_parametry(projekt), kroki=[krok.opis for krok in zestaw.kroki], kierunek=KIERUNEK, ciecie=_ciecie(czesci),
        tabele=[(T('Do kupienia i docięcia'), (T('Element'), T('Szt.'), T('Do czego')), [(Tn(n), i, u) for n, i, u in instrukcja.zakupy(zestaw)])],
        uwagi=[*uwagi, *zestaw.uwagi, _ostrzezenie(zestaw)])
