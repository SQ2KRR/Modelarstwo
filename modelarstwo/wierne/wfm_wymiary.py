"""Tabela wymiarów oryginału WFM M06 w milimetrach. Nie wymaga FreeCAD.

Układ: x od osi tylnego koła do przodu, z od jezdni w górę, y w prawo od płaszczyzny symetrii.
Źródło każdej wartości: K – dane fabryczne, Z – zdjęcie z profilu przeliczone odwzorowaniem
rzutowym, P – przyjęte, bo zdjęcie tego nie pokazuje.

Zdjęcie przeliczono tak jak płytki w obudowach: znane wymiary (średnica opony i obręczy,
rozstaw osi) dają odwzorowanie pikseli na milimetry w płaszczyźnie symetrii. Motocykl stoi na
podstawce, więc nieobciążone teleskopy są wysunięte i rozstaw osi jest większy od fabrycznego:
koła mają na zdjęciu właściwy rozmiar dopiero przy 1360 mm zamiast 1300 mm. Części leżące
bliżej aparatu (wydech, pokrywa silnika, amortyzator) poprawiono o powiększenie perspektywiczne.

W 5.1 doszły zdjęcia od autora dodatku, z lewej strony i drugie z prawej. Na obu położenie aparatu wyznaczono
z zarysów kół, a z wyników wzięto to, czego pierwsze zdjęcie nie pokazywało: lewą pokrywę silnika, puszkę
filtra i skrzynki narzędziowe, oraz średnie wymiary cylindra, głowicy i błotnika przedniego.
"""

__all__ = ['KATALOG', 'PUNKTY', 'PRZEKROJE', 'punkt', 'tabela']

# Dane fabryczne (cybermotorcycle.com za instrukcją WFM; Wikipedia).
KATALOG = {
    'rozstaw osi': 1300.0, 'długość bez bagażnika': 2020.0, 'szerokość': 670.0, 'wysokość na kołach': 980.0,
    'wysokość siodła': 750.0, 'prześwit': 160.0, 'opony': '3,00-19', 'obręcze': '1,7 × 19", 36 szprych',
    'średnica opony': 635.0, 'średnica osadzenia obręczy': 483.0, 'bęben hamulca': 125.0, 'zbiornik': '12,5 l',
    'zębatki łańcucha': '12 i 41 zębów, podziałka 12,7 mm',
}

# Błąd odwzorowania na punktach wzorcowych: średnio 8 mm, najwyżej 17 mm oryginału.
BLAD_ZDJECIA = 17.0

