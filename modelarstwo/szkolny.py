"""Lekki, drukowany górnopłat: rzeczywiste poszycie, podłużne żebra i wznios.

Wymaga FreeCAD. Podział do drukarki jest częścią projektu: segmenty płata
mają pogrubione końce, a ciągła rura przechodzi przez wszystkie ich otwory.
"""
import math
from types import SimpleNamespace
import Part
from . import analiza, fizyka, profile
from .bryly import V, pudlo, plyta, walec, scal
from .granice import wymiary
from .raport import klucz_materialu
from .samolot import KOLORY
from .uklad_szkolny import UkladSzkolny, WZNIOS_STOPNIE
from .wyposazenie import Komplet
from .zestaw import Zestaw, Kupne
from .jezyk import T, Tn

SCIANKA_POD = .9
SCIANKA_BELKI = .85
SZCZELINA = .5
RURA_WEGLOWA = (8.,6.)
R_PRETA = 2.5


def _linia(a,b,r):
    a,b=V(*a),V(*b)
    return Part.makeCylinder(r,(b-a).Length,a,b-a)

def _odcinki(a,b,limit):
    n=max(1,math.ceil((b-a)/limit))
    return [(a+(b-a)*i/n,a+(b-a)*(i+1)/n) for i in range(n)]

def _dodaj(z,n,s,druk,pion=None,rozsun=(0,0,0),kolor=None):
    if not s.isValid() or len(s.Solids)!=1 or s.Volume<=0:
        raise ValueError(T("Niepoprawna pojedyncza bryła: {0}.").format(n))
    z.dodaj(n,s,druk=druk,pion=pion,rozsun=rozsun,kolor=kolor or KOLORY['plat'])
    return n

def _profil(w,grubosc=0.):
    """Przekrój płata NACA 2415, wewnętrzny profil ograniczony do części o dodatniej grubości."""
    p=profile.z_gruboscia_splywu(profile.naca4('2415',50),1.2/w.c)
    if not grubosc:
        # Usuń powtórzony punkt nosa, zachowując grubość spływu.
        return [(x*w.c,z*w.c) for x,z in p[:-1]]
    a,b=.004,.987
    dol,gora=[],[]
    for i in range(51):
        t=a+(b-a)*(1-math.cos(math.pi*i/50))/2
        d,g=profile.przeswit(p,t)
        # Zapas normalny uwzględnia pochylenie profilu przy krawędzi natarcia.
        d0,g0=profile.przeswit(p,t-.001)
        d1,g1=profile.przeswit(p,t+.001)
        dd=grubosc*math.hypot(1,(d1-d0)/.002)
        dg=grubosc*math.hypot(1,(g1-g0)/.002)
        if (g-d)*w.c-dd-dg>.30:
            dol.append((t*w.c,d*w.c+dd))
            gora.append((t*w.c,g*w.c-dg))
    if len(dol)<15:
        raise ValueError(T('Poszycie jest zbyt grube dla tego profilu.'))
    return gora+dol[::-1]

def _face(p,x,y,z):
    punkty=[V(x+a,y,z+b) for a,b in p]
    return Part.Face(Part.makePolygon(punkty+[punkty[0]]))

