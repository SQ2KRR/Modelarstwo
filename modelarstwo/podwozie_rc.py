"""Próbne podwozie górnopłata: stalowa goleń, koła i płoza ogonowa.

Połączenie ma siodło dopasowane do kadłuba i nakładkę zamykającą rowek.
Modelowanie nie zastępuje próby obciążeniowej na ziemi.
"""
import math
import Part
from .bryly import V, pudlo, walec, scal
from .zestaw import Kupne
from .jezyk import T


def _pret(a, b, r):
    a, b = V(*a), V(*b)
    return Part.makeCylinder(r, (b-a).Length, a, b-a)


def dodaj(w, k, bryla, kadlub, zestaw, naped):
    # Goleń przed środkiem ciężkości. Rozstaw kół i prześwit zależą od skali i śmigła.
    x = min(w.x_docelowy - 0.06*w.l, w.plat.x - 25)
    dol = min(w.zakres_z((x+dx)/w.l)[0] for dx in (-15, 15))
    szer = min(32., w.polszerokosc * 0.85)
    if szer < 20:
        raise ValueError(T('Kadłub za wąski na siodło podwozia.'))
    z_gorny = dol + 10
    z_rowka = dol - 5
    r_kola = 22.5
    os_silnika = sum(w.zakres_z(k.x_lica/w.l))/2
    z_ziemi = min(dol - 45, os_silnika - naped.smiglo_mm/2 - 18)
    z_osi = z_ziemi + r_kola
    y_kola = max(szer/2 + 25, 0.09*w.b)
    # Siodło obejmuje brzuszną część kadłuba; odejmujemy zewnętrzną skorupę.
    siodlo = pudlo(x-13, -szer/2, z_rowka, 26, szer, z_gorny-z_rowka).cut(bryla)
    nakladka = pudlo(x-13, -szer/2, z_rowka-4, 26, szer, 4)
    otwory = [walec(1.6, z_gorny-z_rowka+20, x+dx, 0, z_rowka-6, (0,0,1))
              for dx in (-8, 8)]
    rowek = walec(1.65, szer+2, x, -szer/2-1, z_rowka)
    siodlo = siodlo.cut([rowek, *otwory])
    nakladka = nakladka.cut([rowek, *otwory])
    # Od wewnątrz podkładka rozkłada docisk na większy obszar; dopasuj długość śrub po wydruku.
    wzmocnienie = pudlo(x-13, -szer/2, dol+3, 26, szer, 3).common(bryla).cut(kadlub).cut(otwory)
    if any(not s.isValid() or len(s.Solids) != 1 for s in (siodlo, nakladka, wzmocnienie)):
        raise ValueError(T('Nie można dopasować siodła podwozia do tego kadłuba.'))
    kadlub = kadlub.cut(otwory)
    for n, s in (('Siodło podwozia', siodlo), ('Nakładka podwozia', nakladka), ('Wzmocnienie podwozia', wzmocnienie)):
        zestaw.dodaj(n,s,druk='mocny',kolor=(.22,.25,.28),rozsun=(0,0,-0.16*w.h))
    r = 1.5
    # Jeden modelowany odcinek sprężynowego drutu. Zagięcia rzeczywiste wykonać z promieniem.
    punkty = [(x,-y_kola-7,z_osi),(x,-y_kola+7,z_osi),(x,-szer/2-4,z_rowka),
              (x,szer/2+4,z_rowka),(x,y_kola-7,z_osi),(x,y_kola+7,z_osi)]
    odcinki = [_pret(a,b,r) for a,b in zip(punkty,punkty[1:])]
    odcinki += [Part.makeSphere(r,V(*p)) for p in punkty[1:-1]]
    drut = scal(odcinki)
    dl = sum((V(*a)-V(*b)).Length for a,b in zip(punkty,punkty[1:]))
    zestaw.kupne.append(Kupne(f'Drut stalowy sprężynowy Ø3 mm, ok. {math.ceil(dl)} mm',1,
                               T('wygnij goleń według widoku od przodu'),drut,(0,0,-25),'Siodło podwozia',dl*math.pi*r*r*0.00785))
    for znak in (-1,1):
        a = znak*y_kola-6
        kolo = walec(r_kola,12,x,a,z_osi).cut(walec(1.65,14,x,a-1,z_osi))
        zestaw.kupne.append(Kupne('Koło lekkie Ø45×12 mm, otwór Ø3 mm',1,T('zabezpiecz pierścieniem na osi'),
                                   kolo,(0,znak*25,0),'Siodło podwozia',11.))
    # Płoza jest stalowym drutem wklejonym w spód ogona; kończy się wyżej niż
    # główne koła, aby model stał pod kątem.
    xt = 0.87*w.l
    zt = w.zakres_z(xt/w.l)[0]
    zt2 = min(zt-8, z_ziemi + (xt-x)*math.tan(math.radians(8)))
    a, b = (xt,0,zt+4), (xt+16,0,zt2)
    ploza = _pret(a,b,1.0)
    kadlub = kadlub.cut(_pret(a,b,1.15))
    zestaw.kupne.append(Kupne('Płoza z drutu Ø2 mm',1,T('wklej w otwór ogona'),ploza,(0,0,-20),'Kadłub',
                               (V(*a)-V(*b)).Length*math.pi*.00785))
    zestaw.kupne.append(Kupne('Śruba M3 z nakrętką i podkładką',2,T('dobierz długość po pomiarze siodła')))
    zestaw.krok(('Wzmocnienie podwozia','Kadłub','Siodło podwozia','Nakładka podwozia'),
                T('Wklej wewnętrzne wzmocnienie przed sklejeniem kadłuba. Ułóż drut w rowku siodła i zamknij nakładką. '
                'Skręć całość dwiema śrubami M3. Załóż koła i zabezpiecz ich osie. Wklej płozę; sprawdź prześwit śmigła i '
                'wytrzymałość połączeń w próbie naziemnej. Podwozie nie jest zweryfikowane obciążeniowo.'))
    zestaw.uwagi.append(T('Podwozie próbne: geometria montażowa, nie sprawdzono ugięcia drutu ani obciążeń przy lądowaniu.'))
    return kadlub, (x-16,x+16), (xt-5,xt+20)
