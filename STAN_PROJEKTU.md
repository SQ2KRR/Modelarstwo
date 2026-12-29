# Stan projektu 2.5

## Poprawka 2.5 (29.12.2026)

Poprawiono początkowy rozmiar panelu ustawień. Geometria modeli i format danych bez zmian. Test układu doków wykonano w Qt poza FreeCAD; pełna weryfikacja FreeCAD 1.1 pozostaje do wykonania. Silnik geometryczny bez zmian.

## Próby 2.4 – kompletny szkolny

Punkt wyjścia: lokalna wersja 2.3. Zachowano wszystkie warianty, dodano osobną wartość konstrukcji `szkolny_pelny`. Format istniejących danych (schemat 6) nie zmienił się; 2.3 nie zna nowej wartości, ale 2.4 otwiera dawne projekty. Badano MT2204 3S (440 g deklarowanego ciągu), PLA, mocowania PETG, poszycie 0,45 mm, podwozie włączone, pole 170×170×170 mm.

| Parametr | 600×860×170 | 600×950×190 |
|---|---:|---:|
| Masa z klejem i przewidywanym balastem | 807 g | 848 g |
| Balast | 15 g | 17 g |
| Powierzchnia | 14,45 dm² | 15,96 dm² |
| Obciążenie | 55,9 g/dm² | 53,1 g/dm² |
| Prędkość minimalna, Cz max=1 | 34,0 km/h | 33,2 km/h |
| Ciąg/ciężar dla 440 g | 0,55 | 0,52 |
| Lotka (długość × cięciwa) | 132×44 mm | 147×44 mm |
| Rozstaw kół | 172 mm | 190 mm |
| Prześwit nominalny przy poziomym kadłubie | 22 mm | 22 mm |
| Części drukowane | 43 | 43 |

Obie konfiguracje: 43 pojedyncze prawidłowe bryły, każda ma orientację na polu druku, brak wykrytych przecięć objętościowych części i modelowanych podzespołów w neutrum. Oddzielny test samej lotki względem nieruchomego płata: ±15° bez wykrytego przecięcia. Nie jest to potwierdzenie całej kinematyki (popychacz, orczyk, taśma, mocowania) ani sztywności. Podwozie: drut sprężynowy Ø3/2, płytki i dolna obejma, koła 50/25 mm, stałe kółko ogonowe; brak sprawdzenia statycznego i dynamicznego. Dźwignia lotki jest osobną drukowaną częścią, adapter serwa ma kanały na opaski. Cztery serwa wymagają pomiaru wydajności BEC.

Automatyczne testy Pythona: 127 testów, 86 zaliczonych, 41 pominiętych z braku FreeCAD. Dwa pełne zestawy sprawdzone niezależnie w FreeCAD 1.0; GUI w FreeCAD 1.1 i slicer pozostają do sprawdzenia na komputerze użytkownika. Większy płat ograniczono do półrozpiętości statecznika 168 mm (rzeczywisty współczynnik objętości Vh ≈0,443). Pojedynczy test geometrii nie obejmuje wszystkich skal ani napędów. Dodatkowe ostrzeżenie o ciągu poniżej 0,6 ciężaru w pełnym szkolnym: oba presety mają niewielki zapas. Nie są gotowe do oblotu.

Wygenerowano przykładowy dokument FCStd pełnego 860 mm, ponownie go otwarto i odczytano parametry oraz 43 części. Wygenerowano również instrukcję HTML (13,9 MB). Analiza innych konstrukcji i dalsze wnioski: INSPIRACJE_2.4.md. Prace są lokalne; nie dokonano publikacji GitHub.

## Próby 2.3 – autorski szkolny

Punkt wyjścia: kompletna lokalna wersja 2.2; nie zmieniono wcześniejszych generatorów. 
Preset szkolny: 600 × 860 × 170 mm, cięciwa 168 mm, powierzchnia 14,45 dm², natarcie 33%, wznios 2×6°, 3 kanały. Poszycie płata nominalnie 0,45 mm, materiał PLA, mocowania PETG; MT2204 3S (założony katalogowy ciąg 440 g, do pomiaru na własnym zestawie). Dźwigar kupowany Ø8/6 mm, łącznik stalowy Ø5 mm, pozostałe wyposażenie kupowane.

| Wynik obliczeniowy | Wartość |
|---|---:|
| Masa z klejem i wyposażeniem | 674 g |
| Przewidywany balast | 0 g |
| Obciążenie powierzchni | 46,7 g/dm² |
| Prędkość minimalna, Cz max=1 | 31,1 km/h |
| Zapas stateczności w położeniu baterii | 10,7% cięciwy |
| Ciąg/ciężar, przy 440 g ciągu | 0,65 |

W pierwszej iteracji masa 849 g zawierała 99 g balastu; poprawiono poszycie, tuleje, położenie natarcia, rozstaw wyposażenia i usterzenie. Końcowy preset: 34 pojedyncze poprawne bryły, orientacja na polu 170×170×170 mm, brak wykrytych przecięć objętościowych (bez sprawdzenia ruchu). Pierwotne sprawdzanie kolizji z próbkowaniem styku kończyło proces FreeCAD 1.0; nowa odmiana używa osobnej kontroli przecięć bryłowych, a pozostałe modele zachowują poprzedni algorytm.