def _wing(w,z,podzial,pole,g,luz,druk,mocny=None,lotki=False,serwo=None):
    outer,inner=_profil(w),_profil(w,g)
    zg=w.z_pod-min(t[1] for t in outer)+.3
    xs=w.xw+.31*w.c
    # Środek otworu dźwigara leży na środku grubości profilu.
    d,u=profile.przeswit(profile.z_gruboscia_splywu(profile.naca4('2415',50),1.2/w.c),.31)
    zs=zg+(d+u)*w.c/2
    imiona=[]; dane_lotek=[]; poczatek_krokow=len(z.kroki)
    for znak,strona in ((-1,'lewe'),(1,'prawe')):
        limit=pole[2]-2 if podzial else w.b
        if podzial and w.c>max(pole[:2])-1:
            raise ValueError(T('Cięciwa skrzydła nie mieści się na stole. Zmniejsz długość modelu lub wybierz większą drukarkę.'))
        for i,(a,b) in enumerate(_odcinki(0,w.b/2,limit),1):
            dl=b-a; y=znak*a; zz=zg+a*w.skos
            dV=V(0,znak*dl,dl*w.skos)
            f=_face(outer,w.xw,y,zz)
            pelny=f.extrude(dV)
            wnetrze=_face(inner,w.xw,y,zz).extrude(dV)
            skora=pelny.cut(wnetrze)
            # Środnik podłużny łączy skórę górną i dolną oraz tuleję dźwigara.
            web=pelny.common(pudlo(xs-.25,min(znak*a,znak*b)-1,0,.5,dl+2,w.h*2))
            od=(xs,znak*a,zs+a*w.skos); do=(xs,znak*b,zs+b*w.skos)
            r=RURA_WEGLOWA[0]/2+luz
            tuleje=[]
            for e0,e1 in ((a,min(b,a+10)),((a+b)/2-5,(a+b)/2+5),(max(a,b-10),b)):
                o=(xs,znak*e0,zs+e0*w.skos); k=(xs,znak*e1,zs+e1*w.skos)
                tuleje.append(_linia(o,k,r+.9).common(pelny))
            bryla=scal([skora,web,*tuleje])
            # Wewnętrzny pas przy każdym styku. Otwarty profil nadal da się drukować pionowo.
            for c0,c1 in ((a,min(b,a+3)),(max(a,b-3),b)):
                if c1-c0<.1: continue
                Y=znak*c0; Z=zg+c0*w.skos
                v=V(0,znak*(c1-c0),(c1-c0)*w.skos)
                ring=_face(outer,w.xw,Y,Z).extrude(v).cut(_face(_profil(w,g+.65),w.xw,Y,Z).extrude(v))
                bryla=bryla.fuse(ring)
            # Wyjście rury po obu końcach jest otwarte, nawet przy skośnym przekroju.
            od2=(xs,znak*(a-2),zs+(a-2)*w.skos); do2=(xs,znak*(b+2),zs+(b+2)*w.skos)
            bryla=bryla.cut(_linia(od2,do2,r)).removeSplitter()
            # Cienka zaślepka końcówki z otworem na dźwigar; drukowana z segmentem.
            if abs(b-w.b/2)<.01:
                yy=znak*(b-.65)
                cap=_face(outer,w.xw,yy,zg+(b-.65)*w.skos).extrude(V(0,znak*.65,.65*w.skos)).cut(_linia(od2,do2,r))
                bryla=bryla.fuse(cap).removeSplitter()
            if lotki and abs(b-w.b/2)<.01:
                from .szkolne_lotki import dodaj
                bryla,dane=dodaj(w,z,znak,strona,a,b,zg,pelny,bryla,outer,inner,_face,druk,mocny,serwo)
                dane_lotek.append(dane)
            imiona.append(_dodaj(z,f'Skrzydło {strona} {i}',bryla,druk,1,(0,znak*(25+10*i),10)))
        a,b=2.,w.b/2-2.
        od=(xs,znak*a,zs+a*w.skos); do=(xs,znak*b,zs+b*w.skos)
        ro,ri=RURA_WEGLOWA[0]/2,RURA_WEGLOWA[1]/2
        rura=_linia(od,do,ro).cut(_linia(od,do,ri))
        dl=(V(*do)-V(*od)).Length
        z.kupne.append(Kupne(f'Rura węglowa Ø8/6 mm, ok. {dl:.0f} mm',1,T('dźwigar połówki'),rura,(0,znak*35,15),'Skrzydło',math.pi*(ro*ro-ri*ri)*dl*.00155))
    # Łącznik V, docelowo z giętego stalowego pręta. Dwie części rysunku są zastępcze
    # (promień gięcia musi być dobrany do materiału); pręt wchodzi do rury 6 mm.
    od=(xs,-55,zs+55*w.skos); mid=(xs,0,zs); do=(xs,55,zs+55*w.skos)
    drazek=scal([_linia(od,mid,R_PRETA),_linia(mid,do,R_PRETA),Part.makeSphere(R_PRETA,V(*mid))])
    dl=(V(*od)-V(*mid)).Length+(V(*do)-V(*mid)).Length
    z.kupne.append(Kupne('Łącznik stalowy Ø5 mm, gięty na wznios 2×6°',1,T('wsuwany po 55 mm do rur, promień gięcia sprawdź na próbce'),drazek,(0,0,35),'Skrzydło',math.pi*R_PRETA**2*dl*.00785))
    kroki_lotek=z.kroki[poczatek_krokow:]
    del z.kroki[poczatek_krokow:]
    z.krok(imiona,T('Wsuń segmenty na rurę każdej połówki, wyrównaj krawędzie na prostym wzorniku i sklej pierścienie końcowe. Połącz połówki dopasowanym łącznikiem stalowym V; sklejenie i połączenie sprawdź obciążeniowo na ziemi.'))
    z.kroki.extend(kroki_lotek)
    return outer,zg,imiona,dane_lotek

