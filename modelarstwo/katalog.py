"""Katalog modeli, drukarek i wymiarów koncepcyjnych.

Wszystkie wymiary w milimetrach. Modele ogólne mają wymiary koncepcyjne – nie są
dokumentacją żadnego producenta ani typu. Modele wierne (WIERNE) odtwarzają konkretną
konstrukcję: ich wymiary wynikają z karty oryginału i skali.
"""
from .wierne.karty import KARTY as WIERNE, wymiary_w_skali
from .jezyk import T

# Klucz: nazwa wyświetlana
# Wartość: (kategoria, typ_generatora, dlugosc, szerokosc, wysokosc)
MODELE = {
    # --- Samoloty (priorytet) ---
    'Samolot górnopłat':     ('Samoloty', 'samolot',      220, 320, 75),
    'Samolot dolnopłat':     ('Samoloty', 'dolnoplat',    240, 340, 75),
    'Szybowiec':             ('Samoloty', 'szybowiec',    250, 480, 60),
    'Samolot akrobacyjny':   ('Samoloty', 'akrobacyjny',  200, 280, 78),
    'Dwupłat':               ('Samoloty', 'dwuplat',      220, 260, 85),
    'Samolot dwusilnikowy':  ('Samoloty', 'dwusilnikowy', 260, 380, 88),
    'Delta':                 ('Samoloty', 'delta',        240, 220, 82),
    'Motolotnia':            ('Samoloty', 'motolotnia',   280, 420, 90),

    # --- Samochody (priorytet) ---
    'Samochód klasyczny':    ('Samochody', 'auto',        180, 75, 65),
    'Samochód terenowy':     ('Samochody', 'terenowy',    210, 95, 95),
    'Ciężarówka':            ('Samochody', 'ciezarowka',  260, 90, 100),
    'Samochód sportowy':     ('Samochody', 'sportowy',    200, 85, 55),

    # --- Pozostałe kategorie ---
    'Wagon dwuosiowy':       ('Kolej', 'wagon',           115, 34, 42),
    'Holownik':              ('Statki', 'statek',         250, 100, 100),
    'Motocykl klasyczny':    ('Motocykle', 'motocykl',    140, 35, 75),
    'Rower klasyczny':       ('Rowery', 'rower',          140, 30, 80),
    'Rakieta wystawowa':     ('Rakiety', 'rakieta',       220, 45, 45),
    'Satelita modułowy':     ('Satelity', 'satelita',     100, 180, 60),
    'Ciągnik rolniczy':      ('Rolnictwo', 'ciagnik',     170, 85, 100),
    'Ładowarka':             ('Budownictwo', 'ladowarka', 200, 85, 95),
}

# Modele wierne stoją w katalogu w swojej skali domyślnej; proporcji nie da się zmienić.
MODELE.update({n: (k.kategoria, k.typ, *wymiary_w_skali(n, k.skala)) for n, k in WIERNE.items()})

KATEGORIE = sorted({k[0] for k in MODELE.values()})

# Modele z gniazdami, osiami i kolejnością montażu sprawdzoną cyfrowo.
# Pozostałe są szkicami: dają się złożyć, ale kształt tylko sygnalizuje kategorię.
OPRACOWANE = (
    'Samolot górnopłat', 'Samolot dolnopłat', 'Samolot akrobacyjny', 'Szybowiec',
    'Dwupłat', 'Samolot dwusilnikowy', 'Delta',
    'Samochód klasyczny', 'Samochód terenowy', 'Samochód sportowy', 'Ciężarówka',
    # Każdy model wierny powstał z tabeli wymiarów oryginału i był porównany ze zdjęciem.
    *WIERNE,
)

# Modele z odmianą do lotu i jej domyślna rozpiętość w mm. Dwupłat i samolot
# dwusilnikowy są tylko wystawowe: ich dźwigarów i okablowania nikt jeszcze nie opracował.
LATAJACE = {'Samolot górnopłat': 960, 'Samolot dolnopłat': 960, 'Samolot akrobacyjny': 900,
            'Szybowiec': 1600, 'Delta': 800}
