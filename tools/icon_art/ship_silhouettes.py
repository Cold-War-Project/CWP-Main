"""Side-view silhouettes for the ship types, drawn from scratch (no outside pictures).

ship_silhouettes.py <out dir>: one PNG per ship type, coloured by ship group, and group_<x>.png emblems. Units: x 0..170, y 0..30 upwards, waterline at y 4.
Lengths follow the real classes roughly, so a corvette is visibly smaller than a carrier."""
import sys,os
import cv2
import numpy as np
from PIL import Image,ImageDraw
S=16; W,H=170,30
class Ship:
    def __init__(s): s.im=Image.new('L',(W*S,H*S)); s.d=ImageDraw.Draw(s.im)
    def poly(s,*p,fill=255): s.d.polygon([(x*S,(H-y)*S) for x,y in p],fill=fill)
    def line(s,a,b,w=.5,fill=255): s.d.line([(a[0]*S,(H-a[1])*S),(b[0]*S,(H-b[1])*S)],fill=fill,width=max(1,int(w*S)))
    def disc(s,x,y,r,fill=255): s.d.ellipse([(x-r)*S,(H-y-r)*S,(x+r)*S,(H-y+r)*S],fill=fill)
    def hull(s,x0,x1,deck=8,bow=10,rake=6,flare=0):
        "stern at x0, bow at x1"
        s.poly((x0+1,2),(x1-rake,2),(x1-rake*.45,4.5),(x1,bow),(x1-rake*2.2,deck+(bow-deck)*.35),(x1-rake*4,deck),(x0,deck),(x0-flare,deck-1))
        s.line((x0+1,4),(x1-rake*.6,4),.22,0)
    def box(s,x,w,y,h,sl=0,sr=None): sr=sl if sr is None else sr; s.poly((x,y),(x+w,y),(x+w-sr,y+h),(x+sl,y+h))
    def windows(s,x,w,y): s.line((x,y),(x+w,y),.35,0)
    def pole(s,x,y,h,yards=2,lean=0):
        s.line((x,y),(x+lean,y+h),.45)
        for i in range(yards): k=(i+1.2)/(yards+1); s.line((x+lean*k-1.6+i*.4,y+h*k),(x+lean*k+1.6-i*.4,y+h*k),.3)
    def lattice(s,x,w,y,h,top=.35):
        a,b,c,d=(x,y),(x+w,y),(x+w*(.5+top/2),y+h),(x+w*(.5-top/2),y+h); s.line(a,d,.4); s.line(b,c,.4); n=3
        for i in range(n+1):
            k=i/n; l=lambda k:(a[0]+(d[0]-a[0])*k,y+h*k); r=lambda k:(b[0]+(c[0]-b[0])*k,y+h*k); s.line(l(k),r(k),.3)
            if i<n: s.line(l(k),r(k+1/n),.25); s.line(r(k),l(k+1/n),.25)
    def radar(s,x,y,w=3): s.poly((x-w/2,y),(x+w/2,y+.5),(x+w/2,y+1.7),(x-w/2,y+1.2)); s.line((x,y-2),(x,y+.6),.5)
    def funnel(s,x,w,y,h,lean=-.8): s.poly((x,y),(x+w,y),(x+w+lean,y+h),(x+lean,y+h)); s.line((x+lean,y+h-.8),(x+w+lean,y+h-.8),.25,0)
    def gun(s,x,y,z=1,to=1,n=1):
        "turret at x, barrel towards the bow (1) or stern (-1)"
        s.box(x-1.1*z,2.2*z,y-1.4,1.5)
        s.poly((x-1.7*z,y),(x+1.7*z,y),(x+(1.5 if to>0 else 1)*z,y+1.6*z),(x-(1 if to>0 else 1.5)*z,y+1.6*z)); s.line((x,y+.95*z),(x+to*5*z,y+1.55*z),.45*z**.5)
    def rail(s,x,y,to=1,z=1): s.box(x-.8*z,1.6*z,y,1.2*z); s.line((x-to*1.5*z,y+1*z),(x+to*2.8*z,y+2.9*z),.75*z); s.line((x-to*.8*z,y+2.2*z),(x-to*1.6*z,y+1.2*z),.9*z)
    def canisters(s,x,y,to=1): [s.poly((x+i*1.2,y),(x+i*1.2+.9,y),(x+i*1.2+.9+to*2.2,y+2.3),(x+i*1.2+to*2.2,y+2.3)) for i in range(2)]
    def cells(s,x,w,y): s.box(x,w,y,.7); [s.line((x+.6+i,y+.7),(x+.6+i,y+.1),.18,0) for i in range(int(w-.5))]
    def heli(s,x,y,z=1): s.disc(x+1.2*z,y+1.2*z,1.05*z); s.poly((x-3.6*z,y+1.4*z),(x+1*z,y+.6*z),(x+1*z,y+2*z)); s.line((x-3.6*z,y+1*z),(x-3.6*z,y+2.4*z),.35); s.line((x-2.4*z,y+2.7*z),(x+4.4*z,y+2.7*z),.3)
    def jet(s,x,y,z=1): s.poly((x,y+.5*z),(x+5*z,y+.7*z),(x+6.4*z,y+1*z),(x+4*z,y+1.6*z),(x+.4*z,y+1.5*z)); s.poly((x+.1*z,y+1.2*z),(x+1.3*z,y+1.2*z),(x+.6*z,y+3*z),(x-.2*z,y+3*z))
    def prop(s,x,y,z=1): s.poly((x,y+.8*z),(x+4.2*z,y+.9*z),(x+4.2*z,y+2*z),(x+2*z,y+2.2*z),(x,y+1.2*z)); s.poly((x-.2*z,y+1*z),(x+.8*z,y+1*z),(x+.1*z,y+2.4*z)); s.line((x+4.4*z,y+.2*z),(x+4.4*z,y+2.7*z),.25)
    def flat(s,x0,x1,y=11,ski=False,angled=False):
        "carrier hull and flight deck"
        s.poly((x0+4,2),(x1-10,2),(x1-5,5),(x1-2,y-1),(x1,y),(x0,y),(x0+1,y-2)); s.box(x0,x1-x0,y-.6,1); s.line((x0+4,4),(x1-7,4),.22,0)
        for x in np.arange(x0+10,x1-16,9): s.d.rectangle([x*S,(H-7.6)*S,(x+4.5)*S,(H-6)*S],fill=0)
        if ski: s.poly((x1-13,y),(x1,y),(x1+1,y+2.6),(x1-1,y+2.4))
        if angled: s.poly((x0+20,y-.6),(x0+60,y-.6),(x0+50,y-2.6),(x0+26,y-2.6))
