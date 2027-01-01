# Alle Szenen am Stueck: python schnitt.py AUS.mp4 MUSIK.mp3 [nur "bild,bild"]
import sys,os,cv2,numpy as np,subprocess,math,importlib
sys.path.insert(0,'/home/claude/geo');import bpy
from PIL import Image,ImageDraw,ImageFont
ZI,MU=sys.argv[1:3];FPS=int(os.environ.get('FPS','12'));Q=int(os.environ.get('HOEHE','720'))/720;w_=lambda v:int(round(v*Q));BB,HH_,HB=w_(1280),w_(720),w_(536);OB=w_(92);TMP='/tmp/schnitt_f';os.makedirs(TMP,exist_ok=True);F=ImageFont.truetype('/home/claude/fett.ttf',w_(62));K=ImageFont.truetype('/home/claude/mittel.ttf',w_(17));FB=ImageFont.truetype('/home/claude/fett.ttf',w_(40))
W={}
for z in('zuerich','wind','see'):
    os.environ['SZ']=z;sys.modules.pop('weg1',None);W[z]=importlib.import_module('weg1')
S=W['see'].ss
TX=dict(zuerich=[(.5,2.6,'Du willst fliegen.'),(6.4,11.6,'Darf ich hier fliegen?'),(14.9,17.1,'Stopp.'),(19.2,21.7,'Hoverpoint zeigt es dir.'),(24.2,26.8,'Im Web und auf dem Handy.')],
    wind=[(6.2,11.2,'Und der Wind da oben?'),(13.8,17.2,'Zu stark.'),(19.2,21.7,'Du weißt es vorher.'),(24.2,26.8,'Für jede Höhe.')],
    see=[(5.3,9.6,'Und im Urlaub?'),(14.2,15.9,'Hier gilt: 120 Meter.'),(19.2,21.7,'Regeln für rund 140 Länder.'),(24.2,26.8,'Alles für deinen Flug.')])
SQ=os.environ.get('BILDER','/home/claude/film');FE=FPS/24;NA,NM=138*FPS//24,32*FPS//24;FS=24//FPS;L0,L1,L3=round(408*FE),round(408*FE)+NA,round(451*FE);L2=L1+NM;LX=L2-L3;f_=lambda v:round(v*FE)      # zuerich: Linsenflug
WA,WE_,WT=f_(408),f_(444),f_(496);SA,SU,ST_=f_(402),f_(430),f_(466)      # wind: Anflug ans Windrad, Wischen ab WE_, Schreibtisch ab WT | see: Wasser ab SA, Auftauchen ab SU, Schreibtisch ab ST_
VER=dict(zuerich=LX,wind=WT-L3,see=ST_-L3)
SZ=[(z,f'{SQ}/{z}',27*FPS+VER[z]) for z in('zuerich','wind','see')];EN=5*FPS;N=sum(x[2] for x in SZ)+EN;END=cv2.imread('/home/claude/geo/web/endbild.jpg')
def lade(p):
    i=cv2.imread(p);return None if i is None else cv2.resize(i,(BB,HB),interpolation=cv2.INTER_LANCZOS4).astype('f4')/255
def roh(z,O,f):
    t=f/FPS;k=W[z].anteil(t);a=lade(f'{O}/{"welt7" if z=="see" else os.environ.get("WELT","welt")}/{f*FS if z=="see" else f:04d}.png') if k>0 else None;b=lade(f'{O}/{"tisch7" if z=="see" else os.environ.get("TISCH","tisch")}/{f*FS if z=="see" else f:04d}.png') if k<1 else None
    if a is not None:a=ton_(z,a)
    if a is None and b is None:print('fehlt',z,f);return np.zeros((HB,BB,3),'f4')
    return b if a is None else a if b is None else a*k+b*(1-k)
def ton_(z,a):
    if 1:
        l=a.mean(-1,keepdims=True);a=(l+(a-l)*1.16-.5)*1.12+.5
        if z=='wind':a=a*np.array([.94,1.,1.05])
    return a
