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
    see=[(6.6,12.6,'Und im Urlaub?'),(19.2,21.7,'Regeln für rund 140 Länder.'),(24.2,26.8,'Alles für deinen Flug.')])
SQ=os.environ.get('BILDER','/home/claude/film');FE=FPS/24;L0,L1,L2,L3=[round(v*FE) for v in(408,471,516,451)];LX=L2-L3;LD=LX/FPS;MS=27*FPS+LX      # Linsenflug: L0 bis L1 aussen, bis L2 im Objektiv, dann Tischbild L3
SZ=[(z,f'{SQ}/{z}',MS) for z in('zuerich','wind','see')];EN=5*FPS;N=sum(x[2] for x in SZ)+EN;END=cv2.imread('/home/claude/geo/web/endbild.jpg')
def lade(p):
    i=cv2.imread(p);return None if i is None else cv2.resize(i,(BB,HB),interpolation=cv2.INTER_LANCZOS4).astype('f4')/255
def roh(z,O,f):
    t=f/FPS;k=W[z].anteil(t);a=lade(f'{O}/{os.environ.get("WELT","welt")}/{f:04d}.png') if k>0 else None;b=lade(f'{O}/{os.environ.get("TISCH","tisch")}/{f:04d}.png') if k<1 else None
    if a is not None:a=ton_(z,a)
    if a is None and b is None:print('fehlt',z,f);return np.zeros((HB,BB,3),'f4')
    return b if a is None else a if b is None else a*k+b*(1-k)
def ton_(z,a):
    if 1:
        l=a.mean(-1,keepdims=True);a=(l+(a-l)*1.16-.5)*1.12+.5
        if z=='wind':a=a*np.array([.94,1.,1.05])
    return a
import linse_zahl as LN
def szene(z,O,q):
    "Filmbild q der Szene: alte Bilder, dann Flug in die Linse, durch das Objektiv, dann Schreibtisch"
    if q<L0:return roh(z,O,q),q/FPS
    if q>=L2:return roh(z,O,q-LX),(q-LX)/FPS
    li=lambda j:ton_(z,lade(f'{O}/{os.environ.get("LINO","lin7")}/{j:04d}.png'))
    if q<L1:return li(q),min(18.9,q/FPS)
    j=q-L1;t=j/FPS;y=LN.weg(t);u=t/LN.A1;d=max(.02,LN.SENS-y);sk=min(1.,LN.SW*1.06/d/math.tan(math.radians(LN.FOV)/2));ro=math.degrees(.55*(1-S(.05,.9,u))) if sk<1 else 0.
    hin=cv2.warpAffine(roh(z,O,L3-round(9*FE)+max(0,j-round(36*FE))),cv2.getRotationMatrix2D((BB/2,HB/2),ro,max(sk,.02)),(BB,HB),flags=cv2.INTER_AREA if sk<1 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);i=cv2.imread(f'{SQ}/linse/{os.environ.get("LINO","lin7")}/linse_{j:04d}.png',cv2.IMREAD_UNCHANGED);i=cv2.resize(i,(BB,HB),interpolation=cv2.INTER_AREA).astype('f4')/65535;al=np.clip(cv2.GaussianBlur(cv2.medianBlur(i[...,3],5),(0,0),.8*Q),0,1)[...,None];v=i[...,:3]*al+hin*(1-al);k=S(0,3.2/24,t+1/24)
    return (v if k>=1 else v*k+li(L1-1)*(1-k)),18.9
def bild(n):
    q=n
    for z,O,m in SZ:
        if q<m:break
        q-=m
    else:
        e=S(0,.7,q/FPS);v=szene(*SZ[-1][:2],MS-1)[0];v=cv2.GaussianBlur(v,(0,0),(1+18*e)*Q)*(1-.6*e);i=np.zeros((HH_,BB,3),'f4');i[OB:OB+HB]=v;g=cv2.resize(END,(BB,HH_)).astype('f4')/255;return ((i*(1-e)+g*e)*(1-S(4.5,4.95,q/FPS))*255).clip(0,255).astype('u1')
    i,t=szene(z,O,q);h=np.clip(i-.72,0,1);i=i+cv2.GaussianBlur(h,(0,0),16*Q)*.5;y,x=np.ogrid[-1:1:HB*1j,-1:1:BB*1j];i=i*(1-.22*np.clip(x**2*.7+y**2*.4,0,1.2))[...,None];bl=np.exp(-max(0,t-2.8)*9)*.35*(t>2.8);i=np.clip(i+bl*np.array([1.,.95,.6]),0,1)
    im=Image.new('RGB',(BB,HH_));im.paste(Image.fromarray((i[...,::-1]*255).astype('u1')),(0,OB));d=ImageDraw.Draw(im,'RGBA')
    for u,v,s in TX[z]:
        p=S(u,u+.3,t)*(1-S(v-.25,v,t))
        if p>0 and u>18:d.text((w_(60),w_(641+8*(1-p))),s,font=FB,fill=(247,250,251,int(255*p)))      # Schreibtisch: Schrift im Balken, nicht auf hellen Bildschirmen
        elif p>0:
            for dx in(-w_(2),0,w_(2)):d.text((w_(60)+dx,w_(522+14*(1-p))),s,font=F,fill=(0,8,12,int(110*p)))
            d.text((w_(60),w_(520+14*(1-p))),s,font=F,fill=(247,250,251,int(255*p)))
    q_=('Vorschau · ' if os.environ.get('VORSCHAU') else '')+'© swisstopo · © OpenStreetMap · BAZL · BFE';d.text((w_(1220)-d.textlength(q_,font=K),w_(660)),q_,font=K,fill=(130,146,152,255));return cv2.cvtColor(np.asarray(im),cv2.COLOR_RGB2BGR)
