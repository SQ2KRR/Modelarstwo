"""Tabela wymiarów oryginału Sokoła 600 RT M211 w milimetrach. Nie wymaga FreeCAD.

Układ: x od osi tylnego koła do przodu, z od jezdni w górę, y w prawo od płaszczyzny symetrii.
Źródło każdej wartości: K – dane fabryczne, Z – zdjęcie, P – przyjęte.

Zdjęcie wzorcowe (Wikimedia Commons, „Sokół 600 MnW 01.jpg”) zrobiono z góry i z bliska, więc
samo odwzorowanie płaszczyzny by nie wystarczyło. Z zarysów obu kół, opon 4,00-19 i rozstawu osi
1430 mm wyznaczono położenie aparatu (1,8 m od motocykla, 1,5 m nad ziemią), a każdy punkt
przeliczono z uwzględnieniem tego, jak daleko od osi motocykla leży. Zarysy kół zgadzają się
do 3 pikseli, czyli około 7 mm oryginału.

W 5.1 doszły cztery zdjęcia od autora dodatku z lewej strony, zrobione prawie z boku i z daleka. Położenie
aparatu wyznaczono tak samo, a te same punkty wychodzą na nich zgodnie do około 15 mm. Poprawiły to,
co na zdjęciu z góry było skrócone: cylinder, spód zbiornika, siodła i promienie błotników.
"""

KATALOG = {
    'długość': 2160.0, 'szerokość': 780.0, 'wysokość': 1000.0, 'rozstaw osi': 1430.0, 'opony': '4,00-19', 'średnica opony': 683.0,
    'średnica osadzenia obręczy': 483.0,
}

PUNKTY = {
    # nazwa: ((x, z), źródło, opis)
    'os_tylna': ((0.0, 341.5), 'K', 'oś koła tylnego; promień opony 4,00-19'),
    'os_przednia': ((1430.0, 341.5), 'K', 'oś koła przedniego; rozstaw osi 1430'),
    'glowka_dol': ((1088.0, 680.0), 'Z', 'dolny koniec główki ramy'),
    'glowka_gora': ((992.0, 868.0), 'Z', 'górny koniec główki ramy'),
    'rura_gorna_przod': ((1022.0, 806.0), 'P', 'rura górna przy główce, ukryta w zbiorniku'),
    'rama_N': ((590.0, 665.0), 'Z', 'węzeł pod siodłem'),
    'rama_H': ((1046.0, 662.0), 'Z', 'górny koniec rur przednich'),
    'rura_tylna_dol': ((400.0, 186.0), 'P', 'zagięcie dolnej rury za skrzynią biegów'),
    'rura_dolna': ((810.0, 170.0), 'Z', 'rura pod silnikiem'),
    'rura_przednia': ((899.0, 307.0), 'Z', 'rura przednia przy skrzyni korbowej'),
    'srub_silnika': ((892.0, 290.0), 'P', 'mocowanie silnika do rur przednich'),
    'srub_skrzyni': ((392.0, 190.0), 'Z', 'mocowanie skrzyni biegów'),
    'wspornik_t1': ((-150.0, 660.0), 'Z', 'tylny wspornik błotnika i siodełka'),
    'wspornik_t2': ((149.0, 662.0), 'Z', 'przedni wspornik błotnika i siodełka'),
    'wspornik_t3': ((-345.0, 424.0), 'Z', 'poziomy wspornik błotnika'),
    'siodelko_t': ((-222.0, 781.0), 'Z', 'podpora siodełka z tyłu'),
    'siodelko_p': ((74.0, 781.0), 'Z', 'podpora siodełka z przodu'),
    'wal_korbowy': ((712.0, 290.0), 'Z', 'oś wału korbowego'),
    'skrzynia_biegow': ((500.0, 290.0), 'Z', 'środek skrzyni biegów'),
    'gaznik': ((690.0, 596.0), 'Z', 'oś gardzieli gaźnika'),
    'wydech_wylot': ((880.0, 462.0), 'Z', 'wylot z cylindra'),
    'tlumik_przod': ((382.0, 197.0), 'Z', 'początek tłumika'),
    'tlumik_tyl': ((-235.0, 240.0), 'Z', 'początek rybiego ogona'),
    'tlumik_koniec': ((-338.0, 246.0), 'Z', 'koniec rybiego ogona'),
    'korek': ((914.0, 878.0), 'Z', 'spód korka zbiornika'),
    'sprezyna_siodla': ((313.0, 500.0), 'Z', 'dół sprężyny siodła'),
    'widelec_przod_dol': ((1449.0, 385.0), 'Z', 'przednia rura widelca przy osi'),
    'widelec_przod_gora': ((1140.0, 950.0), 'Z', 'przednia rura widelca przy kierownicy'),
    'widelec_tyl_dol': ((1412.0, 380.0), 'Z', 'tylna rura widelca przy osi'),
    'widelec_tyl_srodek': ((1181.0, 705.0), 'Z', 'tylna rura widelca przy łączniku'),
    'widelec_tyl_gora': ((1118.0, 912.0), 'P', 'koniec tylnej rury widelca'),
    'wspornik_tyl': ((1096.0, 222.0), 'Z', 'koniec tylnego wspornika błotnika przedniego'),
    'wspornik_przod': ((1568.0, 655.0), 'Z', 'koniec przedniego wspornika błotnika przedniego'),
    'reflektor': ((1368.0, 938.0), 'Z', 'środek szkła reflektora'),
    'reflektor_tyl': ((1150.0, 942.0), 'Z', 'tył obudowy reflektora'),
    'kierownica_zacisk': ((978.0, 912.0), 'Z', 'kierownica nad górnym łącznikiem'),
    'podnozek': ((600.0, 252.0), 'Z', 'podnóżki kierowcy na wsporniku nad rurą wydechową'),
    'podstawka_os': ((530.0, 149.0), 'P', 'oś podstawki pod ramą'),
    'podstawka_stopa': ((470.0, 0.0), 'P', 'stopa podstawki na jezdni'),
}

