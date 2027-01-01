# Szene 1: gemeinsamer Kameraweg fuer Schreibtisch und Flughafen. Weltkoordinaten in Metern um EC/NC, Tisch in Metern
import math,numpy as np
from mathutils import Vector,Matrix
from pyproj import Transformer
import os,json
SZ=os.environ.get('SZ','zuerich')       # Szene: zuerich | wind | see
CFG=dict(zuerich=dict(o=(2683600,1257400,3300.,420.),web='zuerich_web.jpg',handy='zuerich_handy.png',vor=None,xy=(.10,.09),b=(.30,.098)),
    wind=dict(o=(2567900,1225300,2500.,800.),web='wind_web.jpg',handy='wind_handy.png',vor='zuerich',xy=(.19,.10),b=(.38,.088)),
    see=dict(o=(2655000,1183300,2700.,480.),web='see_web.jpg',handy='see_handy.png',vor='wind',xy=(.19,.12),b=(.38,.100)))[SZ]
EC,NC,KM,BA=CFG['o'];R=.150;S=R/KM;ROT=Matrix.Rotation(math.radians(25),3,'Z');HUB=.030;PR=Vector((.40,-.19,.046+HUB))
me_,mn_=Transformer.from_crs(4326,2056,always_xy=True).transform(8.55337,47.46339)
px=[(655,222),(672,218),(700,262),(745,300),(800,360),(840,410),(880,440),(870,465),(830,470),(840,500),(855,515),(850,545),(800,565),(770,560),(735,500),(715,450),(640,430),(645,405),(715,410),(700,385),(680,330),(643,270)]
w=lambda a,b:(me_+(a-763)*1000/58-EC,mn_-(b-387)*1000/58-NC);ZONE=[w(a,b) for a,b in px]
tisch=lambda p:PR+ROT@Vector((p.x*S,p.y*S,(p.z-BA)*S));welt=lambda q:(lambda v:Vector((v.x/S,v.y/S,v.z/S+BA)))(ROT.inverted()@(q-PR))
ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(min(1,max(0,(x-a)/(b-a))))
# Drohne: Anflug von Suedwesten auf die Kante (735,500)-(715,450), Halt 45 m davor
A,B=Vector((*w(735,500),0)),Vector((*w(715,450),0));M=(A+B)/2;n=(B-A).normalized();n=Vector((-n.y,n.x,0));INN=Vector((*w(790,480),0))-M;n=n if n.dot(INN)>0 else -n
DIR=(n*.8+INN.normalized()*.4).normalized();HALT=M-n*45;HOEHE=BA+95
DX=6.      # so viel laenger ist jede Flugszene gegenueber der ersten Fassung
T_REIN,T_AN,T_STOP,T_RAUS,T_ZUR,ENDE=2.9,4.7,9.+DX,11.+DX,12.4+DX,21.+DX
if SZ!='zuerich':
    # Startpunkt, Richtung (Grad, Nord=0), Hoehe absolut
    e,n_,az,HOEHE=dict(wind=(2567240,1224905,52.,1322.),see=(2655610,1184700,203.,806.))[SZ];az=math.radians(az);DIR=Vector((math.sin(az),math.cos(az),0));T_STOP=ENDE;HALT=Vector((e-EC,n_-NC,0));ZONE=[]
