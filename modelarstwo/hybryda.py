"""Otwarta konstrukcja żebrowa z ciągłą częścią przednią i tylną."""
from .bryly import pudlo
from .jezyk import T

ROZSTAW_ZEBER = 36.0
GRUBOSC_ZEBRA = 2.4
ZAKLAD_POSZYCIA = 1.15


def odchudz_skrzydlo(w, bryla, dzwigar, kieszen, znak, ya, yb, gramatura):
    p = w.plat
    rura, x, _, _ = dzwigar
    # Nie naruszamy nasady, końcówki, dźwigara ani kieszeni serwa i przewodu.
    y = max(p.dno + 35, w.polszerokosc + 42)
    koniec = p.polowa - 30
    wyciecia, pole, moment = [], 0., 0.
    while y + ROZSTAW_ZEBER <= koniec:
        a, b = y + GRUBOSC_ZEBRA / 2, y + ROZSTAW_ZEBER - GRUBOSC_ZEBRA / 2
        y += ROZSTAW_ZEBER
        if a < kieszen.y + 22 and b > kieszen.y0 - 8:
            continue
        x0 = max(x + rura[0] / 2 + 5, kieszen.x_kanalu + 10,
                 *(p.natarcie(yy) + 0.32 * p.cieciwa_w(yy) for yy in (a, b)))
        x1 = min(p.zawias(yy) - 7 for yy in (a, b))
        if x1 - x0 < 10:
            continue
        wyciecia.append(pudlo(x0, min(znak*a, znak*b), -w.h, x1-x0, b-a, 3*w.h))
        powierzchnia = 2 * (x1-x0) * (b-a) * ZAKLAD_POSZYCIA / 1e6
        pole += powierzchnia
        moment += powierzchnia * (x0+x1)/2
    if not wyciecia:
        raise ValueError(T('Skrzydło za małe na pola żebrowe. Powiększ model lub wybierz skorupę.'))
    wynik = bryla.cut(wyciecia)
    if not wynik.isValid() or len(wynik.Solids) != 1 or wynik.Volume >= bryla.Volume:
        raise ValueError(T('Nie udało się utworzyć jednej poprawnej bryły skrzydła hybrydowego.'))
    return wynik, pole * gramatura, pole, moment / pole
