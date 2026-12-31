# Wymiary oryginałów – modele wierne 5.2

Wszystkie wartości w milimetrach oryginału. Model w dowolnej skali powstaje z tych liczb przez zwykłe dzielenie, więc jest tak dokładny jak one. Wyjątkiem są ścianki i drobne szczegóły, które w małej skali grubieją do tego, co da się wydrukować.

Plik powstaje z modułów `modelarstwo/wierne/*_wymiary.py`; tam poprawia się liczby.

## Motocykl WFM M06

Układ: x od osi tylnego koła do przodu, z od jezdni w górę, y w prawo od płaszczyzny symetrii. Źródło każdej wartości: K – dane fabryczne, Z – zdjęcie z profilu przeliczone odwzorowaniem rzutowym, P – przyjęte, bo zdjęcie tego nie pokazuje. Zdjęcie przeliczono tak jak płytki w obudowach: znane wymiary (średnica opony i obręczy, rozstaw osi) dają odwzorowanie pikseli na milimetry w płaszczyźnie symetrii. Motocykl stoi na podstawce, więc nieobciążone teleskopy są wysunięte i rozstaw osi jest większy od fabrycznego: koła mają na zdjęciu właściwy rozmiar dopiero przy 1360 mm zamiast 1300 mm. Części leżące bliżej aparatu (wydech, pokrywa silnika, amortyzator) poprawiono o powiększenie perspektywiczne. W 5.1 doszły zdjęcia od autora dodatku, z lewej strony i drugie z prawej. Na obu położenie aparatu wyznaczono z zarysów kół, a z wyników wzięto to, czego pierwsze zdjęcie nie pokazywało: lewą pokrywę silnika, puszkę filtra i skrzynki narzędziowe, oraz średnie wymiary cylindra, głowicy i błotnika przedniego.

**Źródła**

- cybermotorcycle.com, „WFM M06 125cc”: rozstaw osi 1300 mm, 2020 × 670 × 980 mm (bez bagażnika, na kołach), siodło 750 mm, prześwit 160 mm, opony 3,00-19, obręcze 1,7 × 19" z 36 szprychami, bęben 125 mm, zębatki 12 i 41 zębów
- zdjęcie motocykla z profilu przeliczone na milimetry odwzorowaniem rzutowym: punkty wzorcowe na oponach i obręczach, błąd średni 8 mm, największy 17 mm (tabela w wierne/wfm_wymiary.py)
- dwa dalsze zdjęcia od autora dodatku, z lewej i z prawej: lewa pokrywa silnika, puszka filtra, skrzynki i proporcje cylindra

**Uproszczenia.** Wymiary części spoza danych fabrycznych zdjęto z trzech zdjęć, a szerokości oszacowano z ujęcia skośnego. Motocykl stoi na podstawce, więc teleskopy są wysunięte i rozstaw osi wynosi 1360 zamiast 1300 mm. Szprychy każdej połowy koła leżą w jednej płaszczyźnie przy rancie obręczy. Pominięto łańcuch, linki, dźwignie, sygnał i licznik. Poniżej 1:16 rury i szprychy byłyby grubsze niż w skali.

| Dane z publikacji | Wartość |
|---|---|
| rozstaw osi | 1300 |
| długość bez bagażnika | 2020 |
| szerokość | 670 |
| wysokość na kołach | 980 |
| wysokość siodła | 750 |
| prześwit | 160 |
| opony | 3,00-19 |
| obręcze | 1,7 × 19", 36 szprych |
| średnica opony | 635 |
| średnica osadzenia obręczy | 483 |
| bęben hamulca | 125 |
| zbiornik | 12,5 l |
| zębatki łańcucha | 12 i 41 zębów, podziałka 12,7 mm |

| Nazwa | Wartość | Źródło | Opis |
|---|---|---|---|
| os tylna | x 0, z 317,5 | dane fabryczne | oś koła tylnego; promień opony 3,00-19 |
| os przednia | x 1360, z 317,5 | zdjęcie | oś koła przedniego: fabryczne 1300 mm i 60 mm wysunięcia teleskopów na podstawce |
| glowka dol | x 1048, z 872 | zdjęcie | dolny koniec główki ramy |
| glowka gora | x 992, z 988 | zdjęcie | górny koniec główki ramy |
| os skretu | x 982, z 1007 | zdjęcie | punkt osi skrętu przy nakrętce; pochylenie 25,6° od pionu |
| golen | x 1097, z 843 | zdjęcie | punkt osi goleni widelca; goleń równoległa do osi skrętu |
| harmonijka gora | x 1235, z 503 | zdjęcie | górny koniec gumowej osłony goleni |
| harmonijka dol | x 1310, z 348 | zdjęcie | dolny koniec gumowej osłony goleni |
| reflektor | x 1248, z 946 | zdjęcie | środek szkła reflektora |
| reflektor tyl | x 1100, z 951 | zdjęcie | tył obudowy reflektora |
| kierownica zacisk | x 988, z 1021 | zdjęcie | kierownica w uchwytach półki |
| kierownica chwyt | x 862, z 1026 | zdjęcie | oś chwytu; zdjęcie poprawione o perspektywę |
| rura gorna przod | x 1016, z 927 | zdjęcie | rura górna przy główce |
| rama N | x 518, z 660 | zdjęcie | koniec rury górnej pod nosem kanapy |
| rura przednia 1 | x 1033, z 887 | zdjęcie | rura przednia przy główce |
| rura przednia 2 | x 916, z 584 | zdjęcie | rura przednia |
| rura przednia 3 | x 885, z 410 | zdjęcie | rura przednia |
| rura przednia 4 | x 871, z 301 | zdjęcie | rura przednia |
| rura przednia 5 | x 837, z 231 | zdjęcie | zagięcie pod silnik |
| kolyska | x 764, z 189 | zdjęcie | rura pod silnikiem; prześwit fabryczny 160 |
| rama K | x 546, z 188 | zdjęcie | koniec rury pod silnikiem, początek dolnych rur tylnych |
| rama T | x 72, z 685 | zdjęcie | górne mocowanie amortyzatora |
| rama J | x 275, z 516 | zdjęcie | węzeł rur pod kanapą |
| rama L | x 458, z 323 | zdjęcie | oś wahacza |
| rama M | x 494, z 201 | przyjęte | koniec rury od osi wahacza na rurze dolnej |
| rama D | x 258, z 263 | zdjęcie | tylny koniec rury dolnej |
| rama S | x -168, z 704 | zdjęcie | tylny koniec szyn kanapy |
| bagaznik tyl | x -483, z 823 | zdjęcie | tylny koniec bagażnika |
| bagaznik przod | x -185, z 780 | zdjęcie | przedni koniec bagażnika |
| bagaznik dol | x -464, z 790 | zdjęcie | dolna rura bagażnika z tyłu |
| amortyzator dol | x 47, z 379 | zdjęcie | dolne mocowanie amortyzatora na wahaczu |
| wal korbowy | x 728, z 298 | zdjęcie | oś wału korbowego; środek okrągłej pokrywy |
| skrzynia biegow | x 581, z 298 | zdjęcie | środek tylnej części skrzyni korbowej |
| gaznik | x 625, z 466 | zdjęcie | oś gardzieli gaźnika |
| korek | x 798, z 932 | zdjęcie | spód korka zbiornika |
| wydech wylot | x 808, z 456 | zdjęcie | wylot z cylindra |
| wydech petla | x 895, z 294 | zdjęcie | przód pętli rury wydechowej |
| wydech dol | x 852, z 177 | zdjęcie | dół pętli |
| wydech rura | x 687, z 150 | zdjęcie | pozioma rura pod silnikiem |
| tlumik przod | x 380, z 168 | zdjęcie | początek tłumika |
| tlumik tyl | x 95, z 197 | zdjęcie | koniec walca tłumika |
| tlumik koniec | x -55, z 212 | zdjęcie | koniec stożka tłumika |
| rozrusznik | x 640, z 304 | zdjęcie | oś dźwigni na lewej pokrywie silnika |
| wspornik tyl | x 1040, z 224 | zdjęcie | koniec tylnego wspornika błotnika przedniego |
| wspornik przod | x 1510, z 607 | zdjęcie | koniec przedniego wspornika błotnika przedniego |
| ciegno tyl | x 90, z 358 | zdjęcie | koniec cięgna hamulca przed amortyzatorem |
| podnozek | x 507, z 200 | zdjęcie | podnóżki kierowcy na rurze dolnej |
| podstawka os | x 603, z 180 | przyjęte | oś podstawki centralnej pod ramą |
| podstawka stopa | x 645, z 0 | zdjęcie | stopa podstawki na jezdni |
| lampa tylna | x -338, z 688 | zdjęcie | lampa tylna na wsporniku tablicy |

