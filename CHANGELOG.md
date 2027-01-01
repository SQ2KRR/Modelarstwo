# Zmiany

## 6.0 — 1.01.2027

Numer 6.0, bo dochodzi dokumentacja modelu i wspólny układ panelu. Modele są takie same jak w 5.4.

- **Dokumentacja…** Nowy przycisk opisuje zbudowany model: rysunek złożeniowy z numerami części, lista części drukowanych i kupnych, widok rozstrzelony, przekrój wzdłuż modelu, ustawienia i uwagi przed drukiem. Zapiszesz ją w PDF albo w jednym pliku HTML. Dotychczasowa instrukcja krok po kroku otwiera się z tego samego okna.
- **Lista modeli z rysunkami.** Przy modelu jest jego podgląd.
- **Przełącznik Prosty | Zaawansowany**, ponumerowane kroki (Model, Wielkość i wygląd, Drukarka, Montaż, Pliki) i pasek **Co robi to ustawienie?** wyglądają i działają tak samo jak w pozostałych dodatkach.
- **Zbuduj model** stoi pierwszy i ma całą szerokość panelu, pozostałe przyciski są pod nim.
- Poprawiono dwa testy spójności, które nie przechodziły w 5.4: martwy klucz podpowiedzi i sprawdzanie tytułu strony projektu.
- Sprawdzono w FreeCAD 26.3 pod Linuksem, w oknie na wirtualnym ekranie. Nie sprawdzono w Windows, we Flatpaku ani w starszych wersjach FreeCAD. Niczego nie wydrukowano.

## 5.4 — 31.12.2026

- Po angielsku i rosyjsku obok polskiej nazwy jest dopisek, co dodatek robi: **Modelarstwo (Scale Models)**. Widać go na liście środowisk, w menu i na stronie projektu. Po polsku nazwa jest bez zmian.
- Modele są takie same jak w 5.3.

## 5.3 — 31.12.2026

- Modele i zestawy są takie same jak w 5.2.
- **Panel zawsze otwiera się na pełną wysokość okna po prawej**, na zakładce obok „Zadań”. Wcześniej pusty panel „Zadania” zabierał miejsce i dodatek kulił się w dolnym rogu.
- Wygląd jest wspólny dla wszystkich dodatków SQ2KRR: ten sam nagłówek z przyciskami „?”, „◐” (wygląd), flagą i „☰”, te same kolory pól, list i przycisków.
- Przycisk „◐” daje cztery ustawienia: Auto (jak FreeCAD), Jasny, Ciemny i Wysoki kontrast. Wybór działa od razu we wszystkich dodatkach. Auto rozpoznaje teraz ciemny motyw FreeCAD, więc znikły białe pola na ciemnym tle.
- Szerokość panelu jest zapamiętywana i wspólna. Panel odpięty lub przeniesiony zostaje tam, gdzie go położysz.

## 5.2 — 31.12.2026

Numer po kropce: te same modele i kształty co w 5.1, a do tego trzy języki. Projekty z 5.1 otwierają się bez zmian.

- Połączono dwie linie, które powstawały obok siebie: nowe zestawy z 4.0–5.1 i interfejs w trzech językach z 3.3 i 3.4. Wersje 4.0–5.1 nie miały tłumaczeń, a 3.3 i 3.4 nie miały nowych zestawów.
- Nazwy części, kroki montażu, opisy i źródła wszystkich siedmiu zestawów są po polsku, angielsku i rosyjsku.
- Przycisk języka z flagą na górze panelu, taki sam jak w 3.4.
- Nowy test pilnuje, żeby każdy tekst i każda nazwa części zestawów miały oba tłumaczenia.

## 5.1 — 30.12.2026

Numer po kropce: te same modele, poprawione kształty. Sokół jest w tabeli o 17 mm dłuższy (dochodzi prosty ogon tylnego błotnika), więc projekt Sokoła zapisany w 5.0 otworzy się w skali mniejszej o 0,8%. Wybierz skalę z listy jeszcze raz.