def _pod(w,z,naped,podzial,pole,luz,druk,mocny):
    W=w.szerokosc_kadluba; H=w.z_pod; L=w.x_koniec_pod
    # Rzeczywista skorupa U, z płaskim dnem i ściętymi narożami.
    def profil(t):
        return [(-W/2+t,H),(-W/2+t,5+t),(-W/2+5+t,t),(W/2-5-t,t),(W/2-t,5+t),(W/2-t,H)]
    def f(p,x):
        p=[V(x,y,z) for y,z in p]; return Part.Face(Part.makePolygon(p+[p[0]]))
    d=SCIANKA_POD
    czesci=[]
    limit=max(pole[:2])-4 if podzial else L+1
    odc=_odcinki(0,L,limit)
    for i,(a,b) in enumerate(odc,1):
        bryla=f(profil(0),a).extrude(V(b-a,0,0)).cut(f(profil(d),a).extrude(V(b-a,0,0)))
        # Pas wzmacniający na stykach; złącze osobne, wsuwane w U.
        czesci.append(_dodaj(z,f'Kadłub {i}',bryla,druk,0,(0,0,-12),KOLORY['kadlub']))
    for i,(a,b) in enumerate(odc[:-1],1):
        p=f(profil(d+luz),b-7).extrude(V(14,0,0)).cut(f(profil(d+luz+1.15),b-7).extrude(V(14,0,0)))
        _dodaj(z,f'Łącznik kadłuba {i}',p,mocny,0,(0,0,16))
    # Płytę montuje się na przednim czole U, a do środka wchodzi kołnierz.
    z0=H/2
    plyta_=f(profil(0),-3).extrude(V(3,0,0))
    otw=[walec(5.5,5,-4,0,z0,(1,0,0))]
    for srednica,kat in zip(naped.rozstaw,(45,135)):
        y,dz=(srednica/2*fn(math.radians(kat)) for fn in (math.cos,math.sin))
        otw.extend(walec(naped.sruba/2,5,-4,sg*y,z0+sg*dz,(1,0,0)) for sg in (-1,1))
    otw.extend(walec(3,5,-4,y,z0-12,(1,0,0)) for y in (-10,10))
    plyta_=plyta_.cut(otw)
    ko=f(profil(d+luz),0).extrude(V(6,0,0)).cut(f(profil(d+luz+1.5),0).extrude(V(6,0,0)))
    # Mostki od czoła do kołnierza; luźny kołnierz nie przenosi momentu bez kleju.
    plyta_=plyta_.fuse(ko).removeSplitter()
    _dodaj(z,'Płyta silnika',plyta_,mocny,0,(-20,0,0),KOLORY['drobne'])
    z.krok(('Płyta silnika',*czesci),T('Sklej skorupy U na łącznikach, kontrolując prostoliniowość. Wklej kołnierz płyty silnika i wykonaj próbę obciążenia mocowania. Dobierz długość śrub M3 do głębokości gwintów silnika.'))
    # Cienka zdejmowana pokrywa przed skrzydłem, mocowana taśmą.
    pokrywy=[]
    for i,(a,b) in enumerate(_odcinki(7,w.xw-14,max(pole[:2])-2 if podzial else w.xw),1):
        pok=pudlo(a,-W/2,H,b-a,W,.9)
        pokrywy.append(_dodaj(z,f'Pokrywa komory {i}',pok,druk,2,(0,0,22),KOLORY['szyba']))
    z.krok(pokrywy,T('Przymocuj pokrywę taśmą. Akumulator, regulator i odbiornik mocuj niezależnie rzepem; pozostaw możliwość przesuwania akumulatora.'))
    return czesci

