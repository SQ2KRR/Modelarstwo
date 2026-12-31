"""Tabela wymiarów oryginału parowozu Ol49 z tendrem 25D49 w milimetrach. Nie wymaga FreeCAD.

Układ: x od lica przednich zderzaków do tyłu, y od osi parowozu, z od główki szyny.
Wymiary główne są z publikacji (źródła w karcie). Zarys boczny zdjęto ze zdjęcia z boku z Wikimedia
Commons („Ol49 PKP 2-6-2 August 1976.jpg”): podziałkę daje odległość skrajnych osi 10 250 mm,
a oś kotła, budkę i odchylnice poprawiono na oddalenie od aparatu (przyjęte 25 m). Rozstaw osi
wiązanych i tendra wyszedł ze zdjęcia taki sam jak w publikacjach, z dokładnością do 3 cm.
Szerokości, odchylnice i barwy są ze zdjęcia muzealnego „Ol49-21 Warsaw.jpg”, w przybliżeniu.
"""
KATALOG = {'długość': 20675.0, 'szerokość': 3000.0, 'wysokość': 4548.0, 'długość parowozu': 12840.0, 'osie skrajne': 10250.0,
           'osie wiązane': 4000.0, 'koło wiązane': 1750.0, 'koło toczne': 850.0, 'skok tłoka': 630.0, 'osie tendra': (5700.0, 5280.0)}

OSIE_TOCZNE, OSIE_WIAZANE = (1750.0, 12000.0), (4400.0, 6400.0, 8400.0)
POMOST, GRUBOSC_POMOSTU, SZER_POMOSTU = 2375.0, 80.0, 1450.0
# Pochyły przód pomostu od podestu nad czołownicą.
FARTUCH = ((1130.0, 1300.0), (1610.0, 2375.0))
CZOLOWNICA = (820.0, 850.0, 1300.0, 1450.0)         # koniec belki x, spód, wierzch, półszerokość
ODGARNIACZ = ((560, 900), (1130, 900), (1130, 560), (1180, 330), (1080, 150), (480, 150), (420, 330), (560, 560))

OS_KOTLA, R_KOTLA = 3150.0, 900.0
DYMNICA, DRZWI_DYMNICY = (1500.0, 4350.0), (1420.0, 850.0)
KOCIOL = (4350.0, 10200.0, 10775.0, 790.0)          # od, początek zwężenia, budka, promień przy budce
STOJAK = (8600.0, 940.0, 2960.0)                    # od, półszerokość, wierzch poszerzenia nad paleniskiem
OBRECZE = (5100.0, 6300.0, 7500.0, 8600.0)
KOMIN = (2880.0, 290.0, 4500.0)
RURA_PAROWA = (2880.0, 1010.0, 170.0, 3350.0)       # x, odległość od osi, promień, wierzch
ZBIERALNIK = (4480.0, 7330.0, 430.0, 4457.0)        # wspólna osłona zbieralnika i piasecznicy
ZAWOR = (8630.0, 75.0, 4400.0)
PORECZ_KOTLA = (3646.0, 1750.0, 10150.0)

# Odchylnica dymu: zarys boczny blachy nad linią zagięcia; niżej poziomy pas dochodzi do dymnicy.
ZAGIECIE = ((1540.0, 3735.0), (4240.0, 3950.0))
ODCHYLNICA = ((1540.0, 3735.0), (1435.0, 4180.0), (1480.0, 4430.0), (1690.0, 4548.0), (3800.0, 4510.0), (4040.0, 4400.0), (4330.0, 4030.0), (4240.0, 3950.0))
ODCHYLNICA_Y = (1230.0, 0.30)                       # odległość zagięcia od osi i pochylenie do środka

CYLINDER = (2410.0, 3370.0)
CYLINDER_PRZEKROJ = ((900.0, 630.0), (1230.0, 630.0), (1480.0, 880.0), (1480.0, 2290.0))
OS_CYLINDRA = 947.0
WIESZAK = (3390.0, 5450.0, 1680.0, 1960.0, 1290.0)  # belka stawidła pod pomostem: x od, do, z od, do, odległość od osi
POPIELNIK = (9370.0, 11230.0, 1000.0, 700.0)

BUDKA = (10775.0, 13358.0)
BUDKA_SPOD, BUDKA_PARAPET, BUDKA_OKAP, BUDKA_DACH = 1909.0, 3050.0, 3886.0, 4480.0
BUDKA_Y = (1500.0, 1430.0)                          # półszerokość do parapetu i przy okapie
OKNA_BUDKI = ((10998.0, 11636.0), (11875.0, 12513.0), (12768.0, 13230.0))
OKNA_BUDKI_Z = (3137.0, 3780.0)
OKNO_CZOLOWE = ((990.0, 2950.0), (1370.0, 2950.0), (1330.0, 3650.0), (890.0, 3700.0))
OKNO_TYLNE = ((250.0, 3100.0), (1250.0, 3100.0), (1250.0, 3700.0), (250.0, 3800.0))
DACH_BUDKI = (10730.0, 13560.0)

REFLEKTOR = (420.0, 1640.0, 720.0, 790.0)           # średnica, wysokość osi, odległość od osi, lico

# Tender w układzie własnym: x od tylnej ściany ostoi parowozu (12 840 mm od zderzaków).
TENDER_CZOPY, TENDER_BAZA, TENDER_KOLO, TENDER_POMOST = (2130.0, 5360.0), 2050.0, 1000.0, 1382.0
SKRZYNIA = (924.0, 7060.0, 1450.0, 2853.0)          # x od, do, półszerokość, wierzch części dolnej
NADSTAWKA = (1330.0, 4293.0)
ZASOBNIK = (1150.0, 5000.0, 1200.0, 3300.0)         # wnęka na węgiel: x od, do, półszerokość, dno
WLEW = (6000.0, 330.0, 4400.0)