| Nazwa | Wartość | Źródło | Opis |
|---|---|---|---|
| obrecz zewn | 255 | zdjęcie | promień zewnętrzny obręczy (rant) |
| obrecz dno | 238 | przyjęte | promień, na którym leży stopka opony |
| obrecz wewn | 222 | przyjęte | promień wewnętrzny obręczy |
| obrecz szer | 62 | dane fabryczne | szerokość obręczy 1,7" z rantami |
| opona szer | 80 | dane fabryczne | szerokość opony 3,00 |
| beben | 72 | dane fabryczne | promień bębna hamulca: średnica wewnętrzna 125 i ścianka |
| zebatka | 86 | dane fabryczne | promień zębatki 41 zębów z łańcuchem |
| blotnik przedni | 354 | zdjęcie | promień zewnętrzny błotnika przedniego |
| blotnik tylny | 400 | zdjęcie | promień zewnętrzny błotnika tylnego |
| falbana | 314 | zdjęcie | promień dolnej krawędzi boków błotników |
| katy blotnika przedniego | (54; 203) | zdjęcie | od przodu przez górę, stopnie |
| katy blotnika tylnego | (40; 165) | zdjęcie | od przodu przez górę, stopnie |
| pochylenie widelca | 25,6 | zdjęcie | stopnie od pionu |
| pochylenie cylindra | 8 | zdjęcie | stopnie do przodu |
| pokrywa | 89 | zdjęcie | promień okrągłej pokrywy silnika |
| skrzynia | 62 | zdjęcie | promień tylnej części skrzyni korbowej |
| korek | 44 | zdjęcie | promień korka zbiornika |
| zebra | (148; 132; 134; 232) | zdjęcie | żebra cylindra: długość, szerokość, od–do nad wałem korbowym |
| glowica | 299 | zdjęcie | wierzch głowicy nad wałem korbowym |
| reflektor | 76 | dane fabryczne | promień obudowy reflektora: szkło 130 z ramką |
| tlumik | 38 | zdjęcie | promień tłumika |
| rura wydechowa | 18 | przyjęte | promień rury wydechowej |
| rury ramy | 16 | przyjęte | promień rur ramy głównej |
| rury tylne | 12 | przyjęte | promień rur ramy tylnej, wahacza i bagażnika |
| golen | 27 | zdjęcie | promień osłony goleni widelca |
| amortyzator | 29 | zdjęcie | promień osłony amortyzatora |
| kierownica szer | 670 | dane fabryczne | szerokość kierownicy |

- **ZBIORNIK** – Zbiornik: zarys górny i dolny (x, z) odczytany ze zbliżenia zdjęcia co kilka centymetrów, a na zaokrąglonych końcach co centymetr. Widok z góry (x, półszerokość) jest przyjęty.
  - gora: ((498; 749); (503; 766); (514; 783); (530; 802); (555; 822); (612; 854); (653; 873); (694; 889); (733; 901); (775; 910); (815; 916); (855; 914); (887; 905); (910; 892); (934; 869); (951; 839); (961; 810); (965; 783))
  - dol: ((498; 727); (503; 701); (516; 680); (537; 664); (562; 655); (611; 653); (691; 657); (773; 662); (853; 670); (901; 681); (929; 700); (949; 728); (960; 753); (965; 767))
  - bok: ((498; 24); (503; 48); (514; 65); (530; 77); (555; 88); (612; 102); (687; 112); (770; 118); (843; 117); (886; 108); (915; 94); (938; 73); (953; 50); (965; 20))
  - linia: ((517; 717); (529; 746); (557; 775); (612; 810); (692; 841); (772; 862); (842; 867); (881; 854); (904; 827); (914; 794); (914; 759); (904; 724); (880; 701); (841; 688); (770; 682); (652; 673); (556; 670); (527; 685))
  - wykladnik: 2,25
- **OSLONA** (Osłona łańcucha: zarys boczny. Dolna krawędź przy kole omija bęben.): ((-107; 412); (54; 426); (195; 422); (485; 402); (623; 379); (608; 363); (550; 345); (518; 331); (436; 347); (194; 380); (75; 399); (-54; 397); (-110; 379))
- **SKRZYNKA** (Skrzynka narzędziowa: zarys boczny, między rurami ramy tylnej.): ((511; 574); (530; 552); (536; 503); (529; 420); (510; 400); (453; 396); (404; 404); (380; 426); (354; 462); (336; 486); (342; 505); (372; 523); (430; 554); (480; 576))
- **PUSZKA_FILTRA** (Puszka filtra powietrza między skrzynkami: x od–do, z od–do.): (500; 582; 436; 588)
- **POKRYWA_LEWA** (Lewa pokrywa silnika: jajowaty odlew nad wałem i sprzęgłem.): ((802; 322); (790; 353); (761; 377); (693; 389); (624; 381); (560; 353); (517; 324); (508; 304); (524; 281); (560; 256); (600; 239); (660; 231); (728; 244); (780; 282))
- **PEDAL** (Pedał hamulca: od osi w dół, pod podnóżkiem i do przodu.): ((458; 323); (470; 267); (501; 228); (553; 212); (603; 220); (635; 250); (641; 301))
- **PRZEKROJE** – Przekroje kanapy: (x, półszerokość, spód, wierzch, wykładnik superelipsy).
  - kanapa: ((-152; 92; 718; 846; 3); (-111; 124; 705; 857; 3,5); (10; 132; 689; 829; 4); (171; 132; 659; 794; 4); (317; 130; 631; 768; 4); (436; 120; 644; 775; 3,5); (497; 86; 660; 777; 3))

## Motocykl Sokół 600

Układ: x od osi tylnego koła do przodu, z od jezdni w górę, y w prawo od płaszczyzny symetrii. Źródło każdej wartości: K – dane fabryczne, Z – zdjęcie, P – przyjęte. Zdjęcie wzorcowe (Wikimedia Commons, „Sokół 600 MnW 01.jpg”) zrobiono z góry i z bliska, więc samo odwzorowanie płaszczyzny by nie wystarczyło. Z zarysów obu kół, opon 4,00-19 i rozstawu osi 1430 mm wyznaczono położenie aparatu (1,8 m od motocykla, 1,5 m nad ziemią), a każdy punkt przeliczono z uwzględnieniem tego, jak daleko od osi motocykla leży. Zarysy kół zgadzają się do 3 pikseli, czyli około 7 mm oryginału. W 5.1 doszły cztery zdjęcia od autora dodatku z lewej strony, zrobione prawie z boku i z daleka. Położenie aparatu wyznaczono tak samo, a te same punkty wychodzą na nich zgodnie do około 15 mm. Poprawiły to, co na zdjęciu z góry było skrócone: cylinder, spód zbiornika, siodła i promienie błotników.