### Sokół 600
- Cylinder był za niski: żebra miały 124 mm, a w oryginale mają około 190 mm. Zdjęcie wzorcowe z prawej zrobiono z góry i z bliska, co skróciło wysokości; cztery zdjęcia z lewej strony dały zgodny wynik.
- Cylinder i głowica mają obrys gruszki, z komorą zaworów po prawej. Głowica jest jedną płaską częścią z niskimi żebrami.
- Doszła duża jajowata pokrywa napędu po lewej, większy iskrownik, akumulator we właściwej wysokości, skrzynka za nim i filtr powietrza.
- Zbiornik: spód wyżej o około 50 mm, pełniejszy przód, czarny lakier z osobnymi barwnymi polami po bokach zamiast całego zielonego.
- Błotniki bliżej kół (promień 375 i 380 zamiast 402 i 400 mm), tylny z prostym ogonem. Niższe siodła, kierownica odchylona do tyłu.
- Wydech wchodzi od dołu przed ramą; w 5.0 jego rozsunięcie na rysunku było inne.

### WFM M06
- Lewa strona silnika: jajowata pokrywa z dźwignią rozrusznika zamiast dwóch okrągłych.
- Puszka filtra powietrza ze szczelinami między skrzynkami, pełniejszy kształt skrzynek narzędziowych, krótsze łapy.
- Głowica wyższa i oblejsza, gęstsze żebra cylindra, błotnik przedni bliżej koła.

### Wspólne
- Linia 4.0–5.1 powstała obok wydania 3.2; teraz są połączone, więc instalacja z menedżera dodatków FreeCAD działa także tutaj.
- Makro `Instaluj.FCMacro` działa z paczki i z pobranego repozytorium. W paczce 3.2 leżało w środku dodatku i nie znajdowało plików.
- FreeCAD 1.1 potrafi bez błędu pominąć wycięcie styczne do krawędzi; przez to króciec gaźnika WFM wchodził w pełny cylinder. Wycinanie sprawdza teraz wynik i ponawia próbę.
- Działania na cylindrze trwają ułamek sekundy zamiast pół minuty: obrysy żeber są z łuków, a nie ze splajnów.

## 5.0 — 30.12.2026

Numer główny: wszystkie modele wierne mają nowy kształt, podział na części, a część z nich inne wymiary i skale, więc projekty tych modeli zapisane w 3.x i 4.0 zbudują się inaczej albo poproszą o nową skalę.

### WFM M06
- Zbiornik zdjęty ze zdjęcia jeszcze raz, z powiększenia: obły, z końcami zamkniętymi łukiem zamiast ściętych. W 4.0 był za ostry.
- Na zdjęciu motocykl stoi na podstawce i ma wysunięte teleskopy, więc rozstaw osi wynosi 1360 zamiast fabrycznych 1300 mm. Bez tej poprawki wszystko nad kołami było o kilka procent za małe. Średni błąd punktów wzorcowych spadł z 12 do 8 mm.
- Doszły: pedał hamulca, wsporniki błotnika, osobny czarny tłumik, głębsza osłona łańcucha i korek wlewu. Rury są gięte łukami. Razem 53 części.

### Zrobione od nowa z tabel wymiarów
- Polski Fiat 126p wrócił: dwubryłowe nadwozie z rysunku profilu, prostokątne reflektory, 21 części.
- Syrena 105: zarys ze zdjęcia, skorupa z czarnym blokiem szyb zamiast bryły z rowkami, 20 części.
- Sokół 600: położenie aparatu wyznaczone z zarysów kół, 61 części, w tym rama, widelec trapezowy ze sprężyną, pochylony cylinder, skrzynia biegów, siodła.
- SM42: przedziały z zaokrąglonymi krawędziami, kabina z oknami na wylot i łukowym dachem, pomarańczowe pasy ze strzałą, poręcze, reflektory, podłużnice, odgarniacze, 36 części.
- EU07: zwężone kabiny z pochylonymi szybami, pudło z trzech barwnych pierścieni, dach z wywietrznikami, złożone pantografy z kratownicy, 32 części.
- Ol49: dymnica z odchylnicami, kocioł z osłoną zbieralnika, budka z szybami, pochylnia, cylindry, koła z przeciwciężarami, osobne wiązary i korbowody, wyższy tender, barwy muzealne, 49 części.