OPIS_LATAJACY = (T('Odmiana do lotu: ruchome stery, dźwigar z rury węglowej, miejsce na silnik, serwa i akumulator. '
                 'Startuje z ręki i ląduje na brzuchu.'))


def wymiary_domyslne(model, latajacy=False):
    """(długość, szerokość, wysokość) z katalogu, w odmianie latającej powiększone w proporcji."""
    l, b, h = MODELE[model][2:]
    skala = LATAJACE[model] / b if latajacy else 1.0
    return tuple(round(x * skala, 1) for x in (l, b, h))


OPISY = {
    'Samolot górnopłat': T('Lekki samolot z zamkniętą kabiną, stałym podwoziem i obracającym się śmigłem.'),
    'Samolot dolnopłat': T('Dwumiejscowy samolot sportowy z osłoną kabiny do druku z przezroczystego filamentu.'),
    'Samolot akrobacyjny': T('Krótki samolot ze skrzydłem o symetrycznym profilu pośrodku kadłuba.'),
    'Szybowiec': T('Smukły szybowiec na podstawce, z długimi skrzydłami na wspólnym pręcie.'),
    'Dwupłat': T('Dwa płaty na czterech wspornikach, otwarta kabina i podwozie z tylnym podparciem.'),
    'Samolot dwusilnikowy': T('Górnopłat z dwiema gondolami nasuwanymi na skrzydła i dwoma obracającymi się śmigłami.'),
    'Delta': T('Bezogonowiec o trójkątnym skrzydle z prostą krawędzią spływu.'),
    'Motolotnia': T('Szkic: na razie pożycza układ górnopłata, prawdziwa motolotnia dopiero powstanie.'),
    'Samochód klasyczny': T('Sedan z lat osiemdziesiątych: skręcane nadwozie, obracające się koła na metalowych osiach.'),
    'Samochód terenowy': T('Wysoki samochód terenowy z dużymi kołami.'),
    'Samochód sportowy': T('Niskie coupé ze ściętym tyłem.'),
    'Ciężarówka': T('Kabina i skrzynia ładunkowa na wspólnej ramie.'),
    'Wagon dwuosiowy': T('Szkic wagonu osobowego na dwóch osiach, bez obrzeży kół i sprzęgów.'),
    'Holownik': T('Szkic kadłuba z płaskim pokładem i nadbudówką na kołki.'),
    'Motocykl klasyczny': T('Szkic ramy z silnikiem i kołami na osiach.'),
    'Rower klasyczny': T('Szkic ramy z rur i kół ze szprychami.'),
    'Rakieta wystawowa': T('Szkic korpusu ze statecznikami i osłoną ładunku.'),
    'Satelita modułowy': T('Szkic korpusu z antenami i panelami wsuwanymi w szczeliny.'),
    'Ciągnik rolniczy': T('Szkic: kabina i maska, koła jeszcze jednakowe z przodu i z tyłu.'),
    'Ładowarka': T('Szkic kabiny i silnika, bez wysięgnika i łyżki.'),
}

OPISY.update({n: f'{k.opis} {k.producent}, {k.lata}.' for n, k in WIERNE.items()})

# Pola robocze drukarek – wartości nominalne, do weryfikacji z własnym urządzeniem.
DRUKARKI = {
    'A1 mini':              (180, 180, 180),
    'A1 / P1S / X1C':       (256, 256, 256),
    'H2D – jedna dysza':    (325, 320, 325),
    'H2D – dwie dysze':     (300, 320, 325),
    'Prusa MK4S':           (250, 210, 220),
    'Ender-3 V3':           (220, 220, 250),
    'K1 Max':               (300, 300, 300),
    'K2 Plus':              (350, 350, 350),
    'Voron 2.4 350':        (350, 350, 330),
    'Własna':               None,
}

MARGINES_DOMYSLNY = 5.0
LUZ_MONTAZOWY_DOMYSLNY = 0.2
LUZ_PROMIENIOWY_DOMYSLNY = 0.15