def _siodlo(w,z,outer,zg,mocny):
    # Dwa siodła stykają się z górnymi krawędziami U, a ich górny profil
    # jest odjęty od prawdziwego obrysu skrzydła.
    nn=[]
    for znak in (-1,1):
        y0,y1=w.polszerokosc-2.5,w.polszerokosc
        a,b=w.xw+.12*w.c,w.xw+.76*w.c
        h=zg+w.polszerokosc*w.skos+4-w.z_pod
        forma=pudlo(a,min(znak*y0,znak*y1),w.z_pod,b-a,y1-y0,h)
        pelny=_face(outer,w.xw,0,zg).extrude(V(0,znak*(y1+2),(y1+2)*w.skos))
        s=forma.cut(pelny)
        nn.append(_dodaj(z,f'Siodło skrzydła {znak}',s,mocny,2,(0,0,12)))
    # Uchwyty na gumy: dwa poprzeczne pręty, opierają się o drukowane uszy
    # na górnym brzegu kadłuba. Pręty i gumy to części kupowane.
    for i,x in enumerate((w.xw-6,w.xw+w.c+7),1):
        for znak in (-1,1):
            y=znak*(w.polszerokosc-1.6)
            a=pudlo(x-5,y-3,w.z_pod,10,6,9)
            ot=walec(1.7,8,x,y-4,w.z_pod+4.5)
            nn.append(_dodaj(z,f'Ucho gumy {i}/{znak}',a.cut(ot),mocny,2,(0,0,10)))
        dl=w.szerokosc_kadluba+18
        z.kupne.append(Kupne('Pręt Ø3 mm do gum skrzydła',1,T('przełóż przez uszy'),walec(1.5,dl,x,-dl/2,w.z_pod+4.5),masa_g=math.pi*1.5**2*dl*.00785))
    z.kupne.append(Kupne('Gumy modelarskie do mocowania płata',4,T('wymienne, dobrane po próbie'),masa_g=.8,x_masy=w.xw+.5*w.c))
    z.krok(nn,T('Wklej oba siodła i uszy na ściankach kadłuba. Wsuń pręty i zabezpiecz je przed wysunięciem; mocowanie płata gumami wymaga próby na ziemi.'))

def _belka(w,z,podzial,pole,luz,druk,mocny):
    r=w.r_belki; zz=w.z_belki; a=w.x_koniec_pod; b=w.l-w.cieciwa_ogona*.45
    limit=pole[2]-3 if podzial else b-a+1
    names=[]
    odc=_odcinki(a,b,limit)
    for i,(x0,x1) in enumerate(odc,1):
        s=walec(r,x1-x0,x0,0,zz,(1,0,0)).cut(walec(r-SCIANKA_BELKI,x1-x0,x0,0,zz,(1,0,0)))
        names.append(_dodaj(z,f'Belka ogonowa {i}',s,druk,0,(0,0,-12),KOLORY['kadlub']))
    for i,(_,x) in enumerate(odc[:-1],1):
        r0=r-SCIANKA_BELKI-luz
        s=walec(r0,18,x-9,0,zz,(1,0,0)).cut(walec(r0-1.2,18,x-9,0,zz,(1,0,0)))
        names.append(_dodaj(z,f'Łącznik belki {i}',s,mocny,0,(0,0,14)))
    # Gniazdo w podzie: stopa na dnie i rurka wchodząca do belki.
    r0=r-SCIANKA_BELKI-luz
    t=walec(r0,34,a-20,0,zz,(1,0,0)).cut(walec(r0-1.35,34,a-20,0,zz,(1,0,0)))
    stop=pudlo(a-20,-6,SCIANKA_POD,20,12,max(1.,zz-r0+1-SCIANKA_POD))
    n=_dodaj(z,'Gniazdo belki',scal([t,stop]),mocny,0,(0,0,12))
    z.krok([n,*names],T('Sklej belkę na tulejach i wklej jej gniazdo na dnie kadłuba. Sprawdź prostoliniowość, sztywność skrętną i wytrzymałość złączy przed montażem sterów.'))
    return b