BOE=[(7.4,.8),(9.6,-.8),(11.6,1.),(13.6,-1.),(15.2,.9)] if SZ=='wind' else []
def drohne(t):
    if SZ!='zuerich':
        v,st=dict(wind=(9.,.4),see=(11.,-2.6))[SZ];x=max(0,t-3.5);p=HALT+DIR*(v*x)+Vector((0,0,HOEHE+st*x+math.sin(t*1.3)*.12));q=Vector((DIR.y,-DIR.x,0))
        for t0,a in BOE:
            if t>t0:u=t-t0;p=p+q*(a*1.1*(1-math.exp(-3.5*u))*math.exp(-.9*u))-Vector((0,0,.45*math.sin(min(math.pi,2.6*u))*math.exp(-.6*u)))
        return p,-.10
    v=13.;t0=T_AN-1.2;D_=T_STOP-t0;x=min(max(t-t0,0),D_);br=1.9;s=v*(D_-br)+v*br/2;l=v*x if x<D_-br else v*(D_-br)+v*(x-D_+br)-v*(x-D_+br)**2/(2*br);h=math.sin(t*1.3)*.12;nk=-.16 if x<D_-br else -.16+.42*ss(D_-br,D_-br+.7,x)*(1-ss(D_-.6,D_+.5,min(t-t0,D_+1)))+.16*ss(D_-br,D_,x)
    return HALT-DIR*(s-l)+Vector((0,0,HOEHE+h)),nk
def rolle(t):
    r=.03*math.sin(t*1.7)
    for t0,a in BOE:
        if t>t0:u=t-t0;r+=a*.42*math.sin(4.4*u)*math.exp(-1.35*u)
    if SZ=='wind':r+=.035*math.sin(7.3*t)+.03*math.sin(11.9*t+1)
    return r
def nah(t):         # Kamera hinter der Drohne, beim Halt langsam seitlich und zurueck
    P,_=drohne(t);q=Vector((DIR.y,-DIR.x,0));a=ss(T_STOP-1,T_RAUS+.5,t) if SZ=='zuerich' else .85*ss(4.5,11.5+DX,t);C=P-DIR*(1.12+.45*a)+q*(.22-.75*a)+Vector((0,0,.34+.16*a));return C,P+DIR*22+Vector((0,0,-3.2-1.0*a if SZ!='see' else -1.9))
def tischlage(t):      # Kamera geht um HUB mit, damit die Sprungbilder der Welt unveraendert bleiben
    a,z=tischlage0(t);h=HUB*(ss(0,2.4,t) if t<T_AN and SZ!='zuerich' else 1. if t<T_AN else 1-ss(T_ZUR-.2,15.6+DX,t));return a+Vector((0,0,h)),z+Vector((0,0,h))
def tischlage0(t):
    if t<T_AN and SZ!='zuerich':u=ss(0,2.6,t);k=ss(2.4,3.6,t);return Vector((.128,-.335,.150)).lerp(Vector((.24,-.80,.40)),u).lerp(Vector((.25,-.74,.36)),k),Vector((.150,-.03,.086)).lerp(Vector((.36,-.16,.06)),u)
    if t<T_AN:
        u=ss(0,3.6,t);return Vector((.10,-1.16,.60)).lerp(Vector((.20,-.98,.50)),u),Vector((.05,.05,.17)).lerp(Vector((.16,-.02,.12)),u)
    u=ss(T_ZUR-.2,15.6+DX,t);k=ss(15.6+DX,18.4+DX,t);a,z=Vector((.12,-.86,.46)).lerp(Vector((-.08,-.43,.33)),u),Vector((.06,.05,.21)).lerp(Vector((-.17,.20,.315)),u);return a.lerp(Vector((.128,-.335,.150)),k),z.lerp(Vector((.150,-.03,.086)),k)
def lage(t):
    "liefert Ort und Ziel in Weltkoordinaten sowie Abstand zur Endlage"
    if t<=T_REIN or t>=T_ZUR:c,z=tischlage(t);return welt(c),welt(z),1e9
    if t<T_AN:e=ss(T_REIN,T_AN,t)**1.15;c0,z0=tischlage(T_REIN)
    elif t>T_RAUS:e=1-ss(T_RAUS,T_ZUR,t);e=e**1.0;c0,z0=tischlage(T_ZUR)
    else:c,z=nah(t);return c,z,0.
    C,Z=nah(t);c0=welt(c0)+Vector((0,0,0));z0=welt(z0);V=c0-C;d0=V.length;d=math.exp(math.log(d0)*(1-e)+math.log(.6)*e)-.6*e;r=(V.normalized().lerp((-DIR*.42+Vector((0,0,.90))).normalized(),ss(0,.6,e))).lerp((-DIR+Vector((0,0,.35))).normalized(),ss(.62,1,e)).normalized()
    c=C+r*d;f0=(z0-c0).normalized();fm=(C+DIR*60-Vector((0,0,40))-c).normalized();f1=(Z-C).normalized();f=f0.lerp(fm,ss(0,.35,e)).normalized().lerp(f1,ss(.55,.97,e)).normalized();return c,c+f*max(20,d),d
