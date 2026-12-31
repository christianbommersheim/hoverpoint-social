# Szene 1: gemeinsamer Kameraweg fuer Schreibtisch und Flughafen. Weltkoordinaten in Metern um EC/NC, Tisch in Metern
import math,numpy as np
from mathutils import Vector,Matrix
from pyproj import Transformer
EC,NC,KM,R=2683600,1257400,3300.,.150;S=R/KM;ROT=Matrix.Rotation(math.radians(25),3,'Z');PR=Vector((.40,-.19,.046));BA=420.
me_,mn_=Transformer.from_crs(4326,2056,always_xy=True).transform(8.55337,47.46339)
px=[(655,222),(672,218),(700,262),(745,300),(800,360),(840,410),(880,440),(870,465),(830,470),(840,500),(855,515),(850,545),(800,565),(770,560),(735,500),(715,450),(640,430),(645,405),(715,410),(700,385),(680,330),(643,270)]
w=lambda a,b:(me_+(a-763)*1000/58-EC,mn_-(b-387)*1000/58-NC);ZONE=[w(a,b) for a,b in px]
tisch=lambda p:PR+ROT@Vector((p.x*S,p.y*S,(p.z-BA)*S));welt=lambda q:(lambda v:Vector((v.x/S,v.y/S,v.z/S+BA)))(ROT.inverted()@(q-PR))
ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(min(1,max(0,(x-a)/(b-a))))
# Drohne: Anflug von Suedwesten auf die Kante (735,500)-(715,450), Halt 45 m davor
A,B=Vector((*w(735,500),0)),Vector((*w(715,450),0));M=(A+B)/2;n=(B-A).normalized();n=Vector((-n.y,n.x,0));INN=Vector((*w(790,480),0))-M;n=n if n.dot(INN)>0 else -n
DIR=(n*.8+INN.normalized()*.4).normalized();HALT=M-n*45;HOEHE=BA+95
T_REIN,T_AN,T_STOP,T_RAUS,T_ZUR,ENDE=2.9,4.7,9.0,11.0,12.4,20.
def drohne(t):
    v=17.;t0=T_AN-1.2;D_=T_STOP-t0;x=min(max(t-t0,0),D_);br=1.9;s=v*(D_-br)+v*br/2;l=v*x if x<D_-br else v*(D_-br)+v*(x-D_+br)-v*(x-D_+br)**2/(2*br);h=math.sin(t*1.3)*.12;nk=-.16 if x<D_-br else -.16+.42*ss(D_-br,D_-br+.7,x)*(1-ss(D_-.6,D_+.5,min(t-t0,D_+1)))+.16*ss(D_-br,D_,x)
    return HALT-DIR*(s-l)+Vector((0,0,HOEHE+h)),nk
def nah(t):         # Kamera hinter der Drohne, beim Halt langsam seitlich und zurueck
    P,_=drohne(t);q=Vector((DIR.y,-DIR.x,0));a=ss(T_STOP-1,T_RAUS+.5,t);C=P-DIR*(1.12+.45*a)+q*(.22-.75*a)+Vector((0,0,.34+.16*a));return C,P+DIR*22+Vector((0,0,-3.2-1.0*a))
def tischlage(t):
    if t<T_AN:
        u=ss(0,3.6,t);return Vector((.10,-1.16,.60)).lerp(Vector((.20,-.98,.50)),u),Vector((.05,.05,.17)).lerp(Vector((.16,-.02,.12)),u)
    u=ss(T_ZUR-.2,15.6,t);k=ss(15.6,18.4,t);a,z=Vector((.12,-.86,.46)).lerp(Vector((-.06,-.52,.33)),u),Vector((.06,.05,.21)).lerp(Vector((-.17,.20,.315)),u);return a.lerp(Vector((.135,-.40,.175)),k),z.lerp(Vector((.150,-.02,.082)),k)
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
if __name__=='__main__':
    def drin(p):
        c=False;j=len(ZONE)-1
        for i in range(len(ZONE)):
            (a,b),(x,y)=ZONE[i],ZONE[j]
            if (b>p.y)!=(y>p.y) and p.x<(x-a)*(p.y-b)/(y-b)+a:c=not c
            j=i
        return c
    for t in np.arange(0,20.01,.5):
        c,z,d=lage(t);p,_=drohne(t);print(round(t,1),'Tisch',[round(v,3) for v in tisch(c)],'d',round(d),'k',round(anteil(t),2),'in Zone',drin(p),'Dr',[round(v) for v in p])