def _ogon(w,z,koniec_belki,podzial,pole,druk,mocny):
    # Płaskie, lekko usztywnione płyty. Wszystkie połówki mają integralne żebra,
    # bez zamkniętego wnętrza wymagającego długich mostów.
    x=w.x_ogona; c=w.cieciwa_ogona; y=w.polowa_ogona; zz=w.z_ogona
    zaw=x+.68*c
    # Dwa stery wysokości łączy pręt/wspornik; płyty mają prostą krawędź zawiasu.
    nn=[]; stery=[]
    for znak in (-1,1):
        if podzial and y>max(pole[:2])-.5:
            raise ValueError(T('Połówka usterzenia nie mieści się na stole; wybierz większą drukarkę lub mniejszy model.'))
        for n,pts in (('Statecznik poziomy',[(x,0),(x+.25*c,y),(zaw,y),(zaw,0)]),
                      ('Ster wysokości',[(zaw+SZCZELINA,0),(zaw+SZCZELINA,y),(x+c,y),(x+c,0)])):
            s=plyta([V(a,znak*b,zz) for a,b in pts],V(0,0,.8))
            # Ribs only on fixed section, in the inner 70% of span.
            if n.startswith('Statecznik'):
                dl=zaw-(x+.25*c)-3
                # narrow spanwise ribs, not a solid thick sheet
                ribs=[pudlo(x+.25*c+1,min(znak*(2+i*(y*.85-3)/2),znak*(3+i*(y*.85-3)/2)),zz+.8,dl,1.,1.0) for i in (0,1,2)]
                s=scal([s,*ribs]).removeSplitter()
            naz=_dodaj(z,f'{n} {znak}',s,druk,2,(15,znak*15,12))
            (nn if n.startswith('Statecznik') else stery).append(naz)
    cv=w.c_pionowego; hv=w.wysokosc_pionowego; xv=w.l-cv; zv=zz+.8
    zaw_v=w.l-.30*cv
    # Skośny profil o prostej krawędzi spływu i pionowym zawiasie.
    s=plyta([V(xv,-.45,zv),V(w.l-.45*cv,-.45,zv+hv-1),V(zaw_v,-.45,zv+hv-1),V(zaw_v,-.45,zv)],V(0,.9,0))
    k=plyta([V(zaw_v+SZCZELINA,-.45,zv),V(zaw_v+SZCZELINA,-.45,zv+hv-1),V(w.l,-.45,zv+hv-1),V(w.l,-.45,zv)],V(0,.9,0))
    nn.append(_dodaj(z,'Statecznik pionowy',s,druk,1,(0,0,22)))
    stery.append(_dodaj(z,'Ster kierunku',k,druk,1,(18,0,14)))
    # Łoże statecznika na końcu belki, z płaską powierzchnią klejenia.
    r=w.r_belki; zb=w.z_belki
    ob=pudlo(x+5,-12,zb,x+c*.65-(x+5),24,zz-zb)
    forma=walec(r+.1,koniec_belki-x+2,x-1,0,zb,(1,0,0))
    mount=ob.cut(forma)
    # Dwa żebra i cienka powierzchnia klejenia, zamiast pełnego klocka.
    x0=x+5; x1=x+c*.65
    mount=mount.cut(pudlo(x0+5,-13,zb-1,max(1.,x1-x0-10),26,zz-zb-1.6)).removeSplitter()
    nn.append(_dodaj(z,'Łoże usterzenia',mount,mocny,2,(0,0,-12)))
    # Płaskie złącze dwóch połówek steru wysokości, na spodzie.
    most=pudlo(zaw+4,-13,zz-1.4,min(15.,x+c-zaw-6),26,1.4)
    stery.append(_dodaj(z,'Łącznik steru wysokości',most,mocny,2,(0,0,-10)))
    z.krok(nn,T('Sklej połówki statecznika na łożu, a statecznik pionowy wklej pod kątem prostym, wzmacniając styk taśmą. Skontroluj położenie względem płata.'))
    z.krok(stery,T('Sklej obie połówki steru wysokości spodnim łącznikiem. Przyklej taśmę zawiasową na obu sterach, pozostawiając szczelinę 0,5 mm. Przeprowadź próbę siły i swobody ruchu.'))
    return zaw,zaw_v

