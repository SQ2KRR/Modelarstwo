"""Dobór wielkości modelu latającego do posiadanego wyposażenia. Nie zależy od FreeCAD.

Drukowana skorupa jest ciężka, więc mały model z dużym akumulatorem lata szybko i trudno.
Zamiast zgadywać, szukamy najmniejszej rozpiętości, przy której masa do wielkości,
prędkość minimalna i zapas ciągu są takie jak w modelu szkolnym (progi w latwosc.py).

Masy i środki grup części pochodzą z brył zbudowanych w FreeCAD dla wymiarów wzorcowych
(wersja 3.0). Test porównuje przewidywanie z prawdziwą budową, żeby wzorce nie rozjechały
się z generatorem. Wyważenie liczymy tymi samymi klasami układu, których używa budowa.
"""
from dataclasses import dataclass

from . import fizyka, latwosc
from .katalog import LATAJACE, MODELE, wymiary_domyslne
from .raport import gestosc_materialu
from .jezyk import T, jezyk

__all__ = ['Wzorzec', 'Przewidywanie', 'WZORCE', 'SZKOLNE', 'MATERIALY', 'wzorzec', 'przewiduj', 'dobierz', 'opisz']

KROK = 20.0                     # mm rozpiętości
ZAKRES = (0.6, 2.6)             # względem rozpiętości wzorcowej
NAJWIECEJ_PROB = 16             # sprawdzeń wyważenia w jednym doborze; każde trwa około pół sekundy
# Materiały, przy których zmierzono wzorce: kadłub, skrzydła, usterzenie, mocowania.
MATERIALY = ('LW-PLA', 'LW-PLA', 'LW-PLA', 'PETG')
_GRUPY = ('kadlub', 'skrzydla', 'ogon', 'mocowania')


@dataclass(frozen=True)
class Wzorzec:
    """Model zbudowany w wymiarach wzorcowych; grupy jako (masa w g, środek / długość)."""
    wymiary: tuple              # długość, rozpiętość, wysokość
    pole_dm2: float
    grupy: tuple                # kadłub, skrzydła, usterzenie, mocowania – w materiałach MATERIALY
    inne: tuple                 # rury, popychacze, magnesy i klej
    serwa: tuple                # środki serw / długość
    wykladnik: float            # masa konstrukcji ~ skala^wykładnik
    klucz_napedu: str = ''      # napęd używany, gdy użytkownik zostawił dobór automatyczny
    natarcie: float = 0.0       # położenie skrzydła szkolnego w % długości
    zakres: tuple = ZAKRES      # dopuszczalna skala względem wymiarów wzorcowych


@dataclass(frozen=True)
class Przewidywanie:
    wymiary: tuple
    masa_g: float               # razem z ciężarkiem
    wcl: float                  # kg/m³
    v_kmh: float
    ciag: float                 # ciąg / ciężar
    naped_klucz: str
    miesci_sie: bool
    latwy: bool                 # masa, prędkość i ciąg w progach modelu szkolnego
    ciezarek_g: float = 0.0     # dodatni – w nosie, ujemny – w ogonie

    @property
    def rozpietosc(self):
        return self.wymiary[1]


# Skorupa rośnie nieco szybciej niż pole (grubsze rury, dłuższe popychacze): pomiar 2,1–2,3.
_SKORUPA = 2.25
# Szkolny ma stałą grubość poszycia i sporo części, które nie rosną: pomiar 1,5.
# Jego zakres skali wynika z granic prototypu w uklad_szkolny.py (długość 500–850, rozpiętość 700–1200 mm).
_SZKOLNY = 1.5
SZKOLNE = {'szkolny': (600.0, 860.0, 170.0), 'szkolny_pelny': (600.0, 950.0, 190.0)}


def _skorupa(model, pole, grupy, inne, serwa):
    return Wzorzec(wymiary_domyslne(model, True), pole, grupy, inne, serwa, _SKORUPA)