def anteil(t):      # 1 = Flughafen, 0 = Schreibtisch
    d=lage(t)[2];return 1. if d<1100 else 0. if d>2600 else 1-(math.log(d)-math.log(1100))/(math.log(2600)-math.log(1100))
puls=lambda t:.55+1.1*ss(T_STOP-1.2,T_STOP-.4,t)*(.5+.5*math.cos((t-T_STOP)*2*math.pi*.85))
# --- Flug durch die Linse: ersetzt den Ruecksprung (Bilder T_RAUS bis L_EIN), danach 45/24 s Objektiv (linse.py), dann Schreibtisch ab T_ZUR
L_EIN=T_RAUS+63/24;LINSE=Vector((0,.244,-.0295))      # Linsenmitte im Drohnenmodell, LINSE wird in flughafen.py gemessen
def lin(t,MASS):
    "Kamera, Ziel, Abstand, Drohnenort, Neigung, Gier; MASS = Massstab des Drohnenmodells"
    u=max(0.,t-T_RAUS);tb=min(t,T_RAUS);P,nk=drohne(tb);e=1/48
    if SZ!='zuerich':v=(drohne(T_RAUS)[0]-drohne(T_RAUS-e)[0])/e;b=1.5;v.z=0;x=min(u,b);P=drohne(T_RAUS)[0]+v*(x-x*x/(2*b))
    P=P+Vector((0,0,.006*math.sin(t*2.1)*min(1,u)));C0=P+(nah(T_RAUS)[0]-drohne(T_RAUS)[0]);h=C0-P;h.z=0;h.normalize();w0=math.atan2(DIR.y,DIR.x);w1=math.atan2(h.y,h.x);dw=(w1-w0+math.pi)%(2*math.pi)-math.pi;g=w0+dw*ss(0,1.45,u);n=Vector((math.cos(g),math.sin(g),0));L=P+n*(LINSE.y*MASS)+Vector((0,0,LINSE.z*MASS))
    q=min(1.,max(0.,(u-1.05)/(63/24-1.05)));k=q*q*(2-q);d0=(C0-L).length;d=math.exp(math.log(d0)*(1-k)+math.log(.0127)*k);r=(C0-L).normalized().lerp(h,ss(0,.62,q)).normalized();c=L+r*d
    f0=(nah(T_RAUS)[1]-nah(T_RAUS)[0]).normalized();f=f0.lerp((L-c).normalized(),ss(.1,1.25,u)).normalized();return c,c+f*max(.02,d),d,P,nk*(1-ss(0,.5,u)),g-math.pi/2
# --- Windrad-Uebergang: Kamera fliegt an den Rotor, ein Blatt wischt langsam durchs Bild, dahinter steht der Schreibtisch
BL_AN,BL_WI,BL_TI=1.5,20/24,52/24      # Anflug, Wischen, Schreibtischteil (beginnt mit dem Wischen), Sekunden ab T_RAUS
RAD=None;BR_=17.;AB_=9.5
def rot(f,up):
    z=-f.normalized();x=up.cross(z).normalized();y=z.cross(x);return Matrix((x,y,z)).transposed().to_euler()
