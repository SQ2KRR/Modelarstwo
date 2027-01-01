# Stan projektu 6.0

## Wersja 6.0 (1.01.2027)

Modele, wymiary i schemat danych są takie same jak w 5.4. Zmienił się panel i doszła dokumentacja modelu.

### Co doszło
- `modelarstwo/panel_wspolny.py` i `modelarstwo/dokumentacja_wspolna.py` to kopie wspólnych modułów z `SQ2KRR/standard`; nie poprawia się ich ręcznie.
- `modelarstwo/dokumentacja_modelu.py` składa dokument ze zbudowanego zestawu: jedna pozycja na rodzaj części, części kupne osobno, widok rozstrzelony z rozsunięcia, którego używa przycisk **Rozłóż na części**, przekrój wzdłuż modelu.
- Dotychczasowa instrukcja krok po kroku w HTML zostaje i otwiera się przyciskiem z okna dokumentacji.

### Sprawdzone cyfrowo
- FreeCAD 26.3 pod Linuksem: testy dokumentacji i panelu w oknie na wirtualnym ekranie oraz testy bez FreeCAD (języki, spójność). Dokument zbudowano dla górnopłata w trybie prostym.
- Dwa testy spójności, które nie przechodziły w 5.4 (martwy klucz podpowiedzi i tytuł strony projektu), są poprawione.

### Czego nie sprawdzono
- Pełnego zestawu testów brył po tej zmianie: kod brył nie był ruszany, więc powtórzono tylko testy panelu, dokumentacji, języków i spójności.
- FreeCAD 1.1.3, Windows, Flatpak. Niczego nie wydrukowano.

## Wersja 5.2 (31.12.2026)

Punkt wyjścia: 5.1 i 3.4, dwie linie rozwijane obok siebie. 5.2 ma zestawy z 5.1 oraz trzy języki i przycisk z flagą z 3.4. Wymiary modeli i schemat danych bez zmian, więc pliki do druku z 5.1 pozostają aktualne.

### Sprawdzone cyfrowo
- Testy z zainstalowanej paczki: pełny zestaw 196 w FreeCAD 26.3 (jeden celowo pominięty) i 98 wybranych w 1.1.3. Bez błędów. Obejmują poprawność brył, kolizje, kolejność składania i komplet tłumaczeń.
- Panel w FreeCAD 26.3 zbudował każdy z siedmiu zestawów w jednym z języków: SM42, EU07, Ol49 i Fiata po angielsku, WFM po rosyjsku, Syrenę i Sokoła po polsku. W 1.1.3 zbudował WFM po angielsku.
- Po angielsku i rosyjsku przeszukano nazwy części w dokumencie i instrukcje montażu pięciu z tych modeli (bez Syreny i Sokoła). Polskie zostały tylko nazwy własne.
- Makro instalacyjne sprawdzono z paczki w obu wersjach.
- Po pełnych testach doszły z 3.4 tylko nagłówek panelu i moduł języka. Powtórzono wtedy testy bez FreeCAD, instalację oraz budowę w panelu: SM42 po rosyjsku w 26.3 i WFM po angielsku w 1.1.3.

### Czego nie sprawdzono
- Tłumaczeń nie czytał nikt, dla kogo angielski albo rosyjski jest językiem ojczystym.
- Ponownego uruchamiania FreeCAD po zmianie języka przyciskiem z flagą.
- Windows i macOS.
- **Nic nie wydrukowano.**

---

# Stan projektu 5.1 (archiwum)

## Wersja 5.1 (30.12.2026)

Punkt wyjścia: 5.0 i uwaga, że cylinder Sokoła wydaje się za mały, oraz osiem nowych zdjęć (cztery WFM, cztery Sokoła). Uwaga była słuszna: żebra cylindra miały 124 mm zamiast około 190 mm.