WZORCE = {
    ('Samolot górnopłat', 'skorupa'): _skorupa(
        'Samolot górnopłat', 15.26, ((153.8, 0.423), (161.5, 0.391), (33.8, 0.932), (17.7, 0.106)), (56.3, 0.484),
        (0.369, 0.369, 0.579, 0.630)),
    ('Samolot dolnopłat', 'skorupa'): _skorupa(
        'Samolot dolnopłat', 14.37, ((134.8, 0.419), (150.5, 0.375), (29.5, 0.939), (19.4, 0.095)), (54.3, 0.486),
        (0.353, 0.353, 0.577, 0.627)),
    ('Samolot akrobacyjny', 'skorupa'): _skorupa(
        'Samolot akrobacyjny', 13.40, ((157.7, 0.422), (140.2, 0.388), (30.3, 0.937), (32.2, 0.062)), (53.6, 0.482),
        (0.364, 0.364, 0.605, 0.658)),
    ('Szybowiec', 'skorupa'): _skorupa(
        'Szybowiec', 18.88, ((121.4, 0.378), (186.3, 0.369), (30.8, 0.943), (18.3, 0.126)), (81.6, 0.444),
        (0.356, 0.356, 0.513, 0.553)),
    ('Delta', 'skorupa'): _skorupa(
        'Delta', 27.42, ((286.3, 0.491), (366.9, 0.692), (25.5, 0.861), (29.0, 0.047)), (69.0, 0.611), (0.703, 0.703)),
    ('Samolot górnopłat', 'szkolny'): Wzorzec(
        SZKOLNE['szkolny'], 14.45, ((43.6, 0.348), (116.9, 0.464), (32.1, 0.887), (41.3, 0.464)), (97.1, 0.483),
        (0.380, 0.380), _SZKOLNY, 'mt2204_3s', 33.0, (0.84, 1.39)),
    ('Samolot górnopłat', 'szkolny_pelny'): Wzorzec(
        SZKOLNE['szkolny_pelny'], 15.96, ((46.9, 0.349), (131.9, 0.476), (37.1, 0.884), (61.1, 0.464)), (115.9, 0.489),
        (0.474, 0.474, 0.390, 0.390), _SZKOLNY, 'mt2204_3s', 34.0, (0.84, 1.26)),
}
assert {m for m, _ in WZORCE} == set(LATAJACE)


def wzorzec(model, konstrukcja='skorupa'):
    """Wzorzec konstrukcji; odmiany skrzydła skorupowego (kanały, hybryda) liczymy jak skorupę."""
    klucz = (model, konstrukcja if konstrukcja in SZKOLNE else 'skorupa')
    if klucz not in WZORCE:
        raise ValueError(T("{0} nie ma odmiany latającej, więc nie da się dobrać jego wielkości.").format(model))
    return WZORCE[klucz]


def _konstrukcja(wz, skala, dlugosc, materialy, serwo):
    """[(masa, x)] wydruków, rur, kleju i serw modelu w danej skali."""
    wzrost = skala ** wz.wykladnik
    masy = [(m * wzrost * gestosc_materialu(nowy) / gestosc_materialu(stary), x * dlugosc)
            for (m, x), nowy, stary in zip(wz.grupy, materialy, MATERIALY)]
    return [*masy, (wz.inne[0] * wzrost, wz.inne[1] * dlugosc), *((serwo.masa_g, x * dlugosc) for x in wz.serwa)]


def _niedobor(wcl, v, ciag):
    """Najgorsze kryterium względem progu modelu szkolnego; do 1 – model łatwy."""
    return max(wcl / latwosc.WCL_SZKOLNY, v / latwosc.V_LATWA, latwosc.CIAG_Z_REKI / ciag)


def _wlasnosci(masa, pole, naped):
    wcl, v = latwosc.obciazenie_szescienne(masa, pole), 3.6 * fizyka.predkosc_minimalna(masa, pole)
    return wcl, v, naped.ciag_g / masa