def rad_waehlen(W):
    "naechstes Windrad links vorn: Nabe, Achse, Phase"
    global RAD
    P=drohne(T_RAUS)[0];b=None
    for o,g,p in W:
        v=o-P;v.z=0;q=v.normalized().dot(DIR);k=v.length*(1 if q>.35 else 9)
        if b is None or k<b[0]:b=(k,o,g,p)
    _,o,g,p=b;ach=Matrix.Rotation(g,3,'Z')@Vector((0,1,0));C=nah(T_RAUS)[0];s=1 if (C-o).dot(ach)>0 else -1;rad=Matrix.Rotation(g,3,'Z')@Vector((1,0,0));RAD=dict(o=o,ach=ach*s,rad=rad,p=p,g=g)
    # Winkel des Wischens: Blatt zeigt nach unten und kommt an der Kamera vorbei
    ta=T_RAUS+BL_AN+BL_WI/2;RAD['ziel']=math.pi;roh=(p+ta*1.55)%(2*math.pi/3);RAD['v']=(math.pi+.32-roh)%(2*math.pi/3)
def radzeit(t):
    "Rotorzeit: Zeitlupe beim Wischen; so verschoben, dass das Blatt genau senkrecht steht, wenn es in der Bildmitte ist"
    u=t-T_RAUS;ta=BL_AN+BL_WI/2;vl=.80
    def F(x):      # Weg bei Geschwindigkeit 1 -> vl zwischen .7 und 1.35 s
        a,b=.7,1.35
        if x<=a:return x
        k=min(1,(x-a)/(b-a));i=a+(b-a)*(k-(1-vl)*(k**3-k**4/2))
        return i+max(0,x-b)*vl
    sh=(RAD['v']/1.55)+(ta-F(ta));return T_RAUS+F(u)+sh*ss(0,1.0,u)
def blattachse(t):
    w=RAD['p']+radzeit(t)*1.55;best=None
    for i in range(3):
        a=w+i*2*math.pi/3;r=RAD['rad']*math.sin(a)+Vector((0,0,math.cos(a)))
        if best is None or r.z<best.z:best=r
    return RAD['o']+best*(BR_-6),RAD['o']+best*(BR_+6)
def blatt(t):
    "Kamera, Ziel, Oben, Abstand zum Blatt"
    u=t-T_RAUS;C0,Z0=nah(T_RAUS);v=(nah(T_RAUS)[0]-nah(T_RAUS-.05)[0])/.05;C1=RAD['o']-Vector((0,0,BR_))+RAD['ach']*AB_+RAD['ach'].cross(Vector((0,0,1)))*-5.5;e=ss(0,BL_AN,u);e=e*e*(1.6-.6*e);M=C0+DIR*6+Vector((0,0,7));c=C0.lerp(M,e).lerp(M.lerp(C1+RAD['ach']*26,e),e).lerp(M.lerp(C1+RAD['ach']*26,e).lerp(C1,e),e)+v*(min(u,.9)-min(u,.9)**2/1.8)
    f0=(Z0-C0).normalized();f1=(-RAD['ach']);zp=(RAD['o']-Vector((0,0,BR_*.6))-c).normalized();f=f0.lerp(zp,ss(.05,.8,u)).lerp(f1,ss(.8,BL_AN,u)).normalized();return c,c+f*10,Vector((0,0,1)),(c-C1).length+AB_
if __name__=='__main__':
    def drin(p):
        c=False;j=len(ZONE)-1
        for i in range(len(ZONE)):
            (a,b),(x,y)=ZONE[i],ZONE[j]
            if (b>p.y)!=(y>p.y) and p.x<(x-a)*(p.y-b)/(y-b)+a:c=not c
            j=i
        return c
    for t in np.arange(0,27.01,.5):
        c,z,d=lage(t);p,_=drohne(t);print(round(t,1),'Tisch',[round(v,3) for v in tisch(c)],'d',round(d),'k',round(anteil(t),2),'in Zone',drin(p),'Dr',[round(v) for v in p])