Python bez FreeCAD: 124 testy, 84 zaliczone, 40 pominiętych. Obliczenie, geometria, orientacja i kontrola przecięć jednego presetu szkolnego sprawdzone osobno w FreeCAD 1.0. Wygenerowano także kompletną instrukcję HTML (9,46 MB) z widokiem rozstrzelonym, rzutami, przekrojem siatki i krokami montażowymi. Standardowe HLR w TechDraw kończyło proces; wariant szkolny używa rzutów siatki CAD bez ukrywania zasłoniętych linii. Nie zweryfikowano FreeCAD 1.1 na komputerze użytkownika, slicera, wytrzymałości, kinematyki, druku i oblotu. Dostępny zakres rozmiarów 500–850 mm długości nie jest zakresem zweryfikowanych konstrukcji; nie wszystkie kombinacje zmieszczą się na drukarce ani zapewnią wyważenie. Brak podwozia; nie twierdzimy, że powolny lot jest zapewniony. Dalszy etap: próbka poszycia, ważenie i test statyczny wzmocnień.

## Próby 2.2
Wybrano rozwój lokalny na podstawie kompletnej paczki 2.1. Wydanie nie jest publikacją na GitHub.

Wyniki (FreeCAD 1.0, modele niepodzielone, MT2204 3S 440 g ciągu, wszystkie mocowania PLA):
| Geometria | Materiał płatowca | Natarcie | Masa z szacowanym balastem | Obciążenie |
|---|---|---:|---:|---:|
| 660×960×225, skorupa | PLA | 27,5% | 1167 g | 76,5 g/dm² |
| 660×960×225, kanały CAD | PLA | 27,5% | 1298 g | 85,1 g/dm² |
| 660×960×225, kanały CAD | LW-PLA | 27,5% | 752 g | 49,3 g/dm² |
| 495×720×169, skorupa | PLA | 27,5% | 717 g | 83,5 g/dm² |
| 495×720×169, skorupa | PLA | 34% | 633 g | 73,8 g/dm² |
| 495×880×169, skorupa | PLA | 34% | 688 g | 65,6 g/dm² |

Po przesunięciu skrzydła przy 720 mm przewidywany balast zmniejszył się ze 119 do 31 g. Żaden z przetestowanych wariantów ze zwykłego PLA nie przeszedł wszystkich kryteriów wstępnych. Kanały odjęły około 75% objętości pełnej bryły nieruchomej części skrzydła, ale dodają powierzchnie wewnętrzne, dlatego oszacowanie masy wydruku jest większe od skorupy generowanej przez slicer. Nie jest to dowód rzeczywistej masy ani wytrzymałości. Nie zaleca się druku całego samolotu przed próbą jednego segmentu i zważeniem.

Python bez FreeCAD: 119 testów, 80 zaliczonych, 39 pominiętych. Osobny test kanałów uruchomiony w FreeCAD 1.0: poprawna pojedyncza bryła lewa i prawa, symetria objętości, zmniejszenie objętości względem pełnej bryły. Model 495×720×169 z natarciem 34% i PLA podzielono bez kołków dla pola 176×176×176 mm na 24 poprawne części; masa po podziale około 630 g. Próba z kołkami zakończyła proces FreeCAD 1.0 bez raportu; nie potwierdzono poprawności tego wariantu. Dalsze próby: podgląd Bambu Studio, kolizje w kompletnym złożeniu, rzeczywiste masy, wytrzymałość i oblot; nie potwierdzono GUI w FreeCAD 1.1.

Wariant kanałowy tworzy żebra podłużne tylko w nieruchomej części skrzydła; kadłub, lotki i usterzenie nadal wykorzystują geometrię 2.1 i ustawienia slicera. Grubość jest nominalna i zmienna na krzywiźnie profilu. Nie dodano wzniosu, dokładnej konstrukcji drewnianej, optymalizacji cięciwy ani nowej sylwetki. 


## Próby 2.1
Źródłowy punkt wyjścia: GitHub SQ2KRR/Modelarstwo, main 453f3786964a613fd709fe2cb250e58bd19bd6f8.
Poniższy odbiór wersji 2.0 jest historyczny, nie jest automatycznie potwierdzeniem wersji 2.1.

FreeCAD 1.0: zbudowano górnopłat 660×960×225 z MT2204 3S, skorupowy i hybrydowy; odpowiednio około 683 g i 664 g przed podziałem (wliczając szacowany balast). Hybrydowy w skali 1,2 około 954 g – za niski ciąg. Nie potwierdzono wydruku, wytrzymałości ani lotu.


