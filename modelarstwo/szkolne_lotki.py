"""Lotki szkolnego: wycięcie z końcowego segmentu, osobna skorupa i mocowanie serwa."""
import math
import Part
from .bryly import V,pudlo,walec,scal
from .zestaw import Kupne
from .wyposazenie import SERWO
from .jezyk import T

# Siodło z kanałami na opaski ma stałe wymiary; większe serwo nie oprze się na nim całe.
NAJWIEKSZE_SERWO = (24.0, 13.0)
from . import profile

UDZIAL_CIEC_V = .73
SZCZELINA = 1.2

def _linia(a,b,r):
    a,b=V(*a),V(*b)
    return Part.makeCylinder(r,(b-a).Length,a,b-a)

def _profil_w(w,t):
    return profile.przeswit(profile.z_gruboscia_splywu(profile.naca4('2415',50),1.2/w.c),t)

def dodaj(w,z,znak,strona,a,b,zg,pelny,bryla,outer,inner,wykonaj_face,druk,mocny,serwo=None):
    """Wycięcie lotki końcowego segmentu. Zawias taśmowy przy górnym poszyciu."""
    xh=w.xw+UDZIAL_CIEC_V*w.c
    start=max(a+4,b-.37*w.b/2); stop=b-7.
    if stop-start<45: raise ValueError(T('Za krótki segment na lotkę. Zwiększ pole lub rozpiętość.'))
    dl=stop-start
    y0=znak*start; y1=znak*stop
    # Zachowane oba końce segmentu; szczeliny boczne 0,7 mm na stronę.
    slot=pudlo(xh,min(y0,y1)-.7,0,w.c,dl+1.4,w.h*2)
    przed= bryla.cut(slot)
    # Zamknięcie tylnej części płata – cienka ścianka na całej osi zawiasu.
    belka=pelny.common(pudlo(xh-.85,min(y0,y1)-.7,0,.85,dl+1.4,w.h*2))
    przed=przed.fuse(belka).removeSplitter()
    # Wycięta lotka ma własne poszycie oraz fazowany nos, umożliwiający ruch w dół.
    _,g=_profil_w(w,UDZIAL_CIEC_V)
    ztop=g*w.c; zdol=-.20*w.c
    xlocal=UDZIAL_CIEC_V*w.c
    kraw=[(xlocal+SZCZELINA,ztop+20),(w.c+3,ztop+20),(w.c+3,zdol),
          (xlocal+SZCZELINA+(ztop-zdol)*math.tan(math.radians(28)),zdol),
          (xlocal+SZCZELINA,ztop)]
    d=V(0,znak*dl,dl*w.skos)
    forma=wykonaj_face(kraw,w.xw,y0,zg+start*w.skos).extrude(d)
    s=pelny.common(forma)
    dl2=dl-2.4; y=znak*(start+1.2)
    wn=wykonaj_face(inner,w.xw,y,zg+(start+1.2)*w.skos).extrude(V(0,znak*dl2,dl2*w.skos))
    wn=wn.common(pudlo(xh+4,min(y0,y1),0,w.c,dl,w.h*2))
    yc=znak*(start+dl*.40); t=abs(yc)
    xhorn=xh+9.; zz=zg+t*w.skos+_profil_w(w,(xhorn-w.xw)/w.c)[0]*w.c
    # Lokalna podkładka nad spodem poszycia umożliwia montaż dźwigni.
    wzm=s.common(pudlo(xhorn-4,yc-4,zz-1,8,8,3.8))
    lotka=s.cut(wn).fuse(wzm).removeSplitter()
    if not lotka.isValid() or len(lotka.Solids)!=1: raise ValueError(T('Niepoprawna lotka ')+strona)
    naz='Lotka '+strona
    z.dodaj(naz,lotka,druk=druk,pion=1,rozsun=(15,znak*15,12),kolor=(.15,.42,.67))
    # Próba przegubu geometryczna: oś w szczelinie, wzdłuż wzniosu.
    os=V(0,znak,w.skos); pocz=V(xh+.5,y0,zg+start*w.skos+ztop)
    dopuszczalne=[]
    for kat in (-15,15):
        tmp=lotka.copy(); tmp.rotate(pocz,os,kat)
        wsp=tmp.common(przed)
        dopuszczalne.append(not wsp.Solids or wsp.Volume<.05)
    if not all(dopuszczalne):
        z.uwagi.append(T("Lotka {0}: nie potwierdzono swobodnego ruchu ±15° w CAD. Sprawdź szczelinę i fazę przed drukiem.").format(strona))
    # Zewnętrzny, wymienny adapter serwa: zachowuje skorupę i dźwigar,
    # niewielkie wystawanie pod skrzydłem w zamian za łatwe serwisowanie.
    xc=w.xw+.48*w.c
    dp,_=_profil_w(w,.54)
    zp=zg+t*w.skos+dp*w.c
    # Stopa dopasowana do obrysu dolnego; od spodu dwa uszy mocujące serwo.
    zbase=zp-6.
    pod=pudlo(xc-16,yc-20,zbase,32,40,13).cut(pelny)
    # Zostaw tylko materiał pod dolną skórą – unikamy czapki na górze.
    pod=pod.common(pudlo(xc-16,yc-20,zbase,32,40,8.5)).removeSplitter()
    # Dwa przelotowe kanały na opaski 2,5 mm, dostępne po przyklejeniu siodła.
    pod=pod.cut([pudlo(xc-17,yc+dy-1.6,zbase+.5,34,3.2,1.25) for dy in (-7,7)]).removeSplitter()
    if not pod.isValid() or len(pod.Solids)!=1: raise ValueError(T('Niepoprawne siodło serwa lotki.'))
    n='Siodło serwa lotki '+strona
    z.dodaj(n,pod,druk=mocny,pion=2,rozsun=(0,0,-20))
    # Gabaryt serwa SG90 w pozycji leżącej (wysokość 12,2 mm), uszy na przedłużeniu osi y.
    serwo=serwo or SERWO
    a1,b1,h1=serwo.wymiary
    if a1>NAJWIEKSZE_SERWO[0] or b1>NAJWIEKSZE_SERWO[1]:
        raise ValueError(T('Siodło lotki szkolnego mieści serwo klasy 9 g (do 24×13 mm). Wybierz mniejsze serwo.'))
    servo=pudlo(xc-h1/2,yc-a1/2,zbase-b1,h1,a1,b1)
    z.kupne.append(Kupne(serwo.nazwa,1,T('lotka, położenie leżące; mocowanie dwiema opaskami'),servo,(0,0,-18),n,serwo.masa_g))
    # Własna dźwignia z podstawą dopasowaną do rzeczywistej powierzchni lotki.
    stopa=pudlo(xhorn-4,yc-4,zz-2,8,8,4).cut(s)
    zebro=pudlo(xhorn-3,yc-.9,zz-12,6,1.8,11)
    horn=stopa.fuse(zebro).cut(walec(.8,3,xhorn,yc-1.5,zz-9)).removeSplitter()
    hn='Dźwignia lotki '+strona
    if not horn.isValid() or len(horn.Solids)!=1: raise ValueError(T('Niepoprawna dźwignia lotki.'))
    z.dodaj(hn,horn,druk=mocny,pion=1,rozsun=(0,0,-12))
    pa=(xc+h1/2+2,yc-2.6,zbase-b1+3)
    pb=(xhorn,yc-2.6,zz-9); pc=(xhorn,yc+1.5,zz-9)
    dlrod=(V(*pb)-V(*pa)).Length+(V(*pc)-V(*pb)).Length
    rod=scal([_linia(pa,pb,.6),_linia(pb,pc,.6),Part.makeSphere(.6,V(*pb))])
    z.kupne.append(Kupne(f'Popychacz lotki Ø1,2 mm, ok. {math.ceil(dlrod+20)} mm',1,
        T('pozycja nominalna; dopasuj końcówki do dźwigni i orczyka'),rod,(0,0,-10),hn,2.))
    z.kupne.append(Kupne('Opaska zaciskowa 2,5 mm',2,T('przełóż przez kanał siodła i wokół serwa'),masa_g=.4,x_masy=xc))
    z.kupne.append(Kupne('Przewód przedłużający serwo lotki',1,T('poprowadź pod płatem, przymocuj taśmą; złącze przy nasadzie'),masa_g=4.,x_masy=xc))
    z.krok((naz,n,hn),T('Przyklej adapter od spodu płata. Osadź serwo na leżąco i zamocuj dwiema opaskami przez kanały. Wklej taśmowy zawias wzdłuż górnej krawędzi. Przyklej dźwignię na wzmocnieniu, dopasuj popychacz do orczyka; sprawdź swobodny ruch i neutralność.'))
    return przed,{'strona':strona,'rozpietosc_mm':dl,'cieciwa_mm':w.c*(1-UDZIAL_CIEC_V)-SZCZELINA,'proba_15_stopni':all(dopuszczalne)}
