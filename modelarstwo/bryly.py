"""Bryły elementarne wspólne dla wszystkich modeli. Wymaga FreeCAD."""
import math

import FreeCAD as App
import Part

from .jezyk import T
from .profile import dlugosc_luku

__all__ = ['V', 'pudlo', 'walec', 'plyta', 'klin', 'krzywa', 'obrys', 'scal',
           'wytnij', 'zaokraglij', 'superelipsa', 'elementy_profilu', 'luk_naroza']

V = App.Vector


def pudlo(x, y, z, a, b, c):
    return Part.makeBox(a, b, c, V(x, y, z))


def walec(r, l, x, y, z, k=(0, 1, 0)):
    return Part.makeCylinder(r, l, V(x, y, z), V(*k))


def scal(bryly):
    """Suma brył bez zbędnych krawędzi na wspólnych ścianach."""
    bryly = list(bryly)
    if len(bryly) == 1:
        return bryly[0]
    suma = bryly[0].multiFuse(bryly[1:])
    if not suma.isValid():
        # Suma wszystkiego naraz bywa błędna, choć te same bryły dodawane po kolei się udają.
        suma = bryly[0]
        for b in bryly[1:]:
            suma = suma.fuse(b)
    gladka = suma.removeSplitter()
    return gladka if gladka.isValid() else suma


def krzywa(punkty, parametry=None, zamknieta=False):
    """Gładka krzywa przez punkty – jedna ściana zamiast dziesiątek pasków.

    parametry muszą być te same we wszystkich przekrojach jednej bryły. Inaczej
    jądro scala różne węzły i powierzchnia rośnie z 40 do 900 biegunów, a jej
    objętość wychodzi z błędem kilkunastu procent.
    """
    if parametry is None:
        n = len(punkty) - (0 if zamknieta else 1)
        parametry = [i / n for i in range(n + 1)]
    c = Part.BSplineCurve()
    c.interpolate(Points=punkty, PeriodicFlag=zamknieta, Parameters=parametry)
    return c.toShape()


def obrys(punkty, promienie=0.0):
    """Zamknięty wielokąt z zaokrąglonymi narożami jako drut.

    promienie: jedna liczba albo lista z promieniem dla każdego punktu.
    """
    n = len(punkty)
    if not isinstance(promienie, (list, tuple)):
        promienie = [promienie] * n
    krawedzie, poprzedni = [], None
    luki = [luk_naroza(punkty[i - 1], punkty[i], punkty[(i + 1) % n], promienie[i]) for i in range(n)]
    poprzedni = luki[-1][-1]
    for luk in luki:
        if (luk[0] - poprzedni).Length > 1e-6:
            krawedzie.append(Part.makeLine(poprzedni, luk[0]))
        if len(luk) == 3:
            krawedzie.append(Part.Arc(*luk).toShape())
        poprzedni = luk[-1]
    return Part.Wire(krawedzie)


def luk_naroza(a, p, b, r):
    """Naroże p jako [punkt] albo [początek, środek, koniec] łuku."""
    u, w = (a - p), (b - p)
    du, dw = u.Length, w.Length
    u, w = u * (1 / du), w * (1 / dw)
    kat = math.acos(max(-1.0, min(1.0, u.dot(w))))
    if r <= 1e-6 or kat > math.pi - 1e-3 or kat < 1e-3:
        return [p]
    # Łuk nie może zabrać więcej niż 45% sąsiedniego boku, inaczej zaszedłby na następny.
    t = min(r / math.tan(kat / 2), 0.45 * du, 0.45 * dw)
    r = t * math.tan(kat / 2)
    do_srodka = u + w
    do_srodka = do_srodka * (1 / do_srodka.Length)
    srodek = p + do_srodka * (r / math.sin(kat / 2))
    return [p + u * t, srodek - do_srodka * r, p + w * t]


def plyta(punkty, wektor, promienie=0.0):
    """Płyta: zaokrąglony wielokąt wyciągnięty o wektor."""
    return Part.Face(obrys(punkty, promienie)).extrude(wektor)


def klin(dol, gora):
    """Bryła o prostokątnej podstawie i dachu: ((x0, x1, y, z), (x0, x1, y, z))."""
    druty = []
    for x0, x1, y, z in (dol, gora):
        p = [V(x0, -y, z), V(x1, -y, z), V(x1, y, z), V(x0, y, z)]
        druty.append(Part.makePolygon(p + p[:1]))
    return Part.makeLoft(druty, True, True)