### Części wspólne
- `wierne/motocykl.py` i `wierne/nadwozie.py` zastąpiły `jednoslad.py` i `auto.py`; `wierne/tabor.py` dostał poręcze, reflektory, żaluzje, sprężyny wózków, podłużnice i zwężaną ostoję.
- W N na kupionych osiach SM42 traci boczne podłużnice, bo inaczej wózek nie mógłby skręcić. Program o tym mówi.
- Wszystkie modele wierne są w trybie prostym; oznaczenie „szkic z wersji 3” zniknęło.
- Jeden dokument z wymiarami: `dokumentacja_wymiary_modeli_wiernych-5.0.md`.

### Instrukcja montażu
- Rysunek złożeniowy: widok z boku był do góry kołami, a widok od przodu leżał na boku. Teraz model stoi na kołach, a rysunki pokazują lewy bok i przód. Dotyczyło wszystkich modeli.
- Opona nie ma już w wykazie dwa razy „bez podpór”.

## 4.0 — 30.12.2026

Numer główny: inne podejście do modeli wiernych, nowa karta WFM (inne wymiary i skale) i wycofany model, więc stare projekty WFM i Fiata nie otworzą się bez zmian.

### Nowe podejście do modeli wiernych
- Model powstaje z tabeli wymiarów oryginału w milimetrach, a każda wartość ma źródło: dane fabryczne, zdjęcie albo „przyjęte”. Zdjęcie z profilu przelicza się na milimetry odwzorowaniem rzutowym z punktów o znanych wymiarach (opony, obręcze, rozstaw osi).
- Model jest zestawem do sklejania: każdy zespół oryginału to osobna część, a nie jedna bryła podzielona na pół.
- Przed wydaniem rzut modelu nakłada się na zdjęcie wzorcowe.

### WFM M06 od nowa (`wierne/wfm.py`, `wierne/wfm_wymiary.py`)
- 52 części: rama główna i tylna z rur, skrzynia korbowa, cylinder z żebrami, głowica, gaźnik, zbiornik, kanapa, skrzynki narzędziowe, błotniki z bokami, półki i golenie widelca, reflektor, kierownica, wahacz, amortyzatory, osłona łańcucha, wydech z tłumikiem, podstawka, podnóżki, bagażnik.
- Koła: dwie połowy obręczy z 18 szprychami każda (razem 36, na mijankę), osobna opona 3,00-19 z TPU zaciskana między rantami i pokrywy piasty z bębnem; tylna prawa z zębatką.
- Sześć odcinków pręta: osie kół, oś wahacza, sworzeń główki ramy (widelec się skręca), sworznie amortyzatorów.
- Skale 1:16, 1:12, 1:10, 1:8, 1:6. Profil druku „opona” (TPU 95A).
- Tabela wymiarów: `dokumentacja_WFM_M06_wymiary-4.0.md`.

### Wycofane i oznaczone
- Polski Fiat 126p wycofany: nadwozie z 3.1 miało bryłę sedana, której ten samochód nigdy nie miał. Wróci zrobiony z rysunku bocznego.
- SM42, EU07, Ol49, Syrena 105 i Sokół 600 zostają jako szkice z wersji 3 i tak są opisane w panelu. Do przerobienia tą samą metodą potrzebne są zdjęcia lub rysunki z boku.

## 3.4 — 31.12.2026

- **Przycisk języka z flagą w nagłówku panelu.** Do wyboru: Auto (jak FreeCAD), polski, angielski i rosyjski. Wygląda tak samo we wszystkich dodatkach SQ2KRR.
- Wybór języka jest wspólny: zmiana w jednym dodatku działa w pozostałych. Program proponuje ponowne uruchomienie FreeCAD, żeby cały interfejs zmienił się naraz.
- Przyciski Prosty i Zaawansowany mają osobny wiersz. Modele są takie same jak w 3.3.

