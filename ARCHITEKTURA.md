# Architektura Modelarstwa

Niższa warstwa nie importuje wyższej.

| Warstwa | Moduły | FreeCAD |
|---|---|---|
| Dane i obliczenia | `katalog`, `projekt`, `zestaw`, `planowanie`, `profile`, `mechanika`, `podzespoly`, `bezpieczenstwo`, `raport` | nie |
| Projekt samolotu | `fizyka` (wzory i źródła), `uklad` (proporcje), `wyposazenie` (katalog części i `Komplet`), `komora`, `analiza`, `latwosc`, `dobor` | nie |
| Konstrukcje rzeczywiste | `wierne/karty` (wymiary oryginałów, skale, NEM 314) | nie |
| Bryły | `granice`, `bryly`, `laczenie`, `ciecie`, `kolizje`, `orientacja`, `mocowania`, `probnik`, `zlacza` | tak |
| Modele | `samolot`, `latajacy`, `szkolny`, `samochod`, `pozostale`, `wierne/tabor`, `wierne/auto`, `wierne/jednoslad`, `wierne/sm42`, `wierne/eu07`, `wierne/ol49`, `wierne/syrena`, `wierne/fiat126`, `wierne/sokol`, `wierne/wfm`, `modele`, `geometria`, `feature_modelarstwo` | tak |
| Wyniki | `dokument`, `instrukcja`, `instrukcja_lotu`, `eksport` | tak |
| Okno | `gui/panel`, `gui/narzedzia`, `gui/kontrolki`, `gui/polecenia`, `gui/styl`, `gui/podpowiedzi` | tak |

## Droga modelu

1. `Projekt` trzyma parametry i zapisuje się w JSON.
2. `modele.zbuduj` zwraca `Zestaw`: części w położeniu gotowego modelu, elementy kupowane i kroki montażu.
3. `ciecie.podziel_zestaw` dzieli części na drukarkę i dopisuje kołki oraz krok klejenia.
4. `dokument.zapisz` wstawia zestaw do FreeCAD, `eksport.eksportuj` zapisuje pliki.

## Samolot

1. `uklad.Uklad` liczy z proporcji `Typ` cały obrys: kadłub, skrzydła, stateczniki o zadanej objętości i docelowy środek ciężkości.
2. `samolot.zbuduj` robi z niego zestaw wystawowy, a `latajacy.zbuduj` latający. Kadłub, skrzydła i usterzenie to te same funkcje.
3. W odmianie latającej `komora.Komora` szuka miejsca na wyposażenie, a `analiza.policz` zapisuje wyniki w `Zestaw.lot`.

## Zasady, które łatwo złamać

- Gabaryt i objętość bierz z `granice`, nigdy z `Shape.BoundBox` ani `Shape.Volume` na zaokrąglonych bryłach.
- Przekroje jednej bryły muszą mieć wspólne parametry krzywej (`bryly.krzywa`).
- Nazwy klas i właściwości w `feature_modelarstwo` są zapisane w dokumentach użytkowników.
- `InitGui.py` FreeCAD wykonuje bez zmiennych globalnych: importy tylko wewnątrz metod.

## Nowy model

1. Dodaj wpis w `TYPY` modułu `uklad` (samolot) albo `samochod`, a dla nowej kategorii własny moduł z `TYPY` i `zbuduj`.
2. Dopisz model w `katalog.MODELE` i `OPISY`, obraz w `zasoby/podglad`.
3. Do `OPRACOWANE` trafia dopiero wtedy, gdy przechodzi `tests/test_modele.py`, łącznie z kolejnością montażu.
4. Do `LATAJACE` trafia dopiero wtedy, gdy przechodzi `tests/test_latajace.py`: wyniki w normie, wolne stery i środek ciężkości bez ciężarka.

### Szkolny (2.3)

Moduł `uklad_szkolny.py` przechowuje obliczenia bez FreeCAD; `szkolny.py` buduje jawne ścianki i łączniki bez ogólnego automatu podziału, wykorzystuje istniejące klasy Zestaw, analizę i katalog wyposażenia. Materiały jawne liczą objętość faktycznej bryły, a nie skorupę ze slicera. Kontrola przecięć BRep i rzut siatki CAD to alternatywne ścieżki wyłącznie dla tej konstrukcji.

### Szkolny pełny (2.4)

`szkolne_lotki.py` wydziela lotki końcowych segmentów i dodaje mocowania serw, dźwignie oraz popychacze neutralne. `szkolny_podwozie.py` generuje geometrię wymiennego podwozia i kupowanych elementów. Masa wszystkich elementów pełnego szkolnego trafia do istniejącej analizy przed obliczeniem wyważenia. Wspólne generatory zachowują poprzednie ścieżki.

### Modele wierne (3.0)

1. `wierne/karty.py` trzyma kartę oryginału: wymiary, proponowane skale, źródła i uproszczenia. `katalog` wstawia z niej model w skali domyślnej, a `Projekt` pilnuje proporcji: szerokość i wysokość zawsze wynikają z długości.
2. Generator dostaje samą długość modelu. `tabor.Miara` przelicza milimetry oryginału na model i nie pozwala szczegółom zejść poniżej tego, co da się wydrukować.
3. `wierne/tabor.py` jest wspólny dla lokomotyw: ostoja, wózki, zderzaki, koła drukowane albo łożyska na kupione zestawy kołowe. Nowa lokomotywa to stałe `Lok` i własne nadwozie. Tak samo `wierne/auto.py` (klasa `Auto`: nadwozie z przekrojów, podział nad osiami, koła, zderzaki) służy samochodom, a `wierne/jednoslad.py` (rury ramy, koła, płyty widelca, korpus z dwóch połówek) motocyklom. Parowóz Ol49 ma własną sztywną ostoję i kocioł, a z `tabor.py` bierze tender.
4. Nowy model wierny: karta w `KARTY`, moduł `wierne/<typ>.py` z funkcją `zbuduj`, obraz w `zasoby/podglad`, a dla odmiany na tory `toczny=True` w karcie. Do katalogu trafia, gdy przechodzi `tests/test_wierne.py` we wszystkich skalach z karty.

### Wyposażenie, łatwość lotu i dobór (3.0)

`Projekt.komplet()` składa `wyposazenie.Komplet` z kluczy katalogu albo z liczb użytkownika i przekazuje go generatorom. `analiza.policz` dopisuje do `Zestaw.lot` ocenę z `latwosc.ocen`. `dobor.przewiduj` liczy masę z mas wzorcowych grup części (zmierzonych na bryłach) i wyważa model tymi samymi klasami `Komora` i `UkladSzkolny`, których używa budowa; po zmianie generatora wzorce w `dobor.WZORCE` trzeba zmierzyć od nowa, a pilnuje tego test porównujący przewidywanie z budową.
