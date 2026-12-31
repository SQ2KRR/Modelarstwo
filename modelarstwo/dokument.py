"""Zestaw w dokumencie FreeCAD: zapis, zmiana w miejscu, odczyt, widok rozłożony."""
import json
import unicodedata

import FreeCAD as App

from .projekt import Projekt
from .zestaw import Czesc, Krok, Kupne, Zestaw
from .jezyk import T, Tn

__all__ = ['zapisz', 'odczytaj', 'dane_lotu', 'czy_projekt', 'rozloz', 'czy_rozlozony', 'ostatnia_wersja']

V = App.Vector
USTAWIENIA = T('Ustawienia')
GRUPY = {'Czesc_': ('CzesciDoDruku', 'Części do druku'), 'Kupne_': ('ElementyKupowane', 'Elementy kupowane')}


def _nazwa_obiektu(nazwa):
    """Stała nazwa wewnętrzna: ta sama część trafia zawsze do tego samego obiektu."""
    prosta = unicodedata.normalize('NFKD', nazwa.replace('ł', 'l').replace('Ł', 'L').replace('×', 'x'))
    prosta = prosta.encode('ascii', 'ignore').decode()
    return 'Czesc_' + ''.join(z if z.isalnum() else '_' for z in prosta)


def czy_projekt(doc):
    return doc is not None and doc.getObject(USTAWIENIA) is not None \
        and hasattr(doc.getObject(USTAWIENIA), 'ParametryJSON')


def _ustawienia(doc):
    u = doc.getObject(USTAWIENIA) or doc.addObject('App::FeaturePython', USTAWIENIA)
    for typ, nazwa, opis in (
            ('App::PropertyString', 'ParametryJSON', T('Parametry, z których powstał model')),
            ('App::PropertyString', 'ZestawJSON', T('Opis części, zakupów i montażu')),
            ('App::PropertyBool', 'Rozlozony', T('Czy części są teraz rozsunięte'))):
        if not hasattr(u, nazwa):
            u.addProperty(typ, nazwa, 'Modelarstwo', opis)
    return u


def _opis(zestaw):
    return json.dumps({
        'czesci': [{'obiekt': _nazwa_obiektu(c.nazwa), 'nazwa': c.nazwa, 'rodzaj': c.rodzaj,
                    'kolor': c.kolor, 'rozsun': c.rozsun, 'druk': c.druk, 'przy': c.przy, 'pion': c.pion} for c in zestaw.czesci],
        'kupne': [{'obiekt': f'Kupne_{i}', 'nazwa': k.nazwa, 'ilosc': k.ilosc,
                   'uwaga': k.uwaga, 'rozsun': k.rozsun, 'przy': k.przy, 'masa_g': k.masa_g, 'x_masy': k.x_masy,
                   'bryla': k.ksztalt is not None} for i, k in enumerate(zestaw.kupne, 1)],
        'kroki': [{'czesci': k.czesci, 'opis': k.opis} for k in zestaw.kroki],
        'uwagi': zestaw.uwagi, 'lot': zestaw.lot, 'karta': zestaw.karta}, ensure_ascii=False)


def _grupa(doc, przedrostek):
    nazwa, etykieta = GRUPY[przedrostek]
    grupa = doc.getObject(nazwa)
    if grupa is None:
        grupa = doc.addObject('App::DocumentObjectGroup', nazwa)
        grupa.Label = T(etykieta)
    return grupa


def _wstaw(doc, przedrostek, nazwa_obiektu, etykieta, ksztalt, kolor):
    obiekt = doc.getObject(nazwa_obiektu)
    nowy = obiekt is None
    if nowy:
        obiekt = doc.addObject('Part::Feature', nazwa_obiektu)
        _grupa(doc, przedrostek).addObject(obiekt)
    obiekt.Label = Tn(etykieta)
    obiekt.Shape = ksztalt
    if nowy and App.GuiUp:
        obiekt.ViewObject.ShapeColor = tuple(kolor)
        obiekt.ViewObject.LineWidth = 1.0
    return obiekt


def _usun_zbedne(doc, potrzebne):
    """Usuwa części poprzedniego układu; te, na których coś zbudowano, zostawia."""
    zostawione = []
    for przedrostek in GRUPY:
        for obiekt in list(_grupa(doc, przedrostek).Group):
            if obiekt.Name in potrzebne or not obiekt.Name.startswith(przedrostek):
                continue
            if _nastepniki(obiekt):
                zostawione.append(obiekt.Label)
            else:
                doc.removeObject(obiekt.Name)
    return zostawione


