"""Rozdziały instrukcji potrzebne tylko w modelu latającym. Nie zależy od FreeCAD."""
from html import escape

from .analiza import wyniki
from .raport import DRUK
from .zestaw import liczba

__all__ = ['przed_montazem', 'po_montazu', 'opis_zakresu', 'wartosc', 'OSTRZEZENIE']

OSTRZEZENIE_SZKOLNY = ('Prototyp do prób naziemnych. Obliczenia nie potwierdzają wytrzymałości, skuteczności sterów ani prawidłowego zachowania w locie. Nie oblatywać bez niezależnej oceny i prób.')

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
    opis = ('W szkolnym poszycie oraz wewnętrzne wzmocnienia są pełną geometrią CAD. Nie dodawaj wypełnienia w pustych kanałach. Sprawdź podgląd pojedynczej ścieżki 0,45 mm.' if (zestaw.lot or {}).get('wariant') == 'szkolny' else
            'W wariancie skorupowym lekką konstrukcję tworzy slicer. W wariancie kanałowym wnętrze skrzydła zawiera jawne kanały i żebra CAD; ustawienia slicera nadal wpływają na masę.')
    return f'''<h2>Ustawienia druku</h2>
<p>{opis}</p>
<table><thead><tr><th>Części</th><th>Ustawienia</th></tr></thead><tbody>{wiersze}</tbody></table>
{_lista(('Temperaturę i przepływ PLA lub LW-PLA ustaw według producenta filamentu. Wydrukuj próbkę i sprawdź grubość oraz spójność ścieżek.',
         'Sprawdź podgląd ścieżek wszystkich segmentów; włącz podpory i zamknięcia tylko tam, gdzie są potrzebne.',
         'Zważ wydrukowane skrzydła. Różnica między lewym a prawym nie powinna przekraczać kilku gramów.',
         'PLA i lekkie PLA miękną w nagrzanym samochodzie. Nie zostawiaj w nim modelu latem.'), 'ul')}'''