**Źródła**

- cybermotorcycle.com, „Sokol 600 RT M 211”: 2160 × 780 × 1000 mm, rozstaw osi 1430 mm, 146 kg, rama podwójna zamknięta, widelec trapezowy, sztywny tył
- zdjęcie z Wikimedia Commons „Sokół 600 MnW 01.jpg”: z zarysów kół wyznaczono położenie aparatu, a punkty przeliczono na milimetry (tabela w wierne/sokol_wymiary.py)
- cztery zdjęcia od autora dodatku z lewej strony, przeliczone tak samo: cylinder, pokrywa napędu, zbiornik, siodła i błotniki

**Uproszczenia.** Prawa strona jest z jednego zdjęcia, lewa z czterech, a szerokości oszacowano z ujęć skośnych. Szprychy każdej połowy koła leżą w jednej płaszczyźnie przy rancie obręczy. Pominięto linki, dźwignie, przewody i łańcuch.

| Dane z publikacji | Wartość |
|---|---|
| długość | 2160 |
| szerokość | 780 |
| wysokość | 1000 |
| rozstaw osi | 1430 |
| opony | 4,00-19 |
| średnica opony | 683 |
| średnica osadzenia obręczy | 483 |

| Nazwa | Wartość | Źródło | Opis |
|---|---|---|---|
| os tylna | x 0, z 341,5 | dane fabryczne | oś koła tylnego; promień opony 4,00-19 |
| os przednia | x 1430, z 341,5 | dane fabryczne | oś koła przedniego; rozstaw osi 1430 |
| glowka dol | x 1088, z 680 | zdjęcie | dolny koniec główki ramy |
| glowka gora | x 992, z 868 | zdjęcie | górny koniec główki ramy |
| rura gorna przod | x 1022, z 806 | przyjęte | rura górna przy główce, ukryta w zbiorniku |
| rama N | x 590, z 665 | zdjęcie | węzeł pod siodłem |
| rama H | x 1046, z 662 | zdjęcie | górny koniec rur przednich |
| rura tylna dol | x 400, z 186 | przyjęte | zagięcie dolnej rury za skrzynią biegów |
| rura dolna | x 810, z 170 | zdjęcie | rura pod silnikiem |
| rura przednia | x 899, z 307 | zdjęcie | rura przednia przy skrzyni korbowej |
| srub silnika | x 892, z 290 | przyjęte | mocowanie silnika do rur przednich |
| srub skrzyni | x 392, z 190 | zdjęcie | mocowanie skrzyni biegów |
| wspornik t1 | x -150, z 660 | zdjęcie | tylny wspornik błotnika i siodełka |
| wspornik t2 | x 149, z 662 | zdjęcie | przedni wspornik błotnika i siodełka |
| wspornik t3 | x -345, z 424 | zdjęcie | poziomy wspornik błotnika |
| siodelko t | x -222, z 781 | zdjęcie | podpora siodełka z tyłu |
| siodelko p | x 74, z 781 | zdjęcie | podpora siodełka z przodu |
| wal korbowy | x 712, z 290 | zdjęcie | oś wału korbowego |
| skrzynia biegow | x 500, z 290 | zdjęcie | środek skrzyni biegów |
| gaznik | x 690, z 596 | zdjęcie | oś gardzieli gaźnika |
| wydech wylot | x 880, z 462 | zdjęcie | wylot z cylindra |
| tlumik przod | x 382, z 197 | zdjęcie | początek tłumika |
| tlumik tyl | x -235, z 240 | zdjęcie | początek rybiego ogona |
| tlumik koniec | x -338, z 246 | zdjęcie | koniec rybiego ogona |
| korek | x 914, z 878 | zdjęcie | spód korka zbiornika |
| sprezyna siodla | x 313, z 500 | zdjęcie | dół sprężyny siodła |
| widelec przod dol | x 1449, z 385 | zdjęcie | przednia rura widelca przy osi |
| widelec przod gora | x 1140, z 950 | zdjęcie | przednia rura widelca przy kierownicy |
| widelec tyl dol | x 1412, z 380 | zdjęcie | tylna rura widelca przy osi |
| widelec tyl srodek | x 1181, z 705 | zdjęcie | tylna rura widelca przy łączniku |
| widelec tyl gora | x 1118, z 912 | przyjęte | koniec tylnej rury widelca |
| wspornik tyl | x 1096, z 222 | zdjęcie | koniec tylnego wspornika błotnika przedniego |
| wspornik przod | x 1568, z 655 | zdjęcie | koniec przedniego wspornika błotnika przedniego |
| reflektor | x 1368, z 938 | zdjęcie | środek szkła reflektora |
| reflektor tyl | x 1150, z 942 | zdjęcie | tył obudowy reflektora |
| kierownica zacisk | x 978, z 912 | zdjęcie | kierownica nad górnym łącznikiem |
| podnozek | x 600, z 252 | zdjęcie | podnóżki kierowcy na wsporniku nad rurą wydechową |
| podstawka os | x 530, z 149 | przyjęte | oś podstawki pod ramą |
| podstawka stopa | x 470, z 0 | przyjęte | stopa podstawki na jezdni |

| Nazwa | Wartość | Źródło | Opis |
|---|---|---|---|
| obrecz zewn | 255 | dane fabryczne | promień zewnętrzny obręczy 19" |
| obrecz dno | 238 | przyjęte | promień, na którym leży stopka opony |
| obrecz wewn | 222 | przyjęte | promień wewnętrzny obręczy |
| obrecz szer | 74 | przyjęte | szerokość obręczy z rantami |
| opona szer | 100 | dane fabryczne | szerokość opony 4,00 |
| beben | 92 | zdjęcie | promień bębna hamulca |
| zebatka | 100 | przyjęte | promień zębatki |
| blotnik przedni | 375 | zdjęcie | promień zewnętrzny błotnika przedniego |
| blotnik tylny | 380 | zdjęcie | promień zewnętrzny błotnika tylnego |
| falbana | 312 | zdjęcie | promień dolnej krawędzi boków błotników |
| katy blotnika przedniego | (45; 202) | zdjęcie | od przodu przez górę, stopnie |
| katy blotnika tylnego | (52; 163) | zdjęcie | od przodu przez górę, stopnie; dalej biegnie prosty ogon |
| pochylenie widelca | 27 | zdjęcie | stopnie od pionu |
| pochylenie cylindra | 21 | zdjęcie | stopnie do przodu |
| zebra | (170; 199; 138; 327) | zdjęcie | żebra cylindra: długość, szerokość, od–do nad wałem korbowym |
| glowica | 361 | zdjęcie | wierzch głowicy nad wałem korbowym |
| reflektor | 100 | zdjęcie | promień reflektora |
| korek | 36 | zdjęcie | promień korka zbiornika |
| rura wydechowa | 21 | zdjęcie | promień rury wydechowej |
| rury ramy | 17 | przyjęte | promień rury górnej |
| rury tylne | 14 | przyjęte | promień rur ramy i widelca |
| kierownica szer | 780 | dane fabryczne | szerokość kierownicy |