### Zrobione i sprawdzone cyfrowo
- Położenie aparatu wyznaczono z zarysów kół na sześciu z ośmiu zdjęć. Cylinder Sokoła zmierzono na trzech: wysokość żeber 179, 192 i 198 mm, długość 166–178 mm. Zmiana przyjętej wysokości aparatu z 0,7 na 1,6 m przesuwa wyniki o najwyżej 20 mm.
- Model nałożono na te zdjęcia: cylinder, pokrywa napędu, zbiornik, rama i błotniki się pokrywają.
- Każda skala obu motocykli i obu samochodów (20 zestawów) w FreeCAD 26.3, a motocykli także w 1.1.3: poprawne pojedyncze bryły, szczelne siatki, żadnych kolizji.
- Kolejność składania obu motocykli w 1:12: żadna część nie musi przejść przez inną.
- Zapisano pliki do druku obu motocykli. Podpór nie wymagają; tylny błotnik WFM potrzebuje obrzeża.
- Testy z zainstalowanej paczki: pełny zestaw 192 w FreeCAD 26.3 (jeden celowo pominięty) i 97 dotyczących zmienionych miejsc w 1.1.3. Bez błędów.
- Panel zbudował wszystkie siedem modeli w obu wersjach FreeCAD. Makro instalacyjne sprawdzono z paczki i z pobranego repozytorium.

### Co pozostaje przyjęte
- Szerokości obu motocykli: żadne ze zdjęć nie jest zrobione dokładnie z przodu ani z góry.
- Prawa strona Sokoła nadal pochodzi z jednego zdjęcia z góry, więc wysokości wydechu i kierownicy mogą być zaniżone o kilka centymetrów oryginału.
- Kanapa WFM jest z pierwszego zdjęcia; na nowych ma inny, pełniejszy kształt, bo to różne egzemplarze.
- Pominięto: chlapacz przedniego błotnika Sokoła, linki, dźwignie i napisy na zbiornikach.
- **Nic nie wydrukowano.**

---

# Stan projektu 5.0 (archiwum)

## Wersja 5.0 (30.12.2026)

Punkt wyjścia: 4.0 i uwaga, że zbiornik WFM jest za ostry, a pozostałe modele wierne trzeba dopracować. Wszystkie siedem modeli powstało od nowa z tabel wymiarów oryginału. Uwaga o zbiorniku była słuszna: w 4.0 jego przekroje kończyły się ścięte.

### Zrobione i sprawdzone cyfrowo
- Obrys każdego modelu nałożono na zdjęcie albo rysunek oryginału w tej samej perspektywie (WFM: zdjęcie od autora dodatku; pozostałe: Wikimedia Commons). Sylwetki się pokrywają; różnice opisano niżej.
- Każda skala z karty każdego z siedmiu modeli (33 zestawy) ma w FreeCAD 26.3 poprawne pojedyncze bryły, szczelne siatki także po ułożeniu do druku i żadnych kolizji. SM42 i EU07 sprawdzono też w odmianie na tory (1:160, 1:120, 1:87).
- Kolejność składania sprawdzono ruchem części po torze montażu w skali domyślnej: żadna nie musi przejść przez inną.
- Zapisano pliki do druku wszystkich siedmiu modeli. Podpór wymagają tylko podwozie i nadwozie obu samochodów.
- Pełny zestaw testów (185) uruchomiono z zainstalowanej paczki w FreeCAD 1.1.3 i 26.3. Wykrył, że EU07 był przez poręcze o 2,4% za szeroki, a dwa testy źle porównywały albo nazywały części. Wszystko poprawiono. Po poprawkach powtórzono z nowej paczki 89 testów dotyczących zmienionych miejsc: wszystkie przeszły w obu wersjach, jeden długi test modeli latających jest pominięty celowo.
- Panel zbudował wszystkie siedem modeli z zainstalowanej paczki w obu wersjach FreeCAD, a SM42 także w odmianie na tory.
- Obejrzano całą instrukcję Sokoła oraz rzuty SM42 i szybowca. Poprawiono rysunek złożeniowy, w którym widok z boku był do góry kołami. Instrukcji pozostałych modeli nie przejrzano strona po stronie.