def wytnij(bryla, formy):
    """Wycina formy po kolei i sprawdza każdy wynik.

    Przy wielu formach naraz jądro potrafi bez błędu pominąć część z nich, a przy krawędzi trafiającej
    dokładnie w krawędź oddaje niepoprawną bryłę albo udaje, że forma jej nie dotyka. Wtedy pomaga
    przesunięcie formy o kilka mikrometrów.
    """
    for f in formy:
        if bryla.BoundBox.intersect(f.BoundBox):
            bryla = _wytnij_jedna(bryla, f)
    return bryla


def _wytnij_jedna(bryla, forma):
    nietknieta = None
    for d in (0.0, 0.004, -0.005, 0.011, -0.013):
        try:
            nowa = bryla.cut(forma.translated(V(d, 0, 0.7 * d)) if d else forma)
        except Exception:       # OCC zgłasza różne wyjątki zależnie od wersji
            continue
        if not nowa.isValid() or not 0 < nowa.Volume <= bryla.Volume + 1e-6:
            continue
        if nowa.Volume < bryla.Volume - 1e-4 or not _wchodzi(bryla, forma):
            return nowa
        nietknieta = nietknieta or nowa
    if nietknieta is None:
        raise ValueError(T('Nie udało się wyciąć szczegółu. Zmień długość modelu o milimetr.'))
    return nietknieta


def _wchodzi(bryla, forma):
    """Czy forma ma w bryle co zabrać, sprawdzone punktami, bez działania na bryłach.

    Siatka walca ma wierzchołki tylko na końcach, więc sprawdzamy też punkty bliżej środka formy.
    """
    srodek, wierzcholki = forma.BoundBox.Center, forma.tessellate(0.2)[0]
    co_ktory = max(1, len(wierzcholki) // 24)
    return any(bryla.isInside(srodek + (p - srodek) * u, 1e-4, False)
               for u in (0.97, 0.85, 0.7, 0.55, 0.4, 0.25, 0.1) for p in wierzcholki[::co_ktory])


def zaokraglij(bryla, promien, warunek):
    """Zaokrągla krawędzie spełniające warunek; gdy jądro odmówi, zostawia ostre.

    Zaokrąglenie jest ozdobą, więc jego brak nie może zatrzymać budowy modelu.
    """
    krawedzie = [e for e in bryla.Edges if warunek(e)]
    for r in (promien, promien * 0.6, promien * 0.3):
        if r < 0.2 or not krawedzie:
            break
        try:
            gotowa = bryla.makeFillet(r, krawedzie)
        except Exception:   # OCC zgłasza różne wyjątki zależnie od wersji
            continue
        if gotowa.isValid() and len(gotowa.Solids) == 1 and gotowa.Volume > 0:
            return gotowa
    return bryla


def superelipsa(x, y, z0, z1, wykladnik=2.0, n=40):
    """Przekrój poprzeczny kadłuba: półszerokość y, od z0 do z1.

    Wykładnik 2 daje elipsę, większy – coraz bardziej skrzynkowy przekrój.
    """
    zs, h = (z0 + z1) / 2, (z1 - z0) / 2
    p = 2.0 / wykladnik
    punkty = []
    for i in range(n):
        a = math.tau * i / n
        c, s = math.cos(a), math.sin(a)
        punkty.append(V(x, y * math.copysign(abs(c) ** p, c), zs + h * math.copysign(abs(s) ** p, s)))
    return Part.Wire(krzywa(punkty, zamknieta=True))


def elementy_profilu(punkty, wzor):
    """Drut profilu lotniczego: jedna krzywa od spływu przez nos i krótki spływ.

    wzor to profil bezwymiarowy, wspólny dla wszystkich przekrojów skrzydła –
    z niego biorą się jednakowe parametry krzywej (zob. krzywa()).
    """
    n = len(punkty) // 2

    def od_splywu(p):
        # Pierwszy i ostatni punkt profilu to ten sam nos, więc ostatni odpada.
        return p[:n][::-1] + p[n:-1][::-1]

    p = od_splywu(punkty)
    return Part.Wire([krzywa(p, dlugosc_luku(od_splywu(wzor))), Part.makeLine(p[-1], p[0])])