def _ciezarek(masy, x_docelowe, cieciwa, x_nosa, x_ogona):
    """Ciężarek potrzebny po najlepszym ustawieniu akumulatora: dodatni w nosie, ujemny w ogonie."""
    masa, x = fizyka.srodek_masy(masy)
    if abs(x - x_docelowe) <= 0.02 * cieciwa:
        return 0.0
    if x > x_docelowe:
        return fizyka.balast(masa, x, x_docelowe, x_nosa)
    return -fizyka.balast(masa, x, x_docelowe, x_ogona)


def _wywaz_skorupe(model, wymiary, masy, naped, komplet):
    """Ciężarek modelu skorupowego albo None, gdy wyposażenie nie mieści się w komorze."""
    from .komora import Komora
    from .uklad import Uklad
    try:
        w = Uklad(MODELE[model][1], *wymiary, szczegoly=False, latajacy=True)
    except ValueError:
        return None
    k, dl = Komora(w), naped.silnik.wymiary[2]
    masy = [*masy, (naped.silnik.masa_g, k.x_lica - dl / 2), (naped.masa_smigla_g, k.x_lica - dl - 4)]
    wynik = k.rozmiesc(masy, naped, w.x_docelowy, komplet.odbiornik)
    if wynik is None:
        return None
    wnetrze = zip((naped.akumulator, naped.regulator, komplet.odbiornik), wynik[1])
    masy += [(e.masa_g, m.x) for e, m in wnetrze]
    return _ciezarek(masy, w.x_docelowy, w.cieciwa_srednia, k.x0, 0.95 * w.l)


def _wywaz_szkolny(wz, wymiary, masy, naped, komplet):
    """To samo dla szkolnego: regulator i odbiornik stoją przed serwami, akumulator jeździ przed nimi."""
    from .uklad_szkolny import UkladSzkolny
    aku, reg, rx = naped.akumulator, naped.regulator, komplet.odbiornik
    szer = max(50.0, aku.wymiary[1] + 9, reg.wymiary[1] + 9)
    try:
        w = UkladSzkolny(*wymiary, wz.natarcie, szer, float('inf'))
    except ValueError:
        return None             # poza zakresem wielkości, w którym szkolny jest opracowany
    dl = naped.silnik.wymiary[2]
    x_rx = w.xw + 30 - 20 - rx.wymiary[0] / 2
    x_reg = x_rx - rx.wymiary[0] / 2 - 5 - reg.wymiary[0] / 2
    od, do = 9 + aku.wymiary[0] / 2, x_reg - reg.wymiary[0] / 2 - 5 - aku.wymiary[0] / 2
    if do < od:
        return None
    masy = [*masy, (naped.silnik.masa_g, -3 - dl / 2), (naped.masa_smigla_g, -dl - 10), (reg.masa_g, x_reg), (rx.masa_g, x_rx)]
    m, x = fizyka.srodek_masy(masy)
    x_aku = max(od, min(do, (w.x_docelowy * (m + aku.masa_g) - m * x) / aku.masa_g))
    return _ciezarek([*masy, (aku.masa_g, x_aku)], w.x_docelowy, w.cieciwa_srednia, 8.0, 0.95 * w.l)