### Dokładność i to, co przyjęte
- Wymiary główne są z publikacji, reszta ze zdjęć. Punkty wzorcowe WFM zgadzają się średnio do 8 mm oryginału, Sokoła do około 7 mm, wysokości EU07 do około 5 cm.
- Prawie wszystkie zdjęcia pokazują jedną stronę. Szerokości, druga strona i widok z góry są oszacowane ze zdjęć skośnych albo przyjęte.
- EU07: rozstaw czopów skrętu 8500 mm i jednakowe oba boki są przyjęte; w rzeczywistości boki się różnią. SM42: wysokość pomostu 1400 mm jest przyjęta. Ol49: tył tendra, zasobnik na węgiel i szerokości są przyjęte.
- Uproszczenia każdego modelu są w jego karcie i w instrukcji.

### Czego nie sprawdzono
- **Nic nie wydrukowano.** Nie wiadomo, czy szprychy 0,6 mm i poręcze 0,8 mm odchodzą czysto od stołu, czy opona z TPU trzyma się na feldze, czy pierścienie pudła EU07 schodzą się bez szpary ani jak wchodzą czarne bloki szyb.
- Jazdy po torach nie sprawdzono: ani łuków, ani wysokości zderzaków, ani prawdziwych zestawów kołowych.
- Windows, Linux Mint i Flatpak: nie sprawdzono, próby były na Linuksie w środowisku testowym.

### Czego nie zrobiono
- Napęd lokomotyw, sprzęgi, Ol49 na tory oraz w N i TT.
- Napisy, numery i kalkomanie.

---

# Stan projektu 3.3 (archiwum)

## Wersja 3.3 (30.12.2026)

Interfejs w trzech językach; bryły i pliki projektów bez zmian (schemat 7). Sprawdzono w FreeCAD 26.3 na Linuksie: testy projektu po polsku oraz panel, raport i instrukcję eksportu po angielsku i rosyjsku. Nie sprawdzono wydruku, Windows ani FreeCAD 1.1 w tej wersji.

---

# Stan projektu 3.1 (archiwum)

## Wersja 3.1 (30.12.2026)

Punkt wyjścia: 3.0. Doszły trzy modele wierne: parowóz Ol49 z tendrem, Polski Fiat 126p i motocykl WFM M06. Schemat danych bez zmian (7).

### Sprawdzone cyfrowo w 3.1

Linux, FreeCAD 26.3 i 1.1.3, paczka zainstalowana makrem `Instaluj.FCMacro` w czystym profilu. Pełny zestaw 168 testów: 167 zaliczonych, 1 pominięty (pełny zakres skal odmian latających), bez błędów w obu wersjach. W samym Pythonie, bez FreeCAD: 107 zaliczonych, 61 pominiętych. W panelu obu wersji zbudowano trzy nowe modele w skali domyślnej i Ol49 w 1:32; w FreeCAD 26.3 zapisano też ich pliki do druku z instrukcją.

- Każda skala z listy w panelu dla trzech nowych modeli: pojedyncze poprawne bryły, brak kolizji, szczelne siatki do druku.
- Kolejność montażu z instrukcji przechodzi próbę wsuwania części po kolei (Ol49 w 1:87 i 1:32, WFM w 1:12 i 1:24, Fiat w 1:24 i 1:43), a wszystkie części tworzą jedną całość.
- Gabaryty zgadzają się z kartą oryginału: długość do 1,2%, szerokość i wysokość do 3%.
- Ol49 w skali 1:32 dzieli się na pole 246 mm bez kolizji.
- Części zapisywane jednym plikiem „×N” dają się na siebie nałożyć przesunięciem albo półobrotem we wszystkich siedmiu modelach.
- Po wydzieleniu części wspólnych Syrena w skali 1:24 ma bryły o tych samych objętościach co w 3.0, a Sokół przechodzi te same testy.

Trzy błędy wykryły dopiero testy, nie oględziny: Sokół z wersji 3.0 (a za nim WFM) zapisywał lustrzane płyty widelca i widełek jednym plikiem „×2”, przez co druga sztuka nie pasowałaby na swoją stronę; nadwozie Fiata miało nieszczelną siatkę (górna krawędź szyby przedniej leżała na wysokości okien bocznych); wydech WFM wisiał 1,4 mm od silnika, bo nie miał króćca.