def sub(s,x0,x1,r,sail,missiles=0,old=False):
    n=80; T=np.linspace(0,1,n); up=r*np.where(T>.88,np.sqrt(np.clip(1-((T-.88)/.12)**2,0,1)),np.clip(np.sin(np.clip(T/.36,0,1)*np.pi/2),0,1)**.8); X=x0+(x1-x0)*T; c=8
    s.poly(*[(a,c+b) for a,b in zip(X,up)],*[(a,c-b) for a,b in zip(X[::-1],up[::-1])])
    L=x1-x0; s.poly((x0+L*.03,c),(x0+L*.085,c),(x0+L*.07,c+r*1.35),(x0+L*.03,c+r*1.35)); s.poly((x0+L*.03,c),(x0+L*.085,c),(x0+L*.07,c-r*1.25),(x0+L*.03,c-r*1.25)); s.line((x0-.6,c-r*.8),(x0-.6,c+r*.8),.8)
    q=x0+L*sail; s.poly((q-L*.065,c+r*.8),(q+L*.055,c+r*.8),(q+L*.045,c+r+4.6),(q-L*.05,c+r+4.6)); s.line((q,c+r+4),(q,c+r+8),.45); s.line((q+1.8,c+r+4),(q+1.8,c+r+7),.4); s.line((q-2,c+r+3),(q+5.5,c+r+3),.7)
    if old: s.poly((x0+L*.12,c+r*.5),(x1-L*.06,c+r*.5),(x1-L*.035,c+r+1.2),(x0+L*.14,c+r+.6)); s.gun(q+L*.13,c+r+.8,.7)
    if missiles:
        s.poly((q-L*.42,c+r*.6),(q-L*.05,c+r*.6),(q-L*.06,c+r+1.5),(q-L*.38,c+r+1.5))
        for i in range(missiles): x=q-L*.36+i*L*.29/missiles; s.line((x,c+r+1.1),(x+L*.17/missiles,c+r+1.1),.5,0)