import json
RG=np.random.default_rng(3);RA=cv2.GaussianBlur(RG.random((HB,BB)).astype('f4'),(0,0),9*Q);RA=(RA-RA.min())/(RA.max()-RA.min());RF=cv2.GaussianBlur(RG.random((HB,BB)).astype('f4'),(0,0),2.2*Q);RF=(RF-RF.min())/(RF.max()-RF.min());GX,GY=np.meshgrid(np.arange(BB,dtype='f4'),np.arange(HB,dtype='f4'))
TR=[(RG.uniform(0,BB),RG.uniform(-.1,.95)*HB,RG.uniform(5,24)*Q,RG.uniform(0,1),RG.uniform(.6,1.5)) for _ in range(44)]
def tropfen(i,u):
    "Wassertropfen auf der Linse, laufen ab"
    dx=np.zeros((HB,BB),'f4');dy=dx.copy();gl=dx.copy()
    for x,y,r0,st,v in TR:
        a=1-S(.25+.75*st,.5+.8*st,u)
        if a<=0:continue
        yy=y+max(0,u-.25*st)**1.6*v*HB*.9;rr=r0*(.55+.45*a);x0,x1,y0,y1=int(max(0,x-rr*1.1)),int(min(BB,x+rr*1.1)),int(max(0,yy-rr*1.6)),int(min(HB,yy+rr*1.6))
        if x1<=x0 or y1<=y0:continue
        X=(GX[y0:y1,x0:x1]-x)/rr;Y=(GY[y0:y1,x0:x1]-yy)/(rr*1.35);q=X*X+Y*Y;m=np.clip((1-q)*3,0,1)*a;dx[y0:y1,x0:x1]-=X*rr*3.2*m;dy[y0:y1,x0:x1]-=Y*rr*3.6*m;gl[y0:y1,x0:x1]+=m*(np.exp(-((X+.35)**2+(Y+.45)**2)*16)*.55-np.clip(q-.55,0,1)*.45)
    return np.clip(cv2.remap(i,GX+dx,GY+dy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)+gl[...,None],0,1)
PR_,PA_=np.hypot(GX-BB/2,(GY-HB/2)*1.25)/(BB/2),np.arctan2(GY-HB/2,GX-BB/2)
def strahl(n,r,sd):
    "weiches Rauschen in Richtung und Abstand: Wasserfaeden vom Mittelpunkt nach aussen"
    g=np.random.default_rng(sd).random((r,n)).astype('f4');g=cv2.resize(np.hstack([g,g[:,:2]]),(1440,720),interpolation=cv2.INTER_CUBIC);return g
ST1,ST2=strahl(90,7,1),strahl(260,14,2)
def gischt(v,j):
    "Eintauchen: Wasserfaeden und Luftschwall schiessen nach aussen, loesen sich in 9 Bildern auf"
    if j>9:return v
    zo=1+j*.34;X=((PA_+math.pi)/(2*math.pi)).astype('f4');X1,X2=X*1120+80,X*1260+45;Y=(np.clip(PR_/zo+.10*(j%3)*0,0,1.2)/1.2*700).astype('f4');a=cv2.remap(ST1,X1,Y,cv2.INTER_LINEAR);b=cv2.remap(ST2,X2,Y,cv2.INTER_LINEAR);f=a*.62+b*.38;auf=j/9;rand=S(.0,.75,PR_ if False else 0)
    loch=np.clip((PR_-.12-1.05*auf)/.45,0,1);loch=loch*loch*(3-2*loch);q=np.clip((f-.66+.52*(1-auf)**1.3)/.34,0,1);q=q*q*(3-2*q)*np.maximum(loch,(1-auf)**5);q=cv2.GaussianBlur(q.astype('f4'),(0,0),(1.5+2.5*auf)*Q)[...,None]*min(1,1.6*(1-auf));li=(.80+.20*b)[...,None];return np.clip(v*(1-.90*q)+np.array([.95,.95,.84],'f4')*li*.90*q,0,1)