- **ZBIORNIK**
  - gora: ((556; 688); (564; 702); (580; 722); (600; 739); (630; 764); (660; 788); (700; 818); (740; 844); (780; 863); (820; 879); (860; 890); (900; 894); (940; 895); (980; 887); (1010; 872); (1030; 848); (1042; 815); (1047; 780))
  - dol: ((556; 680); (564; 678); (580; 678); (600; 680); (650; 684); (700; 686); (750; 689); (800; 693); (850; 696); (900; 699); (950; 705); (990; 717); (1018; 735); (1036; 757); (1047; 772))
  - bok: ((556; 18); (564; 36); (580; 50); (601; 62); (628; 75); (670; 91); (730; 106); (800; 116); (880; 121); (940; 119); (985; 111); (1014; 97); (1034; 74); (1043; 48); (1047; 22))
  - wykladnik: 2,6
- **POLE** (Barwne pole po bokach zbiornika; reszta zbiornika jest czarna.): ((1020; 820); (1011; 772); (976; 734); (909; 717); (806; 708); (836; 744); (853; 789); (861; 829); (888; 853); (935; 861); (981; 856); (1010; 842))
- **PRZEKROJE** – Przekroje (x, półszerokość, spód, wierzch, wykładnik superelipsy).
  - siodlo: ((230; 58; 712; 760; 2,8); (246; 96; 668; 775; 3,2); (285; 122; 645; 782; 3,6); (335; 131; 640; 780; 3,8); (390; 127; 645; 765; 3,8); (450; 106; 654; 754; 3,4); (505; 76; 667; 746; 3); (560; 50; 684; 733; 2,8); (590; 36; 694; 726; 2,6))
  - siodelko: ((-309; 70; 772; 799; 3); (-294; 102; 763; 815; 3,6); (-249; 122; 757; 826; 4,2); (-165; 130; 755; 832; 4,4); (-26; 122; 755; 825; 4,4); (58; 104; 757; 815; 4); (102; 80; 763; 805; 3,2); (117; 56; 768; 796; 2,8))
- **GRUSZKA** (--- silnik: układ cylindra (u do przodu, y w prawo, h wzdłuż osi od wału korbowego) Zarys głowicy i górnych żeber: z lewej okrągły jak cylinder, z prawej wybrzuszony nad zaworami.): ((85; 6); (83; 42); (76; 78); (58; 102); (30; 113); (0; 107); (-28; 94); (-54; 78); (-75; 54); (-85; 24); (-85; -8); (-78; -38); (-62; -62); (-35; -80); (0; -86); (35; -80); (62; -62); (79; -30))
- **ZWEZENIE** (Niżej żebra zwężają się: (h, z przodu, z tyłu, z lewej) jako część pełnego zarysu.): ((138; 0,6; 0,52; 0,66); (290; 0,98; 0,9; 0,96); (327; 1; 1; 1))
- **KOMORA_ZAWOROW** (od–do wzdłuż motocykla, szerokość w prawo i wysokość): (-74; 46; 92; 236)
- **KROCIEC_WYDECHU** (y, h i jak daleko do przodu sięga): (16; 221; 100)
- **KARTER** (Skrzynia korbowa z boku.): ((703; 441); (819; 397); (842; 362); (848; 300); (836; 244); (800; 204); (742; 186); (650; 186); (606; 204); (594; 300); (622; 408))
- **POKRYWA_NAPEDU** (Jajowata pokrywa napędu po lewej: sprzęgło, łańcuch i koniec wału pod jednym odlewem.): ((776; 300); (768; 330); (735; 368); (670; 405); (600; 430); (530; 440); (470; 431); (415; 401); (372; 350); (351; 295); (358; 248); (398; 217); (470; 208); (560; 207); (650; 207); (720; 224); (763; 262))
- **POKRYWA_NAPEDU_Y** (płaskie lico i wierzch dekla, w lewo od osi motocykla): (108; 118)
- **DEKIEL_SPRZEGLA**: ((491; 297); 64)
- **AKUMULATOR** (od–do wzdłuż motocykla i wierzch): (458; 556; 585)
- **SKRZYNKA** (skrzynka za akumulatorem: x od–do, z od–do): (352; 446; 432; 542)
- **ISKROWNIK**: ((616; 472); 46)
- **OGON_BLOTNIKA** (zewnętrzny i wewnętrzny koniec błotnika tylnego): ((-416; 277); (-346; 326))
- **POKRYWA** (Pokrywa rozrządu po prawej stronie silnika.): ((612; 452); (706; 456); (764; 402); (834; 306); (822; 226); (740; 194); (650; 206); (632; 300); (596; 402))
- **OSLONA** (Osłona łańcucha i sprzęgła, między kołem a ramą.): ((-122; 322); (-104; 420); (-52; 468); (30; 482); (110; 470); (352; 408); (430; 368); (430; 252); (344; 232); (40; 226); (-60; 240))
- **WYDECH**: ((880; 462); (938; 424); (964; 352); (939; 262); (866; 205); (661; 194); (470; 194); (382; 197))
- **TLUMIK** (Zarys tłumika: (odległość od początku, promień).): ((0; 25); (70; 30); (170; 43); (290; 54); (400; 54); (490; 42); (560; 28); (619; 22))
- **KIEROWNICA** (Kierownica z przodu: (y, z); leży w jednej płaszczyźnie pochylonej o 45° do tyłu.): ((0; 912); (78; 912); (190; 983); (280; 1001); (390; 1022))
- **NAKLADKA** (Nakładki kolanowe: środek (x, z), półosie i pochylenie w stopniach.): ((726; 755); (94; 46); 17)
- **TABLICA** (kąty na błotniku przednim i wysokość tablicy): (59; 97; 76)

## Polski Fiat 126p

Układ: x od przodu zderzaka do tyłu, y od osi samochodu, z od jezdni. Wymiary główne są z karty homologacyjnej FIA. Zarys boczny zdjęto z rysunku profilu z Wikimedia Commons (Fiat 126 p.svg) i dociągnięto do długości 3054, rozstawu osi 1840, zwisów 529 i 685 oraz wysokości 1335 mm. Szerokości są ze zdjęcia z przodu, w przybliżeniu.

**Źródła**

- Muzeum Inżynierii i Techniki w Krakowie, karta obiektu „Samochód osobowy Polski Fiat 126p”: 3054 × 1377 × 1335 mm
- FIA, karta homologacyjna nr 5188 „Polski Fiat 126P – 650”: długość 3054, szerokość 1377, rozstaw osi 1840, zwisy 529 i 685 mm
- encycarpedia.com: rozstaw kół 1134/1169 mm; webshop.fiat500126.com: opony 135 SR 12
- Wikimedia Commons: rysunek profilu „Fiat 126 p.svg” i zdjęcie przodu „Polski Fiat 126p at the Muzeum Inżynierii Miejskiej in Kraków (3).JPG”; zarys przeliczono na milimetry (tabela w wierne/fiat126_wymiary.py)

**Uproszczenia.** Zarys boczny jest z rysunku, szerokości ze zdjęcia z przodu w przybliżeniu. Wnętrza nie ma: przez okna widać czarny blok. Pominięto wycieraczki, lusterka, tablice i boczne kierunkowskazy.

| Dane z publikacji | Wartość |
|---|---|
| długość | 3054 |
| szerokość | 1377 |
| wysokość | 1335 |
| rozstaw osi | 1840 |
| rozstaw kół | (1134; 1169) |
| opony | 135 SR 12 |
| średnica opony | 520 |