T={}
def ship(f): T[f.__name__]=f; return f
@ship
def supply_ship(s):
    s.hull(28,142,9,12); s.box(34,15,9,7); s.windows(35,13,14.4); s.funnel(37,4,16,4)
    for x in (62,84,106): s.line((x,9),(x,20),.8); s.line((x,18.5),(x-8,12),.45); s.line((x,18.5),(x+8,12),.45); s.box(x+5,9,9,1.6)
    s.pole(47,16,7)
@ship
def underway_replenishment_ship(s):
    s.hull(16,154,9.5,13); s.box(22,20,9.5,8); s.windows(24,17,15.8); s.funnel(26,5,17.5,4); s.pole(39,17.5,6.5); s.box(128,11,10,7); s.windows(129,9,15.4); s.pole(133,17,6); s.heli(17,9.5,.9)
    for x in (56,72,88,104): s.line((x,9.5),(x,22),.9); s.line((x+6,9.5),(x+6,22),.9); s.line((x-1,21.5),(x+7,21.5),1); s.line((x,17),(x+6,21),.35); s.line((x+6,17),(x+10,12.5),.4)
@ship
def landing_ship(s):
    s.poly((36,2),(128,2),(136,5),(137,12.5),(131,12.5),(127,9),(36,9)); s.line((37,4),(133,4),.22,0); s.box(42,24,9,6); s.windows(44,20,13.4); s.box(47,13,15,4.5); s.pole(54,19.5,6); s.line((130,12),(130,21),.8); s.line((137,12),(137,21),.8); s.line((130,20.6),(137,20.6),.7)
    for x in (76,88,100,112): s.box(x,8,9,2.2,1); s.box(x+2,3.5,11.2,1.2,.4); s.line((x+5,11.9),(x+9.4,12.2),.3)
@ship
def troopship(s):
    s.hull(22,148,10,14); s.box(44,74,10,3.2); s.box(50,62,13.2,3); s.windows(52,58,14.9); s.windows(46,70,11.8); s.box(96,13,16.2,4); s.windows(97,11,18.6); s.funnel(72,7,16.2,7.5); s.pole(34,10,14); s.pole(130,11,13)
    for x in (54,60,84,90): s.poly((x,17),(x+4.6,17),(x+4,16),(x+.6,16))
@ship
def escort_carrier(s): s.flat(30,140,11); s.box(98,10,11.5,5); s.windows(99,8,15); s.lattice(101,4,16.5,8); s.radar(103,25.2); [s.prop(x,11.4) for x in (38,47,56,65)]
@ship
def fleet_carrier(s):
    s.flat(14,158,12); s.box(88,22,12.4,4.6); s.windows(90,18,15.8); s.funnel(90,8,17,5); s.box(102,7,17,3.5); s.lattice(101,5,20,6); s.radar(103.5,26.8); [s.prop(x,12.4) for x in (20,29,38,47,56)]; s.gun(83,12.4,.8,-1); s.gun(116,12.4,.8)
@ship
def supercarrier(s):
    s.flat(5,166,12,angled=True); s.box(66,16,12.4,7,0,.6); s.windows(67,14,17.6); s.box(70,9,19.4,2.6); s.pole(74.5,22,7.4,3); s.radar(70,22.6,4); [s.jet(x,12.4,1.05) for x in (12,22,32,42,96,108,120)]
@ship
def ultracarrier(s):
    s.flat(3,168,12,angled=True); s.poly((50,12.4),(63,12.4),(61,20.5),(53,20.5)); s.windows(52.5,9,18.4); s.poly((54,20.5),(60,20.5),(58.6,25),(55.4,25)); s.line((57,25),(57,29),.5); [s.jet(x,12.4,1.05) for x in (10,20,30,40,86,98,110,122)]; [s.poly((x,12.9),(x+7,12.9),(x+3,14.4)) for x in (134,144)]
