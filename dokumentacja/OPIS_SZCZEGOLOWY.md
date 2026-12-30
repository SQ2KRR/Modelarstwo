> Szczegółowy opis przeniesiony ze strony głównej 30.12.2026. Aktualną wersję i pobieranie podaje [strona projektu](../README.md).

# Modelarstwo 3.1

**Nowość 3.1:** trzy kolejne modele konkretnych polskich konstrukcji – parowóz Ol49 z tendrem, Polski Fiat 126p i motocykl WFM M06. Razem jest ich siedem.

Dodatek do FreeCAD 1.1 i nowszych. Wybierasz model, wielkość i drukarkę, a dostajesz części do wydrukowania, listę rzeczy do kupienia i instrukcję montażu z rysunkami. Działa bez internetu, rejestracji i telemetrii.

**Żadnego modelu jeszcze nie wydrukowano, nie oblatano ani nie postawiono na torach.** Zakres cyfrowej weryfikacji zależy od wariantu; patrz STAN_PROJEKTU.md.

**Pobierz wersję 3.1:** [paczka instalacyjna](../wydania/3.1/Modelarstwo-3.1.zip) · [gotowe pliki do druku](../wydania/3.1/Modelarstwo_nowe_modele_pliki_do_druku-3.1.zip) · [opis paczek i sumy kontrolne](../wydania/3.1/README.md).

