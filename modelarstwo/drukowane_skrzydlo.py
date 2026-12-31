"""Jawne kanały w skrzydle, z zachowaniem poszycia i żeber podłużnych.

Konstrukcja eksperymentalna. Geometria powstaje w CAD, nie z wypełnienia slicera.
Kanały są stopniowo zamykane, aby ograniczyć mostkowanie przy druku na stojąco.
"""
import math
import Part
from .bryly import V, pudlo, walec
from .jezyk import T

# Nominalna minimalna grubość w pionie, z zapasem na krzywiznę i aproksymację profilu.
KROK_PROFILU = 20
ZAPAS_LICOWANIA = 0.20
SCIANKA_TULEI = 1.2
ZEBRO_PODLUZNE = 0.9


def _przekroj(p, y, znak, od_x, do_x, skora, zwezenie):
    """Przekrój kanału z zapasem od górnej i dolnej powierzchni."""
    c = p.cieciwa_w(y)
    x0 = max(od_x, p.natarcie(y) + 0.025*c)
    x1 = min(do_x, p.zawias(y) - 1.8)
    if x1-x0 < 5:
        raise ValueError(T('Za mało miejsca na kanał skrzydła.'))
    dol, gora = [], []
    for i in range(KROK_PROFILU+1):
        x = x0 + (x1-x0)*i/KROK_PROFILU
        d,g = p.przeswit(x,y)
        # Zapas na pochylenie powierzchni; przy nosie i krawędzi spływu
        # pozostawiamy większy margines zamiast ryzykować przecięcie poszycia.
        x_a,x_b = x-0.25,x+0.25
        da,ga = p.przeswit(x_a,y)
        db,gb = p.przeswit(x_b,y)
        dd = skora*math.hypot(1,(db-da)/0.5)+ZAPAS_LICOWANIA
        dg = skora*math.hypot(1,(gb-ga)/0.5)+ZAPAS_LICOWANIA
        d,g = d+dd,g-dg
        if g-d < 0.9:
            raise ValueError(T('Za mała grubość profilu na zamknięte poszycie.'))
        s = (d+g)/2
        dol.append(V(x,znak*y,s+(d-s)*zwezenie))
        gora.append(V(x,znak*y,s+(g-s)*zwezenie))
    punkty = dol+gora[::-1]
    return Part.makePolygon(punkty+[punkty[0]])


def _kanal(p, znak, a, b, od_x, do_x, skora, otwarty):
    # Zamknięcie końca kanału następuje rampą wzdłuż rozpiętości.
    # Nasada może pozostać otwarta, bo jej przekrój jest schowany w kadłubie.
    rampa = min(9., (b-a)*0.20)
    stacje = [(a, 1.0 if otwarty else 0.10)]
    if not otwarty:
        stacje.append((a+rampa,1.0))
    stacje.extend([(b-rampa,1.0),(b,0.10)])
    druty = [_przekroj(p,y,znak,od_x,do_x,skora,f) for y,f in stacje]
    return Part.makeLoft(druty,True,True)


def wydraz(w, bryla, dzwigar, kieszen, znak, skora):
    """Zamknięte poszycie ze środnikiem i zachowanym mocowaniem dźwigara/serwa."""
    p = w.plat
    rura,x,z,zasieg = dzwigar
    # Przegięcie profilu na końcówce i połączenie z lotką pozostają w bryle.
    a,b = p.dno+1.5, p.polowa*(1-0.035)-2.
    if b-a < 60:
        raise ValueError(T('Skrzydło za krótkie na konstrukcję kanałową.'))
    x0 = max(p.natarcie(y)+.032*p.cieciwa_w(y) for y in (a,b))
    x1 = min(p.zawias(y)-2.0 for y in (a,b))
    przedzialy = [(x0,x-ZEBRO_PODLUZNE/2),(x+ZEBRO_PODLUZNE/2,x1)]
    # Ścianki wokół rury pozostają w geometrii, podobnie obudowa przewodu.
    tuleja = walec(rura[0]/2+w.luz+SCIANKA_TULEI,zasieg+1,x,0,z,(0,znak,0))
    szer = kieszen.dlugosc+3
    y0,y1 = kieszen.y0-2,kieszen.y+4+15+kieszen.serwo.wymiary[1]+3
    servo = pudlo(kieszen.x-szer/2,min(znak*y0,znak*y1),kieszen.spod-17,szer,y1-y0,kieszen.serwo.wymiary[1]+19)
    # Przewód przebiega skośnie w Z; zachowujemy pas materiału tylko do serwa.
    od = V(kieszen.x_kanalu,znak*(p.dno-1),sum(p.przeswit(kieszen.x_kanalu,0))/2)
    do = V(kieszen.x_kanalu,znak*(kieszen.y-24),kieszen.spod+kieszen.serwo.wymiary[1]/2)
    kabel = Part.makeCylinder(5.8,(do-od).Length,od,do-od)
    kanaly=[]
    for od_x,do_x in przedzialy:
        if do_x-od_x < 8:
            continue
        kanal = _kanal(p,znak,a,b,od_x,do_x,skora,False).cut([tuleja,servo,kabel])
        if not kanal.isValid():
            raise ValueError(T('Niepoprawna geometria kanału skrzydła.'))
        kanaly.extend(s for s in kanal.Solids if s.Volume > 1)
    if not kanaly:
        raise ValueError(T('Nie utworzono kanałów skrzydła.'))
    wynik = bryla.cut(kanaly)
    if not wynik.isValid() or len(wynik.Solids)!=1 or wynik.Volume >= bryla.Volume*0.98:
        raise ValueError(T('Nie udało się utworzyć jednej poprawnej odchudzonej bryły.'))
    return wynik
