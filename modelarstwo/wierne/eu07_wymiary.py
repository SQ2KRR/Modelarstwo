"""Tabela wymiarów oryginału lokomotywy EU07 (Pafawag 4E) w milimetrach. Nie wymaga FreeCAD.

Układ: x od lica przednich zderzaków do tyłu, y od osi lokomotywy, z od główki szyny; pudło jest
symetryczne względem środka długości. Wymiary główne są z kart i publikacji. Podział boku na okna,
żaluzje i drzwi zdjęto ze zdjęcia z boku („Stiopa-EU07-173.jpg”, Wikimedia Commons) odwzorowaniem
rzutowym opartym na symetrii drzwi. Wysokości i zwężenie kabin są ze zdjęcia skośnego
„EU07-305 (38404663354).jpg”, dla którego wyznaczono położenie aparatu; dokładność to około 5 cm.
"""
KATALOG = {'długość': 15915.0, 'szerokość': 3038.0, 'wysokość': 4343.0, 'baza wózka': 3050.0, 'koło': 1250.0}
DLUGOSC, SRODEK, ZDERZAK = 15915.0, 7957.5, 620.0
CZOPY = (SRODEK - 4250.0, SRODEK + 4250.0)

SPOD_PUDLA, PODLOGA = 1390.0, 1560.0        # szary pas u dołu pudła należy do ostoi
ZALOM, OKAP, DACH = 2620.0, 3440.0, 3990.0
# Połowa obrysu pudła z góry od czoła (x od czoła, y): płaski środek, skośne pola i zwężenie kabiny.
OBRYS = ((0.0, 430.0), (110.0, 1312.0), (1420.0, 1519.0))
COFNIECIE = ((PODLOGA, 0.0), (ZALOM, 60.0), (OKAP, 230.0))      # wysokość → o ile cofa się czoło
ZWEZENIE = ((PODLOGA, 0.0), (ZALOM, 45.0), (OKAP, 170.0))       # wysokość → o ile zbliżają się do osi naroża czoła

# Bok pudła: x od czoła przedniej kabiny.
OKNO_KABINY = ((400.0, 2700.0), (1090.0, 2700.0), (1090.0, 3340.0), (530.0, 3340.0))
DRZWI = (1473.0, 2041.0, 1600.0, 3390.0)
OKNO_DRZWI = (1617.0, 1922.0, 2690.0, 3330.0)
OWALE = ((2646.0, 3073.0), (5591.0, 5993.0), (10113.0, 10437.0))
KRATKI = ((3595.0, 5108.0), (6639.0, 8005.0), (8281.0, 9580.0), (10774.0, 12160.0))
OWALE_Z, KRATKI_Z = (2640.0, 3340.0), (2640.0, 3330.0)
PASY = (1870.0, 2630.0)                     # ciemny pas; w modelu osobny pierścień pudła
UCHWYTY = ((1432.0, 2082.0), 1600.0, 3250.0)

# Czoło: obrysy szyb (y, z) i lampy.
SZYBA_SRODKOWA = ((-230.0, 2730.0), (230.0, 2730.0), (230.0, 3300.0), (-230.0, 3300.0))
SZYBA_BOCZNA = ((330.0, 2730.0), (1160.0, 2730.0), (1030.0, 3300.0), (330.0, 3300.0))
LAMPA = (400.0, 890.0, 1850.0)              # średnica, odległość od osi, wysokość
LAMPA_GORNA = (430.0, 3730.0)

# Dach: łagodna kopuła nad kabinami (x od czoła, wysokość ponad okapem) i to, co na nim stoi.
KOPULA = ((180.0, 25.0), (340.0, 150.0), (620.0, 300.0), (980.0, 430.0), (1420.0, 520.0), (1900.0, 550.0))
GARB = (420.0, 1330.0, 430.0, 4080.0)
WYWIETRZNIKI = ((6600.0, 7950.0), (8150.0, 9450.0))
WYWIETRZNIK = (480.0, 4260.0)               # półszerokość i wierzch
PANTOGRAFY = (3250.0, 11425.0)
IZOLATORY = (900.0, 600.0, 4100.0)          # odstęp od środka pantografu wzdłuż i w poprzek, wierzch
KOLANA, PALAK = 1900.0, 975.0               # zasięg złożonych ramion i półdługość ślizgacza

SKRZYNIE = ((6980.0, 8950.0, 1400.0, 790.0),)
ODGARNIACZ = ((0.0, 900.0), (1180.0, 900.0), (1230.0, 620.0), (1130.0, 190.0), (0.0, 190.0))