def zapisz(doc, projekt, zestaw):
    """Tworzy lub aktualizuje części w dokumencie. Zwraca nazwy części osieroconych.

    Obiekty zachowują nazwy, więc własne wycięcia i dodatki zbudowane na częściach
    przeliczają się na nowym kształcie, zamiast ginąć.
    """
    u = _ustawienia(doc)
    potrzebne = set()
    for c in zestaw.czesci:
        potrzebne.add(_wstaw(doc, 'Czesc_', _nazwa_obiektu(c.nazwa), c.nazwa, c.ksztalt, c.kolor).Name)
    for i, k in enumerate(zestaw.kupne, 1):
        if k.ksztalt is None:
            continue
        # Długość pręta zmienia się z modelem, więc obiekt nazywa się numerem, a nie opisem.
        potrzebne.add(_wstaw(doc, 'Kupne_', f'Kupne_{i}', f'{Tn(k.nazwa)} ({i})', k.ksztalt, (0.75, 0.76, 0.78)).Name)
    zostawione = _usun_zbedne(doc, potrzebne)
    u.ParametryJSON = projekt.json()
    u.ZestawJSON = _opis(zestaw)
    u.Rozlozony = False
    doc.recompute()
    return zostawione


def _nastepniki(obiekt):
    """Bryły zbudowane na tej części, np. wynik wycięcia."""
    return [o for o in obiekt.InList
            if o.isDerivedFrom('Part::Feature') and not o.Shape.isNull() and o.Shape.Solids]


def ostatnia_wersja(obiekt):
    """Część po własnych przeróbkach użytkownika: drukujemy to, co zmienił."""
    odwiedzone = {obiekt.Name}
    while True:
        dalej = [o for o in _nastepniki(obiekt) if o.Name not in odwiedzone]
        if len(dalej) != 1:
            return obiekt
        obiekt = dalej[0]
        odwiedzone.add(obiekt.Name)


def _bryla(doc, opis, rozlozony):
    ksztalt = ostatnia_wersja(doc.getObject(opis['obiekt'])).Shape.copy()
    if rozlozony:
        ksztalt.translate(V(*opis['rozsun']) * -1)
    return ksztalt


def odczytaj(doc):
    """(Projekt, Zestaw albo None). Dokumenty z 0.4 mają same parametry."""
    if not czy_projekt(doc):
        raise ValueError(T('To nie jest dokument programu Modelarstwo.'))
    u = doc.getObject(USTAWIENIA)
    projekt = Projekt.wczytaj(u.ParametryJSON)
    if not getattr(u, 'ZestawJSON', ''):
        return projekt, None
    d = json.loads(u.ZestawJSON)
    brak = [c['nazwa'] for c in d['czesci'] if doc.getObject(c['obiekt']) is None]
    if brak:
        raise ValueError(T('W dokumencie brakuje części: ') + ', '.join(map(Tn, brak)) + T('. Zbuduj model ponownie.'))
    # Pól, których nie ma w dokumentach z wersji 1.0, szukamy przez get().
    zestaw = Zestaw(uwagi=d['uwagi'], kroki=[Krok(tuple(k['czesci']), k['opis']) for k in d['kroki']], lot=d.get('lot'), karta=d.get('karta', ''))
    for c in d['czesci']:
        zestaw.czesci.append(Czesc(c['nazwa'], _bryla(doc, c, u.Rozlozony), c['rodzaj'],
                                   tuple(c['kolor']), tuple(c['rozsun']), druk=c.get('druk', 'zwykly'), przy=c.get('przy', ''), pion=c.get('pion')))
    for k in d['kupne']:
        ma_bryle = k.get('bryla', True)
        if ma_bryle and doc.getObject(k['obiekt']) is None:
            continue
        zestaw.kupne.append(Kupne(k['nazwa'], k['ilosc'], k['uwaga'], _bryla(doc, k, u.Rozlozony) if ma_bryle else None,
                                  tuple(k['rozsun']), k['przy'], k.get('masa_g', 0.0), k.get('x_masy')))
    return projekt, zestaw


def dane_lotu(doc):
    """Zapisane obliczenia lotu albo None, gdy model jest wystawowy."""
    opis = getattr(doc.getObject(USTAWIENIA), 'ZestawJSON', '') if czy_projekt(doc) else ''
    return json.loads(opis).get('lot') if opis else None


def czy_rozlozony(doc):
    return czy_projekt(doc) and bool(getattr(doc.getObject(USTAWIENIA), 'Rozlozony', False))


def rozloz(doc, rozlozony):
    """Rozsuwa części do widoku montażowego albo składa je z powrotem."""
    u = doc.getObject(USTAWIENIA)
    if not czy_projekt(doc) or not getattr(u, 'ZestawJSON', '') or u.Rozlozony == rozlozony:
        return
    d = json.loads(u.ZestawJSON)
    for opis in d['czesci'] + d['kupne']:
        obiekt = doc.getObject(opis['obiekt'])
        if obiekt is not None:
            obiekt.Placement.Base += V(*opis['rozsun']) * (1 if rozlozony else -1)
    u.Rozlozony = rozlozony
    doc.recompute()
