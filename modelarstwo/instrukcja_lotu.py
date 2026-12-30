"""Rozdziały instrukcji potrzebne tylko w modelu latającym. Nie zależy od FreeCAD."""
from html import escape

from .analiza import wyniki
from .raport import DRUK
from .zestaw import liczba_j
from .jezyk import T, Tn, przecinek

__all__ = ['przed_montazem', 'po_montazu', 'opis_zakresu', 'wartosc', 'OSTRZEZENIE']

OSTRZEZENIE_SZKOLNY = (T('Prototyp do prób naziemnych. Obliczenia nie potwierdzają wytrzymałości, skuteczności sterów ani prawidłowego zachowania w locie. Nie oblatywać bez niezależnej oceny i prób.'))

OSTRZEZENIE = (T('Prototyp nieoblatany. Program policzył stateczność, wyważenie i dźwigar i sprawdził, że części pasują, ale nikt jeszcze '
               'nie wydrukował tego modelu ani nim nie poleciał. Pierwszy lot wykonaj z dala od ludzi, budynków i dróg.'))


def wartosc(q):
    """Wartość w takiej dokładności, z jaką ma sens; po polsku i z jednostką."""
    return przecinek(f'{q.wartosc:.{q.miejsca}f}') + (f' {q.jednostka}' if q.jednostka else '')


def opis_zakresu(q):
    od, do = (None if x is None else round(x, q.miejsca) for x in q.zakres)
    if od is None and do is None:
        return ''
    if od is None:
        return T('do {0}').format(liczba_j(do))
    if do is None:
        return T('od {0}').format(liczba_j(od))
    return f'{liczba_j(od)}–{liczba_j(do)}'


def _lista(punkty, znacznik='ol'):
    return f'<{znacznik}>' + ''.join(f'<li>{escape(p)}</li>' for p in punkty) + f'</{znacznik}>'


def przed_montazem(zestaw):
    """Ustawienia druku: bez nich model wyszedłby kilka razy cięższy."""
    grupy = {}
    for c in zestaw.czesci:
        grupy.setdefault(c.druk, []).append(c.rodzaj)
    wiersze = ''.join(f'<tr><td>{escape(", ".join(Tn(n) for n in dict.fromkeys(nazwy)))}</td><td>{escape(DRUK[k].opis)}</td></tr>'
                      for k, nazwy in grupy.items())
    opis = (T('W szkolnym poszycie oraz wewnętrzne wzmocnienia są pełną geometrią CAD. Nie dodawaj wypełnienia w pustych kanałach. Sprawdź podgląd pojedynczej ścieżki 0,45 mm.') if (zestaw.lot or {}).get('wariant') == 'szkolny' else
            T('W wariancie skorupowym lekką konstrukcję tworzy slicer. W wariancie kanałowym wnętrze skrzydła zawiera jawne kanały i żebra CAD; ustawienia slicera nadal wpływają na masę.'))
    return T("<h2>Ustawienia druku</h2>\n<p>{0}</p>\n<table><thead><tr><th>Części</th><th>Ustawienia</th></tr></thead><tbody>{1}</tbody></table>\n{2}").format(opis, wiersze, _lista((T('Temperaturę i przepływ PLA lub LW-PLA ustaw według producenta filamentu. Wydrukuj próbkę i sprawdź grubość oraz spójność ścieżek.'),
         T('Sprawdź podgląd ścieżek wszystkich segmentów; włącz podpory i zamknięcia tylko tam, gdzie są potrzebne.'),
         T('Zważ wydrukowane skrzydła. Różnica między lewym a prawym nie powinna przekraczać kilku gramów.'),
         T('PLA i lekkie PLA miękną w nagrzanym samochodzie. Nie zostawiaj w nim modelu latem.')), 'ul'))


def _latwosc(lot):
    """Ocena dla uczącego się: osobno od norm, które mówią tylko, czy model może polecieć."""
    ocena = lot.get('latwosc')
    if not ocena:
        return ''
    slownie = ('trudno', T('średnio'), T('łatwo'))
    wiersze = ''.join(
        f'<tr><td>{escape(k["nazwa"])}</td><td class="l">{liczba_j(round(k["wartosc"], 2))} {escape(k["jednostka"])}</td>'
        f'<td class="l">{slownie[k["punkty"]]}</td><td class="waskie">{escape(k["rada"]) if k["punkty"] < 2 else ""}</td>'
        f'<td class="waskie">{escape(k["zrodlo"])}</td></tr>' for k in ocena['kryteria'])
    return T("<h2>Łatwość lotu: {0}</h2>\n<table><thead><tr><th>Kryterium</th><th class=\"l\">Wynik</th><th class=\"l\">Ocena</th><th class=\"waskie\">Co poprawić</th>\n<th class=\"waskie\">Źródło progu</th></tr></thead><tbody>{1}</tbody></table>\n<p class=\"drobne\">Ocenę wyznacza najsłabsze kryterium. To porównanie z typowym modelem szkolnym, a nie wynik prób w locie.</p>").format(escape(ocena["poziom"]), wiersze)