MIARY = {
    'obrecz_zewn': (255.0, 'K', 'promień zewnętrzny obręczy 19"'),
    'obrecz_dno': (238.0, 'P', 'promień, na którym leży stopka opony'),
    'obrecz_wewn': (222.0, 'P', 'promień wewnętrzny obręczy'),
    'obrecz_szer': (74.0, 'P', 'szerokość obręczy z rantami'),
    'opona_szer': (100.0, 'K', 'szerokość opony 4,00'),
    'beben': (92.0, 'Z', 'promień bębna hamulca'),
    'zebatka': (100.0, 'P', 'promień zębatki'),
    'blotnik_przedni': (375.0, 'Z', 'promień zewnętrzny błotnika przedniego'),
    'blotnik_tylny': (380.0, 'Z', 'promień zewnętrzny błotnika tylnego'),
    'falbana': (312.0, 'Z', 'promień dolnej krawędzi boków błotników'),
    'katy_blotnika_przedniego': ((45.0, 202.0), 'Z', 'od przodu przez górę, stopnie'),
    'katy_blotnika_tylnego': ((52.0, 163.0), 'Z', 'od przodu przez górę, stopnie; dalej biegnie prosty ogon'),
    'pochylenie_widelca': (27.0, 'Z', 'stopnie od pionu'),
    'pochylenie_cylindra': (21.0, 'Z', 'stopnie do przodu'),
    'zebra': ((170.0, 199.0, 138.0, 327.0), 'Z', 'żebra cylindra: długość, szerokość, od–do nad wałem korbowym'),
    'glowica': (361.0, 'Z', 'wierzch głowicy nad wałem korbowym'),
    'reflektor': (100.0, 'Z', 'promień reflektora'),
    'korek': (36.0, 'Z', 'promień korka zbiornika'),
    'rura_wydechowa': (21.0, 'Z', 'promień rury wydechowej'),
    'rury_ramy': (17.0, 'P', 'promień rury górnej'),
    'rury_tylne': (14.0, 'P', 'promień rur ramy i widelca'),
    'kierownica_szer': (780.0, 'K', 'szerokość kierownicy'),
}

ZBIORNIK = {
    'gora': ((556, 688), (564, 702), (580, 722), (600, 739), (630, 764), (660, 788), (700, 818), (740, 844), (780, 863), (820, 879), (860, 890), (900, 894),
             (940, 895), (980, 887), (1010, 872), (1030, 848), (1042, 815), (1047, 780)),
    'dol': ((556, 680), (564, 678), (580, 678), (600, 680), (650, 684), (700, 686), (750, 689), (800, 693), (850, 696), (900, 699), (950, 705), (990, 717),
            (1018, 735), (1036, 757), (1047, 772)),
    'bok': ((556, 18), (564, 36), (580, 50), (601, 62), (628, 75), (670, 91), (730, 106), (800, 116), (880, 121), (940, 119), (985, 111), (1014, 97), (1034, 74),
            (1043, 48), (1047, 22)),
    'wykladnik': 2.6,
}
# Barwne pole po bokach zbiornika; reszta zbiornika jest czarna.
POLE = ((1020, 820), (1011, 772), (976, 734), (909, 717), (806, 708), (836, 744), (853, 789), (861, 829), (888, 853), (935, 861), (981, 856), (1010, 842))

