# Modelarstwo 2.5

**Nowość 2.5:** Poprawiono początkowy rozmiar panelu ustawień. Geometria modeli i format danych bez zmian.

Dodatek do FreeCAD 1.1 i nowszych. Wybierasz model, wielkość i drukarkę, a dostajesz części do wydrukowania, listę rzeczy do kupienia i instrukcję montażu z rysunkami. Działa bez internetu, rejestracji i telemetrii.

**Żadnego modelu jeszcze nie wydrukowano ani nie oblatano.** Zakres cyfrowej weryfikacji zależy od wariantu; patrz STAN_PROJEKTU.md.

Wersja 2.4 do prób naziemnych. [Pobierz paczkę instalacyjną 2.4](https://github.com/SQ2KRR/Modelarstwo/releases/tag/v2.5). [Wcześniejsze wydania](https://github.com/SQ2KRR/Modelarstwo/releases).


## Nowe w 2.4 – kompletny szkolny prototyp

Przycisk „Szkolny PLA – MT2204” wybiera pełny wariant z lotkami i podwoziem. Przycisk „Szkolny PLA – większy płat” wybiera 950 mm rozpiętości. Oba ustawienia są wstępnie sprawdzone w CAD; masa obliczeniowa 807/848 g, ciąg 440 g daje niewielki zapas. Poprzedni szkolny trzykanałowy pozostaje osobną opcją.
- Dwie niezależne lotki, fazowany nos, zawias taśmowy i lokalne wzmocnienie pod dźwignię. Cztery serwa SG90 lub podobne. 
- Podwozie klasyczne: odkręcana nakładka, drut sprężynowy, koła piankowe i stałe kółko ogonowe. Można je wyłączyć.
- Rzuty i przekroje obliczane z geometrii CAD; instrukcja zawiera nominalne wychylenia, rozstaw i prześwit.
- Nie sprawdzono mechaniki popychaczy w całym zakresie, sztywności, pracy BEC pod obciążeniem czterema serwami ani wytrzymałości podwozia. Konstrukcja do prób naziemnych.

## Nowe w 2.3 – lekki szkolny prototyp

Wybierz Samolot górnopłat → Latający RC (prototyp) → przycisk „Szkolny PLA – MT2204”. To osobna konstrukcja, nie przeskalowany poprzedni model.
- 600 × 860 × 170 mm, szacowana masa 674 g z wyposażeniem i klejem (bez balastu), wznios 6° na każdą stronę, trzy kanały (silnik, kierunek, wysokość).
- Jawne poszycie CAD, segmenty z pierścieniami na końcach, prowadzenie dźwigara Ø8/6 oraz oddzielny stalowy łącznik V.
- Kadłub U, zdejmowana pokrywa, drukowana belka ogonowa, płytowe usterzenie, komplet części i kolejność montażu.
- PLA lub LW-PLA dla płatowca i PLA/PETG dla mocowań, wybór napędu i wymiarów.
- Instrukcja montażu zawiera rzuty krawędziowe siatki CAD, przekrój osiowy i widok rozstrzelony; bez ukrywania zasłoniętych linii.
- Użytkownik kupuje silnik, elektronikę, rurę węglową, stalowy łącznik, gumy, Bowdeny i dźwignie. Brak podwozia i lotek; ta wersja nie jest gotowa do oblotu. Nie zweryfikowano wytrzymałości ani kinematyki sterów.
- Przed drukiem należy skontrolować podgląd ścieżek i zważyć próbny segment; masy CAD nie uwzględniają podpór.

## Nowe w 2.2 – wersja do prób

- Dla modeli RC można osobno wybrać PLA lub LW-PLA dla kadłuba, skrzydeł i usterzenia, a PLA/PETG dla mocowań. Wybór zmienia masę, wyważenie, dobór napędu i ustawienia druku podane w instrukcji.
- Regulacja położenia krawędzi natarcia górnopłata (25–34% długości): zmienia geometrię, usterzenie i wyważenie. Domyślne 27,5% zachowuje poprzednią geometrię.
- Górnopłat: trzeci wariant skrzydła z kanałami oraz żebrami podłużnymi w CAD; poszycie nominalne 0,45–1,20 mm. Pozostawiono materiał wokół gniazda dźwigara i serwa, kanału przewodu oraz przy zawiasie.
- Standardowy wariant skorupowy nadal jest najprostszym punktem wyjścia dla zwykłego PLA. Wariant kanałowy wymaga sprawdzenia ścieżek, podpór i sztywności. Nie zakładamy, że zawsze będzie lżejszy od skorupy.
- Masa to oszacowanie na podstawie objętości, powierzchni i ustawień slicera; sprawdź wynik w Bambu Studio. Płatowiec z PLA nie oznacza drukowanego silnika, baterii, dźwigara ani metalowych elementów.
- Ustawienia wersji 2.1 i starszych są migrowane z zachowaniem LW-PLA i PETG.

## Nowe w 2.1 – wersja do prób
- Ręczny wybór napędu, w tym MT2204 2300KV z pakietem 2S lub 3S. Nie zmieniono automatycznego doboru starszych projektów.
- Opcjonalne skrzydło żebrowe górnopłata: wycięte otwarte pola, zachowane nasada, dźwigar, kanał przewodów i miejsce serwa. Gramatura papieru wpływa na masę.
- Opcjonalne podwozie próbne z giętego drutu, siodłem, nakładką, dwoma kołami i płozą ogona.
- Dokumentacja montażu HTML dostępna osobno; trzy rzuty złożenia i przekrój połówkowy osi kadłuba. 
- Masa i wyważenie przeliczane ponownie po podziale i dodaniu kołków.
- Warianty eksperymentalne nie są dopuszczeniem modelu do lotu.

## Instalacja

1. Pobierz i rozpakuj paczkę instalacyjną z Releases, nie automatyczne archiwum kodu źródłowego.
2. W FreeCAD otwórz z rozpakowanego folderu plik `Instaluj.FCMacro` i uruchom go (Makro → Wykonaj makro). Poprzednia wersja trafi do kopii.
3. Uruchom FreeCAD ponownie i wybierz środowisko **Modelarstwo**. Panel otworzy się sam po prawej stronie.

Ręcznie: skopiuj folder `Modelarstwo` do katalogu `Mod` w katalogu danych FreeCAD. Jego położenie pokaże w konsoli Pythona `App.getUserAppDataDir()`.

## Pierwszy model

1. Wydrukuj próbnik luzu (menu Modelarstwo → Próbnik luzu). Wybierz pierwszy otwór, w który pręt wchodzi ręką, i wpisz jego luz w trybie zaawansowanym.
2. Wybierz model, długość i drukarkę. Naciśnij **Zbuduj model**.
3. **Rozłóż na części** pokazuje, jak model się składa.
4. **Zapisz pliki do druku…** tworzy folder z plikami ustawionymi na stole. Zacznij od pliku `instrukcja`.

![Podgląd górnopłata](modelarstwo/zasoby/podglad/samolot_gornoplat_lot.png)

## Modele

| Zestawy | Szkice (tryb zaawansowany) |
|---|---|
| Samolot górnopłat, dolnopłat, akrobacyjny, szybowiec, dwupłat, dwusilnikowy, delta | Motolotnia, wagon, holownik, motocykl, rower |
| Samochód klasyczny, terenowy, sportowy, ciężarówka | Rakieta, satelita, ciągnik, ładowarka |

Zestaw ma gniazda, osie i sprawdzoną kolejność montażu. Szkic da się wydrukować i złożyć, ale jego kształt tylko sygnalizuje kategorię. Żaden model nie odwzorowuje konkretnego typu ani producenta.

## Modele latające

Pięć samolotów ma drugie przeznaczenie, **Latający RC (prototyp)**: górnopłat, dolnopłat, akrobacyjny, szybowiec i delta. Dwupłat i samolot dwusilnikowy są tylko wystawowe.

Odmiana latająca zachowuje kształt, ale jest większa (domyślnie od 0,8 do 1,6 m rozpiętości) i dostaje:

- lotki, ster wysokości i ster kierunku jako osobne części na zawiasie z taśmy; delta ma sterolotki,
- dźwigar z rury węglowej dobranej do masy przy przeciążeniu 5 g,
- płytę do silnika 2205, 2212 lub 2216, kieszenie na serwa, kanały na przewody i komorę z pokrywą na magnesach,
- akumulator ustawiony tak, żeby model wyważył się bez ciężarka, i dołki pod skrzydłem, które pokazują środek ciężkości.

Części drukuje się z lekkiego PLA z jedną ścianką i rzadkim wypełnieniem. Dokładne ustawienia, wychylenia sterów i czynności przed pierwszym lotem są w instrukcji zapisanej razem z plikami. Przycisk **Obliczenia lotu** pokazuje każdą wielkość ze wzorem, zalecanym zakresem i źródłem.

Wymiary silnika, serw i akumulatora są przybliżone lub typowe dla swojej klasy. Zmierz własne, zanim zaczniesz drukować.

## Przerabianie modelu

- **Zmień otwarty model** przelicza części w tym samym dokumencie. Obiekty zachowują nazwy, więc Twoje wycięcia i dodatki zbudowane na częściach przeliczą się razem z nimi.
- Do plików trafia część po Twoich przeróbkach. Warunek: przeróbka jest jedną bryłą zbudowaną na tej części, np. operacją Wytnij.
- **Własna konstrukcja** wstawia kadłub, skrzydło, koło, płytę silnika, oprawę łożyska i tackę. Wymiary zmienisz w panelu właściwości.
- Dokumenty z wersji 2.0, 1.0 i 0.4 otwierają się. Z dokumentu z 0.4 „Wczytaj z otwartego modelu” i „Zbuduj model” robią nowy zestaw, a stary plik zostaje bez zmian.

## Czego potrzeba do montażu

- Pręt stalowy lub węglowy, domyślnie Ø3 mm: osie i połączenie skrzydeł.
- Cztery wkręty samogwintujące Ø2×10 mm do samochodu. Otwory w nadwoziu mają 1,8 mm.
- Klej do tworzywa, z którego drukujesz.

Lista zakupów do modelu latającego powstaje razem z plikami.

## Ograniczenia

- Modele wystawowe nie nadają się do lotu ani jazdy z napędem. Kieszeń RC w samochodzie to szkic.
- Modele latające są policzone metodami wstępnego projektu i nieoblatane. Nie liczono drgań skrzydeł ani wytrzymałości samej skorupy. Skrzydła nie mają wzniosu, więc model nie wraca sam do poziomu.
- Podpory, masa i czas druku są oszacowaniem. Ostateczne wartości poda slicer.
- Tabele profili Clark Y i MH32 oraz przeliczenie NACA 5 są przybliżone. Zestawy używają profili NACA 4.

## Testy

`python -m unittest discover -s tests` uruchamia testy obliczeń. Testy brył wymagają Pythona z FreeCAD, a `MODELARSTWO_PELNE=1` włącza pełny zakres.

## Licencja

[MIT](LICENSE).