def _obliczenia(lot):
    wiersze = ''.join(
        f'<tr><td>{escape(T(q.nazwa))}</td><td class="l">{wartosc(q)}{"" if q.w_normie else " (!)"}</td>'
        f'<td class="l">{opis_zakresu(q)}</td><td class="waskie">{escape(q.wzor)}</td><td class="waskie">{escape(q.zrodlo)}</td></tr>'
        for q in wyniki(lot))
    return T("<h2>Obliczenia lotu</h2>\n<table><thead><tr><th>Wielkość</th><th class=\"l\">Wynik</th><th class=\"l\">Zalecane</th><th class=\"waskie\">Wzór</th>\n<th class=\"waskie\">Źródło</th></tr></thead><tbody>{0}</tbody></table>\n<p class=\"drobne\">To obliczenia wstępne według podanych wzorów i typowych mas podzespołów. Zważ gotowy model: jeśli jest cięższy\no więcej niż 10%, prędkość minimalna i naprężenie rury będą wyższe od podanych.</p>").format(wiersze)


def _wywazenie(lot):
    szkolny = lot.get('wariant') == 'szkolny'
    punkty = [
        T("Środek ciężkości ma leżeć {0:.0f} mm za przednią krawędzią skrzydła, mierząc 25 mm od kadłuba. ").format(lot["srodek_od_natarcia_mm"]) +
        (T('Odmierz i zaznacz to miejsce na obu połówkach.') if szkolny else T('To miejsce wskazują dwa dołki pod skrzydłem.')),
        T("Załóż wszystko, co poleci, z akumulatorem włącznie. Środek akumulatora ustaw na początek {0:.0f} mm za płytą silnika.").format(lot["akumulator_mm"]),
        T('Podeprzyj model w zaznaczonych punktach. Ma wisieć poziomo albo z nosem lekko w dół. Jeśli opada ogon, przesuń akumulator do przodu.'),
        T('Nie startuj z ogonem opadającym: model z tylnym wyważeniem staje się niesterowny.')]
    if lot['ciezarek_g']:
        punkty.insert(2, T("Według obliczeń potrzeba jeszcze około {0:.0f} g ciężarka; szczegóły w uwagach programu.").format(lot["ciezarek_g"]))
    return T('<h2>Wyważenie</h2>') + _lista(punkty)


def _nadajnik(lot):
    wiersze = ''.join(f'<tr><td>{escape(Tn(n))}</td><td class="l">±{kat}°</td><td class="l">±{mm:.0f} mm</td></tr>'
                      for n, kat, mm in lot['stery'])
    dodatek = T('Ustaw 30% funkcji wykładniczej (expo).')
    if lot['delta']:
        dodatek += (T(' Włącz mikser delta. W położeniu neutralnym obie sterolotki mają być uniesione o 2 mm, bo delta bez ogona '
                    'sama opuszcza nos.'))
    tekst = T('Wychylenia nominalne do prób naziemnych') if lot.get('wariant') == 'szkolny' else T('Wychylenia na pierwszy lot')
    return T("<h2>Nadajnik</h2><p>{0}, mierzone na tylnej krawędzi steru. {1}</p>\n<table><thead><tr><th>Ster</th><th class=\"l\">Kąt</th><th class=\"l\">Wychylenie</th></tr></thead><tbody>{2}</tbody></table>").format(tekst, dodatek, wiersze)