def szene(z,O,q):
    "Filmbild q der Szene; jede Szene hat ihren eigenen Rueckweg an den Schreibtisch"
    E_=dict(zuerich=L2,wind=WT,see=ST_)[z]
    if q<dict(zuerich=L0,wind=WA,see=SA)[z]:return roh(z,O,q),q/FPS
    if q>=E_:return roh(z,O,q-VER[z]),(q-VER[z])/FPS
    if z=='zuerich':
        M=os.environ.get('MAKO','mak14');mk=lambda j:ton_(z,lade(f'{O}/{M}_mak/{j*FS:04d}.png'))
        if q<L1:return mk(q-L0),min(18.9,q/FPS)
        j=q-L1;v=lade(f'{O}/mon11/{j*FS:04d}.png');k=S(-1/24,3.2/24,j/FPS)
        return (v if k>=1 else v*k+mk(NA-1)*(1-k)),18.9
    if z=='wind':      # links vom Rotorblatt steht schon der Schreibtisch
        w=ton_(z,lade(f'{O}/bla7_w/{q*FS:04d}.png')) if q<f_(464) else None
        if q<WE_:return w,q/FPS
        v=lade(f'{O}/bla7_t/{(q-WE_)*FS:04d}.png')
        if w is None:return v,18.9
        (x0,y0,_),(x1,y1,_)=json.load(open(f'{O}/bla7_w/{q*FS:04d}.json'));y=1-(GY+.5)/HB;x=x0+(x1-x0)*(y-y0)/(y1-y0);k=np.clip((x*BB-GX)/(5*Q)+.5,0,1)[...,None];return v*k+w*(1-k),18.9
    wa=lambda j:np.clip(lade(f'{O}/was7/{min(27,max(0,j))*1:04d}.png'),0,1);au=lambda j:lade(f'{O}/auf7/{max(0,j):04d}.png');j=(q-SA)*FS;wl=(j-22)/9
    if wl<=0:
        return gischt(wa(j),j),18.9      # Gischt beim Eintauchen
    jt=j-28;b=au(jt)
    if wl<1:      # Wasserlinie laeuft nach unten ueber die Linse
        ly=HB*(-.12+1.28*wl)+HB*.045*np.sin(GX/BB*9+j*.9)+HB*.02*np.sin(GX/BB*23-j*1.3);d=(GY-ly)/(HB*.045);k=np.clip(d*1.2+.5,0,1)[...,None];sh=np.exp(-d*d*.7)*HB*.05;a=cv2.remap(wa(j),GX,GY-sh,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT);b=cv2.remap(tropfen(b,0.),GX,GY+sh,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT);ra=(np.exp(-((d-.15)*2.6)**2)*.42-np.exp(-((d+.75)*2.)**2)*.16)[...,None];return np.clip(b*(1-k)+a*k+ra*np.array([1,.98,.88]),0,1),18.9
    return tropfen(b,(j-31)/24),18.9
def bild(n):
    q=n
    for z,O,m in SZ:
        if q<m:break
        q-=m
    else:
        e=S(0,.7,q/FPS);v=szene(*SZ[-1][:2],SZ[-1][2]-1)[0];v=cv2.GaussianBlur(v,(0,0),(1+18*e)*Q)*(1-.6*e);i=np.zeros((HH_,BB,3),'f4');i[OB:OB+HB]=v;g=cv2.resize(END,(BB,HH_)).astype('f4')/255;return ((i*(1-e)+g*e)*(1-S(4.5,4.95,q/FPS))*255).clip(0,255).astype('u1')
    i,t=szene(z,O,q);h=np.clip(i-.72,0,1);i=i+cv2.GaussianBlur(h,(0,0),16*Q)*.5;y,x=np.ogrid[-1:1:HB*1j,-1:1:BB*1j];i=i*(1-.22*np.clip(x**2*.7+y**2*.4,0,1.2))[...,None];bl=np.exp(-max(0,t-2.8)*9)*.35*(t>2.8);i=np.clip(i+bl*np.array([1.,.95,.6]),0,1)
    im=Image.new('RGB',(BB,HH_));im.paste(Image.fromarray((i[...,::-1]*255).astype('u1')),(0,OB));d=ImageDraw.Draw(im,'RGBA')
    for u,v,s in TX[z]:
        y_=238 if s=='Und im Urlaub?' else 520      # am See oben auf den Bergen, sonst verdeckt die Schrift die Drohne
        p=S(u,u+.3,t)*(1-S(v-.25,v,t))
        if p>0 and u>18:d.text((w_(60),w_(641+8*(1-p))),s,font=FB,fill=(247,250,251,int(255*p)))      # Schreibtisch: Schrift im Balken, nicht auf hellen Bildschirmen
        elif p>0:
            for dx in(-w_(2),0,w_(2)):d.text((w_(60)+dx,w_(y_+2+14*(1-p))),s,font=F,fill=(0,8,12,int(110*p)))
            d.text((w_(60),w_(y_+14*(1-p))),s,font=F,fill=(247,250,251,int(255*p)))
    q_=('Vorschau · ' if os.environ.get('VORSCHAU') else '')+'© swisstopo · © OpenStreetMap · BAZL · BFE';d.text((w_(1220)-d.textlength(q_,font=K),w_(660)),q_,font=K,fill=(130,146,152,255));return cv2.cvtColor(np.asarray(im),cv2.COLOR_RGB2BGR)