- **STACJE**: (51; 62; 85; 120; 180; 280; 420; 600; 860; 1300; 2000; 2369; 2600; 2734; 2800; 2860; 2915; 2960; 2984; 2995)
- **BOK**: ((51; 615); (62; 634); (85; 646); (120; 654); (180; 663); (280; 676); (529; 686); (860; 688); (2369; 688); (2700; 683); (2800; 678); (2900; 666); (2960; 650); (2984; 633); (2995; 615))
- **SPOD**: ((51; 480); (62; 425); (85; 345); (120; 285); (180; 247); (280; 232); (860; 195); (2000; 195); (2700; 252); (2860; 266); (2915; 290); (2960; 400); (2984; 515); (2995; 560))
- **LINIA_D** (Dwa załamania boku: dolna i górna linia przetłoczenia.): ((51; 557); (2915; 557); (2960; 562); (2984; 580); (2995; 592))
- **LINIA_G**: ((51; 640); (85; 660); (180; 675); (2800; 675); (2915; 660); (2960; 640); (2984; 622); (2995; 618))
- **GRZBIET** (Krawędź boku z maską, dachem kabiny i pochyłą ścianą tylną.): ((51; 676); (62; 694); (85; 712); (120; 730); (180; 754); (280; 776); (420; 789); (600; 796); (860; 806); (1300; 826); (2000; 832); (2734; 832); (2800; 829); (2860; 815); (2915; 752); (2960; 702); (2984; 668); (2995; 648))
- **SRODEK** (Wierzch pośrodku: maska i tylna ściana.): ((51; 690); (62; 735); (85; 766); (120; 790); (180; 809); (280; 822); (420; 836); (600; 850); (767; 868); (860; 880); (2369; 890); (2734; 938); (2800; 884); (2860; 817); (2915; 757); (2960; 707); (2984; 678); (2995; 658))
- **KABINA**: ((780; 742; 2775; 622; 620; 105; 95); (900; 779; 2775; 615; 612; 105; 95); (956; 834; 2734; 605; 602; 105; 95); (1100; 975; 2587; 570; 566; 100; 90); (1232; 1104; 2453; 526; 520; 95; 85); (1255; 1127; 2430; 515; 508; 95; 85); (1276; 1148; 2404; 499; 492; 95; 85); (1292; 1172; 2372; 478; 471; 95; 85); (1305; 1214; 2326; 446; 440; 90; 80); (1318; 1318; 2238; 388; 382; 85; 75); (1328; 1460; 2100; 296; 292; 80; 70); (1335; 1610; 1950; 170; 168; 50; 50))
- **COKOL** (Poziomica pod kabiną, już schowana w nadwoziu.): (800; 690; 2790; 640; 634; 110; 100)
- **OKNA**: ((((1000; 870); (992; 900); (1222; 1194); (1262; 1210); (1262; 870)); 22); (((1300; 870); (1300; 1222); (1804; 1214); (1808; 870)); 22); (((1880; 1180); (1898; 1222); (2196; 1222); (2272; 1200); (2468; 976); (2466; 888); (2416; 872); (1914; 870)); 30))
- **SZYBY**: ((((-540; 912); (540; 912); (446; 1228); (-446; 1228)); 62; 700; 1420); (((-478; 985); (478; 985); (402; 1226); (-402; 1226)); 55; 2320; 2850))
- **LUKI**: (((240; -50); (242; 273); (266; 386); (316; 474); (410; 542); (532; 562); (640; 534); (725; 469); (777; 361); (803; 223); (806; -50)); ((2067; -50); (2069; 248); (2095; 361); (2160; 462); (2250; 519); (2366; 540); (2478; 517); (2565; 449); (2627; 349); (2680; 286); (2684; -50)))
- **DRZWI**: ((847; 815); (847; 345); (858; 306); (895; 289); (1822; 289); (1859; 306); (1870; 345); (1870; 840))
- **SZEW_MASKI**: ((120; 690); (300; 688); (700; 690); (748; 740); (752; 830))
- **KRATKA_BOCZNA**: (((2470; 790); (2636; 790)); ((2482; 768); (2648; 768)); ((2494; 746); (2660; 746)); ((2506; 724); (2672; 724)))
- **KLAMKA**: ((1712; 744); (1840; 744); (1840; 782); (1712; 782))
- **RAMKA_REFLEKTORA**: ((402; 528); (642; 528); (642; 688); (402; 688))
- **SZKLO_REFLEKTORA**: ((430; 552); (614; 552); (614; 667); (430; 667))
- **KIERUNEK**: ((420; 452); (592; 452); (592; 510); (420; 510))
- **LAMPA_TYLNA**: ((562; 482); (652; 482); (652; 662); (562; 662))
- **ZDERZAK**: (((0; 555); (14; 632); (58; 676); (182; 688)); ((182; 668); (88; 654); (50; 616); (34; 545)))
- **ZDERZAK_Z**: (350; 438)

## Syrena 105

