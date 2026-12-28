"""Rozdziały instrukcji potrzebne tylko w modelu latającym. Nie zależy od FreeCAD."""
from html import escape

from .analiza import wyniki
from .raport import DRUK
from .zestaw import liczba

__all__ = ['przed_montazem', 'po_montazu', 'opis_zakresu', 'wartosc', 'OSTRZEZENIE']

OSTRZEZENIE = ('Prototyp nieoblatany. Program policzył stateczność, wyważenie i dźwigar i sprawdził, że części pasują, ale nikt jeszcze '
               'nie wydrukował tego modelu ani nim nie poleciał. Pierwszy lot wykonaj z dala od ludzi, budynków i dróg.')


def wartosc(q):
    """Wartość w takiej dokładności, z jaką ma sens; po polsku i z jednostką."""
    return f'{q.wartosc:.{q.miejsca}f}'.replace('.', ',') + (f' {q.jednostka}' if q.jednostka else '')


def opis_zakresu(q):
    od, do = (None if x is None else round(x, q.miejsca) for x in q.zakres)
    if od is None and do is None:
        return ''
    if od is None:
        return f'do {liczba(do)}'
    if do is None:
        return f'od {liczba(od)}'
    return f'{liczba(od)}–{liczba(do)}'


def _lista(punkty, znacznik='ol'):
    return f'<{znacznik}>' + ''.join(f'<li>{escape(p)}</li>' for p in punkty) + f'</{znacznik}>'


def przed_montazem(zestaw):
    """Ustawienia druku: bez nich model wyszedłby kilka razy cięższy."""
    grupy = {}
    for c in zestaw.czesci:
        grupy.setdefault(c.druk, []).append(c.rodzaj)
    wiersze = ''.join(f'<tr><td>{escape(", ".join(dict.fromkeys(nazwy)))}</td><td>{escape(DRUK[k].opis)}</td></tr>'
                      for k, nazwy in grupy.items())
    return f'''<h2>Ustawienia druku</h2>
<p>Pliki są pełnymi bryłami. Lekką skorupę robi dopiero slicer, dlatego masa modelu zależy od tych ustawień.</p>
<table><thead><tr><th>Części</th><th>Ustawienia</th></tr></thead><tbody>{wiersze}</tbody></table>
{_lista(('Temperaturę i przepływ lekkiego PLA ustaw według producenta filamentu. Na próbce zmierz ściankę: ma mieć 0,45 mm.',
         'W segmentach z końcówką skrzydła włącz dodatkowo 2 warstwy góry, żeby ją zamknąć.',
         'Zważ wydrukowane skrzydła. Różnica między lewym a prawym nie powinna przekraczać kilku gramów.',
         'Lekkie PLA mięknie w nagrzanym samochodzie. Nie zostawiaj w nim modelu latem.'), 'ul')}'''


def _obliczenia(lot):
    wiersze = ''.join(
        f'<tr><td>{escape(q.nazwa)}</td><td class="l">{wartosc(q)}{"" if q.w_normie else " (!)"}</td>'
        f'<td class="l">{opis_zakresu(q)}</td><td class="waskie">{escape(q.wzor)}</td><td class="waskie">{escape(q.zrodlo)}</td></tr>'
        for q in wyniki(lot))
    return f'''<h2>Obliczenia lotu</h2>
<table><thead><tr><th>Wielkość</th><th class="l">Wynik</th><th class="l">Zalecane</th><th class="waskie">Wzór</th>
<th class="waskie">Źródło</th></tr></thead><tbody>{wiersze}</tbody></table>
<p class="drobne">To obliczenia wstępne według podanych wzorów i typowych mas podzespołów. Zważ gotowy model: jeśli jest cięższy
o więcej niż 10%, prędkość minimalna i naprężenie rury będą wyższe od podanych.</p>'''


def _wywazenie(lot):
    punkty = [
        f'Środek ciężkości ma leżeć {lot["srodek_od_natarcia_mm"]:.0f} mm za przednią krawędzią skrzydła, mierząc 25 mm od kadłuba. '
        'To miejsce wskazują dwa dołki pod skrzydłem.',
        f'Załóż wszystko, co poleci, z akumulatorem włącznie. Środek akumulatora ustaw na początek {lot["akumulator_mm"]:.0f} mm '
        'za płytą silnika.',
        'Podeprzyj model palcami w dołkach. Ma wisieć poziomo albo z nosem lekko w dół. Jeśli opada ogon, przesuń akumulator do przodu.',
        'Nie startuj z ogonem opadającym: model z tylnym wyważeniem staje się niesterowny.']
    if lot['ciezarek_g']:
        punkty.insert(2, f'Według obliczeń potrzeba jeszcze około {lot["ciezarek_g"]:.0f} g ciężarka; szczegóły w uwagach programu.')
    return '<h2>Wyważenie</h2>' + _lista(punkty)


def _nadajnik(lot):
    wiersze = ''.join(f'<tr><td>{escape(n)}</td><td class="l">±{kat}°</td><td class="l">±{mm:.0f} mm</td></tr>'
                      for n, kat, mm in lot['stery'])
    dodatek = 'Ustaw 30% funkcji wykładniczej (expo).'
    if lot['delta']:
        dodatek += (' Włącz mikser delta. W położeniu neutralnym obie sterolotki mają być uniesione o 2 mm, bo delta bez ogona '
                    'sama opuszcza nos.')
    return f'''<h2>Nadajnik</h2><p>Wychylenia na pierwszy lot, mierzone na tylnej krawędzi steru. {dodatek}</p>
<table><thead><tr><th>Ster</th><th class="l">Kąt</th><th class="l">Wychylenie</th></tr></thead><tbody>{wiersze}</tbody></table>'''


def _przed_lotem(lot):
    return '<h2>Przed pierwszym lotem</h2>' + _lista((
        'Regulator i stery ustawiaj ze zdjętym śmigłem.',
        'Stań za modelem. Drążek w prawo unosi prawy ster na skrzydle i opuszcza lewy, a drążek do siebie unosi ster wysokości.'
        if not lot['delta'] else
        'Stań za modelem. Drążek w prawo unosi prawą sterolotkę i opuszcza lewą, a drążek do siebie unosi obie.',
        'Ustaw failsafe: po utracie sygnału silnik ma się wyłączyć. Sprawdź to, wyłączając nadajnik.',
        'Zrób próbę zasięgu według instrukcji nadajnika.',
        'Unieś gotowy model za końce skrzydeł. Rura dostaje wtedy obciążenie jak przy przeciążeniu około 2 g; skrzydła mogą się lekko '
        'ugiąć, ale nic nie może trzeszczeć ani się rozchodzić.',
        'Wybierz bezwietrzny dzień i wysoką trawę. Rzuć model poziomo pod wiatr z wyłączonym silnikiem: ma łagodnie opadać na wprost. '
        'Dopiero potem startuj z silnikiem.',
        'Skrzydła nie mają wzniosu, więc model nie wraca sam do poziomu. Na pierwszy lot poproś o pomoc kogoś, kto już lata.',
        f'Model waży około {lot["masa_g"]:.0f} g, czyli podlega przepisom o bezzałogowych statkach powietrznych. Sprawdź aktualne '
        'wymagania Urzędu Lotnictwa Cywilnego: rejestrację operatora, strefy i wysokość lotu.'))


def po_montazu(lot):
    return _wywazenie(lot) + _nadajnik(lot) + _przed_lotem(lot) + _obliczenia(lot)