@ship
def aviation_cruiser(s):
    s.hull(18,152,9.5,13); s.box(18,62,9.5,1.6); s.box(80,14,9.5,5); s.windows(81,12,13.4); s.funnel(82,8,14.5,5); s.box(96,17,9.5,7); s.windows(98,14,15); s.lattice(94,6,14.5,11); s.radar(104,18.5,4); s.pole(107,16.5,8); s.canisters(116,10); s.rail(126,10.3); s.gun(135,10.9); [s.heli(x,11.1) for x in (26,40)]; [s.jet(x,11.1,.95) for x in (52,64)]
@ship
def corvette(s): s.hull(54,116,7,10,4.5); s.box(78,16,7,4); s.windows(85,8,10); s.box(86,7,11,2.6); s.pole(88,13.6,7.5); s.funnel(78,3.6,11,3.6); s.gun(101,7.4,.85); s.gun(70,7,.65,-1); s.line((60,7),(60,9.4),.8)
@ship
def guided_missile_corvette(s): s.hull(54,116,7,10,4.5); s.box(76,19,7,4.4,1); s.windows(86,7,10.3); s.box(85,7,11.4,3,.6); s.lattice(83,4,14,7); s.radar(89,16); s.gun(103,7.5,.8); [s.canisters(x,7.2) for x in (62,69)]
@ship
def modern_corvette(s): s.hull(50,120,7.5,10,6); s.poly((70,7.5),(100,8),(94,13.5),(74,13.5)); s.windows(89,5,12.2); s.poly((80,13.5),(90,13.5),(87,20),(83,20)); s.line((85,20),(85,24),.45); s.gun(107,8.2,.75); s.cells(101,3.5,8); s.heli(58,7.5,.8)
@ship
def frigate(s): s.hull(40,130,7.8,10.5,5); s.box(70,34,7.8,3); s.box(90,11,10.8,3.8); s.windows(91,9,13.7); s.pole(94,14.6,10,3); s.funnel(78,5,10.8,5.4); s.gun(113,8.5); s.gun(106,10.8,.8); s.gun(62,7.8,.95,-1); s.pole(70,10.8,8); s.line((47,7.8),(47,10),1)
@ship
def guided_missile_frigate(s): s.hull(38,132,7.8,10.8,6); s.box(56,46,7.8,4); s.windows(92,8,14.8); s.box(88,13,11.8,4,.4,1); s.lattice(82,5,11.8,11); s.radar(93,18.5); s.funnel(66,6,11.8,4.4); s.rail(112,8.6); s.gun(76,11.8,.8); s.heli(44,7.8)
@ship
def modern_frigate(s): s.hull(34,136,8.2,11,7); s.poly((56,8.2),(108,8.8),(101,15),(60,15)); s.windows(95,6,13.6); s.poly((86,15),(97,15),(94,22),(89,22)); s.disc(91.5,23.2,2); s.poly((64,15),(76,15),(74,19),(66,19)); s.cells(109,7,8.7); s.gun(121,9.3,.95); s.heli(42,8.2); s.canisters(79,14.6)
@ship
def destroyer(s): s.hull(28,142,8,11.5,5); s.box(56,60,8,2.6); s.box(98,13,10.6,5.4); s.windows(99,11,15); s.pole(98,15,10,3); s.funnel(84,5.4,10.6,7.5); s.funnel(70,5.4,10.6,7.5); s.gun(127,9.4,1.1); s.gun(117,11,1.1); s.gun(58,10.6,1.1,-1); s.gun(46,8,1.1,-1); [s.line((x,11),(x+6,12),.9) for x in (76,90)]; s.pole(64,10.6,7)
@ship
def guided_missile_destroyer(s): s.hull(26,144,8.4,11.8,6); s.box(50,62,8.4,3); s.box(96,14,11.4,5.2,.4,1); s.windows(98,11,15.3); s.lattice(90,5,11.4,12.5); s.radar(101,18.4,4); s.funnel(78,7,11.4,6.6); s.lattice(70,5,11.4,10); s.radar(72.5,22.5,4); s.gun(125,9.5,1.1); s.gun(116,11.2,.9); s.rail(58,11.4,-1,1.15); s.rail(40,8.4,-1,1.15)
@ship
def modern_destroyer(s): s.hull(24,146,8.8,12,8); s.poly((48,8.8),(116,9.4),(108,17.6),(92,17.6),(88,14),(52,14)); s.windows(100,8,16); s.poly((90,17.6),(99,17.6),(94,27),(91.5,27)); [s.line((88.5,y),(98,y),.35) for y in (20.5,23)]; s.poly((72,14),(84,14),(81,20),(73,20)); s.poly((56,14),(67,14),(64,19),(57,19)); s.cells(116,9,9.4); s.gun(132,10,1.05); s.cells(46,6,14); s.heli(34,8.8)
@ship
def cruiser(s): s.hull(18,152,9,12.5,5.5); s.box(56,64,9,3); s.box(100,16,12,5.4); s.windows(102,12,16.2); s.box(103,9,17.4,3.4); s.pole(102,18,9.6,3); s.funnel(84,6.4,12,8); s.funnel(70,6.4,12,8); s.box(54,10,12,3); s.pole(62,12,11); s.gun(139,10.4,1.25); s.gun(127,12,1.25); s.gun(46,12,1.25,-1); s.box(43,7,9,3); s.gun(33,9,1.25,-1); [s.gun(x,12,.7) for x in (78,94)]
@ship
def guided_missile_cruiser(s): s.hull(16,154,9.2,13,6.5); s.box(42,76,9.2,3.4); s.box(98,17,12.6,7,.5,1); s.windows(100,13,18.2); s.lattice(88,7,12.6,14); s.radar(105,21.8,5); s.funnel(76,8,12.6,7); s.lattice(62,6,12.6,12); s.radar(65,26,5); s.rail(134,10.6,1,1.5); s.rail(124,12,1,1.3); s.rail(48,12.6,-1,1.4); s.gun(32,9.2,1.2,-1)
@ship
def modern_cruiser(s): s.hull(14,156,9.4,13,8); s.box(40,82,9.4,2.6); s.poly((94,12),(118,12),(114,21),(97,21)); s.windows(100,13,19.2); s.line((103,16.6),(108,16.6),2.4,0); s.pole(105,21,8,3); s.funnel(82,9,12,7,0); s.poly((52,12),(74,12),(72,20),(54,20)); s.line((59,16.4),(64,16.4),2.4,0); s.lattice(74,6,12,14); s.cells(121,9,10.4); s.gun(138,11,1.2); s.cells(38,9,12); s.gun(25,9.4,1.2,-1)
@ship
def battlecruiser(s): s.hull(8,162,9.6,13.5,6); s.box(46,74,9.6,3.6); s.box(98,17,13.2,7); s.windows(100,13,18.8); s.box(102,9,20.2,3); s.lattice(99,6,20,8.5); s.radar(109,24.6,5); s.funnel(78,9,13.2,8); s.lattice(62,7,13.2,13); s.radar(65.5,27,5); s.box(48,12,13.2,3); s.cells(122,16,11); s.gun(28,9.6,1.5,-1); s.canisters(116,13); s.gun(150,12,1.05); s.heli(12,9.6)
@ship
def battleship(s): s.hull(8,162,9.6,14,6); s.box(48,66,9.6,4); s.box(94,17,13.6,6); s.windows(96,13,18); s.poly((98,19.6),(107,19.6),(105,26),(100,26)); s.box(99.5,6,25.2,1.4); s.funnel(82,8,13.6,8.4); s.funnel(66,7,13.6,7.6); s.box(52,10,13.6,5); s.pole(60,18,9); s.gun(144,11.4,1.9); s.box(121,9,9.6,3.8); s.gun(126,13.2,1.9); s.gun(34,9.6,1.9,-1); [s.gun(x,13.6,.75) for x in (76,91)]
@ship
def arsenal_ship(s): s.hull(12,158,9.4,12,9); s.poly((30,9.4),(52,9.4),(48,17.5),(34,17.5)); s.windows(38,10,15.8); s.poly((37,17.5),(45,17.5),(43,23),(39,23)); s.box(56,78,9.4,1.6,.4); [s.cells(58+i*15.2,13,11) for i in range(5)]; [(s.line((x,11.4),(x,17.5),.9),s.poly((x-.45,17.5),(x+.45,17.5),(x,19.4)),s.poly((x-1.1,11.6),(x+1.1,11.6),(x,13.6))) for x in (80,110)]
@ship
def attack_submarine(s): sub(s,34,136,3.6,.56,old=True)
@ship
def diesel_electric_submarine(s): sub(s,40,130,4.6,.6)
@ship
def nuclear_attack_submarine(s): sub(s,22,148,5,.68)
@ship
def cruise_missile_submarine(s): sub(s,12,158,5.4,.76,missiles=8)
GROUP={'aviation':((236,214,96),(150,104,30)),'combatant':((158,194,246),(56,88,172)),'escort':((232,138,220),(142,50,114)),'auxiliary':((198,150,94),(116,74,40))}
MEMBERS={'aviation':'aviation_cruiser escort_carrier fleet_carrier supercarrier ultracarrier','combatant':'arsenal_ship battlecruiser battleship cruiser guided_missile_cruiser modern_cruiser',
    'escort':'corvette guided_missile_corvette modern_corvette frigate guided_missile_frigate modern_frigate destroyer guided_missile_destroyer modern_destroyer','auxiliary':'supply_ship underway_replenishment_ship landing_ship troopship',
    'submarine':'attack_submarine diesel_electric_submarine nuclear_attack_submarine cruise_missile_submarine'}
