# Urlaubsszene am Lungernsee (Kanton Obwalden), vier Einstellungen und der Sturz in den See. Weltkoordinaten wie weg1 (Meter um EC/NC)
# a = Anflug vom Norden (weg1.drohne/nah) | b = dicht ueber dem Wasser an Steg und Booten vorbei | c = von oben, Segelboot | d = Steigflug bis 120 m | e = Sturz in den See
import math
from mathutils import Vector
SEE=688.2;DECKE=SEE+120.
ZEIT=dict(a=(4.7,7.0),b=(7.0,9.9),c=(9.9,12.1),d=(12.1,15.6),e=(15.6,16.75))      # Sekunden in der Szene
ENDE_W=ZEIT['e'][1]
EC,NC=2655000,1183300;L=lambda e,n,z:Vector((e-EC,n-NC,z))
SEGEL=lambda t:L(2655140,1183480,SEE)+az(203)*5.5-az(293)*-12.5*-1+az(222)*(3.1*(t-ZEIT['c'][0]))
ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(min(1,max(0,(x-a)/(b-a))))
az=lambda g:Vector((math.sin(math.radians(g)),math.cos(math.radians(g)),0))
STEG=L(2654806,1183613,SEE);ORTE=dict(b=L(2654828,1183642,SEE+4.2),c=L(2655140,1183480,SEE+40),d=L(2654985,1183150,SEE+100))
def welche(t):return next((k for k,(a,b) in ZEIT.items() if a<=t<b),'e' if t>=ENDE_W else 'a')
def blick(s):return dict(b=az(200),c=az(200),d=az(200),e=az(200))[s]
def pose(s,t):
    "Kamera, Ziel, Brennweite, Drohne, Neigung, Rollen, Kurs (Grad)"
    a,b=ZEIT[s];u=t-a;w=Vector((0,0,1))
    if s=='b':
        k=203-4*ss(0,2.9,u);v=12.5;D=ORTE['b']+az(198)*(v*u)+w*(.10*math.sin(2.1*u)+.9*ss(1.7,2.9,u));f=az(k);q=Vector((f.y,-f.x,0));C=D-f*(1.75-.35*ss(0,2.9,u))+q*(-.62+1.15*ss(.1,2.7,u))+w*(.20+.16*ss(1.2,2.9,u));return C,D+f*9+w*(-.15+.6*ss(1.4,2.9,u))+q*.8,25,D,-.17,.05*math.sin(1.4*u)-.06*ss(.3,1.5,u),k
    if s=='c':      # senkrecht von oben: Drohne ueber dem Segelboot, seitlich versetzt
        D=ORTE['c']+az(215)*(7.5*u)+w*(.12*math.sin(1.9*u));dr=215-24+20*u/2.2;f=az(dr);q=Vector((f.y,-f.x,0));C=D+w*(2.5-.35*u/2.2)+f*(.25)-q*.55;return C,C-w*20+f*.9,28,D,-.10,.03*math.sin(2*u),215
    top=DECKE-1.15;h0=ORTE['d'].z;T=ZEIT['d'];uu=min(t,T[1])-T[0];x=min(uu,2.55);vs=7.4;weg=vs*x if x<1.55 else vs*1.55+vs*(x-1.55)-vs*(x-1.55)**2/2.0;weg=(top-h0)*min(1,weg/(vs*1.55+vs*1.0-vs/2.0));D=Vector((ORTE['d'].x,ORTE['d'].y,h0+weg+.05*math.sin(1.7*uu)*ss(2.4,3,uu)));f=az(200);q=Vector((f.y,-f.x,0));e=ss(.3,3.2,uu);C=D-f*(1.9-.15*e)+q*(.75-1.15*e)+w*(-.62+.52*e);Z=D+f*12+w*(2.6-2.2*e)+q*.3
    if s=='d':return C,Z,25,D,-.03,.02*math.sin(1.9*uu),200
    # Sturz: Kamera kippt ueber die Kante und faellt beschleunigt ins Wasser
    g=u/(b-a);k=ss(0,.62,g);fa=(Z-C).normalized().lerp(Vector((.10*f.x,.10*f.y,-1)),k).normalized();vor=f*(5.5*ss(0,.8,g))+q*(.9*ss(0,.5,g));hh=(C.z-SEE)*(max(0,g-.10)/.90)**2.3 if g>.10 else 0.;C2=C+vor-w*hh;return C2,C2+fa*20,25-4*ss(.2,1,g),D,-.03,0,200