if len(sys.argv)>3:
    for n in map(int,sys.argv[3].split(',')):cv2.imwrite(f'{ZI}/{n:04d}.jpg',bild(n))
    sys.exit()
NB=min(N,round(float(os.environ.get('BIS','9999'))*FPS))      # BIS: nur die ersten Sekunden ausgeben
N0=round(float(os.environ.get('VON','0'))*FPS)      # VON: erst ab dieser Sekunde
for n in range(N0,NB):cv2.imwrite(f'{TMP}/{n-N0:04d}.jpg',bild(n),[cv2.IMWRITE_JPEG_QUALITY,95])
import soundfile as sf,librosa
V=N/FPS;q0=open('/home/claude/geo/ton_basis.py').read().replace('V=695/24;D=V+6','V=V_;D=V+1');V_=V;exec(q0[:q0.index('C=[b*B for b')])
an=lambda a,b,f=.2:ss(a-f,a+f,T)*(1-ss(b-f,b+f,T));v=np.zeros_like(fx);O_=[0,SZ[0][2]/FPS,(SZ[0][2]+SZ[1][2])/FPS];OE=sum(x[2] for x in SZ)/FPS;o1,o2=O_[1:]
for i,g in enumerate((186,193,201,208)):ph=2*np.pi*np.cumsum(g*(1.03+.03*np.sin(T*1.1+i)+.05*np.sin(T*3.7+i)*an(o1+6.5,o1+17)+.16*an(o2+12.2,o2+14.3)))/SR;x=sum(np.sin(ph*m)/m**.85 for m in range(1,9));v[i%2]+=x;v[1-i%2]+=x*.45
fx+=flt(flt(v,2800),150,'high')*.010*(an(4.2,17.4)+an(o1+4.2,o1+17.6)+an(o2+4.2,o2+15.9))
for o,z_ in zip(O_,('zuerich','wind','see')):
    LD=VER[z_]/FPS;put(klack(140,.35,14),o+2.8,.9,0,.5);put(boom(44,2.2),o+2.84,.8,0,.4);put(whoosh(1.25,160,4200),o+2.85,.75);put(boom(38,2.),o+4.15,.6,0,.5)
    for t,g in((19.45,784),(24.35,988)):put(klack(520,.1,50),o+t+LD,.25);put(glocke(g,1.),o+t+LD+.02,.09,.1,.5)
    if o:put(whoosh(.7,300,3000),o+.55,.3);put(glocke(587,1.6),o+1.0,.09,.2,.6)