def _wyposazenie(w,z,naped,zaw,zaw_v,mocny,pelny=False,komplet=None):
    # Elementy na dnie kadłuba, serwa w jego środkowej części zamiast przy ogonie.
    W=w.szerokosc_kadluba; H=w.z_pod
    e=naped.silnik
    z0=H/2
    z.kupne.append(Kupne(e.nazwa,1,T('napęd'),walec(e.wymiary[0]/2,e.wymiary[2],-3-e.wymiary[2],0,z0,(1,0,0)),(-25,0,0),'Płyta silnika',e.masa_g))
    z.kupne.append(Kupne(naped.smiglo+' z piastą',1,T('dobierz zgodne śmigło, sprawdź prąd i prześwit'),masa_g=naped.masa_smigla_g,x_masy=-e.wymiary[2]-10))
    # Prawy i lewy serwomechanizm na wspólnych szynach. Pomiar obudowy wymagany.
    sx=w.xw+30
    komplet=komplet or Komplet()
    serwo=komplet.serwo
    a,b,h=serwo.wymiary
    # Szyny stoją pod uszami serwa: dla SG90 wychodzi dawne ±14 mm i odstęp 10,5 mm od osi.
    rozstaw=serwo.uszy/2-2.25; bok=b/2+4.4
    if 2*bok+b>W-2*SCIANKA_POD:
        raise ValueError(T('Dwa serwa tej grubości nie mieszczą się obok siebie w kadłubie szkolnego; wybierz węższe serwo.'))
    for i,sg in enumerate((-1,1),1):
        sy=sg*bok; sz=SCIANKA_POD+1.2
        bryla=pudlo(sx-a/2,sy-b/2,sz,a,b,h)
        z.kupne.append(Kupne(serwo.nazwa,1,T('ster kierunku/wysokości'),bryla,(0,0,25),'Kadłub',serwo.masa_g))
        for k,dx in enumerate((-rozstaw,rozstaw),1):
            s=pudlo(sx+dx-2.5,sy-b/2-1.4,SCIANKA_POD,5,b+2.8,serwo.pod_uszami).cut(walec(.9,5,sx+dx,sy,SCIANKA_POD+serwo.pod_uszami-4,(0,0,1)))
            _dodaj(z,f'Szyna serwa {i}/{k}',s,mocny,2,(0,0,10))
        # Popychacz prowadzony osłoniętym przewodem na zewnątrz belki;
        # punkt końcowy jest docelowym miejscem dźwigni, bez pozorowania kinematyki.
        xkon=zaw+15 if i==1 else zaw_v+15
        dl=xkon-sx
        z.kupne.append(Kupne(f'Popychacz Bowdena, ok. {dl+30:.0f} mm',1,T('przymocuj osłonę do belki; dobierz dźwignie i sprawdź wychylenia'),masa_g=.023*(dl+30),x_masy=(sx+xkon)/2))
    # ESC i odbiornik przed serwami, w oddzielnych zatokach. Bateria może się
    # przesuwać w wolnej przestrzeni przed nimi; uwzględniamy rzeczywiste gabaryty.
    reg,rx=naped.regulator,komplet.odbiornik
    xrx=sx-20-rx.wymiary[0]/2
    xreg=xrx-rx.wymiary[0]/2-5-reg.wymiary[0]/2
    for el,cx in ((reg,xreg),(rx,xrx)):
        a,b,h=el.wymiary
        z.kupne.append(Kupne(el.nazwa,1,T('przyklej rzepem do dna'),pudlo(cx-a/2,-b/2,SCIANKA_POD+1.8,a,b,h),(0,0,25),'Kadłub',el.masa_g))
    bat=naped.akumulator; a,b,h=bat.wymiary
    xmin=9+a/2; xmax=xreg-reg.wymiary[0]/2-5-a/2
    if xmax<xmin or b>W-2*SCIANKA_POD-2 or h>H-3:
        raise ValueError(T('Akumulator, regulator i odbiornik nie mieszczą się w komorze szkolnego; zwiększ długość lub wybierz mniejszy napęd.'))
    m,x=fizyka.srodek_masy(analiza.masy_zestawu(z))
    bx=max(xmin,min(xmax,(w.x_docelowy*(m+bat.masa_g)-m*x)/bat.masa_g))
    z.kupne.append(Kupne(bat.nazwa,1,T('przesuwaj przy wyważaniu'),pudlo(bx-a/2,-b/2,SCIANKA_POD+.4,a,b,h),(0,0,30),'Kadłub',bat.masa_g))
    z.kupne.extend([Kupne('Dźwignia steru z fabrycznym mocowaniem',2,T('dopasuj do steru i sprawdź siłę mocowania'),masa_g=1.,x_masy=w.l-20),
                    Kupne('Taśma zawiasowa, rzep i śruby',1,T('elementy montażowe; zważ gotowy model'),masa_g=7.,x_masy=w.xw)])
    z.krok(tuple(n.nazwa for n in z.czesci if n.nazwa.startswith('Szyna serwa')),
           T('Osadź serwa na szynach i przykręć uszami. Zamocuj Bowdeny wzdłuż belki, przyklej fabryczne dźwignie do sterów, zmierz wychylenia i sprawdź, czy napęd nie zacina się.'))
    return bx

