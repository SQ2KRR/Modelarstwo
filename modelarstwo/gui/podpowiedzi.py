"""Wszystkie podpowiedzi panelu w jednym miejscu: klucz to nazwa kontrolki.

Podpowiedź mówi, co się zmieni po użyciu i kiedy to się przydaje.
"""

__all__ = ['PODPOWIEDZI']

PODPOWIEDZI = {
    # nagłówek
    'tryb_prosty': 'Pokazuje tylko wybór modelu, wielkość i drukarkę. Resztę program dobiera sam.',
    'tryb_zaawansowany': 'Pokazuje wszystkie ustawienia i narzędzia do własnych konstrukcji. Nic z trybu prostego nie znika.',
    'dymki': 'Włącza i wyłącza te podpowiedzi.',
    # model
    'kategoria': 'Zawęża listę modeli do jednej kategorii.',
    'model': 'Model do zbudowania. Szkice są tylko w trybie zaawansowanym: dają się złożyć, ale kształt nie jest jeszcze opracowany.',
    'przeznaczenie': 'Wystawowy stoi na półce. Latający jest większy i ma ruchome stery, dźwigar z rury węglowej oraz miejsce na silnik, '
                     'serwa i akumulator. To prototyp: policzony, ale jeszcze nieoblatany.',
    'naped': 'Wybierz konkretny silnik, pakiet i śmigło zamiast automatycznego doboru. Dane katalogowe sprawdź na swoim zestawie.',
    'skala': 'Skala modelu konkretnej konstrukcji. Proporcje oryginału są stałe, więc zmienia się tylko wielkość. '
             'Skale N, TT i H0 pasują do torów modelarskich.',
    'na_tory': 'Zamiast drukowanych kół wózki dostają łożyska na kupione zestawy kołowe z osią ostrzową według NEM 314. '
               'Działa w skalach N, TT i H0. Model toczy się po torach, ale nie ma napędu.',
    'kolo': 'Średnica kupionego koła po okręgu tocznym. Zostaw „najbliższe skali”, a program wybierze średnicę spotykaną w handlu.',
    'wyposazenie': 'Otwiera wybór serw, odbiornika i akumulatora z katalogu albo własnych wymiarów. '
                   'Kieszenie, komora i wyważenie dopasują się do nich.',
    'dobierz_wielkosc': 'Szuka najmniejszej rozpiętości, przy której model z wybranym wyposażeniem jest tak lekki '
                        'na swoją wielkość i tak wolny jak model szkolny. Zmienia wymiary w panelu, niczego nie buduje.',
    'wyp_serwo': 'Serwo, na które powstaną kieszenie w skrzydłach i kadłubie. Wszystkie serwa w modelu są jednakowe.',
    'wyp_odbiornik': 'Odbiornik, który ma się zmieścić w komorze razem z akumulatorem i regulatorem.',
    'wyp_akumulator': 'Akumulator do wyważenia i sprawdzenia komory. „Z zestawu napędowego” bierze pakiet zalecany dla wybranego silnika.',
    'serwo_dlugosc': 'Długość korpusu serwa bez uszu, mierzona wzdłuż dłuższego boku.',
    'serwo_grubosc': 'Grubość korpusu serwa; od niej zależy, czy zmieści się w skrzydle.',
    'serwo_wysokosc': 'Wysokość korpusu od dna do górnej ścianki, bez wałka i orczyka.',
    'serwo_uszy': 'Długość serwa razem z uszami do przykręcenia.',
    'serwo_pod_uszami': 'Odległość od dna korpusu do spodu uszu; tyle serwo zagłębia się w kieszeni.',
    'serwo_masa': 'Masa serwa z przewodem; liczy się do wyważenia modelu.',
    'odbiornik_dlugosc': 'Długość odbiornika razem z wtykami, które z niego wystają.',
    'odbiornik_szerokosc': 'Szerokość odbiornika w najszerszym miejscu.',
    'odbiornik_wysokosc': 'Wysokość odbiornika razem z wpiętymi wtyczkami serw.',
    'odbiornik_masa': 'Masa odbiornika; liczy się do wyważenia modelu.',
    'akumulator_dlugosc': 'Długość pakietu bez przewodów.',
    'akumulator_szerokosc': 'Szerokość pakietu; musi przejść przez otwór pokrywy.',
    'akumulator_wysokosc': 'Grubość pakietu razem z etykietą i taśmą.',
    'akumulator_masa': 'Masa pakietu z przewodami i wtyczką; to najcięższa część, więc decyduje o wyważeniu.',
    'silnik_srednica': 'Średnica zewnętrzna silnika; płyta silnika musi ją pomieścić.',
    'silnik_dlugosc': 'Długość silnika od płyty mocowania do końca piasty.',
    'silnik_masa': 'Masa silnika z przewodami.',
    'silnik_rozstaw_1': 'Pierwszy rozstaw otworów mocujących, mierzony po przekątnej między śrubami.',
    'silnik_rozstaw_2': 'Drugi rozstaw otworów mocujących; przy jednakowym wpisz tę samą liczbę.',
    'silnik_sruba': 'Średnica gwintu śrub mocujących silnik, zwykle 3 mm.',
    'silnik_smiglo': 'Średnica śmigła zalecanego w karcie silnika; decyduje o prześwicie nad ziemią.',
    'silnik_ciag': 'Ciąg statyczny z karty silnika dla tego śmigła i akumulatora, w gramach.',
    'silnik_moc': 'Moc pobierana przy pełnym gazie: napięcie pakietu razy prąd z karty silnika.',
    'wyposazenie_zatwierdz': 'Zapamiętuje wybór. Model zmieni się dopiero po zbudowaniu.',
    'wyposazenie_anuluj': 'Zamyka okno bez zmiany wyposażenia.',
    'ustaw_szkolny_dlugi': 'Pełny szkolny 600 × 950 × 190 mm, większa powierzchnia płata. Wymaga sprawdzenia napędu i wydruków.',
    'ustaw_szkolny': 'Ustawia rozmiar 600 × 860 × 170 mm, zwykłe PLA, MT2204 3S i podział do druku. Prototyp naziemny.',
    'hybryda': 'Wybierz skorupę ze slicera, kanały z żebrami podłużnymi w CAD albo papierowe poszycie. Nowe konstrukcje są do prób naziemnych.',
    'natarcie_procent': 'Położenie przedniej krawędzi skrzydła przy kadłubie, jako procent długości. Zmienia geometrię, usterzenie i wyważenie.',
    'skora_mm': 'Nominalna grubość poszycia kanałów CAD; rzeczywisty wymiar zależy od krzywizny i ustawień drukarki.',
    'ustaw_pla': 'Przełącza kadłub, skrzydła i usterzenie na zwykłe PLA, bez zmiany materiału mocowań.',
    'material_kadluba': 'Materiał kadłuba i pokrywy. Zmienia masę i dobór wyposażenia.',
    'material_skrzydel': 'Materiał skrzydeł i lotek. Zmienia masę oraz wyważenie.',
    'material_ogona': 'Materiał stateczników i sterów. Ma duży wpływ na wyważenie.',
    'material_mocowan': 'Materiał mocowań, dźwigni i płyty silnika; PETG jest ustawieniem domyślnym.',
    'podwozie_rc': 'Dodaje próbne podwozie z drutu stalowego, dwoma kołami i płozą ogona. Wymaga próby obciążeniowej.',
    'gramatura': 'Masa metra kwadratowego poszycia; program uwzględnia obie strony i zakład.',
    'dokumentacja': 'Zapisuje instrukcję HTML z przekrojami, listą części i montażem bez eksportowania plików do druku.',
    'dlugosc_prosta': 'Długość gotowego modelu. Pozostałe wymiary zmieniają się proporcjonalnie.',
    'suwak_dlugosci': 'Szybka zmiana długości modelu z zachowaniem proporcji.',
    'szczegoly': 'Dodaje okna, światła, linie sterów i lotek. Wyłącz przy bardzo małych modelach albo gdy zależy Ci na czasie druku.',
    'dlugosc': 'Długość modelu w milimetrach, niezależnie od pozostałych wymiarów.',
    'szerokosc': 'Szerokość pojazdu albo rozpiętość skrzydeł samolotu.',
    'wysokosc': 'Wysokość modelu od ziemi do najwyższego punktu.',
    'mnoznik': 'Powiększa wszystkie trzy wymiary naraz. Średnica pręta i luzy zostają bez zmian.',
    # drukarka
    'drukarka': 'Od pola roboczego zależy, na ile segmentów program podzieli duże części. Wybór jest zapamiętywany.',
    'pole_x': 'Szerokość pola roboczego. Zmiana przełącza drukarkę na „Własna”.',
    'pole_y': 'Głębokość pola roboczego. Zmiana przełącza drukarkę na „Własna”.',
    'pole_z': 'Największa wysokość wydruku. Zmiana przełącza drukarkę na „Własna”.',
    'margines': 'Pas przy krawędzi stołu, którego nie wolno użyć, np. na obrzeże (brim).',
    # montaż
    'os': 'Średnica pręta na osie i do łączenia skrzydeł modelu wystawowego. Za gruby pręt program sam zamieni na cieńszy z typowego szeregu.',
    'luz': 'Szczelina na stronę w otworach i gniazdach. Właściwą wartość pokaże próbnik luzu z Twojej drukarki.',
    'podzial': 'Dzieli części na segmenty mieszczące się w drukarce. Cięcia omijają gniazda i otwory.',
    'kolki': 'Dodaje na każdym styku kołki, które ustawiają segmenty podczas klejenia.',
    'rc': 'Wycina w samochodzie kieszeń na wyposażenie RC. To szkic: wytrzymałości ani napędu nikt jeszcze nie sprawdził. '
          'W samolotach wybierz przeznaczenie „Latający”.',
    # akcje
    'zbuduj': 'Buduje model w nowym dokumencie i sprawdza, czy części się nie przenikają. Trwa kilkanaście sekund, model latający około minuty.',
    'zmien': 'Przelicza otwarty model z nowymi ustawieniami. Własne wycięcia i dodatki zbudowane na częściach zostają.',
    'rozloz': 'Rozsuwa części, żeby pokazać, jak się składają. Drugie kliknięcie składa model z powrotem.',
    'zapisz': 'Zapisuje pliki do druku, instrukcję montażu z rysunkami, listę zakupów i próbnik luzu. '
              'Uwzględnia Twoje przeróbki części.',
    'format': 'STL otworzy każdy slicer, 3MF pamięta jednostki, STEP służy do dalszej pracy w CAD.',
    'wersja_projektu': 'Numer w nazwach zapisanych plików. Gdy zestaw o tym numerze już istnieje, program sam nada następny.',
    'obliczenia_lotu': 'Pokazuje masę, prędkość, stateczność i wytrzymałość dźwigara otwartego modelu razem ze wzorami i źródłami. '
                       'Działa po zbudowaniu modelu latającego.',
    'wczytaj': 'Przepisuje do panelu ustawienia, z których powstał otwarty model.',
    # narzędzia
    'probnik': 'Mała płytka z sześcioma otworami o różnym luzie. Wydrukuj ją przed pierwszym modelem, żeby nie zgadywać tolerancji.',
    'raport': 'Szacuje masę i czas druku części otwartego modelu. Dokładne wartości poda dopiero slicer.',
    'obliczenia': 'Prędkość, skręt kół, ciąg do masy i miejsce na podzespół. Przydatne przy planowaniu modelu RC.',
    'dodaj_kadlub': 'Wstawia kadłub, którego wymiary zmienisz potem w panelu właściwości FreeCAD.',
    'dodaj_skrzydlo': 'Wstawia skrzydło o wybranym profilu, np. NACA 2412, z wymiarami do zmiany we właściwościach.',
    'dodaj_kolo': 'Wstawia proste koło z otworem na oś.',
    'dodaj_plyta': 'Wstawia płytę z czterema otworami do przykręcenia silnika. Rozstaw zmierz na swoim silniku.',
    'dodaj_oprawa': 'Wstawia tuleję na łożysko. Podaj średnicę i szerokość z karty łożyska.',
    'dodaj_tacka': 'Wstawia otwartą tackę na regulator, odbiornik lub akumulator.',
    # okno obliczeń
    'obroty': 'Obroty silnika pod obciążeniem, a nie z tabliczki. Pod obciążeniem są zwykle o jedną czwartą niższe.',
    'przelozenie': 'Ile obrotów silnika przypada na jeden obrót koła.',
    'srednica_kola': 'Średnica koła otwartego lub wybranego modelu. Możesz wpisać inną.',
    'kat': 'Skręt koła po wewnętrznej stronie zakrętu. Program policzy, o ile ma skręcić koło zewnętrzne.',
    'rozstaw_osi': 'Odległość między przednią a tylną osią.',
    'rozstaw_kol': 'Odległość między środkami kół jednej osi.',
    'ciag': 'Ciąg zespołu napędowego z karty silnika i śmigła.',
    'masa': 'Masa całego modelu z wyposażeniem i akumulatorem.',
    'podz_dlugosc': 'Długość podzespołu, który chcesz zmieścić.',
    'podz_szerokosc': 'Szerokość podzespołu, który chcesz zmieścić.',
    'podz_wysokosc': 'Wysokość podzespołu, który chcesz zmieścić.',
    'zamknij': 'Zamyka okno. Obliczenia niczego nie zmieniają w modelu.',
}
