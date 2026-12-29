# Architektura Modelarstwa

Niższa warstwa nie importuje wyższej.

| Warstwa | Moduły | FreeCAD |
|---|---|---|
| Dane i obliczenia | `katalog`, `projekt`, `zestaw`, `planowanie`, `profile`, `mechanika`, `podzespoly`, `bezpieczenstwo`, `raport` | nie |
| Projekt samolotu | `fizyka` (wzory i źródła), `uklad` (proporcje), `wyposazenie`, `komora`, `analiza` | nie |
| Bryły | `granice`, `bryly`, `laczenie`, `ciecie`, `kolizje`, `orientacja`, `mocowania`, `probnik`, `zlacza` | tak |
| Modele | `samolot`, `latajacy`, `samochod`, `pozostale`, `modele`, `geometria`, `feature_modelarstwo` | tak |
| Wyniki | `dokument`, `instrukcja`, `instrukcja_lotu`, `eksport` | tak |
| Okno | `gui/panel`, `gui/narzedzia`, `gui/polecenia`, `gui/styl`, `gui/podpowiedzi` | tak |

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