## 3.3 — 30.12.2026

- Interfejs, raporty i instrukcje eksportu po polsku, angielsku i rosyjsku. Język zmienisz w menu dodatku: „Język”. Po zmianie uruchom FreeCAD ponownie.
- Projekty z wersji 3.2 otwierają się bez zmian, w każdym języku.

## 3.2 — 30.12.2026

- Dodatek można zainstalować i aktualizować z menedżera dodatków FreeCAD. Adres repozytorium podajesz raz w ustawieniach menedżera.

## 3.1 — 30.12.2026

Numer po kropce: nowe modele, obsługa i pliki projektów bez zmian (schemat 7).

### Nowe
- Parowóz Ol49 z tendrem 25D49 (`wierne/ol49.py`), model wystawowy w skalach H0, 0 i I.
- Polski Fiat 126p (`wierne/fiat126.py`) i motocykl WFM M06 (`wierne/wfm.py`).
- Karta modelu ma pole `toczny`: opcję „Na tory” dostają tylko modele, które mają odmianę na kupionych zestawach kołowych.

### Naprawione
- Sokół 600 z wersji 3.0 zapisywał lewe i prawe widełki oraz ramiona widelca jako jeden plik „×2”, choć są lustrzanym odbiciem: druga sztuka miałaby wypustkę dystansową po złej stronie. Teraz każda strona ma własny plik, a test sprawdza, że części zapisywane jednym plikiem dają się na siebie nałożyć.

### Zmienione
- Części wspólne samochodów wydzielone do `wierne/auto.py`, a motocykli do `wierne/jednoslad.py`. Syrena i Sokół budują się z nich; bryły Syreny w skali 1:24 mają te same objętości co w 3.0.

## 3.0 — 29.12.2026

Numer główny wzrósł, bo doszły modele konkretnych konstrukcji i inna obsługa modeli latających, a wersja 2.5 nie otworzy nowych projektów (schemat 7). Projekty z 2.x, 1.0 i 0.4 otwierają się w 3.0.

### Nowe
- Modele wierne w skali: lokomotywy SM42 i EU07, Syrena 105, motocykl Sokół 600. Wymiary z kart oryginału w `wierne/karty.py`, ze źródłami i listą uproszczeń; w panelu lista skal.
- Lokomotywy na tory w skalach N, TT i H0: wózki z łożyskami stożkowymi na kupione zestawy kołowe NEM 314, wybór średnicy koła, zalecane dociążenie. Bez napędu.
- Katalog części RC (serwa, odbiorniki, akumulatory, zestaw BL2215 950KV) i wymiary własne, także silnika. Okno „Wyposażenie RC”.
- Ocena łatwości lotu (`latwosc.py`) w panelu, oknie obliczeń i instrukcji.
- Dobór wielkości do wyposażenia (`dobor.py`): najmniejsza rozpiętość spełniająca progi modelu szkolnego, z materiałem i wyważeniem.
- Instrukcja modelu wiernego ma rozdział „Oryginał i skala”.

### Zmienione
- Generatory latające biorą wymiary z `Komplet`, a nie ze stałych modułu; szyny serw szkolnego wynikają z wymiarów serwa.
- Środek masy części skorupowych liczony z powierzchni ścianek i objętości wypełnienia. Akumulator w modelach domyślnych przesunął się o kilkadziesiąt milimetrów do tyłu.
- Kontrolki z podpowiedzią przeniesione do `gui/kontrolki.py`, żeby okna pomocnicze używały tych samych.

### Naprawione
- Modele latające pocięte na segmenty zgłaszały 8–13 g ciężarka w ogonie (test `test_druk_bez_podpor` nie przechodził w 2.5).
- Dokument zapamiętuje, że model jest wierny, więc instrukcja zapisana z otwartego pliku ma rozdział o oryginale.