def _przed_lotem(lot):
    if lot.get('wariant') == 'szkolny':
        return T('<h2>Próby naziemne szkolnego</h2>') + _lista((
            T('Nie oblatywać przed niezależną oceną konstrukcji, połączeń, wyważenia, sterów i napędu.'),
            T('Ze zdjętym śmigłem sprawdź kierunki: prawy drążek przechyłu unosi prawą lotkę i opuszcza lewą; kierunek w prawo wychyla ster kierunku w prawo, drążek do siebie unosi ster wysokości.') if lot.get('lotki') else T('Ze zdjętym śmigłem sprawdź: drążek kierunku w prawo wychyla ster kierunku w prawo, drążek do siebie unosi ster wysokości.'),
            T('Sprawdź zakres i mocowanie wszystkich popychaczy, brak zacięć oraz wydajność BEC dla czterech serw.') if lot.get('lotki') else T('Sprawdź zakres i mocowanie popychaczy oraz brak zacięć; nie ma lotek.'),
            T('Ustaw odcięcie napędu po utracie sygnału i wykonaj próbę zasięgu według instrukcji aparatury.'),
            T('Sprawdź wytrzymałość wydrukowanych złączy, belki, łącznika V oraz mocowania płata i silnika w kontrolowanych próbach statycznych.'),
            T('Wzajemne ustawienie skrzydła i usterzenia jest nominalne, a wznios 2×6° nie gwarantuje stateczności w rzeczywistym locie.'),
            T('Zważ wszystkie części, sprawdź środek ciężkości. Zanim rozpocznie się oblot, zweryfikuj wytrzymałość i aktualne przepisy ULC.')))
    return T('<h2>Przed pierwszym lotem</h2>') + _lista((
        T('Regulator i stery ustawiaj ze zdjętym śmigłem.'),
        T('Stań za modelem. Drążek w prawo unosi prawy ster na skrzydle i opuszcza lewy, a drążek do siebie unosi ster wysokości.')
        if not lot['delta'] else
        T('Stań za modelem. Drążek w prawo unosi prawą sterolotkę i opuszcza lewą, a drążek do siebie unosi obie.'),
        T('Ustaw failsafe: po utracie sygnału silnik ma się wyłączyć. Sprawdź to, wyłączając nadajnik.'),
        T('Zrób próbę zasięgu według instrukcji nadajnika.'),
        T('Unieś gotowy model za końce skrzydeł. Rura dostaje wtedy obciążenie jak przy przeciążeniu około 2 g; skrzydła mogą się lekko '
        'ugiąć, ale nic nie może trzeszczeć ani się rozchodzić.'),
        T('Wybierz bezwietrzny dzień i wysoką trawę. Rzuć model poziomo pod wiatr z wyłączonym silnikiem: ma łagodnie opadać na wprost. '
        'Dopiero potem startuj z silnikiem.'),
        T('Skrzydła nie mają wzniosu, więc model nie wraca sam do poziomu. Na pierwszy lot poproś o pomoc kogoś, kto już lata.'),
        T("Model waży około {0:.0f} g, czyli podlega przepisom o bezzałogowych statkach powietrznych. Sprawdź aktualne wymagania Urzędu Lotnictwa Cywilnego: rejestrację operatora, strefy i wysokość lotu.").format(lot["masa_g"])))


def _szczegoly_szkolnego(lot):
    if not lot.get('lotki'):
        return ''
    wiersze=''.join(f'<tr><td>{escape(T(q["strona"]))}</td><td>{q["rozpietosc_mm"]:.1f}</td><td>{q["cieciwa_mm"]:.1f}</td><td>{T("tak") if q["proba_15_stopni"] else T("nie")}</td></tr>' for q in lot['lotki'])
    html=T('<h2>Lotki i podwozie</h2><table><thead><tr><th>Lotka</th><th>Długość [mm]</th><th>Cięciwa [mm]</th><th>Brak przecięcia samej lotki przy ±15°</th></tr></thead><tbody>')+wiersze+'</tbody></table>'
    html+=T('<p>Wynik geometryczny nie obejmuje ruchu popychacza, orczyka ani dźwigni w całym zakresie. Sprawdź mechanikę na stole.</p>')
    p=lot.get('podwozie')
    if p:
        html+=T("<p>Rozstaw osi kół: {0:.1f} mm, oś główna {1:.1f} mm od nosa, nominalny prześwit śmigła przy kadłubie poziomym {2:.1f} mm, kąt postojowy {3:.1f}°. Nie uwzględniono ugięcia podwozia.</p>").format(p["rozstaw_kol_mm"], p["x_osi_glownej_mm"], p["przeswit_smigla_mm"], p["kat_postojowy_stopnie"])
    return html

def po_montazu(lot):
    return (_wywazenie(lot) + _nadajnik(lot) + _szczegoly_szkolnego(lot) + _przed_lotem(lot) + _latwosc(lot)
            + _obliczenia(lot))