GROUP['submarine']=GROUP['escort']     # the vanilla torpedo craft colour
EMBLEM={'aviation':'fleet_carrier','combatant':'cruiser','escort':'destroyer','auxiliary':'supply_ship','submarine':'nuclear_attack_submarine'}
def emboss(m,colour):
    "coloured like the vanilla ship profiles: light top, dark waterline, relief light from above, thin dark edge"
    a=m.astype(np.float32)/255; h=a.shape[0]; ys=np.where(a.max(1)>.3)[0]; t=np.clip((np.arange(h,dtype=np.float32)-ys[0])/(ys[-1]-ys[0]),0,1)[:,None,None]
    c=np.float32(colour[0])*(1-t)+np.float32(colour[1])*t; b=cv2.GaussianBlur(a,(0,0),2.2); e=np.clip((np.roll(b,-3,0)-np.roll(b,3,0))*.9+(np.roll(b,-3,1)-np.roll(b,3,1))*.35,-.4,.4)[...,None]
    c=np.clip(c*(1+e)+np.maximum(e,0)*50,0,255); o=cv2.GaussianBlur(cv2.dilate(a,np.ones((7,7))),(0,0),1.2); al=o*.85+a*(1-o*.85)
    return Image.fromarray(np.dstack([c*(a/np.maximum(al,1e-3))[...,None],al*255]).clip(0,255).astype(np.uint8),'RGBA')
