"""Wymienne podwozie szkolnego: kupowane koła i sprężynowy drut, drukowane uchwyty."""
from math import atan2, ceil, cos, degrees, pi, sin, tan, radians
import Part
from .bryly import V, pudlo, walec, scal
from .zestaw import Kupne
from .granice import wymiary
from .jezyk import T

def _pret(a,b,r):
    a,b=V(*a),V(*b)
    return Part.makeCylinder(r,(b-a).Length,a,b-a)

def _drut(punkty,r):
    dl=sum((V(*a)-V(*b)).Length for a,b in zip(punkty,punkty[1:]))
    s=scal([*[_pret(a,b,r) for a,b in zip(punkty,punkty[1:])],
            *[Part.makeSphere(r,V(*p)) for p in punkty[1:-1]]])
    return s,dl,dl*pi*r*r*.00785

def dodaj(w,z,naped,koniec_belki,druk):
    """Podwozie typu taildragger. Uchwyt przyklejany do płaskiego dna, goleń wyjmowana."""
    x=w.x_docelowy-.065*w.l
    szer=min(w.szerokosc_kadluba-12,36.)
    r=1.5; rowek_z=-4.
    z_ziemi=min(-45., w.z_pod/2-naped.smiglo_mm/2-22.)
    rk=25.; z_osi=z_ziemi+rk; yk=max(.10*w.b,szer/2+27.)
    # Dwie śruby z nakrętkami od spodu; wklejane gniazda w podstawie nie przechodzą przez kadłub.
    podst=pudlo(x-17,-szer/2,-4,34,szer,4)
    pok=pudlo(x-17,-szer/2,-8,34,szer,4)
    row=walec(r+.15,szer+2,x,-szer/2-1,rowek_z)
    otw=[walec(1.6,9,x+d,0,-8.5,(0,0,1)) for d in (-10,10)]
    podst=podst.cut([row,*otw]); pok=pok.cut([row,*otw])
    names=[]
    for n,s in [('Siodło podwozia szkolnego',podst),('Nakładka podwozia szkolnego',pok)]:
        if not s.isValid() or len(s.Solids)!=1: raise ValueError(T('Niepoprawne podwozie.'))
        z.dodaj(n,s,druk=druk,pion=2,rozsun=(0,0,-18));names.append(n)
    pts=[(x,-yk-9,z_osi),(x,-yk+8,z_osi),(x,-szer/2-3,rowek_z),
         (x,szer/2+3,rowek_z),(x,yk-8,z_osi),(x,yk+9,z_osi)]
    s,dl,m=_drut(pts,r)
    z.kupne.append(Kupne(f'Drut sprężynowy Ø3 × {ceil(dl)} mm',1,T('wygiąć według rzutu czołowego; zachować promienie gięcia'),s,(0,0,-22),names[0],m))
    for znak in (-1,1):
        a=znak*yk-6
        k=walec(rk,12,x,a,z_osi).cut(walec(1.65,14,x,a-1,z_osi))
        z.kupne.append(Kupne('Koło piankowe Ø50×12 mm, otwór Ø3',1,T('zabezpieczyć pierścieniem'),k,(0,znak*20,0),names[0],12.))
    z.kupne.append(Kupne('Śruba M3 do podwozia z nakrętką',2,T('nakrętki w gniazdach siodła przed przyklejeniem'),masa_g=2.,x_masy=x))
    # Gniazda nakrętek otwarte od strony dna; przed montażem wkleić nakrętki.
    for c in z.czesci:
        if c.nazwa==names[0]:
            gniazda=[]
            for d in (-10,10):
                prom=5.75/(2*cos(pi/6))
                pkt=[V(x+d+prom*cos(i*pi/3),prom*sin(i*pi/3),-2.5) for i in range(6)]
                gniazda.append(Part.Face(Part.makePolygon(pkt+[pkt[0]])).extrude(V(0,0,2.5)))
            c.ksztalt=c.ksztalt.cut(gniazda).removeSplitter()
    # Obejma belki ogonowej ma otwór na oś kupowanego kółka ogonowego.
    xt=koniec_belki-15.; zb=w.z_belki; rt=w.r_belki
    rkt=12.5; zt_ziemi=z_ziemi+(xt-x)*tan(radians(6.))
    zt_osi=zt_ziemi+rkt
    zt_osi=min(zt_osi,zb-rt-rkt-3.)
    # Dolne siodło przyklejane do belki, nie koliduje z górnym łożem usterzenia.
    a=walec(rt+1.6,14,xt-7,0,zb,(1,0,0)).cut(walec(rt+.15,16,xt-8,0,zb,(1,0,0)))
    # Łapa kieruje drut w dół – szczelina na wklejany odcinek Ø2.
    a=a.common(pudlo(xt-7,-rt-2,zb-rt-2,14,2*rt+4,rt+2))
    stop=pudlo(xt-3,-3,zb-rt-7,6,6,6)
    a=a.fuse(stop).removeSplitter()
    a=a.cut(walec(1.15,7,xt,0,zb-rt-7,(0,0,1)))
    n='Obejma kółka ogonowego'
    if not a.isValid() or len(a.Solids)!=1: raise ValueError(T('Niepoprawna obejma kółka ogonowego.'))
    z.dodaj(n,a,druk=druk,pion=0,rozsun=(0,0,-16));names.append(n)
    pts=[(xt,0,zb-rt-1.2),(xt,0,zt_osi),(xt,9,zt_osi)]
    s,dl,m=_drut(pts,1.)
    z.kupne.append(Kupne(f'Drut sprężynowy Ø2 × {ceil(dl)} mm',1,T('wklej w obejmę; koło zabezpiecz pierścieniem'),s,(0,0,-18),n,m))
    k=walec(rkt,6,xt,2,zt_osi).cut(walec(1.15,8,xt,1,zt_osi))
    z.kupne.append(Kupne('Koło ogonowe Ø25×6 mm',1,T('otwór Ø2 mm; kółko stałe, niekierowane'),k,(0,15,0),n,3.))
    z.kupne.append(Kupne('Pierścień zatrzymujący koło',3,'2× Ø3 i 1× Ø2 mm',masa_g=1.,x_masy=x))
    z.krok(names,T('Wklej nakrętki w siodło i przyklej je do płaskiego dna. Włóż sprężynowy drut w rowek i przykręć nakładkę. Przyklej dolne siodło do belki przed zamocowaniem usterzenia. Załóż koła, sprawdź prześwit śmigła pod obciążeniem i mocowanie przy próbie naziemnej.'))
    z.uwagi.append(T('Podwozie wymienne: główne koła piankowe, stałe kółko ogonowe oraz drut sprężynowy. Nie potwierdzono wytrzymałości mocowań ani ugięcia przy lądowaniu.'))
    return {'przeswit_smigla_mm':w.z_pod/2-naped.smiglo_mm/2-z_ziemi,
            'rozstaw_kol_mm':2*yk,'x_osi_glownej_mm':x,
            'kat_postojowy_stopnie':degrees(atan2(zt_osi-rkt-z_ziemi,xt-x))}
