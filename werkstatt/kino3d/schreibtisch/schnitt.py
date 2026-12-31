# Alle Szenen am Stueck: python schnitt.py AUS.mp4 MUSIK.mp3 [nur "bild,bild"]
import sys,os,cv2,numpy as np,subprocess,math,importlib
sys.path.insert(0,'/home/claude/geo');import bpy
from PIL import Image,ImageDraw,ImageFont
ZI,MU=sys.argv[1:3];FPS=int(os.environ.get('FPS','12'));Q=int(os.environ.get('HOEHE','720'))/720;w_=lambda v:int(round(v*Q));BB,HH_,HB=w_(1280),w_(720),w_(536);OB=w_(92);TMP='/tmp/schnitt_f';os.makedirs(TMP,exist_ok=True);F=ImageFont.truetype('/home/claude/fett.ttf',w_(62));K=ImageFont.truetype('/home/claude/mittel.ttf',w_(17))
W={}
for z in('zuerich','wind','see'):
    os.environ['SZ']=z;sys.modules.pop('weg1',None);W[z]=importlib.import_module('weg1')
S=W['see'].ss
TX=dict(zuerich=[(.5,2.6,'Du willst fliegen.'),(5.4,8.2,'Darf ich hier fliegen?'),(8.9,11.1,'Stopp.'),(13.2,15.7,'Hoverpoint zeigt es dir.'),(17.4,19.8,'Im Web und auf dem Handy.')],
    wind=[(5.2,8.6,'Und der Wind da oben?'),(9.0,11.2,'Zu stark.'),(13.2,15.7,'Du weißt es vorher.'),(17.4,19.8,'Für jede Höhe.')],
    see=[(5.2,8.4,'Und im Urlaub?'),(13.2,15.7,'Regeln für rund 140 Länder.'),(17.4,19.8,'Alles für deinen Flug.')])
SQ=os.environ.get('BILDER','/home/claude/film');SZ=[(z,f'{SQ}/{z}',20*FPS) for z in('zuerich','wind','see')];EN=5*FPS;N=sum(x[2] for x in SZ)+EN;END=cv2.imread('/home/claude/geo/web/endbild.jpg')
def lade(p):
    i=cv2.imread(p);return None if i is None else cv2.resize(i,(BB,HB),interpolation=cv2.INTER_LANCZOS4).astype('f4')/255
def roh(z,O,f):
    t=f/FPS;k=W[z].anteil(t);a=lade(f'{O}/{os.environ.get("WELTZ","welt") if z=="zuerich" else "welt"}/{f:04d}.png') if k>0 else None;b=lade(f'{O}/{os.environ.get("TISCH","tisch")}/{f:04d}.png') if k<1 else None
    if a is not None:
        l=a.mean(-1,keepdims=True);a=(l+(a-l)*1.16-.5)*1.12+.5
        if z=='wind':a=a*np.array([.94,1.,1.05])
    if a is None and b is None:print('fehlt',z,f);return np.zeros((HB,BB,3),'f4')
    return b if a is None else a if b is None else a*k+b*(1-k)
def bild(n):
    q=n
    for z,O,m in SZ:
        if q<m:break
        q-=m
    else:
        e=S(0,.7,q/FPS);v=roh(*SZ[-1][:2],20*FPS-1);v=cv2.GaussianBlur(v,(0,0),(1+18*e)*Q)*(1-.6*e);i=np.zeros((HH_,BB,3),'f4');i[OB:OB+HB]=v;g=cv2.resize(END,(BB,HH_)).astype('f4')/255;return ((i*(1-e)+g*e)*(1-S(4.5,4.95,q/FPS))*255).clip(0,255).astype('u1')
    t=q/FPS;i=roh(z,O,q);h=np.clip(i-.72,0,1);i=i+cv2.GaussianBlur(h,(0,0),16*Q)*.5;y,x=np.ogrid[-1:1:HB*1j,-1:1:BB*1j];i=i*(1-.22*np.clip(x**2*.7+y**2*.4,0,1.2))[...,None];bl=np.exp(-max(0,t-2.8)*9)*.35*(t>2.8);i=np.clip(i+bl*np.array([1.,.95,.6]),0,1)
    im=Image.new('RGB',(BB,HH_));im.paste(Image.fromarray((i[...,::-1]*255).astype('u1')),(0,OB));d=ImageDraw.Draw(im,'RGBA')
    for u,v,s in TX[z]:
        p=S(u,u+.3,t)*(1-S(v-.25,v,t))
        if p>0:
            for dx in(-w_(2),0,w_(2)):d.text((w_(60)+dx,w_(522+14*(1-p))),s,font=F,fill=(0,8,12,int(110*p)))
            d.text((w_(60),w_(520+14*(1-p))),s,font=F,fill=(247,250,251,int(255*p)))
    d.text((w_(60),w_(648)),('Vorschau · ' if os.environ.get('VORSCHAU') else '')+'Landschaft © swisstopo · Karte © OpenStreetMap · Geozonen BAZL · Windräder BFE',font=K,fill=(130,146,152,255));return cv2.cvtColor(np.asarray(im),cv2.COLOR_RGB2BGR)