o=0;put(boom(62,1.8),o+17.02,.6,0,.5);put(whoosh(1.5,90,1100)[::-1].copy(),o+17.02,.6);put(whoosh(1.3,220,3000),o+17.1,.40,-.25,.2);[put(whoosh(.42,70,420),o+17.55+x,.34,p,.25) for x,p in((0,-.5),(.16,.5),(.40,-.4),(.75,.5),(1.25,-.5),(1.85,.5),(2.45,-.3))];put(boom(34,2.4),o+18.0,.34,0,.6);put(boom(38,1.6),o+20.0,.40,0,.6);put(whoosh(1.1,160,5200),o+20.2,.70);put(boom(44,1.6),o+21.07,.6,0,.5);[put(klack(1300+170*i,.05,60),o+21.31+.045*i,.30,.1*(-1)**i) for i in range(8)];put(whoosh(1.1,400,7000),o+21.7,.6);put(boom(54,1.9),o+22.78,.8,0,.5);put(whoosh(1.2,140,4200)[::-1].copy(),o+22.77,.45)
# Wind: an das Windrad, schweres Blatt von links nach rechts, dahinter Stille am Schreibtisch
put(whoosh(1.5,140,2600),o1+17.0,.6);put(whoosh(.8,60,500),o1+17.75,.6,-.5);put(whoosh(.75,55,620),o1+18.15,1.25,-.35,.2);put(whoosh(.6,55,700)[::-1].copy(),o1+18.85,1.1,.45,.2);put(boom(36,2.),o1+18.8,.75,0,.5);put(whoosh(1.2,160,3800)[::-1].copy(),o1+19.35,.42);put(boom(52,1.5),o1+20.55,.35,0,.4)
# See: Schnitte, Hoehengrenze, Sturz, Wasser
for t in(7.0,9.9,12.1):put(whoosh(.55,260,3800),o2+t-.5,.34,.2*(-1)**int(t));put(boom(58,.9),o2+t,.22,0,.3)
for t in(14.35,15.2):put(glocke(523,1.3),o2+t,.20,0,.5);put(boom(66,.8),o2+t,.32)
put(whoosh(1.15,180,6000),o2+15.6,.95);put(boom(40,2.2),o2+16.76,1.,0,.3);put(whoosh(.9,300,8000)[::-1].copy(),o2+16.74,1.0);TS=o2+430/24
rb=np.random.default_rng(4)
for t in rb.uniform(16.85,18.0,60):put(glocke(float(rb.uniform(240,760)),.10),o2+float(t),.045,float(rb.uniform(-.6,.6)))
put(whoosh(.8,500,7500)[::-1].copy(),TS-.10,.75);put(boom(60,1.2),TS,.4,0,.3);[put(glocke(float(rb.uniform(1100,2300)),.16),TS+.25+float(x),.05,float(rb.uniform(-.6,.6)),.2) for x in rb.uniform(0,1.5,16)]
for t in(14.95,14.95+1/.85):put(glocke(392,1.2),t,.20,0,.4);put(boom(60,.8),t,.35)
UW=ss(o2+16.72,o2+16.80,T)*(1-ss(TS-.12,TS+.10,T))
fx+=bett(200,1200,an(4.1,17.4))*.05+bett(120,900,an(o1+4.1,o1+18.9)*(.6+.4*np.sin(T*2.3)))*.15+bett(380,950,an(o1+4.4,o1+18.6)*np.clip(np.sin((T-o1+1)*2.6),0,1)**2)*.09+bett(180,1000,an(o2+4.1,o2+15.8))*.045+bett(300,2600,an(o2+7.,o2+9.8))*.03+bett(60,380,UW)*.30
for t in np.arange(4.8,16.9,1.35)+o1:put(whoosh(.7,90,420),t,.16,-.3)
put(boom(40,3.),OE+.1,.7,0,.5);put(glocke(392,2.6),OE+.3,.08,0,.8)
x=librosa.load(MU,sr=SR,mono=False,offset=8.359-2.84,duration=V)[0];m=np.zeros_like(fx);n=min(m.shape[1],x.shape[1]);m[:,:n]=x[:,:n];m*=.12/np.sqrt((m**2).mean());m=m*(1-UW)+flt(m,420)*UW*1.3;y=np.tanh((m*np.minimum(1,T/.05)+fx)*1.05)*(1-ss(V-1.6,V-.05,T));sf.write('/tmp/sch.wav',(y*.8).T[:int(V*SR)],SR)
subprocess.run(f'ffmpeg -v error -y -framerate {FPS} -i {TMP}/%04d.jpg -ss {N0/FPS} -i /tmp/sch.wav -af loudnorm=I=-16:TP=-1.5 -r 24 -c:v libx264 -crf {17 if Q>1 else 19} -maxrate {int(3000*Q*Q*1.6)}k -bufsize {int(6000*Q*Q*1.6)}k -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 -movflags +faststart -shortest "{ZI}"',shell=True,check=True);print(N,V)