def draw(n): s=Ship(); T[n](s); return s.im
def small(im,size): return im.convert('RGBa').resize(size,Image.LANCZOS).convert('RGBA')
def profile(n,colour,px=1.8):
    "side view at px pixels per unit, all to the same scale, cropped to the ship; 66 pixels high"
    k=px*4/S; m=np.asarray(draw(n).resize((round(W*S*k),round(H*S*k)),Image.BOX)); xs=np.where(m.max(0)>60)[0]; m=np.pad(m[:,xs[0]:xs[-1]+1],((24,24),(16,16)))
    im=emboss(m,colour); return small(im,(-(-im.width//16)*4,66))
def category(n,colour):
    "104x104 emblem of a ship group: a shortened ship over two waves"
    d=draw(n); b=d.getbbox(); m=np.zeros((416,416),np.uint8); h=220; v=np.asarray(d.crop(b).resize((372,h),Image.BOX)); m[62:62+h,22:394]=v
    x=np.arange(416); yy=np.arange(416)[:,None]
    for y0 in (306,346): y=y0+11*np.sin(x/416*2*np.pi*4); m[(abs(yy-y)<9)&(x>20)&(x<396)]=255
    return small(emboss(m,colour),(104,104))
if __name__=='__main__':
    os.makedirs(sys.argv[1],exist_ok=True)
    for g,ns in MEMBERS.items():
        for n in ns.split(): profile(n,GROUP[g]).save(f'{sys.argv[1]}/{n}.png')
        category(EMBLEM[g],GROUP[g]).save(f'{sys.argv[1]}/group_{g}.png')