if len(sys.argv)>3:
    for n in map(int,sys.argv[3].split(',')):cv2.imwrite(f'{ZI}/{n:04d}.jpg',bild(n))
    sys.exit()
for n in range(N):cv2.imwrite(f'{TMP}/{n:04d}.jpg',bild(n),[cv2.IMWRITE_JPEG_QUALITY,95])
import soundfile as sf,librosa
V=N/FPS;q0=open('/home/claude/geo/ton_basis.py').read().replace('V=695/24;D=V+6','V=V_;D=V+1');V_=V;exec(q0[:q0.index('C=[b*B for b')])
an=lambda a,b,f=.2:ss(a-f,a+f,T)*(1-ss(b-f,b+f,T));v=np.zeros_like(fx)
for i,g in enumerate((186,193,201,208)):ph=2*np.pi*np.cumsum(g*(1.03+.03*np.sin(T*1.1+i)+.05*np.sin(T*3.7+i)*an(25,31)))/SR;x=sum(np.sin(ph*m)/m**.85 for m in range(1,9));v[i%2]+=x;v[1-i%2]+=x*.45
fx+=flt(flt(v,2800),150,'high')*.010*sum(an(o+4.2,o+11.4) for o in(0,20,40))
for o in(0,20,40):
    put(klack(140,.35,14),o+2.8,.9,0,.5);put(boom(44,2.2),o+2.84,.8,0,.4);put(whoosh(1.25,160,4200),o+2.85,.75);put(boom(38,2.),o+4.15,.6,0,.5);put(whoosh(1.1,200,4500),o+11.05,.6);put(boom(46,1.5),o+12.35,.5,0,.4)
    for t,g in((13.45,784),(17.65,988)):put(klack(520,.1,50),o+t,.25);put(glocke(g,1.),o+t+.02,.09,.1,.5)
    if o:put(whoosh(.7,300,3000),o+.55,.3);put(glocke(587,1.6),o+1.0,.09,.2,.6)
for t in(8.95,8.95+1/.85):put(glocke(392,1.2),t,.20,0,.4);put(boom(60,.8),t,.35)
fx+=bett(200,1200,an(4.1,11.4))*.05+bett(120,900,an(24.1,31.4)*(.6+.4*np.sin(T*2.3)))*.15+bett(380,950,an(24.4,31.2)*np.clip(np.sin((T-26)*2.6),0,1)**2)*.09+bett(180,1000,an(44.1,51.4))*.045
for t in np.arange(24.8,31.2,1.35):put(whoosh(.7,90,420),t,.16,-.3)
put(boom(40,3.),60.1,.7,0,.5);put(glocke(392,2.6),60.3,.08,0,.8)
x=librosa.load(MU,sr=SR,mono=False,offset=8.359-2.84,duration=V)[0];m=np.zeros_like(fx);n=min(m.shape[1],x.shape[1]);m[:,:n]=x[:,:n];m*=.12/np.sqrt((m**2).mean());y=np.tanh((m*np.minimum(1,T/.05)+fx)*1.05)*(1-ss(V-1.6,V-.05,T));sf.write('/tmp/sch.wav',(y*.8).T[:int(V*SR)],SR)
subprocess.run(f'ffmpeg -v error -y -framerate {FPS} -i {TMP}/%04d.jpg -i /tmp/sch.wav -af loudnorm=I=-16:TP=-1.5 -r 24 -c:v libx264 -crf {17 if Q>1 else 19} -maxrate {int(3000*Q*Q*1.6)}k -bufsize {int(6000*Q*Q*1.6)}k -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 -movflags +faststart -shortest "{ZI}"',shell=True,check=True);print(N,V)