# Przekroje (x, półszerokość, spód, wierzch, wykładnik superelipsy).
PRZEKROJE = {
    'siodlo': ((230, 58, 712, 760, 2.8), (246, 96, 668, 775, 3.2), (285, 122, 645, 782, 3.6), (335, 131, 640, 780, 3.8), (390, 127, 645, 765, 3.8),
               (450, 106, 654, 754, 3.4), (505, 76, 667, 746, 3.0), (560, 50, 684, 733, 2.8), (590, 36, 694, 726, 2.6)),
    'siodelko': ((-309, 70, 772, 799, 3.0), (-294, 102, 763, 815, 3.6), (-249, 122, 757, 826, 4.2), (-165, 130, 755, 832, 4.4), (-26, 122, 755, 825, 4.4),
                 (58, 104, 757, 815, 4.0), (102, 80, 763, 805, 3.2), (117, 56, 768, 796, 2.8)),
}

# --- silnik: układ cylindra (u do przodu, y w prawo, h wzdłuż osi od wału korbowego)
# Zarys głowicy i górnych żeber: z lewej okrągły jak cylinder, z prawej wybrzuszony nad zaworami.
GRUSZKA = ((85, 6), (83, 42), (76, 78), (58, 102), (30, 113), (0, 107), (-28, 94), (-54, 78), (-75, 54), (-85, 24), (-85, -8), (-78, -38), (-62, -62),
           (-35, -80), (0, -86), (35, -80), (62, -62), (79, -30))
# Niżej żebra zwężają się: (h, z przodu, z tyłu, z lewej) jako część pełnego zarysu.
ZWEZENIE = ((138.0, 0.60, 0.52, 0.66), (290.0, 0.98, 0.90, 0.96), (327.0, 1.0, 1.0, 1.0))
KOMORA_ZAWOROW = (-74.0, 46.0, 92.0, 236.0)     # od–do wzdłuż motocykla, szerokość w prawo i wysokość
KROCIEC_WYDECHU = (16.0, 221.0, 100.0)          # y, h i jak daleko do przodu sięga
# Skrzynia korbowa z boku.
KARTER = ((703, 441), (819, 397), (842, 362), (848, 300), (836, 244), (800, 204), (742, 186), (650, 186), (606, 204), (594, 300), (622, 408))
# Jajowata pokrywa napędu po lewej: sprzęgło, łańcuch i koniec wału pod jednym odlewem.
POKRYWA_NAPEDU = ((776, 300), (768, 330), (735, 368), (670, 405), (600, 430), (530, 440), (470, 431), (415, 401), (372, 350), (351, 295), (358, 248), (398, 217),
                  (470, 208), (560, 207), (650, 207), (720, 224), (763, 262))
POKRYWA_NAPEDU_Y = (108.0, 118.0)               # płaskie lico i wierzch dekla, w lewo od osi motocykla
DEKIEL_SPRZEGLA = ((491.0, 297.0), 64.0)
AKUMULATOR = (458.0, 556.0, 585.0)              # od–do wzdłuż motocykla i wierzch
SKRZYNKA = (352.0, 446.0, 432.0, 542.0)         # skrzynka za akumulatorem: x od–do, z od–do
ISKROWNIK = ((616.0, 472.0), 46.0)
OGON_BLOTNIKA = ((-416.0, 277.0), (-346.0, 326.0))      # zewnętrzny i wewnętrzny koniec błotnika tylnego
# Pokrywa rozrządu po prawej stronie silnika.
POKRYWA = ((612, 452), (706, 456), (764, 402), (834, 306), (822, 226), (740, 194), (650, 206), (632, 300), (596, 402))
# Osłona łańcucha i sprzęgła, między kołem a ramą.
OSLONA = ((-122, 322), (-104, 420), (-52, 468), (30, 482), (110, 470), (352, 408), (430, 368), (430, 252), (344, 232), (40, 226), (-60, 240))
WYDECH = ((880, 462), (938, 424), (964, 352), (939, 262), (866, 205), (661, 194), (470, 194), (382, 197))
# Zarys tłumika: (odległość od początku, promień).
TLUMIK = ((0, 25), (70, 30), (170, 43), (290, 54), (400, 54), (490, 42), (560, 28), (619, 22))
# Kierownica z przodu: (y, z); leży w jednej płaszczyźnie pochylonej o 45° do tyłu.
KIEROWNICA = ((0, 912), (78, 912), (190, 983), (280, 1001), (390, 1022))
# Nakładki kolanowe: środek (x, z), półosie i pochylenie w stopniach.
NAKLADKA = ((726, 755), (94, 46), 17.0)
TABLICA = (59.0, 97.0, 76.0)       # kąty na błotniku przednim i wysokość tablicy


def tabela():
    """Wiersze do dokumentacji: (nazwa, wartość, źródło, opis)."""
    zrodla = {'K': 'dane fabryczne', 'Z': 'zdjęcie', 'P': 'przyjęte'}
    wiersze = [(n, f'x {p[0]:.0f}, z {p[1]:.0f}', zrodla[s], o) for n, (p, s, o) in PUNKTY.items()]
    return wiersze + [(n, str(w), zrodla[s], o) for n, (w, s, o) in MIARY.items()]