- Wariant hybrydowy z podwoziem: utworzono 19 poprawnych części drukowanych przed podziałem, około 695 g z szacowanym balastem.
- Python bez FreeCAD: 112 testów, 74 zaliczone, 38 pominiętych. Próby podziału, kolizji i rysunków w dostępnym FreeCAD 1.0 nie zakończyły się poprawnie (proces zakończył pracę bez raportu). Nie potwierdzono tych funkcji dla nowych opcji ani GUI w FreeCAD 1.1.
- Nie wykonano pomiaru rozstawu i głębokości gwintów silnika użytkownika. Płyta zakłada typowy rozstaw dwóch par; krzyżak może wymagać innej płyty.
- Katalog MT2204: 2S 6×3 przy 8 V: 240 g, 6,4 A, 51,2 W; 3S 6×3 przy 12 V: 440 g, 11,5 A, 138 W. Nie są to pomiary egzemplarza użytkownika. Gabaryt i masa akumulatorów, regulatora i śmigła: założenia projektowe. Nie dodano RS2205 jako zestawu 1 kg, ponieważ brakuje potwierdzonych parametrów konkretnego regulatora, pakietu i śmigła.
- Nie wykonano nowej sylwetki, wzniosu, drewnianych listew, własnych wymiarów wyposażenia, automatycznego wyszukiwania najmniejszej skali ani oblotu. Nie publikowano na GitHub.

## Sprawdzone cyfrowo (wersja 2.0)
Linux, FreeCAD 26.3 i 1.1.3, uruchamiane z paczki wydania:
- Wszystkie 20 modeli i pięć odmian latających: każda część jest jedną poprawną bryłą, części się nie przenikają.
- Jedenaście zestawów i pięć odmian latających: każdą część da się włożyć w kolejności z instrukcji. Sprawdzono ruch po drodze, a nie tylko położenie końcowe.
- Stery odmian latających wychylone o 20° (ster kierunku o 25°) w obie strony niczego nie dotykają. Dotyczy to też dźwigni.
- Wyposażenie mieści się bez kolizji, a przewody serw mają drożny kanał do komory.
- Środek ciężkości wypada w zaplanowanym miejscu bez ciężarka, a wszystkie obliczenia lotu są w zalecanych zakresach.
- Segmenty odmian latających ustawiają się na stole bez podpór; zostają mostki do 14 mm nad gniazdami i kieszeniami. Sprawdzono skale od 0,8 do 1,25 i pola druku od 170 do 246 mm.

## Niesprawdzone
- Wydruk i montaż jakiejkolwiek części: luzy, trzymanie wkrętów, kołków i magnesów, mostkowanie gniazd.
- **Lot.** Masy lekkiego PLA, klej i wyposażenie są szacunkiem. Pierwszy wydruk trzeba zważyć i porównać z obliczeniami.
- Wytrzymałość skorupy, sztywność skrzydeł na skręcanie i drgania (flutter).
- Windows, Linux Mint, Flatpak i FreeCAD starszy niż 1.1.

## Znane ograniczenia
- Odmiana latająca jest policzona dla skal od 0,8 do 1,25 wielkości domyślnej. Większe wymagają ciężarka w nosie albo mocniejszego napędu, o czym program mówi. Szybowiec w skali 0,8 wychodzi poza zakres liczby Reynoldsa, a w skali 1,6 poza typowe rury węglowe.
- Skrzydła są proste, bo łączy je jedna rura. Bez wzniosu model nie wraca sam do poziomu.
- Odmiana latająca nie ma podwozia: start z ręki, lądowanie na brzuchu, najlepiej ze składanym śmigłem.
- Dwupłat i samolot dwusilnikowy są tylko wystawowe. Brakuje im policzonych dźwigarów, a dwusilnikowemu także okablowania gondoli.
- Budowanie modelu latającego trwa około minuty i blokuje w tym czasie okno FreeCAD.
- Nadkola samochodów wymagają podpór. Szkice nie mają opracowanego kształtu.
- Licencja MIT; repozytorium: https://github.com/SQ2KRR/Modelarstwo.

## Następne kroki
1. Wydruk próbnika i jednego segmentu skrzydła z lekkiego PLA: zważyć i porównać z obliczeniami.
2. Próba statyczna skrzydła na rurze, potem oblot górnopłata przez doświadczonego pilota.
3. Wznios skrzydeł przez łącznik z dwóch rur i podwozie do odmiany latającej.
4. Pierwsza konstrukcja rzeczywista z udokumentowanego źródła, z katalogiem: kraj, producent, typ, rocznik.
5. Model ruchomy: silnik, przekładnia i układ kierowniczy w jednym samochodzie, z pomiarami części.

## Odbiór publikacyjny 28.12.2026

Python bez FreeCAD: 70 testów zaliczonych, 38 pominiętych, bez błędów. W środowisku odbiorczym był FreeCAD 1.0, dlatego nie powtarzano testów CAD/GUI wymagających co najmniej 1.1. Kod działania nie został zmieniony.

## Weryfikacja publikacji 29.12.2026

Python: 127 testów, 86 zaliczonych, 41 pominiętych (wymagają FreeCAD). Próba uruchomienia CAD na FreeCAD 1.0 nie zakończyła pełnego zestawu; wymagane FreeCAD 1.1 i próby fizyczne.