Układ: x od przodu zderzaka do tyłu, y od osi samochodu, z od jezdni. Wymiary główne są z danych fabrycznych. Zarys boczny zdjęto ze zdjęcia z profilu przeliczonego odwzorowaniem rzutowym (wzorce: obie felgi 15", rozstaw osi 2300 mm), a zwisy i wysokość dachu dociągnięto do długości 4040 i wysokości 1515 mm. Szerokości są ze zdjęć z przodu i z tyłu, w przybliżeniu.

**Źródła**

- Muzeum Inżynierii i Techniki w Krakowie, karta obiektu „Samochód osobowy Syrena 105”: 4040 × 1560 × 1515 mm
- abc.se/~m9805/eastcars: rozstaw osi 2300, rozstaw kół 1200/1240, prześwit 205 mm, opony 5,60-15
- zdjęcia z Wikimedia Commons: profil „Syrena-105L-1980-h.jpg” i tył „Syrena-105L-1980-d-unreg.jpg” oraz przód „FSM Syrena 105 MnW 02.jpg”; zarys przeliczono na milimetry (tabela w wierne/syrena_wymiary.py)

**Uproszczenia.** Zarys boczny jest ze zdjęcia, szerokości ze zdjęć z przodu i z tyłu w przybliżeniu. Wnętrza nie ma: przez okna widać czarny blok. Pominięto wycieraczki, lusterka i tablice, a listwy boczne są rowkami. Koła stoją prosto.

| Dane z publikacji | Wartość |
|---|---|
| długość | 4040 |
| szerokość | 1560 |
| wysokość | 1515 |
| rozstaw osi | 2300 |
| rozstaw kół | (1200; 1240) |
| opony | 5,60-15 |
| średnica opony | 640 |

- **STACJE**: (55; 75; 110; 160; 230; 330; 480; 716; 1000; 1300; 1700; 2200; 2650; 3016; 3300; 3500; 3650; 3780; 3870; 3930; 3962; 3975)
- **BOK** (Zarysy wzdłuż samochodu: (x, wartość).): ((55; 640); (75; 700); (110; 730); (160; 745); (230; 754); (330; 761); (480; 768); (716; 776); (1000; 780); (2650; 780); (3016; 779); (3300; 772); (3500; 763); (3650; 753); (3780; 739); (3870; 722); (3930; 697); (3962; 660); (3975; 620))
- **SPOD**: ((55; 490); (75; 455); (110; 425); (160; 395); (230; 375); (330; 357); (480; 345); (716; 330); (1000; 302); (2650; 302); (3016; 330); (3300; 352); (3500; 362); (3780; 375); (3870; 395); (3930; 430); (3962; 475); (3975; 505))
- **GRZBIET** (Grzbiet błotnika i linia pod oknami.): ((55; 785); (75; 822); (110; 846); (160; 862); (230; 877); (330; 892); (480; 908); (716; 926); (1000; 945); (1300; 966); (1700; 988); (2200; 1000); (2650; 996); (3016; 980); (3300; 948); (3500; 908); (3650; 865); (3780; 810); (3870; 755); (3930; 695); (3962; 645); (3975; 610))
- **NAJSZERSZE** (Najszersze miejsce boku, wysokość początku zaokrąglenia i odległość grzbietu od boku.): ((55; 600); (230; 600); (3650; 600); (3930; 560); (3975; 545))
- **BARK_Z**: ((55; 80); (110; 120); (330; 170); (716; 160); (1300; 105); (2650; 100); (3300; 130); (3780; 130); (3930; 85); (3975; 40))
- **BARK_Y**: ((55; 110); (110; 160); (330; 200); (716; 190); (1300; 135); (2650; 130); (3300; 165); (3780; 170); (3930; 120); (3975; 90))
- **MASKA** (Garby: (x, półszerokość, spód, wierzch, promień krawędzi).): ((60; 345; 640; 742; 55); (85; 395; 640; 782; 75); (120; 422; 640; 818; 95); (180; 440; 640; 850; 110); (264; 452; 640; 882; 120); (421; 465; 640; 923; 130); (629; 474; 640; 967; 140); (832; 480; 640; 1002; 145); (1026; 486; 640; 1024; 145); (1208; 490; 640; 1042; 145); (1330; 492; 640; 1048; 145))
- **BAGAZNIK**: ((3130; 525; 600; 1022; 130); (3250; 522; 600; 1016; 130); (3378; 516; 600; 997; 130); (3517; 506; 600; 957; 130); (3682; 490; 600; 900; 120); (3821; 470; 600; 840; 110); (3916; 445; 600; 780; 90); (3958; 415; 600; 728; 60); (3978; 385; 600; 690; 40))
- **KABINA** (Poziomice kabiny: (z, x przodu, x tyłu, półszerokość z przodu, z tyłu, promień w planie z przodu, z tyłu).): ((745; 1165; 3320; 652; 652; 260; 320); (1000; 1165; 3320; 652; 652; 260; 320); (1057; 1210; 3245; 646; 644; 255; 310); (1180; 1311; 3117; 626; 620; 245; 300); (1329; 1440; 3006; 597; 588; 235; 290); (1402; 1504; 2937; 572; 562; 225; 280); (1441; 1552; 2866; 546; 536; 215; 270); (1470; 1628; 2756; 508; 498; 200; 250); (1490; 1735; 2650; 452; 444; 180; 230); (1503; 1860; 2560; 372; 366; 150; 190); (1511; 1985; 2470; 270; 266; 110; 140); (1515; 2110; 2360; 140; 138; 50; 60))
- **COKOL**: (930; 1085; 3425; 700; 700; 300; 360)
- **OKNA**: ((((1356; 1014); (1402; 1092); (1550; 1243); (1652; 1314); (1652; 1014)); 22); (((1690; 1014); (1690; 1336); (1750; 1358); (2190; 1372); (2190; 1014)); 22); (((2268; 1014); (2268; 1366); (2489; 1360); (2661; 1330); (2780; 1274); (2902; 1160); (3006; 1034); (2996; 1014)); 28))
- **SZYBY**: ((((-575; 1078); (575; 1078); (498; 1392); (-498; 1392)); 85; 1100; 1750); (((-560; 1052); (560; 1052); (482; 1330); (-482; 1330)); 95; 2850; 3450))
- **LUKI**: (((372; -50); (392; 470); (447; 583); (533; 659); (649; 699); (781; 699); (908; 675); (990; 599); (1035; 484); (1064; -50)); ((2633; -50); (2650; 441); (2693; 529); (2764; 576); (2906; 603); (3104; 606); (3260; 595); (3338; 555); (3375; 470); (3388; -50)))
- **DRZWI**: ((1215; 985); (1215; 362); (2243; 362); (2243; 1010))
- **LISTWA**: ((272; 763); (533; 796); (848; 811); (1185; 817); (1744; 816); (2217; 806); (2384; 791); (2576; 820); (2861; 823); (3235; 796); (3595; 749))
- **REFLEKTOR** (środek szkła (y, z)): (606; 721)
- **KIERUNEK**: (598; 508)
- **KRATA**: ((-470; 640); (470; 640); (438; 425); (-438; 425))
- **LAMPA_TYLNA**: ((640; 552); (728; 552); (728; 716); (640; 716))
- **ZDERZAK** (Zderzak w planie, prawa połowa: (odległość od końca samochodu, y) zewnętrzna i wewnętrzna krawędź.): (((0; 520); (38; 682); (120; 764); (300; 780)); ((300; 752); (140; 742); (78; 690); (44; 505)))
- **ZDERZAK_Z**: (338; 432)

## Lokomotywa SM42

Układ: x od lica zderzaków przy długim przedziale do tyłu, y od osi lokomotywy, z od główki szyny. Wymiary główne są z publikacji, a zarys boczny zdjęto ze zdjęcia z boku z Wikimedia Commons („WarszawaZachodnia SM42 7219 side.jpg”): podziałkę daje ostoja między czołownicami (13 000 mm), a poprawkę na oddalenie przedziałów i dachu – rozstaw czopów 7500 mm. Szerokości i czoła są oszacowane ze zdjęć „Kolobrzeg SM42 1.jpg” i „SM42-2651.jpg”. Wysokość pomostu 1400 mm jest przyjęta.

**Źródła**

- Artykuł o lokomotywach SM42 w bazie BazTech (yadda.icm.edu.pl, plik Marciniak_dotychczasowe.pdf): długość 14 240, szerokość 3170, wysokość 4285, rozstaw czopów skrętu 7500, baza wózka 2600 mm
- Artykuł o modernizacji wózka w bazie BazTech (yadda.icm.edu.pl, plik antkowiak-Modernizacja_wozka.pdf): średnica koła 1100 mm
- zdjęcia z Wikimedia Commons: bok „WarszawaZachodnia SM42 7219 side.jpg”, czoła „Kolobrzeg SM42 1.jpg” i „SM42-2651.jpg”; zarys przeliczono na milimetry (tabela w wierne/sm42_wymiary.py)
- MOROP, NEM 314 „Radsatz für Spitzenlager”, wydanie 2006: wymiary osi ostrzowych

**Uproszczenia.** Zarys boczny jest ze zdjęcia, szerokości przedziałów i czoła są ze zdjęć skośnych w przybliżeniu, a wysokość pomostu 1400 mm jest przyjęta. Wózki mają uproszczone ostojnice, a przewody, sprzęg śrubowy i napisy pominięto. Poniżej 1:100 nie ma poręczy: najcieńsze, jakie da się wydrukować, wyglądałyby jak belki.

| Dane z publikacji | Wartość |
|---|---|
| długość | 14240 |
| szerokość | 3170 |
| wysokość | 4285 |
| rozstaw czopów | 7500 |
| baza wózka | 2600 |
| koło | 1100 |

- **POMOST**: 1400
- **SZEROKOSC_OSTOI**: 3100
- **CZOPY**: (3370; 10870)
- **BELKA** (Dolny brzeg podłużnicy: zejścia przy stopniach, niższy środek i drabinka pod drzwiami kabiny.): ((620; 600); (1180; 600); (1540; 985); (4200; 985); (4550; 905); (10340; 905); (10340; 690); (10780; 690); (10780; 985); (12700; 985); (13060; 600); (13620; 600))
- **DRABINKA**: ((10420; 10700; 1180; 1300); (10420; 10700; 980; 1100); (10420; 10700; 780; 900))
- **ZBIORNIKI**: ((5700; 6200; 1150; 560); (6330; 6950; 1000; 620); (7080; 8500; 1150; 520))
- **ODGARNIACZ**: ((650; 900); (1000; 900); (1000; 560); (1330; 560); (1330; 330); (1200; 150); (620; 150); (480; 330); (480; 560); (650; 560))
- **DLUGI** (Przedziały maszynowe: x od, x do, półszerokość, wierzch, promień krawędzi.): (1020; 8943; 1000; 3480; 230)
- **KROTKI**: (10984; 13085; 1000; 3400; 230)
- **OBUDOWA_TLUMIKA**: (6530; 8943; 450; 4020)
- **KOMIN**: (8480; 100; 4285)
- **WENTYLATOR**: (2900; 600; 3520)
- **GWIZDAWKA**: (12050; 60; 3570)
- **PAS** (Pas ostrzegawczy pod dachem i jego strzała na czole.): (2930; 3190)
- **STRZALA**: ((830; 2930); (0; 1950); (0; 2290); (560; 2930))
- **ZALUZJE_DLUGI**: ((1290; 2010); (2380; 3045); (3165; 3840))
- **DRZWI_DLUGI**: (4100; 4465; 4830; 5195; 5560; 5925; 6290)
- **KRATKI_DLUGI**: ((6640; 7405; 1530; 2380); (7570; 7935; 1500; 2860); (8025; 8315; 1500; 2860); (8390; 8680; 1500; 2860))
- **KRATKI_KROTKI**: ((11150; 11460; 2215; 2860); (11570; 11880; 2215; 2860); (12390; 12700; 1555; 2860))
- **KABINA** (Kabina: ściany pionowe do parapetu, wyżej pochylone do środka, dach łukowy.): (8943; 10984)
- **KABINA_DOL**: 1525
- **KABINA_GORA**: 1430
- **PARAPET**: 2950
- **OKAP**: 3700
- **DACH**: 4080
- **OKNA_BOKU**: (((9103; 3010); (10114; 3010); (10114; 3660); (9103; 3660)); ((10230; 3010); (10673; 3010); (10673; 3650); (10230; 3650)))
- **OKNO_CZOLA**: ((1350; 3400); (700; 3530); (700; 3890); (1310; 3690))
- **OKIENKO_CZOLA**: ((1090; 2960); (1390; 2960); (1390; 3260); (1090; 3260))
- **DRZWI**: (10190; 10770; 1440; 3690)
- **KRATKA_KABINY**: (9076; 9573; 1900; 2283)
- **UCHWYTY_DRZWI**: (10140; 10830; 1450; 2900)
- **DACH_Z_BOKU** (Dach z daszkiem wysuniętym nad obudowę tłumika; końce ścięte ku okapom.): ((8900; 3500); (8640; 4040); (8640; 4400); (11370; 4400); (11370; 4040); (11010; 3500))
- **PORECZ_DLUGA** (Poręcze: łamana (x, z), słupki, dolna rura.): (((1357; 2496); (8455; 2496)); (1357; 2803; 4222; 5642; 7062; 8455); 1770)
- **PORECZ_KROTKA**: (((11578; 2496); (12850; 2496)); (11578; 12850); 1770)
- **PORECZ_CZOLOWA**: (((-1370; 1940); (-1200; 2496); (1200; 2496); (1370; 1940)); (-980; 0; 980); 1770)
- **PORECZ_CZOLOWA_X** (od lica zderzaków): 700
- **REFLEKTOR** (średnica, wysokość osi, odległość od osi lokomotywy): (400; 1640; 1270)
- **REFLEKTOR_GORNY** (nad długim i nad krótkim przedziałem): (3440; 3405)

## Lokomotywa EU07

Układ: x od lica przednich zderzaków do tyłu, y od osi lokomotywy, z od główki szyny; pudło jest symetryczne względem środka długości. Wymiary główne są z kart i publikacji. Podział boku na okna, żaluzje i drzwi zdjęto ze zdjęcia z boku („Stiopa-EU07-173.jpg”, Wikimedia Commons) odwzorowaniem rzutowym opartym na symetrii drzwi. Wysokości i zwężenie kabin są ze zdjęcia skośnego „EU07-305 (38404663354).jpg”, dla którego wyznaczono położenie aparatu; dokładność to około 5 cm.

**Źródła**

- Wikipedia, „PKP class EU07”: długość 15 915, szerokość 3038, wysokość 4343, średnica koła 1250 mm, układ osi Bo′Bo′, 483 sztuki w latach 1965–1994
- Wikipedia, „PKP class EU06”: baza wózka 3050 mm
- zdjęcia z Wikimedia Commons: bok „Stiopa-EU07-173.jpg”, skos „EU07-305 (38404663354).jpg”, przód „EU07 005 Slupsk.jpg”; zarys przeliczono na milimetry (tabela w wierne/eu07_wymiary.py)
- MOROP, NEM 314 „Radsatz für Spitzenlager”, wydanie 2006: wymiary osi ostrzowych

**Uproszczenia.** Podział boku jest ze zdjęcia, a wysokości i zwężenie kabin ze zdjęcia skośnego, z dokładnością około 5 cm oryginału. Rozstaw czopów skrętu 8500 mm jest przyjęty, a oba boki są jednakowe. Pantografy są złożone, wózki mają uproszczone ostojnice, a przewodów, wycieraczek i napisów nie ma.

| Dane z publikacji | Wartość |
|---|---|
| długość | 15915 |
| szerokość | 3038 |
| wysokość | 4343 |
| baza wózka | 3050 |
| koło | 1250 |

- **DLUGOSC**: 15915
- **SRODEK**: 7957,5
- **ZDERZAK**: 620
- **CZOPY**: (3707,5; 12207,5)
- **SPOD_PUDLA**: 1390
- **PODLOGA**: 1560
- **ZALOM**: 2620
- **OKAP**: 3440
- **DACH**: 3990
- **OBRYS** (Połowa obrysu pudła z góry od czoła (x od czoła, y): płaski środek, skośne pola i zwężenie kabiny.): ((0; 430); (110; 1312); (1420; 1519))
- **COFNIECIE** (wysokość → o ile cofa się czoło): ((1560; 0); (2620; 60); (3440; 230))
- **ZWEZENIE** (wysokość → o ile zbliżają się do osi naroża czoła): ((1560; 0); (2620; 45); (3440; 170))
- **OKNO_KABINY** (Bok pudła: x od czoła przedniej kabiny.): ((400; 2700); (1090; 2700); (1090; 3340); (530; 3340))
- **DRZWI**: (1473; 2041; 1600; 3390)
- **OKNO_DRZWI**: (1617; 1922; 2690; 3330)
- **OWALE**: ((2646; 3073); (5591; 5993); (10113; 10437))
- **KRATKI**: ((3595; 5108); (6639; 8005); (8281; 9580); (10774; 12160))
- **OWALE_Z**: (2640; 3340)
- **KRATKI_Z**: (2640; 3330)
- **PASY** (ciemny pas; w modelu osobny pierścień pudła): (1870; 2630)
- **UCHWYTY**: ((1432; 2082); 1600; 3250)
- **SZYBA_SRODKOWA** (Czoło: obrysy szyb (y, z) i lampy.): ((-230; 2730); (230; 2730); (230; 3300); (-230; 3300))
- **SZYBA_BOCZNA**: ((330; 2730); (1160; 2730); (1030; 3300); (330; 3300))
- **LAMPA** (średnica, odległość od osi, wysokość): (400; 890; 1850)
- **LAMPA_GORNA**: (430; 3730)
- **KOPULA** (Dach: łagodna kopuła nad kabinami (x od czoła, wysokość ponad okapem) i to, co na nim stoi.): ((180; 25); (340; 150); (620; 300); (980; 430); (1420; 520); (1900; 550))
- **GARB**: (420; 1330; 430; 4080)
- **WYWIETRZNIKI**: ((6600; 7950); (8150; 9450))
- **WYWIETRZNIK** (półszerokość i wierzch): (480; 4260)
- **PANTOGRAFY**: (3250; 11425)
- **IZOLATORY** (odstęp od środka pantografu wzdłuż i w poprzek, wierzch): (900; 600; 4100)
- **KOLANA**: 1900
- **PALAK**: 975
- **SKRZYNIE**: ((6980; 8950; 1400; 790))
- **ODGARNIACZ**: ((0; 900); (1180; 900); (1230; 620); (1130; 190); (0; 190))

## Parowóz Ol49

Układ: x od lica przednich zderzaków do tyłu, y od osi parowozu, z od główki szyny. Wymiary główne są z publikacji (źródła w karcie). Zarys boczny zdjęto ze zdjęcia z boku z Wikimedia Commons („Ol49 PKP 2-6-2 August 1976.jpg”): podziałkę daje odległość skrajnych osi 10 250 mm, a oś kotła, budkę i odchylnice poprawiono na oddalenie od aparatu (przyjęte 25 m). Rozstaw osi wiązanych i tendra wyszedł ze zdjęcia taki sam jak w publikacjach, z dokładnością do 3 cm. Szerokości, odchylnice i barwy są ze zdjęcia muzealnego „Ol49-21 Warsaw.jpg”, w przybliżeniu.

**Źródła**

- parowozy.pl, „Lokomotywy parowe Ol49”: długość z tendrem 20 675 mm, wysokość 4548 mm, koła napędne 1750 mm, toczne 850 mm
- starejuchy.pl, „Dane techniczne Ol49-29”: długość samego parowozu 12 840 mm, odstęp osi skrajnych 10 250 mm, układ osi 1-3-1
- loco-info.com, „Polish State Railways Ol49”: wymiar 4,00 m, przyjęty tu jako rozstaw skrajnych osi wiązanych
- Parowozownia Wolsztyn, dokumentacja systemu utrzymania lokomotyw parowych: odległość osi skrajnych tendra 5700 / 5280 mm
- Wikipedia, „PKP class Ol49”: skok tłoka 630 mm, 116 sztuk w latach 1951–1954
- zdjęcia z Wikimedia Commons: bok „Ol49 PKP 2-6-2 August 1976.jpg” i skos „Ol49-21 Warsaw.jpg”; zarys przeliczono na milimetry (tabela w wierne/ol49_wymiary.py)

**Uproszczenia.** Model wystawowy: wiązary są przyklejone do kół, więc koła wiązane się nie obracają. Zarys boczny jest ze zdjęcia, a szerokości, tył tendra i zasobnik na węgiel są przyjęte. Z mechanizmu parowego są tylko wiązary, korbowody i belka stawidła; pomp, przewodów, drabinki i armatury nie ma. W skalach N i TT wózki tendra są za małe na czop z wkrętem, dlatego model zaczyna się od H0.

| Dane z publikacji | Wartość |
|---|---|
| długość | 20675 |
| szerokość | 3000 |
| wysokość | 4548 |
| długość parowozu | 12840 |
| osie skrajne | 10250 |
| osie wiązane | 4000 |
| koło wiązane | 1750 |
| koło toczne | 850 |
| skok tłoka | 630 |
| osie tendra | (5700; 5280) |

- **OSIE_TOCZNE**: (1750; 12000)
- **OSIE_WIAZANE**: (4400; 6400; 8400)
- **POMOST**: 2375
- **GRUBOSC_POMOSTU**: 80
- **SZER_POMOSTU**: 1450
- **FARTUCH** (Pochyły przód pomostu od podestu nad czołownicą.): ((1130; 1300); (1610; 2375))
- **CZOLOWNICA** (koniec belki x, spód, wierzch, półszerokość): (820; 850; 1300; 1450)
- **ODGARNIACZ**: ((560; 900); (1130; 900); (1130; 560); (1180; 330); (1080; 150); (480; 150); (420; 330); (560; 560))
- **OS_KOTLA**: 3150
- **R_KOTLA**: 900
- **DYMNICA**: (1500; 4350)
- **DRZWI_DYMNICY**: (1420; 850)
- **KOCIOL** (od, początek zwężenia, budka, promień przy budce): (4350; 10200; 10775; 790)
- **STOJAK** (od, półszerokość, wierzch poszerzenia nad paleniskiem): (8600; 940; 2960)
- **OBRECZE**: (5100; 6300; 7500; 8600)
- **KOMIN**: (2880; 290; 4500)
- **RURA_PAROWA** (x, odległość od osi, promień, wierzch): (2880; 1010; 170; 3350)
- **ZBIERALNIK** (wspólna osłona zbieralnika i piasecznicy): (4480; 7330; 430; 4457)
- **ZAWOR**: (8630; 75; 4400)
- **PORECZ_KOTLA**: (3646; 1750; 10150)
- **ZAGIECIE** (Odchylnica dymu: zarys boczny blachy nad linią zagięcia; niżej poziomy pas dochodzi do dymnicy.): ((1540; 3735); (4240; 3950))
- **ODCHYLNICA**: ((1540; 3735); (1435; 4180); (1480; 4430); (1690; 4548); (3800; 4510); (4040; 4400); (4330; 4030); (4240; 3950))
- **ODCHYLNICA_Y** (odległość zagięcia od osi i pochylenie do środka): (1230; 0,3)
- **CYLINDER**: (2410; 3370)
- **CYLINDER_PRZEKROJ**: ((900; 630); (1230; 630); (1480; 880); (1480; 2290))
- **OS_CYLINDRA**: 947
- **WIESZAK** (belka stawidła pod pomostem: x od, do, z od, do, odległość od osi): (3390; 5450; 1680; 1960; 1290)
- **POPIELNIK**: (9370; 11230; 1000; 700)
- **BUDKA**: (10775; 13358)
- **BUDKA_SPOD**: 1909
- **BUDKA_PARAPET**: 3050
- **BUDKA_OKAP**: 3886
- **BUDKA_DACH**: 4480
- **BUDKA_Y** (półszerokość do parapetu i przy okapie): (1500; 1430)
- **OKNA_BUDKI**: ((10998; 11636); (11875; 12513); (12768; 13230))
- **OKNA_BUDKI_Z**: (3137; 3780)
- **OKNO_CZOLOWE**: ((990; 2950); (1370; 2950); (1330; 3650); (890; 3700))
- **OKNO_TYLNE**: ((250; 3100); (1250; 3100); (1250; 3700); (250; 3800))
- **DACH_BUDKI**: (10730; 13560)
- **REFLEKTOR** (średnica, wysokość osi, odległość od osi, lico): (420; 1640; 720; 790)
- **TENDER_CZOPY**: (2130; 5360)
- **TENDER_BAZA**: 2050
- **TENDER_KOLO**: 1000
- **TENDER_POMOST**: 1382
- **SKRZYNIA** (x od, do, półszerokość, wierzch części dolnej): (924; 7060; 1450; 2853)
- **NADSTAWKA**: (1330; 4293)
- **ZASOBNIK** (wnęka na węgiel: x od, do, półszerokość, dno): (1150; 5000; 1200; 3300)
- **WLEW**: (6000; 330; 4400)
