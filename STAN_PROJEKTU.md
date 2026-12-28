# Stan projektu 2.0

## Sprawdzone cyfrowo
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
