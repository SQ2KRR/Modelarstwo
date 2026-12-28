# Modelarstwo 2.0

Dodatek do FreeCAD 1.1 i nowszych. Wybierasz model, wielkość i drukarkę, a dostajesz części do wydrukowania, listę rzeczy do kupienia i instrukcję montażu z rysunkami. Działa bez internetu, rejestracji i telemetrii.

**Żadnego modelu jeszcze nie wydrukowano ani nie oblatano.** Pasowanie części, kolejność montażu, wyważenie i ruch sterów sprawdzono cyfrowo w FreeCAD.

**[Pobierz paczkę instalacyjną z GitHub Releases](https://github.com/SQ2KRR/Modelarstwo/releases/latest)**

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

![Podgląd modeli](Modelarstwo_podglad-2.0.webp)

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

Wymiary silnika, serw i akumulatora są typowe dla swojej klasy. Zmierz własne, zanim zaczniesz drukować.

## Przerabianie modelu

- **Zmień otwarty model** przelicza części w tym samym dokumencie. Obiekty zachowują nazwy, więc Twoje wycięcia i dodatki zbudowane na częściach przeliczą się razem z nimi.
- Do plików trafia część po Twoich przeróbkach. Warunek: przeróbka jest jedną bryłą zbudowaną na tej części, np. operacją Wytnij.
- **Własna konstrukcja** wstawia kadłub, skrzydło, koło, płytę silnika, oprawę łożyska i tackę. Wymiary zmienisz w panelu właściwości.
- Dokumenty z wersji 1.0 i 0.4 otwierają się. Z dokumentu z 0.4 „Wczytaj z otwartego modelu” i „Zbuduj model” robią nowy zestaw, a stary plik zostaje bez zmian.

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
