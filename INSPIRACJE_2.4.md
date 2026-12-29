# Analiza konstrukcji szkolnych i wnioski dla Modelarstwa 2.4

Stan analizy: 29.12.2026. Wykorzystano publiczne opisy projektów; nie kopiowano plików STL, geometrii, G-code ani instrukcji producentów. Deklaracje autorów nie są niezależnymi pomiarami.

| Model i źródło | Właściwości podane przez autora | Wniosek |
|---|---|---|
| [Eclipson Model A](https://www.eclipson-airplanes.com/modela) | 1000 mm, 16 dm², 730 g PLA z podwoziem, 490 g LW-PLA; deklarowane przeciągnięcie 29/24 km/h | 45 g/dm² to realny punkt porównania dla pełnego modelu z PLA, zdejmowany płat i podwozie ułatwiają naprawę. |
| [3DLabPrint Cessna 152](https://3dlabprint.com/shop/cessna-152-based-trainersport-plane/) | Lotki, klapy, wymienne trójkołowe podwozie i sterowane koło przednie | W przyszłości drugi wariant podwozia; nie kopiować mechanizmu. |
| [3DLabPrint Qtrainer](https://3dlabprint.com/shop/qtrainer/) | Dwa rodzaje podwozia, nacisk na trwałość i szybką naprawę | Kadłub modułowy, wymienne mocowania, dostęp do elektroniki. |
| [Craycle Stick](https://craycle.com/craycle-stick-released/) | Standardowe PLA, deklarowane 38 g/dm², elementy podwozia drukowane | Masa pełnego modelu zależy przede wszystkim od konstrukcji, nie tylko od filamentu. |
| [Telemaster Style 1200](https://cults3d.com/en/3d-model/game/telemaster-style-rc-trainer-1200-mm-printed-pla-fuselage-foam-or-printed-wing) | A1 mini, alternatywnie piankowy płat, drukowane segmenty, lotki, drut sprężynowy 3 mm | W przyszłości wariant hybrydowy i parametryczny rysunek gięcia; kupowane druty i koła są praktyczniejsze niż drukowane osie. |
| [Easy RC Plane, Printables](https://www.printables.com/model/400577-easy-rc-plane) | Tania konstrukcja, możliwość zmiany długości płata | Rozpiętość i liczba segmentów powinny być regulowane. |
| [RC Plane DIY](https://rcplanediy.com/3d-printed-rc-trainer-diy/) | Parametryczny projekt szkolnego, profil wypukły, wznios, żebra i konstrukcja wewnętrzna | Ogólne parametry aerodynamiczne powinny być oddzielone od sposobu wykonania elementów. |

## Zastosowane decyzje konstrukcyjne

1. Zachować poprzednią odmianę trójfunkcyjną, oddzielić pełną odmianę czterofunkcyjną. Lotki wydzielone z końcowych segmentów płata, fazowany nos, taśma zawiasowa, własna dźwignia, wymienny adapter serwa. Wymaga prób fizycznych.
2. Wymienne podwozie klasyczne z giętego drutu 3 mm, koła 50 mm, koło ogonowe 25 mm z drutu 2 mm. Podwozie bez mechanizmu chowania, nie sprawdzono ugięcia.
3. Zachować istniejący dźwigar i wznios. W obliczeniach uwzględnić masę dodanego wyposażenia przed wyznaczeniem położenia akumulatora. Nie ukrywać konieczności dociążenia.
4. Instrukcja ma podać elementy, kolejność montażu, rzuty oraz nominalny ruch lotek i prześwit podwozia; bez udawania pomiaru sprzętowego.

## Dalsze ulepszenia do niezależnego sprawdzenia

- Porównanie pojedynczego segmentu z rzeczywistym wydrukiem: poszycie 0,45 mm i różne układy żeber; ukośne żebra mogą zwiększyć sztywność skrętną, ale wpływają na masę i drukowalność.
- Zwiększanie rozpiętości bez liniowego skalowania całego samolotu, przy zachowaniu wymaganej objętości usterzenia. Docelowo wyznaczenie minimum masy dla posiadanego napędu, a nie z góry zadana wielkość.
- Alternatywne koła piankowe / drukowana piasta i opona TPU, trójkołowe podwozie, odciążenie mocowań, lekkie usterzenie żebrowe z papierem. To kierunki przyszłych prac, nie funkcje już gotowe.
- Konstrukcja ma być naprawialna: oddzielne obudowy serw, lotki i mocowania podwozia. Wymienne elementy nie muszą oznaczać bezklejowego połączenia wszystkich części.

Wszystkie projekty porównawcze służą wyłącznie jako inspiracja funkcjonalna i punkt odniesienia; generator ma własne parametry i własną geometrię.