def zbuduj(p):
    l,b,h=p.wymiary_modelu()
    klucz='mt2204_3s' if p.naped=='auto' else p.naped
    komplet=p.komplet()
    naped=komplet.naped_o_kluczu(klucz)
    szer=max(50.,naped.akumulator.wymiary[1]+9,naped.regulator.wymiary[1]+9)
    pelny=p.konstrukcja=="szkolny_pelny"
    limit=max(p.pole_mm[:2])-2 if pelny and p.podzial else float("inf")
    w=UkladSzkolny(l,b,h,p.natarcie_procent,szer,limit)
    z=Zestaw()
    druk_k=klucz_materialu('jawny',p.material_kadluba); druk_s=klucz_materialu('jawny',p.material_skrzydel)
    druk_o=klucz_materialu('jawny',p.material_ogona); mocny=klucz_materialu('jawny_mocny',p.material_mocowan)
    outer,zg,skrzydla,dane_lotek=_wing(w,z,p.podzial,p.pole_mm,p.skora_mm,p.luz_mm,druk_s,mocny,pelny,komplet.serwo)
    _pod(w,z,naped,p.podzial,p.pole_mm,p.luz_mm,druk_k,mocny)
    _siodlo(w,z,outer,zg,mocny)
    koniec=_belka(w,z,p.podzial,p.pole_mm,p.luz_mm,druk_k,mocny)
    zaw,zaw_v=_ogon(w,z,koniec,p.podzial,p.pole_mm,druk_o,mocny)
    dane_podwozia=None
    if pelny and p.podwozie:
        from .szkolny_podwozie import dodaj
        dane_podwozia=dodaj(w,z,naped,koniec,mocny)
    bx=_wyposazenie(w,z,naped,zaw,zaw_v,mocny,pelny,komplet)
    z.krok(skrzydla,T('Połącz płat z kadłubem na gumach, sprawdź kąt wzniosu 6° na każdej stronie, symetrię i położenie środka ciężkości.'))
    k=SimpleNamespace(x_lica=0.,x0=8.)
    z.lot=analiza.policz(w,k,z,naped,RURA_WEGLOWA,SimpleNamespace(x=bx),WZNIOS_STOPNIE,True)
    z.lot.update({'wariant':'szkolny','wznios_stopnie':WZNIOS_STOPNIE,'naped_klucz':klucz,'rura':RURA_WEGLOWA,
                  'stery':[(T('Ster wysokości'),15,(w.l-zaw)*math.sin(math.radians(15))),(T('Ster kierunku'),20,(w.l-zaw_v)*math.sin(math.radians(20)))]})
    if pelny:
        z.lot.update({'lotki':dane_lotek,'podwozie':dane_podwozia})
        z.lot['stery'].append(('Lotki',15,dane_lotek[0]['cieciwa_mm']*math.sin(math.radians(15))))
    z.uwagi.extend(z.lot['uwagi'])
    z.uwagi.extend([naped.uwaga,(T('Szkolny pełny: cztery funkcje sterowania, cztery serwa, z podwoziem lub bez według wyboru. ') if pelny else T('Szkolny to prototyp trzykanałowy bez lotek i podwozia. '))+T('Masa z rzeczywistych objętości CAD nie obejmuje podpór; zważ wydruki. Łącznik V, belkę, mocowanie płata i zawiasy trzeba sprawdzić statycznie. Nie zweryfikowano kinematyki zakupionych dźwigni i Bowdenów. Nie przystępuj do oblotu bez prób.')])
    if pelny and not naped.udzwignie(z.lot['masa_g']):
        z.uwagi.append(T('Ciąg katalogowy poniżej 0,6 ciężaru. Zapas ciągu mały; nie uznawaj tego za dobór gotowego napędu. Zmierz własny zestaw i zweryfikuj moc oraz BEC.'))
    if p.kolki:
        z.uwagi.append(T('Szkolny ma własne tuleje i łączniki; ogólne kołki podziału nie są używane.'))
    if p.podzial:
        # Szybka kontrola gabarytów bez siatkowania. Orientacja szczegółowa w eksporcie.
        for c in z.czesci:
            a=sorted(wymiary(c.ksztalt)); pp=sorted(p.pole_mm)
            if any(x>y+.05 for x,y in zip(a,pp)):
                raise ValueError(T("Część {0} nie mieści się w polu drukarki; zmniejsz wymiary lub użyj większej drukarki.").format(Tn(c.nazwa)))
    return z