def _latwosc(lot):
    """Ocena dla uczącego się: osobno od norm, które mówią tylko, czy model może polecieć."""
    ocena = lot.get('latwosc')
    if not ocena:
        return ''
    slownie = ('trudno', 'średnio', 'łatwo')
    wiersze = ''.join(
        f'<tr><td>{escape(k["nazwa"])}</td><td class="l">{liczba(round(k["wartosc"], 2))} {escape(k["jednostka"])}</td>'
        f'<td class="l">{slownie[k["punkty"]]}</td><td class="waskie">{escape(k["rada"]) if k["punkty"] < 2 else ""}</td>'
        f'<td class="waskie">{escape(k["zrodlo"])}</td></tr>' for k in ocena['kryteria'])
    return f'''<h2>Łatwość lotu: {escape(ocena["poziom"])}</h2>
<table><thead><tr><th>Kryterium</th><th class="l">Wynik</th><th class="l">Ocena</th><th class="waskie">Co poprawić</th>
<th class="waskie">Źródło progu</th></tr></thead><tbody>{wiersze}</tbody></table>
<p class="drobne">Ocenę wyznacza najsłabsze kryterium. To porównanie z typowym modelem szkolnym, a nie wynik prób w locie.</p>'''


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
    szkolny = lot.get('wariant') == 'szkolny'
    punkty = [
        f'Środek ciężkości ma leżeć {lot["srodek_od_natarcia_mm"]:.0f} mm za przednią krawędzią skrzydła, mierząc 25 mm od kadłuba. ' +
        ('Odmierz i zaznacz to miejsce na obu połówkach.' if szkolny else 'To miejsce wskazują dwa dołki pod skrzydłem.'),
        f'Załóż wszystko, co poleci, z akumulatorem włącznie. Środek akumulatora ustaw na początek {lot["akumulator_mm"]:.0f} mm '
        'za płytą silnika.',
        'Podeprzyj model w zaznaczonych punktach. Ma wisieć poziomo albo z nosem lekko w dół. Jeśli opada ogon, przesuń akumulator do przodu.',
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
    tekst = 'Wychylenia nominalne do prób naziemnych' if lot.get('wariant') == 'szkolny' else 'Wychylenia na pierwszy lot'
    return f'''<h2>Nadajnik</h2><p>{tekst}, mierzone na tylnej krawędzi steru. {dodatek}</p>
<table><thead><tr><th>Ster</th><th class="l">Kąt</th><th class="l">Wychylenie</th></tr></thead><tbody>{wiersze}</tbody></table>'''


def _przed_lotem(lot):
    if lot.get('wariant') == 'szkolny':
        return '<h2>Próby naziemne szkolnego</h2>' + _lista((
            'Nie oblatywać przed niezależną oceną konstrukcji, połączeń, wyważenia, sterów i napędu.',
            'Ze zdjętym śmigłem sprawdź kierunki: prawy drążek przechyłu unosi prawą lotkę i opuszcza lewą; kierunek w prawo wychyla ster kierunku w prawo, drążek do siebie unosi ster wysokości.' if lot.get('lotki') else 'Ze zdjętym śmigłem sprawdź: drążek kierunku w prawo wychyla ster kierunku w prawo, drążek do siebie unosi ster wysokości.',
            'Sprawdź zakres i mocowanie wszystkich popychaczy, brak zacięć oraz wydajność BEC dla czterech serw.' if lot.get('lotki') else 'Sprawdź zakres i mocowanie popychaczy oraz brak zacięć; nie ma lotek.',
            'Ustaw odcięcie napędu po utracie sygnału i wykonaj próbę zasięgu według instrukcji aparatury.',
            'Sprawdź wytrzymałość wydrukowanych złączy, belki, łącznika V oraz mocowania płata i silnika w kontrolowanych próbach statycznych.',
            'Wzajemne ustawienie skrzydła i usterzenia jest nominalne, a wznios 2×6° nie gwarantuje stateczności w rzeczywistym locie.',
            'Zważ wszystkie części, sprawdź środek ciężkości. Zanim rozpocznie się oblot, zweryfikuj wytrzymałość i aktualne przepisy ULC.'))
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


def _szczegoly_szkolnego(lot):
    if not lot.get('lotki'):
        return ''
    wiersze=''.join(f'<tr><td>{escape(q["strona"])}</td><td>{q["rozpietosc_mm"]:.1f}</td><td>{q["cieciwa_mm"]:.1f}</td><td>{"tak" if q["proba_15_stopni"] else "nie"}</td></tr>' for q in lot['lotki'])
    html='<h2>Lotki i podwozie</h2><table><thead><tr><th>Lotka</th><th>Długość [mm]</th><th>Cięciwa [mm]</th><th>Brak przecięcia samej lotki przy ±15°</th></tr></thead><tbody>'+wiersze+'</tbody></table>'
    html+='<p>Wynik geometryczny nie obejmuje ruchu popychacza, orczyka ani dźwigni w całym zakresie. Sprawdź mechanikę na stole.</p>'
    p=lot.get('podwozie')
    if p:
        html+=f'<p>Rozstaw osi kół: {p["rozstaw_kol_mm"]:.1f} mm, oś główna {p["x_osi_glownej_mm"]:.1f} mm od nosa, nominalny prześwit śmigła przy kadłubie poziomym {p["przeswit_smigla_mm"]:.1f} mm, kąt postojowy {p["kat_postojowy_stopnie"]:.1f}°. Nie uwzględniono ugięcia podwozia.</p>'
    return html

def po_montazu(lot):
    return (_wywazenie(lot) + _nadajnik(lot) + _szczegoly_szkolnego(lot) + _przed_lotem(lot) + _latwosc(lot)
            + _obliczenia(lot))
