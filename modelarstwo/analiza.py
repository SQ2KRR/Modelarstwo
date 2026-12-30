"""Masa, wyważenie i własności lotne gotowego zestawu.

Bryły podają tu tylko objętość, pole i środek; wszystkie wzory są w fizyka.py.
Wynik to zwykłe dane, więc zapisuje się w dokumencie i trafia do okna i instrukcji.
"""
from dataclasses import asdict

from . import fizyka, latwosc
from .fizyka import Wynik, ZRODLA
from .granice import objetosc
from .raport import masa_czesci, udzial_scianek

__all__ = ['masy_zestawu', 'policz', 'wyniki', 'dopuszczalna_odchylka', 'ZAPAS_KLEJU']

# Klej, taśma, popychacze i śruby ważą, choć nie mają bryły.
ZAPAS_KLEJU = 0.06


def _srodek_powierzchni(bryla):
    return sum(f.Area * f.CenterOfMass.x for f in bryla.Faces) / bryla.Area


def _masa_i_srodek(czesc):
    """Masa i położenie jej środka wzdłuż modelu.

    Skorupa z jednej ścianki waży tam, gdzie ma powierzchnię, a nie tam, gdzie objętość:
    pełny ogon kadłuba ma dużo objętości i mało plastiku. Środek objętości przesuwał
    wynik o kilka milimetrów i zmieniał się po pocięciu kadłuba na segmenty.
    """
    bryla = max(czesc.ksztalt.Solids, key=lambda s: s.Area)
    v, pole = objetosc(czesc.ksztalt), czesc.ksztalt.Area
    scianki = udzial_scianek(v, pole, czesc.druk)
    x = scianki * _srodek_powierzchni(bryla) + (1 - scianki) * bryla.CenterOfMass.x
    return masa_czesci(v, pole, czesc.druk), x


def masy_zestawu(zestaw):
    """[(masa w g, x środka)] części drukowanych i kupowanych, które mają bryłę."""
    drukowane = [_masa_i_srodek(c) for c in zestaw.czesci]
    kupne = [(k.masa_g * k.ilosc, k.ksztalt.Solids[0].CenterOfMass.x if k.ksztalt else k.x_masy)
             for k in zestaw.kupne if k.masa_g and (k.ksztalt or k.x_masy is not None)]
    masa, x = fizyka.srodek_masy(drukowane)
    return [*drukowane, *kupne, (ZAPAS_KLEJU * masa, x)]


def _wlasnosci(w, masa, x, rura, naped):
    """Lista Wynik: to, co decyduje, czy model poleci i czy da się nim sterować."""
    S, c = w.pole_platow, w.cieciwa_srednia
    v = fizyka.predkosc_minimalna(masa, S)
    lista = [
        Wynik('Masa do lotu', masa, 'g', (None, None), 'suma części, wyposażenia i 6% na klej', 'szacunek', 0),
        Wynik('Obciążenie powierzchni', masa / (S / 1e4), 'g/dm²', (None, 65), 'm / S', 'praktyka modelarska', 0),
        Wynik('Prędkość minimalna', 3.6 * v, 'km/h', (None, 40), 'v = √(2·m·g / (ρ·S·Cz max))', ZRODLA['NACA'], 0),
        Wynik('Liczba Reynoldsa przy v min', fizyka.liczba_reynoldsa(v, c) / 1000, 'tys.', (60, None), 'Re = v·c / ν',
              'poniżej około 60 tys. zwykłe profile tracą nośność', 0),
        Wynik('Zapas stateczności', 100 * (w.x_neutralny - x) / c, '% cięciwy', (5, 15),
              '(punkt neutralny − środek masy) / cięciwa', ZRODLA['MIT'], 0)]
    if w.poziomy:
        lista.append(Wynik('Objętość statecznika poziomego', w.vh, '', (0.30, 0.60), 'Vh = Sh·lh / (S·c)', ZRODLA['MIT'], 2))
    lista += [
        Wynik('Objętość statecznika pionowego', w.vv, '', (0.02, 0.05), 'Vv = Sv·lv / (S·b)',
              ZRODLA['MIT'], 3),
        Wynik('Naprężenie rury przy 5 g', fizyka.naprezenie_rury(masa, w.b, rura), 'MPa',
              (None, fizyka.WYTRZYMALOSC / fizyka.ZAPAS), 'σ = 32·M·D / (π·(D⁴ − d⁴)), M = n·m·g·b / (3π)', ZRODLA['belka'], 0),
        Wynik('Ciąg do ciężaru', naped.ciag_g / masa, '', (0.5, None), 'ciąg statyczny / masa', 'karty silników; praktyka modelarska', 2),
        Wynik('Moc na masę', naped.moc_w / (masa / 1000), 'W/kg', (88, None), 'P / m', ZRODLA['waty'], 0)]
    return lista