def przewiduj(model, konstrukcja, komplet, rozpietosc, wywazenie=True, materialy=MATERIALY):
    """Masa i własności modelu o podanej rozpiętości, bez budowania brył.

    Przy doborze automatycznym bierzemy ten napęd, z którym model wychodzi najłatwiejszy.
    Bez wyważenia wynik jest natychmiastowy, ale nie zawiera ciężarka ani sprawdzenia komory.
    """
    wz = wzorzec(model, konstrukcja)
    skala = rozpietosc / wz.wymiary[1]
    wymiary = tuple(round(x * skala, 1) for x in wz.wymiary)
    masy = _konstrukcja(wz, skala, wymiary[0], materialy, komplet.serwo)
    stale = sum(m for m, _ in masy) + komplet.odbiornik.masa_g
    pole = wz.pole_dm2 * 1e4 * skala ** 2
    kandydaci = ([(wz.klucz_napedu, komplet.naped_o_kluczu(wz.klucz_napedu))]
                 if komplet.naped == 'auto' and wz.klucz_napedu else komplet.kandydaci())
    klucz, naped = min(kandydaci, key=lambda kn: _niedobor(*_wlasnosci(stale + kn[1].masa_g, pole, kn[1])))
    ciezarek = 0.0
    if wywazenie:
        ciezarek = (_wywaz_szkolny(wz, wymiary, masy, naped, komplet) if konstrukcja in SZKOLNE
                    else _wywaz_skorupe(model, wymiary, masy, naped, komplet))
    masa = stale + naped.masa_g + abs(ciezarek or 0.0)
    wcl, v, ciag = _wlasnosci(masa, pole, naped)
    return Przewidywanie(wymiary, masa, wcl, v, ciag, klucz, ciezarek is not None, _niedobor(wcl, v, ciag) <= 1.0,
                         ciezarek or 0.0)


def dobierz(model, konstrukcja, komplet, materialy=MATERIALY):
    """Najmniejszy model, który z tym wyposażeniem lata jak szkolny; gdy takiego nie ma – najbliższy progom."""
    wz = wzorzec(model, konstrukcja)
    od, do = (KROK * round(wz.wymiary[1] * z / KROK) for z in wz.zakres)
    # Wyważanie jest wolne, więc robimy je dopiero dla wielkości, które mają szansę.
    szybkie = [przewiduj(model, konstrukcja, komplet, od + i * KROK, False, materialy)
               for i in range(int((do - od) / KROK) + 1)]
    ocena = lambda p: _niedobor(p.wcl, p.v_kmh, p.ciag)
    kolejnosc = [p for p in szybkie if p.latwy] + sorted((p for p in szybkie if not p.latwy), key=ocena)
    sprawdzone = []
    for p in kolejnosc[:NAJWIECEJ_PROB]:
        pelne = przewiduj(model, konstrukcja, komplet, p.rozpietosc, True, materialy)
        if pelne.miesci_sie and pelne.latwy:
            return pelne
        sprawdzone += [pelne] if pelne.miesci_sie else []
    if not sprawdzone:
        raise ValueError(T('To wyposażenie nie mieści się w kadłubie tego modelu w żadnej rozsądnej wielkości.'))
    return min(sprawdzone, key=ocena)


def opisz(p):
    """Zdanie dla użytkownika o wyniku doboru."""
    dane = (T("rozpiętość {0:.0f} mm, przewidywana masa około {1:.0f} g, {2:.1f} kg/m³, prędkość minimalna {3:.0f} km/h, ciąg {4:.2f} ciężaru").format(p.rozpietosc, p.masa_g, p.wcl, p.v_kmh, p.ciag))
    dane = dane if jezyk() == 'en' else dane.replace('.', ',')
    if abs(p.ciezarek_g) >= 1:
        gdzie = T('w nosie – cięższy akumulator zrobi to samo i wydłuży lot') if p.ciezarek_g > 0 else T('w ogonie')
        dane += T(", w tym około {0:.0f} g ciężarka {1}").format(abs(p.ciezarek_g), gdzie)
    if p.latwy:
        return T("Najmniejszy model, który z tym wyposażeniem lata jak szkolny: {0}.").format(dane)
    return (T("Z tym wyposażeniem model nie osiąga progów modelu szkolnego w żadnej sprawdzonej wielkości. Najbliżej jest: {0}. Wybierz lżejszy akumulator, mocniejszy napęd albo lżejszy materiał.").format(dane))