## 2.5 — 29.12.2026

Poprawiono początkowy rozmiar panelu ustawień. Geometria modeli i format danych bez zmian.

## 2.4 – pełny szkolny
- Osobna odmiana czterofunkcyjna: lotki, serwa skrzydłowe, dźwignie i popychacze, rzeczywiste szczeliny i fazowanie.
- Wymienne podwozie z dwoma kołami głównymi i kółkiem ogonowym, prześwit zależny od śmigła.
- Porównanie projektów modelarskich w INSPIRACJE_2.4.md.
- Zachowano dotychczasowe modele i odmianę trójfunkcyjną.

## 2.3 – próby naziemne
- Osobny szkolny górnopłat trzykanałowy ze wzniosem, skorupą CAD, podłużnym środnikiem i dźwigarem.
- Komora U, belka ogonowa i osobne części montażowe; napęd i materiały wybierane jak wcześniej.
- Ustawienie startowe PLA i MT2204, schemat danych 6.
- Dotychczasowe warianty zachowane.

## 2.2
- Wybór materiału PLA/LW-PLA dla trzech grup płatowca oraz PLA/PETG dla mocowań RC.
- Regulacja położenia natarcia górnopłata i jednoznaczne ostrzeżenie o przekroczeniu kryteriów wstępnych.
- Eksperymentalne drukowane skrzydło kanałowe dla górnopłata; nominalna grubość poszycia regulowana.
- Przeliczenie masy na podstawie wybranego materiału przed doborem napędu i po podziale.
- Schemat 5, migracja projektu 2.1. Instrukcja druku rozróżnia geometrię CAD i skorupę ze slicera.

## 2.1
- Ręczny wybór napędu; MT2204 2300KV (2S/3S), zachowanie dotychczasowego trybu auto.
- Podwozie próbne górnopłata: siodło, nakładka, drut, koła i płoza.
- Skrzydło żebrowe z obliczeniem masy poszycia i jego momentu względem środka masy.
- Dokumentacja montażu bez wymogu eksportu STL, rzuty oraz rzeczywisty przekrój połówkowy.
- Ponowne obliczenia masy po podziale na segmenty; schemat 4 z migracją danych.
- Oznaczenie eksperymentalnego charakteru nowych rozwiązań.

## 2.0

Numer główny wzrósł, bo doszły modele latające, a wersja 1.0 nie otworzy nowych projektów. Projekty z 1.0 i 0.4 otwierają się w 2.0.

### Nowe
- Dwupłat, samolot dwusilnikowy i delta jako kompletne zestawy wystawowe.
- Przeznaczenie „Latający RC (prototyp)” dla górnopłata, dolnopłata, akrobacyjnego, szybowca i delty: ruchome stery, dźwigar z rury węglowej, płyta silnika, kieszenie na serwa, komora z pokrywą na magnesach.
- Obliczenia lotu ze wzorami i źródłami: masa, prędkość minimalna, zapas stateczności, objętości stateczników, naprężenie dźwigara, ciąg i moc.
- Akumulator sam ustawia się tam, gdzie model się wyważa. Gdy mały nie wystarcza, program bierze większy napęd zamiast ciężarka.
- Instrukcja modelu latającego: ustawienia druku, wyważenie, wychylenia w nadajniku, czynności przed pierwszym lotem.

### Naprawione
- Stateczniki czterech samolotów z 1.0: pionowe były za małe (współczynnik objętości 0,017–0,028), a w szybowcu poziomy za duży. Teraz wielkość usterzenia wynika ze skrzydeł.
- Kołki na styku segmentów z cienką ścianką: wcześniej program nie znajdował w niej miejsca.
- Ścianka pochylona dokładnie o 45° nie jest już liczona jako nawis do podparcia.

### Zmienione
- Samoloty wystawowe są wyższe o 5–10 mm, bo urósł statecznik pionowy.
- Zniknęła kieszeń RC w samolocie; zastąpiła ją odmiana latająca. W samochodzie została.
- Masa i czas druku uwzględniają ustawienia każdej części, a nie jedne dla całego modelu.

