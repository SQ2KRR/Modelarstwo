# Zmiany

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
