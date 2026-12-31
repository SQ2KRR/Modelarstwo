# Zasady wspólne

Obowiązuje [Konstytucja projektów SQ2KRR](https://github.com/SQ2KRR/SQ2KRR/blob/main/KONSTYTUCJA.md): nazwy, wersje, języki, wygląd strony i licencje. Plików `README` nie zmieniaj ręcznie; tworzy je skrypt opisany w konstytucji.

Przed projektowaniem części do druku przejdź rozdział „Zanim coś wydrukujesz” tej konstytucji.

# Zasady rozwoju Modelarstwa
- Polskie identyfikatory bez diakrytyków; komunikaty i komentarze pełną polszczyzną. Komentarz wyjaśnia dlaczego.
- Natywne BRep jako źródło geometrii; eksport nie zmienia złożenia.
- Praca offline, dane jawne i wersjonowane, źródła i ograniczenia udokumentowane.
- Jakość przed liczbą modeli. Szkic nazywa się szkicem i jest tylko w trybie zaawansowanym.
- Nie oznaczaj modelu RC jako gotowego bez prób; nie kopiuj cudzych modeli bez licencji.
- Każda kontrolka ma podpowiedź w `gui/podpowiedzi.py`. Funkcja zaawansowana nie komplikuje trybu prostego.
- Złą wartość program poprawia i mówi o tym; kolizję zgłasza wprost.
- Każdy nowy tekst na ekranie przechodzi przez `T` albo `Tn` i od razu dostaje wpis w `modelarstwo/jezyki/en.json` i `ru.json`.
- Testy uruchamiaj z `SQ2KRR_JEZYK=pl`: sprawdzają polskie teksty, a FreeCAD bez ustawionego języka przechodzi na angielski.
- Każda istotna zmiana ma test regresji. Bryły sprawdzaj w prawdziwym FreeCAD 1.1 i najnowszym.
- Zachowuj zgodność odczytu projektów i nazwy obiektów w dokumencie.
- Numer X.Y jest w `modelarstwo/__init__.py`. X rośnie przy dużej nowości, innej obsłudze lub gdy stara wersja nie otworzy plików; Y przy reszcie. Po X.9 jest następny numer główny. Każda paczka ma nowy numer.
- Utrzymuj README.md, CHANGELOG.md, STAN_PROJEKTU.md i PLAN_FUNDAMENT.md.