## 1.0

Numer główny wzrósł, bo program obsługuje się inaczej, a wersja 0.4 nie otworzy nowych projektów. Projekty z 0.4 otwierają się w 1.0.

### Nowe
- Cztery samoloty i cztery samochody jako kompletne zestawy: gniazda, osie z pręta, wkręty Ø2×10, kolejność montażu.
- Instrukcja montażu z rysunkami, lista zakupów i próbnik luzu przy każdym zapisie.
- Panel po prawej stronie z trybem prostym i zaawansowanym oraz podpowiedzią przy każdej kontrolce.
- Zmiana otwartego modelu z zachowaniem własnych przeróbek, widok rozłożony.
- Zapis STL, 3MF i STEP z numerem wersji w nazwie pliku.
- Płyta silnika, oprawa łożyska i tacka mają wymiary do zmiany po wstawieniu.

### Naprawione
- Kołki w samolotach, eksport szybowca, motolotni i holownika na A1 mini: gabaryt liczony z powierzchni zamiast `BoundBox`.
- Przenikanie skrzydeł i stateczników z kadłubem, nadwozie wiszące nad ramą, nadbudówka holownika nad kadłubem.
- Zgubiona kolizja prawego skrzydła szybowca: pusty wynik sprawdzają jeszcze punkty powierzchni.
- Ścianka 0,13 mm przy pręcie w skrzydle: teraz co najmniej 0,8 mm, a za gruby pręt program zamienia na cieńszy.
- Masa przy 15% wypełnienia nie wynosi już 91,5% pełnej bryły.
- Rama roweru i motocykla: koła mają szprychy i osie, a rama jest jedną bryłą.

### Zmienione
- Podział omija gniazda, tnie także w dwóch osiach i daje dwa kołki na styk.
- Część ustawia się na płaskiej podstawie, a nie w najniższym położeniu.
- Moduły `pojazdy` i `gui.dialog` zastąpiły `samochod` i `gui.panel`; `zlacza` pozostają dla własnych skryptów.

## 0.4.0 — fundament
- Poprawiono zerowe lewe skrzydło, rozpiętość, położenie kadłuba i wybrane wycięcia kół.
- Wersjonowane dane i odczyt projektu; zachowanie poprzedniego dokumentu.
- Eksport STL sprawdzający szczelność, orientację XYZ, brak nadpisania; CSV parametrów części.
- Kołki wystawowe przy podziale jednoosiowym, kontrola otaczającego materiału.
- Funkcje i polecenie osobnych mocowań: płyta silnika, oprawa łożyska, tacka.
- Testy rzeczywistego jądra FreeCAD. GUI wymaga niezależnego testu.

## 0.3.0

### Dodano
- Pakiet `modelarstwo/` z podziałem na moduły
- `profile.py` – NACA 4/5, Clark Y, MH32, płasko-wypukły
- `zlacza.py` – jaskółczy ogon, kołki, zakładki
- `kolizje.py` – kontrola kolizji (`distToShape`)
- `orientacja.py` – auto-orientacja pod druk
- `raport.py` – BOM, masa, czas druku
- `bezpieczenstwo.py` – ostrzeżenia RC
- `feature_modelarstwo.py` – parametryczne cechy FeaturePython
- `gui/dialog.py`, `gui/polecenia.py` – rozbudowane GUI
- 40+ testów jednostkowych

### Poprawiono (z audytu 0.2.0)
- Walidacja marginesów w GUI (ujemne pole robocze)
- Walidacja `isValid()` w `dziel()`
- Spójność kontroli przestrzeni dla samolotów
- Lepsze komunikaty błędów

### Zmieniono
- 14 → 17 szablonów (dodano: samolot akrobacyjny, motolotnia, sportowy)

## 0.2.0
- Trzy nadwozia, Ackermann, prędkość, kontrola gabarytowa
- 9 testów jednostkowych

## 0.1.0
- Inicjalna wersja
