"""Tabela wymiarów oryginału lokomotywy SM42 (Fablok 6D) w milimetrach. Nie wymaga FreeCAD.

Układ: x od lica zderzaków przy długim przedziale do tyłu, y od osi lokomotywy, z od główki szyny.
Wymiary główne są z publikacji, a zarys boczny zdjęto ze zdjęcia z boku z Wikimedia Commons
(„WarszawaZachodnia SM42 7219 side.jpg”): podziałkę daje ostoja między czołownicami (13 000 mm),
a poprawkę na oddalenie przedziałów i dachu – rozstaw czopów 7500 mm. Szerokości i czoła są
oszacowane ze zdjęć „Kolobrzeg SM42 1.jpg” i „SM42-2651.jpg”. Wysokość pomostu 1400 mm jest przyjęta.
"""
KATALOG = {'długość': 14240.0, 'szerokość': 3170.0, 'wysokość': 4285.0, 'rozstaw czopów': 7500.0, 'baza wózka': 2600.0, 'koło': 1100.0}

POMOST, SZEROKOSC_OSTOI = 1400.0, 3100.0
CZOPY = (3370.0, 10870.0)
# Dolny brzeg podłużnicy: zejścia przy stopniach, niższy środek i drabinka pod drzwiami kabiny.
BELKA = ((620, 600), (1180, 600), (1540, 985), (4200, 985), (4550, 905), (10340, 905), (10340, 690), (10780, 690), (10780, 985),
         (12700, 985), (13060, 600), (13620, 600))
DRABINKA = ((10420, 10700, 1180, 1300), (10420, 10700, 980, 1100), (10420, 10700, 780, 900))
ZBIORNIKI = ((5700, 6200, 1150, 560), (6330, 6950, 1000, 620), (7080, 8500, 1150, 520))
ODGARNIACZ = ((650, 900), (1000, 900), (1000, 560), (1330, 560), (1330, 330), (1200, 150), (620, 150), (480, 330), (480, 560), (650, 560))

# Przedziały maszynowe: x od, x do, półszerokość, wierzch, promień krawędzi.
DLUGI = (1020.0, 8943.0, 1000.0, 3480.0, 230.0)
KROTKI = (10984.0, 13085.0, 1000.0, 3400.0, 230.0)
OBUDOWA_TLUMIKA = (6530.0, 8943.0, 450.0, 4020.0)
KOMIN = (8480.0, 100.0, 4285.0)
WENTYLATOR = (2900.0, 600.0, 3520.0)
GWIZDAWKA = (12050.0, 60.0, 3570.0)

# Pas ostrzegawczy pod dachem i jego strzała na czole.
PAS = (2930.0, 3190.0)
STRZALA = ((830.0, 2930.0), (0.0, 1950.0), (0.0, 2290.0), (560.0, 2930.0))

ZALUZJE_DLUGI = ((1290, 2010), (2380, 3045), (3165, 3840))
DRZWI_DLUGI = (4100, 4465, 4830, 5195, 5560, 5925, 6290)
KRATKI_DLUGI = ((6640, 7405, 1530, 2380), (7570, 7935, 1500, 2860), (8025, 8315, 1500, 2860), (8390, 8680, 1500, 2860))
KRATKI_KROTKI = ((11150, 11460, 2215, 2860), (11570, 11880, 2215, 2860), (12390, 12700, 1555, 2860))

# Kabina: ściany pionowe do parapetu, wyżej pochylone do środka, dach łukowy.
KABINA = (8943.0, 10984.0)
KABINA_DOL, KABINA_GORA, PARAPET, OKAP, DACH = 1525.0, 1430.0, 2950.0, 3700.0, 4080.0
OKNA_BOKU = (((9103, 3010), (10114, 3010), (10114, 3660), (9103, 3660)), ((10230, 3010), (10673, 3010), (10673, 3650), (10230, 3650)))
OKNO_CZOLA = ((1350, 3400), (700, 3530), (700, 3890), (1310, 3690))
OKIENKO_CZOLA = ((1090, 2960), (1390, 2960), (1390, 3260), (1090, 3260))
DRZWI = (10190.0, 10770.0, 1440.0, 3690.0)
KRATKA_KABINY = (9076, 9573, 1900, 2283)
UCHWYTY_DRZWI = (10140.0, 10830.0, 1450.0, 2900.0)
# Dach z daszkiem wysuniętym nad obudowę tłumika; końce ścięte ku okapom.
DACH_Z_BOKU = ((8900, 3500), (8640, 4040), (8640, 4400), (11370, 4400), (11370, 4040), (11010, 3500))

# Poręcze: łamana (x, z), słupki, dolna rura.
PORECZ_DLUGA = (((1357, 2496), (8455, 2496)), (1357, 2803, 4222, 5642, 7062, 8455), 1770.0)
PORECZ_KROTKA = (((11578, 2496), (12850, 2496)), (11578, 12850), 1770.0)
PORECZ_CZOLOWA = (((-1370, 1940), (-1200, 2496), (1200, 2496), (1370, 1940)), (-980, 0, 980), 1770.0)
PORECZ_CZOLOWA_X = 700.0        # od lica zderzaków

REFLEKTOR = (400.0, 1640.0, 1270.0)     # średnica, wysokość osi, odległość od osi lokomotywy
REFLEKTOR_GORNY = (3440.0, 3405.0)    # nad długim i nad krótkim przedziałem