[Archiwum wcześniejszych wydań](https://github.com/SQ2KRR/Modelarstwo/releases).

## Nowe w 3.1

| Model | Oryginał | Skale w panelu |
|---|---|---|
| Parowóz Ol49 | osobowy 1-3-1 z tendrem 25D49, Fablok, 20 675 mm | 1:87 (H0), 1:45 (0), 1:32 (I) |
| Polski Fiat 126p | FSM, 3054 mm | 1:43, 1:24, 1:18, 1:12, 1:10 |
| Motocykl WFM M06 | Warszawska Fabryka Motocykli, 2020 mm | 1:24, 1:18, 1:12, 1:10, 1:8 |

- **Parowóz Ol49** ma 36 części: ostoję z cylindrami i pochyłym przodem pomostu, kocioł z budką, dymnicą, odchylnicami dymu i kominem, sześć kół wiązanych ze szprychami wyciętymi na wylot, cztery koła toczne, wiązary z korbowodami oraz tender na dwóch wózkach, połączony z parowozem dyszlem i sworzniem. Kocioł ma płaski spód na wysokości pomostu, więc drukuje się bez podpór. To **model wystawowy**: wiązary są przyklejone do kół, więc koła się nie obracają, i nie ma odmiany na tory. W skalach N i TT wózki tendra są za małe na czop z wkrętem, dlatego model zaczyna się od H0.
- **Polski Fiat 126p** i **WFM M06** składają się tak samo jak Syrena i Sokół, bo korzystają z tych samych części wspólnych (`wierne/auto.py`, `wierne/jednoslad.py`). Następny samochód albo motocykl to już tylko jego wymiary i szczegóły.
- Wymiary główne są ze źródeł podanych w instrukcji każdego modelu. Tam, gdzie źródeł zabrakło, wartości są przyjęte i wypisane – w Ol49 dotyczy to między innymi szerokości, położenia osi tocznych i wózków tendra.

## Nowe w 3.0

### Modele wierne

Pierwsze cztery modele konkretnych konstrukcji. Wymiary główne pochodzą z kart oryginału, a wybierasz tylko skalę; proporcji nie da się zepsuć.

| Model | Oryginał | Skale w panelu |
|---|---|---|
| Lokomotywa SM42 | spalinowa manewrowa 6D, Fablok, 14 240 mm | 1:160 (N), 1:120 (TT), 1:87 (H0), 1:45 (0), 1:32 (I) |
| Lokomotywa EU07 | elektryczna 4E/303E, Pafawag i HCP, 15 915 mm | jak wyżej |
| Syrena 105 | FSO/FSM, 4040 mm | 1:87, 1:43, 1:24, 1:18, 1:12 |
| Motocykl Sokół 600 | PZInż. Sokół 600 RT M211, 2160 mm | 1:24, 1:18, 1:12, 1:10, 1:8 |

- **Na tory.** Lokomotywy w skalach N, TT i H0 mają opcję „Na tory”: wózki dostają stożkowe łożyska na kupione zestawy kołowe z osią ostrzową według NEM 314 (H0: oś Ø2 mm, długość 24,7 mm; TT: Ø1,5 / 19,0 mm; N: Ø1,0 / 14,6 mm). Model toczy się po torach, ale **nie ma napędu** ani sprzęgów; program podaje, do ilu gramów go dociążyć. W skalach 0 i I norma nie przewiduje osi ostrzowych, więc tam model jest tylko wystawowy, z drukowanymi kołami na prętach.
- **Wierność.** Długość, szerokość, wysokość, rozstaw i baza wózków oraz średnice kół są z literatury. Podział brył, okna, żaluzje i krzywizny nadwozia Syreny odtworzono z proporcji i opisów, **bez rysunków fabrycznych**. Każda instrukcja ma rozdział „Oryginał i skala” ze źródłami i listą uproszczeń.
- Każdą skalę z tabeli zbudowano w FreeCAD: pojedyncze poprawne bryły, brak kolizji, szczelne siatki.

### Modele latające dopasowane do Twoich części

- **Wyposażenie.** Przycisk „Serwa, odbiornik, akumulator…” otwiera wybór z katalogu (SG90, MG90S, serwo skrzydłowe 8 mm; FlySky FS-iA6B, RadioMaster ER4; pakiety 2S–3S od 1000 do 3300 mAh) albo wpisanie własnych wymiarów i masy. Jest też własny silnik: średnica, długość, rozstaw otworów, śmigło, ciąg i moc. Kieszenie serw, komora, otwory płyty silnika i wyważenie liczą się z tych liczb.
- **Łatwość lotu.** Po zbudowaniu modelu panel, okno obliczeń i instrukcja podają ocenę „łatwy / średni / trudny” z sześciu kryteriów: masa do wielkości (obciążenie sześcienne), prędkość minimalna, zapas stateczności, ciąg, usterzenie i wznios. To osobna rzecz niż dotychczasowe normy, które mówią tylko, czy model w ogóle może polecieć.
- **Dobór wielkości.** „Dobierz wielkość do wyposażenia” szuka najmniejszej rozpiętości, przy której model z wybranymi częściami i materiałem mieści się w progach modelu szkolnego, razem z ciężarkiem potrzebnym do wyważenia.
- Wniosek z obliczeń, który warto znać przed drukiem: skorupowy górnopłat 960 mm z pakietem 3S 2200 mAh wychodzi ciężki na swoją wielkość (około 12,7 kg/m³, ocena „trudny”). Progi modelu szkolnego spełnia lekki szkolny z LW-PLA o rozpiętości około 1000 mm z silnikiem MT2204 na 3S. Ten sam szkolny ze zwykłego PLA jest o ponad jedną czwartą cięższy i progów nie spełnia.
- Poprawiono liczenie środka masy skorupy: ścianki ważą tam, gdzie jest powierzchnia, a nie objętość. Wcześniej model pocięty na segmenty „potrzebował” kilku gramów ciężarka, których cały model nie potrzebował.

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

1. Pobierz [paczkę instalacyjną 3.1](../wydania/3.1/Modelarstwo-3.1.zip), nie automatyczne archiwum kodu źródłowego.
2. W FreeCAD otwórz z rozpakowanego folderu plik `Instaluj.FCMacro` i uruchom go (Makro → Wykonaj makro). Poprzednia wersja trafi do kopii.
3. Uruchom FreeCAD ponownie i wybierz środowisko **Modelarstwo**. Panel otworzy się sam po prawej stronie.

Ręcznie: skopiuj folder `Modelarstwo` do katalogu `Mod` w katalogu danych FreeCAD. Jego położenie pokaże w konsoli Pythona `App.getUserAppDataDir()`.

### Linux Mint / Flatpak (FreeCAD 1.1.3, katalog v26-3)

Zamknij FreeCAD, następnie wykonaj:

```bash
mkdir -p ~/.var/app/org.freecad.FreeCAD/data/FreeCAD/v26-3/Mod
unzip -o "$(xdg-user-dir DOWNLOAD)/Modelarstwo-3.1.zip" -d ~/.var/app/org.freecad.FreeCAD/data/FreeCAD/v26-3/Mod
```

W innych wersjach sprawdź ścieżkę w konsoli Pythona poleceniem `App.getUserAppDataDir()`.

## Pierwszy model

1. Wydrukuj próbnik luzu (menu Modelarstwo → Próbnik luzu). Wybierz pierwszy otwór, w który pręt wchodzi ręką, i wpisz jego luz w trybie zaawansowanym.
2. Wybierz model, długość i drukarkę. Naciśnij **Zbuduj model**.
3. **Rozłóż na części** pokazuje, jak model się składa.
4. **Zapisz pliki do druku…** tworzy folder z plikami ustawionymi na stole. Zacznij od pliku `instrukcja`.

![Podgląd górnopłata](../modelarstwo/zasoby/podglad/samolot_gornoplat_lot.png)

## Modele

| Zestawy | Szkice (tryb zaawansowany) |
|---|---|
| Samolot górnopłat, dolnopłat, akrobacyjny, szybowiec, dwupłat, dwusilnikowy, delta | Motolotnia, wagon, holownik, motocykl, rower |
| Samochód klasyczny, terenowy, sportowy, ciężarówka | Rakieta, satelita, ciągnik, ładowarka |
| Wierne: lokomotywy SM42 i EU07, parowóz Ol49, Syrena 105, Polski Fiat 126p, motocykle Sokół 600 i WFM M06 | |

Zestaw ma gniazda, osie i sprawdzoną kolejność montażu. Szkic da się wydrukować i złożyć, ale jego kształt tylko sygnalizuje kategorię. Modele ogólne nie odwzorowują żadnego typu ani producenta; modele wierne odtwarzają konkretną konstrukcję w zakresie opisanym w ich instrukcji.

## Modele latające

Pięć samolotów ma drugie przeznaczenie, **Latający RC (prototyp)**: górnopłat, dolnopłat, akrobacyjny, szybowiec i delta. Dwupłat i samolot dwusilnikowy są tylko wystawowe.

Odmiana latająca zachowuje kształt, ale jest większa (domyślnie od 0,8 do 1,6 m rozpiętości) i dostaje:

- lotki, ster wysokości i ster kierunku jako osobne części na zawiasie z taśmy; delta ma sterolotki,
- dźwigar z rury węglowej dobranej do masy przy przeciążeniu 5 g,
- płytę do silnika 2205, 2212 lub 2216, kieszenie na serwa, kanały na przewody i komorę z pokrywą na magnesach,
- akumulator ustawiony tak, żeby model wyważył się bez ciężarka, i dołki pod skrzydłem, które pokazują środek ciężkości.

Części drukuje się z lekkiego PLA z jedną ścianką i rzadkim wypełnieniem. Dokładne ustawienia, wychylenia sterów i czynności przed pierwszym lotem są w instrukcji zapisanej razem z plikami. Przycisk **Obliczenia lotu** pokazuje każdą wielkość ze wzorem, zalecanym zakresem i źródłem.

Wymiary części z katalogu pochodzą z kart sprzedawców, a sztuki z różnych partii różnią się od nich. Zmierz własne, zanim zaczniesz drukować, i w razie różnic wpisz wymiary własne.

## Przerabianie modelu

- **Zmień otwarty model** przelicza części w tym samym dokumencie. Obiekty zachowują nazwy, więc Twoje wycięcia i dodatki zbudowane na częściach przeliczą się razem z nimi.
- Do plików trafia część po Twoich przeróbkach. Warunek: przeróbka jest jedną bryłą zbudowaną na tej części, np. operacją Wytnij.
- **Własna konstrukcja** wstawia kadłub, skrzydło, koło, płytę silnika, oprawę łożyska i tackę. Wymiary zmienisz w panelu właściwości.
- Dokumenty z wersji 2.x, 1.0 i 0.4 otwierają się. Z dokumentu z 0.4 „Wczytaj z otwartego modelu” i „Zbuduj model” robią nowy zestaw, a stary plik zostaje bez zmian.

## Czego potrzeba do montażu

- Pręt stalowy lub węglowy, domyślnie Ø3 mm: osie i połączenie skrzydeł.
- Cztery wkręty samogwintujące Ø2×10 mm do samochodu. Otwory w nadwoziu mają 1,8 mm.
- Klej do tworzywa, z którego drukujesz.

Lista zakupów do modelu latającego powstaje razem z plikami.

## Ograniczenia

- Modele wystawowe nie nadają się do lotu ani jazdy z napędem. Kieszeń RC w samochodzie to szkic.
- Lokomotywy na tory są toczne, bez silnika, przekładni, odbioru prądu i sprzęgów. Luzu w łożyskach, przejazdu przez łuki i rozjazdy nikt nie sprawdził na prawdziwym torze.
- Modele wierne mają wymiary główne oryginału, ale szczegóły z proporcji. Wagonów w tej wersji nie ma, a parowóz Ol49 jest tylko wystawowy.
- Modele latające są policzone metodami wstępnego projektu i nieoblatane. Nie liczono drgań skrzydeł ani wytrzymałości samej skorupy. Skrzydła nie mają wzniosu, więc model nie wraca sam do poziomu.
- Podpory, masa i czas druku są oszacowaniem. Ostateczne wartości poda slicer.
- Tabele profili Clark Y i MH32 oraz przeliczenie NACA 5 są przybliżone. Zestawy używają profili NACA 4.

## Testy

`python -m unittest discover -s tests` uruchamia testy obliczeń. Testy brył wymagają Pythona z FreeCAD, a `MODELARSTWO_PELNE=1` włącza pełny zakres.

## Licencja

[MIT](../LICENSE).