if len(sys.argv)>3:
    for n in map(int,sys.argv[3].split(',')):cv2.imwrite(f'{ZI}/{n:04d}.jpg',bild(n))
    sys.exit()
NB=min(N,round(float(os.environ.get('BIS','9999'))*FPS))      # BIS: nur die ersten Sekunden ausgeben
for n in range(NB):cv2.imwrite(f'{TMP}/{n:04d}.jpg',bild(n),[cv2.IMWRITE_JPEG_QUALITY,95])
import soundfile as sf,librosa
V=N/FPS;q0=open('/home/claude/geo/ton_basis.py').read().replace('V=695/24;D=V+6','V=V_;D=V+1');V_=V;exec(q0[:q0.index('C=[b*B for b')])
an=lambda a,b,f=.2:ss(a-f,a+f,T)*(1-ss(b-f,b+f,T));v=np.zeros_like(fx);OS=27+LD
for i,g in enumerate((186,193,201,208)):ph=2*np.pi*np.cumsum(g*(1.03+.03*np.sin(T*1.1+i)+.05*np.sin(T*3.7+i)*an(33.5+LD,44+LD)))/SR;x=sum(np.sin(ph*m)/m**.85 for m in range(1,9));v[i%2]+=x;v[1-i%2]+=x*.45
fx+=flt(flt(v,2800),150,'high')*.010*sum(an(o+4.2,o+17.4) for o in(0,OS,2*OS))
for o in(0,OS,2*OS):
    put(klack(140,.35,14),o+2.8,.9,0,.5);put(boom(44,2.2),o+2.84,.8,0,.4);put(whoosh(1.25,160,4200),o+2.85,.75);put(boom(38,2.),o+4.15,.6,0,.5);put(whoosh(.9,500,2600),o+17.1,.18);put(whoosh(1.5,160,5200),o+18.25,.75);put(boom(40,1.8),o+19.6,.7,0,.5);put(klack(900,.06,40),o+20.02,.45);put(klack(1500,.05,50),o+20.1,.35);put(whoosh(1.5,240,3600),o+19.7,.5,.2);put(boom(50,1.4),o+21.45,.45,0,.4)
    for t,g in((19.45,784),(24.35,988)):put(klack(520,.1,50),o+t+LD,.25);put(glocke(g,1.),o+t+LD+.02,.09,.1,.5)
    if o:put(whoosh(.7,300,3000),o+.55,.3);put(glocke(587,1.6),o+1.0,.09,.2,.6)
for t in(14.95,14.95+1/.85):put(glocke(392,1.2),t,.20,0,.4);put(boom(60,.8),t,.35)
fx+=bett(200,1200,an(4.1,17.4))*.05+bett(120,900,an(31.1+LD,44.4+LD)*(.6+.4*np.sin(T*2.3)))*.15+bett(380,950,an(31.4+LD,44.2+LD)*np.clip(np.sin((T-LD-26)*2.6),0,1)**2)*.09+bett(180,1000,an(58.1+2*LD,71.4+2*LD))*.045
for t in np.arange(31.8,44.2,1.35)+LD:put(whoosh(.7,90,420),t,.16,-.3)
put(boom(40,3.),81.1+3*LD,.7,0,.5);put(glocke(392,2.6),81.3+3*LD,.08,0,.8)
x=librosa.load(MU,sr=SR,mono=False,offset=8.359-2.84,duration=V)[0];m=np.zeros_like(fx);n=min(m.shape[1],x.shape[1]);m[:,:n]=x[:,:n];m*=.12/np.sqrt((m**2).mean());y=np.tanh((m*np.minimum(1,T/.05)+fx)*1.05)*(1-ss(V-1.6,V-.05,T));sf.write('/tmp/sch.wav',(y*.8).T[:int(V*SR)],SR)
subprocess.run(f'ffmpeg -v error -y -framerate {FPS} -i {TMP}/%04d.jpg -i /tmp/sch.wav -af loudnorm=I=-16:TP=-1.5 -r 24 -c:v libx264 -crf {17 if Q>1 else 19} -maxrate {int(3000*Q*Q*1.6)}k -bufsize {int(6000*Q*Q*1.6)}k -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 -movflags +faststart -shortest "{ZI}"',shell=True,check=True);print(N,V)