def dopuszczalna_odchylka(w):
    """O ile mm środek masy może się różnić od docelowego: 2% cięciwy to dokładność wyważania na palcach."""
    return 0.02 * w.cieciwa_srednia


def _dociazenie(w, k, masa, x):
    """(gramy, x) ciężarka, gdy samo przesuwanie akumulatora nie wystarcza."""
    if abs(x - w.x_docelowy) <= dopuszczalna_odchylka(w):
        return 0.0, 0.0
    x_b = k.x0 if x > w.x_docelowy else 0.95 * w.l
    return fizyka.balast(masa, x, w.x_docelowy, x_b), x_b


def policz(w, k, zestaw, naped, rura, akumulator, wznios_stopnie=0.0, gornoplat=False):
    """Obliczenia lotu jako słownik gotowy do zapisania w dokumencie."""
    masy = masy_zestawu(zestaw)
    masa, x = fizyka.srodek_masy(masy)
    ciezarek, x_ciezarka = _dociazenie(w, k, masa, x)
    if ciezarek:
        masa, x = fizyka.srodek_masy([*masy, (ciezarek, x_ciezarka)])
    lista = _wlasnosci(w, masa, x, rura, naped)
    q = {p.nazwa: p.wartosc for p in lista}
    ocena = latwosc.ocen(masa, w.pole_platow, q['Prędkość minimalna'], q['Zapas stateczności'], q['Ciąg do ciężaru'],
                         q.get('Objętość statecznika poziomego', 0.0), q['Objętość statecznika pionowego'],
                         wznios_stopnie=wznios_stopnie, gornoplat=gornoplat)
    uwagi = [f'{q.nazwa}: {q.wartosc:.{q.miejsca}f} {q.jednostka} – poza zalecanym zakresem.'.replace('.', ',', 1)
             if q.miejsca else f'{q.nazwa}: {q.wartosc:.0f} {q.jednostka} – poza zalecanym zakresem.'
             for q in lista if not q.w_normie]
    if any(not q.w_normie for q in lista):
        uwagi.append('Model nie spełnia wszystkich wstępnych kryteriów obliczeniowych. Nie przystępuj do oblotu; zmniejsz masę, dobierz napęd lub popraw geometrię i ponownie zweryfikuj konstrukcję.')
    if ciezarek:
        gdzie = 'w nosie' if x_ciezarka < w.x_docelowy else 'w ogonie'
        uwagi.append(f'Samo przesuwanie akumulatora nie wystarczy: dodaj około {ciezarek:.0f} g ciężarka {gdzie}.')
    return {
        'wyniki': [asdict(q) for q in lista],
        'srodek_mm': w.x_docelowy, 'srodek_od_natarcia_mm': w.x_docelowy - w.plat.natarcie(w.polszerokosc + 25),
        'srodek_policzony_mm': x, 'neutralny_mm': w.x_neutralny,
        'akumulator_mm': akumulator.x - k.x_lica, 'masa_g': masa,
        'ciezarek_g': ciezarek, 'delta': not w.typ.vh, 'uwagi': uwagi,
        'pole_dm2': w.pole_platow / 1e4, 'rozpietosc_mm': w.b, 'latwosc': ocena,
        'wznios_stopnie': wznios_stopnie, 'gornoplat': gornoplat}


def wyniki(lot):
    """Lista Wynik odtworzona z danych zapisanych w dokumencie."""
    return [Wynik(**{**q, 'zakres': tuple(q['zakres'])}) for q in lot['wyniki']]