### Niesprawdzone i przyjęte

- **Żaden wydruk.** Wszystko powyżej to geometria.
- Ol49: szerokość 3000 mm, położenie osi tocznych (2700 mm przed pierwszą i 3550 mm za ostatnią osią wiązaną), średnica i długość kotła, wymiary budki, koła tendra 1000 mm i baza jego wózków 1700 mm są przyjęte z proporcji. Rozstaw osi wiązanych 2 × 2000 mm wynika z jednej liczby w źródle, które nie nazywa jej jednoznacznie. Rozrządu, lamp i armatury nie ma. Koła mają 8–14 szprych, mniej niż oryginał.
- Ol49 ma cienkie części: wiązary grubości 0,8 mm i szprychy 0,9 mm w H0. Czy wyjdą na dyszy 0,4 mm, pokaże dopiero wydruk.
- Fiat 126p: kształt z proporcji; szczeliny chłodzenia są na tylnej ścianie zamiast na pokrywie silnika.
- WFM M06: opony 3,00-19 z ofert części, nie z dokumentacji; bez bagażnika, łańcucha i szprych.

### Czego nie zrobiono

- Ol49 na tory: koła wiązane Ø20 mm w H0 nie mają odpowiednika wśród zwykłych zestawów z osią ostrzową, a wiązary musiałyby pracować.
- Ol49 w skalach N i TT.
- Wagony, kolejne lokomotywy i samochody.

## Wersja 3.0 (29.12.2026)

Punkt wyjścia: paczka 2.5. Zachowano wszystkie modele i warianty; schemat danych 7 (starsze projekty się otwierają, 2.5 nie otworzy nowych).

### Audyt 2.5 przed zmianami

Pełny zestaw testów uruchomiony w FreeCAD 26.3 i 1.1.3: 127 testów, 1 błąd, 1 pominięty. Błąd: `test_druk_bez_podpor` – górnopłat pocięty na pole 216 mm zgłaszał 9 g ciężarka w ogonie. Przyczyna: środek masy części skorupowej liczono jako środek objętości, choć masę daje głównie powierzchnia ścianki. Po pocięciu kadłuba środek przesuwał się o około 5 mm. W 3.0 środek ścianek liczy się z powierzchni, a wypełnienia z objętości; model cały i pocięty ważą się w tym samym miejscu (różnica do 3 mm, w granicy dokładności wyważania).

### Sprawdzone cyfrowo w 3.0

Linux, FreeCAD 26.3 i 1.1.3, paczka zainstalowana makrem `Instaluj.FCMacro` w czystym profilu. Pełny zestaw 164 testów: 163 zaliczone, 1 pominięty (pełny zakres skal odmian latających, trwa ponad kwadrans), bez błędów w obu wersjach. W samym Pythonie, bez FreeCAD: 106 zaliczonych, 58 pominiętych. Panel sprawdzono w FreeCAD 26.3 i 1.1.3: budowa i zapis czterech modeli wiernych, tory, wczytanie zapisanego dokumentu, okno wyposażenia, dobór wielkości, budowa górnopłata i szkolnego; każda kontrolka ma podpowiedź.

Modele wierne (lokomotywy SM42 i EU07, Syrena 105, Sokół 600):
- Każda skala z listy w panelu: wszystkie części są pojedynczymi poprawnymi bryłami, bez kolizji, kroki montażu obejmują wszystkie części. Siatki do druku szczelne w skali domyślnej i najmniejszej.
- Lokomotywy na tory w N, TT i H0: cztery kupione zestawy kołowe, łożyska w odstępie z NEM 314, brak kolizji osi z ostojnicami. W skali bez normy program odmawia z wyjaśnieniem.
- EU07 w skali 1:32 dzieli się na pole 246 mm (ostoja i nadwozie po dwa segmenty z kołkami).
- Gabaryty modeli zgadzają się z kartą oryginału: długość (lokomotyw ze zderzakami) do 1,2%, szerokość i wysokość do 3%.