PUNKTY = {
    # nazwa: ((x, z), źródło, opis)
    'os_tylna': ((0.0, 317.5), 'K', 'oś koła tylnego; promień opony 3,00-19'),
    'os_przednia': ((1360.0, 317.5), 'Z', 'oś koła przedniego: fabryczne 1300 mm i 60 mm wysunięcia teleskopów na podstawce'),
    'glowka_dol': ((1048.0, 872.0), 'Z', 'dolny koniec główki ramy'),
    'glowka_gora': ((992.0, 988.0), 'Z', 'górny koniec główki ramy'),
    'os_skretu': ((982.0, 1007.0), 'Z', 'punkt osi skrętu przy nakrętce; pochylenie 25,6° od pionu'),
    'golen': ((1097.0, 843.0), 'Z', 'punkt osi goleni widelca; goleń równoległa do osi skrętu'),
    'harmonijka_gora': ((1235.0, 503.0), 'Z', 'górny koniec gumowej osłony goleni'),
    'harmonijka_dol': ((1310.0, 348.0), 'Z', 'dolny koniec gumowej osłony goleni'),
    'reflektor': ((1248.0, 946.0), 'Z', 'środek szkła reflektora'),
    'reflektor_tyl': ((1100.0, 951.0), 'Z', 'tył obudowy reflektora'),
    'kierownica_zacisk': ((988.0, 1021.0), 'Z', 'kierownica w uchwytach półki'),
    'kierownica_chwyt': ((862.0, 1026.0), 'Z', 'oś chwytu; zdjęcie poprawione o perspektywę'),
    'rura_gorna_przod': ((1016.0, 927.0), 'Z', 'rura górna przy główce'),
    'rama_N': ((518.0, 660.0), 'Z', 'koniec rury górnej pod nosem kanapy'),
    'rura_przednia_1': ((1033.0, 887.0), 'Z', 'rura przednia przy główce'),
    'rura_przednia_2': ((916.0, 584.0), 'Z', 'rura przednia'),
    'rura_przednia_3': ((885.0, 410.0), 'Z', 'rura przednia'),
    'rura_przednia_4': ((871.0, 301.0), 'Z', 'rura przednia'),
    'rura_przednia_5': ((837.0, 231.0), 'Z', 'zagięcie pod silnik'),
    'kolyska': ((764.0, 189.0), 'Z', 'rura pod silnikiem; prześwit fabryczny 160'),
    'rama_K': ((546.0, 188.0), 'Z', 'koniec rury pod silnikiem, początek dolnych rur tylnych'),
    'rama_T': ((72.0, 685.0), 'Z', 'górne mocowanie amortyzatora'),
    'rama_J': ((275.0, 516.0), 'Z', 'węzeł rur pod kanapą'),
    'rama_L': ((458.0, 323.0), 'Z', 'oś wahacza'),
    'rama_M': ((494.0, 201.0), 'P', 'koniec rury od osi wahacza na rurze dolnej'),
    'rama_D': ((258.0, 263.0), 'Z', 'tylny koniec rury dolnej'),
    'rama_S': ((-168.0, 704.0), 'Z', 'tylny koniec szyn kanapy'),
    'bagaznik_tyl': ((-483.0, 823.0), 'Z', 'tylny koniec bagażnika'),
    'bagaznik_przod': ((-185.0, 780.0), 'Z', 'przedni koniec bagażnika'),
    'bagaznik_dol': ((-464.0, 790.0), 'Z', 'dolna rura bagażnika z tyłu'),
    'amortyzator_dol': ((47.0, 379.0), 'Z', 'dolne mocowanie amortyzatora na wahaczu'),
    'wal_korbowy': ((728.0, 298.0), 'Z', 'oś wału korbowego; środek okrągłej pokrywy'),
    'skrzynia_biegow': ((581.0, 298.0), 'Z', 'środek tylnej części skrzyni korbowej'),
    'gaznik': ((625.0, 466.0), 'Z', 'oś gardzieli gaźnika'),
    'korek': ((798.0, 932.0), 'Z', 'spód korka zbiornika'),
    'wydech_wylot': ((808.0, 456.0), 'Z', 'wylot z cylindra'),
    'wydech_petla': ((895.0, 294.0), 'Z', 'przód pętli rury wydechowej'),
    'wydech_dol': ((852.0, 177.0), 'Z', 'dół pętli'),
    'wydech_rura': ((687.0, 150.0), 'Z', 'pozioma rura pod silnikiem'),
    'tlumik_przod': ((380.0, 168.0), 'Z', 'początek tłumika'),
    'tlumik_tyl': ((95.0, 197.0), 'Z', 'koniec walca tłumika'),
    'tlumik_koniec': ((-55.0, 212.0), 'Z', 'koniec stożka tłumika'),
    'rozrusznik': ((640.0, 304.0), 'Z', 'oś dźwigni na lewej pokrywie silnika'),
    'wspornik_tyl': ((1040.0, 224.0), 'Z', 'koniec tylnego wspornika błotnika przedniego'),
    'wspornik_przod': ((1510.0, 607.0), 'Z', 'koniec przedniego wspornika błotnika przedniego'),
    'ciegno_tyl': ((90.0, 358.0), 'Z', 'koniec cięgna hamulca przed amortyzatorem'),
    'podnozek': ((507.0, 200.0), 'Z', 'podnóżki kierowcy na rurze dolnej'),
    'podstawka_os': ((603.0, 180.0), 'P', 'oś podstawki centralnej pod ramą'),
    'podstawka_stopa': ((645.0, 0.0), 'Z', 'stopa podstawki na jezdni'),
    'lampa_tylna': ((-338.0, 688.0), 'Z', 'lampa tylna na wsporniku tablicy'),
}

# Wymiary, które nie są punktami: (wartość, źródło, opis).
MIARY = {
    'obrecz_zewn': (255.0, 'Z', 'promień zewnętrzny obręczy (rant)'),
    'obrecz_dno': (238.0, 'P', 'promień, na którym leży stopka opony'),
    'obrecz_wewn': (222.0, 'P', 'promień wewnętrzny obręczy'),
    'obrecz_szer': (62.0, 'K', 'szerokość obręczy 1,7" z rantami'),
    'opona_szer': (80.0, 'K', 'szerokość opony 3,00'),
    'beben': (72.0, 'K', 'promień bębna hamulca: średnica wewnętrzna 125 i ścianka'),
    'zebatka': (86.0, 'K', 'promień zębatki 41 zębów z łańcuchem'),
    'blotnik_przedni': (354.0, 'Z', 'promień zewnętrzny błotnika przedniego'),
    'blotnik_tylny': (400.0, 'Z', 'promień zewnętrzny błotnika tylnego'),
    'falbana': (314.0, 'Z', 'promień dolnej krawędzi boków błotników'),
    'katy_blotnika_przedniego': ((54.0, 203.0), 'Z', 'od przodu przez górę, stopnie'),
    'katy_blotnika_tylnego': ((40.0, 165.0), 'Z', 'od przodu przez górę, stopnie'),
    'pochylenie_widelca': (25.6, 'Z', 'stopnie od pionu'),
    'pochylenie_cylindra': (8.0, 'Z', 'stopnie do przodu'),
    'pokrywa': (89.0, 'Z', 'promień okrągłej pokrywy silnika'),
    'skrzynia': (62.0, 'Z', 'promień tylnej części skrzyni korbowej'),
    'korek': (44.0, 'Z', 'promień korka zbiornika'),
    'zebra': ((148.0, 132.0, 134.0, 232.0), 'Z', 'żebra cylindra: długość, szerokość, od–do nad wałem korbowym'),
    'glowica': (299.0, 'Z', 'wierzch głowicy nad wałem korbowym'),
    'reflektor': (76.0, 'K', 'promień obudowy reflektora: szkło 130 z ramką'),
    'tlumik': (38.0, 'Z', 'promień tłumika'),
    'rura_wydechowa': (18.0, 'P', 'promień rury wydechowej'),
    'rury_ramy': (16.0, 'P', 'promień rur ramy głównej'),
    'rury_tylne': (12.0, 'P', 'promień rur ramy tylnej, wahacza i bagażnika'),
    'golen': (27.0, 'Z', 'promień osłony goleni widelca'),
    'amortyzator': (29.0, 'Z', 'promień osłony amortyzatora'),
    'kierownica_szer': (670.0, 'K', 'szerokość kierownicy'),
}

