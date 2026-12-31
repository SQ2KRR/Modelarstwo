"""Zapis zestawu do druku, bez modyfikowania złożenia CAD."""
import csv
import os
import re
from pathlib import Path
import tempfile
import unicodedata

from .granice import wymiary
from .instrukcja import instrukcja_html, zakupy
from .orientacja import optymalna_orientacja
from .probnik import opis_probnika, probnik_luzu
from .projekt import nastepna_wersja
from .raport import DRUK
from .zestaw import liczba
from .jezyk import T, Tn

__all__ = ['FORMATY', 'eksportuj', 'nazwa_pliku', 'siatka']

FORMATY = ('stl', '3mf', 'step')
# (odchyłka liniowa mm, kątowa rad) – od najlepszej dla druku
DOKLADNOSCI = ((0.05, 0.2), (0.04, 0.17), (0.03, 0.25), (0.08, 0.3), (0.02, 0.15), (0.06, 0.12))
SMUKLOSC_OD = 6.0        # wysokość do węższego boku podstawy


def nazwa_pliku(tekst):
    """Tekst bez polskich znaków i odstępów: „Koło lewe” → „kolo_lewe”."""
    tekst = tekst.lower().replace('ł', 'l').replace('×', 'x')
    tekst = unicodedata.normalize('NFKD', tekst).encode('ascii', 'ignore').decode()
    # Przecinek dziesiętny staje się kropką, a zwykły znika: „Dźwignia, lotka lewa” → „dzwignia_lotka_lewa”.
    tekst = re.sub(r'(?<=\d),(?=\d)', '.', tekst)
    return '_'.join(''.join(z if z.isalnum() or z == '.' else ' ' for z in tekst).split())


def _wskazowka(ustawienie, druk):
    x, y, z = wymiary(ustawienie.ksztalt)
    rady = []
    if ustawienie.podpory_mm2 > druk.podpory_od:
        rady.append(T('włącz podpory'))
    if z > SMUKLOSC_OD * min(x, y) and 'brim' not in druk.opis:
        rady.append(T('włącz obrzeże (brim)'))
    ustawienia = [] if druk is DRUK['zwykly'] else [druk.opis]
    return ', '.join(ustawienia + (rady or [T('bez podpór')]))


def siatka(ksztalt):
    """Szczelna siatka bryły.

    Zależnie od skali jeden podział powierzchni zostawia mikroszczelinę, a sąsiedni
    jest szczelny, więc zamiast łatać dziury próbujemy kilku dokładności.
    """
    import MeshPart
    for liniowa, katowa in DOKLADNOSCI:
        # Świeża kopia: inaczej MeshPart przejmuje zgrubną siatkę z widoku 3D.
        wynik = MeshPart.meshFromShape(Shape=ksztalt.copy(True, False), LinearDeflection=liniowa,
                                       AngularDeflection=katowa, Relative=False)
        if not wynik.isSolid():
            wynik.removeDuplicatedPoints()
            wynik.harmonizeNormals()
            wynik.fillupHoles(20)
        if wynik.isSolid() and not wynik.hasNonManifolds():
            return wynik
    return None


def _zapisz_bryle(ksztalt, plik):
    if plik.suffix == '.step':
        ksztalt.exportStep(str(plik))
        return
    wynik = siatka(ksztalt)
    if wynik is None:
        raise ValueError(T("Nieszczelna siatka: {0}. Zmień długość modelu o milimetr lub zapisz jako STEP.").format(plik.name))
    wynik.write(str(plik))


def _wolny_katalog(katalog, projekt):
    """Istniejącego zestawu nie nadpisujemy: kolejny dostaje następny numer wersji."""
    wersja = projekt.wersja
    while (Path(katalog) / f'{nazwa_pliku(projekt.model)}-{wersja}').exists():
        wersja = nastepna_wersja(wersja)
    return Path(katalog) / f'{nazwa_pliku(projekt.model)}-{wersja}', projekt.w_wersji(wersja)


def _zapisz_czesci(zestaw, projekt, katalog, format_):
    """Jeden plik na rodzaj części; zwraca wiersze do instrukcji i tabeli."""
    wydruki = []
    for nr, (rodzaj, czesci) in enumerate(zestaw.rodzaje().items(), 1):
        druk = DRUK[czesci[0].druk]
        ustawienie = optymalna_orientacja(czesci[0].ksztalt, projekt.pole_mm, podstawa=druk.podstawa,
                                          pion=czesci[0].pion)
        if ustawienie is None:
            raise ValueError(T("Część „{0}” nie mieści się w drukarce. Włącz dzielenie części lub zmniejsz model.").format(rodzaj))
        sztuk = f'_x{len(czesci)}' if len(czesci) > 1 else ''
        plik = f'{nr:02d}_{nazwa_pliku(rodzaj)}{sztuk}-{projekt.wersja}.{format_}'
        _zapisz_bryle(ustawienie.ksztalt, katalog / plik)
        wydruki.append((plik, rodzaj, len(czesci), wymiary(ustawienie.ksztalt), _wskazowka(ustawienie, druk)))
    return wydruki


def _zapisz_tabele(plik, naglowki, wiersze):
    # utf-8-sig i średnik: tak plik otwiera się poprawnie w polskim Excelu.
    with plik.open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f, delimiter=';')
        w.writerow(naglowki)
        w.writerows(wiersze)


def _zapisz_opisy(zestaw, projekt, katalog, wydruki):
    v = projekt.wersja
    _zapisz_tabele(katalog / f'czesci-{v}.csv',
                   (T('Plik'), T('Część'), T('Sztuk'), 'X_mm', 'Y_mm', 'Z_mm', T('Druk')),
                   [(p, Tn(n), s, *(liczba(x) for x in w), u) for p, n, s, w, u in wydruki])
    _zapisz_tabele(katalog / f'do_kupienia-{v}.csv', (T('Element'), T('Sztuk'), T('Do czego')), [(Tn(n), i, Tn(u)) for n, i, u in zakupy(zestaw)])
    (katalog / f'parametry-{v}.json').write_text(projekt.json(), encoding='utf-8')
    (katalog / f'instrukcja-{v}.html').write_text(
        instrukcja_html(projekt, zestaw, wydruki, opis_probnika(projekt.os_mm)), encoding='utf-8')


def eksportuj(zestaw, projekt, katalog, format_='stl'):
    """Zapisuje pliki do druku, instrukcję i wykazy. Zwraca (katalog zestawu, projekt)."""
    if format_ not in FORMATY:
        raise ValueError(T("Nieznany format: {0}. Dostępne: {1}.").format(format_, ", ".join(FORMATY)))
    cel, projekt = _wolny_katalog(katalog, projekt)
    # Składamy w katalogu tymczasowym, żeby błąd w połowie nie zostawił niepełnego zestawu.
    with tempfile.TemporaryDirectory(dir=katalog) as tmp:
        roboczy = Path(tmp) / 'zestaw'
        roboczy.mkdir()
        wydruki = _zapisz_czesci(zestaw, projekt, roboczy, format_)
        _zapisz_bryle(probnik_luzu(projekt.os_mm), roboczy / f'00_probnik_luzu-{projekt.wersja}.{format_}')
        _zapisz_opisy(zestaw, projekt, roboczy, wydruki)
        os.rename(roboczy, cel)
    return cel, projekt