Modele latające:
- Górnopłat z innym kompletem (MG90S, FS-iA6B, krótki pakiet 3S 2200, BL2215) i z własnymi wymiarami wszystkich części: poprawne bryły, brak kolizji, bryły kupionych części mają wpisane wymiary.
- Szkolny z MG90S i odbiornikiem ER4: brak przecięć bryłowych.
- Pięć domyślnych odmian latających wyważa się bez ciężarka także po pocięciu na pole 216 mm.
- Przewidywanie masy w doborze wielkości zgadza się z budową w granicy 10% (górnopłat ×1,0 i ×1,5, szybowiec, delta, szkolny z PLA ×1,2); dla wymiarów wzorcowych różnica jest poniżej 1%.

| Konfiguracja (LW-PLA, o ile nie podano) | Masa | Obciążenie sześcienne | Ocena łatwości |
|---|---:|---:|---|
| Górnopłat skorupowy 960 mm, 2212 + 3S 2200 | 756 g | 12,7 kg/m³ | trudny (masa do wielkości) |
| Szybowiec 1600 mm, 2205 + 2S 1000 | 622 g | 7,6 kg/m³ | trudny (skrzydła bez wzniosu) |
| Szkolny 860 mm, MT2204 3S | 529 g, w tym 20 g ciężarka | 9,6 kg/m³ | średni |
| Szkolny 1000 mm, MT2204 3S (przewidywanie doboru, bez budowy) | około 594 g | 6,9 kg/m³ | progi masy, prędkości i ciągu spełnione |
| Szkolny 1040 mm, PLA, MT2204 3S, pakiet 2200 krótki | 896 g | 9,3 kg/m³ | średni; ciąg 0,49 ciężaru poza normą |

Wniosek: w tej konstrukcji o łatwości lotu decyduje masa wydruku. Skorupowy górnopłat nie osiąga progów modelu szkolnego w żadnej wielkości z napędami z katalogu, bo rosnąc robi się ciężki na ogon i potrzebuje ciężarka w nosie (przewidywane 84 g przy 1520 mm).

### Niesprawdzone

- **Żaden wydruk, lot ani przejazd po torze.** Wszystko powyżej to geometria i obliczenia.
- Modele wierne: kształt z proporcji i opisów, bez rysunków fabrycznych. Rozstaw czopów skrętu EU07 (8500 mm), podział przedziałów SM42 i krzywizny nadwozia Syreny są przyjęte. Sokół ma tarcze zamiast szprych.
- Tory: luz kupionych osi w drukowanych łożyskach, wysokość zderzaków nad główką szyny, przejazd przez łuki i rozjazdy, wymiary obrzeży kół drukowanych w modelach wystawowych. Średnice kół handlowych w `karty.ZESTAWY_KOLOWE` trzeba potwierdzić w sklepie.
- Katalog części RC: wymiary z kart sprzedawców, nie z pomiaru. Uszy MG90S przyjęto jak w SG90. Dla ER4 wysokość 5 mm może nie obejmować wtyków.
- Progi łatwości lotu (7 kg/m³, 30 km/h, ciąg 0,6) to przyjęte granice, a nie wynik prób. Wykładniki wzrostu masy (2,25 skorupa, 1,5 szkolny) zmierzono w zakresie skali 0,8–1,5.
- Całość sprawdzono na Linuksie w środowisku testowym; Windows, Linux Mint i Flatpak nie.

### Czego nie zrobiono

- WFM, parowozy, wagony i więcej samochodów. Jakość czterech modeli miała pierwszeństwo przed liczbą.
- Napęd lokomotyw: silnik, przekładnia, odbiór prądu, sprzęgi.
- Własne wymiary regulatora; regulator bierze się z zestawu o najbliższym ciągu.
- Przesunięcie skrzydła w doborze wielkości: dobór zmienia tylko rozpiętość.
- Dawny kod 2.1–2.5 (`szkolny.py`, `szkolne_lotki.py`) nadal łamie zasady stylu projektu; zmieniono w nim tylko to, czego wymagało wyposażenie.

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