# Zbiornik: zarys górny i dolny (x, z) odczytany ze zbliżenia zdjęcia co kilka centymetrów, a na
# zaokrąglonych końcach co centymetr. Widok z góry (x, półszerokość) jest przyjęty.
ZBIORNIK = {
    'gora': ((498, 749), (503, 766), (514, 783), (530, 802), (555, 822), (612, 854), (653, 873), (694, 889), (733, 901),
             (775, 910), (815, 916), (855, 914), (887, 905), (910, 892), (934, 869), (951, 839), (961, 810), (965, 783)),
    'dol': ((498, 727), (503, 701), (516, 680), (537, 664), (562, 655), (611, 653), (691, 657), (773, 662), (853, 670),
            (901, 681), (929, 700), (949, 728), (960, 753), (965, 767)),
    'bok': ((498, 24), (503, 48), (514, 65), (530, 77), (555, 88), (612, 102), (687, 112), (770, 118),
            (843, 117), (886, 108), (915, 94), (938, 73), (953, 50), (965, 20)),
    # Malowana linia na boku.
    'linia': ((517, 717), (529, 746), (557, 775), (612, 810), (692, 841), (772, 862), (842, 867), (881, 854), (904, 827), (914, 794),
              (914, 759), (904, 724), (880, 701), (841, 688), (770, 682), (652, 673), (556, 670), (527, 685)),
    'wykladnik': 2.25,
}

# Osłona łańcucha: zarys boczny. Dolna krawędź przy kole omija bęben.
OSLONA = ((-107, 412), (54, 426), (195, 422), (485, 402), (623, 379), (608, 363), (550, 345), (518, 331), (436, 347), (194, 380),
          (75, 399), (-54, 397), (-110, 379))
# Skrzynka narzędziowa: zarys boczny, między rurami ramy tylnej.
SKRZYNKA = ((511, 574), (530, 552), (536, 503), (529, 420), (510, 400), (453, 396), (404, 404), (380, 426), (354, 462), (336, 486), (342, 505), (372, 523),
            (430, 554), (480, 576))
# Puszka filtra powietrza między skrzynkami: x od–do, z od–do.
PUSZKA_FILTRA = (500.0, 582.0, 436.0, 588.0)
# Lewa pokrywa silnika: jajowaty odlew nad wałem i sprzęgłem.
POKRYWA_LEWA = ((802, 322), (790, 353), (761, 377), (693, 389), (624, 381), (560, 353), (517, 324), (508, 304), (524, 281), (560, 256), (600, 239), (660, 231),
                (728, 244), (780, 282))
# Pedał hamulca: od osi w dół, pod podnóżkiem i do przodu.
PEDAL = ((458, 323), (470, 267), (501, 228), (553, 212), (603, 220), (635, 250), (641, 301))

# Przekroje kanapy: (x, półszerokość, spód, wierzch, wykładnik superelipsy).
PRZEKROJE = {
    'kanapa': ((-152, 92, 718, 846, 3.0), (-111, 124, 705, 857, 3.5), (10, 132, 689, 829, 4.0), (171, 132, 659, 794, 4.0),
               (317, 130, 631, 768, 4.0), (436, 120, 644, 775, 3.5), (497, 86, 660, 777, 3.0)),
}


def punkt(nazwa):
    return PUNKTY[nazwa][0]


def tabela():
    """Wiersze do dokumentacji: (nazwa, wartość, źródło, opis)."""
    zrodla = {'K': 'dane fabryczne', 'Z': 'zdjęcie', 'P': 'przyjęte'}
    wiersze = [(n, f'x {p[0]:.0f}, z {p[1]:.0f}', zrodla[s], o) for n, (p, s, o) in PUNKTY.items()]
    return wiersze + [(n, str(w), zrodla[s], o) for n, (w, s, o) in MIARY.items()]
