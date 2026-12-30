"""Ocena, jak łatwo będzie się latać modelem. Nie zależy od FreeCAD.

Kryteria z analiza.py mówią, czy model w ogóle może polecieć. Tutaj pytanie jest inne:
czy poradzi sobie z nim ktoś, kto dopiero się uczy. O tym decyduje przede wszystkim
masa w stosunku do wielkości, a dopiero potem stateczność i zapas ciągu.
"""
from dataclasses import asdict, dataclass
from .jezyk import T

__all__ = ['Kryterium', 'POZIOMY', 'ZRODLA', 'obciazenie_szescienne', 'ocen', 'kryteria', 'podsumowanie',
           'WCL_SZKOLNY', 'WCL_SPORTOWY', 'V_LATWA', 'V_SREDNIA', 'CIAG_Z_REKI']

POZIOMY = ('trudny', T('średni'), T('łatwy'))         # indeks = najsłabsza ocena cząstkowa

ZRODLA = {
    'WCL': T('Fly RC, Wing Load Calculator: obciążenie sześcienne do 7 – modele szkolne i parkowe, '
           '7–10 – sportowe, powyżej 10 – szybkie i makiety (wartości w oz/ft³ są liczbowo równe kg/m³)'),
    'predkosc': T('progi przyjęte: przy starcie z ręki model trzeba rozpędzić ponad prędkość minimalną'),
    'statecznosc': T('MIT 16.01 Unified Engineering, Lab 11: zapas stateczności 5–15% cięciwy'),
    'wznios': T('praktyka modelarska: modele szkolne mają 3–6° wzniosu na stronę'),
}

WCL_SZKOLNY, WCL_SPORTOWY = 7.0, 10.0           # kg/m³
V_LATWA, V_SREDNIA = 30.0, 40.0                 # km/h
CIAG_Z_REKI = 0.6                               # ciąg / ciężar


@dataclass(frozen=True)
class Kryterium:
    nazwa: str
    wartosc: float
    jednostka: str
    punkty: int                 # 2 – łatwo, 1 – da się, 0 – trudno
    rada: str                   # co zmienić, gdy punktów jest mniej niż 2
    zrodlo: str


def obciazenie_szescienne(masa_g, pole_mm2):
    """Masa / pole^1,5 w kg/m³: w przeciwieństwie do g/dm² nie zależy od wielkości modelu."""
    return masa_g / 1000 / (pole_mm2 / 1e6) ** 1.5


def _stopien(wartosc, dobrze, znosnie, im_mniej=True):
    if im_mniej:
        return 2 if wartosc <= dobrze else 1 if wartosc <= znosnie else 0
    return 2 if wartosc >= dobrze else 1 if wartosc >= znosnie else 0


def _stabilnosc(zapas):
    return 2 if 8 <= zapas <= 15 else 1 if 5 <= zapas <= 20 else 0


def _usterzenie(vh, vv):
    if not vh:
        return 1                # bezogonowiec: lata, ale wyważenie nie wybacza błędów
    # Usterzenie jest liczone dokładnie na docelową objętość, stąd porównanie po zaokrągleniu.
    vh, vv = round(vh, 2), round(vv, 3)
    return 2 if vh >= 0.40 and vv >= 0.03 else 1 if vh >= 0.30 and vv >= 0.02 else 0


def _wznios(stopnie, gornoplat):
    return 2 if stopnie >= 3 else 1 if gornoplat or stopnie > 0 else 0


def kryteria(masa_g, pole_mm2, v_kmh, zapas_procent, ciag_do_ciezaru, vh, vv, wznios_stopnie=0.0, gornoplat=False):
    """Lista ocen cząstkowych, od najważniejszej."""
    wcl = obciazenie_szescienne(masa_g, pole_mm2)
    return [
        Kryterium(T('Masa do wielkości (obciążenie sześcienne)'), wcl, 'kg/m³', _stopien(wcl, WCL_SZKOLNY, WCL_SPORTOWY),
                  T('powiększ model albo wybierz lżejszy akumulator i napęd'), ZRODLA['WCL']),
        Kryterium(T('Prędkość minimalna'), v_kmh, 'km/h', _stopien(v_kmh, V_LATWA, V_SREDNIA),
                  T('powiększ model: większe skrzydło niesie tę samą masę wolniej'), ZRODLA['predkosc']),
        Kryterium(T('Zapas stateczności'), zapas_procent, T('% cięciwy'), _stabilnosc(zapas_procent),
                  T('wyważ model w zaznaczonym miejscu; zapas poniżej 8% daje model nerwowy, powyżej 15% ospały'),
                  ZRODLA['statecznosc']),
        Kryterium(T('Ciąg do ciężaru'), ciag_do_ciezaru, '', _stopien(ciag_do_ciezaru, CIAG_Z_REKI, 0.45, False),
                  T('wybierz mocniejszy napęd albo odchudź model'), T('karty silników; praktyka modelarska')),
        Kryterium(T('Usterzenie'), vh, 'Vh', _usterzenie(vh, vv),
                  T('układ bez statecznika poziomego wymaga dokładnego wyważenia i małych wychyleń'),
                  ZRODLA['statecznosc']),
        Kryterium(T('Wznios skrzydeł'), wznios_stopnie, '°', _wznios(wznios_stopnie, gornoplat),
                  T('bez wzniosu model nie wraca sam do poziomu; do nauki wybierz konstrukcję szkolną'),
                  ZRODLA['wznios']),
    ]


def ocen(*dane, **opcje):
    """Słownik do zapisania w dokumencie: poziom, obciążenie sześcienne i oceny cząstkowe."""
    lista = kryteria(*dane, **opcje)
    return {'poziom': POZIOMY[min(k.punkty for k in lista)], 'wcl': lista[0].wartosc,
            'kryteria': [asdict(k) for k in lista]}


def podsumowanie(latwosc):
    """Jedno zdanie do paska stanu: poziom i to, co go obniża."""
    slabe = [k for k in latwosc['kryteria'] if k['punkty'] < 2]
    if not slabe:
        return T('Łatwość lotu: łatwy – masa, prędkość i stateczność jak w modelu szkolnym.')
    najgorsze = min(slabe, key=lambda k: k['punkty'])
    return (T("Łatwość lotu: {0}. Najsłabszy punkt: {1} – {2}.").format(latwosc["poziom"], najgorsze["nazwa"].lower(), najgorsze["rada"]))
